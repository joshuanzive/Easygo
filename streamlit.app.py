import os
import re
import json
import base64
import hashlib
from io import BytesIO
from datetime import datetime, date, timedelta

import requests
import pandas as pd
import streamlit as st
import psycopg2
from psycopg2.extras import RealDictCursor
from fpdf import FPDF
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.section import WD_ORIENT

st.set_page_config(
    page_title="ElimuGo | Kenya CBC & 8-4-4 Schemes of Work Portal",
    page_icon="📚",
    layout="wide",
)

SCHEME_COST_KES = 30.0

def get_secret(key: str, default: str = "") -> str:
    val = os.getenv(key)
    if val:
        return str(val).strip()
    try:
        if key in st.secrets:
            return str(st.secrets[key]).strip()
    except Exception:
        pass
    return default

def get_db_connection():
    db_url = get_secret("DATABASE_URL")
    if not db_url:
        raise RuntimeError("DATABASE_URL is not configured in Railway Variables or Streamlit Secrets.")
    return psycopg2.connect(db_url, cursor_factory=RealDictCursor)

def hash_password(password: str) -> str:
    salt = get_secret("AUTH_SALT", "elimugo_ke_salt_2026")
    return hashlib.sha256(f"{salt}:{password}".encode("utf-8")).hexdigest()

def normalize_ke_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", str(phone or ""))
    if digits.startswith("0") and len(digits) == 10:
        return "254" + digits[1:]
    if digits.startswith("254") and len(digits) == 12:
        return digits
    if digits.startswith(("7", "1")) and len(digits) == 9:
        return "254" + digits
    return digits

def safe_filename(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "_", str(text or "Scheme_of_Work")).strip("_")

def init_database():
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS portal_users (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(120) UNIQUE NOT NULL,
                    full_name VARCHAR(200),
                    phone_number VARCHAR(30),
                    password_hash VARCHAR(255) NOT NULL,
                    role VARCHAR(30) NOT NULL DEFAULT 'teacher',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS user_wallets (
                    username VARCHAR(120) PRIMARY KEY,
                    balance NUMERIC(12, 2) NOT NULL DEFAULT 0 CHECK (balance >= 0),
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS wallet_ledger (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(120) NOT NULL,
                    tx_type VARCHAR(20) NOT NULL,
                    amount NUMERIC(12, 2) NOT NULL CHECK (amount > 0),
                    balance_after NUMERIC(12, 2) NOT NULL CHECK (balance_after >= 0),
                    reference VARCHAR(120),
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS mpesa_transactions (
                    id SERIAL PRIMARY KEY,
                    checkout_request_id VARCHAR(120) UNIQUE NOT NULL,
                    merchant_request_id VARCHAR(120),
                    username VARCHAR(120),
                    phone_number VARCHAR(30),
                    amount NUMERIC(12, 2) DEFAULT 0,
                    mpesa_receipt VARCHAR(60),
                    env VARCHAR(20) DEFAULT 'sandbox',
                    status VARCHAR(30) DEFAULT 'PENDING',
                    result_desc TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cur.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS idx_unique_mpesa_receipt
                ON mpesa_transactions (mpesa_receipt)
                WHERE mpesa_receipt IS NOT NULL AND mpesa_receipt != '';
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS saved_schemes (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(120) NOT NULL,
                    scheme_title VARCHAR(255) NOT NULL,
                    meta_json JSONB NOT NULL,
                    rows_json JSONB NOT NULL,
                    amount_paid NUMERIC(12, 2) NOT NULL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

            # Seed default Superadmin if configured in environment variables
            sa_user = get_secret("SUPERADMIN_USERNAME", "superadmin")
            sa_pass = get_secret("SUPERADMIN_PASSWORD")
            if sa_user and sa_pass:
                cur.execute(
                    """
                    INSERT INTO portal_users (username, full_name, phone_number, password_hash, role)
                    VALUES (%s, 'Portal Superadmin', '', %s, 'superadmin')
                    ON CONFLICT (username) DO NOTHING;
                    """,
                    (sa_user, hash_password(sa_pass)),
                )
        conn.commit()
    finally:
        conn.close()

def register_user(username: str, full_name: str, phone: str, password: str) -> tuple[bool, str]:
    clean_user = re.sub(r"[^a-zA-Z0-9_.-]", "", username.strip().lower())
    if len(clean_user) < 3:
        return False, "Username must be at least 3 characters (letters, numbers, _, .)."
    if len(password) < 4:
        return False, "Password must be at least 4 characters."
    norm_phone = normalize_ke_phone(phone)
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM portal_users WHERE LOWER(username) = LOWER(%s);", (clean_user,))
            if cur.fetchone():
                return False, "Username is already taken."
            cur.execute(
                """
                INSERT INTO portal_users (username, full_name, phone_number, password_hash, role)
                VALUES (%s, %s, %s, %s, 'teacher');
                """,
                (clean_user, full_name.strip() or clean_user, norm_phone, hash_password(password)),
            )
            cur.execute(
                "INSERT INTO user_wallets (username, balance) VALUES (%s, 0) ON CONFLICT DO NOTHING;",
                (clean_user,),
            )
        conn.commit()
        return True, "Account created! You can now sign in."
    except Exception as exc:
        conn.rollback()
        return False, f"Registration error: {exc}"
    finally:
        conn.close()

def authenticate_user(identifier: str, password: str):
    clean = identifier.strip()
    if not clean or not password:
        return None
    norm_phone = normalize_ke_phone(clean)
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT username, COALESCE(full_name, username) AS full_name,
                       COALESCE(phone_number, '') AS phone_number, password_hash, role
                FROM portal_users
                WHERE LOWER(username) = LOWER(%s)
                   OR COALESCE(phone_number, '') IN (%s, %s)
                LIMIT 1;
                """,
                (clean, clean, norm_phone),
            )
            user = cur.fetchone()
            if user and user["password_hash"] == hash_password(password):
                return dict(user)
            return None
    finally:
        conn.close()

def lookup_recipient_account(conn, identifier: str):
    clean = str(identifier or "").strip()
    if not clean:
        return None
    norm_phone = normalize_ke_phone(clean)
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT username, COALESCE(full_name, username) AS display_name,
                   COALESCE(phone_number, '') AS phone_number
            FROM portal_users
            WHERE LOWER(username) = LOWER(%s)
               OR COALESCE(phone_number, '') IN (%s, %s, %s)
            LIMIT 1;
            """,
            (clean, clean, norm_phone, "+" + norm_phone),
        )
        return cur.fetchone()
# =========================================================
# PART 2: M-PESA DARAJA, ATOMIC BILLING & EXPORTERS
# =========================================================

def get_daraja_base_url(env: str) -> str:
    return (
        "https://safaricom.co.ke"
        if str(env).lower() == "production"
        else "https://safaricom.co.ke"
    )

def get_daraja_access_token(env: str, consumer_key: str, consumer_secret: str) -> str:
    url = get_daraja_base_url(env) + "/oauth/v1/generate?grant_type=client_credentials"
    resp = requests.get(url, auth=(consumer_key, consumer_secret), timeout=20)
    resp.raise_for_status()
    return resp.json()["access_token"]

def initiate_stk_push(
    username: str,
    phone_number: str,
    amount: int,
    account_ref: str = "ElimuGo",
) -> tuple[bool, str]:
    env = get_secret("MPESA_ENV", "sandbox").lower()
    consumer_key = get_secret("MPESA_CONSUMER_KEY")
    consumer_secret = get_secret("MPESA_CONSUMER_SECRET")
    shortcode = get_secret("MPESA_SHORTCODE", "174379")
    till_number = get_secret("MPESA_TILL_NUMBER", shortcode)
    passkey = get_secret("MPESA_PASSKEY")
    callback_url = get_secret("MPESA_CALLBACK_URL")
    tx_type = get_secret(
        "MPESA_TRANSACTION_TYPE",
        "CustomerBuyGoodsOnline" if env == "production" else "CustomerPayBillOnline",
    )

    if not consumer_key or not consumer_secret:
        return False, "MPESA_CONSUMER_KEY or MPESA_CONSUMER_SECRET not configured."
    if not passkey or not callback_url:
        return False, "MPESA_PASSKEY or MPESA_CALLBACK_URL not configured."

    formatted_phone = normalize_ke_phone(phone_number)
    if not (formatted_phone.startswith("254") and len(formatted_phone) == 12):
        return False, "Enter a valid Kenyan M-Pesa number (e.g. 254723409964 or 0723409964)."

    try:
        access_token = get_daraja_access_token(env, consumer_key, consumer_secret)
    except Exception as exc:
        return False, f"Daraja OAuth error: {exc}"

    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    password = base64.b64encode(f"{shortcode}{passkey}{timestamp}".encode("utf-8")).decode("utf-8")
    party_b = till_number if tx_type == "CustomerBuyGoodsOnline" else shortcode

    stk_url = get_daraja_base_url(env) + "/mpesa/stkpush/v1/processrequest"
    payload = {
        "BusinessShortCode": shortcode,
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": tx_type,
        "Amount": int(amount),
        "PartyA": formatted_phone,
        "PartyB": party_b,
        "PhoneNumber": formatted_phone,
        "CallBackURL": callback_url,
        "AccountReference": str(account_ref)[:12],
        "TransactionDesc": f"Topup {username}"[:13],
    }
    headers = {"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"}

    try:
        res = requests.post(stk_url, json=payload, headers=headers, timeout=25)
        data = res.json()
    except Exception as exc:
        return False, f"STK request failed: {exc}"

    if str(data.get("ResponseCode")) == "0":
        checkout_id = data.get("CheckoutRequestID")
        merchant_id = data.get("MerchantRequestID")

        conn = get_db_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO mpesa_transactions (
                        checkout_request_id, merchant_request_id, username,
                        phone_number, amount, env, status, result_desc
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, 'PENDING', 'STK Push sent')
                    ON CONFLICT (checkout_request_id) DO NOTHING;
                    """,
                    (checkout_id, merchant_id, username, formatted_phone, int(amount), env),
                )
            conn.commit()
        finally:
            conn.close()

        return True, checkout_id

    return False, data.get("errorMessage") or data.get("ResponseDescription") or str(data)

def query_and_verify_stk_payment(checkout_request_id: str) -> tuple[bool, str]:
    if not checkout_request_id:
        return False, "Missing CheckoutRequestID."

    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM mpesa_transactions WHERE checkout_request_id = %s;",
                (checkout_request_id,),
            )
            tx = cur.fetchone()
            if not tx:
                return False, "Transaction record not found."
            if tx["status"] == "COMPLETED":
                return True, f"Confirmed! KES {float(tx['amount']):,.2f} credited to @{tx['username']}."
            if tx["status"] == "FAILED":
                return False, f"Payment failed or cancelled: {tx.get('result_desc', 'Cancelled')}"

        env = get_secret("MPESA_ENV", "sandbox").lower()
        consumer_key = get_secret("MPESA_CONSUMER_KEY")
        consumer_secret = get_secret("MPESA_CONSUMER_SECRET")
        shortcode = get_secret("MPESA_SHORTCODE", "174379")
        passkey = get_secret("MPESA_PASSKEY")

        token = get_daraja_access_token(env, consumer_key, consumer_secret)
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        password = base64.b64encode(f"{shortcode}{passkey}{timestamp}".encode("utf-8")).decode("utf-8")

        resp = requests.post(
            get_daraja_base_url(env) + "/mpesa/stkpushquery/v1/query",
            json={
                "BusinessShortCode": shortcode,
                "Password": password,
                "Timestamp": timestamp,
                "CheckoutRequestID": checkout_request_id,
            },
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            timeout=20,
        )
        qdata = resp.json()
        result_code = str(qdata.get("ResultCode", ""))
        result_desc = qdata.get("ResultDesc", "")

        if result_code == "0":
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM mpesa_transactions WHERE checkout_request_id = %s FOR UPDATE;",
                    (checkout_request_id,),
                )
                locked_tx = cur.fetchone()
                if locked_tx and locked_tx["status"] != "COMPLETED":
                    amount = float(locked_tx["amount"] or 0)
                    uname = locked_tx["username"]
                    cur.execute(
                        """
                        UPDATE mpesa_transactions
                        SET status = 'COMPLETED', result_desc = %s, updated_at = %s
                        WHERE checkout_request_id = %s;
                        """,
                        (result_desc or "Confirmed via STK Query", datetime.utcnow(), checkout_id),
                    )
                    if uname and amount > 0:
                        cur.execute(
                            """
                            INSERT INTO user_wallets (username, balance, updated_at)
                            VALUES (%s, %s, %s)
                            ON CONFLICT (username)
                            DO UPDATE SET
                                balance = user_wallets.balance + EXCLUDED.balance,
                                updated_at = EXCLUDED.updated_at
                            RETURNING balance;
                            """,
                            (uname, amount, datetime.utcnow()),
                        )
                        w_row = cur.fetchone()
                        new_bal = float(w_row["balance"]) if w_row else amount
                        cur.execute(
                            """
                            INSERT INTO wallet_ledger (username, tx_type, amount, balance_after, reference, description)
                            VALUES (%s, 'CREDIT', %s, %s, %s, %s);
                            """,
                            (uname, amount, new_bal, checkout_id, "M-Pesa STK Verified Top-up"),
                        )
            conn.commit()
            return True, f"Payment verified! KES {float(tx['amount']):,.2f} credited to @{tx['username']}."

        if result_code in ("1032", "1037", "1", "2001"):
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE mpesa_transactions
                    SET status = 'FAILED', result_desc = %s, updated_at = %s
                    WHERE checkout_request_id = %s AND status != 'COMPLETED';
                    """,
                    (result_desc, datetime.utcnow(), checkout_id),
                )
            conn.commit()
            return False, f"Payment not completed: {result_desc}"

        return False, f"Still waiting for PIN confirmation ({result_desc or 'Pending'}). Tap verify again in a few seconds."
    except Exception as exc:
        return False, f"Verification check error: {exc}"
    finally:
        conn.close()

def get_live_wallet_balance(conn, username: str) -> float:
    with conn.cursor() as cur:
        cur.execute("SELECT balance FROM user_wallets WHERE username = %s;", (username,))
        row = cur.fetchone()
        return float(row["balance"]) if row else 0.0

def charge_and_save_scheme(
    conn,
    username: str,
    role: str,
    cost: float,
    scheme_title: str,
    meta_dict: dict,
    scheme_df: pd.DataFrame,
) -> tuple[bool, str, int | None]:
    is_free = str(role).lower() == "superadmin" or cost <= 0
    rows_records = scheme_df.to_dict(orient="records")

    try:
        with conn.cursor() as cur:
            if not is_free:
                cur.execute(
                    "SELECT balance FROM user_wallets WHERE username = %s FOR UPDATE;",
                    (username,),
                )
                row = cur.fetchone()
                balance = float(row["balance"]) if row else 0.0

                if balance < cost:
                    conn.rollback()
                    return (
                        False,
                        f"Insufficient balance (KES {balance:,.2f} available; KES {cost:,.2f} needed).",
                        None,
                    )

                new_balance = balance - cost
                cur.execute(
                    """
                    UPDATE user_wallets
                    SET balance = %s, updated_at = CURRENT_TIMESTAMP
                    WHERE username = %s;
                    """,
                    (new_balance, username),
                )
                cur.execute(
                    """
                    INSERT INTO wallet_ledger (username, tx_type, amount, balance_after, description)
                    VALUES (%s, 'DEBIT', %s, %s, %s);
                    """,
                    (username, cost, new_balance, f"Scheme unlocked: {scheme_title}"),
                )

            cur.execute(
                """
                INSERT INTO saved_schemes (username, scheme_title, meta_json, rows_json, amount_paid)
                VALUES (%s, %s, %s::jsonb, %s::jsonb, %s)
                RETURNING id;
                """,
                (
                    username,
                    scheme_title,
                    json.dumps(meta_dict),
                    json.dumps(rows_records),
                    0.0 if is_free else cost,
                ),
            )
            saved_row = cur.fetchone()
            scheme_id = saved_row["id"] if saved_row else None

        conn.commit()
        msg = (
            "Unlocked with Superadmin access."
            if is_free
            else f"Paid KES {cost:,.2f} once. Unlimited PDF & Word downloads unlocked!"
        )
        return True, msg, scheme_id
    except Exception as exc:
        conn.rollback()
        return False, f"Transaction failed: {exc}", None

def update_saved_scheme_rows(conn, scheme_id: int, username: str, updated_df: pd.DataFrame) -> tuple[bool, str]:
    if not scheme_id:
        return False, "Scheme ID not found."
    try:
        rows_records = updated_df.to_dict(orient="records")
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE saved_schemes
                SET rows_json = %s::jsonb
                WHERE id = %s AND username = %s;
                """,
                (json.dumps(rows_records), scheme_id, username),
            )
            if cur.rowcount == 0:
                conn.rollback()
                return False, "No matching paid scheme found to update."
        conn.commit()
        return True, "Date & table edits saved to My Paid Schemes!"
    except Exception as exc:
        conn.rollback()
        return False, f"Could not save edits: {exc}"

def build_scheme_of_work(
    curriculum: str,
    grade: str,
    subject: str,
    term: str,
    start_date: date,
    weeks: int,
    lessons_per_week: int,
    textbook_title: str,
    start_page: int,
) -> pd.DataFrame:
    rows = []
    current_dt = start_date
    page_cursor = int(start_page)

    for w in range(1, int(weeks) + 1):
        for l in range(1, int(lessons_per_week) + 1):
            while current_dt.weekday() >= 5:
                current_dt += timedelta(days=1)

            end_page = page_cursor + 1
            ref_str = f"{textbook_title} pp. {page_cursor}-{end_page}" if textbook_title.strip() else f"Course Book pp. {page_cursor}-{end_page}"

            rows.append({
                "Week": str(w),
                "Lesson": str(l),
                "Date": current_dt.strftime("%Y-%m-%d (%a)"),
                "Strand": f"{subject} Strand {w}" if curriculum == "CBC" else f"Topic {w}",
                "Sub-Strand": f"Sub-Strand {w}.{l}" if curriculum == "CBC" else f"Sub-Topic {w}.{l}",
                "Specific Learning Outcomes": f"By the end of the lesson, the learner should be able to demonstrate key concepts in {subject} (Week {w}, Lesson {l}).",
                "Learning Experiences": "Learners discuss, observe demonstrations, and complete guided group and individual activities.",
                "Key Inquiry Questions": f"How do we apply {subject} concepts in real-life situations?",
                "Learning Resources": f"{ref_str}; Charts; Digital devices",
                "Assessment": "Oral questions; Observation; Written exercise",
                "Reflection": "",
            })
            page_cursor = end_page + 1
            current_dt += timedelta(days=1)

    return pd.DataFrame(rows)

class SchemePDF(FPDF):
    def footer(self):
        self.set_y(-11)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 8, f"ElimuGo Kenya Schemes of Work Portal  |  Page {self.page_no()} of {{nb}}", align="C")

def build_scheme_pdf_bytes(df: pd.DataFrame, meta: dict) -> bytes:
    pdf = SchemePDF(orientation="L", unit="mm", format="A4")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=14)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 7, f"{str(meta.get('school', 'SCHOOL')).upper()} - SCHEME OF WORK", ln=True, align="C")
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(
        0,
        6,
        f"Curriculum: {meta.get('curriculum', 'CBC')}  |  Grade/Form: {meta.get('grade')}  |  "
        f"Subject: {meta.get('subject')}  |  Term: {meta.get('term')}  |  Year: {meta.get('year')}  |  "
        f"Teacher: {meta.get('teacher')}",
        ln=True,
        align="C",
    )
    pdf.ln(3)

    cols = list(df.columns)
    weights = [11, 12, 24, 24, 24, 42, 42, 30, 30, 22, 16]
    total_w = 277.0
    col_widths = (
        [total_w * (w / sum(weights)) for w in weights]
        if len(cols) == len(weights)
        else [total_w / max(1, len(cols))] * len(cols)
    )

    pdf.set_font("Helvetica", "B", 7)
    for col, w in zip(cols, col_widths):
        pdf.cell(w, 7, str(col)[:22], border=1, align="C")
    pdf.ln()

    pdf.set_font("Helvetica", "", 7)
    for _, row in df.iterrows():
        line_counts = []
        for col, w in zip(cols, col_widths):
            txt = str(row.get(col, "")).encode("latin-1", "replace").decode("latin-1")
            chars_per_line = max(1, int(w / 1.75))
            lines = max(1, (len(txt) // chars_per_line) + 1)
            line_counts.append(lines)
        row_h = max(6.0, max(line_counts) * 4.0)

        if pdf.get_y() + row_h > 192:
            pdf.add_page()
            pdf.set_font("Helvetica", "B", 7)
            for col, w in zip(cols, col_widths):
                pdf.cell(w, 7, str(col)[:22], border=1, align="C")
            pdf.ln()
            pdf.set_font("Helvetica", "", 7)

        x0, y0 = pdf.get_x(), pdf.get_y()
        for idx, (col, w) in enumerate(zip(cols, col_widths)):
            txt = str(row.get(col, "")).encode("latin-1", "replace").decode("latin-1")
            pdf.set_xy(x0 + sum(col_widths[:idx]), y0)
            pdf.multi_cell(w, 4.0, txt, border=0)
            pdf.rect(x0 + sum(col_widths[:idx]), y0, w, row_h)
        pdf.set_xy(x0, y0 + row_h)

    pdf.ln(5)
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(138, 6, f"Prepared by: {meta.get('teacher', '')}   Sign: ___________________   Date: ___________", border=0)
    pdf.cell(139, 6, "Checked by Deputy Principal: ___________________   Sign: ___________________   Stamp:", border=0)

    out = pdf.output(dest="S")
    return bytes(out) if isinstance(out, (bytes, bytearray)) else out.encode("latin-1")

def build_scheme_docx_bytes(df: pd.DataFrame, meta: dict) -> bytes:
    doc = Document()
    section = doc.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width = Inches(11.69)
    section.page_height = Inches(8.27)
    section.left_margin = Inches(0.4)
    section.right_margin = Inches(0.4)
    section.top_margin = Inches(0.4)
    section.bottom_margin = Inches(0.4)

    title = doc.add_heading(f"{str(meta.get('school', 'SCHOOL')).upper()} - SCHEME OF WORK", level=1)
    title.alignment = 1
    p = doc.add_paragraph(
        f"Curriculum: {meta.get('curriculum', 'CBC')}  |  Grade/Form: {meta.get('grade')}  |  "
        f"Subject: {meta.get('subject')}  |  Term: {meta.get('term')}  |  Year: {meta.get('year')}  |  "
        f"Teacher: {meta.get('teacher')}"
    )
    p.alignment = 1

    cols = list(df.columns)
    table = doc.add_table(rows=1, cols=len(cols))
    table.style = "Table Grid"

    for i, col in enumerate(cols):
        cell = table.rows[0].cells[i]
        cell.text = str(col)
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.size = Pt(8)

    for _, row in df.iterrows():
        row_cells = table.add_row().cells
        for i, col in enumerate(cols):
            row_cells[i].text = str(row.get(col, ""))
            for run in row_cells[i].paragraphs[0].runs:
                run.font.size = Pt(8)

    doc.add_paragraph("")
    sign_p = doc.add_paragraph(
        f"Prepared by: {meta.get('teacher', '')}   Sign: ___________________     |     "
        "Checked by Deputy Principal: ___________________   Sign & Stamp: ___________________"
    )
    for run in sign_p.runs:
        run.bold = True
        run.font.size = Pt(9)

    buf = BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.getvalue()
# =========================================================
# PART 3: UI COMPONENTS, TOP UP FOR ANOTHER & MAIN PORTAL
# =========================================================

def render_topup_for_another_user(key_prefix: str = "gift"):
    st.subheader("🎁 Top Up Wallet for Another Teacher")
    st.caption("Enter the recipient's username or registered phone number, confirm their name, and pay via M-Pesa.")

    recipient_query = st.text_input(
        "Recipient Username or Registered Phone *",
        placeholder="e.g. jmwangi or 0712345678",
        key=f"{key_prefix}_recipient_lookup",
    )

    verified_user = None
    if recipient_query.strip():
        conn = get_db_connection()
        try:
            verified_user = lookup_recipient_account(conn, recipient_query)
        finally:
            conn.close()

        if verified_user:
            st.success(
                f"✅ Recipient Found: **{verified_user['display_name']}** "
                f"(`@{verified_user['username']}`)"
            )
        else:
            st.warning("⚠️ No matching teacher account found. Check the username or phone number before paying.")

    payer_phone = st.text_input(
        "Payer M-Pesa Phone Number (receives PIN prompt) *",
        placeholder="2547XXXXXXXX or 07XXXXXXXX",
        key=f"{key_prefix}_payer_phone",
    )
    amount = st.number_input(
        "Amount (KES) *",
        min_value=10,
        max_value=150000,
        value=100,
        step=10,
        key=f"{key_prefix}_amount",
    )

    if st.button("Send M-Pesa Prompt for Recipient", type="primary", use_container_width=True, key=f"{key_prefix}_send_btn"):
        if not verified_user:
            st.error("Please enter a valid recipient username or registered phone number first.")
            return

        target_username = verified_user["username"]
        ok, checkout_id = initiate_stk_push(
            username=target_username,
            phone_number=payer_phone,
            amount=int(amount),
            account_ref=f"GIFT-{target_username[:7].upper()}",
        )
        if ok:
            st.session_state[f"{key_prefix}_checkout_id"] = checkout_id
            st.success(
                f"📲 PIN prompt sent to **{normalize_ke_phone(payer_phone)}** for **KES {int(amount):,}**.\n\n"
                f"Once PIN is entered, **@{target_username}**'s wallet will be credited automatically."
            )
        else:
            st.error(f"STK Push failed: {checkout_id}")

    if st.session_state.get(f"{key_prefix}_checkout_id"):
        if st.button("✅ Verify Recipient Top-Up Now", use_container_width=True, key=f"{key_prefix}_verify_btn"):
            v_ok, v_msg = query_and_verify_stk_payment(st.session_state[f"{key_prefix}_checkout_id"])
            if v_ok:
                st.success(v_msg)
                st.session_state.pop(f"{key_prefix}_checkout_id", None)
                st.rerun()
            else:
                st.info(v_msg)


# Initialize database tables on startup
init_database()

if "user" not in st.session_state:
    st.session_state["user"] = None


# =========================================================
# AUTHENTICATION SCREEN (SIGN IN / REGISTER / GIFT TOP-UP)
# =========================================================
if not st.session_state["user"]:
    st.title("📚 ElimuGo — Kenya Schemes of Work Portal")
    st.caption("CBC / CBE & 8-4-4 Schemes of Work • Populate Free, Preview & Edit Dates, Pay Once to Download")

    tab_login, tab_reg, tab_gift = st.tabs([
        "🔐 Sign In",
        "📝 Create Teacher Account",
        "🎁 Top Up for a Teacher",
    ])

    with tab_login:
        login_id = st.text_input("Username or Phone Number", key="login_id")
        login_pw = st.text_input("Password", type="password", key="login_pw")
        if st.button("Sign In", type="primary", use_container_width=True):
            user_data = authenticate_user(login_id, login_pw)
            if user_data:
                st.session_state["user"] = user_data
                st.rerun()
            else:
                st.error("Invalid username/phone or password.")

    with tab_reg:
        reg_name = st.text_input("Full Name (e.g. Tr. Jane Mwangi)", key="reg_name")
        reg_user = st.text_input("Username (no spaces, e.g. jmwangi) *", key="reg_user")
        reg_phone = st.text_input("M-Pesa Phone Number (e.g. 0712345678) *", key="reg_phone")
        reg_pw = st.text_input("Password *", type="password", key="reg_pw")
        if st.button("Register Account", type="primary", use_container_width=True):
            ok, msg = register_user(reg_user, reg_name, reg_phone, reg_pw)
            if ok:
                st.success(f"✅ {msg}")
            else:
                st.error(msg)

    with tab_gift:
        render_topup_for_another_user(key_prefix="public_gift")

    st.stop()


# =========================================================
# LOGGED-IN PORTAL
# =========================================================
user = st.session_state["user"]
current_user = user["username"]
current_role = user.get("role", "teacher")
current_full_name = user.get("full_name", current_user)
current_phone = user.get("phone_number", "")

# --- SIDEBAR: WALLET, M-PESA STK PUSH & TOP UP FOR ANOTHER ---
with st.sidebar:
    st.markdown(f"### 👤 {current_full_name}")
    st.caption(f"`@{current_user}` • Role: **{current_role.upper()}**")

    conn = get_db_connection()
    try:
        live_balance = get_live_wallet_balance(conn, current_user)
    finally:
        conn.close()

    st.metric("Wallet Balance (KES)", f"{live_balance:,.2f}")

    with st.expander("💳 Top Up My Wallet (M-Pesa)", expanded=(live_balance < SCHEME_COST_KES)):
        sb_phone = st.text_input(
            "M-Pesa Phone Number *",
            value=current_phone,
            placeholder="2547XXXXXXXX or 07XXXXXXXX",
            key="sb_stk_phone",
        )
        sb_amt = st.number_input("Amount (KES) *", min_value=10, value=100, step=10, key="sb_stk_amt")

        if st.button("Send M-Pesa Prompt", type="primary", use_container_width=True):
            ok, checkout_id = initiate_stk_push(
                username=current_user,
                phone_number=sb_phone,
                amount=int(sb_amt),
                account_ref="ELIMUGO",
            )
            if ok:
                st.session_state["sb_checkout_id"] = checkout_id
                st.success("📲 PIN prompt sent! Enter your M-Pesa PIN on your phone.")
            else:
                st.error(f"STK Push failed: {checkout_id}")

        col_v1, col_v2 = st.columns(2)
        with col_v1:
            if st.session_state.get("sb_checkout_id"):
                if st.button("✅ Verify Paid", use_container_width=True):
                    v_ok, v_msg = query_and_verify_stk_payment(st.session_state["sb_checkout_id"])
                    if v_ok:
                        st.success(v_msg)
                        st.session_state.pop("sb_checkout_id", None)
                        st.rerun()
                    else:
                        st.info(v_msg)
        with col_v2:
            if st.button("🔄 Refresh", use_container_width=True):
                st.rerun()

    with st.expander("🎁 Top Up for Another Teacher"):
        render_topup_for_another_user(key_prefix="sb_gift")

    st.divider()
    if st.button("Sign Out", use_container_width=True):
        st.session_state["user"] = None
        st.session_state.pop("active_scheme", None)
        st.rerun()


# --- MAIN WORKSPACE TABS ---
nav_tabs = ["⚡ Generate Scheme of Work", "📂 My Paid Schemes"]
if current_role == "superadmin":
    nav_tabs.append("🛠️ Superadmin Control Center")

tabs = st.tabs(nav_tabs)

# =========================================================
# TAB 1: POPULATE FIRST -> PAY ONCE TO UNLOCK -> EDIT & DOWNLOAD
# =========================================================
with tabs[0]:
    st.header("⚡ Generate Scheme of Work")
    st.caption(
        f"Populate your scheme for free, preview & edit dates, and pay **KES {SCHEME_COST_KES:,.0f}** once "
        "to unlock unlimited PDF & editable Word downloads."
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        curriculum = st.selectbox("Curriculum", ["CBC", "8-4-4"])
        school_name = st.text_input("School Name", value="Elimu Academy")
    with c2:
        grade = st.selectbox(
            "Grade / Form",
            ["Grade 4", "Grade 5", "Grade 6", "Grade 7", "Grade 8", "Grade 9", "Grade 10", "Form 3", "Form 4"],
        )
        teacher_name = st.text_input("Teacher Name", value=current_full_name)
    with c3:
        subject = st.text_input("Subject / Learning Area", value="Mathematics")
        term = st.selectbox("Term", ["1", "2", "3"])
    with c4:
        year_val = st.number_input("Year", min_value=2024, max_value=2035, value=2026)
        start_dt = st.date_input("Term Opening Date", value=date.today())

    c5, c6, c7, c8 = st.columns(4)
    with c5:
        weeks_count = st.number_input("Number of Weeks", min_value=1, max_value=16, value=12)
    with c6:
        lessons_pw = st.number_input("Lessons per Week", min_value=1, max_value=10, value=5)
    with c7:
        textbook = st.text_input("Course Book Title", value="KLB Top Scholar")
    with c8:
        start_pg = st.number_input("Starting Page", min_value=1, max_value=500, value=1)

    if st.button("⚡ Populate Scheme of Work", type="primary", use_container_width=True):
        scheme_title = f"{grade} {subject} - Term {term} ({year_val})"
        meta_dict = {
            "curriculum": curriculum,
            "school": school_name,
            "teacher": teacher_name,
            "grade": grade,
            "subject": subject,
            "term": term,
            "year": year_val,
        }
        generated_df = build_scheme_of_work(
            curriculum=curriculum,
            grade=grade,
            subject=subject,
            term=term,
            start_date=start_dt,
            weeks=int(weeks_count),
            lessons_per_week=int(lessons_pw),
            textbook_title=textbook,
            start_page=int(start_pg),
        )

        auto_free = current_role == "superadmin" or SCHEME_COST_KES <= 0
        saved_id = None
        if auto_free:
            conn = get_db_connection()
            try:
                _, _, saved_id = charge_and_save_scheme(
                    conn=conn,
                    username=current_user,
                    role=current_role,
                    cost=0.0,
                    scheme_title=scheme_title,
                    meta_dict=meta_dict,
                    scheme_df=generated_df,
                )
            finally:
                conn.close()

        st.session_state["active_scheme"] = {
            "id": saved_id,
            "title": scheme_title,
            "meta": meta_dict,
            "df": generated_df,
            "is_paid": auto_free,
        }
        st.rerun()

    # RENDER ACTIVE SCHEME (LOCKED DRAFT OR UNLOCKED FULL EDITOR)
    active = st.session_state.get("active_scheme")
    if active:
        st.divider()
        st.subheader(f"📋 {active['title']}")

        if active.get("is_paid"):
            st.caption("✏️ Edit any date or cell below, or click **+** at the bottom of the table to add additional dates/lessons.")
            edited_df = st.data_editor(
                active["df"],
                num_rows="dynamic",
                use_container_width=True,
                key="paid_scheme_editor",
            )
            st.session_state["active_scheme"]["df"] = edited_df

            if active.get("id"):
                if st.button("💾 Save Date & Table Edits", use_container_width=True):
                    conn = get_db_connection()
                    try:
                        s_ok, s_msg = update_saved_scheme_rows(conn, active["id"], current_user, edited_df)
                    finally:
                        conn.close()
                    if s_ok:
                        st.success(f"✅ {s_msg}")
                    else:
                        st.error(s_msg)

            file_base = safe_filename(active["title"])
            pdf_bytes = build_scheme_pdf_bytes(edited_df, active["meta"])
            docx_bytes = build_scheme_docx_bytes(edited_df, active["meta"])

            dl1, dl2 = st.columns(2)
            with dl1:
                st.download_button(
                    "📄 Download Printable PDF",
                    data=pdf_bytes,
                    file_name=f"{file_base}.pdf",
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True,
                )
            with dl2:
                st.download_button(
                    "📝 Download Editable Word (.docx)",
                    data=docx_bytes,
                    file_name=f"{file_base}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True,
                )

        else:
            st.info(
                "👀 **Preview (First 3 Rows)** — Edit dates below or unlock once to view all weeks, "
                "add extra dates, and download PDF & Word files."
            )
            preview_edited = st.data_editor(
                active["df"].head(3),
                num_rows="dynamic",
                use_container_width=True,
                key="draft_scheme_editor",
            )
            if len(preview_edited) > 0:
                remaining = active["df"].iloc[3:].copy()
                st.session_state["active_scheme"]["df"] = pd.concat([preview_edited, remaining], ignore_index=True)

            conn = get_db_connection()
            try:
                bal = get_live_wallet_balance(conn, current_user)
            finally:
                conn.close()

            shortfall = max(0.0, SCHEME_COST_KES - bal)
            st.warning(
                f"🔒 **Downloads Locked** | Scheme Fee: **KES {SCHEME_COST_KES:,.2f}** | "
                f"Your Wallet Balance: **KES {bal:,.2f}**"
            )

            if bal >= SCHEME_COST_KES:
                if st.button(
                    f"🔓 Pay KES {SCHEME_COST_KES:,.2f} from Wallet & Unlock Downloads",
                    type="primary",
                    use_container_width=True,
                ):
                    conn = get_db_connection()
                    try:
                        ok, msg, saved_id = charge_and_save_scheme(
                            conn=conn,
                            username=current_user,
                            role=current_role,
                            cost=SCHEME_COST_KES,
                            scheme_title=active["title"],
                            meta_dict=active["meta"],
                            scheme_df=st.session_state["active_scheme"]["df"],
                        )
                    finally:
                        conn.close()

                    if ok:
                        st.session_state["active_scheme"]["is_paid"] = True
                        st.session_state["active_scheme"]["id"] = saved_id
                        st.success(f"✅ {msg}")
                        st.rerun()
                    else:
                        st.error(msg)
            else:
                st.markdown(f"### 📲 Top Up & Unlock via M-Pesa (Minimum KES {int(shortfall):,})")
                p1, p2 = st.columns([2, 1])
                with p1:
                    stk_phone = st.text_input(
                        "M-Pesa Phone Number (yours or someone paying for you)",
                        value=current_phone,
                        placeholder="2547XXXXXXXX or 07XXXXXXXX",
                        key="inline_unlock_phone",
                    )
                with p2:
                    topup_amt = st.number_input(
                        "Amount (KES)",
                        min_value=int(max(10, shortfall)),
                        value=int(max(SCHEME_COST_KES, shortfall)),
                        step=10,
                        key="inline_unlock_amt",
                    )

                if st.button("Send M-Pesa PIN Prompt to Unlock", type="primary", use_container_width=True):
                    ok, checkout_id = initiate_stk_push(
                        username=current_user,
                        phone_number=stk_phone,
                        amount=int(topup_amt),
                        account_ref="ELIMUGO",
                    )
                    if ok:
                        st.session_state["inline_checkout_id"] = checkout_id
                        st.success(
                            "📲 PIN prompt sent! Enter your M-Pesa PIN on your phone, then tap "
                            "**Verify Payment & Unlock Downloads Now**."
                        )
                    else:
                        st.error(f"STK Push failed: {checkout_id}")

                if st.session_state.get("inline_checkout_id"):
                    if st.button("✅ Verify Payment & Unlock Downloads Now", type="primary", use_container_width=True):
                        v_ok, v_msg = query_and_verify_stk_payment(st.session_state["inline_checkout_id"])
                        if not v_ok:
                            st.info(v_msg)
                        else:
                            st.session_state.pop("inline_checkout_id", None)
                            conn = get_db_connection()
                            try:
                                c_ok, c_msg, saved_id = charge_and_save_scheme(
                                    conn=conn,
                                    username=current_user,
                                    role=current_role,
                                    cost=SCHEME_COST_KES,
                                    scheme_title=active["title"],
                                    meta_dict=active["meta"],
                                    scheme_df=st.session_state["active_scheme"]["df"],
                                )
                            finally:
                                conn.close()

                            if c_ok:
                                st.session_state["active_scheme"]["is_paid"] = True
                                st.session_state["active_scheme"]["id"] = saved_id
                                st.success(f"🎉 {c_msg}")
                                st.rerun()
                            else:
                                st.error(c_msg)


# =========================================================
# TAB 2: MY PREVIOUSLY PAID SCHEMES (FREE RE-DOWNLOADS)
# =========================================================
with tabs[1]:
    st.header("📂 My Paid Schemes")
    st.caption("All schemes you have unlocked stay saved here for unlimited editing and PDF/Word re-downloads.")

    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, scheme_title, meta_json, rows_json, amount_paid, created_at
                FROM saved_schemes
                WHERE username = %s
                ORDER BY created_at DESC
                LIMIT 50;
                """,
                (current_user,),
            )
            paid_list = cur.fetchall()
    finally:
        conn.close()

    if not paid_list:
        st.info("You haven't unlocked any schemes yet. Populate a scheme in the first tab to get started.")
    else:
        for item in paid_list:
            with st.container(border=True):
                c_info, c_btn = st.columns([3, 1])
                with c_info:
                    st.markdown(f"**{item['scheme_title']}**")
                    st.caption(
                        f"Saved: {item['created_at'].strftime('%d %b %Y, %H:%M')} • "
                        f"Paid: KES {float(item['amount_paid']):,.2f}"
                    )
                with c_btn:
                    if st.button("Open & Download", key=f"open_saved_{item['id']}", use_container_width=True):
                        st.session_state["active_scheme"] = {
                            "id": item["id"],
                            "title": item["scheme_title"],
                            "meta": item["meta_json"],
                            "df": pd.DataFrame(item["rows_json"]),
                            "is_paid": True,
                        }
                        st.success("Loaded! Switch to the **Generate Scheme of Work** tab to edit or download.")


# =========================================================
# TAB 3: SUPERADMIN CONTROL CENTER
# =========================================================
if current_role == "superadmin":
    with tabs[2]:
        st.header("🛠️ Superadmin Control Center")
        sa_t1, sa_t2, sa_t3 = st.tabs(["📊 M-Pesa Transactions", "💰 Wallets & Ledger", "👥 Registered Users"])

        conn = get_db_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM mpesa_transactions ORDER BY created_at DESC LIMIT 50;")
                txs = cur.fetchall()
                cur.execute("SELECT * FROM user_wallets ORDER BY balance DESC LIMIT 50;")
                wallets = cur.fetchall()
                cur.execute("SELECT * FROM wallet_ledger ORDER BY created_at DESC LIMIT 50;")
                ledger = cur.fetchall()
                cur.execute("SELECT id, username, full_name, phone_number, role, created_at FROM portal_users ORDER BY created_at DESC;")
                users_list = cur.fetchall()
        finally:
            conn.close()

        with sa_t1:
            st.subheader("Recent M-Pesa STK Transactions")
            st.dataframe(pd.DataFrame(txs) if txs else pd.DataFrame(), use_container_width=True)

        with sa_t2:
            st.subheader("Live User Wallets")
            st.dataframe(pd.DataFrame(wallets) if wallets else pd.DataFrame(), use_container_width=True)
            st.subheader("Audit Ledger (Credits & Debits)")
            st.dataframe(pd.DataFrame(ledger) if ledger else pd.DataFrame(), use_container_width=True)

        with sa_t3:
            st.subheader("Portal Users")
            st.dataframe(pd.DataFrame(users_list) if users_list else pd.DataFrame(), use_container_width=True)
