import hashlib
import os
import random
import re
from datetime import datetime, timedelta, timezone
import requests
import streamlit as st


def _get_secret(key: str, default: str = "") -> str:
    val = os.getenv(key)
    if val not in (None, ""):
        return str(val).strip()
    try:
        if key in st.secrets:
            return str(st.secrets[key]).strip()
    except Exception:
        pass
    return default


def normalize_kenyan_phone(phone: str) -> str:
    """Normalize Kenyan phone numbers to +254XXXXXXXXX."""
    digits = re.sub(r"\D", "", str(phone or ""))
    if digits.startswith("2540") and len(digits) == 13:
        digits = "254" + digits[4:]
    elif digits.startswith("0") and len(digits) == 10:
        digits = "254" + digits[1:]
    elif len(digits) == 9 and digits[0] in ("7", "1"):
        digits = "254" + digits
    return f"+{digits}" if digits.startswith("254") and len(digits) == 12 else ""


def ensure_sms_tables(conn) -> None:
    """Create OTP and SMS log tables in PostgreSQL if missing."""
    if conn is None:
        return
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS sms_otps (
                    id SERIAL PRIMARY KEY,
                    phone VARCHAR(20) NOT NULL,
                    otp_hash VARCHAR(128) NOT NULL,
                    expires_at TIMESTAMPTZ NOT NULL,
                    used BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMPTZ DEFAULT NOW()
                );
                """
            )
        conn.commit()
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass


def send_africastalking_sms(phone: str, message: str) -> tuple[bool, str]:
    """Send an SMS via Africa's Talking REST API. Returns (ok, status_message)."""
    recipient = normalize_kenyan_phone(phone)
    if not recipient:
        return False, "Invalid Kenyan phone number. Use 07XXXXXXXX or +2547XXXXXXXX."

    username = _get_secret("AT_USERNAME")
    api_key = _get_secret("AT_API_KEY")
    sender_id = _get_secret("AT_SENDER_ID")

    if not username or not api_key:
        return False, "SMS credentials missing (set AT_USERNAME and AT_API_KEY in Railway)."

    host = (
        "africastalking.com"
        if username.lower() == "sandbox"
        else "africastalking.com"
    )
    url = "https://" + host + "/version1/messaging"

    headers = {
        "apiKey": api_key,
        "Accept": "application/json",
        "Content-Type": "application/x-www-form-urlencoded",
    }
    payload = {
        "username": username,
        "to": recipient,
        "message": message,
    }
    if sender_id:
        payload["from"] = sender_id

    try:
        resp = requests.post(url, headers=headers, data=payload, timeout=15)
        data = resp.json()
        recipients = data.get("SMSMessageData", {}).get("Recipients", [])
        if resp.status_code in (200, 201) and recipients:
            status = recipients[0].get("status", "")
            if status.lower() in ("success", "sent"):
                return True, f"SMS sent to {recipient}."
            return False, f"Gateway rejected SMS: {status}"
        return False, f"SMS API error ({resp.status_code}): {data}"
    except Exception as exc:
        return False, f"Failed to reach SMS gateway: {exc}"


# Alias in case any code calls send_sms directly
send_sms = send_africastalking_sms


def _hash_otp(otp: str) -> str:
    return hashlib.sha256(str(otp).strip().encode("utf-8")).hexdigest()


def request_password_reset_otp(conn, phone: str, app_name: str = "Easygo") -> tuple[bool, str]:
    """Generate a 6-digit OTP, store it in PostgreSQL, and send it via SMS."""
    recipient = normalize_kenyan_phone(phone)
    if not recipient:
        return False, "Enter a valid Kenyan phone number (e.g. 07XXXXXXXX)."

    ensure_sms_tables(conn)
    otp = f"{random.randint(100000, 999999)}"
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)

    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO sms_otps (phone, otp_hash, expires_at) VALUES (%s, %s, %s)",
                (recipient, _hash_otp(otp), expires_at),
            )
        conn.commit()
    except Exception as exc:
        try:
            conn.rollback()
        except Exception:
            pass
        return False, f"Database error saving OTP: {exc}"

    return send_africastalking_sms(
        recipient, f"Your {app_name} password reset OTP is: {otp}. Valid for 10 minutes."
    )


def verify_otp_and_reset_password(
    conn, phone: str, otp: str, new_password: str, hash_fn=None
) -> tuple[bool, str]:
    """Verify the latest unused OTP and update the user's password."""
    recipient = normalize_kenyan_phone(phone)
    if not recipient or not otp:
        return False, "Phone number and OTP are required."

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, otp_hash, expires_at
                FROM sms_otps
                WHERE phone = %s AND used = FALSE
                ORDER BY created_at DESC
                LIMIT 1
                """,
                (recipient,),
            )
            row = cur.fetchone()
            if not row:
                return False, "No active OTP found. Request a new code."

            otp_id, saved_hash, expires_at = row
            if datetime.now(timezone.utc) > expires_at:
                return False, "OTP has expired. Request a new code."
            if _hash_otp(otp) != saved_hash:
                return False, "Invalid OTP code."

            cur.execute("UPDATE sms_otps SET used = TRUE WHERE id = %s", (otp_id,))
            hashed_pw = (
                hash_fn(new_password)
                if callable(hash_fn)
                else hashlib.sha256(new_password.encode("utf-8")).hexdigest()
            )
            cur.execute(
                "UPDATE users SET password_hash = %s WHERE phone = %s",
                (hashed_pw, recipient),
            )
        conn.commit()
        return True, "Password updated successfully."
    except Exception as exc:
        try:
            conn.rollback()
        except Exception:
            pass
        return False, f"Error resetting password: {exc}"
