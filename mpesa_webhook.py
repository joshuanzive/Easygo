import os
import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, Request

app = FastAPI(title="Elimugo M-Pesa Daraja Callback Listener")


def get_db_conn():
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise ValueError("DATABASE_URL environment variable is not set.")
    return psycopg2.connect(db_url, cursor_factory=RealDictCursor)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/mpesa/callback")
async def mpesa_stk_callback(request: Request):
    payload = await request.json()
    stk_callback = payload.get("Body", {}).get("stkCallback", {})

    checkout_request_id = stk_callback.get("CheckoutRequestID", "")
    result_code = stk_callback.get("ResultCode")
    result_desc = stk_callback.get("ResultDesc", "")

    if not checkout_request_id:
        return {"ResultCode": 0, "ResultDesc": "Accepted"}

    # Extract M-Pesa metadata items if payment succeeded (ResultCode == 0)
    meta_items = stk_callback.get("CallbackMetadata", {}).get("Item", [])
    meta = {item.get("Name"): item.get("Value") for item in meta_items}

    mpesa_receipt = str(meta.get("MpesaReceiptNumber") or checkout_request_id[-14:]).upper()
    paid_amount = float(meta.get("Amount") or 0.0)
    payer_phone = str(meta.get("PhoneNumber") or "")

    conn = get_db_conn()
    try:
        with conn.cursor() as cur:
            # Lock the STK request row so duplicate callbacks cannot double-credit
            cur.execute(
                """
                SELECT s.*, t.full_name, t.school_id, t.phone_number AS teacher_phone
                FROM cbe_stk_requests s
                JOIN cbe_teachers t ON t.id = s.teacher_id
                WHERE s.checkout_request_id = %s
                FOR UPDATE;
                """,
                (checkout_request_id,),
            )
            stk_row = cur.fetchone()

            if not stk_row:
                conn.commit()
                return {"ResultCode": 0, "ResultDesc": "Request not found"}

            # Already processed (either by webhook or Streamlit's Verify button)
            if stk_row["status"] == "PAID":
                conn.commit()
                return {"ResultCode": 0, "ResultDesc": "Already credited"}

            if int(result_code) != 0:
                cur.execute(
                    "UPDATE cbe_stk_requests SET status = 'FAILED' WHERE id = %s;",
                    (stk_row["id"],),
                )
                conn.commit()
                return {"ResultCode": 0, "ResultDesc": f"Failed: {result_desc}"}

            credit_amt = paid_amount if paid_amount > 0 else float(stk_row["amount_kes"])
            phone_used = payer_phone or stk_row["phone_number"] or stk_row["teacher_phone"]

            # 1. Record payment
            cur.execute(
                """
                INSERT INTO cbe_payments (
                    school_id, payer_name, admission_or_ref, phone_number,
                    category, amount_kes, mpesa_code, status, recorded_by
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, 'CONFIRMED', 'Daraja Webhook')
                ON CONFLICT (mpesa_code) DO NOTHING;
                """,
                (
                    stk_row.get("school_id", 1),
                    stk_row["full_name"],
                    mpesa_receipt,
                    phone_used,
                    "STK Auto Top-Up (Callback)",
                    credit_amt,
                    mpesa_receipt,
                ),
            )

            # 2. Insert wallet ledger credit (idempotent via UNIQUE reference)
            cur.execute(
                """
                INSERT INTO cbe_wallet_ledger (
                    teacher_id, txn_type, amount_kes, reference, description
                ) VALUES (%s, 'CREDIT', %s, %s, %s)
                ON CONFLICT (reference) DO NOTHING
                RETURNING id;
                """,
                (
                    stk_row["teacher_id"],
                    credit_amt,
                    mpesa_receipt,
                    f"Automated M-Pesa STK Top-Up ({mpesa_receipt})",
                ),
            )
            inserted = cur.fetchone()

            # 3. Credit wallet balance only if ledger insert succeeded
            if inserted:
                cur.execute(
                    """
                    UPDATE cbe_teachers
                    SET wallet_balance_kes = COALESCE(wallet_balance_kes, 0) + %s
                    WHERE id = %s;
                    """,
                    (credit_amt, stk_row["teacher_id"]),
                )

            # 4. Mark STK request as PAID
            cur.execute(
                """
                UPDATE cbe_stk_requests
                SET status = 'PAID', mpesa_receipt = %s
                WHERE id = %s;
                """,
                (mpesa_receipt, stk_row["id"]),
            )

        conn.commit()
    finally:
        conn.close()

    return {"ResultCode": 0, "ResultDesc": "Success"}
