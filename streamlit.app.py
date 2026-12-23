import io
import os
import base64
import random
import hashlib
import secrets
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

# ==============================================================================
# 0. CONSTANTS, PAYMENT SETTINGS & CURRICULUM CONFIGURATIONS (CBC/CBE & 8-4-4)
# ==============================================================================
SCHEME_DOWNLOAD_FEE_KES = 25.0
DEFAULT_MPESA_TILL = "5218741"
DEFAULT_ADMIN_PHONE = "254704470022"
SUPPORT_DISPLAY_PHONE = "0704470022"

CURRICULUM_OPTIONS = ["CBC / CBE", "8-4-4"]

CBC_GRADES = [
    "PP1", "PP2",
    "Grade 1", "Grade 2", "Grade 3",
    "Grade 4", "Grade 5", "Grade 6",
    "Grade 7", "Grade 8", "Grade 9",
    "Grade 10", "Grade 11", "Grade 12",
]

EIGHT_FOUR_FOUR_FORMS = [
    "Form 3", "Form 4",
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
        return EIGHT_FOUR_FOUR_SECONDARY_SUBJECTS
    return CBC_LEVEL_SUBJECT_MAP.get(grade, CBC_ALL_LEARNING_AREAS)

def get_level_badge(curriculum: str, grade: str) -> str:
    if curriculum == "8-4-4":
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
# 1. DATABASE CONNECTION & SCHEMA INITIALIZATION
# ==============================================================================
def get_db_conn():
    db_url = get_secret("DATABASE_URL")
    return psycopg2.connect(db_url, cursor_factory=RealDictCursor)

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

        conn.commit()
        seed_all_syllabus_entries(conn)
    finally:
        conn.close()
    return True

# ==============================================================================
# 2. AUTH, AFRICA'S TALKING SMS OTP, TEXT SANITIZATION & HELPERS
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
        return False, "Africa's Talking AT_API_KEY not found in Railway Variables."

    try:
        host = "africastalking.com" if at_user == "sandbox" else "africastalking.com"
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
# 3B. M-PESA STK PUSH & QUERY VERIFICATION (SANDBOX & BUY GOODS TILL)
# ==============================================================================
def _get_mpesa_config() -> dict:
    env = get_secret("MPESA_ENV", "sandbox").strip().lower()
    is_live = env in {"live", "production"}
    default_sc = DEFAULT_MPESA_TILL if is_live else "174379"
    shortcode = get_secret("MPESA_SHORTCODE", default_sc).strip()
    till_number = get_secret("MPESA_TILL_NUMBER", default_sc).strip() if is_live else shortcode
    default_txn = "CustomerBuyGoodsOnline" if is_live else "CustomerPayBillOnline"
    return {
        "env": "live" if is_live else "sandbox",
        "base_url": "https://safaricom.co.ke" if is_live else "https://safaricom.co.ke",
        "consumer_key": get_secret("MPESA_CONSUMER_KEY").strip(),
        "consumer_secret": get_secret("MPESA_CONSUMER_SECRET").strip(),
        "shortcode": shortcode,
        "till_number": till_number,
        "passkey": get_secret("MPESA_PASSKEY").strip(),
        "callback_url": get_secret("MPESA_CALLBACK_URL").strip(),
        "txn_type": get_secret("MPESA_TXN_TYPE", default_txn).strip(),
    }

def _get_daraja_token(cfg: dict) -> str | None:
    resp = requests.get(
        cfg["base_url"] + "/oauth/v1/generate?grant_type=client_credentials",
        auth=(cfg["consumer_key"], cfg["consumer_secret"]),
        timeout=10,
    )
    return resp.json().get("access_token")

def trigger_mpesa_stk_push(phone_254: str, amount_kes: float) -> tuple[bool, str]:
    cfg = _get_mpesa_config()
    if not all([cfg["consumer_key"], cfg["consumer_secret"], cfg["passkey"], cfg["callback_url"]]):
        return False, "STK Push not configured yet. Pay via M-Pesa Till below and verify your receipt code."

    try:
        token = _get_daraja_token(cfg)
        if not token:
            return False, "Could not authenticate with M-Pesa Daraja. Check Consumer Key and Secret."

        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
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
            cfg["base_url"] + "/mpesa/stkpush/v1/processrequest",
            json=payload,
            headers={"Authorization": f"Bearer {token}"},
            timeout=15,
        )
        data = stk_resp.json()
        if data.get("ResponseCode") == "0":
            return True, data["CheckoutRequestID"]
        return False, data.get("errorMessage") or data.get("ResponseDescription") or "STK Push failed."
    except Exception as e:
        return False, f"M-Pesa request error: {e}"

def verify_and_credit_stk_query(checkout_id: str, teacher_id: int) -> tuple[bool, str]:
    cfg = _get_mpesa_config()
    if not all([cfg["consumer_key"], cfg["consumer_secret"], cfg["passkey"]]):
        return False, "Daraja credentials missing."

    try:
        token = _get_daraja_token(cfg)
        if not token:
            return False, "Could not authenticate with M-Pesa Daraja."

        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        password = base64.b64encode(f"{cfg['shortcode']}{cfg['passkey']}{timestamp}".encode()).decode()

        q_resp = requests.post(
            cfg["base_url"] + "/mpesa/stkpushquery/v1/query",
            json={
                "BusinessShortCode": cfg["shortcode"],
                "Password": password,
                "Timestamp": timestamp,
                "CheckoutRequestID": checkout_id,
            },
            headers={"Authorization": f"Bearer {token}"},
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
# 4. SIDEBAR: MY PROFILE, CHANGE PASSWORD, M-PESA TILL TOP-UP & WALLET HISTORY
# ==============================================================================
def render_sidebar_profile_and_wallet(user: dict):
    saved_grades = parse_csv_list(user.get("assigned_grades", ""))
    saved_areas = parse_csv_list(user.get("assigned_learning_areas", ""))
    balance = get_teacher_balance(user["id"])

    till_number = get_secret("MPESA_TILL_NUMBER", DEFAULT_MPESA_TILL)
    admin_254 = normalize_ke_phone(get_secret("ADMIN_PHONE", DEFAULT_ADMIN_PHONE))

    # --- MY PROFILE CARD ---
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

    # --- ACCOUNT WALLET, M-PESA TILL TOP-UP & TRANSACTION HISTORY ---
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
                stk_amt = st.number_input("Amount (KES)", min_value=25.0, max_value=50000.0, value=100.0, step=25.0)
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
                        st.error("Enter a valid 10-character alphanumeric M-Pesa code (e.g. SLK98A42PQ).")
                    else:
                        conn = get_db_conn()
                        try:
                            with conn.cursor() as cur:
                                cur.execute("SELECT id FROM cbe_wallet_ledger WHERE reference = %s;", (mpesa_code,))
                                if cur.fetchone():
                                    st.error("This M-Pesa code has already been credited.")
                                else:
                                    cur.execute(
                                        """
                                        SELECT amount_kes FROM cbe_payments
                                        WHERE mpesa_code = %s AND status = 'CONFIRMED';
                                        """,
                                        (mpesa_code,),
                                    )
                                    confirmed_row = cur.fetchone()
                                    if confirmed_row:
                                        credit_amt = float(confirmed_row["amount_kes"])
                                        status_msg = f"Verified & credited KES {credit_amt:,.2f}!"
                                    else:
                                        credit_amt = float(paid_kes)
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
                                                f"TILL-{till_number}",
                                                sender_phone or user["phone_number"],
                                                f"Wallet Top-Up (Till {till_number})",
                                                credit_amt,
                                                mpesa_code,
                                                user["full_name"],
                                            ),
                                        )
                                        status_msg = f"Credited KES {credit_amt:,.2f} (Till {till_number})."

                                    cur.execute(
                                        """
                                        INSERT INTO cbe_wallet_ledger (
                                            teacher_id, txn_type, amount_kes, reference, description
                                        ) VALUES (%s, 'CREDIT', %s, %s, %s);
                                        """,
                                        (
                                            user["id"],
                                            credit_amt,
                                            mpesa_code,
                                            f"M-Pesa Till {till_number} ({mpesa_code})",
                                        ),
                                    )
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
                                    conn.commit()
                                    st.session_state["teacher_user"]["wallet_balance_kes"] = new_bal
                                    st.success(f"{status_msg} New balance: KES {new_bal:,.2f}")
                                    st.rerun()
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

        st.markdown(
            f'<small>Support: <b>{SUPPORT_DISPLAY_PHONE}</b> | '
            f'<a href="https://wa.me{admin_254}" target="_blank" rel="noopener noreferrer">WhatsApp Help</a></small>',
            unsafe_allow_html=True,
        )

    if normalize_ke_phone(user.get("phone_number", "")) == admin_254:
        if st.sidebar.button("Open Superadmin Control Center", type="primary", use_container_width=True):
            st.session_state["is_superadmin"] = True
            st.rerun()

    if st.sidebar.button("Sign Out", use_container_width=True):
        st.session_state.pop("teacher_user", None)
        st.session_state.pop("unlocked_schemes", None)
        st.rerun()
        wa_sb_url = "https://" + "wa.me/" + admin_254
        st.markdown(
            f'<small>Support: <b>{SUPPORT_DISPLAY_PHONE}</b> | '
            f'<a href="{wa_sb_url}" target="_blank" rel="noopener noreferrer">WhatsApp Help</a></small>',
            unsafe_allow_html=True,
        )
