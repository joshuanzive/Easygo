import io
import os
import re
import json
import base64
import hashlib
import secrets
from urllib.parse import quote
from datetime import datetime, timezone, timedelta
import requests
import pandas as pd
import streamlit as st
import psycopg2
from psycopg2 import pool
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
    get_subject_cc_values_pcis,
    seed_all_syllabus_entries,
)

# ==============================================================================
# 0. CONSTANTS, PAYMENT SETTINGS & CURRICULUM CONFIGURATIONS (CBC/CBE & 8-4-4)
# ==============================================================================
EAT = timezone(timedelta(hours=3))

SCHEME_DOWNLOAD_FEE_KES = 25.0
DEFAULT_MPESA_SHORTCODE = "7104421"
DEFAULT_MPESA_TILL = "7630133"
DEFAULT_ADMIN_PHONE = "254704470022"
SUPPORT_DISPLAY_PHONE = "0704470022"

OTP_COOLDOWN_SECONDS = 60
OTP_MAX_HOURLY_SENDS = 3
OTP_MAX_VERIFY_ATTEMPTS = 3
LOGIN_MAX_ATTEMPTS = 5
LOGIN_LOCKOUT_SECONDS = 900

CURRICULUM_OPTIONS = ["CBC / CBE", "8-4-4"]

CBC_GRADES = [
    "PP1", "PP2",
    "Grade 1", "Grade 2", "Grade 3",
    "Grade 4", "Grade 5", "Grade 6",
    "Grade 7", "Grade 8", "Grade 9",
    "Grade 10", "Grade 11", "Grade 12",
]

EIGHT_FOUR_FOUR_FORMS = [
    "Form 3",
    "Form 4",
]

ALL_LEVELS = CBC_GRADES + EIGHT_FOUR_FOUR_FORMS

EIGHT_FOUR_FOUR_ALL_SUBJECTS = sorted(set(
    EIGHT_FOUR_FOUR_PRIMARY_SUBJECTS + EIGHT_FOUR_FOUR_SECONDARY_SUBJECTS
))

CBC_ALL_LEARNING_AREAS = sorted({
    subj for subjects in CBC_LEVEL_SUBJECT_MAP.values() for subj in subjects
})

COMMON_LEARNING_AREAS = sorted(set(CBC_ALL_LEARNING_AREAS + EIGHT_FOUR_FOUR_ALL_SUBJECTS))


def get_secret(key: str, default: str = "") -> str:
    val = os.getenv(key)
    if val:
        return val
    try:
        return str(st.secrets.get(key, default))
    except Exception:
        return default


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
            return "8-4-4 Secondary (Form 3-4)"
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
# 1. DATABASE CONNECTION POOLING & SCHEMA INITIALIZATION
# ==============================================================================
class _PooledConn:
    """Wraps a pooled psycopg2 connection so conn.close() returns it to the pool."""
    def __init__(self, db_pool, conn):
        self._pool = db_pool
        self._conn = conn
        self._returned = False

    def __getattr__(self, name):
        return getattr(self._conn, name)

    def close(self):
        if self._conn and not self._returned:
            self._returned = True
            try:
                if not self._conn.closed:
                    self._conn.rollback()
                    self._pool.putconn(self._conn)
                else:
                    self._pool.putconn(self._conn, close=True)
            except Exception:
                try:
                    self._pool.putconn(self._conn, close=True)
                except Exception:
                    pass


@st.cache_resource
def _get_db_pool():
    db_url = get_secret("DATABASE_URL")
    if not db_url:
        raise RuntimeError("DATABASE_URL is not configured in Secrets or Environment Variables.")

    return pool.ThreadedConnectionPool(
        minconn=1,
        maxconn=10,
        dsn=db_url,
        cursor_factory=RealDictCursor,
        connect_timeout=10,
        keepalives=1,
        keepalives_idle=30,
        keepalives_interval=10,
        keepalives_count=3,
    )


def get_db_conn():
    db_pool = _get_db_pool()
    conn = db_pool.getconn()
    try:
        if conn.closed:
            raise psycopg2.OperationalError("Closed connection")
        with conn.cursor() as cur:
            cur.execute("SELECT 1;")
    except Exception:
        try:
            db_pool.putconn(conn, close=True)
        except Exception:
            pass
        conn = db_pool.getconn()
    return _PooledConn(db_pool, conn)


@st.cache_resource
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
                    terms_accepted_at TIMESTAMP DEFAULT NOW(),
                    created_at TIMESTAMP DEFAULT NOW()
                );
            """)
            cur.execute("ALTER TABLE cbe_teachers ADD COLUMN IF NOT EXISTS assigned_grades TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_teachers ADD COLUMN IF NOT EXISTS assigned_learning_areas TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_teachers ADD COLUMN IF NOT EXISTS wallet_balance_kes NUMERIC(10, 2) DEFAULT 0.00;")
            cur.execute("ALTER TABLE cbe_teachers ADD COLUMN IF NOT EXISTS terms_accepted_at TIMESTAMP DEFAULT NOW();")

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

            cur.execute("""
                CREATE TABLE IF NOT EXISTS cbe_otp_requests (
                    phone_number TEXT PRIMARY KEY,
                    otp_hash TEXT NOT NULL,
                    attempts INT DEFAULT 0,
                    hourly_count INT DEFAULT 1,
                    window_start TIMESTAMP DEFAULT NOW(),
                    last_sent_at TIMESTAMP DEFAULT NOW(),
                    expires_at TIMESTAMP NOT NULL
                );
            """)
            cur.execute("DELETE FROM cbe_otp_requests WHERE expires_at < NOW();")

            seed_all_syllabus_entries(conn)
        conn.commit()
    finally:
        conn.close()
    return True


# ==============================================================================
# 2. AUTH, AFRICA'S TALKING SMS OTP, DATA PROTECTION & UI HELPERS
# ==============================================================================
def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return f"{salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, expected_hex = stored_hash.split("$", 1)
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
        return secrets.compare_digest(dk.hex(), expected_hex)
    except Exception:
        return False


def send_otp_sms(phone_254: str, otp_code: str) -> tuple[bool, str]:
    msg = f"Elimugo Portal: Your password reset code is {otp_code}. Valid for 10 minutes."

    try:
        at_sec = st.secrets.get("africastalking", {})
    except Exception:
        at_sec = {}

    at_key = os.getenv("AT_API_KEY") or at_sec.get("api_key") or get_secret("AT_API_KEY")
    at_user = os.getenv("AT_USERNAME") or at_sec.get("username") or get_secret("AT_USERNAME") or "Cbcschoolportal"
    sender_id = (os.getenv("AT_SENDER_ID") or at_sec.get("sender_id") or get_secret("AT_SENDER_ID") or "").strip()

    if not at_key:
        return False, "Africa's Talking AT_API_KEY not found in Secrets / Variables."

    try:
        host = ".".join(["api", "sandbox", "africastalking", "com"]) if at_user == "sandbox" else ".".join(["api", "africastalking", "com"])
        url = "https://" + host + "/version1/messaging"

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
    digits = "".join(ch for ch in phone if ch.isdigit())
    if digits.startswith("2540") and len(digits) == 13:
        return "254" + digits[4:]
    if digits.startswith("0") and len(digits) == 10:
        return "254" + digits[1:]
    if digits.startswith("254") and len(digits) == 12:
        return digits
    return digits


def get_whatsapp_support_url(message: str = "Hello Elimugo Support, I need assistance with my Schemes of Work account.") -> str:
    admin_254 = normalize_ke_phone(get_secret("ADMIN_PHONE", DEFAULT_ADMIN_PHONE))
    return "https://" + "wa.me/" + admin_254 + "?text=" + quote(message)


def inject_visitor_ui_css():
    """Hides Streamlit deploy/toolbar/footer buttons while keeping the mobile sidebar toggle accessible."""
    st.markdown(
        """
        <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        .stDeployButton, [data-testid="stToolbarActions"] {display: none !important;}
        [data-testid="stHeader"] {background: transparent;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_terms_and_privacy_expander(expanded: bool = False):
    till_number = get_secret("MPESA_TILL_NUMBER", DEFAULT_MPESA_TILL)
    with st.expander("Terms of Service & Privacy Policy (Kenya Data Protection Act, 2019)", expanded=expanded):
        st.markdown(
            f"""
            **1. Data Protection & Privacy (Kenya Data Protection Act, 2019)**
            * **Personal Data Collected:** Elimugo collects your full name, phone number, school name, TSC number (optional), email (optional), and generated schemes strictly to operate your account, send SMS password-reset codes, and verify M-Pesa wallet top-ups.
            * **Lawful Basis & Security:** Data is processed solely with your consent and to deliver requested digital services. Passwords and OTP codes are protected with salted PBKDF2-HMAC-SHA256 hashing over encrypted TLS connections. We never sell or rent teacher personal data to third parties.
            * **Data Subject Rights:** Under the Kenya Data Protection Act (2019), you have the right to access, export, rectify, or permanently delete your personal data at any time via **My Profile -> Export My Data & Delete Account** in the sidebar or by contacting Support (**{SUPPORT_DISPLAY_PHONE}**).

            **2. M-Pesa Wallet Top-Ups & Non-Refundable Credits**
            * Wallet top-ups are processed via M-Pesa STK Push or Buy Goods Till **`{till_number}`** at **KES {SCHEME_DOWNLOAD_FEE_KES:.0f}** per scheme session.
            * Once credited to your Elimugo wallet, top-up balances are **non-refundable** and non-transferable, though unused credits remain valid indefinitely for future schemes.

            **3. KICD Curriculum Disclaimer**
            * Schemes of work generated on Elimugo are planning aids aligned with KICD CBC/CBE and 8-4-4 syllabus frameworks. Facilitators remain responsible for reviewing and adapting schemes to their school timetable and learners' needs.
            """
        )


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


def get_active_teacher(teacher_id: int) -> dict | None:
    """Fetches the latest teacher record only if the account is still active."""
    conn = get_db_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM cbe_teachers WHERE id = %s AND is_active = TRUE;",
                (teacher_id,),
            )
            row = cur.fetchone()
            return dict(row) if row else None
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
    show_cc = bool(meta.get("include_cc_col", True))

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

    if is_844 and show_cc:
        headers = [
            "Wk", "Lsn", "Topic", "Sub-Topic", "Specific Objectives",
            "Key Inquiry Qs", "Teaching / Learning Activities", "Competencies, Values & PCIs",
            "T/L Aids", "References & Page Nos", "Assessment", "Remarks"
        ]
        col_widths = (8, 8, 21, 22, 38, 24, 37, 34, 21, 28, 20, 16)
        aligns = ("C", "C", "L", "L", "L", "L", "L", "L", "L", "L", "L", "L")
    elif is_844:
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
    show_cc = bool(meta.get("include_cc_col", True))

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

    if is_844 and show_cc:
        headers = [
            "Wk", "Lsn", "Topic", "Sub-Topic", "Specific Objectives",
            "Key Inquiry Questions", "Teaching / Learning Activities", "Competencies, Values & PCIs",
            "T/L Aids", "References & Page Nos", "Assessment", "Remarks"
        ]
    elif is_844:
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
# 3B. M-PESA STK PUSH & QUERY VERIFICATION (BUY GOODS TILL 7630133 / HO 7104421)
# ==============================================================================
DARAJA_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "application/json",
    "Content-Type": "application/json",
}


def _get_mpesa_config() -> dict:
    return {
        "env": get_secret("MPESA_ENV", "production").strip().lower(),
        "consumer_key": get_secret("MPESA_CONSUMER_KEY").strip(),
        "consumer_secret": get_secret("MPESA_CONSUMER_SECRET").strip(),
        "shortcode": get_secret("MPESA_SHORTCODE", DEFAULT_MPESA_SHORTCODE).strip(),
        "till_number": get_secret("MPESA_TILL_NUMBER", DEFAULT_MPESA_TILL).strip(),
        "passkey": get_secret("MPESA_PASSKEY").strip(),
        "callback_url": get_secret("MPESA_CALLBACK_URL").strip(),
        "txn_type": (
            get_secret("MPESA_TRANSACTION_TYPE")
            or get_secret("MPESA_TXN_TYPE", "CustomerBuyGoodsOnline")
        ).strip(),
    }


def _get_daraja_base(cfg: dict) -> str:
    if cfg["env"] in ("live", "production", "prod"):
        return "https://" + ".".join(["api", "safaricom", "co", "ke"])
    return "https://" + ".".join(["sandbox", "safaricom", "co", "ke"])


def _get_daraja_token(cfg: dict) -> tuple[str | None, str]:
    base = _get_daraja_base(cfg)
    resp = requests.get(
        base + "/oauth/v1/generate?grant_type=client_credentials",
        auth=(cfg["consumer_key"], cfg["consumer_secret"]),
        headers={
            "User-Agent": DARAJA_HEADERS["User-Agent"],
            "Accept": "application/json",
        },
        timeout=15,
    )
    if resp.status_code != 200:
        return None, f"Daraja OAuth HTTP {resp.status_code}: {resp.text[:150] or 'Empty response'}"
    try:
        token = resp.json().get("access_token")
        return (token, "") if token else (None, "Daraja returned no access_token.")
    except Exception:
        return None, f"Daraja OAuth non-JSON response: {resp.text[:150]}"


def trigger_mpesa_stk_push(phone_254: str, amount_kes: float) -> tuple[bool, str]:
    cfg = _get_mpesa_config()
    if not all([cfg["consumer_key"], cfg["consumer_secret"], cfg["passkey"], cfg["callback_url"]]):
        return False, "STK Push not configured yet. Pay via M-Pesa Till below and verify your receipt code."

    base = _get_daraja_base(cfg)
    try:
        token, err_msg = _get_daraja_token(cfg)
        if not token:
            return False, err_msg

        timestamp = datetime.now(EAT).strftime("%Y%m%d%H%M%S")
        password = base64.b64encode(f"{cfg['shortcode']}{cfg['passkey']}{timestamp}".encode()).decode()

        payload = {
            "BusinessShortCode": cfg["shortcode"],
            "Password": password,
            "Timestamp": timestamp,
            "TransactionType": cfg["txn_type"],
            "Amount": int(round(amount_kes)),
            "PartyA": phone_254,
            "PartyB": cfg["till_number"],
            "PhoneNumber": phone_254,
            "CallBackURL": cfg["callback_url"],
            "AccountReference": "Elimugo",
            "TransactionDesc": "Elimugo Wallet Topup",
        }

        stk_resp = requests.post(
            base + "/mpesa/stkpush/v1/processrequest",
            json=payload,
            headers={**DARAJA_HEADERS, "Authorization": f"Bearer {token}"},
            timeout=15,
        )
        if not stk_resp.text.strip():
            return False, f"Daraja STK HTTP {stk_resp.status_code}: Empty response."
        data = stk_resp.json()
        if data.get("ResponseCode") == "0":
            return True, data["CheckoutRequestID"]
        return False, data.get("errorMessage") or data.get("ResponseDescription") or f"STK Push failed: {data}"
    except Exception as e:
        return False, f"M-Pesa request error: {e}"


def verify_and_credit_stk_query(checkout_id: str, teacher_id: int) -> tuple[bool, str]:
    conn = get_db_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM cbe_payments WHERE mpesa_code = %s FOR UPDATE;",
                (checkout_id,),
            )
            pay_row = cur.fetchone()
            if not pay_row:
                return False, "Transaction record not found."

            if pay_row["status"] == "CONFIRMED":
                amt = float(pay_row["amount_kes"])
                return True, f"Payment verified (KES {amt:,.2f})!"

            if pay_row["status"] == "FAILED":
                return False, "M-Pesa transaction was cancelled or failed."
    finally:
        conn.close()

    cfg = _get_mpesa_config()
    if not all([cfg["consumer_key"], cfg["consumer_secret"], cfg["passkey"]]):
        return False, "Daraja credentials missing."

    base = _get_daraja_base(cfg)
    try:
        token, err_msg = _get_daraja_token(cfg)
        if not token:
            return False, err_msg

        timestamp = datetime.now(EAT).strftime("%Y%m%d%H%M%S")
        password = base64.b64encode(f"{cfg['shortcode']}{cfg['passkey']}{timestamp}".encode()).decode()

        q_resp = requests.post(
            base + "/mpesa/stkpushquery/v1/query",
            json={
                "BusinessShortCode": cfg["shortcode"],
                "Password": password,
                "Timestamp": timestamp,
                "CheckoutRequestID": checkout_id,
            },
            headers={**DARAJA_HEADERS, "Authorization": f"Bearer {token}"},
            timeout=15,
        )
        q_data = q_resp.json()
        if str(q_data.get("ResultCode")) != "0":
            return False, q_data.get("ResultDesc") or "Payment not completed yet."

        conn = get_db_conn()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM cbe_payments WHERE mpesa_code = %s FOR UPDATE;",
                    (checkout_id,),
                )
                pay_row = cur.fetchone()
                if not pay_row:
                    return False, "Transaction record not found."
                if pay_row["status"] == "CONFIRMED":
                    return True, "Already credited!"

                amt = float(pay_row["amount_kes"])
                cur.execute("UPDATE cbe_payments SET status = 'CONFIRMED' WHERE id = %s;", (pay_row["id"],))
                cur.execute(
                    """
                    INSERT INTO cbe_wallet_ledger (teacher_id, txn_type, amount_kes, reference, description)
                    VALUES (%s, 'CREDIT', %s, %s, %s)
                    ON CONFLICT (reference) DO NOTHING;
                    """,
                    (teacher_id, amt, checkout_id, f"M-Pesa STK Top-Up ({checkout_id[:12]})"),
                )
                if cur.rowcount > 0:
                    cur.execute(
                        """
                        UPDATE cbe_teachers
                        SET wallet_balance_kes = COALESCE(wallet_balance_kes, 0) + %s
                        WHERE id = %s;
                        """,
                        (amt, teacher_id),
                    )
            conn.commit()
            return True, f"Credited KES {amt:,.2f}!"
        finally:
            conn.close()
    except Exception as e:
        return False, f"Verification check failed: {e}"
# ==============================================================================
# 4. SIDEBAR: MY PROFILE, DATA EXPORT/DELETE, M-PESA TOP-UP & WALLET HISTORY
# ==============================================================================
def render_sidebar_profile_and_wallet(user: dict):
    saved_grades = parse_csv_list(user.get("assigned_grades", ""))
    saved_areas = parse_csv_list(user.get("assigned_learning_areas", ""))
    balance = float(user.get("wallet_balance_kes") or 0.0)

    till_number = get_secret("MPESA_TILL_NUMBER", DEFAULT_MPESA_TILL)
    admin_254 = normalize_ke_phone(get_secret("ADMIN_PHONE", DEFAULT_ADMIN_PHONE))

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
                    elif len(new_pw1) < 6:
                        st.error("New password must be at least 6 characters.")
                    elif new_pw1 != new_pw2:
                        st.error("New passwords do not match.")
                    else:
                        new_hash = hash_password(new_pw1)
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

        with st.expander("Export My Data & Delete Account"):
            st.caption(
                "Exercise your rights under the **Kenya Data Protection Act (2019)**: "
                "download a copy of your profile, schemes, and wallet records, or permanently erase your account."
            )

            if st.button("Prepare My Personal Data (JSON)", use_container_width=True, key="btn_prep_kdpa_export"):
                conn = get_db_conn()
                try:
                    with conn.cursor() as cur:
                        cur.execute(
                            """
                            SELECT id, full_name, phone_number, email, tsc_number, school_name,
                                   assigned_grades, assigned_learning_areas, wallet_balance_kes,
                                   terms_accepted_at, created_at
                            FROM cbe_teachers WHERE id = %s;
                            """,
                            (user["id"],),
                        )
                        profile_data = dict(cur.fetchone() or {})

                        cur.execute(
                            """
                            SELECT txn_type, amount_kes, reference, description, created_at
                            FROM cbe_wallet_ledger WHERE teacher_id = %s
                            ORDER BY created_at DESC;
                            """,
                            (user["id"],),
                        )
                        ledger_data = [dict(r) for r in cur.fetchall()]

                        cur.execute(
                            """
                            SELECT curriculum, grade, learning_area, term, year, week, lesson,
                                   strand, sub_strand, learning_outcomes, key_inquiry_q,
                                   learning_experiences, core_comp_values_pcis, learning_resources,
                                   coursebook_1, coursebook_2, coursebook_3, reference_pages,
                                   assessment_methods, reflection, created_at
                            FROM cbe_schemes WHERE teacher_id = %s
                            ORDER BY year DESC, term ASC, week ASC, lesson ASC;
                            """,
                            (user["id"],),
                        )
                        schemes_data = [dict(r) for r in cur.fetchall()]
                finally:
                    conn.close()

                export_payload = {
                    "exported_at_eat": datetime.now(EAT).isoformat(),
                    "portal": "Elimugo Kenya Schemes of Work Portal",
                    "profile": profile_data,
                    "wallet_transactions": ledger_data,
                    "saved_schemes": schemes_data,
                }
                st.session_state["kdpa_export_json"] = json.dumps(export_payload, indent=2, default=str)

            if st.session_state.get("kdpa_export_json"):
                st.download_button(
                    "Download My Data (.json)",
                    data=st.session_state["kdpa_export_json"],
                    file_name=f"Elimugo_My_Data_{user['phone_number']}.json",
                    mime="application/json",
                    use_container_width=True,
                    key="btn_dl_kdpa_json",
                )

            st.divider()
            st.warning(
                "**Permanent Account Deletion:** This immediately erases your profile, saved schemes, "
                "wallet ledger, and any unused wallet credits. This action cannot be undone."
            )
            with st.form("delete_account_kdpa_form", clear_on_submit=True):
                del_pw = st.text_input("Confirm Current Password *", type="password", key="del_acct_pw")
                del_confirm = st.checkbox(
                    "I understand that my account, schemes, and remaining wallet credits will be permanently deleted.",
                    value=False,
                    key="del_acct_chk",
                )
                if st.form_submit_button("Permanently Delete My Account", use_container_width=True):
                    if not del_confirm:
                        st.error("Please tick the confirmation box to proceed.")
                    elif not verify_password(del_pw, user["password_hash"]):
                        st.error("Incorrect password. Account deletion cancelled.")
                    else:
                        conn = get_db_conn()
                        try:
                            with conn.cursor() as cur:
                                cur.execute("DELETE FROM cbe_schemes WHERE teacher_id = %s;", (user["id"],))
                                cur.execute("DELETE FROM cbe_otp_requests WHERE phone_number = %s;", (user["phone_number"],))
                                cur.execute("DELETE FROM cbe_wallet_ledger WHERE teacher_id = %s;", (user["id"],))
                                cur.execute("DELETE FROM cbe_teachers WHERE id = %s;", (user["id"],))
                            conn.commit()
                        finally:
                            conn.close()

                        st.session_state.clear()
                        st.success("Your account and personal data have been permanently deleted.")
                        st.rerun()

    with st.sidebar.container(border=True):
        st.markdown("### Account Wallet")
        st.metric("Available Balance", f"KES {balance:,.2f}")
        st.caption(f"Download Rate: **KES {SCHEME_DOWNLOAD_FEE_KES:.0f}** per scheme / session")

        with st.expander(
            f"Top Up Wallet (Till {till_number})",
            expanded=(balance < SCHEME_DOWNLOAD_FEE_KES),
        ):
            st.markdown("**Option A: Instant M-Pesa PIN Prompt**")
            with st.form("stk_push_sb_form"):
                stk_phone = st.text_input("M-Pesa Phone Number", value=user.get("phone_number", ""))
                stk_amt = st.number_input("Amount (KES)", min_value=1.0, max_value=50000.0, value=100.0, step=1.0)
                if st.form_submit_button("Send M-Pesa Prompt", type="primary", use_container_width=True):
                    norm_stk = normalize_ke_phone(stk_phone)
                    if len(norm_stk) != 12 or not norm_stk.startswith("254"):
                        st.error("Enter a valid Kenyan phone number (e.g. 0712345678).")
                    else:
                        ok, res = trigger_mpesa_stk_push(norm_stk, float(stk_amt))
                        if ok:
                            conn = get_db_conn()
                            try:
                                with conn.cursor() as cur:
                                    cur.execute(
                                        """
                                        INSERT INTO cbe_payments (
                                            school_id, payer_name, admission_or_ref, phone_number,
                                            category, amount_kes, mpesa_code, status, recorded_by
                                        ) VALUES (%s,%s,%s,%s,%s,%s,%s,'PENDING','M-Pesa STK');
                                        """,
                                        (
                                            user.get("school_id", 1),
                                            user["full_name"],
                                            str(user["id"]),
                                            norm_stk,
                                            f"Wallet Top-Up (Till {till_number})",
                                            float(stk_amt),
                                            res,
                                        ),
                                    )
                                conn.commit()
                            finally:
                                conn.close()
                            st.session_state["pending_stk_id"] = res
                            st.info("Prompt sent! Enter your M-Pesa PIN on your phone, then click Verify below.")
                        else:
                            st.warning(res)

            if st.session_state.get("pending_stk_id"):
                if st.button("I Have Paid — Verify & Refresh Balance", use_container_width=True):
                    ok_v, msg_v = verify_and_credit_stk_query(st.session_state["pending_stk_id"], user["id"])
                    new_bal = get_teacher_balance(user["id"])
                    st.session_state["teacher_user"]["wallet_balance_kes"] = new_bal
                    if ok_v:
                        st.session_state.pop("pending_stk_id", None)
                        st.success(msg_v)
                        st.rerun()
                    else:
                        st.warning(msg_v)

            st.divider()
            st.markdown("**Option B: Pay via M-Pesa Buy Goods Till**")
            st.info(
                f"1. **Lipa na M-Pesa -> Buy Goods and Services**\n"
                f"2. Till Number: **`{till_number}`**\n"
                f"3. Enter Amount (e.g., **KES 100**) & PIN\n"
                f"4. Enter the **M-Pesa Receipt Code** below."
            )

            with st.form("till_wallet_credit_form", clear_on_submit=True):
                mpesa_code = st.text_input(
                    "M-Pesa Confirmation Code *",
                    placeholder="e.g. SLK98A42PQ",
                    max_chars=12,
                ).strip().upper()
                paid_kes = st.number_input(
                    "Amount Paid (KES) *",
                    min_value=1.0,
                    max_value=50000.0,
                    value=100.0,
                    step=1.0,
                )
                sender_phone = st.text_input(
                    "Phone Number Used to Pay",
                    value=user.get("phone_number", ""),
                ).strip()

                if st.form_submit_button("Verify & Credit My Wallet", use_container_width=True):
                    if len(mpesa_code) < 10 or not mpesa_code.isalnum():
                        st.error("Enter a valid 10-character alphanumeric M-Pesa code (e.g. SLK98A42PQ).")
                    else:
                        conn = get_db_conn()
                        try:
                            with conn.cursor() as cur:
                                cur.execute(
                                    "SELECT teacher_id FROM cbe_wallet_ledger WHERE reference = %s;",
                                    (mpesa_code,),
                                )
                                existing_ledger = cur.fetchone()
                                if existing_ledger:
                                    if existing_ledger["teacher_id"] == user["id"]:
                                        new_bal = get_teacher_balance(user["id"])
                                        st.session_state["teacher_user"]["wallet_balance_kes"] = new_bal
                                        st.success(f"This M-Pesa payment is already credited! Balance: KES {new_bal:,.2f}")
                                        st.rerun()
                                    else:
                                        st.error("This M-Pesa code has already been credited to another account.")
                                else:
                                    cur.execute(
                                        """
                                        SELECT amount_kes, status FROM cbe_payments
                                        WHERE mpesa_code = %s FOR UPDATE;
                                        """,
                                        (mpesa_code,),
                                    )
                                    pay_row = cur.fetchone()

                                    if pay_row and pay_row["status"] == "CONFIRMED":
                                        credit_amt = float(pay_row["amount_kes"])
                                        cur.execute(
                                            """
                                            INSERT INTO cbe_wallet_ledger (
                                                teacher_id, txn_type, amount_kes, reference, description
                                            ) VALUES (%s, 'CREDIT', %s, %s, %s)
                                            ON CONFLICT (reference) DO NOTHING;
                                            """,
                                            (
                                                user["id"],
                                                credit_amt,
                                                mpesa_code,
                                                f"M-Pesa Till {till_number} ({mpesa_code})",
                                            ),
                                        )
                                        if cur.rowcount > 0:
                                            cur.execute(
                                                """
                                                UPDATE cbe_teachers
                                                SET wallet_balance_kes = COALESCE(wallet_balance_kes, 0) + %s
                                                WHERE id = %s
                                                RETURNING wallet_balance_kes;
                                                """,
                                                (credit_amt, user["id"]),
                                            )
                                            new_bal = float(cur.fetchone()["wallet_balance_kes"])
                                        else:
                                            new_bal = get_teacher_balance(user["id"])

                                        conn.commit()
                                        st.session_state["teacher_user"]["wallet_balance_kes"] = new_bal
                                        st.success(f"Verified & credited KES {credit_amt:,.2f}! New balance: KES {new_bal:,.2f}")
                                        st.rerun()
                                    else:
                                        cur.execute(
                                            """
                                            INSERT INTO cbe_payments (
                                                school_id, payer_name, admission_or_ref, phone_number,
                                                category, amount_kes, mpesa_code, status, recorded_by
                                            ) VALUES (%s,%s,%s,%s,%s,%s,%s,'PENDING_VERIFY',%s)
                                            ON CONFLICT (mpesa_code) DO NOTHING;
                                            """,
                                            (
                                                user.get("school_id", 1),
                                                user["full_name"],
                                                str(user["id"]),
                                                normalize_ke_phone(sender_phone) or user["phone_number"],
                                                f"Wallet Top-Up (Till {till_number})",
                                                float(paid_kes),
                                                mpesa_code,
                                                user["full_name"],
                                            ),
                                        )
                                        conn.commit()
                                        st.info(
                                            f"Receipt `{mpesa_code}` logged for verification. "
                                            f"Wait ~10 seconds for the M-Pesa confirmation SMS to sync, then click **Verify & Credit My Wallet** again."
                                        )
                        finally:
                            conn.close()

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

        render_terms_and_privacy_expander(expanded=False)

        st.caption(
            f"Support: **{SUPPORT_DISPLAY_PHONE}** | "
            f"[WhatsApp Help]({get_whatsapp_support_url()})"
        )

    if normalize_ke_phone(user.get("phone_number", "")) == admin_254:
        if st.sidebar.button("Open Superadmin Control Center", type="primary", use_container_width=True):
            st.session_state["is_superadmin"] = True
            st.rerun()

    if st.sidebar.button("Sign Out", use_container_width=True):
        st.session_state.pop("teacher_user", None)
        st.session_state.pop("unlocked_schemes", None)
        st.rerun()


# ==============================================================================
# 5. UNIFIED LOGIN (TEACHERS & SUPERADMIN), REGISTRATION & SMS OTP RESET
# ==============================================================================
def _check_login_lockout() -> tuple[bool, int]:
    """Returns (is_locked, remaining_seconds)."""
    state = st.session_state.get("login_guard", {"fails": 0, "locked_until": 0.0})
    now_ts = datetime.now(EAT).timestamp()
    if state["locked_until"] > now_ts:
        return True, int(state["locked_until"] - now_ts)
    return False, 0


def _record_login_failure():
    now_ts = datetime.now(EAT).timestamp()
    state = st.session_state.get("login_guard", {"fails": 0, "locked_until": 0.0})
    if state["locked_until"] <= now_ts and state["fails"] >= LOGIN_MAX_ATTEMPTS:
        state["fails"] = 0
    state["fails"] += 1
    if state["fails"] >= LOGIN_MAX_ATTEMPTS:
        state["locked_until"] = now_ts + LOGIN_LOCKOUT_SECONDS
    st.session_state["login_guard"] = state


def _clear_login_failures():
    st.session_state.pop("login_guard", None)


def require_teacher_login() -> dict | None:
    if "teacher_user" in st.session_state and st.session_state["teacher_user"]:
        cached_user = st.session_state["teacher_user"]
        fresh_user = get_active_teacher(cached_user["id"])
        if not fresh_user:
            st.session_state.pop("teacher_user", None)
            st.session_state.pop("unlocked_schemes", None)
            st.session_state.pop("is_superadmin", None)
            st.error("Your account has been deactivated. Contact Support for assistance.")
        else:
            st.session_state["teacher_user"] = fresh_user
            render_sidebar_profile_and_wallet(fresh_user)
            return fresh_user

    st.title("Kenya Schemes of Work Portal (CBC/CBE & 8-4-4)")
    st.caption("Pick your Class, Subject, Topics & Sub-Topics to generate KICD-aligned Schemes of Work in PDF & Word")

    tab_login, tab_reg, tab_reset = st.tabs([
        "Sign In",
        "Create Teacher Account (1 Free Scheme)",
        "Reset Password",
    ])

    with tab_login:
        locked, rem_secs = _check_login_lockout()
        if locked:
            mins = max(1, (rem_secs + 59) // 60)
            st.error(f"Too many failed login attempts. Try again in {mins} minute(s).")

        with st.form("login_form"):
            login_id = st.text_input("Phone Number or Admin Username", placeholder="e.g. 0712345678")
            pw = st.text_input("Password", type="password")
            if st.form_submit_button("Sign In", type="primary", disabled=locked):
                raw_id = login_id.strip()
                norm = normalize_ke_phone(raw_id)
                admin_phone = normalize_ke_phone(get_secret("ADMIN_PHONE", DEFAULT_ADMIN_PHONE))
                expected_sa_pw = get_secret("SUPERADMIN_PASSWORD")

                is_admin_id = (
                    raw_id.lower() in {"superadmin", "admin"}
                    or (norm and norm == admin_phone)
                )
                if is_admin_id and expected_sa_pw and secrets.compare_digest(pw, expected_sa_pw):
                    _clear_login_failures()
                    st.session_state["is_superadmin"] = True
                    st.rerun()

                conn = get_db_conn()
                try:
                    with conn.cursor() as cur:
                        cur.execute(
                            "SELECT * FROM cbe_teachers WHERE phone_number = %s AND is_active = TRUE;",
                            (norm,),
                        )
                        teacher = cur.fetchone()
                finally:
                    conn.close()

                if teacher and verify_password(pw, teacher["password_hash"]):
                    _clear_login_failures()
                    st.session_state["teacher_user"] = dict(teacher)
                    st.rerun()
                else:
                    _record_login_failure()
                    fails = st.session_state.get("login_guard", {}).get("fails", 1)
                    left = max(0, LOGIN_MAX_ATTEMPTS - fails)
                    if left > 0:
                        st.error(f"Invalid phone number/username or password. {left} attempt(s) remaining.")
                    else:
                        st.error("Too many failed attempts. Login locked for 15 minutes.")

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

            agreed_terms = st.checkbox(
                "I agree to the Elimugo Terms of Service, Non-Refundable Wallet Credit Policy, and Privacy Policy (Kenya Data Protection Act, 2019). *",
                value=False,
            )

            if st.form_submit_button("Create Account & Claim 1 Free Scheme", type="primary"):
                norm = normalize_ke_phone(phone)
                if not agreed_terms:
                    st.error("Please accept the Terms of Service and Privacy Policy to create an account.")
                elif not full_name.strip() or not norm or not school_name.strip() or not pass1:
                    st.warning("Fill in all required fields marked with *.")
                elif len(norm) != 12 or not norm.startswith("254"):
                    st.error("Enter a valid Kenyan phone number (e.g. 0712345678).")
                elif len(pass1) < 6:
                    st.error("Password must be at least 6 characters.")
                elif pass1 != pass2:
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
                                        wallet_balance_kes, password_hash, terms_accepted_at
                                    ) VALUES (1, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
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
                                        hash_password(pass1),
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
                if len(norm) != 12 or not norm.startswith("254"):
                    st.error("Enter a valid Kenyan phone number (e.g. 0712345678).")
                else:
                    conn = get_db_conn()
                    try:
                        with conn.cursor() as cur:
                            cur.execute("DELETE FROM cbe_otp_requests WHERE expires_at < NOW();")
                            cur.execute(
                                "SELECT id, full_name FROM cbe_teachers WHERE phone_number = %s AND is_active = TRUE;",
                                (norm,),
                            )
                            found = cur.fetchone()

                            if not found:
                                conn.commit()
                                st.info("If an active account matches that number, a 6-digit reset code will be sent.")
                            else:
                                cur.execute(
                                    """
                                    SELECT hourly_count,
                                           EXTRACT(EPOCH FROM (NOW() - last_sent_at)) AS secs_since_last,
                                           EXTRACT(EPOCH FROM (NOW() - window_start)) AS secs_since_window
                                    FROM cbe_otp_requests
                                    WHERE phone_number = %s
                                    FOR UPDATE;
                                    """,
                                    (norm,),
                                )
                                rate_row = cur.fetchone()

                                if rate_row and rate_row["secs_since_last"] < OTP_COOLDOWN_SECONDS:
                                    wait_s = int(OTP_COOLDOWN_SECONDS - rate_row["secs_since_last"])
                                    conn.commit()
                                    st.warning(f"Please wait {wait_s} second(s) before requesting another SMS code.")
                                elif (
                                    rate_row
                                    and rate_row["secs_since_window"] < 3600
                                    and rate_row["hourly_count"] >= OTP_MAX_HOURLY_SENDS
                                ):
                                    conn.commit()
                                    st.error("Maximum OTP requests reached for this hour. Try again later or contact Support.")
                                else:
                                    otp = f"{secrets.randbelow(900000) + 100000}"
                                    otp_hashed = hash_password(otp)
                                    new_hourly = (
                                        1
                                        if (not rate_row or rate_row["secs_since_window"] >= 3600)
                                        else rate_row["hourly_count"] + 1
                                    )

                                    cur.execute(
                                        """
                                        INSERT INTO cbe_otp_requests (
                                            phone_number, otp_hash, attempts, hourly_count,
                                            window_start, last_sent_at, expires_at
                                        ) VALUES (
                                            %s, %s, 0, 1, NOW(), NOW(), NOW() + INTERVAL '10 minutes'
                                        )
                                        ON CONFLICT (phone_number) DO UPDATE SET
                                            otp_hash = EXCLUDED.otp_hash,
                                            attempts = 0,
                                            hourly_count = %s,
                                            window_start = CASE
                                                WHEN EXTRACT(EPOCH FROM (NOW() - cbe_otp_requests.window_start)) >= 3600
                                                THEN NOW()
                                                ELSE cbe_otp_requests.window_start
                                            END,
                                            last_sent_at = NOW(),
                                            expires_at = NOW() + INTERVAL '10 minutes';
                                        """,
                                        (norm, otp_hashed, new_hourly),
                                    )
                                    conn.commit()

                                    st.session_state["pw_reset_phone"] = norm
                                    ok, info = send_otp_sms(norm, otp)
                                    if ok:
                                        st.success(f"6-digit reset code sent to +{norm}.")
                                    else:
                                        st.warning(f"{info} You can also contact Support ({SUPPORT_DISPLAY_PHONE}) to reset your password.")
                    finally:
                        conn.close()

        active_reset_phone = st.session_state.get("pw_reset_phone")
        if active_reset_phone:
            with st.form("otp_confirm_form"):
                st.caption(f"Verifying code for **+{active_reset_phone}** (max {OTP_MAX_VERIFY_ATTEMPTS} attempts)")
                entered_otp = st.text_input("Enter 6-Digit SMS Code", max_chars=6).strip()
                new_p1 = st.text_input("New Password (min 6 chars)", type="password")
                new_p2 = st.text_input("Confirm New Password", type="password")

                if st.form_submit_button("Update Password", type="primary"):
                    if len(new_p1) < 6:
                        st.error("Password must be at least 6 characters.")
                    elif new_p1 != new_p2:
                        st.error("Passwords do not match.")
                    else:
                        conn = get_db_conn()
                        try:
                            with conn.cursor() as cur:
                                cur.execute(
                                    """
                                    SELECT otp_hash, attempts, (expires_at < NOW()) AS is_expired
                                    FROM cbe_otp_requests
                                    WHERE phone_number = %s
                                    FOR UPDATE;
                                    """,
                                    (active_reset_phone,),
                                )
                                otp_row = cur.fetchone()

                                if not otp_row:
                                    st.session_state.pop("pw_reset_phone", None)
                                    st.error("No active verification request. Please request a new code.")
                                elif otp_row["is_expired"]:
                                    cur.execute("DELETE FROM cbe_otp_requests WHERE phone_number = %s;", (active_reset_phone,))
                                    conn.commit()
                                    st.session_state.pop("pw_reset_phone", None)
                                    st.error("Verification code expired. Please request a new code.")
                                elif otp_row["attempts"] >= OTP_MAX_VERIFY_ATTEMPTS:
                                    cur.execute("DELETE FROM cbe_otp_requests WHERE phone_number = %s;", (active_reset_phone,))
                                    conn.commit()
                                    st.session_state.pop("pw_reset_phone", None)
                                    st.error("Too many incorrect attempts. Code invalidated—request a new code.")
                                elif not verify_password(entered_otp, otp_row["otp_hash"]):
                                    new_attempts = otp_row["attempts"] + 1
                                    if new_attempts >= OTP_MAX_VERIFY_ATTEMPTS:
                                        cur.execute("DELETE FROM cbe_otp_requests WHERE phone_number = %s;", (active_reset_phone,))
                                        conn.commit()
                                        st.session_state.pop("pw_reset_phone", None)
                                        st.error("Too many incorrect attempts. Code invalidated—request a new code.")
                                    else:
                                        cur.execute(
                                            "UPDATE cbe_otp_requests SET attempts = %s WHERE phone_number = %s;",
                                            (new_attempts, active_reset_phone),
                                        )
                                        conn.commit()
                                        rem = OTP_MAX_VERIFY_ATTEMPTS - new_attempts
                                        st.error(f"Incorrect verification code. {rem} attempt(s) remaining.")
                                else:
                                    cur.execute(
                                        "UPDATE cbe_teachers SET password_hash = %s WHERE phone_number = %s;",
                                        (hash_password(new_p1), active_reset_phone),
                                    )
                                    cur.execute("DELETE FROM cbe_otp_requests WHERE phone_number = %s;", (active_reset_phone,))
                                    conn.commit()
                                    st.session_state.pop("pw_reset_phone", None)
                                    st.success("Password updated! Switch to the Sign In tab to log in.")
                        finally:
                            conn.close()

    render_terms_and_privacy_expander(expanded=False)

    st.divider()
    st.caption(
        f"Need help with login, wallet top-ups, or password reset? "
        f"Call / SMS **{SUPPORT_DISPLAY_PHONE}** or "
        f"[Chat with Support on WhatsApp]({get_whatsapp_support_url()})"
    )

    return None
# ==============================================================================
# 6. TEACHER-CONTROLLED TERM SYLLABUS SPREADER (WITH CUSTOM HOLIDAYS)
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
    holiday_weeks: list[int] | None = None,
    holiday_label: str = "Public Holiday / School Break",
    is_844: bool = False,
) -> list[dict]:
    if not selected_items:
        return []

    clean_holidays = sorted({
        int(w) for w in (holiday_weeks or [])
        if w is not None and int(w) not in {midterm_week, exams_week, closing_week}
    })

    blocked_weeks = {
        w for w in (midterm_week, exams_week, closing_week, *clean_holidays)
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

    clean_hol_title = (holiday_label or "Public Holiday / School Break").strip()
    for h_wk in clean_holidays:
        distributed.append({
            "week": int(h_wk),
            "lesson": 1,
            "strand": "PUBLIC HOLIDAY / SCHOOL BREAK",
            "sub_strand": clean_hol_title,
            "learning_outcomes": "Scheduled gazetted public holiday / institutional co-curricular break (no regular lessons).",
            "key_inquiry_q": "-",
            "learning_experiences": f"Learners observe {clean_hol_title} and engage in independent revision.",
            "core_comp_values_pcis": "Values: Patriotism, Citizenship, Unity | PCIs: Citizenship & national cohesion",
            "learning_resources": "Revision assignments, holiday readers",
            "coursebook_1": "", "coursebook_2": "", "coursebook_3": "",
            "reference_pages": "",
            "assessment_methods": "Holiday revision task",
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
            "sub_strand": "Exam Marking, Revision, Report Issuance & Closing",
            "learning_outcomes": "By the end of the week, the learner should be able to:\na) review marked scripts and correct misconceptions,\nb) receive termly progress reports and holiday tasks.",
            "key_inquiry_q": "Which areas require remedial support or holiday practice?",
            "learning_experiences": "Facilitators mark scripts, compile marksheets/report cards, conduct revision, and issue holiday assignments before closing.",
            "core_comp_values_pcis": "Competencies: Learning to learn, Communication | Values: Responsibility, Respect | PCIs: Guidance & counseling",
            "learning_resources": "Marked scripts, marking schemes, report forms, holiday assignment sheets",
            "coursebook_1": "", "coursebook_2": "", "coursebook_3": "",
            "reference_pages": "",
            "assessment_methods": "Script marking & review, termly progress report",
        })

    distributed.sort(key=lambda r: (int(r["week"]), int(r["lesson"])))
    return distributed


# ==============================================================================
# 7A. INLINE SCHEME CUSTOMIZER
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

        include_cc_col = st.checkbox(
            "Include 'Competencies, Values & PCIs' column in exported PDF & Word",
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
                "Competencies, Values & PCIs": r.get("core_comp_values_pcis") or get_subject_cc_values_pcis(r.get("learning_area", "")),
                "Resources / Aids": r.get("learning_resources") or "",
                "Coursebook 1": r.get("coursebook_1") or "",
                "Coursebook 2": r.get("coursebook_2") or "",
                "Coursebook 3": r.get("coursebook_3") or "",
                "Ref Page Nos": r.get("reference_pages") or "",
                "Assessment": r.get("assessment_methods") or "",
                "Remarks / Reflection": r.get("reflection") or "",
            }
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
                        cc_edited = str(row["Competencies, Values & PCIs"]).strip()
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


# ==============================================================================
# 7B. UNIFIED SUPERADMIN / ADMIN CONTROL CENTER
# ==============================================================================
def render_superadmin_dashboard():
    till_number = get_secret("MPESA_TILL_NUMBER", DEFAULT_MPESA_TILL)

    st.sidebar.markdown("### Superadmin / Admin Session")
    st.sidebar.success("Logged in as **Superadmin**")

    if st.session_state.get("teacher_user"):
        if st.sidebar.button("Back to Teacher Workspace", use_container_width=True):
            st.session_state.pop("is_superadmin", None)
            st.rerun()

    if st.sidebar.button("Sign Out Completely", use_container_width=True):
        st.session_state.pop("is_superadmin", None)
        st.session_state.pop("teacher_user", None)
        st.session_state.pop("unlocked_schemes", None)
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
        f"M-Pesa Till {till_number} Reconciliation",
        "Manage Teachers & Wallets",
        "Syllabus & System Tools",
    ])

    with tab_pay:
        st.caption("Always confirm the exact KES amount on your M-Pesa Till portal / SMS before clicking Confirm & Credit.")
        conn = get_db_conn()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT p.id, p.payer_name, p.admission_or_ref, p.phone_number,
                           p.amount_kes, p.mpesa_code, p.status AS pay_status, p.created_at,
                           l.id AS ledger_id, l.teacher_id
                    FROM cbe_payments p
                    LEFT JOIN cbe_wallet_ledger l ON l.reference = p.mpesa_code
                    ORDER BY p.created_at DESC
                    LIMIT 100;
                """)
                payments = [dict(r) for r in cur.fetchall()]
        finally:
            conn.close()

        if not payments:
            st.info("No M-Pesa transactions recorded yet.")
        else:
            for c in payments:
                col1, col2, col3, col4, col5 = st.columns([2.8, 1.8, 1.5, 1.4, 1.5])
                col1.write(f"**{c['payer_name']}** (`{c['phone_number']}`)")
                col2.write(f"Ref: **`{c['mpesa_code']}`**")
                col3.write(f"**KES {float(c['amount_kes']):,.2f}**")
                col4.caption(f"Status: `{c['pay_status']}`")

                if c["pay_status"] == "PENDING_VERIFY":
                    if col5.button("Confirm & Credit", key=f"sa_ok_{c['id']}"):
                        conn = get_db_conn()
                        try:
                            with conn.cursor() as cur:
                                cur.execute(
                                    "UPDATE cbe_payments SET status = 'CONFIRMED', recorded_by = 'Superadmin' WHERE id = %s;",
                                    (c["id"],),
                                )
                                t_id = (
                                    int(c["admission_or_ref"])
                                    if str(c.get("admission_or_ref", "")).isdigit()
                                    else None
                                )
                                if not t_id:
                                    cur.execute(
                                        "SELECT id FROM cbe_teachers WHERE phone_number = %s;",
                                        (normalize_ke_phone(c["phone_number"]),),
                                    )
                                    t_row = cur.fetchone()
                                    t_id = t_row["id"] if t_row else None
                                if t_id:
                                    cur.execute(
                                        """
                                        INSERT INTO cbe_wallet_ledger (
                                            teacher_id, txn_type, amount_kes, reference, description
                                        ) VALUES (%s, 'CREDIT', %s, %s, %s)
                                        ON CONFLICT (reference) DO NOTHING;
                                        """,
                                        (
                                            t_id,
                                            float(c["amount_kes"]),
                                            c["mpesa_code"],
                                            f"Superadmin Confirmed ({c['mpesa_code']})",
                                        ),
                                    )
                                    if cur.rowcount > 0:
                                        cur.execute(
                                            """
                                            UPDATE cbe_teachers
                                            SET wallet_balance_kes = COALESCE(wallet_balance_kes, 0) + %s
                                            WHERE id = %s;
                                            """,
                                            (float(c["amount_kes"]), t_id),
                                        )
                            conn.commit()
                            st.success(f"Confirmed & credited {c['mpesa_code']}.")
                            st.rerun()
                        finally:
                            conn.close()
                elif c.get("ledger_id"):
                    if col5.button("Revoke", key=f"sa_rev_{c['id']}"):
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
                                cur.execute("DELETE FROM cbe_wallet_ledger WHERE id = %s;", (c["ledger_id"],))
                                cur.execute("DELETE FROM cbe_payments WHERE id = %s;", (c["id"],))
                            conn.commit()
                            st.warning(f"Revoked {c['mpesa_code']} and deducted KES {float(c['amount_kes']):,.2f}.")
                            st.rerun()
                        finally:
                            conn.close()

    with tab_teachers:
        conn = get_db_conn()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT id, full_name, phone_number, school_name, tsc_number,
                           wallet_balance_kes, is_active, terms_accepted_at, created_at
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
                            ref_code = f"SA-{sel_t['id']}-{datetime.now(EAT).strftime('%Y%m%d%H%M%S')}"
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
                    clean_pw = new_pw.strip()
                    if clean_pw and len(clean_pw) < 6:
                        st.error("Password must be at least 6 characters.")
                    else:
                        conn = get_db_conn()
                        try:
                            with conn.cursor() as cur:
                                if clean_pw:
                                    cur.execute(
                                        "UPDATE cbe_teachers SET password_hash = %s, is_active = %s WHERE id = %s;",
                                        (hash_password(clean_pw), toggle_active, sel_t["id"]),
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

    with tab_sys:
        st.subheader("Curriculum Bank Maintenance (CBC PP1–Grade 12 & 8-4-4 Form 3–4)")
        if st.button("Force Re-Sync Syllabus Bank & Clean Legacy Rows", type="primary", key="sa_resync_syllabus"):
            conn = get_db_conn()
            try:
                seed_all_syllabus_entries(conn)
                st.success("Syllabus bank & schemes synced (CBC PP1–Grade 12 & 8-4-4 Form 3–4; Stoichiometry removed).")
            except Exception as e:
                st.error(f"Syllabus sync failed: {e}")
            finally:
                conn.close()

        st.divider()
        st.subheader("Environment & Integration Status")
        txn_loaded = bool(get_secret("MPESA_TRANSACTION_TYPE") or get_secret("MPESA_TXN_TYPE"))
        env_checks = [
            ("DATABASE_URL", "PostgreSQL Database", bool(get_secret("DATABASE_URL")), True),
            ("SUPERADMIN_PASSWORD", "Superadmin Auth", bool(get_secret("SUPERADMIN_PASSWORD")), True),
            ("ADMIN_PHONE", f"Admin Phone ({get_secret('ADMIN_PHONE', DEFAULT_ADMIN_PHONE)})", bool(get_secret("ADMIN_PHONE")), True),
            ("MPESA_TILL_NUMBER", f"Buy Goods Till ({get_secret('MPESA_TILL_NUMBER', DEFAULT_MPESA_TILL)})", bool(get_secret("MPESA_TILL_NUMBER")), True),
            ("MPESA_ENV", f"Daraja Mode ({get_secret('MPESA_ENV', 'production')})", bool(get_secret("MPESA_ENV")), False),
            ("MPESA_CONSUMER_KEY", "Daraja Consumer Key (STK Push)", bool(get_secret("MPESA_CONSUMER_KEY")), False),
            ("MPESA_CONSUMER_SECRET", "Daraja Consumer Secret (STK Push)", bool(get_secret("MPESA_CONSUMER_SECRET")), False),
            ("MPESA_SHORTCODE", f"Daraja Store / HO ({get_secret('MPESA_SHORTCODE', DEFAULT_MPESA_SHORTCODE)})", bool(get_secret("MPESA_SHORTCODE")), False),
            ("MPESA_TRANSACTION_TYPE", f"Daraja Txn Type ({get_secret('MPESA_TRANSACTION_TYPE') or get_secret('MPESA_TXN_TYPE', 'CustomerBuyGoodsOnline')})", txn_loaded, False),
            ("MPESA_PASSKEY", "Daraja Passkey (STK Push)", bool(get_secret("MPESA_PASSKEY")), False),
            ("MPESA_CALLBACK_URL", "Daraja Callback URL", bool(get_secret("MPESA_CALLBACK_URL")), False),
            ("WEBHOOK_SECRET", "SMS Forwarder Webhook Secret", bool(get_secret("WEBHOOK_SECRET")), False),
            ("AT_API_KEY", "Africa's Talking SMS OTP Key", bool(get_secret("AT_API_KEY")), False),
            ("AT_USERNAME", f"Africa's Talking User ({get_secret('AT_USERNAME', 'Cbcschoolportal')})", bool(get_secret("AT_USERNAME")), False),
        ]

        env_rows = []
        for var_name, desc, is_set, is_required in env_checks:
            if is_set:
                badge = "Loaded"
            elif is_required:
                badge = "MISSING (Required)"
            else:
                badge = "Not Set (Optional / Default)"
            env_rows.append({
                "Variable": var_name,
                "Purpose": desc,
                "Status": badge,
            })

        st.dataframe(pd.DataFrame(env_rows), use_container_width=True, hide_index=True)
        st.divider()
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
    default_grade = matching_grades[0] if matching_grades else ("Form 4" if is_844 else "Grade 7")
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
    s_year = c4.number_input("Year", min_value=2024, max_value=2035, value=datetime.now(EAT).year, key="sw_year")

    subject_default_cc = get_subject_cc_values_pcis(s_area)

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
                st.caption("Edit outcomes, activities, competencies/PCIs, coursebooks, or reference page numbers before generating:")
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
                    c_cc = st.text_input(
                        "Competencies, Values & PCIs",
                        value=item.get("core_comp_values_pcis") or subject_default_cc,
                        key=f"{item_key}_cc",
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
                        "core_comp_values_pcis": c_cc.strip(),
                        "coursebook_1": c_cb1.strip(),
                        "coursebook_2": c_cb2.strip(),
                        "coursebook_3": c_cb3.strip(),
                        "reference_pages": c_pg.strip(),
                    }
                    st.divider()

        with st.expander(f"Add Custom {lbl_strand} / {lbl_sub} Not Listed Above", expanded=False):
            ct1, ct2 = st.columns(2)
            cust_strand = ct1.text_input(f"Custom {lbl_strand}", key=f"add_st_{scope_key}")
            cust_sub = ct2.text_input(f"Custom {lbl_sub}", key=f"add_sub_{scope_key}")
            ct3, ct4 = st.columns(2)
            cust_out = ct3.text_area("Specific Objectives / Outcomes", height=75, key=f"add_out_{scope_key}")
            cust_exp = ct4.text_area("Learning Experiences / Activities", height=75, key=f"add_exp_{scope_key}")
            cust_cc = st.text_input(
                "Competencies, Values & PCIs",
                value=subject_default_cc,
                key=f"add_cc_{scope_key}",
            )
            ct5, ct6, ct7 = st.columns([2, 2, 1.5])
            cust_kiq = ct5.text_input("Key Inquiry Questions", key=f"add_kiq_{scope_key}")
            cust_res = ct6.text_input("Learning Resources / Aids", key=f"add_res_{scope_key}")
            cust_pgs = ct7.text_input("Reference Page Nos", placeholder="e.g. pp. 45-50", key=f"add_pgs_{scope_key}")

        chosen_items = []
        for idx, item in enumerate(raw_chosen):
            merged = dict(item)
            if idx in custom_overrides:
                merged.update(custom_overrides[idx])
            if not (merged.get("core_comp_values_pcis") or "").strip():
                merged["core_comp_values_pcis"] = subject_default_cc
            chosen_items.append(merged)

        if cust_strand.strip() and cust_sub.strip():
            chosen_items.append({
                "strand": cust_strand.strip(),
                "sub_strand": cust_sub.strip(),
                "learning_outcomes": cust_out.strip() or f"By the end of the lesson, the learner should be able to explain {cust_sub.strip()}.",
                "key_inquiry_q": cust_kiq.strip(),
                "learning_experiences": cust_exp.strip(),
                "core_comp_values_pcis": cust_cc.strip() or subject_default_cc,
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
            "Marking & Closing Week",
            options=["None"] + list(range(10, 15)),
            index=4,
            key="sp_close_wk",
        )

        h_col1, h_col2 = st.columns([1.4, 2.6])
        holiday_wks = h_col1.multiselect(
            "Custom Holiday / Break Week(s)",
            options=list(range(1, 15)),
            default=[],
            key="sp_holiday_wks",
            help="Select any week(s) reserved for public holidays, sports, or school events.",
        )
        holiday_lbl = h_col2.text_input(
            "Holiday / Event Name",
            value="Public Holiday / School Break",
            placeholder="e.g. Good Friday & Easter Monday / Mashujaa Day / Sports Week",
            key="sp_holiday_lbl",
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
                    holiday_weeks=holiday_wks,
                    holiday_label=holiday_lbl,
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
                        (r.get("core_comp_values_pcis") or subject_default_cc),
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
        return

    st.subheader(f"Generated {selected_curr} Scheme: {s_grade} — {s_area} ({s_term} {s_year}) [{len(scheme_rows)} Lessons]")
    for row in scheme_rows:
        col_row_txt, col_del = st.columns([8, 1])
        pg_note = f" `[Pages: {row['reference_pages']}]`" if row.get("reference_pages") else ""
        col_row_txt.write(
            f"**Wk {row['week']} Lsn {row['lesson']}** | {row['strand']} -> *{row['sub_strand']}*{pg_note}"
        )

        if col_del.button("Delete", key=f"del_sw_{row['id']}"):
            conn = get_db_conn()
            try:
                with conn.cursor() as cur:
                    cur.execute("DELETE FROM cbe_schemes WHERE id=%s AND teacher_id=%s;", (row["id"], teacher["id"]))
                conn.commit()
                st.rerun()
            finally:
                conn.close()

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
        balance = float(teacher.get("wallet_balance_kes") or 0.0)
        till_number = get_secret("MPESA_TILL_NUMBER", DEFAULT_MPESA_TILL)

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
                                st.error(f"Insufficient wallet balance. Top up via M-Pesa Till {till_number}.")
                                return

                            new_bal = float(upd["wallet_balance_kes"])
                            debit_ref = f"SW-{teacher['id']}-{datetime.now(EAT).strftime('%Y%m%d%H%M%S')}"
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
                    f"Top up in the sidebar via **M-Pesa Prompt** or **M-Pesa Buy Goods Till `{till_number}`**. "
                    f"Need help? Call/SMS **{SUPPORT_DISPLAY_PHONE}** or "
                    f"[WhatsApp Support]({get_whatsapp_support_url('Hello Elimugo Support, I need help topping up my wallet.')})."
                )


# ==============================================================================
# 8B. ELIMUGO CHATBOT — AI SCHEME BUILDER & PORTAL ASSISTANT
# ==============================================================================
SUBJECT_ALIASES = {
    "math": "Mathematics",
    "maths": "Mathematics",
    "kisw": "Kiswahili",
    "eng": "English",
    "chem": "Chemistry",
    "bio": "Biology",
    "phyc": "Physics",
    "phys": "Physics",
    "agric": "Agriculture",
    "cre": "Christian Religious Education",
    "ire": "Islamic Religious Education",
    "hre": "Hindu Religious Education",
    "bst": "Business Studies",
    "comp": "Computer Studies",
    "geo": "Geography",
    "hist": "History and Government",
    "pretech": "Pre-Technical Studies",
    "pre-tech": "Pre-Technical Studies",
    "integrated science": "Integrated Science",
    "social studies": "Social Studies",
    "creative arts": "Creative Arts and Sports",
}


def _extract_scheme_plan(prompt: str, existing_plan: dict | None = None) -> dict | None:
    """Extracts or updates a scheme plan from natural teacher instructions."""
    q = prompt.lower().strip()

    refinement_words = [
        "coursebook", "book", "textbook", "klb", "oxford", "longhorn", "moran", "spotlight",
        "skip", "midterm", "mid-term", "exam", "opener", "lessons", "weeks", "term",
        "holiday", "holidays", "break",
    ]
    is_refinement = existing_plan is not None and any(w in q for w in refinement_words)

    build_triggers = [
        "prepare", "generate", "create", "build", "make", "draft",
        "scheme", "schemes", "spread", "plan",
    ]
    if not is_refinement and not any(t in q for t in build_triggers):
        return None

    plan = dict(existing_plan) if is_refinement else {
        "curriculum": st.session_state.get("active_curriculum", "CBC / CBE"),
        "grade": None,
        "learning_area": None,
        "term": st.session_state.get("sw_term", "Term 1"),
        "year": int(st.session_state.get("sw_year", datetime.now(EAT).year)),
        "start_week": 1,
        "end_week": 11,
        "lessons_per_week": 4,
        "include_opener": True,
        "midterm_week": 6,
        "exams_week": 12,
        "closing_week": 13,
        "holiday_weeks": [],
        "holiday_label": "Public Holiday / School Break",
        "custom_coursebook": "",
    }

    for f in EIGHT_FOUR_FOUR_FORMS:
        if f.lower() in q or f.lower().replace(" ", "") in q:
            plan["curriculum"] = "8-4-4"
            plan["grade"] = f
            break

    if not plan["grade"]:
        for g in sorted(CBC_GRADES, key=len, reverse=True):
            if g.lower() in q or g.lower().replace(" ", "") in q:
                plan["curriculum"] = "CBC / CBE"
                plan["grade"] = g
                break

    if not plan["grade"]:
        curr = plan["curriculum"]
        plan["grade"] = st.session_state.get(f"sw_grade_{curr}", "Grade 7")

    subject_pool = get_subjects_for_level(plan["curriculum"], plan["grade"])
    found_area = None
    for subj in sorted(subject_pool, key=len, reverse=True):
        if subj.lower() in q:
            found_area = subj
            break

    if not found_area:
        for alias, target in SUBJECT_ALIASES.items():
            if re.search(rf"\b{re.escape(alias)}\b", q):
                for s in subject_pool:
                    if target.lower() in s.lower():
                        found_area = s
                        break
            if found_area:
                break

    if found_area:
        plan["learning_area"] = found_area
    elif not plan["learning_area"]:
        curr, grd = plan["curriculum"], plan["grade"]
        plan["learning_area"] = st.session_state.get(f"sw_area_sel_{curr}_{grd}", subject_pool[0])

    term_match = re.search(r"term\s*([123])", q)
    if term_match:
        plan["term"] = f"Term {term_match.group(1)}"

    wk_match = re.search(r"(\d{1,2})\s*weeks?", q)
    if wk_match:
        plan["end_week"] = max(1, min(14, int(wk_match.group(1))))
        plan["exams_week"] = min(14, plan["end_week"] + 1) if plan["end_week"] < 14 else None
        plan["closing_week"] = min(14, plan["exams_week"] + 1) if (plan["exams_week"] and plan["exams_week"] < 14) else None

    lpw_match = re.search(r"(\d{1,2})\s*lessons?", q)
    if lpw_match:
        plan["lessons_per_week"] = max(1, min(12, int(lpw_match.group(1))))

    mid_match = re.search(r"(?:mid[\s-]*term|skip)\s*(?:week|wk)?\s*(\d{1,2})", q)
    if mid_match:
        plan["midterm_week"] = int(mid_match.group(1))
    elif "no midterm" in q or "no mid-term" in q:
        plan["midterm_week"] = None

    exam_match = re.search(r"exam[s]?\s*(?:week|wk)?\s*(\d{1,2})", q)
    if exam_match:
        plan["exams_week"] = int(exam_match.group(1))
        plan["closing_week"] = plan["exams_week"] + 1 if plan["exams_week"] < 14 else None

    if "no opener" in q:
        plan["include_opener"] = False

    hol_matches = re.findall(r"holiday[s]?\s*(?:on\s*)?(?:week|wk)[s]?\s*(\d{1,2})", q)
    if hol_matches:
        plan["holiday_weeks"] = sorted({int(w) for w in hol_matches if 1 <= int(w) <= 14})
    elif "no holiday" in q or "clear holiday" in q:
        plan["holiday_weeks"] = []

    hol_name_match = re.search(
        r"holiday[s]?\s*(?:week|wk)?\s*\d{1,2}\s*(?:for|:|-)\s*([A-Za-z0-9\s\-\&\'\(\)]{3,50})",
        prompt,
        re.IGNORECASE,
    )
    if hol_name_match:
        plan["holiday_label"] = hol_name_match.group(1).strip().rstrip(".")

    cb_match = re.search(r"(?:use|coursebook|book|textbook)\s*[:=-]?\s*([A-Za-z0-9\s\-\&\.\(\)]{4,60})", prompt, re.IGNORECASE)
    if cb_match:
        plan["custom_coursebook"] = cb_match.group(1).strip().rstrip(".")

    return plan


def _ai_draft_syllabus_entries(plan: dict, user_prompt: str) -> list[dict]:
    """Uses Gemini or OpenAI if configured to generate KICD entries when not yet in the DB."""
    gemini_key = get_secret("GEMINI_API_KEY") or get_secret("GOOGLE_API_KEY")
    openai_key = get_secret("OPENAI_API_KEY")
    if not (gemini_key or openai_key):
        return []

    is_844 = plan["curriculum"] == "8-4-4"
    ai_prompt = (
        f"Generate 6 KICD-aligned {plan['curriculum']} syllabus entries for {plan['grade']} {plan['learning_area']} ({plan['term']}). "
        f"Teacher request: '{user_prompt}'. "
        "Return ONLY a JSON array of objects with keys: "
        "strand, sub_strand, learning_outcomes, key_inquiry_q, learning_experiences, "
        "core_comp_values_pcis, learning_resources, assessment_methods. "
        + ("Use 8-4-4 Topic/Sub-Topic/Specific Objectives style." if is_844 else "Use CBC Strand/Sub-Strand/Specific Learning Outcomes style.")
    )

    raw_text = ""
    try:
        if gemini_key:
            url = f"https://googleapis.com{gemini_key}"
            resp = requests.post(
                url,
                json={"contents": [{"parts": [{"text": ai_prompt}]}], "generationConfig": {"temperature": 0.4}},
                timeout=20,
            )
            if resp.status_code == 200:
                raw_text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
        elif openai_key:
            resp = requests.post(
                "https://openai.com",
                headers={"Authorization": f"Bearer {openai_key}", "Content-Type": "application/json"},
                json={"model": "gpt-4o-mini", "messages": [{"role": "user", "content": ai_prompt}], "temperature": 0.4},
                timeout=20,
            )
            if resp.status_code == 200:
                raw_text = resp.json()["choices"][0]["message"]["content"]

        match = re.search(r"\[.*\]", raw_text, re.DOTALL)
        if match:
            data = json.loads(match.group(0))
            if isinstance(data, list):
                return data
    except Exception:
        pass
    return []


def _build_scheme_draft(plan: dict, user_prompt: str) -> tuple[list[dict], str]:
    conn = get_db_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT * FROM cbe_curriculum_bank
                WHERE curriculum = %s AND grade = %s AND learning_area ILIKE %s
                ORDER BY COALESCE(seq_order, id) ASC, id ASC;
                """,
                (plan["curriculum"], plan["grade"], plan["learning_area"]),
            )
            items = [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()

    source_label = "KICD Curriculum Bank"
    if not items:
        items = _ai_draft_syllabus_entries(plan, user_prompt)
        source_label = "Elimugo AI KICD Drafter"

    if not items:
        return [], ""

    if plan.get("custom_coursebook"):
        for it in items:
            it["coursebook_1"] = plan["custom_coursebook"]

    spread_rows = spread_topics_across_term(
        selected_items=items,
        start_week=plan["start_week"],
        end_week=plan["end_week"],
        lessons_per_week=plan["lessons_per_week"],
        include_opener=plan["include_opener"],
        midterm_week=plan["midterm_week"],
        exams_week=plan["exams_week"],
        closing_week=plan["closing_week"],
        holiday_weeks=plan.get("holiday_weeks", []),
        holiday_label=plan.get("holiday_label", "Public Holiday / School Break"),
        is_844=(plan["curriculum"] == "8-4-4"),
    )
    return spread_rows, source_label


def _commit_chatbot_scheme(teacher: dict, bundle: dict):
    plan = bundle["plan"]
    rows = bundle["rows"]
    default_cc = get_subject_cc_values_pcis(plan["learning_area"])

    records = [
        (
            teacher.get("school_id", 1),
            teacher["id"],
            plan["curriculum"],
            teacher["full_name"],
            plan["grade"],
            plan["learning_area"],
            plan["term"],
            int(plan["year"]),
            int(r["week"]),
            int(r["lesson"]),
            r["strand"],
            r["sub_strand"],
            r["learning_outcomes"],
            r.get("key_inquiry_q") or "",
            r.get("learning_experiences") or "",
            (r.get("core_comp_values_pcis") or default_cc),
            r.get("learning_resources") or "",
            r.get("coursebook_1") or "",
            r.get("coursebook_2") or "",
            r.get("coursebook_3") or "",
            r.get("reference_pages") or "",
            r.get("assessment_methods") or "",
            "",
        )
        for r in rows
    ]

    conn = get_db_conn()
    try:
        with conn.cursor() as cur:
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
                    plan["curriculum"],
                    plan["grade"],
                    plan["learning_area"],
                    plan["term"],
                    int(plan["year"]),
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
    finally:
        conn.close()

    curr, grade = plan["curriculum"], plan["grade"]
    st.session_state["active_curriculum"] = curr
    st.session_state[f"sw_grade_{curr}"] = grade
    st.session_state[f"sw_area_sel_{curr}_{grade}"] = plan["learning_area"]
    st.session_state["sw_term"] = plan["term"]
    st.session_state["sw_year"] = int(plan["year"])


def _answer_portal_question(prompt: str, teacher: dict | None) -> str:
    q = prompt.lower().strip()
    till = get_secret("MPESA_TILL_NUMBER", DEFAULT_MPESA_TILL)
    name = teacher["full_name"].split()[0] if teacher else "Mwalimu"
    bal = float(teacher.get("wallet_balance_kes") or 0.0) if teacher else 0.0

    if any(w in q for w in ["pay", "mpesa", "m-pesa", "till", "top up", "topup", "deposit", "wallet", "balance"]):
        bal_txt = f"Your wallet balance is **KES {bal:,.2f}**. " if teacher else ""
        return (
            f"Habari {name}! {bal_txt}Top up via:\n"
            f"1. **Instant M-Pesa PIN Prompt** in the left sidebar under **Account Wallet**.\n"
            f"2. Or **Lipa na M-Pesa -> Buy Goods Till `{till}`**, then enter your 10-character receipt code.\n"
            f"3. Each scheme session costs **KES {SCHEME_DOWNLOAD_FEE_KES:.0f}** (1st scheme is FREE for new accounts)."
        )

    if any(w in q for w in ["free", "price", "cost", "how much", "charges", "fee"]):
        return (
            f"New accounts get **1 Free Scheme Download (KES {SCHEME_DOWNLOAD_FEE_KES:.0f} welcome credit)** immediately! "
            f"After that, each scheme session costs **KES {SCHEME_DOWNLOAD_FEE_KES:.0f}** and includes both **PDF** and **Word (.docx)**."
        )

    if any(w in q for w in ["password", "forgot", "reset", "login", "otp", "code"]):
        return (
            f"Click the **Reset Password** tab on the login page to get a **6-digit SMS code**. "
            f"If it doesn't arrive within 1 minute, tap **WhatsApp Support ({SUPPORT_DISPLAY_PHONE})** below."
        )

    return (
        f"Habari {name}! Tell me the **Class/Form, Subject, Term, and Weeks** to build a scheme instantly — for example:\n"
        f"• *'Prepare Grade 7 Integrated Science Term 1 for 11 weeks, 4 lessons'*\n"
        f"• *'Create Form 4 Chemistry Term 1 scheme for 10 weeks, holiday week 5 for Mashujaa Day'*\n"
        f"• *'Use KLB Chemistry Book 4'* (to update a draft)\n\n"
        f"Or ask about **M-Pesa Till `{till}`**, **1st Free Scheme**, or **Password Reset**."
    )


def render_elimugo_chatbot(teacher: dict | None = None):
    st.markdown(
        """
        <style>
        div[data-testid="stPopover"] {
            position: fixed;
            bottom: 22px;
            right: 22px;
            z-index: 9999;
        }
        div[data-testid="stPopover"] > button {
            background: linear-gradient(135deg, #008037 0%, #00a84f 100%) !important;
            color: #ffffff !important;
            border: none !important;
            border-radius: 999px !important;
            padding: 0.62rem 1.25rem !important;
            font-weight: 700 !important;
            box-shadow: 0 6px 18px rgba(0, 128, 55, 0.35) !important;
        }
        div[data-testid="stPopover"] > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 22px rgba(0, 128, 55, 0.45) !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    if "elimugo_chat_msgs" not in st.session_state:
        first_name = teacher["full_name"].split()[0] if teacher else "Mwalimu"
        st.session_state["elimugo_chat_msgs"] = [
            {
                "role": "assistant",
                "text": (
                    f"Habari {first_name}! I'm **Elimugo Assistant**. "
                    f"Tell me your **Class/Form, Subject, Term & Weeks** (plus any holiday weeks) to prepare your Scheme of Work, "
                    f"or ask about **M-Pesa Till** top-ups & downloads!"
                ),
            }
        ]

    with st.popover("Elimugo Assistant"):
        st.markdown("#### Elimugo Chatbot")
        st.caption("KICD Scheme Builder & M-Pesa Support")

        q1, q2 = st.columns(2)
        quick_q = None
        if q1.button("Build Active Subject", use_container_width=True, key="el_chat_build_cur"):
            curr = st.session_state.get("active_curriculum", "CBC / CBE")
            g = st.session_state.get(f"sw_grade_{curr}", "Grade 7")
            a = st.session_state.get(f"sw_area_sel_{curr}_{g}", "Integrated Science")
            t = st.session_state.get("sw_term", "Term 1")
            quick_q = f"Prepare {g} {a} {t} scheme for 11 weeks, 4 lessons"

        if q2.button("M-Pesa Top-Up Help", use_container_width=True, key="el_chat_mpesa"):
            quick_q = "How do I top up my wallet via M-Pesa?"

        with st.container(height=270, border=True):
            for m in st.session_state["elimugo_chat_msgs"]:
                with st.chat_message(m["role"]):
                    st.markdown(m["text"])

        pending = st.session_state.get("elimugo_pending_scheme")
        if pending:
            p = pending["plan"]
            if teacher:
                if st.button(
                    f"Save & Open {p['grade']} {p['learning_area']} ({len(pending['rows'])} Lessons)",
                    type="primary",
                    use_container_width=True,
                    key="el_chat_save_btn",
                ):
                    _commit_chatbot_scheme(teacher, pending)
                    st.session_state.pop("elimugo_pending_scheme", None)
                    st.session_state["elimugo_chat_msgs"].append({
                        "role": "assistant",
                        "text": (
                            f"Saved! **{p['grade']} {p['learning_area']} ({p['term']} {p['year']})** is now loaded in your "
                            f"workspace—scroll down to edit rows or download **PDF / Word (.docx)**."
                        ),
                    })
                    st.rerun()
            else:
                st.info("Sign in or create a free account above to save and download this scheme!")

        with st.form("elimugo_chatbot_form", clear_on_submit=True):
            inp_col, btn_col = st.columns([4.5, 1.5])
            typed_q = inp_col.text_input(
                "Message Elimugo...",
                placeholder="e.g. Grade 8 Maths Term 1, 11 weeks, holiday wk 5...",
                label_visibility="collapsed",
            )
            sent = btn_col.form_submit_button("Send", type="primary", use_container_width=True)

        active_q = quick_q or (typed_q.strip() if sent and typed_q.strip() else None)
        if active_q:
            st.session_state["elimugo_chat_msgs"].append({"role": "user", "text": active_q})

            existing_plan = pending["plan"] if pending else None
            plan = _extract_scheme_plan(active_q, existing_plan)

            if plan:
                rows, src = _build_scheme_draft(plan, active_q)
                if rows:
                    st.session_state["elimugo_pending_scheme"] = {"plan": plan, "rows": rows}
                    topics = ", ".join(list(dict.fromkeys(r["strand"] for r in rows))[:4])
                    cb_note = f"\n• **Coursebook:** {plan['custom_coursebook']}" if plan.get("custom_coursebook") else ""
                    hol_note = (
                        f"\n• **Holiday Week(s):** Wk {', '.join(map(str, plan['holiday_weeks']))} ({plan.get('holiday_label', 'Public Holiday')})"
                        if plan.get("holiday_weeks") else ""
                    )
                    reply = (
                        f"Prepared **{plan['curriculum']} — {plan['grade']} {plan['learning_area']}** "
                        f"(**{plan['term']} {plan['year']}**):\n"
                        f"• **Schedule:** {len(rows)} lessons ({plan['lessons_per_week']}/wk, Weeks {plan['start_week']}–{plan['end_week']})\n"
                        f"• **Topics:** {topics}...{cb_note}{hol_note}\n"
                        f"• **Source:** {src}\n\n"
                        f"Tap **Save & Open** below, or reply with changes (e.g. *'use KLB Book 4'* or *'holiday week 8'*)."
                    )
                else:
                    reply = (
                        f"No default syllabus rows found for **{plan['grade']} — {plan['learning_area']}** yet. "
                        f"Add `GEMINI_API_KEY` or `OPENAI_API_KEY` in Secrets to auto-draft custom subjects, "
                        f"or use **Add Custom Strand / Sub-Strand** in the workspace."
                    )
            else:
                reply = _answer_portal_question(active_q, teacher)

            st.session_state["elimugo_chat_msgs"].append({"role": "assistant", "text": reply})
            st.rerun()

        f1, f2 = st.columns([2.4, 1])
        wa_msg = (
            f"Hello Elimugo Support, I am {teacher['full_name']} ({teacher['phone_number']}) and I need help."
            if teacher
            else "Hello Elimugo Support, I need assistance with Elimugo Schemes of Work."
        )
        f1.link_button(
            f"WhatsApp Support ({SUPPORT_DISPLAY_PHONE})",
            url=get_whatsapp_support_url(wa_msg),
            use_container_width=True,
        )
        if f2.button("Clear", use_container_width=True, key="el_chat_clear"):
            st.session_state.pop("elimugo_chat_msgs", None)
            st.session_state.pop("elimugo_pending_scheme", None)
            st.rerun()


# ==============================================================================
# 9. APP ENTRY POINT
# ==============================================================================
def main():
    st.set_page_config(page_title="Kenya Schemes of Work Portal", layout="wide")
    inject_visitor_ui_css()
    init_all_tables()

    if st.session_state.get("is_superadmin"):
        cached_teacher = st.session_state.get("teacher_user")
        if cached_teacher and not get_active_teacher(cached_teacher["id"]):
            st.session_state.clear()
            st.error("Your account has been deactivated.")
            st.rerun()
        render_superadmin_dashboard()
        return

    teacher = require_teacher_login()
    if teacher:
        render_schemes_workspace(teacher)

    render_elimugo_chatbot(teacher)


if __name__ == "__main__":
    main()
