import io
import os
import random
import hashlib
import secrets
import base64
from datetime import datetime
import requests
import pandas as pd
import streamlit as st
import psycopg2
from psycopg2.extras import RealDictCursor, execute_values

try:
    from fpdf import FPDF
    HAS_FPDF = True
except ImportError:
    FPDF = object
    HAS_FPDF = False

from docx import Document
from docx.shared import Inches, Pt
from docx.enum.section import WD_ORIENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from syllabus_seeder import (
    CBC_LEVEL_SUBJECT_MAP,
    EIGHT_FOUR_FOUR_PRIMARY_SUBJECTS,
    EIGHT_FOUR_FOUR_SECONDARY_SUBJECTS,
    seed_all_syllabus_entries,
)


def get_secret(key: str, default=None):
    val = os.getenv(key)
    if val:
        return val
    try:
        return st.secrets.get(key, default)
    except Exception:
        return default


st.set_page_config(page_title="Kenya Schemes of Work Portal", layout="wide")

# ==============================================================================
# 0. CONSTANTS, PAYMENT SETTINGS & CURRICULUM CONFIGURATIONS (CBC/CBE & 8-4-4)
# ==============================================================================
SCHEME_DOWNLOAD_FEE_KES = 25.0
DEFAULT_ABSA_PAYBILL = "303030"
DEFAULT_ABSA_ACCOUNT = "Hcl6#"
DEFAULT_ADMIN_PHONE = "254704470022"

CURRICULUM_OPTIONS = ["CBC / CBE", "8-4-4"]

CBC_GRADES = [
    "PP1", "PP2",
    "Grade 1", "Grade 2", "Grade 3",
    "Grade 4", "Grade 5", "Grade 6",
    "Grade 7", "Grade 8", "Grade 9",
    "Grade 10", "Grade 11", "Grade 12",
]

EIGHT_FOUR_FOUR_FORMS = [
    "Standard 1", "Standard 2", "Standard 3", "Standard 4",
    "Standard 5", "Standard 6", "Standard 7", "Standard 8",
    "Form 1", "Form 2", "Form 3", "Form 4",
]

ALL_LEVELS = CBC_GRADES + EIGHT_FOUR_FOUR_FORMS

EIGHT_FOUR_FOUR_ALL_SUBJECTS = sorted(set(
    EIGHT_FOUR_FOUR_PRIMARY_SUBJECTS + EIGHT_FOUR_FOUR_SECONDARY_SUBJECTS
))

CBC_ALL_LEARNING_AREAS = sorted({
    subj for subjects in CBC_LEVEL_SUBJECT_MAP.values() for subj in subjects
})

COMMON_LEARNING_AREAS = sorted(set(CBC_ALL_LEARNING_AREAS + EIGHT_FOUR_FOUR_ALL_SUBJECTS))


def get_subjects_for_level(curriculum: str, grade: str) -> list[str]:
    if curriculum == "8-4-4":
        if grade.startswith("Standard"):
            return EIGHT_FOUR_FOUR_PRIMARY_SUBJECTS
        return EIGHT_FOUR_FOUR_SECONDARY_SUBJECTS
    return CBC_LEVEL_SUBJECT_MAP.get(grade, CBC_ALL_LEARNING_AREAS)


def get_level_badge(curriculum: str, grade: str) -> str:
    if curriculum == "8-4-4":
        if grade.startswith("Standard"):
            return "8-4-4 Primary (Std 1-8)"
        if grade.startswith("Form"):
            return "8-4-4 Secondary (Form 1-4)"
        return "8-4-4 System"
    if grade in {"PP1", "PP2"}:
        return "Early Years: Pre-Primary (PP1-PP2)"
    if grade in {"Grade 1", "Grade 2", "Grade 3"}:
        return "Lower Primary (Grades 1-3)"
    if grade in {"Grade 4", "Grade 5", "Grade 6"}:
        return "Upper Primary (Grades 4-6)"
    if grade in {"Grade 7", "Grade 8", "Grade 9"}:
        return "Junior School (Grades 7-9)"
    if grade in {"Grade 10", "Grade 11", "Grade 12"}:
        return "Senior School Pathways (Grades 10-12)"
    return "CBC / CBE Level"


# ==============================================================================
# 1. DATABASE CONNECTION & SCHEMA INITIALIZATION
# ==============================================================================
def get_db_conn():
    db_url = get_secret("DATABASE_URL")
    if not db_url:
        raise ValueError("DATABASE_URL is not set in environment variables or secrets.toml.")
    return psycopg2.connect(db_url, cursor_factory=RealDictCursor)


def init_all_tables():
    conn = get_db_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS cbe_teachers (
                    id SERIAL PRIMARY KEY,
                    school_id INT DEFAULT 1,
                    full_name TEXT NOT NULL,
                    phone_number TEXT UNIQUE NOT NULL,
                    email TEXT DEFAULT '',
                    tsc_number TEXT DEFAULT '',
                    school_name TEXT NOT NULL,
                    assigned_grades TEXT DEFAULT '',
                    assigned_learning_areas TEXT DEFAULT '',
                    wallet_balance_kes NUMERIC(10, 2) DEFAULT 0.00,
                    password_hash TEXT NOT NULL,
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT NOW()
                );
            """)
            cur.execute("ALTER TABLE cbe_teachers ADD COLUMN IF NOT EXISTS assigned_grades TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_teachers ADD COLUMN IF NOT EXISTS assigned_learning_areas TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_teachers ADD COLUMN IF NOT EXISTS wallet_balance_kes NUMERIC(10, 2) DEFAULT 0.00;")

            cur.execute("""
                CREATE TABLE IF NOT EXISTS cbe_wallet_ledger (
                    id SERIAL PRIMARY KEY,
                    teacher_id INT NOT NULL REFERENCES cbe_teachers(id) ON DELETE CASCADE,
                    txn_type TEXT NOT NULL,
                    amount_kes NUMERIC(10, 2) NOT NULL,
                    reference TEXT UNIQUE NOT NULL,
                    description TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT NOW()
                );
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS cbe_payments (
                    id SERIAL PRIMARY KEY,
                    school_id INT DEFAULT 1,
                    payer_name TEXT NOT NULL,
                    admission_or_ref TEXT DEFAULT '',
                    phone_number TEXT NOT NULL,
                    category TEXT NOT NULL,
                    amount_kes NUMERIC(10, 2) NOT NULL,
                    mpesa_code TEXT UNIQUE NOT NULL,
                    payment_date DATE NOT NULL DEFAULT CURRENT_DATE,
                    status TEXT DEFAULT 'CONFIRMED',
                    recorded_by TEXT DEFAULT 'System',
                    created_at TIMESTAMP DEFAULT NOW()
                );
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS cbe_stk_requests (
                    id SERIAL PRIMARY KEY,
                    teacher_id INT NOT NULL REFERENCES cbe_teachers(id) ON DELETE CASCADE,
                    checkout_request_id TEXT UNIQUE NOT NULL,
                    merchant_request_id TEXT DEFAULT '',
                    phone_number TEXT NOT NULL,
                    amount_kes NUMERIC(10, 2) NOT NULL,
                    status TEXT DEFAULT 'PENDING',
                    mpesa_receipt TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT NOW()
                );
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS cbe_schemes (
                    id SERIAL PRIMARY KEY,
                    school_id INT DEFAULT 1,
                    teacher_id INT DEFAULT NULL,
                    curriculum TEXT DEFAULT 'CBC / CBE',
                    facilitator_name TEXT NOT NULL,
                    grade TEXT NOT NULL,
                    learning_area TEXT NOT NULL,
                    term TEXT NOT NULL,
                    year INT NOT NULL,
                    week INT NOT NULL,
                    lesson INT NOT NULL,
                    strand TEXT NOT NULL,
                    sub_strand TEXT NOT NULL,
                    learning_outcomes TEXT NOT NULL,
                    key_inquiry_q TEXT DEFAULT '',
                    learning_experiences TEXT DEFAULT '',
                    core_comp_values_pcis TEXT DEFAULT '',
                    learning_resources TEXT DEFAULT '',
                    coursebook_1 TEXT DEFAULT '',
                    coursebook_2 TEXT DEFAULT '',
                    coursebook_3 TEXT DEFAULT '',
                    reference_pages TEXT DEFAULT '',
                    assessment_methods TEXT DEFAULT '',
                    reflection TEXT DEFAULT '',
                    is_covered BOOLEAN DEFAULT FALSE,
                    carried_from_term TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT NOW()
                );
            """)
            cur.execute("ALTER TABLE cbe_schemes ADD COLUMN IF NOT EXISTS teacher_id INT DEFAULT NULL;")
            cur.execute("ALTER TABLE cbe_schemes ADD COLUMN IF NOT EXISTS curriculum TEXT DEFAULT 'CBC / CBE';")
            cur.execute("ALTER TABLE cbe_schemes ADD COLUMN IF NOT EXISTS core_comp_values_pcis TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_schemes ADD COLUMN IF NOT EXISTS coursebook_1 TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_schemes ADD COLUMN IF NOT EXISTS coursebook_2 TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_schemes ADD COLUMN IF NOT EXISTS coursebook_3 TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_schemes ADD COLUMN IF NOT EXISTS reference_pages TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_schemes ADD COLUMN IF NOT EXISTS is_covered BOOLEAN DEFAULT FALSE;")
            cur.execute("ALTER TABLE cbe_schemes ADD COLUMN IF NOT EXISTS carried_from_term TEXT DEFAULT '';")

            cur.execute("""
                CREATE TABLE IF NOT EXISTS cbe_curriculum_bank (
                    id SERIAL PRIMARY KEY,
                    curriculum TEXT DEFAULT 'CBC / CBE',
                    grade TEXT NOT NULL,
                    learning_area TEXT NOT NULL,
                    seq_order INT DEFAULT 1,
                    strand TEXT NOT NULL,
                    sub_strand TEXT NOT NULL,
                    learning_outcomes TEXT NOT NULL,
                    key_inquiry_q TEXT DEFAULT '',
                    learning_experiences TEXT DEFAULT '',
                    core_comp_values_pcis TEXT DEFAULT '',
                    learning_resources TEXT DEFAULT '',
                    coursebook_1 TEXT DEFAULT '',
                    coursebook_2 TEXT DEFAULT '',
                    coursebook_3 TEXT DEFAULT '',
                    reference_pages TEXT DEFAULT '',
                    assessment_methods TEXT DEFAULT '',
                    UNIQUE (curriculum, grade, learning_area, strand, sub_strand)
                );
            """)
            cur.execute("ALTER TABLE cbe_curriculum_bank ADD COLUMN IF NOT EXISTS curriculum TEXT DEFAULT 'CBC / CBE';")
            cur.execute("ALTER TABLE cbe_curriculum_bank ADD COLUMN IF NOT EXISTS seq_order INT DEFAULT 1;")
            cur.execute("ALTER TABLE cbe_curriculum_bank ADD COLUMN IF NOT EXISTS core_comp_values_pcis TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_curriculum_bank ADD COLUMN IF NOT EXISTS coursebook_1 TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_curriculum_bank ADD COLUMN IF NOT EXISTS coursebook_2 TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_curriculum_bank ADD COLUMN IF NOT EXISTS coursebook_3 TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_curriculum_bank ADD COLUMN IF NOT EXISTS reference_pages TEXT DEFAULT '';")

            cur.execute("SELECT COUNT(*) AS cnt FROM cbe_curriculum_bank;")
            if cur.fetchone()["cnt"] == 0:
                seed_all_syllabus_entries(conn)
        conn.commit()
    finally:
        conn.close()


# ==============================================================================
# 2. AUTH, M-PESA DARAJA STK PUSH, AFRICA'S TALKING SMS OTP & HELPERS
# ==============================================================================
def hash_password(password: str) -> str:
    clean_pw = password.strip()
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", clean_pw.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return f"{salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, expected_hex = stored_hash.split("$", 1)
        for candidate in (password, password.strip()):
            dk = hashlib.pbkdf2_hmac("sha256", candidate.encode("utf-8"), salt.encode("utf-8"), 120_000)
            if secrets.compare_digest(dk.hex(), expected_hex):
                return True
        return False
    except Exception:
        return False


def _daraja_base_url() -> str:
    env = str(get_secret("MPESA_ENV", "production")).strip().lower()
    return "https://safaricom.co.ke" if env == "sandbox" else "https://safaricom.co.ke"


def get_mpesa_access_token() -> tuple[str | None, str]:
    key = get_secret("MPESA_CONSUMER_KEY")
    secret = get_secret("MPESA_CONSUMER_SECRET")
    if not key or not secret:
        return None, "MPESA_CONSUMER_KEY or MPESA_CONSUMER_SECRET not configured."
    try:
        url = f"{_daraja_base_url()}/oauth/v1/generate?grant_type=client_credentials"
        resp = requests.get(url, auth=(key, secret), timeout=12)
        if resp.status_code == 200:
            return resp.json().get("access_token"), ""
        return None, f"Daraja Auth HTTP {resp.status_code}: {resp.text}"
    except Exception as e:
        return None, f"Daraja Auth failed: {e}"


def initiate_stk_push(phone_254: str, amount_kes: float, account_ref: str) -> tuple[bool, dict | str]:
    token, err = get_mpesa_access_token()
    if not token:
        return False, err

    shortcode = str(get_secret("MPESA_SHORTCODE", DEFAULT_ABSA_PAYBILL)).strip()
    passkey = str(get_secret("MPESA_PASSKEY", "")).strip()
    callback_url = str(get_secret("MPESA_CALLBACK_URL", "https://example.com")).strip()

    if not passkey:
        return False, "MPESA_PASSKEY is not configured in environment variables."

    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    password_b64 = base64.b64encode(f"{shortcode}{passkey}{timestamp}".encode("utf-8")).decode("utf-8")

    payload = {
        "BusinessShortCode": shortcode,
        "Password": password_b64,
        "Timestamp": timestamp,
        "TransactionType": "CustomerPayBillOnline",
        "Amount": int(round(float(amount_kes))),
        "PartyA": phone_254,
        "PartyB": shortcode,
        "PhoneNumber": phone_254,
        "CallBackURL": callback_url,
        "AccountReference": account_ref[:12],
        "TransactionDesc": "WalletTopUp",
    }
    try:
        url = f"{_daraja_base_url()}/mpesa/stkpush/v1/processrequest"
        resp = requests.post(
            url,
            json=payload,
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            timeout=15,
        )
        data = resp.json()
        if resp.status_code == 200 and str(data.get("ResponseCode")) == "0":
            return True, data
        return False, data.get("errorMessage") or data.get("ResponseDescription") or str(data)
    except Exception as e:
        return False, f"STK Push request error: {e}"


def query_stk_push_status(checkout_request_id: str) -> tuple[str, str]:
    """Returns (state, detail): state is 'PAID', 'PENDING', or 'FAILED'."""
    token, err = get_mpesa_access_token()
    if not token:
        return "PENDING", err

    shortcode = str(get_secret("MPESA_SHORTCODE", DEFAULT_ABSA_PAYBILL)).strip()
    passkey = str(get_secret("MPESA_PASSKEY", "")).strip()
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    password_b64 = base64.b64encode(f"{shortcode}{passkey}{timestamp}".encode("utf-8")).decode("utf-8")

    payload = {
        "BusinessShortCode": shortcode,
        "Password": password_b64,
        "Timestamp": timestamp,
        "CheckoutRequestID": checkout_request_id,
    }
    try:
        url = f"{_daraja_base_url()}/mpesa/stkpushquery/v1/query"
        resp = requests.post(
            url,
            json=payload,
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            timeout=15,
        )
        data = resp.json()
        res_code = str(data.get("ResultCode", ""))
        res_desc = data.get("ResultDesc", "")
        if res_code == "0":
            return "PAID", res_desc or "Payment confirmed."
        if res_code in {"1032", "1037", "1", "2001"}:
            return "FAILED", res_desc or "Payment cancelled or failed."
        return "PENDING", res_desc or "Awaiting M-Pesa PIN confirmation..."
    except Exception as e:
        return "PENDING", f"Verification check retrying: {e}"


def credit_teacher_wallet_atomic(
    teacher: dict,
    amount_kes: float,
    reference_code: str,
    sender_phone: str,
    category: str,
    description: str,
    checkout_request_id: str | None = None,
) -> tuple[bool, str, float]:
    conn = get_db_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM cbe_wallet_ledger WHERE reference = %s;", (reference_code,))
            if cur.fetchone():
                return False, "This payment reference has already been credited.", get_teacher_balance(teacher["id"])

            cur.execute(
                """
                INSERT INTO cbe_payments (
                    school_id, payer_name, admission_or_ref, phone_number,
                    category, amount_kes, mpesa_code, status, recorded_by
                ) VALUES (%s,%s,%s,%s,%s,%s,%s,'CONFIRMED',%s)
                ON CONFLICT (mpesa_code) DO NOTHING;
                """,
                (
                    teacher.get("school_id", 1),
                    teacher["full_name"],
                    reference_code,
                    sender_phone or teacher["phone_number"],
                    category,
                    float(amount_kes),
                    reference_code,
                    "Automated System",
                ),
            )
            cur.execute(
                """
                INSERT INTO cbe_wallet_ledger (
                    teacher_id, txn_type, amount_kes, reference, description
                ) VALUES (%s, 'CREDIT', %s, %s, %s);
                """,
                (teacher["id"], float(amount_kes), reference_code, description),
            )
            cur.execute(
                """
                UPDATE cbe_teachers
                SET wallet_balance_kes = COALESCE(wallet_balance_kes, 0) + %s
                WHERE id = %s
                RETURNING wallet_balance_kes;
                """,
                (float(amount_kes), teacher["id"]),
            )
            new_bal = float(cur.fetchone()["wallet_balance_kes"])

            if checkout_request_id:
                cur.execute(
                    "UPDATE cbe_stk_requests SET status = 'PAID', mpesa_receipt = %s WHERE checkout_request_id = %s;",
                    (reference_code, checkout_request_id),
                )
        conn.commit()
        return True, f"Credited KES {amount_kes:,.2f}! New balance: KES {new_bal:,.2f}", new_bal
    finally:
        conn.close()


def send_otp_sms(phone_254: str, otp_code: str) -> tuple[bool, str]:
    msg = f"Elimugo Portal: Your password reset code is {otp_code}. Valid for 10 minutes."

    at_sec = get_secret("africastalking", {})
    if not isinstance(at_sec, dict):
        at_sec = {}

    at_key = at_sec.get("api_key") or get_secret("AT_API_KEY")
    at_user = at_sec.get("username") or get_secret("AT_USERNAME", "Cbcschoolportal")
    sender_id = str(at_sec.get("sender_id") or get_secret("AT_SENDER_ID") or "").strip()

    if not at_key:
        return False, "Africa's Talking AT_API_KEY not found in environment variables or Secrets."

    try:
        if at_user == "sandbox":
            url = "https://api.sandbox." + "africastalking.com"
        else:
            url = "https://api." + "africastalking.com"

        payload = {
            "username": at_user,
            "to": f"+{phone_254}",
            "message": msg,
        }
        if sender_id and at_user != "sandbox":
            payload["from"] = sender_id

        resp = requests.post(
            url,
            data=payload,
            headers={"apiKey": at_key, "Accept": "application/json"},
            timeout=10,
        )
        if resp.status_code in (200, 201):
            data = resp.json()
            recipients = data.get("SMSMessageData", {}).get("Recipients", [])
            if recipients and recipients[0].get("statusCode") in (100, 101, 102):
                return True, "OTP sent via Africa's Talking SMS."
            status_msg = recipients[0].get("status") if recipients else data.get("SMSMessageData", {}).get("Message", "Unknown")
            return False, f"Africa's Talking rejected SMS: {status_msg}"
        return False, f"Africa's Talking HTTP {resp.status_code}: {resp.text}"
    except Exception as e:
        return False, f"SMS request failed: {e}"


def normalize_ke_phone(phone: str) -> str:
    digits = "".join(ch for ch in str(phone) if ch.isdigit())
    if digits.startswith("2540") and len(digits) == 13:
        return "254" + digits[4:]
    if digits.startswith("0") and len(digits) == 10:
        return "254" + digits[1:]
    if len(digits) == 9 and digits[0] in ("7", "1"):
        return "254" + digits
    return digits


def parse_csv_list(raw: str) -> list[str]:
    if not raw:
        return []
    return [item.strip() for item in raw.split(",") if item.strip()]


def clean_txt(val) -> str:
    if val is None:
        return ""
    s = str(val)
    replacements = {
        "\u2013": "-", "\u2014": "-", "\u2018": "'", "\u2019": "'",
        "\u201c": '"', "\u201d": '"', "\u2022": "*", "\u2026": "...",
    }
    for k, v in replacements.items():
        s = s.replace(k, v)
    return s.encode("latin-1", errors="replace").decode("latin-1")


def get_teacher_balance(teacher_id: int) -> float:
    conn = get_db_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT wallet_balance_kes FROM cbe_teachers WHERE id = %s;", (teacher_id,))
            row = cur.fetchone()
            return float(row["wallet_balance_kes"] or 0.0) if row else 0.0
    finally:
        conn.close()


# ==============================================================================
# 3. SCHEME OF WORK PDF & WORD BUILDERS (PAGE NUMBERS, REF PAGES, DEPUTY)
# ==============================================================================
class SchemePDF(FPDF):
    def footer(self):
        self.set_y(-9)
        self.set_font("Helvetica", "I", 7.5)
        self.set_text_color(100, 100, 100)
        self.cell(0, 5, f"Page {self.page_no()} of {{nb}}", align="R")
        self.set_text_color(0, 0, 0)


def _add_docx_page_numbers(paragraph):
    paragraph.alignment = 2
    run_pre = paragraph.add_run("Page ")
    run_pre.font.size = Pt(8.5)

    for field_name, suffix in [("PAGE", " of "), ("NUMPAGES", "")]:
        fld_char1 = OxmlElement("w:fldChar")
        fld_char1.set(qn("w:fldCharType"), "begin")

        instr_text = OxmlElement("w:instrText")
        instr_text.set(qn("xml:space"), "preserve")
        instr_text.text = f" {field_name} "

        fld_char2 = OxmlElement("w:fldChar")
        fld_char2.set(qn("w:fldCharType"), "separate")

        fld_char3 = OxmlElement("w:fldChar")
        fld_char3.set(qn("w:fldCharType"), "end")

        r_fld = paragraph.add_run()
        r_fld.font.size = Pt(8.5)
        r_fld._r.append(fld_char1)
        r_fld._r.append(instr_text)
        r_fld._r.append(fld_char2)
        r_fld._r.append(fld_char3)

        if suffix:
            r_suf = paragraph.add_run(suffix)
            r_suf.font.size = Pt(8.5)


def format_references_cell(r: dict) -> str:
    books = [
        (r.get("coursebook_1") or "").strip(),
        (r.get("coursebook_2") or "").strip(),
        (r.get("coursebook_3") or "").strip(),
    ]
    lines = [f"{i}. {b}" for i, b in enumerate([b for b in books if b], start=1)]
    ref_pg = (r.get("reference_pages") or "").strip()
    if ref_pg:
        lines.append(f"Pages: {ref_pg}")
    return "\n".join(lines)


def build_scheme_pdf(rows: list, meta: dict) -> bytes:
    if not HAS_FPDF:
        raise RuntimeError("fpdf2 is not installed. Add 'fpdf2' to requirements.txt.")

    pdf = SchemePDF(orientation="L", unit="mm", format="A4")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()

    curr = meta.get("curriculum", "CBC / CBE")
    lvl = meta.get("level_badge", "")
    lvl_tag = f" | {lvl.upper()}" if lvl else ""
    is_844 = curr == "8-4-4"
    show_cc = (not is_844) and bool(meta.get("include_cc_col"))

    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 6.5, clean_txt((meta.get("school_name") or "SCHOOL NAME").upper()), ln=True, align="C")

    if meta.get("school_motto"):
        pdf.set_font("Helvetica", "I", 8.5)
        pdf.cell(0, 4.5, clean_txt(meta["school_motto"]), ln=True, align="C")

    if meta.get("dept_name"):
        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(0, 4.8, clean_txt(meta["dept_name"].upper()), ln=True, align="C")

    pdf.set_font("Helvetica", "B", 10.5)
    pdf.cell(
        0, 5.8,
        clean_txt(f"{curr}{lvl_tag} - SCHEME OF WORK: {meta['learning_area'].upper()} ({meta['grade']})"),
        ln=True, align="C",
    )
    pdf.set_font("Helvetica", "", 8.8)
    tsc_txt = f"   |   TSC No: {meta['tsc_number']}" if meta.get("tsc_number") else ""
    pdf.cell(
        0, 5,
        clean_txt(f"Facilitator: {meta['facilitator']}{tsc_txt}   |   Term: {meta['term']}   |   Year: {meta['year']}"),
        ln=True, align="C",
    )

    cb_list = [
        (meta.get("coursebook_1") or "").strip(),
        (meta.get("coursebook_2") or "").strip(),
        (meta.get("coursebook_3") or "").strip(),
    ]
    active_cbs = [f"Bk {i}: {b}" for i, b in enumerate(cb_list, start=1) if b]
    if active_cbs:
        pdf.set_font("Helvetica", "I", 7.8)
        pdf.cell(0, 4.8, clean_txt("References: " + "  |  ".join(active_cbs)), ln=True, align="C")
    pdf.ln(2)

    if is_844:
        headers = [
            "Wk", "Lsn", "Topic", "Sub-Topic", "Specific Objectives",
            "Key Inquiry Qs", "Teaching / Learning Activities", "T/L Aids",
            "References & Page Nos", "Assessment", "Remarks"
        ]
        col_widths = (9, 9, 23, 25, 43, 28, 43, 24, 33, 22, 18)
        aligns = ("C", "C", "L", "L", "L", "L", "L", "L", "L", "L", "L")
    elif show_cc:
        headers = [
            "Wk", "Lsn", "Strand", "Sub-Strand", "Specific Learning Outcomes",
            "Key Inquiry Qs", "Learning Experiences", "Competencies, Values & PCIs",
            "Resources", "References & Page Nos", "Assessment", "Refl."
        ]
        col_widths = (8, 8, 21, 22, 38, 24, 37, 34, 21, 28, 20, 16)
        aligns = ("C", "C", "L", "L", "L", "L", "L", "L", "L", "L", "L", "L")
    else:
        headers = [
            "Wk", "Lsn", "Strand", "Sub-Strand", "Specific Learning Outcomes",
            "Key Inquiry Qs", "Learning Experiences", "Resources",
            "References & Page Nos", "Assessment", "Refl."
        ]
        col_widths = (9, 9, 23, 25, 43, 28, 43, 24, 33, 22, 18)
        aligns = ("C", "C", "L", "L", "L", "L", "L", "L", "L", "L", "L")

    pdf.set_font("Helvetica", size=7.0)
    with pdf.table(col_widths=col_widths, text_align=aligns, line_height=3.9) as table:
        hdr_row = table.row()
        pdf.set_font("Helvetica", "B", 7.0)
        for h in headers:
            hdr_row.cell(clean_txt(h))

        pdf.set_font("Helvetica", "", 7.0)
        for r in rows:
            row = table.row()
            row.cell(clean_txt(r["week"]))
            row.cell(clean_txt(r["lesson"]))
            row.cell(clean_txt(r["strand"]))
            row.cell(clean_txt(r["sub_strand"]))
            row.cell(clean_txt(r["learning_outcomes"]))
            row.cell(clean_txt(r.get("key_inquiry_q", "")))
            row.cell(clean_txt(r.get("learning_experiences", "")))
            if show_cc:
                row.cell(clean_txt(r.get("core_comp_values_pcis", "")))
            row.cell(clean_txt(r.get("learning_resources", "")))
            row.cell(clean_txt(format_references_cell(r)))
            row.cell(clean_txt(r.get("assessment_methods", "")))
            row.cell(clean_txt(r.get("reflection", "")))

    if meta.get("include_signoff", True):
        pdf.ln(6)
        pdf.set_font("Helvetica", "B", 7.5)
        pdf.cell(69, 5, clean_txt(f"Prepared By: {meta['facilitator']}"), border=0)
        pdf.cell(69, 5, "Checked By (HOD): ___________________", border=0)
        pdf.cell(69, 5, "Deputy Principal: ____________________", border=0)
        pdf.cell(70, 5, "Approved By (Principal): ______________", border=0, ln=True)
        pdf.set_font("Helvetica", "", 7.5)
        pdf.cell(69, 5, "Sign & Date: ________________________", border=0)
        pdf.cell(69, 5, "Sign & Date: ________________________", border=0)
        pdf.cell(69, 5, "Sign & Date: ________________________", border=0)
        pdf.cell(70, 5, "Sign & Stamp: _______________________", border=0, ln=True)

    return bytes(pdf.output())


def build_scheme_docx(rows: list, meta: dict) -> bytes:
    doc = Document()
    section = doc.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width, section.page_height = section.page_height, section.page_width
    section.top_margin = section.bottom_margin = Inches(0.45)
    section.left_margin = section.right_margin = Inches(0.45)
    section.footer_distance = Inches(0.25)

    footer_para = section.footer.paragraphs[0]
    _add_docx_page_numbers(footer_para)

    curr = meta.get("curriculum", "CBC / CBE")
    lvl = meta.get("level_badge", "")
    lvl_tag = f" | {lvl.upper()}" if lvl else ""
    is_844 = curr == "8-4-4"
    show_cc = (not is_844) and bool(meta.get("include_cc_col"))

    p = doc.add_paragraph()
    p.alignment = 1
    header_lines = [(meta.get("school_name") or "SCHOOL").upper()]
    if meta.get("school_motto"):
        header_lines.append(meta["school_motto"])
    if meta.get("dept_name"):
        header_lines.append(meta["dept_name"].upper())
    header_lines.append(f"{curr}{lvl_tag} - SCHEME OF WORK: {meta['learning_area']} ({meta['grade']})")

    run = p.add_run("\n".join(header_lines) + "\n")
    run.bold = True
    run.font.size = Pt(11)
    tsc_txt = f"  |  TSC No: {meta['tsc_number']}" if meta.get("tsc_number") else ""
    p.add_run(f"Facilitator: {meta['facilitator']}{tsc_txt}  |  Term: {meta['term']}  |  Year: {meta['year']}")

    if is_844:
        headers = [
            "Wk", "Lsn", "Topic", "Sub-Topic", "Specific Objectives",
            "Key Inquiry Questions", "Teaching / Learning Activities", "T/L Aids",
            "References & Page Nos", "Assessment", "Remarks"
        ]
    elif show_cc:
        headers = [
            "Wk", "Lsn", "Strand", "Sub-Strand", "Specific Learning Outcomes",
            "Key Inquiry Questions", "Learning Experiences", "Competencies, Values & PCIs",
            "Learning Resources", "References & Page Nos", "Assessment", "Reflection"
        ]
    else:
        headers = [
            "Wk", "Lsn", "Strand", "Sub-Strand", "Specific Learning Outcomes",
            "Key Inquiry Questions", "Learning Experiences", "Learning Resources",
            "References & Page Nos", "Assessment", "Reflection"
        ]

    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.style = "Table Grid"
    for i, h in enumerate(headers):
        tbl.rows[0].cells[i].text = h

    for r in rows:
        cells = tbl.add_row().cells
        vals = [
            str(r["week"]),
            str(r["lesson"]),
            r["strand"],
            r["sub_strand"],
            r["learning_outcomes"],
            r.get("key_inquiry_q") or "",
            r.get("learning_experiences") or "",
        ]
        if show_cc:
            vals.append(r.get("core_comp_values_pcis") or "")
        vals.extend([
            r.get("learning_resources") or "",
            format_references_cell(r),
            r.get("assessment_methods") or "",
            r.get("reflection") or "",
        ])
        for i, v in enumerate(vals):
            cells[i].text = v

    if meta.get("include_signoff", True):
        p_foot = doc.add_paragraph()
        run_foot = p_foot.add_run(
            f"\nPrepared By: {meta['facilitator']} (Sign: _________)  |  "
            f"Checked By HOD: ______________ (Sign: _________)  |  "
            f"Deputy Principal: ______________ (Sign: _________)  |  "
            f"Approved By Principal: ______________ (Stamp & Sign)"
        )
        run_foot.font.size = Pt(8.5)

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


# ==============================================================================
# 4. SIDEBAR: MY PROFILE, CHANGE PASSWORD, AUTOMATED STK PUSH & WALLET HISTORY
# ==============================================================================
def render_sidebar_profile_and_wallet(user: dict):
    saved_grades = parse_csv_list(user.get("assigned_grades", ""))
    saved_areas = parse_csv_list(user.get("assigned_learning_areas", ""))
    balance = get_teacher_balance(user["id"])

    absa_paybill = get_secret("ABSA_PAYBILL", DEFAULT_ABSA_PAYBILL)
    absa_acct = get_secret("ABSA_ACCOUNT_NO", DEFAULT_ABSA_ACCOUNT)

    with st.sidebar.container(border=True):
        st.markdown("### My Profile")
        st.markdown(f"**{user['full_name']}**")
        st.caption(
            f"**School:** {user.get('school_name', '-')}\n\n"
            f"**TSC No:** `{user.get('tsc_number') or 'Not set'}`  |  **Phone:** `{user.get('phone_number')}`\n\n"
            f"**Grades / Forms:** {', '.join(saved_grades) if saved_grades else 'None set'}\n\n"
            f"**Subjects / Areas:** {', '.join(saved_areas) if saved_areas else 'None set'}"
        )

        with st.expander("Edit Profile & Subjects"):
            with st.form("edit_profile_form_sb"):
                new_name = st.text_input("Full Name", value=user.get("full_name", ""))
                new_school = st.text_input("School Name", value=user.get("school_name", ""))
                c1, c2 = st.columns(2)
                new_tsc = c1.text_input("TSC Number", value=user.get("tsc_number", ""))
                new_email = c2.text_input("Email", value=user.get("email", ""))

                sel_grades = st.multiselect(
                    "Assigned Grades / Forms",
                    options=ALL_LEVELS,
                    default=[g for g in saved_grades if g in ALL_LEVELS],
                )
                area_options = sorted(set(COMMON_LEARNING_AREAS + saved_areas))
                sel_areas = st.multiselect(
                    "Assigned Learning Areas / Subjects",
                    options=area_options,
                    default=saved_areas,
                )
                custom_area = st.text_input("Other Subject (Optional)", placeholder="e.g. Arabic, KSL")

                if st.form_submit_button("Save Profile", type="primary"):
                    final_areas = list(sel_areas)
                    if custom_area.strip() and custom_area.strip() not in final_areas:
                        final_areas.append(custom_area.strip())

                    conn = get_db_conn()
                    try:
                        with conn.cursor() as cur:
                            cur.execute(
                                """
                                UPDATE cbe_teachers
                                SET full_name = %s, school_name = %s, tsc_number = %s,
                                    email = %s, assigned_grades = %s, assigned_learning_areas = %s
                                WHERE id = %s
                                RETURNING *;
                                """,
                                (
                                    new_name.strip() or user["full_name"],
                                    new_school.strip() or user["school_name"],
                                    new_tsc.strip(),
                                    new_email.strip(),
                                    ", ".join(sel_grades),
                                    ", ".join(final_areas),
                                    user["id"],
                                ),
                            )
                            updated = dict(cur.fetchone())
                        conn.commit()
                        st.session_state["teacher_user"] = updated
                        st.success("Profile updated!")
                        st.rerun()
                    finally:
                        conn.close()

        with st.expander("Change Password"):
            with st.form("change_pw_sb_form", clear_on_submit=True):
                cur_pw = st.text_input("Current Password", type="password")
                new_pw1 = st.text_input("New Password (min 6 chars)", type="password")
                new_pw2 = st.text_input("Confirm New Password", type="password")
                if st.form_submit_button("Update Password"):
                    if not verify_password(cur_pw, user["password_hash"]):
                        st.error("Current password is incorrect.")
                    elif len(new_pw1.strip()) < 6:
                        st.error("New password must be at least 6 characters.")
                    elif new_pw1.strip() != new_pw2.strip():
                        st.error("New passwords do not match.")
                    else:
                        new_hash = hash_password(new_pw1.strip())
                        conn = get_db_conn()
                        try:
                            with conn.cursor() as cur:
                                cur.execute(
                                    "UPDATE cbe_teachers SET password_hash = %s WHERE id = %s;",
                                    (new_hash, user["id"]),
                                )
                            conn.commit()
                            st.session_state["teacher_user"]["password_hash"] = new_hash
                            st.success("Password updated successfully!")
                        finally:
                            conn.close()

    with st.sidebar.container(border=True):
        st.markdown("### Account Wallet")
        st.metric("Available Balance", f"KES {balance:,.2f}")
        st.caption(f"Download Rate: **KES {SCHEME_DOWNLOAD_FEE_KES:.0f}** per scheme / session")

        with st.expander(
            f"Top Up Wallet (M-Pesa / Absa {absa_paybill})",
            expanded=(balance < SCHEME_DOWNLOAD_FEE_KES),
        ):
            tab_stk, tab_manual = st.tabs(["Instant STK Push", "Enter M-Pesa Code"])

            with tab_stk:
                st.caption("Receive an M-Pesa PIN prompt directly on your phone to auto-credit your wallet.")
                with st.form("stk_push_form"):
                    stk_phone = st.text_input(
                        "M-Pesa Phone Number *",
                        value=user.get("phone_number", ""),
                        placeholder="e.g. 0712345678",
                    )
                    stk_amt = st.number_input(
                        "Amount (KES) *",
                        min_value=25.0,
                        max_value=50000.0,
                        value=100.0,
                        step=25.0,
                    )
                    if st.form_submit_button("Send M-Pesa Prompt", type="primary", use_container_width=True):
                        norm_p = normalize_ke_phone(stk_phone)
                        if len(norm_p) != 12 or not norm_p.startswith("254"):
                            st.error("Enter a valid Kenyan M-Pesa number (e.g. 0712345678).")
                        else:
                            ok, res = initiate_stk_push(norm_p, float(stk_amt), absa_acct)
                            if ok:
                                chk_id = res.get("CheckoutRequestID", "")
                                merch_id = res.get("MerchantRequestID", "")
                                conn = get_db_conn()
                                try:
                                    with conn.cursor() as cur:
                                        cur.execute(
                                            """
                                            INSERT INTO cbe_stk_requests (
                                                teacher_id, checkout_request_id, merchant_request_id,
                                                phone_number, amount_kes, status
                                            ) VALUES (%s, %s, %s, %s, %s, 'PENDING');
                                            """,
                                            (user["id"], chk_id, merch_id, norm_p, float(stk_amt)),
                                        )
                                    conn.commit()
                                finally:
                                    conn.close()
                                st.session_state["pending_stk"] = {
                                    "checkout_id": chk_id,
                                    "amount": float(stk_amt),
                                    "phone": norm_p,
                                }
                                st.success("Prompt sent! Enter your M-Pesa PIN on your phone, then click Verify below.")
                            else:
                                st.error(f"STK Push failed: {res}")

                pending_stk = st.session_state.get("pending_stk")
                if pending_stk:
                    if st.button("Verify Payment & Auto-Credit Wallet", type="primary", use_container_width=True, key="btn_verify_stk"):
                        state, detail = query_stk_push_status(pending_stk["checkout_id"])
                        if state == "PAID":
                            ok, msg, new_bal = credit_teacher_wallet_atomic(
                                teacher=user,
                                amount_kes=pending_stk["amount"],
                                reference_code=pending_stk["checkout_id"][-14:].upper(),
                                sender_phone=pending_stk["phone"],
                                category=f"STK Auto Top-Up (Absa {absa_paybill})",
                                description=f"Automated M-Pesa STK Top-Up ({pending_stk['phone']})",
                                checkout_request_id=pending_stk["checkout_id"],
                            )
                            st.session_state.pop("pending_stk", None)
                            if ok:
                                st.session_state["teacher_user"]["wallet_balance_kes"] = new_bal
                                st.success(msg)
                                st.rerun()
                            else:
                                st.warning(msg)
                        elif state == "FAILED":
                            st.session_state.pop("pending_stk", None)
                            st.error(detail)
                        else:
                            st.info(detail)

            with tab_manual:
                st.info(
                    f"**Paybill Instructions:**\n"
                    f"1. **Lipa na M-Pesa -> Pay Bill**\n"
                    f"2. Business No: **`{absa_paybill}`** *(Absa Bank)*\n"
                    f"3. Account No: **`{absa_acct}`**\n"
                    f"4. Enter Amount & PIN, then submit the **M-Pesa Code** below."
                )
                with st.form("absa_wallet_credit_form", clear_on_submit=True):
                    mpesa_code = st.text_input(
                        "M-Pesa Confirmation Code *",
                        placeholder="e.g. SLK98A42PQ",
                        max_chars=12,
                    ).strip().upper()
                    paid_kes = st.number_input(
                        "Amount Paid to Absa (KES) *",
                        min_value=25.0,
                        max_value=50000.0,
                        value=100.0,
                        step=25.0,
                    )
                    sender_phone = st.text_input(
                        "Phone Number Used to Pay",
                        value=user.get("phone_number", ""),
                    ).strip()

                    if st.form_submit_button("Verify & Credit My Wallet", use_container_width=True):
                        if len(mpesa_code) < 10 or not mpesa_code.isalnum():
                            st.error("Enter a valid 10-character alphanumeric M-Pesa code.")
                        else:
                            ok, msg, new_bal = credit_teacher_wallet_atomic(
                                teacher=user,
                                amount_kes=float(paid_kes),
                                reference_code=mpesa_code,
                                sender_phone=sender_phone or user["phone_number"],
                                category=f"Wallet Top-Up (Absa {absa_paybill})",
                                description=f"Absa Paybill {absa_paybill} Acc {absa_acct} ({mpesa_code})",
                            )
                            if ok:
                                st.session_state["teacher_user"]["wallet_balance_kes"] = new_bal
                                st.success(msg)
                                st.rerun()
                            else:
                                st.error(msg)

        with st.expander("Wallet Transaction History", expanded=False):
            conn = get_db_conn()
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        SELECT txn_type, amount_kes, reference, description, created_at
                        FROM cbe_wallet_ledger
                        WHERE teacher_id = %s
                        ORDER BY created_at DESC, id DESC
                        LIMIT 25;
                        """,
                        (user["id"],),
                    )
                    txns = [dict(r) for r in cur.fetchall()]
            finally:
                conn.close()

            if txns:
                hist_rows = []
                for t in txns:
                    sign = "+" if t["txn_type"] == "CREDIT" else "-"
                    dt_str = t["created_at"].strftime("%d %b %H:%M") if t.get("created_at") else ""
                    hist_rows.append({
                        "Date": dt_str,
                        "Amount": f"{sign}KES {float(t['amount_kes']):,.0f}",
                        "Details": t["description"],
                        "Ref": t["reference"],
                    })
                st.dataframe(pd.DataFrame(hist_rows), use_container_width=True, hide_index=True)
            else:
                st.caption("No wallet transactions yet.")

    if st.sidebar.button("Sign Out", use_container_width=True):
        st.session_state.pop("teacher_user", None)
        st.session_state.pop("unlocked_schemes", None)
        st.session_state.pop("is_superadmin", None)
        st.session_state.pop("sa_view_mode", None)
        st.rerun()


# ==============================================================================
# 5. UNIFIED LOGIN (TEACHERS & SUPERADMIN), REGISTRATION & SMS OTP RESET
# ==============================================================================
def require_teacher_login() -> dict | None:
    if "teacher_user" in st.session_state and st.session_state["teacher_user"]:
        user = st.session_state["teacher_user"]
        render_sidebar_profile_and_wallet(user)
        return user

    st.title("Kenya Schemes of Work Portal (CBC/CBE & 8-4-4)")
    st.caption("Pick your Class, Subject, Topics & Sub-Topics to generate KICD-aligned Schemes of Work in PDF & Word")

    tab_login, tab_reg, tab_reset = st.tabs([
        "Sign In",
        "Create Teacher Account (1 Free Scheme)",
        "Reset Password",
    ])

    with tab_login:
        with st.form("login_form"):
            identifier = st.text_input("Phone Number (or Username)", placeholder="e.g. 0712345678")
            pw = st.text_input("Password", type="password")
            if st.form_submit_button("Sign In", type="primary"):
                raw_id = identifier.strip()
                norm = normalize_ke_phone(raw_id)
                clean_pw = pw.strip()

                expected_sa_pw = str(get_secret("SUPERADMIN_PASSWORD", "Super@123")).strip()
                admin_phone = normalize_ke_phone(get_secret("ADMIN_PHONE", DEFAULT_ADMIN_PHONE))

                is_sa_id = (raw_id.lower() == "superadmin") or (norm == admin_phone and norm != "")
                if is_sa_id and clean_pw == expected_sa_pw:
                    st.session_state["is_superadmin"] = True
                    st.session_state["sa_view_mode"] = "admin"
                    st.rerun()

                conn = get_db_conn()
                try:
                    with conn.cursor() as cur:
                        cur.execute("SELECT * FROM cbe_teachers WHERE phone_number = %s AND is_active = TRUE;", (norm,))
                        teacher = cur.fetchone()
                finally:
                    conn.close()

                if teacher and verify_password(pw, teacher["password_hash"]):
                    st.session_state["teacher_user"] = dict(teacher)
                    st.rerun()
                else:
                    st.error("Invalid phone number/username or password.")

    with tab_reg:
        st.info("New Teacher Welcome Offer: Get **1 Free Scheme of Work Download (KES 25 credit)** immediately upon registration!")
        with st.form("register_form"):
            c1, c2 = st.columns(2)
            full_name = c1.text_input("Full Name *", placeholder="e.g. Grace Wanjiku")
            phone = c2.text_input("Phone Number *", placeholder="e.g. 0712345678")

            c3, c4 = st.columns(2)
            school_name = c3.text_input("School Name *", placeholder="e.g. Maua Junior School")
            tsc_no = c4.text_input("TSC Number (Optional)", placeholder="e.g. 654321")

            c5, c6 = st.columns(2)
            reg_grades = c5.multiselect("Assigned Grades / Forms", options=ALL_LEVELS)
            reg_areas = c6.multiselect("Assigned Learning Areas / Subjects", options=COMMON_LEARNING_AREAS)

            p1, p2 = st.columns(2)
            pass1 = p1.text_input("Create Password *", type="password")
            pass2 = p2.text_input("Confirm Password *", type="password")

            if st.form_submit_button("Create Account & Claim 1 Free Scheme", type="primary"):
                norm = normalize_ke_phone(phone)
                clean_p1 = pass1.strip()
                clean_p2 = pass2.strip()
                if not full_name.strip() or not norm or not school_name.strip() or not clean_p1:
                    st.warning("Fill in all required fields marked with *.")
                elif len(norm) != 12 or not norm.startswith("254"):
                    st.error("Enter a valid Kenyan phone number (e.g. 0712345678).")
                elif len(clean_p1) < 6:
                    st.error("Password must be at least 6 characters.")
                elif clean_p1 != clean_p2:
                    st.error("Passwords do not match.")
                else:
                    conn = get_db_conn()
                    try:
                        with conn.cursor() as cur:
                            cur.execute("SELECT id FROM cbe_teachers WHERE phone_number = %s;", (norm,))
                            if cur.fetchone():
                                st.error("Phone number already registered. Please Sign In.")
                            else:
                                cur.execute(
                                    """
                                    INSERT INTO cbe_teachers (
                                        school_id, full_name, phone_number, tsc_number,
                                        school_name, assigned_grades, assigned_learning_areas,
                                        wallet_balance_kes, password_hash
                                    ) VALUES (1, %s, %s, %s, %s, %s, %s, %s, %s)
                                    RETURNING *;
                                    """,
                                    (
                                        full_name.strip(),
                                        norm,
                                        tsc_no.strip(),
                                        school_name.strip(),
                                        ", ".join(reg_grades),
                                        ", ".join(reg_areas),
                                        SCHEME_DOWNLOAD_FEE_KES,
                                        hash_password(clean_p1),
                                    ),
                                )
                                new_user = dict(cur.fetchone())

                                cur.execute(
                                    """
                                    INSERT INTO cbe_wallet_ledger (
                                        teacher_id, txn_type, amount_kes, reference, description
                                    ) VALUES (%s, 'CREDIT', %s, %s, %s);
                                    """,
                                    (
                                        new_user["id"],
                                        SCHEME_DOWNLOAD_FEE_KES,
                                        f"WELCOME-{new_user['id']}",
                                        "New Teacher Welcome Bonus (1 Free Scheme Download)",
                                    ),
                                )
                                conn.commit()
                                st.session_state["teacher_user"] = new_user
                                st.success("Account created with 1 Free Scheme Download!")
                                st.rerun()
                    finally:
                        conn.close()

    with tab_reset:
        st.caption("Reset your password via SMS verification code sent to your registered phone number.")
        with st.form("otp_request_form"):
            reset_phone = st.text_input("Registered Phone Number", placeholder="e.g. 0712345678")
            if st.form_submit_button("Send Verification Code (OTP)", type="primary"):
                norm = normalize_ke_phone(reset_phone)
                conn = get_db_conn()
                try:
                    with conn.cursor() as cur:
                        cur.execute(
                            "SELECT id, full_name FROM cbe_teachers WHERE phone_number = %s AND is_active = TRUE;",
                            (norm,),
                        )
                        found = cur.fetchone()
                finally:
                    conn.close()

                if not found:
                    st.error("No active account found with that phone number.")
                else:
                    otp = f"{random.randint(100000, 999999)}"
                    st.session_state["pw_reset_data"] = {
                        "teacher_id": found["id"],
                        "phone": norm,
                        "otp": otp,
                        "expires_at": datetime.now().timestamp() + 600,
                    }
                    ok, info = send_otp_sms(norm, otp)
                    if ok:
                        st.success(f"6-digit reset code sent to +{norm}.")
                    else:
                        st.warning(f"{info} You can also contact Admin ({DEFAULT_ADMIN_PHONE}) to reset your password.")

        reset_state = st.session_state.get("pw_reset_data")
        if reset_state:
            with st.form("otp_confirm_form"):
                entered_otp = st.text_input("Enter 6-Digit SMS Code", max_chars=6).strip()
                new_p1 = st.text_input("New Password (min 6 chars)", type="password")
                new_p2 = st.text_input("Confirm New Password", type="password")
                if st.form_submit_button("Update Password", type="primary"):
                    clean_np1 = new_p1.strip()
                    clean_np2 = new_p2.strip()
                    if datetime.now().timestamp() > reset_state["expires_at"]:
                        st.session_state.pop("pw_reset_data", None)
                        st.error("Verification code expired. Please request a new code.")
                    elif entered_otp != reset_state["otp"]:
                        st.error("Incorrect verification code.")
                    elif len(clean_np1) < 6:
                        st.error("Password must be at least 6 characters.")
                    elif clean_np1 != clean_np2:
                        st.error("Passwords do not match.")
                    else:
                        conn = get_db_conn()
                        try:
                            with conn.cursor() as cur:
                                cur.execute(
                                    "UPDATE cbe_teachers SET password_hash = %s WHERE id = %s;",
                                    (hash_password(clean_np1), reset_state["teacher_id"]),
                                )
                            conn.commit()
                        finally:
                            conn.close()
                        st.session_state.pop("pw_reset_data", None)
                        st.success("Password updated! Switch to the Sign In tab to log in.")

    return None
# ==============================================================================
# 6. TEACHER-CONTROLLED TERM SYLLABUS SPREADER & UNCOVERED CONTENT ROLLOVER
# ==============================================================================
def spread_topics_across_term(
    selected_items: list[dict],
    start_week: int,
    end_week: int,
    lessons_per_week: int,
    include_opener: bool = False,
    midterm_week: int | None = None,
    exams_week: int | None = None,
    closing_week: int | None = None,
    is_844: bool = False,
) -> list[dict]:
    if not selected_items:
        return []

    blocked_weeks = {
        w for w in (midterm_week, exams_week, closing_week)
        if w is not None
    }

    teaching_weeks = [
        w for w in range(int(start_week), int(end_week) + 1)
        if w not in blocked_weeks
    ]
    if not teaching_weeks:
        teaching_weeks = [int(start_week)]

    slots = []
    for wk in teaching_weeks:
        first_lsn = 2 if (include_opener and wk == int(start_week) and int(lessons_per_week) > 1) else 1
        for lsn in range(first_lsn, int(lessons_per_week) + 1):
            slots.append((wk, lsn))

    if not slots:
        slots = [(teaching_weeks[0], 1)]

    total_slots = len(slots)
    n_items = len(selected_items)
    distributed = []

    if n_items >= total_slots:
        for idx, item in enumerate(selected_items):
            wk, lsn = slots[min(idx, total_slots - 1)]
            entry = dict(item)
            entry["week"] = wk
            entry["lesson"] = lsn
            distributed.append(entry)
    else:
        base_span = total_slots // n_items
        remainder = total_slots % n_items
        slot_cursor = 0

        for i, item in enumerate(selected_items):
            span = base_span + (1 if i < remainder else 0)
            for part in range(span):
                wk, lsn = slots[slot_cursor]
                slot_cursor += 1
                entry = dict(item)
                entry["week"] = wk
                entry["lesson"] = lsn
                if span > 1:
                    entry["sub_strand"] = f"{item['sub_strand']} (Lesson {part + 1} of {span})"
                distributed.append(entry)

    if include_opener:
        distributed.append({
            "week": int(start_week),
            "lesson": 1,
            "strand": "REPORTING & OPENER ASSESSMENT" if is_844 else "REPORTING & DIAGNOSTIC ASSESSMENT",
            "sub_strand": "School Opening, Book Issue & Opener Revision",
            "learning_outcomes": "By the end of the lesson, the learner should be able to:\na) settle into class and receive learning materials,\nb) review previous term concepts through a diagnostic opener assessment.",
            "key_inquiry_q": "What key concepts from last term do we need to reinforce?",
            "learning_experiences": "Learners receive textbooks, review holiday assignments, and sit a diagnostic opener test.",
            "core_comp_values_pcis": "Competencies: Self-efficacy, Learning to learn | Values: Responsibility, Integrity | PCIs: Life skills",
            "learning_resources": "Opener test papers, marking schemes, exercise books",
            "coursebook_1": "", "coursebook_2": "", "coursebook_3": "",
            "reference_pages": "",
            "assessment_methods": "Diagnostic opener test, oral review",
        })

    if midterm_week is not None:
        distributed.append({
            "week": int(midterm_week),
            "lesson": 1,
            "strand": "MID-TERM ASSESSMENT & BREAK",
            "sub_strand": "Mid-Term Continuous Assessment Test (CAT) & Half-Term Break",
            "learning_outcomes": "By the end of the week, the learner should be able to:\na) demonstrate mastery of concepts covered in the first half of the term,\nb) proceed for scheduled mid-term break.",
            "key_inquiry_q": "How well have learners mastered the concepts covered so far?",
            "learning_experiences": "Learners sit supervised Mid-Term CATs, review corrections with the facilitator, and break for half-term.",
            "core_comp_values_pcis": "Competencies: Critical thinking, Self-efficacy | Values: Integrity, Responsibility | PCIs: Self-awareness",
            "learning_resources": "Mid-term exam papers, KNEC/KICD assessment rubrics",
            "coursebook_1": "", "coursebook_2": "", "coursebook_3": "",
            "reference_pages": "",
            "assessment_methods": "Written Mid-Term CAT, scoring rubric",
        })

    if exams_week is not None:
        distributed.append({
            "week": int(exams_week),
            "lesson": 1,
            "strand": "END-OF-TERM EXAMINATIONS",
            "sub_strand": "Summative Assessment / End-Term Examinations",
            "learning_outcomes": "By the end of the week, the learner should be able to:\na) complete termly summative written and practical assessments under exam conditions.",
            "key_inquiry_q": "Have learners achieved the term's specific learning outcomes?",
            "learning_experiences": "Learners sit termly summative examinations supervised by facilitators.",
            "core_comp_values_pcis": "Competencies: Critical thinking, Self-efficacy | Values: Integrity, Honesty | PCIs: Exam ethics",
            "learning_resources": "Printed exam papers, answer sheets, practical apparatus",
            "coursebook_1": "", "coursebook_2": "", "coursebook_3": "",
            "reference_pages": "",
            "assessment_methods": "Summative end-term examination",
        })

    if closing_week is not None:
        distributed.append({
            "week": int(closing_week),
            "lesson": 1,
            "strand": "MARKING, REPORT CARDS & CLOSING",
            "sub_strand": "Exam Revision, Script Return, Report Issuance & Closing",
            "learning_outcomes": "By the end of the week, the learner should be able to:\na) review marked scripts and correct misconceptions,\nb) receive termly progress reports and holiday tasks.",
            "key_inquiry_q": "Which areas require remedial support or holiday practice?",
            "learning_experiences": "Facilitators mark scripts, compile marksheets/report cards, conduct revision, and issue holiday assignments before closing.",
            "core_comp_values_pcis": "Competencies: Learning to learn, Communication | Values: Responsibility, Respect | PCIs: Guidance & counseling",
            "learning_resources": "Marked scripts, report forms, holiday assignment sheets",
            "coursebook_1": "", "coursebook_2": "", "coursebook_3": "",
            "reference_pages": "",
            "assessment_methods": "Script review, termly progress report",
        })

    distributed.sort(key=lambda r: (int(r["week"]), int(r["lesson"])))
    return distributed


def render_uncovered_rollover_section(
    teacher: dict,
    curriculum: str,
    target_grade: str,
    target_area: str,
    target_term: str,
    target_year: int,
):
    conn = get_db_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT * FROM cbe_schemes
                WHERE teacher_id = %s
                  AND COALESCE(curriculum, 'CBC / CBE') = %s
                  AND grade = %s
                  AND learning_area ILIKE %s
                  AND COALESCE(is_covered, FALSE) = FALSE
                  AND NOT (term = %s AND year = %s)
                ORDER BY year DESC, term DESC, week ASC, lesson ASC;
                """,
                (
                    teacher["id"],
                    curriculum,
                    target_grade.strip(),
                    target_area.strip(),
                    target_term,
                    int(target_year),
                ),
            )
            uncovered_rows = [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()

    if not uncovered_rows:
        return

    with st.expander(
        f"Carry Forward Uncovered Content ({len(uncovered_rows)} previous lesson(s) not covered)",
        expanded=False,
    ):
        st.caption(
            f"Select uncovered lessons from previous terms to roll into "
            f"**{target_grade} — {target_area} ({target_term} {target_year})**."
        )

        option_map = {}
        for r in uncovered_rows:
            label = (
                f"[{r['term']} {r['year']} - Wk {r['week']} Lsn {r['lesson']}] "
                f"{r['strand']} -> {r['sub_strand']}"
            )
            option_map[label] = r

        ro_key = f"ro_sel_{curriculum}_{target_grade}_{target_area}_{target_term}_{target_year}".replace(" ", "_")
        if ro_key not in st.session_state:
            st.session_state[ro_key] = list(option_map.keys())

        selected_labels = st.multiselect(
            "Select Uncovered Lessons to Carry Forward",
            options=list(option_map.keys()),
            key=ro_key,
        )

        c1, c2, c3 = st.columns([1, 1, 2])
        start_week = c1.number_input("Start at Week", min_value=1, max_value=14, value=1, key="ro_start_wk")
        lessons_per_wk = c2.number_input("Lessons per Week", min_value=1, max_value=10, value=4, key="ro_lpw")
        mark_old_rolled = c3.checkbox(
            "Mark original entries as rolled over (hide from uncovered list)",
            value=True,
            key="ro_mark_old",
        )

        if st.button("Carry Forward Selected Lessons into Current Term", type="primary", key="btn_do_rollover"):
            if not selected_labels:
                st.warning("Select at least one uncovered lesson.")
                return

            cur_wk = int(start_week)
            cur_lsn = 1
            new_records = []
            old_ids = []

            for lbl in selected_labels:
                src = option_map[lbl]
                old_ids.append(src["id"])
                origin_tag = f"Carried from {src['term']} {src['year']} (Wk {src['week']} Lsn {src['lesson']})"
                refl_note = f"{src.get('reflection', '')} [{origin_tag}]".strip()

                new_records.append((
                    teacher.get("school_id", 1),
                    teacher["id"],
                    curriculum,
                    teacher["full_name"],
                    target_grade.strip(),
                    target_area.strip(),
                    target_term,
                    int(target_year),
                    cur_wk,
                    cur_lsn,
                    src["strand"],
                    src["sub_strand"],
                    src["learning_outcomes"],
                    src.get("key_inquiry_q", ""),
                    src.get("learning_experiences", ""),
                    src.get("core_comp_values_pcis", ""),
                    src.get("learning_resources", ""),
                    src.get("coursebook_1", ""),
                    src.get("coursebook_2", ""),
                    src.get("coursebook_3", ""),
                    src.get("reference_pages", ""),
                    src.get("assessment_methods", ""),
                    refl_note,
                    origin_tag,
                ))

                cur_lsn += 1
                if cur_lsn > int(lessons_per_wk):
                    cur_lsn = 1
                    cur_wk += 1

            conn = get_db_conn()
            try:
                with conn.cursor() as cur:
                    execute_values(
                        cur,
                        """
                        INSERT INTO cbe_schemes (
                            school_id, teacher_id, curriculum, facilitator_name, grade, learning_area,
                            term, year, week, lesson, strand, sub_strand, learning_outcomes,
                            key_inquiry_q, learning_experiences, core_comp_values_pcis, learning_resources,
                            coursebook_1, coursebook_2, coursebook_3, reference_pages,
                            assessment_methods, reflection, carried_from_term
                        ) VALUES %s;
                        """,
                        new_records,
                    )
                    if mark_old_rolled and old_ids:
                        cur.execute(
                            "UPDATE cbe_schemes SET is_covered = TRUE WHERE id = ANY(%s);",
                            (old_ids,),
                        )
                conn.commit()
                st.session_state.pop(ro_key, None)
                st.success(f"Rolled over {len(new_records)} uncovered lesson(s) into {target_term} {target_year}!")
                st.rerun()
            finally:
                conn.close()


# ==============================================================================
# 7. INLINE SCHEME CUSTOMIZER, ADMIN RECONCILIATION & SUPERADMIN DASHBOARD
# ==============================================================================
def render_scheme_customizer(
    teacher: dict,
    scheme_rows: list,
    is_844: bool,
) -> dict:
    with st.expander("Customize Scheme Header, Columns & Edit Lessons Inline", expanded=False):
        st.markdown("**1. Customize Document Header, Columns & Sign-Off Footer**")
        h1, h2, h3 = st.columns([2, 2, 1.5])
        school_motto = h1.text_input(
            "School Motto / Address (Optional)",
            placeholder="e.g. Strive to Excel | P.O. Box 123, Nairobi",
            key="cust_motto",
        )
        dept_name = h2.text_input(
            "Department (Optional)",
            placeholder="e.g. Department of Sciences",
            key="cust_dept",
        )
        include_signoff = h3.checkbox(
            "Include HOD / Deputy / Principal Sign-Off Block",
            value=True,
            key="cust_signoff",
        )

        include_cc_col = False
        if not is_844:
            include_cc_col = st.checkbox(
                "Include 'Core Competencies, Values & PCIs' column in exported PDF & Word",
                value=True,
                key="cust_include_cc",
            )

        st.divider()
        st.markdown("**2. Edit Scheme Rows Inline (Double-click any cell to modify)**")

        table_data = []
        for r in scheme_rows:
            row_dict = {
                "id": r["id"],
                "Week": int(r["week"]),
                "Lesson": int(r["lesson"]),
                "Topic / Strand": r["strand"],
                "Sub-Topic / Sub-Strand": r["sub_strand"],
                "Objectives / Outcomes": r["learning_outcomes"],
                "Key Inquiry Qs": r.get("key_inquiry_q") or "",
                "Activities / Experiences": r.get("learning_experiences") or "",
            }
            if not is_844:
                row_dict["Competencies, Values & PCIs"] = r.get("core_comp_values_pcis") or ""
            row_dict.update({
                "Resources / Aids": r.get("learning_resources") or "",
                "Coursebook 1": r.get("coursebook_1") or "",
                "Coursebook 2": r.get("coursebook_2") or "",
                "Coursebook 3": r.get("coursebook_3") or "",
                "Ref Page Nos": r.get("reference_pages") or "",
                "Assessment": r.get("assessment_methods") or "",
                "Remarks / Reflection": r.get("reflection") or "",
            })
            table_data.append(row_dict)

        df_edit = pd.DataFrame(table_data)

        edited_df = st.data_editor(
            df_edit,
            hide_index=True,
            use_container_width=True,
            disabled=["id"],
            column_config={
                "id": None,
                "Week": st.column_config.NumberColumn(min_value=1, max_value=14, step=1, width="small"),
                "Lesson": st.column_config.NumberColumn(min_value=1, max_value=12, step=1, width="small"),
            },
            key=f"editor_sw_{teacher['id']}_{len(scheme_rows)}_{is_844}",
        )

        if st.button("Save Table Changes", type="primary", key="btn_save_inline_sw"):
            conn = get_db_conn()
            try:
                with conn.cursor() as cur:
                    for _, row in edited_df.iterrows():
                        cc_edited = str(row["Competencies, Values & PCIs"]).strip() if not is_844 else ""
                        cur.execute(
                            """
                            UPDATE cbe_schemes
                            SET week = %s,
                                lesson = %s,
                                strand = %s,
                                sub_strand = %s,
                                learning_outcomes = %s,
                                key_inquiry_q = %s,
                                learning_experiences = %s,
                                core_comp_values_pcis = %s,
                                learning_resources = %s,
                                coursebook_1 = %s,
                                coursebook_2 = %s,
                                coursebook_3 = %s,
                                reference_pages = %s,
                                assessment_methods = %s,
                                reflection = %s
                            WHERE id = %s AND teacher_id = %s;
                            """,
                            (
                                int(row["Week"]),
                                int(row["Lesson"]),
                                str(row["Topic / Strand"]).strip(),
                                str(row["Sub-Topic / Sub-Strand"]).strip(),
                                str(row["Objectives / Outcomes"]).strip(),
                                str(row["Key Inquiry Qs"]).strip(),
                                str(row["Activities / Experiences"]).strip(),
                                cc_edited,
                                str(row["Resources / Aids"]).strip(),
                                str(row["Coursebook 1"]).strip(),
                                str(row["Coursebook 2"]).strip(),
                                str(row["Coursebook 3"]).strip(),
                                str(row["Ref Page Nos"]).strip(),
                                str(row["Assessment"]).strip(),
                                str(row["Remarks / Reflection"]).strip(),
                                int(row["id"]),
                                teacher["id"],
                            ),
                        )
                conn.commit()
                st.success("All scheme edits saved!")
                st.rerun()
            finally:
                conn.close()

    return {
        "school_motto": school_motto.strip(),
        "dept_name": dept_name.strip(),
        "include_signoff": include_signoff,
        "include_cc_col": include_cc_col,
    }


def render_admin_absa_reconciliation(teacher: dict):
    admin_phone = normalize_ke_phone(get_secret("ADMIN_PHONE", DEFAULT_ADMIN_PHONE))
    if normalize_ke_phone(teacher.get("phone_number", "")) != admin_phone:
        return

    st.divider()
    with st.expander("Admin: Absa Paybill 303030 (Acc Hcl6#) Reconciliation & Syllabus Sync", expanded=False):
        if st.button("Sync / Refresh All Syllabus Topics (All Grades CBC & 8-4-4)", key="btn_admin_reseed"):
            conn = get_db_conn()
            try:
                seed_all_syllabus_entries(conn)
            finally:
                conn.close()
            st.success("All syllabus topics and sub-topics updated across all grades!")
            st.rerun()

        conn = get_db_conn()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT l.id, l.teacher_id, t.full_name, t.phone_number,
                           l.amount_kes, l.reference AS mpesa_code, l.description, l.created_at
                    FROM cbe_wallet_ledger l
                    JOIN cbe_teachers t ON t.id = l.teacher_id
                    WHERE l.txn_type = 'CREDIT'
                    ORDER BY l.created_at DESC
                    LIMIT 50;
                """)
                credits = [dict(r) for r in cur.fetchall()]
        finally:
            conn.close()

        if not credits:
            st.info("No wallet credits recorded yet.")
            return

        mpesa_credits = [c for c in credits if not str(c["mpesa_code"]).startswith("WELCOME-")]
        total_mpesa = sum(float(c["amount_kes"]) for c in mpesa_credits)
        st.metric("Total M-Pesa Top-Ups Verified (Recent 50)", f"KES {total_mpesa:,.2f}")

        for c in credits:
            col1, col2, col3, col4 = st.columns([3, 2, 2, 2])
            col1.write(f"**{c['full_name']}** (`{c['phone_number']}`)")
            col2.write(f"Ref: **`{c['mpesa_code']}`**")
            col3.write(f"**KES {float(c['amount_kes']):,.2f}**")
            if not str(c["mpesa_code"]).startswith("WELCOME-"):
                if col4.button("Revoke Fake Code", key=f"rev_{c['id']}"):
                    conn = get_db_conn()
                    try:
                        with conn.cursor() as cur:
                            cur.execute(
                                """
                                UPDATE cbe_teachers
                                SET wallet_balance_kes = GREATEST(0, COALESCE(wallet_balance_kes, 0) - %s)
                                WHERE id = %s;
                                """,
                                (float(c["amount_kes"]), c["teacher_id"]),
                            )
                            cur.execute("DELETE FROM cbe_wallet_ledger WHERE id = %s;", (c["id"],))
                            cur.execute("DELETE FROM cbe_payments WHERE mpesa_code = %s;", (c["mpesa_code"],))
                        conn.commit()
                        st.warning(f"Revoked {c['mpesa_code']} and deducted KES {float(c['amount_kes']):,.2f}.")
                        st.rerun()
                    finally:
                        conn.close()
            else:
                col4.caption("Welcome Bonus")


def render_superadmin_dashboard():
    st.sidebar.markdown("### Superadmin Session")
    st.sidebar.success("Logged in as **Superadmin**")

    if st.sidebar.button("Switch to Teacher Workspace", type="primary", use_container_width=True):
        admin_phone = normalize_ke_phone(get_secret("ADMIN_PHONE", DEFAULT_ADMIN_PHONE))
        sa_pw = str(get_secret("SUPERADMIN_PASSWORD", "Super@123")).strip()
        conn = get_db_conn()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM cbe_teachers WHERE phone_number = %s LIMIT 1;", (admin_phone,))
                admin_teacher = cur.fetchone()
                if not admin_teacher:
                    cur.execute(
                        """
                        INSERT INTO cbe_teachers (
                            school_id, full_name, phone_number, school_name,
                            wallet_balance_kes, password_hash, is_active
                        ) VALUES (1, 'Portal Superadmin', %s, 'Elimugo Academy', 1000.00, %s, TRUE)
                        RETURNING *;
                        """,
                        (admin_phone, hash_password(sa_pw)),
                    )
                    admin_teacher = cur.fetchone()
                    conn.commit()
        finally:
            conn.close()

        st.session_state["teacher_user"] = dict(admin_teacher)
        st.session_state["sa_view_mode"] = "teacher"
        st.rerun()

    if st.sidebar.button("Sign Out (Superadmin)", use_container_width=True):
        st.session_state.pop("is_superadmin", None)
        st.session_state.pop("sa_view_mode", None)
        st.session_state.pop("teacher_user", None)
        st.rerun()

    st.title("Superadmin Control Center — Elimugo Schemes Portal")

    conn = get_db_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS cnt, COALESCE(SUM(wallet_balance_kes), 0) AS total_bal FROM cbe_teachers;")
            t_stats = cur.fetchone()

            cur.execute("SELECT COUNT(*) AS cnt FROM cbe_schemes;")
            s_stats = cur.fetchone()

            cur.execute("""
                SELECT COALESCE(SUM(amount_kes), 0) AS rev
                FROM cbe_wallet_ledger
                WHERE txn_type = 'CREDIT' AND reference NOT LIKE 'WELCOME-%%';
            """)
            r_stats = cur.fetchone()
    finally:
        conn.close()

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Registered Teachers", int(t_stats["cnt"]))
    m2.metric("Generated Scheme Rows", int(s_stats["cnt"]))
    m3.metric("Verified M-Pesa Revenue", f"KES {float(r_stats['rev']):,.2f}")
    m4.metric("Total Unspent Wallets", f"KES {float(t_stats['total_bal']):,.2f}")

    tab_pay, tab_teachers, tab_sys = st.tabs([
        "Absa 303030 Reconciliation",
        "Manage Teachers & Wallets",
        "Syllabus & System Tools",
    ])

    # --- TAB 1: ABSA RECONCILIATION ---
    with tab_pay:
        conn = get_db_conn()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT l.id, l.teacher_id, t.full_name, t.phone_number,
                           l.amount_kes, l.reference AS mpesa_code, l.description, l.created_at
                    FROM cbe_wallet_ledger l
                    JOIN cbe_teachers t ON t.id = l.teacher_id
                    WHERE l.txn_type = 'CREDIT'
                    ORDER BY l.created_at DESC
                    LIMIT 100;
                """)
                credits = [dict(r) for r in cur.fetchall()]
        finally:
            conn.close()

        if not credits:
            st.info("No wallet credits recorded yet.")
        else:
            for c in credits:
                col1, col2, col3, col4 = st.columns([3, 2, 2, 2])
                col1.write(f"**{c['full_name']}** (`{c['phone_number']}`)")
                col2.write(f"Ref: **`{c['mpesa_code']}`**")
                col3.write(f"**KES {float(c['amount_kes']):,.2f}**")
                if not str(c["mpesa_code"]).startswith("WELCOME-"):
                    if col4.button("Revoke Fake Code", key=f"sa_rev_{c['id']}"):
                        conn = get_db_conn()
                        try:
                            with conn.cursor() as cur:
                                cur.execute(
                                    """
                                    UPDATE cbe_teachers
                                    SET wallet_balance_kes = GREATEST(0, COALESCE(wallet_balance_kes, 0) - %s)
                                    WHERE id = %s;
                                    """,
                                    (float(c["amount_kes"]), c["teacher_id"]),
                                )
                                cur.execute("DELETE FROM cbe_wallet_ledger WHERE id = %s;", (c["id"],))
                                cur.execute("DELETE FROM cbe_payments WHERE mpesa_code = %s;", (c["mpesa_code"],))
                            conn.commit()
                            st.warning(f"Revoked {c['mpesa_code']} and deducted KES {float(c['amount_kes']):,.2f}.")
                            st.rerun()
                        finally:
                            conn.close()
                else:
                    col4.caption("Welcome Bonus")

    # --- TAB 2: MANAGE TEACHERS & WALLETS ---
    with tab_teachers:
        conn = get_db_conn()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT id, full_name, phone_number, school_name, tsc_number,
                           wallet_balance_kes, is_active, created_at
                    FROM cbe_teachers
                    ORDER BY created_at DESC;
                """)
                teachers = [dict(r) for r in cur.fetchall()]
        finally:
            conn.close()

        if teachers:
            st.dataframe(pd.DataFrame(teachers), use_container_width=True, hide_index=True)

            st.subheader("Manual Wallet Credit / Password Reset")
            teacher_map = {
                f"{t['full_name']} ({t['phone_number']}) - KES {float(t['wallet_balance_kes']):,.0f}": t
                for t in teachers
            }
            sel_t_lbl = st.selectbox("Select Teacher", list(teacher_map.keys()), key="sa_sel_teacher")
            sel_t = teacher_map[sel_t_lbl]

            c1, c2 = st.columns(2)
            with c1.form("sa_credit_form"):
                add_amt = st.number_input("Credit Amount (KES)", min_value=25.0, max_value=10000.0, value=25.0, step=25.0)
                note = st.text_input("Reason / Reference", value="Superadmin Manual Top-Up")
                if st.form_submit_button("Credit Teacher Wallet", type="primary"):
                    conn = get_db_conn()
                    try:
                        with conn.cursor() as cur:
                            ref_code = f"SA-{sel_t['id']}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
                            cur.execute(
                                "UPDATE cbe_teachers SET wallet_balance_kes = COALESCE(wallet_balance_kes, 0) + %s WHERE id = %s;",
                                (float(add_amt), sel_t["id"]),
                            )
                            cur.execute(
                                """
                                INSERT INTO cbe_wallet_ledger (teacher_id, txn_type, amount_kes, reference, description)
                                VALUES (%s, 'CREDIT', %s, %s, %s);
                                """,
                                (sel_t["id"], float(add_amt), ref_code, note.strip()),
                            )
                        conn.commit()
                        st.success(f"Credited KES {add_amt:,.2f} to {sel_t['full_name']}.")
                        st.rerun()
                    finally:
                        conn.close()

            with c2.form("sa_pw_form"):
                new_pw = st.text_input("New Password (min 6 chars)", type="password")
                toggle_active = st.checkbox("Account Active", value=bool(sel_t["is_active"]))
                if st.form_submit_button("Update Password / Status"):
                    conn = get_db_conn()
                    try:
                        with conn.cursor() as cur:
                            if new_pw.strip():
                                if len(new_pw.strip()) < 6:
                                    st.error("Password must be at least 6 characters.")
                                    return
                                cur.execute(
                                    "UPDATE cbe_teachers SET password_hash = %s, is_active = %s WHERE id = %s;",
                                    (hash_password(new_pw.strip()), toggle_active, sel_t["id"]),
                                )
                            else:
                                cur.execute(
                                    "UPDATE cbe_teachers SET is_active = %s WHERE id = %s;",
                                    (toggle_active, sel_t["id"]),
                                )
                        conn.commit()
                        st.success(f"Updated account for {sel_t['full_name']}.")
                        st.rerun()
                    finally:
                        conn.close()

    # --- TAB 3: SYLLABUS & SYSTEM TOOLS ---
    with tab_sys:
        conn = get_db_conn()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT curriculum, COUNT(*) AS entries FROM cbe_curriculum_bank GROUP BY curriculum;")
                bank_counts = [dict(r) for r in cur.fetchall()]
        finally:
            conn.close()

        if bank_counts:
            st.table(pd.DataFrame(bank_counts))

        if st.button("Sync / Refresh All Syllabus Topics (All Grades CBC & 8-4-4)", type="primary", key="sa_reseed"):
            conn = get_db_conn()
            try:
                seed_all_syllabus_entries(conn)
            finally:
                conn.close()
            st.success("All syllabus topics and sub-topics updated across all grades!")
            st.rerun()

        st.divider()
        st.subheader("Reset & Re-Seed Selected Subject")
        st.caption("Deletes legacy or unnumbered rows for a single Grade/Form and Subject and restores clean ordered entries.")
        rs_c1, rs_c2, rs_c3 = st.columns([1.2, 1.3, 1.8])
        rs_curr = rs_c1.selectbox("Curriculum System", CURRICULUM_OPTIONS, key="sa_reset_curr")
        rs_grade = rs_c2.selectbox(
            "Grade / Form",
            EIGHT_FOUR_FOUR_FORMS if rs_curr == "8-4-4" else CBC_GRADES,
            key="sa_reset_grade",
        )
        rs_subj = rs_c3.selectbox(
            "Subject / Learning Area",
            get_subjects_for_level(rs_curr, rs_grade),
            key="sa_reset_subj",
        )

        confirm_reset = st.checkbox(
            f"Confirm permanent deletion of existing rows for **{rs_grade} — {rs_subj}** ({rs_curr}) before re-seeding",
            key="sa_confirm_subj_reset",
        )
        if st.button(
            "Reset & Re-Seed Selected Subject",
            type="primary",
            disabled=not confirm_reset,
            use_container_width=True,
            key="btn_sa_reset_single_subject",
        ):
            conn = get_db_conn()
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        "DELETE FROM cbe_curriculum_bank WHERE curriculum = %s AND grade = %s AND learning_area ILIKE %s;",
                        (rs_curr, rs_grade.strip(), rs_subj.strip()),
                    )
                    deleted_rows = cur.rowcount
                seed_all_syllabus_entries(conn)
                st.success(f"Removed {deleted_rows} old rows and restored ordered entries for {rs_grade} — {rs_subj}.")
            finally:
                conn.close()


# ==============================================================================
# 8. MAIN SCHEMES OF WORK WORKSPACE (4-STEP DROPDOWN + TERM SPREADER)
# ==============================================================================
def render_schemes_workspace(teacher: dict):
    st.title("Schemes of Work Generator (CBC/CBE & 8-4-4)")

    curr_col1, _ = st.columns([2, 3])
    selected_curr = curr_col1.radio(
        "Curriculum System",
        options=CURRICULUM_OPTIONS,
        horizontal=True,
        key="active_curriculum",
    )
    is_844 = selected_curr == "8-4-4"
    lbl_grade = "Class / Form" if is_844 else "Class / Grade"
    lbl_area = "Subject" if is_844 else "Subject / Learning Area"
    lbl_strand = "Topic" if is_844 else "Strand"
    lbl_sub = "Sub-Topic" if is_844 else "Sub-Strand"

    assigned_grades = parse_csv_list(teacher.get("assigned_grades", ""))
    assigned_areas = parse_csv_list(teacher.get("assigned_learning_areas", ""))

    level_pool = EIGHT_FOUR_FOUR_FORMS if is_844 else CBC_GRADES
    matching_grades = [g for g in assigned_grades if g in level_pool]
    grade_options = list(dict.fromkeys(matching_grades + level_pool))
    default_grade = matching_grades[0] if matching_grades else ("Form 1" if is_844 else "Grade 7")
    grade_idx = grade_options.index(default_grade) if default_grade in grade_options else 0

    c1, c2, c3, c4 = st.columns(4)
    s_grade = c1.selectbox(f"1. Select {lbl_grade}", options=grade_options, index=grade_idx, key=f"sw_grade_{selected_curr}")
    level_badge = get_level_badge(selected_curr, s_grade)
    c1.caption(f"Level: **{level_badge}**")

    subject_pool = get_subjects_for_level(selected_curr, s_grade)
    matching_areas = [a for a in assigned_areas if a in subject_pool]
    subject_options = list(dict.fromkeys(matching_areas + subject_pool))
    default_area = matching_areas[0] if matching_areas else subject_pool[0]
    area_idx = subject_options.index(default_area) if default_area in subject_options else 0

    s_area = c2.selectbox(
        f"2. Select {lbl_area}",
        options=subject_options,
        index=area_idx,
        key=f"sw_area_sel_{selected_curr}_{s_grade}",
    )
    c2.caption(f"Showing **{len(subject_pool)}** level subjects")

    s_term = c3.selectbox("Term", ["Term 1", "Term 2", "Term 3"], key="sw_term")
    s_year = c4.number_input("Year", min_value=2024, max_value=2035, value=datetime.now().year, key="sw_year")

    render_uncovered_rollover_section(
        teacher=teacher,
        curriculum=selected_curr,
        target_grade=s_grade,
        target_area=s_area,
        target_term=s_term,
        target_year=int(s_year),
    )

    conn = get_db_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT * FROM cbe_curriculum_bank
                WHERE curriculum = %s
                  AND grade = %s
                  AND learning_area ILIKE %s
                ORDER BY COALESCE(seq_order, id) ASC, id ASC;
                """,
                (selected_curr, s_grade.strip(), s_area.strip()),
            )
            matching_rows = [dict(r) for r in cur.fetchall()]

            if not matching_rows:
                seed_all_syllabus_entries(conn)
                cur.execute(
                    """
                    SELECT * FROM cbe_curriculum_bank
                    WHERE curriculum = %s
                      AND grade = %s
                      AND learning_area ILIKE %s
                    ORDER BY COALESCE(seq_order, id) ASC, id ASC;
                    """,
                    (selected_curr, s_grade.strip(), s_area.strip()),
                )
                matching_rows = [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()

    term_cb1 = (matching_rows[0].get("coursebook_1") or "") if matching_rows else ""
    term_cb2 = (matching_rows[0].get("coursebook_2") or "") if matching_rows else ""
    term_cb3 = (matching_rows[0].get("coursebook_3") or "") if matching_rows else ""

    with st.container(border=True):
        st.markdown(f"### Select {lbl_strand}s & Spread Across {s_term} ({s_grade} — {s_area})")

        scope_key = f"{selected_curr}_{s_grade}_{s_area}".replace(" ", "_").replace("/", "_")
        raw_chosen = []

        if not matching_rows:
            st.warning(f"No default syllabus items found for **{s_grade} — {s_area}**. You can add custom {lbl_strand}s below.")
        else:
            all_strands = list(dict.fromkeys(r["strand"] for r in matching_rows))
            strands_key = f"ms_strands_{scope_key}"
            subs_key = f"ms_subs_{scope_key}"

            if strands_key not in st.session_state:
                st.session_state[strands_key] = list(all_strands)

            st_hdr1, st_hdr2, st_hdr3 = st.columns([6, 1.2, 1.2])
            st_hdr1.markdown(f"**3. Choose {lbl_strand}(s) to Teach in {s_term}**")
            if st_hdr2.button("All Topics", key=f"all_st_{scope_key}", use_container_width=True):
                st.session_state[strands_key] = list(all_strands)
                st.session_state.pop(subs_key, None)
                st.rerun()
            if st_hdr3.button("Clear", key=f"clr_st_{scope_key}", use_container_width=True):
                st.session_state[strands_key] = []
                st.session_state[subs_key] = []
                st.rerun()

            chosen_strands = st.multiselect(
                f"Choose {lbl_strand}(s)",
                options=all_strands,
                key=strands_key,
                label_visibility="collapsed",
            )

            filtered_by_strand = [r for r in matching_rows if r["strand"] in chosen_strands]
            sub_labels = [f"{r['strand']} -> {r['sub_strand']}" for r in filtered_by_strand]
            sub_lookup = {f"{r['strand']} -> {r['sub_strand']}": r for r in filtered_by_strand}

            if subs_key not in st.session_state:
                st.session_state[subs_key] = list(sub_labels)
            else:
                st.session_state[subs_key] = [
                    s for s in st.session_state[subs_key] if s in sub_labels
                ]

            sub_hdr1, sub_hdr2, sub_hdr3 = st.columns([6, 1.2, 1.2])
            sub_hdr1.markdown(f"**4. Confirm {lbl_sub}(s) ({len(sub_labels)} available)**")
            if sub_hdr2.button("All Sub-Topics", key=f"all_sub_{scope_key}", use_container_width=True):
                st.session_state[subs_key] = list(sub_labels)
                st.rerun()
            if sub_hdr3.button("Clear", key=f"clr_sub_{scope_key}", use_container_width=True):
                st.session_state[subs_key] = []
                st.rerun()

            chosen_sub_labels = st.multiselect(
                f"Confirm {lbl_sub}(s)",
                options=sub_labels,
                key=subs_key,
                label_visibility="collapsed",
            )

            raw_chosen = [sub_lookup[lbl] for lbl in chosen_sub_labels]

        custom_overrides = {}
        if raw_chosen:
            with st.expander(
                f"Customise Content Covered, Coursebooks & Reference Pages ({len(raw_chosen)} selected)",
                expanded=False,
            ):
                st.caption("Edit outcomes, activities, coursebooks, or exact reference page numbers before generating:")
                for idx, item in enumerate(raw_chosen):
                    item_key = f"{scope_key}_pre_{idx}_{item['sub_strand'][:20]}"
                    st.markdown(f"**{idx + 1}. {item['strand']} -> {item['sub_strand']}**")
                    e1, e2 = st.columns(2)
                    c_out = e1.text_area(
                        "Specific Objectives / Outcomes",
                        value=item.get("learning_outcomes") or "",
                        height=85,
                        key=f"{item_key}_out",
                    )
                    c_exp = e2.text_area(
                        "Learning Experiences / Activities",
                        value=item.get("learning_experiences") or "",
                        height=85,
                        key=f"{item_key}_exp",
                    )
                    r1, r2, r3, r4 = st.columns([2, 2, 2, 1.5])
                    c_cb1 = r1.text_input("Coursebook 1", value=item.get("coursebook_1") or "", key=f"{item_key}_cb1")
                    c_cb2 = r2.text_input("Coursebook 2", value=item.get("coursebook_2") or "", key=f"{item_key}_cb2")
                    c_cb3 = r3.text_input("Coursebook 3", value=item.get("coursebook_3") or "", key=f"{item_key}_cb3")
                    c_pg = r4.text_input(
                        "Ref Page Nos",
                        value=item.get("reference_pages") or "",
                        placeholder="e.g. pp. 12-18",
                        key=f"{item_key}_pg",
                    )
                    custom_overrides[idx] = {
                        "learning_outcomes": c_out.strip(),
                        "learning_experiences": c_exp.strip(),
                        "coursebook_1": c_cb1.strip(),
                        "coursebook_2": c_cb2.strip(),
                        "coursebook_3": c_cb3.strip(),
                        "reference_pages": c_pg.strip(),
                    }
                    st.divider()

        cust_strand = ""
        cust_sub = ""
        with st.expander(f"Add Custom {lbl_strand} / {lbl_sub} Not Listed Above", expanded=False):
            ct1, ct2 = st.columns(2)
            cust_strand = ct1.text_input(f"Custom {lbl_strand}", key=f"add_st_{scope_key}")
            cust_sub = ct2.text_input(f"Custom {lbl_sub}", key=f"add_sub_{scope_key}")
            ct3, ct4 = st.columns(2)
            cust_out = ct3.text_area("Specific Objectives / Outcomes", height=75, key=f"add_out_{scope_key}")
            cust_exp = ct4.text_area("Learning Experiences / Activities", height=75, key=f"add_exp_{scope_key}")
            ct5, ct6, ct7 = st.columns([2, 2, 1.5])
            cust_kiq = ct5.text_input("Key Inquiry Questions", key=f"add_kiq_{scope_key}")
            cust_res = ct6.text_input("Learning Resources / Aids", key=f"add_res_{scope_key}")
            cust_pgs = ct7.text_input("Reference Page Nos", placeholder="e.g. pp. 45-50", key=f"add_pgs_{scope_key}")

        chosen_items = []
        for idx, item in enumerate(raw_chosen):
            merged = dict(item)
            if idx in custom_overrides:
                merged.update(custom_overrides[idx])
            chosen_items.append(merged)

        if cust_strand.strip() and cust_sub.strip():
            chosen_items.append({
                "strand": cust_strand.strip(),
                "sub_strand": cust_sub.strip(),
                "learning_outcomes": cust_out.strip() or f"By the end of the lesson, the learner should be able to explain {cust_sub.strip()}.",
                "key_inquiry_q": cust_kiq.strip(),
                "learning_experiences": cust_exp.strip(),
                "core_comp_values_pcis": "",
                "learning_resources": cust_res.strip(),
                "coursebook_1": term_cb1,
                "coursebook_2": term_cb2,
                "coursebook_3": term_cb3,
                "reference_pages": cust_pgs.strip(),
                "assessment_methods": "Oral questions, written exercise",
            })

        if chosen_items:
            term_cb1 = chosen_items[0].get("coursebook_1") or ""
            term_cb2 = chosen_items[0].get("coursebook_2") or ""
            term_cb3 = chosen_items[0].get("coursebook_3") or ""

        st.divider()
        st.markdown("**Term Pacing & Calendar Setup (Decide Your Own Schedule)**")
        p1, p2, p3 = st.columns(3)
        start_wk = p1.number_input("Start Teaching Week", min_value=1, max_value=14, value=1, key="sp_start_wk")
        end_wk = p2.number_input("End Teaching Week", min_value=1, max_value=14, value=11, key="sp_end_wk")
        lpw = p3.number_input("Lessons per Week", min_value=1, max_value=12, value=4, key="sp_lpw")

        m1, m2, m3, m4 = st.columns(4)
        inc_opener = m1.checkbox("Week 1 Opener Exam", value=True, key="sp_inc_opener")
        mid_choice = m2.selectbox(
            "Mid-Term Break Week",
            options=["None"] + list(range(4, 11)),
            index=4,
            key="sp_mid_wk",
        )
        exam_choice = m3.selectbox(
            "End-Term Exams Week",
            options=["None"] + list(range(9, 15)),
            index=4,
            key="sp_exam_wk",
        )
        close_choice = m4.selectbox(
            "Closing & Reports Week",
            options=["None"] + list(range(10, 15)),
            index=4,
            key="sp_close_wk",
        )

        replace_term = st.checkbox(
            f"Replace existing {s_term} {s_year} rows before generating scheme",
            value=True,
            key="sp_replace_term",
        )

        if st.button(
            f"Generate Scheme ({len(chosen_items)} Chosen {lbl_sub}(s) Spread Across {s_term})",
            type="primary",
            use_container_width=True,
            key="btn_spread_term",
        ):
            if not chosen_items:
                st.warning(f"Select at least one {lbl_strand} and {lbl_sub}.")
            elif int(end_wk) < int(start_wk):
                st.error("End Teaching Week must be greater than or equal to Start Teaching Week.")
            else:
                spread_rows = spread_topics_across_term(
                    selected_items=chosen_items,
                    start_week=int(start_wk),
                    end_week=int(end_wk),
                    lessons_per_week=int(lpw),
                    include_opener=inc_opener,
                    midterm_week=None if mid_choice == "None" else int(mid_choice),
                    exams_week=None if exam_choice == "None" else int(exam_choice),
                    closing_week=None if close_choice == "None" else int(close_choice),
                    is_844=is_844,
                )

                records = [
                    (
                        teacher.get("school_id", 1),
                        teacher["id"],
                        selected_curr,
                        teacher["full_name"],
                        s_grade.strip(),
                        s_area.strip(),
                        s_term,
                        int(s_year),
                        int(r["week"]),
                        int(r["lesson"]),
                        r["strand"],
                        r["sub_strand"],
                        r["learning_outcomes"],
                        r.get("key_inquiry_q") or "",
                        r.get("learning_experiences") or "",
                        "" if is_844 else (r.get("core_comp_values_pcis") or ""),
                        r.get("learning_resources") or "",
                        r.get("coursebook_1") or "",
                        r.get("coursebook_2") or "",
                        r.get("coursebook_3") or "",
                        r.get("reference_pages") or "",
                        r.get("assessment_methods") or "",
                        "",
                    )
                    for r in spread_rows
                ]

                conn = get_db_conn()
                try:
                    with conn.cursor() as cur:
                        if replace_term:
                            cur.execute(
                                """
                                DELETE FROM cbe_schemes
                                WHERE teacher_id = %s
                                  AND COALESCE(curriculum, 'CBC / CBE') = %s
                                  AND grade = %s
                                  AND learning_area ILIKE %s
                                  AND term = %s
                                  AND year = %s;
                                """,
                                (
                                    teacher["id"],
                                    selected_curr,
                                    s_grade.strip(),
                                    s_area.strip(),
                                    s_term,
                                    int(s_year),
                                ),
                            )

                        execute_values(
                            cur,
                            """
                            INSERT INTO cbe_schemes (
                                school_id, teacher_id, curriculum, facilitator_name, grade, learning_area,
                                term, year, week, lesson, strand, sub_strand, learning_outcomes,
                                key_inquiry_q, learning_experiences, core_comp_values_pcis, learning_resources,
                                coursebook_1, coursebook_2, coursebook_3, reference_pages,
                                assessment_methods, reflection
                            ) VALUES %s;
                            """,
                            records,
                        )
                    conn.commit()
                    st.success(f"Generated {len(records)} scheme lessons across {s_term} {s_year}!")
                    st.rerun()
                finally:
                    conn.close()

    st.divider()
    conn = get_db_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT * FROM cbe_schemes
                WHERE teacher_id = %s
                  AND COALESCE(curriculum, 'CBC / CBE') = %s
                  AND grade = %s
                  AND learning_area ILIKE %s
                  AND term = %s
                  AND year = %s
                ORDER BY week ASC, lesson ASC;
                """,
                (teacher["id"], selected_curr, s_grade.strip(), s_area.strip(), s_term, int(s_year)),
            )
            scheme_rows = cur.fetchall()
    finally:
        conn.close()

    if not scheme_rows:
        st.info("No scheme generated yet for this Class, Subject, and Term. Pick your topics above and click Generate Scheme.")
        render_admin_absa_reconciliation(teacher)
        return

    st.subheader(f"Generated {selected_curr} Scheme: {s_grade} — {s_area} ({s_term} {s_year}) [{len(scheme_rows)} Lessons]")
    for row in scheme_rows:
        c_txt, c_cov, c_del = st.columns([6, 2, 1])
        carried_note = f" *({row['carried_from_term']})*" if row.get("carried_from_term") else ""
        pg_note = f" `[Pages: {row['reference_pages']}]`" if row.get("reference_pages") else ""
        c_txt.write(
            f"**Wk {row['week']} Lsn {row['lesson']}** | {row['strand']} -> *{row['sub_strand']}*{pg_note}{carried_note}"
        )

        btn_cov_lbl = "Covered (Undo)" if row.get("is_covered") else "Mark Covered"
        if c_cov.button(btn_cov_lbl, key=f"cov_sw_{row['id']}"):
            conn = get_db_conn()
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        "UPDATE cbe_schemes SET is_covered = NOT COALESCE(is_covered, FALSE) WHERE id = %s AND teacher_id = %s;",
                        (row["id"], teacher["id"]),
                    )
                conn.commit()
                st.rerun()
            finally:
                conn.close()

        if c_del.button("Delete", key=f"del_sw_{row['id']}"):
            conn = get_db_conn()
            try:
                with conn.cursor() as cur:
                    cur.execute("DELETE FROM cbe_schemes WHERE id=%s AND teacher_id=%s;", (row["id"], teacher["id"]))
                conn.commit()
                st.rerun()
            finally:
                conn.close()

    covered_count = sum(1 for r in scheme_rows if r.get("is_covered"))
    uncovered_count = len(scheme_rows) - covered_count
    pct_covered = (covered_count / len(scheme_rows) * 100) if scheme_rows else 0.0
    m1, m2, m3 = st.columns(3)
    m1.metric("Total Planned", f"{len(scheme_rows)} Lsns")
    m2.metric("Covered", f"{covered_count} ({pct_covered:.0f}%)")
    m3.metric("Not Covered (For Next Term Rollover)", f"{uncovered_count} Lsns")

    cust_opts = render_scheme_customizer(teacher, scheme_rows, is_844)

    s_key = f"{teacher['id']}|{selected_curr}|{s_grade.strip()}|{s_area.strip().lower()}|{s_term}|{int(s_year)}"
    if "unlocked_schemes" not in st.session_state:
        st.session_state["unlocked_schemes"] = set()

    meta = {
        "curriculum": selected_curr,
        "level_badge": level_badge,
        "school_name": teacher["school_name"],
        "school_motto": cust_opts["school_motto"],
        "dept_name": cust_opts["dept_name"],
        "include_signoff": cust_opts["include_signoff"],
        "include_cc_col": cust_opts["include_cc_col"],
        "facilitator": teacher["full_name"],
        "tsc_number": teacher.get("tsc_number", ""),
        "grade": s_grade.strip(),
        "learning_area": s_area.strip(),
        "term": s_term,
        "year": int(s_year),
        "coursebook_1": term_cb1,
        "coursebook_2": term_cb2,
        "coursebook_3": term_cb3,
    }

    if s_key in st.session_state["unlocked_schemes"]:
        st.success(f"Scheme unlocked for this session ({s_grade} {s_area} - {s_term} {s_year}).")
        dl1, dl2 = st.columns(2)
        if HAS_FPDF:
            dl1.download_button(
                "Download Scheme of Work (PDF)",
                data=build_scheme_pdf(scheme_rows, meta),
                file_name=f"Scheme_{s_grade}_{s_area}_{s_term}.pdf".replace(" ", "_"),
                mime="application/pdf",
                type="primary",
                use_container_width=True,
                key=f"dl_pdf_{s_key}",
            )
        else:
            dl1.warning("PDF export requires `fpdf2` in requirements.txt.")

        dl2.download_button(
            "Download Scheme of Work (Word .docx)",
            data=build_scheme_docx(scheme_rows, meta),
            file_name=f"Scheme_{s_grade}_{s_area}_{s_term}.docx".replace(" ", "_"),
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            use_container_width=True,
            key=f"dl_docx_{s_key}",
        )
    else:
        balance = get_teacher_balance(teacher["id"])
        absa_paybill = get_secret("ABSA_PAYBILL", DEFAULT_ABSA_PAYBILL)
        absa_acct = get_secret("ABSA_ACCOUNT_NO", DEFAULT_ABSA_ACCOUNT)

        with st.container(border=True):
            st.markdown(f"### Download Scheme of Work — **KES {SCHEME_DOWNLOAD_FEE_KES:.0f}**")
            st.write(f"Your Wallet Balance: **KES {balance:,.2f}** (1 scheme = KES {SCHEME_DOWNLOAD_FEE_KES:.0f} per session)")

            if balance >= SCHEME_DOWNLOAD_FEE_KES:
                btn_text = (
                    "Claim Your 1st Free Scheme Download (KES 25 Welcome Credit)"
                    if balance == SCHEME_DOWNLOAD_FEE_KES
                    else f"Unlock Download (Deduct KES {SCHEME_DOWNLOAD_FEE_KES:.0f} from Wallet)"
                )
                if st.button(btn_text, type="primary", key=f"unlock_{s_key}"):
                    conn = get_db_conn()
                    try:
                        with conn.cursor() as cur:
                            cur.execute(
                                """
                                UPDATE cbe_teachers
                                SET wallet_balance_kes = wallet_balance_kes - %s
                                WHERE id = %s AND COALESCE(wallet_balance_kes, 0) >= %s
                                RETURNING wallet_balance_kes;
                                """,
                                (SCHEME_DOWNLOAD_FEE_KES, teacher["id"], SCHEME_DOWNLOAD_FEE_KES),
                            )
                            upd = cur.fetchone()
                            if not upd:
                                st.error(f"Insufficient wallet balance. Top up via Absa Paybill {absa_paybill}.")
                                return

                            new_bal = float(upd["wallet_balance_kes"])
                            debit_ref = f"SW-{teacher['id']}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
                            cur.execute(
                                """
                                INSERT INTO cbe_wallet_ledger (
                                    teacher_id, txn_type, amount_kes, reference, description
                                ) VALUES (%s, 'DEBIT', %s, %s, %s);
                                """,
                                (
                                    teacher["id"],
                                    SCHEME_DOWNLOAD_FEE_KES,
                                    debit_ref,
                                    f"Scheme Download: {s_grade} {s_area} ({s_term} {s_year})",
                                ),
                            )
                        conn.commit()
                        st.session_state["teacher_user"]["wallet_balance_kes"] = new_bal
                        st.session_state["unlocked_schemes"].add(s_key)
                        st.rerun()
                    finally:
                        conn.close()
            else:
                st.warning(
                    f"Insufficient balance (need **KES {SCHEME_DOWNLOAD_FEE_KES:.0f}**). "
                    f"Top up in the sidebar via **M-Pesa Paybill `{absa_paybill}`**, Account **`{absa_acct}`**."
                )

    render_admin_absa_reconciliation(teacher)


# ==============================================================================
# 9. APP ENTRY POINT
# ==============================================================================
def main():
    try:
        init_all_tables()
    except Exception as e:
        st.error(f"Database initialization error: {e}")
        st.info("Check DATABASE_URL in Railway Variables or Streamlit Secrets, then refresh the page.")
        st.stop()

    if st.session_state.get("is_superadmin"):
        if st.session_state.get("sa_view_mode") == "teacher":
            if st.sidebar.button("Back to Superadmin Control Center", type="primary", use_container_width=True):
                st.session_state["sa_view_mode"] = "admin"
                st.rerun()
            teacher = require_teacher_login()
            if teacher:
                render_schemes_workspace(teacher)
            return

        render_superadmin_dashboard()
        return

    teacher = require_teacher_login()
    if teacher:
        render_schemes_workspace(teacher)


if __name__ == "__main__":
    main()
    
