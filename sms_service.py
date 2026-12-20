import os
import re
import requests
import streamlit as st


def get_secret(key: str, default: str = "") -> str:
    """Read from Railway environment variables first, then st.secrets."""
    val = os.getenv(key)
    if val not in (None, ""):
        return str(val).strip()
    try:
        if key in st.secrets:
            return str(st.secrets[key]).strip()
    except Exception:
        pass
    return default


def normalize_ke_phone(phone: str) -> str:
    """Normalize Kenyan phone numbers (07..., 01..., 2540..., +254...) to +254XXXXXXXXX."""
    digits = re.sub(r"\D", "", str(phone or ""))
    if digits.startswith("2540") and len(digits) == 13:
        digits = "254" + digits[4:]
    elif digits.startswith("0") and len(digits) == 10:
        digits = "254" + digits[1:]
    elif len(digits) == 9 and digits[0] in ("7", "1"):
        digits = "254" + digits
    return f"+{digits}" if digits.startswith("254") and len(digits) == 12 else ""


def send_sms(phone: str, message: str) -> tuple[bool, str]:
    """Send an SMS via Africa's Talking API. Returns (ok, status_message)."""
    recipient = normalize_ke_phone(phone)
    if not recipient:
        return False, "Invalid Kenyan phone number. Use format 07XXXXXXXX or +2547XXXXXXXX."

    username = get_secret("AT_USERNAME")
    api_key = get_secret("AT_API_KEY")
    sender_id = get_secret("AT_SENDER_ID")

    if not username or not api_key:
        return False, "SMS credentials missing (set AT_USERNAME and AT_API_KEY in Railway)."

    url = (
        "https://africastalking.com"
        if username.lower() == "sandbox"
        else "https://africastalking.com"
    )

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
if st.button("Send SMS OTP"):
    from sms_service import send_sms

    ok, msg = send_sms(phone, f"Your Easygo OTP is: {otp}")
    if ok:
        st.success(msg)
    else:
        st.error(msg)
