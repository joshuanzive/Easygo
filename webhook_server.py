import os
import re
import json
from datetime import datetime
from typing import Optional, Dict, Any

import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, Request, Header, HTTPException
from fastapi.responses import JSONResponse

app = FastAPI(title="Easygo M-Pesa & SMS Webhook Server")

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
SMS_WEBHOOK_SECRET = os.getenv("SMS_WEBHOOK_SECRET", "").strip()
MPESA_SHORTCODE = (os.getenv("MPESA_SHORTCODE") or os.getenv("MPESA_TILL_NUMBER") or "").strip()


def get_db_connection():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL environment variable is not set.")
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)


def normalize_ke_phone(phone: str) -> str:
    """Normalize Kenyan phone numbers to 2547XXXXXXXX or 2541XXXXXXXX format."""
    if not phone:
        return ""
    digits = re.sub(r"\D", "", str(phone))
    if digits.startswith("2540") and len(digits) == 13:
        digits = "254" + digits[4:]
    elif digits.startswith("0") and len(digits) == 10:
        digits = "254" + digits[1:]
    elif len(digits) == 9 and (digits.startswith("7") or digits.startswith("1")):
        digits = "254" + digits
    return digits


def credit_user_wallet(cur, phone: str, amount: float, receipt: str, source: str, raw_payload: dict):
    """Idempotently credit a user's wallet and record the transaction."""
    norm_phone = normalize_ke_phone(phone)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS user_wallets (
            phone VARCHAR(20) PRIMARY KEY,
            balance NUMERIC(12, 2) NOT NULL DEFAULT 0.00,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS wallet_transactions (
            id SERIAL PRIMARY KEY,
            receipt VARCHAR(64) UNIQUE NOT NULL,
            phone VARCHAR(20),
            amount NUMERIC(12, 2) NOT NULL,
            source VARCHAR(50),
            status VARCHAR(30) DEFAULT 'COMPLETED',
            raw_payload JSONB,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # Prevent duplicate crediting using M-Pesa receipt number
    cur.execute("SELECT id FROM wallet_transactions WHERE receipt = %s;", (receipt,))
    if cur.fetchone():
        return False, "Duplicate receipt already processed"

    # Record transaction
    cur.execute(
        """
        INSERT INTO wallet_transactions (receipt, phone, amount, source, status, raw_payload)
        VALUES (%s, %s, %s, %s, 'COMPLETED', %s::jsonb);
        """,
        (receipt, norm_phone, amount, source, json.dumps(raw_payload)),
    )

    # Credit wallet if phone number is available
    if norm_phone:
        cur.execute(
            """
            INSERT INTO user_wallets (phone, balance, updated_at)
            VALUES (%s, %s, CURRENT_TIMESTAMP)
            ON CONFLICT (phone)
            DO UPDATE SET
                balance = user_wallets.balance + EXCLUDED.balance,
                updated_at = CURRENT_TIMESTAMP;
            """,
            (norm_phone, amount),
        )

    return True, "Wallet credited successfully"


@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "easygo-webhook", "timestamp": datetime.utcnow().isoformat()}


# ---------------------------------------------------------
# 1. SAFARICOM DARAJA STK PUSH CALLBACK (/mpesa/callback)
# ---------------------------------------------------------
@app.post("/mpesa/callback")
async def mpesa_stk_callback(request: Request):
    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON payload")

    stk_callback = payload.get("Body", {}).get("stkCallback", {})
    checkout_request_id = stk_callback.get("CheckoutRequestID", "")
    result_code = stk_callback.get("ResultCode")
    result_desc = stk_callback.get("ResultDesc", "")

    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS mpesa_transactions (
                    checkout_request_id VARCHAR(100) PRIMARY KEY,
                    merchant_request_id VARCHAR(100),
                    phone VARCHAR(20),
                    amount NUMERIC(12, 2),
                    mpesa_receipt VARCHAR(64),
                    status VARCHAR(30) DEFAULT 'PENDING',
                    result_desc TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

            if result_code == 0:
                items = stk_callback.get("CallbackMetadata", {}).get("Item", [])
                meta = {item.get("Name"): item.get("Value") for item in items if "Name" in item}

                amount = float(meta.get("Amount", 0))
                receipt = str(meta.get("MpesaReceiptNumber", checkout_request_id)).strip()
                phone = normalize_ke_phone(str(meta.get("PhoneNumber", "")))

                cur.execute(
                    """
                    UPDATE mpesa_transactions
                    SET status = 'COMPLETED',
                        mpesa_receipt = %s,
                        result_desc = %s,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE checkout_request_id = %s;
                    """,
                    (receipt, result_desc, checkout_request_id),
                )

                if not phone and checkout_request_id:
                    cur.execute(
                        "SELECT phone FROM mpesa_transactions WHERE checkout_request_id = %s;",
                        (checkout_request_id,),
                    )
                    row = cur.fetchone()
                    if row and row.get("phone"):
                        phone = normalize_ke_phone(row["phone"])

                credit_user_wallet(cur, phone, amount, receipt, "DARAJA_STK", payload)
            else:
                cur.execute(
                    """
                    UPDATE mpesa_transactions
                    SET status = 'FAILED',
                        result_desc = %s,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE checkout_request_id = %s;
                    """,
                    (result_desc, checkout_request_id),
                )

        conn.commit()
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"[MPESA CALLBACK ERROR] {e}")
        return JSONResponse(status_code=500, content={"ResultCode": 1, "ResultDesc": str(e)})
    finally:
        if conn:
            conn.close()

    return {"ResultCode": 0, "ResultDesc": "Accepted"}


# ---------------------------------------------------------
# 2. ANDROID SMS FORWARDER WEBHOOK (/sms/webhook)
# ---------------------------------------------------------
def parse_mpesa_sms(text: str) -> Optional[Dict[str, Any]]:
    """Parse Kenyan M-Pesa confirmation SMS messages for receipt, amount, and phone."""
    if not text:
        return None

    receipt_match = re.search(r"\b([A-Z0-9]{10})\s+Confirmed\b", text, re.IGNORECASE)
    amount_match = re.search(r"Ksh\s?([\d,]+(?:\.\d{1,2})?)", text, re.IGNORECASE)
    phone_match = re.search(r"\b((?:254|0)(?:7|1)\d{8})\b", text)

    if not receipt_match or not amount_match:
        return None

    receipt = receipt_match.group(1).upper()
    amount = float(amount_match.group(1).replace(",", ""))
    phone = normalize_ke_phone(phone_match.group(1)) if phone_match else ""

    return {
        "receipt": receipt,
        "amount": amount,
        "phone": phone,
    }


@app.post("/sms/webhook")
async def sms_forwarder_webhook(
    request: Request,
    x_webhook_secret: Optional[str] = Header(default=None),
    authorization: Optional[str] = Header(default=None),
):
    if SMS_WEBHOOK_SECRET:
        provided_secret = x_webhook_secret or ""
        if not provided_secret and authorization and authorization.startswith("Bearer "):
            provided_secret = authorization.split(" ", 1)[1].strip()
        if provided_secret != SMS_WEBHOOK_SECRET:
            raise HTTPException(status_code=401, detail="Invalid SMS webhook secret")

    content_type = request.headers.get("content-type", "")
    if "application/json" in content_type:
        data = await request.json()
    else:
        form = await request.form()
        data = dict(form)

    sms_text = (
        data.get("message")
        or data.get("text")
        or data.get("content")
        or data.get("msg")
        or ""
    )
    sender = str(data.get("sender") or data.get("from") or "").upper()

    if sender and "MPESA" not in sender and "M-PESA" not in sender:
        return {"status": "ignored", "reason": f"Sender '{sender}' is not MPESA"}

    parsed = parse_mpesa_sms(sms_text)
    if not parsed:
        return {"status": "ignored", "reason": "Could not parse M-Pesa receipt/amount from SMS"}

    sms_source = f"SMS_{MPESA_SHORTCODE}" if MPESA_SHORTCODE else "SMS_FORWARDER"

    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            credited, msg = credit_user_wallet(
                cur=cur,
                phone=parsed["phone"],
                amount=parsed["amount"],
                receipt=parsed["receipt"],
                source=sms_source,
                raw_payload=data,
            )
        conn.commit()
        return {"status": "ok" if credited else "duplicate", "message": msg, "parsed": parsed}
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"[SMS WEBHOOK ERROR] {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if conn:
            conn.close()
