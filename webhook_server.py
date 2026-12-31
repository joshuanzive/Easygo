import os
import re
import base64
from datetime import datetime, timezone, timedelta
from typing import Optional
import requests
import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, Request, Header, HTTPException
from fastapi.responses import JSONResponse

EAT = timezone(timedelta(hours=3))

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "").strip()
MPESA_TILL_NUMBER = os.getenv("MPESA_TILL_NUMBER", "7630133").strip()
MPESA_SHORTCODE = os.getenv("MPESA_SHORTCODE", "7104421").strip()

DARAJA_HEADERS = {
    "User-Agent": "ElimugoPortal/1.0",
    "Accept": "application/json",
    "Content-Type": "application/json",
}

app = FastAPI(title="Elimugo M-Pesa & SMS Webhook Server", version="2.0.0")

# ==============================================================================
# 1. DATABASE & HELPERS
# ==============================================================================
def get_db_conn():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL environment variable is not set.")
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

def normalize_ke_phone(phone: str) -> str:
    if not phone:
        return ""
    digits = "".join(ch for ch in str(phone) if ch.isdigit())
    if digits.startswith("2540") and len(digits) == 13:
        return "254" + digits[4:]
    if digits.startswith("0") and len(digits) == 10:
        return "254" + digits[1:]
    if digits.startswith("254") and len(digits) == 12:
        return digits
    return digits

def _verify_secret(request: Request, x_webhook_secret: Optional[str], authorization: Optional[str] = None):
    if not WEBHOOK_SECRET:
        return
    bearer = authorization.replace("Bearer ", "").strip() if authorization else ""
    query_secret = request.query_params.get("secret", "").strip()
    provided = (x_webhook_secret or bearer or query_secret).strip()
    if provided != WEBHOOK_SECRET:
        raise HTTPException(status_code=401, detail="Invalid webhook secret")

def credit_teacher_wallet(
    cur,
    teacher_id: int,
    amount_kes: float,
    reference: str,
    description: str,
) -> bool:
    """Idempotently inserts into cbe_wallet_ledger and increments cbe_teachers.wallet_balance_kes."""
    cur.execute(
        """
        INSERT INTO cbe_wallet_ledger (teacher_id, txn_type, amount_kes, reference, description)
        VALUES (%s, 'CREDIT', %s, %s, %s)
        ON CONFLICT (reference) DO NOTHING;
        """,
        (teacher_id, amount_kes, reference, description),
    )
    if cur.rowcount > 0:
        cur.execute(
            """
            UPDATE cbe_teachers
            SET wallet_balance_kes = COALESCE(wallet_balance_kes, 0) + %s
            WHERE id = %s;
            """,
            (amount_kes, teacher_id),
        )
        return True
    return False

def parse_mpesa_sms(sms_text: str) -> Optional[dict]:
    """Parses Kenyan M-Pesa Buy Goods Till confirmation SMS messages."""
    if not sms_text:
        return None

    text = " ".join(sms_text.split())

    code_match = re.search(r"\b([A-Z0-9]{10})\s+Confirmed\b", text, re.IGNORECASE)
    if not code_match:
        return None
    mpesa_code = code_match.group(1).upper()

    amt_match = re.search(r"(?:Ksh|KES)\.?\s*([0-9,]+(?:\.\d{1,2})?)", text, re.IGNORECASE)
    if not amt_match:
        return None
    amount_kes = float(amt_match.group(1).replace(",", ""))
    if amount_kes <= 0:
        return None

    phone_match = re.search(r"\b((?:254|0)[17]\d{8})\b", text)
    sender_phone = normalize_ke_phone(phone_match.group(1)) if phone_match else ""

    return {
        "mpesa_code": mpesa_code,
        "amount_kes": amount_kes,
        "sender_phone": sender_phone,
    }

# ==============================================================================
# 2. SAFARICOM DARAJA CONFIG & TOKEN HELPER
# ==============================================================================
def _daraja_cfg() -> dict:
    env = os.getenv("MPESA_ENV", "production").strip().lower()
    if env in ("live", "production", "prod"):
        base = "https://" + ".".join(["api", "safaricom", "co", "ke"])
    else:
        base = "https://" + ".".join(["sandbox", "safaricom", "co", "ke"])

    return {
        "env": env,
        "base": base,
        "key": os.getenv("MPESA_CONSUMER_KEY", "").strip(),
        "secret": os.getenv("MPESA_CONSUMER_SECRET", "").strip(),
        "shortcode": os.getenv("MPESA_SHORTCODE", MPESA_SHORTCODE).strip(),
        "till": os.getenv("MPESA_TILL_NUMBER", MPESA_TILL_NUMBER).strip(),
        "passkey": os.getenv("MPESA_PASSKEY", "").strip(),
        "callback": os.getenv("MPESA_CALLBACK_URL", "").strip(),
        "txn_type": (
            os.getenv("MPESA_TRANSACTION_TYPE")
            or os.getenv("MPESA_TXN_TYPE", "CustomerBuyGoodsOnline")
        ).strip(),
    }

def _daraja_token(cfg: dict) -> tuple[Optional[str], str]:
    if not cfg["key"] or not cfg["secret"]:
        return None, "MPESA_CONSUMER_KEY or MPESA_CONSUMER_SECRET missing on Railway."
    try:
        resp = requests.get(
            f"{cfg['base']}/oauth/v1/generate?grant_type=client_credentials",
            auth=(cfg["key"], cfg["secret"]),
            headers={"User-Agent": DARAJA_HEADERS["User-Agent"], "Accept": "application/json"},
            timeout=15,
        )
        if resp.status_code != 200:
            return None, f"Daraja OAuth HTTP {resp.status_code} ({cfg['env']}): {resp.text[:200]}"
        token = resp.json().get("access_token")
        return (token, "") if token else (None, "Daraja returned no access_token.")
    except Exception as e:
        return None, f"Daraja OAuth error: {e}"

# ==============================================================================
# 3. HEALTH CHECK ENDPOINTS
# ==============================================================================
@app.get("/")
@app.get("/health")
def health_check():
    cfg = _daraja_cfg()
    return {
        "status": "ok",
        "service": "elimugo-webhook-server",
        "mpesa_env": cfg["env"],
        "shortcode": cfg["shortcode"],
        "till_number": cfg["till"],
        "daraja_configured": bool(cfg["key"] and cfg["secret"] and cfg["passkey"]),
        "timestamp_eat": datetime.now(EAT).isoformat(),
    }

# ==============================================================================
# 4. RELAY ENDPOINTS FOR STREAMLIT (STK PUSH & STK QUERY)
# ==============================================================================
@app.post("/mpesa/stkpush")
async def relay_stk_push(
    request: Request,
    x_webhook_secret: Optional[str] = Header(default=None),
    authorization: Optional[str] = Header(default=None),
):
    _verify_secret(request, x_webhook_secret, authorization)
    body = await request.json()
    phone_254 = normalize_ke_phone(body.get("phone_number", ""))
    amount_kes = float(body.get("amount_kes", 0))

    if len(phone_254) != 12 or not phone_254.startswith("254"):
        return JSONResponse({"ok": False, "error": "Invalid Kenyan phone number."})
    if amount_kes < 1:
        return JSONResponse({"ok": False, "error": "Amount must be at least KES 1."})

    cfg = _daraja_cfg()
    if not all([cfg["key"], cfg["secret"], cfg["passkey"], cfg["callback"]]):
        return JSONResponse({"ok": False, "error": "Daraja STK Push variables incomplete on Railway."})

    token, err = _daraja_token(cfg)
    if not token:
        return JSONResponse({"ok": False, "error": err})

    ts = datetime.now(EAT).strftime("%Y%m%d%H%M%S")
    pw = base64.b64encode(f"{cfg['shortcode']}{cfg['passkey']}{ts}".encode()).decode()

    payload = {
        "BusinessShortCode": cfg["shortcode"],
        "Password": pw,
        "Timestamp": ts,
        "TransactionType": cfg["txn_type"],
        "Amount": int(round(amount_kes)),
        "PartyA": phone_254,
        "PartyB": cfg["till"],
        "PhoneNumber": phone_254,
        "CallBackURL": cfg["callback"],
        "AccountReference": "Elimugo",
        "TransactionDesc": "Elimugo Wallet Topup",
    }

    try:
        resp = requests.post(
            f"{cfg['base']}/mpesa/stkpush/v1/processrequest",
            json=payload,
            headers={**DARAJA_HEADERS, "Authorization": f"Bearer {token}"},
            timeout=20,
        )
        if not resp.text.strip():
            return JSONResponse({"ok": False, "error": f"Daraja STK HTTP {resp.status_code}: Empty response"})
        data = resp.json()
        if data.get("ResponseCode") == "0":
            return JSONResponse({"ok": True, "checkout_id": data["CheckoutRequestID"]})
        return JSONResponse({
            "ok": False,
            "error": data.get("errorMessage") or data.get("ResponseDescription") or f"STK Push failed: {data}",
        })
    except Exception as e:
        return JSONResponse({"ok": False, "error": f"Daraja STK request error: {e}"})

@app.post("/mpesa/stkquery")
async def relay_stk_query(
    request: Request,
    x_webhook_secret: Optional[str] = Header(default=None),
    authorization: Optional[str] = Header(default=None),
):
    _verify_secret(request, x_webhook_secret, authorization)
    body = await request.json()
    checkout_id = str(body.get("checkout_id", "")).strip()
    if not checkout_id:
        return JSONResponse({"ok": False, "error": "Missing checkout_id"})

    cfg = _daraja_cfg()
    token, err = _daraja_token(cfg)
    if not token:
        return JSONResponse({"ok": False, "error": err})

    ts = datetime.now(EAT).strftime("%Y%m%d%H%M%S")
    pw = base64.b64encode(f"{cfg['shortcode']}{cfg['passkey']}{ts}".encode()).decode()

    try:
        resp = requests.post(
            f"{cfg['base']}/mpesa/stkpushquery/v1/query",
            json={
                "BusinessShortCode": cfg["shortcode"],
                "Password": pw,
                "Timestamp": ts,
                "CheckoutRequestID": checkout_id,
            },
            headers={**DARAJA_HEADERS, "Authorization": f"Bearer {token}"},
            timeout=20,
        )
        data = resp.json()
        if str(data.get("ResultCode")) == "0":
            return JSONResponse({"ok": True, "result_desc": data.get("ResultDesc", "Confirmed")})
        return JSONResponse({
            "ok": False,
            "error": data.get("ResultDesc") or data.get("errorMessage") or "Payment not completed yet.",
        })
    except Exception as e:
        return JSONResponse({"ok": False, "error": f"Daraja query error: {e}"})

# ==============================================================================
# 5. SAFARICOM DARAJA M-PESA STK PUSH CALLBACK (/mpesa/callback)
# ==============================================================================
@app.post("/mpesa/callback")
async def mpesa_stk_callback(request: Request):
    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON payload")

    stk_callback = payload.get("Body", {}).get("stkCallback", {})
    checkout_id = stk_callback.get("CheckoutRequestID", "").strip()
    result_code = stk_callback.get("ResultCode")
    result_desc = stk_callback.get("ResultDesc", "")

    if not checkout_id:
        return JSONResponse({"ResultCode": 0, "ResultDesc": "Ignored: No CheckoutRequestID"})

    meta_items = stk_callback.get("CallbackMetadata", {}).get("Item", [])
    meta_map = {item.get("Name"): item.get("Value") for item in meta_items if "Name" in item}

    mpesa_receipt = str(meta_map.get("MpesaReceiptNumber") or "").strip().upper()
    paid_amount = meta_map.get("Amount")
    callback_phone = normalize_ke_phone(str(meta_map.get("PhoneNumber") or ""))

    conn = get_db_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM cbe_payments WHERE mpesa_code = %s FOR UPDATE;",
                (checkout_id,),
            )
            pay_row = cur.fetchone()

            if int(result_code) != 0:
                if pay_row and pay_row["status"] == "PENDING":
                    cur.execute(
                        "UPDATE cbe_payments SET status = 'FAILED', recorded_by = %s WHERE id = %s;",
                        (f"Daraja Failed: {result_desc[:80]}", pay_row["id"]),
                    )
                conn.commit()
                return JSONResponse({"ResultCode": 0, "ResultDesc": "Failure recorded"})

            amt = float(paid_amount) if paid_amount is not None else (
                float(pay_row["amount_kes"]) if pay_row else 0.0
            )
            teacher_id = None

            if pay_row:
                cur.execute(
                    """
                    UPDATE cbe_payments
                    SET status = 'CONFIRMED',
                        amount_kes = %s,
                        recorded_by = %s
                    WHERE id = %s;
                    """,
                    (
                        amt,
                        f"Daraja Callback ({mpesa_receipt or checkout_id[:12]})",
                        pay_row["id"],
                    ),
                )
                ref_val = str(pay_row.get("admission_or_ref") or "").strip()
                if ref_val.isdigit():
                    teacher_id = int(ref_val)
                if not teacher_id:
                    lookup_phone = callback_phone or normalize_ke_phone(pay_row["phone_number"])
                    cur.execute("SELECT id FROM cbe_teachers WHERE phone_number = %s;", (lookup_phone,))
                    t_row = cur.fetchone()
                    if t_row:
                        teacher_id = t_row["id"]
            elif callback_phone:
                cur.execute("SELECT id, full_name FROM cbe_teachers WHERE phone_number = %s;", (callback_phone,))
                t_row = cur.fetchone()
                if t_row:
                    teacher_id = t_row["id"]
                    cur.execute(
                        """
                        INSERT INTO cbe_payments (
                            school_id, payer_name, admission_or_ref, phone_number,
                            category, amount_kes, mpesa_code, status, recorded_by
                        ) VALUES (1, %s, %s, %s, %s, %s, %s, 'CONFIRMED', 'Daraja Callback')
                        ON CONFLICT (mpesa_code) DO NOTHING;
                        """,
                        (
                            t_row["full_name"],
                            str(teacher_id),
                            callback_phone,
                            f"Wallet Top-Up (Till {MPESA_TILL_NUMBER})",
                            amt,
                            mpesa_receipt or checkout_id,
                        ),
                    )

            if teacher_id and amt > 0:
                desc_label = f"M-Pesa STK Top-Up ({mpesa_receipt or checkout_id[:12]})"
                credit_teacher_wallet(
                    cur=cur,
                    teacher_id=teacher_id,
                    amount_kes=amt,
                    reference=checkout_id,
                    description=desc_label,
                )
                if mpesa_receipt and mpesa_receipt != checkout_id:
                    cur.execute(
                        """
                        INSERT INTO cbe_wallet_ledger (teacher_id, txn_type, amount_kes, reference, description)
                        VALUES (%s, 'INFO', 0, %s, %s)
                        ON CONFLICT (reference) DO NOTHING;
                        """,
                        (teacher_id, mpesa_receipt, f"Receipt Alias for STK {checkout_id[:12]}"),
                    )

        conn.commit()
    finally:
        conn.close()

    return JSONResponse({"ResultCode": 0, "ResultDesc": "Callback processed successfully"})

# ==============================================================================
# 6. ANDROID SMS FORWARDER WEBHOOK (/sms/webhook)
# ==============================================================================
@app.post("/sms/webhook")
async def android_sms_webhook(
    request: Request,
    x_webhook_secret: Optional[str] = Header(default=None),
    authorization: Optional[str] = Header(default=None),
):
    _verify_secret(request, x_webhook_secret, authorization)

    sms_text = ""
    sender_header = ""
    content_type = request.headers.get("content-type", "")
    if "application/json" in content_type:
        body = await request.json()
        sms_text = (
            body.get("message")
            or body.get("text")
            or body.get("content")
            or body.get("sms")
            or body.get("msg")
            or ""
        )
        sender_header = str(body.get("from") or body.get("sender") or "")
    else:
        form = await request.form()
        sms_text = str(
            form.get("message")
            or form.get("text")
            or form.get("content")
            or form.get("sms")
            or form.get("msg")
            or ""
        )
        sender_header = str(form.get("from") or form.get("sender") or "")

    parsed = parse_mpesa_sms(sms_text)
    if not parsed:
        return JSONResponse({"status": "ignored", "reason": "Not a valid M-Pesa confirmation SMS"})

    mpesa_code = parsed["mpesa_code"]
    amount_kes = parsed["amount_kes"]
    sender_phone = parsed["sender_phone"] or normalize_ke_phone(sender_header)

    conn = get_db_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM cbe_payments WHERE mpesa_code = %s FOR UPDATE;",
                (mpesa_code,),
            )
            pay_row = cur.fetchone()

            teacher_id = None
            payer_name = "M-Pesa Till Customer"

            if pay_row:
                cur.execute(
                    """
                    UPDATE cbe_payments
                    SET status = 'CONFIRMED',
                        amount_kes = %s,
                        recorded_by = 'SMS Webhook Auto-Verified'
                    WHERE id = %s;
                    """,
                    (amount_kes, pay_row["id"]),
                )
                payer_name = pay_row["payer_name"]
                if str(pay_row.get("admission_or_ref", "")).isdigit():
                    teacher_id = int(pay_row["admission_or_ref"])
                if not teacher_id:
                    lookup_p = normalize_ke_phone(pay_row["phone_number"]) or sender_phone
                    cur.execute("SELECT id FROM cbe_teachers WHERE phone_number = %s;", (lookup_p,))
                    t_row = cur.fetchone()
                    if t_row:
                        teacher_id = t_row["id"]
            else:
                if sender_phone:
                    cur.execute(
                        "SELECT id, full_name FROM cbe_teachers WHERE phone_number = %s;",
                        (sender_phone,),
                    )
                    t_row = cur.fetchone()
                    if t_row:
                        teacher_id = t_row["id"]
                        payer_name = t_row["full_name"]

                cur.execute(
                    """
                    INSERT INTO cbe_payments (
                        school_id, payer_name, admission_or_ref, phone_number,
                        category, amount_kes, mpesa_code, status, recorded_by
                    ) VALUES (1, %s, %s, %s, %s, %s, %s, 'CONFIRMED', 'SMS Webhook')
                    ON CONFLICT (mpesa_code) DO UPDATE
                    SET status = 'CONFIRMED', amount_kes = EXCLUDED.amount_kes;
                    """,
                    (
                        payer_name,
                        str(teacher_id) if teacher_id else "",
                        sender_phone or "MPESA",
                        f"Wallet Top-Up (Till {MPESA_TILL_NUMBER})",
                        amount_kes,
                        mpesa_code,
                    ),
                )

            credited = False
            if teacher_id:
                credited = credit_teacher_wallet(
                    cur=cur,
                    teacher_id=teacher_id,
                    amount_kes=amount_kes,
                    reference=mpesa_code,
                    description=f"M-Pesa Till {MPESA_TILL_NUMBER} ({mpesa_code})",
                )

        conn.commit()
    finally:
        conn.close()

    return JSONResponse({
        "status": "ok",
        "mpesa_code": mpesa_code,
        "amount_kes": amount_kes,
        "teacher_id": teacher_id,
        "wallet_credited": credited,
    })
