import io
import os
import hashlib
import secrets
from datetime import datetime
import pandas as pd
import streamlit as st
import psycopg2
from psycopg2.extras import RealDictCursor, execute_values
from fpdf import FPDF
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.section import WD_ORIENT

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

COMMON_LEARNING_AREAS = [
    # CBC / CBE Learning Areas
    "Mathematics",
    "English",
    "Kiswahili",
    "Integrated Science",
    "Science and Technology",
    "Agriculture and Nutrition",
    "Pre-Technical Studies",
    "Social Studies",
    "Creative Arts and Sports",
    "CRE / IRE / HRE",
    "Environmental Activities",
    "Biology (STEM)",
    "Chemistry (STEM)",
    "Physics (STEM)",
    "Computer Studies (STEM)",
    "Business Studies (Social Sciences)",
    "History and Citizenship (Social Sciences)",
    "Geography (Social Sciences)",
    "Sports and Recreation (Arts & Sports)",
    # 8-4-4 Subjects
    "Biology",
    "Chemistry",
    "Physics",
    "History and Government",
    "Geography",
    "Business Studies",
    "Agriculture",
    "Home Science",
    "Computer Studies",
    "CRE",
    "IRE",
    "French",
    "German",
    "Music",
]

CURRICULUM_SEED_DATA = [
    # --- CBC / CBE SEED DATA ---
    {
        "curriculum": "CBC / CBE",
        "grade": "Grade 4",
        "learning_area": "Science and Technology",
        "strand": "Living Things and Their Environment",
        "sub_strand": "Plants",
        "learning_outcomes": "By the end of the sub-strand, the learner should be able to:\na) identify the main parts of a plant,\nb) state the functions of roots, stem, and leaves,\nc) appreciate the importance of plants in the environment.",
        "key_inquiry_q": "How do different parts help a plant to survive?",
        "learning_experiences": "Learners take a nature walk within the school compound to uproot a small weed, observe its parts, and draw a labelled diagram.",
        "learning_resources": "Uprooted weed sample, hand lens, charts, Science & Technology Grade 4 Bk",
        "coursebook_1": "KLB Science & Technology Grade 4 Learner's Bk",
        "coursebook_2": "Oxford Active Science & Tech Grade 4",
        "coursebook_3": "KLB Grade 4 Teacher's Guide & KICD Design",
        "assessment_methods": "Drawing rubric, observation, written short quiz",
    },
    {
        "curriculum": "CBC / CBE",
        "grade": "Grade 5",
        "learning_area": "Agriculture and Nutrition",
        "strand": "Conservation of Resources",
        "sub_strand": "Soil Conservation",
        "learning_outcomes": "By the end of the sub-strand, the learner should be able to:\na) identify sites for soil improvement in the school or community,\nb) construct an organic waste pit for soil fertility,\nc) value the role of organic manure in crop production.",
        "key_inquiry_q": "How can we turn kitchen and farm waste into useful manure?",
        "learning_experiences": "Learners in groups dig a shallow compost pit, layer dry leaves, kitchen waste, and topsoil, and sprinkle water.",
        "learning_resources": "Jembe, spade, dry leaves, kitchen refuse, watering can",
        "coursebook_1": "KLB Agriculture & Nutrition Grade 5 Learner's Bk",
        "coursebook_2": "Longhorn Agriculture Grade 5 Workbook",
        "coursebook_3": "KLB Grade 5 Teacher's Guide",
        "assessment_methods": "Project checklist, observation, group presentation",
    },
    {
        "curriculum": "CBC / CBE",
        "grade": "Grade 6",
        "learning_area": "Mathematics",
        "strand": "Numbers",
        "sub_strand": "Whole Numbers - Place Value and Total Value",
        "learning_outcomes": "By the end of the sub-strand, the learner should be able to:\na) identify place value of digits up to millions,\nb) determine total value of digits up to millions,\nc) apply place value knowledge in real-life financial contexts.",
        "key_inquiry_q": "How does changing the position of a digit affect its value?",
        "learning_experiences": "Learners use place value tins, abacus, and number cards in pairs to represent 7-digit numbers and read them aloud.",
        "learning_resources": "Place value charts, abacus, number cards",
        "coursebook_1": "KLB Visionary Mathematics Grade 6 Learner's Bk",
        "coursebook_2": "Oxford Let's Do Mathematics Grade 6",
        "coursebook_3": "KLB Mathematics Grade 6 Teacher's Guide",
        "assessment_methods": "Written exercise, peer assessment, oral questioning",
    },
    {
        "curriculum": "CBC / CBE",
        "grade": "Grade 7",
        "learning_area": "Integrated Science",
        "strand": "Scientific Investigation",
        "sub_strand": "Laboratory Apparatus and Instruments",
        "learning_outcomes": "By the end of the sub-strand, the learner should be able to:\na) identify common laboratory apparatus used for heating and measuring,\nb) demonstrate safe handling and storage of glassware,\nc) observe safety rules in the science laboratory.",
        "key_inquiry_q": "Why must specific apparatus be used for different laboratory tasks?",
        "learning_experiences": "Learners examine real apparatus (Bunsen burner, measuring cylinder, beaker, conical flask) in stations and record their uses.",
        "learning_resources": "Laboratory glassware, Bunsen burner, safety chart",
        "coursebook_1": "KLB Top Scholar Integrated Science Grade 7",
        "coursebook_2": "Oxford Active Integrated Science Grade 7",
        "coursebook_3": "KLB Top Scholar Teacher's Guide & KICD Design",
        "assessment_methods": "Practical observation checklist, lab safety quiz",
    },
    {
        "curriculum": "CBC / CBE",
        "grade": "Grade 7",
        "learning_area": "Integrated Science",
        "strand": "Mixtures, Elements and Compounds",
        "sub_strand": "Separation of Mixtures",
        "learning_outcomes": "By the end of the sub-strand, the learner should be able to:\na) classify mixtures as homogeneous or heterogeneous,\nb) separate solid-liquid mixtures using filtration and decantation,\nc) apply separation techniques in daily life (water purification).",
        "key_inquiry_q": "How can we obtain clean water from muddy water?",
        "learning_experiences": "Learners set up a filter funnel with filter paper and separate a mixture of sand and water in small lab groups.",
        "learning_resources": "Beakers, filter funnel, filter paper, sand, water, stirring rod",
        "coursebook_1": "KLB Top Scholar Integrated Science Grade 7",
        "coursebook_2": "Moran Integrated Science Grade 7",
        "coursebook_3": "KLB Grade 7 Teacher's Guide",
        "assessment_methods": "Practical assessment rubric, lab report evaluation",
    },
    {
        "curriculum": "CBC / CBE",
        "grade": "Grade 8",
        "learning_area": "Pre-Technical Studies",
        "strand": "Foundations of Pre-Technical Studies",
        "sub_strand": "Safety in the Work Environment",
        "learning_outcomes": "By the end of the sub-strand, the learner should be able to:\na) identify potential fire and electrical hazards in a workshop,\nb) select appropriate personal protective equipment (PPE) for specific tasks,\nc) demonstrate basic fire safety response procedures.",
        "key_inquiry_q": "How do safety practices prevent accidents in technical workshops?",
        "learning_experiences": "Learners inspect a workshop safety chart, match PPE items to tasks, and simulate an emergency evacuation drill.",
        "learning_resources": "PPE samples (goggles, gloves, apron), fire safety poster",
        "coursebook_1": "KLB Pre-Technical Studies Grade 8",
        "coursebook_2": "Longhorn Pre-Technical Studies Grade 8",
        "coursebook_3": "KICD Pre-Technical Curriculum Design & TG",
        "assessment_methods": "Observation, role-play rubric, written questions",
    },
    {
        "curriculum": "CBC / CBE",
        "grade": "Grade 9",
        "learning_area": "Mathematics",
        "strand": "Numbers",
        "sub_strand": "Indices and Logarithms",
        "learning_outcomes": "By the end of the sub-strand, the learner should be able to:\na) express numbers in index form,\nb) apply the laws of indices to simplify algebraic expressions,\nc) solve simple equations involving indices.",
        "key_inquiry_q": "How do laws of indices simplify calculations with very large or small numbers?",
        "learning_experiences": "Learners work in pairs to derive multiplication and division laws of indices using base-2 and base-10 examples.",
        "learning_resources": "Number cards, scientific calculators",
        "coursebook_1": "KLB Top Scholar Mathematics Grade 9",
        "coursebook_2": "Oxford Active Mathematics Grade 9",
        "coursebook_3": "KLB Grade 9 Teacher's Guide",
        "assessment_methods": "Worked examples review, peer marking, written exercise",
    },
    # --- 8-4-4 SEED DATA (TOPIC / SUB-TOPIC MAPPED TO STRAND / SUB-STRAND) ---
    {
        "curriculum": "8-4-4",
        "grade": "Form 1",
        "learning_area": "Biology",
        "strand": "Introduction to Biology",
        "sub_strand": "Definition, Branches and Importance of Biology",
        "learning_outcomes": "By the end of the lesson, the learner should be able to:\na) define the term Biology,\nb) state the main branches of Biology (Botany and Zoology),\nc) explain the importance of studying Biology in daily life.",
        "key_inquiry_q": "How is the study of living things relevant to medicine, agriculture, and conservation?",
        "learning_experiences": "Teacher leads class discussion on branches of Biology; learners list careers related to Biology in groups.",
        "learning_resources": "Charts on branches of Biology, specimens of plants and insects",
        "coursebook_1": "KLB Secondary Biology Form 1 Students' Book",
        "coursebook_2": "Longhorn Secondary Biology Form 1",
        "coursebook_3": "KLB Biology Form 1 Teachers' Guide",
        "assessment_methods": "Oral questions, class exercise, assignment",
    },
    {
        "curriculum": "8-4-4",
        "grade": "Form 2",
        "learning_area": "Chemistry",
        "strand": "Structure of the Atom and the Periodic Table",
        "sub_strand": "Atomic Number, Mass Number and Isotopes",
        "learning_outcomes": "By the end of the lesson, the learner should be able to:\na) define atomic number, mass number, and isotopes,\nb) calculate relative atomic mass from isotopic abundances,\nc) write electron arrangements of the first 20 elements.",
        "key_inquiry_q": "Why do atoms of the same element sometimes have different mass numbers?",
        "learning_experiences": "Learners draw atomic structures of chlorine-35 and chlorine-37 and compute RAM in pairs.",
        "learning_resources": "Periodic table chart, atomic model kits, calculators",
        "coursebook_1": "KLB Secondary Chemistry Form 2 Students' Book",
        "coursebook_2": "Principles of Chemistry Form 2",
        "coursebook_3": "KLB Chemistry Form 2 Teachers' Guide",
        "assessment_methods": "Structured calculation test, chalkboard practice",
    },
    {
        "curriculum": "8-4-4",
        "grade": "Form 3",
        "learning_area": "Mathematics",
        "strand": "Quadratic Expressions and Equations (II)",
        "sub_strand": "Solving Quadratic Equations by Completing the Square & Formula",
        "learning_outcomes": "By the end of the lesson, the learner should be able to:\na) solve quadratic equations by completing the square,\nb) derive and apply the quadratic formula,\nc) form quadratic equations from given roots.",
        "key_inquiry_q": "When is the quadratic formula preferred over factorization?",
        "learning_experiences": "Teacher demonstrates derivation of the quadratic formula; learners solve practice problems from KLB Bk 3.",
        "learning_resources": "KNEC Mathematical tables, scientific calculators, graph board",
        "coursebook_1": "KLB Secondary Mathematics Form 3 Students' Book",
        "coursebook_2": "Advancing in Mathematics Form 3",
        "coursebook_3": "KLB Mathematics Form 3 Teachers' Guide",
        "assessment_methods": "Worked examples, timed quiz, homework review",
    },
    {
        "curriculum": "8-4-4",
        "grade": "Form 4",
        "learning_area": "History and Government",
        "strand": "Devolved Government in Kenya",
        "sub_strand": "Objectives, Principles and Structure of County Governments",
        "learning_outcomes": "By the end of the lesson, the learner should be able to:\na) state the objectives of devolution of government in Kenya,\nb) explain the structure and functions of County Assembly and County Executive,\nc) discuss challenges facing county governments in Kenya.",
        "key_inquiry_q": "How does devolution promote equitable development across Kenyan counties?",
        "learning_experiences": "Learners analyze Chapter 11 of the Constitution of Kenya 2010 and debate successes and challenges of devolution.",
        "learning_resources": "Constitution of Kenya (2010), chart on county structure",
        "coursebook_1": "KLB History and Government Form 4 Students' Book",
        "coursebook_2": "Evolving World History Form 4",
        "coursebook_3": "KLB History Form 4 Teachers' Guide",
        "assessment_methods": "Essay question, oral questioning, group discussion",
    },
]

# ==============================================================================
# 1. DATABASE CONNECTION & SCHEMA INITIALIZATION
# ==============================================================================
def get_db_conn():
    db_url = st.secrets.get("DATABASE_URL") or os.environ.get("DATABASE_URL")
    return psycopg2.connect(db_url, cursor_factory=RealDictCursor)

def init_all_tables():
    conn = get_db_conn()
    try:
        with conn.cursor() as cur:
            # 1. Teachers & Prepaid Wallet Balance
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

            # 2. Wallet Ledger (Welcome Credit, Absa 303030 Top-Ups, KES 25 Debits)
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

            # 3. Payments Audit Table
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

            # 4. Schemes of Work (CBC/CBE & 8-4-4 + 3 Coursebooks + Uncovered Rollover)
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
                    learning_resources TEXT DEFAULT '',
                    coursebook_1 TEXT DEFAULT '',
                    coursebook_2 TEXT DEFAULT '',
                    coursebook_3 TEXT DEFAULT '',
                    assessment_methods TEXT DEFAULT '',
                    reflection TEXT DEFAULT '',
                    is_covered BOOLEAN DEFAULT FALSE,
                    carried_from_term TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT NOW()
                );
            """)
            cur.execute("ALTER TABLE cbe_schemes ADD COLUMN IF NOT EXISTS teacher_id INT DEFAULT NULL;")
            cur.execute("ALTER TABLE cbe_schemes ADD COLUMN IF NOT EXISTS curriculum TEXT DEFAULT 'CBC / CBE';")
            cur.execute("ALTER TABLE cbe_schemes ADD COLUMN IF NOT EXISTS coursebook_1 TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_schemes ADD COLUMN IF NOT EXISTS coursebook_2 TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_schemes ADD COLUMN IF NOT EXISTS coursebook_3 TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_schemes ADD COLUMN IF NOT EXISTS is_covered BOOLEAN DEFAULT FALSE;")
            cur.execute("ALTER TABLE cbe_schemes ADD COLUMN IF NOT EXISTS carried_from_term TEXT DEFAULT '';")

            # 5. Curriculum Dropdown Bank (CBC/CBE & 8-4-4 + 3 Coursebooks)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS cbe_curriculum_bank (
                    id SERIAL PRIMARY KEY,
                    curriculum TEXT DEFAULT 'CBC / CBE',
                    grade TEXT NOT NULL,
                    learning_area TEXT NOT NULL,
                    strand TEXT NOT NULL,
                    sub_strand TEXT NOT NULL,
                    learning_outcomes TEXT NOT NULL,
                    key_inquiry_q TEXT DEFAULT '',
                    learning_experiences TEXT DEFAULT '',
                    learning_resources TEXT DEFAULT '',
                    coursebook_1 TEXT DEFAULT '',
                    coursebook_2 TEXT DEFAULT '',
                    coursebook_3 TEXT DEFAULT '',
                    assessment_methods TEXT DEFAULT '',
                    UNIQUE (curriculum, grade, learning_area, strand, sub_strand)
                );
            """)
            cur.execute("ALTER TABLE cbe_curriculum_bank ADD COLUMN IF NOT EXISTS curriculum TEXT DEFAULT 'CBC / CBE';")
            cur.execute("ALTER TABLE cbe_curriculum_bank ADD COLUMN IF NOT EXISTS coursebook_1 TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_curriculum_bank ADD COLUMN IF NOT EXISTS coursebook_2 TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_curriculum_bank ADD COLUMN IF NOT EXISTS coursebook_3 TEXT DEFAULT '';")

            cur.execute("SELECT COUNT(*) AS cnt FROM cbe_curriculum_bank;")
            if cur.fetchone()["cnt"] == 0:
                rows = [
                    (
                        r["curriculum"], r["grade"], r["learning_area"], r["strand"], r["sub_strand"],
                        r["learning_outcomes"], r["key_inquiry_q"], r["learning_experiences"],
                        r["learning_resources"], r["coursebook_1"], r["coursebook_2"], r["coursebook_3"],
                        r["assessment_methods"],
                    )
                    for r in CURRICULUM_SEED_DATA
                ]
                execute_values(
                    cur,
                    """
                    INSERT INTO cbe_curriculum_bank (
                        curriculum, grade, learning_area, strand, sub_strand,
                        learning_outcomes, key_inquiry_q, learning_experiences,
                        learning_resources, coursebook_1, coursebook_2, coursebook_3,
                        assessment_methods
                    ) VALUES %s
                    ON CONFLICT DO NOTHING;
                    """,
                    rows,
                )
        conn.commit()
    finally:
        conn.close()

# ==============================================================================
# 2. AUTH, TEXT SANITIZATION & TABULAR FILE HELPERS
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

def normalize_ke_phone(phone: str) -> str:
    digits = "".join(ch for ch in phone if ch.isdigit())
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

def read_tabular_file(uploaded_file) -> pd.DataFrame:
    if uploaded_file.name.lower().endswith(".xlsx"):
        return pd.read_excel(uploaded_file)
    raw_bytes = uploaded_file.getvalue()
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            return pd.read_csv(io.BytesIO(raw_bytes), encoding=enc)
        except UnicodeDecodeError:
            continue
    raise ValueError("Unable to decode CSV file. Save as UTF-8 CSV or Excel (.xlsx).")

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
# 3. SCHEME OF WORK PDF & WORD BUILDERS (CBC/CBE & 8-4-4 + 3 COURSEBOOKS)
# ==============================================================================
def format_coursebooks_cell(r: dict) -> str:
    books = [
        (r.get("coursebook_1") or "").strip(),
        (r.get("coursebook_2") or "").strip(),
        (r.get("coursebook_3") or "").strip(),
    ]
    numbered = [f"{i}. {b}" for i, b in enumerate([b for b in books if b], start=1)]
    return "\n".join(numbered)

def build_scheme_pdf(rows: list, meta: dict) -> bytes:
    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=11)
    pdf.add_page()

    curr = meta.get("curriculum", "CBC / CBE")
    is_844 = curr == "8-4-4"

    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 7, clean_txt(meta.get("school_name", "SCHOOL NAME").upper()), ln=True, align="C")
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(
        0, 6,
        clean_txt(f"{curr} SCHEME OF WORK - {meta['learning_area'].upper()} ({meta['grade']})"),
        ln=True, align="C",
    )
    pdf.set_font("Helvetica", "", 9)
    tsc_txt = f"   |   TSC No: {meta['tsc_number']}" if meta.get("tsc_number") else ""
    pdf.cell(
        0, 5.5,
        clean_txt(f"Facilitator: {meta['facilitator']}{tsc_txt}   |   Term: {meta['term']}   |   Year: {meta['year']}"),
        ln=True, align="C",
    )

    # Display the 3 Term Coursebooks in the header if provided
    cb_list = [
        meta.get("coursebook_1", "").strip(),
        meta.get("coursebook_2", "").strip(),
        meta.get("coursebook_3", "").strip(),
    ]
    active_cbs = [f"Bk {i}: {b}" for i, b in enumerate(cb_list, start=1) if b]
    if active_cbs:
        pdf.set_font("Helvetica", "I", 8)
        pdf.cell(0, 5, clean_txt("Coursebooks: " + "  |  ".join(active_cbs)), ln=True, align="C")
    pdf.ln(2.5)

    # Dynamic headers for 8-4-4 vs CBC/CBE
    if is_844:
        headers = [
            "Wk", "Lsn", "Topic", "Sub-Topic", "Specific Objectives",
            "Key Inquiry Qs", "Teaching / Learning Activities", "T/L Aids",
            "Coursebooks (1-3)", "Assessment", "Remarks"
        ]
    else:
        headers = [
            "Wk", "Lsn", "Strand", "Sub-Strand", "Specific Learning Outcomes",
            "Key Inquiry Qs", "Learning Experiences", "Resources",
            "Coursebooks (1-3)", "Assessment", "Refl."
        ]

    # 11 columns totaling 277mm (A4 Landscape width 297mm - 20mm margins)
    col_widths = (9, 9, 23, 25, 43, 28, 43, 24, 33, 22, 18)

    pdf.set_font("Helvetica", size=7.2)
    with pdf.table(
        col_widths=col_widths,
        text_align=("C", "C", "L", "L", "L", "L", "L", "L", "L", "L", "L"),
        line_height=4.0,
    ) as table:
        hdr_row = table.row()
        pdf.set_font("Helvetica", "B", 7.2)
        for h in headers:
            hdr_row.cell(clean_txt(h))

        pdf.set_font("Helvetica", "", 7.2)
        for r in rows:
            row = table.row()
            row.cell(clean_txt(r["week"]))
            row.cell(clean_txt(r["lesson"]))
            row.cell(clean_txt(r["strand"]))
            row.cell(clean_txt(r["sub_strand"]))
            row.cell(clean_txt(r["learning_outcomes"]))
            row.cell(clean_txt(r.get("key_inquiry_q", "")))
            row.cell(clean_txt(r.get("learning_experiences", "")))
            row.cell(clean_txt(r.get("learning_resources", "")))
            row.cell(clean_txt(format_coursebooks_cell(r)))
            row.cell(clean_txt(r.get("assessment_methods", "")))
            row.cell(clean_txt(r.get("reflection", "")))

    return bytes(pdf.output())

def build_scheme_docx(rows: list, meta: dict) -> bytes:
    doc = Document()
    section = doc.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width, section.page_height = section.page_height, section.page_width
    section.top_margin = section.bottom_margin = Inches(0.45)
    section.left_margin = section.right_margin = Inches(0.45)

    curr = meta.get("curriculum", "CBC / CBE")
    is_844 = curr == "8-4-4"

    p = doc.add_paragraph()
    p.alignment = 1
    run = p.add_run(f"{meta.get('school_name', 'SCHOOL').upper()}\n{curr} SCHEME OF WORK: {meta['learning_area']} - {meta['grade']}\n")
    run.bold = True
    run.font.size = Pt(12)
    tsc_txt = f"  |  TSC No: {meta['tsc_number']}" if meta.get("tsc_number") else ""
    p.add_run(f"Facilitator: {meta['facilitator']}{tsc_txt}  |  Term: {meta['term']}  |  Year: {meta['year']}")

    if is_844:
        headers = [
            "Wk", "Lsn", "Topic", "Sub-Topic", "Specific Objectives",
            "Key Inquiry Questions", "Teaching / Learning Activities", "T/L Aids",
            "Coursebooks (1-3)", "Assessment", "Remarks"
        ]
    else:
        headers = [
            "Wk", "Lsn", "Strand", "Sub-Strand", "Specific Learning Outcomes",
            "Key Inquiry Questions", "Learning Experiences", "Learning Resources",
            "Coursebooks (1-3)", "Assessment", "Reflection"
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
            r.get("learning_resources") or "",
            format_coursebooks_cell(r),
            r.get("assessment_methods") or "",
            r.get("reflection") or "",
        ]
        for i, v in enumerate(vals):
            cells[i].text = v

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()

# ==============================================================================
# 4. SIDEBAR: MY PROFILE CARD & ABSA PAYBILL 303030 (ACC Hcl6#) WALLET TOP-UP
# ==============================================================================
def render_sidebar_profile_and_wallet(user: dict):
    saved_grades = parse_csv_list(user.get("assigned_grades", ""))
    saved_areas = parse_csv_list(user.get("assigned_learning_areas", ""))
    balance = get_teacher_balance(user["id"])

    absa_paybill = st.secrets.get("ABSA_PAYBILL", DEFAULT_ABSA_PAYBILL)
    absa_acct = st.secrets.get("ABSA_ACCOUNT_NO", DEFAULT_ABSA_ACCOUNT)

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

    # --- ACCOUNT WALLET & ABSA PAYBILL 303030 TOP-UP CARD ---
    with st.sidebar.container(border=True):
        st.markdown("### Account Wallet")
        st.metric("Available Balance", f"KES {balance:,.2f}")
        st.caption(f"Download Rate: **KES {SCHEME_DOWNLOAD_FEE_KES:.0f}** per scheme / session")

        with st.expander(
            f"Top Up Wallet (Absa {absa_paybill})",
            expanded=(balance < SCHEME_DOWNLOAD_FEE_KES),
        ):
            st.info(
                f"**How to Top Up via M-Pesa:**\n"
                f"1. **Lipa na M-Pesa -> Pay Bill**\n"
                f"2. Business No: **`{absa_paybill}`** *(Absa Bank)*\n"
                f"3. Account No: **`{absa_acct}`**\n"
                f"4. Enter Amount (e.g., **KES 100**) & PIN\n"
                f"5. Enter the **M-Pesa Code** below."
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

                if st.form_submit_button("Verify & Credit My Wallet", type="primary", use_container_width=True):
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
                                        INSERT INTO cbe_payments (
                                            school_id, payer_name, admission_or_ref, phone_number,
                                            category, amount_kes, mpesa_code, status, recorded_by
                                        ) VALUES (%s,%s,%s,%s,%s,%s,%s,'CONFIRMED',%s)
                                        ON CONFLICT (mpesa_code) DO NOTHING;
                                        """,
                                        (
                                            user.get("school_id", 1),
                                            user["full_name"],
                                            f"ABSA-{absa_paybill}-{absa_acct}",
                                            sender_phone or user["phone_number"],
                                            f"Wallet Top-Up (Absa {absa_paybill})",
                                            float(paid_kes),
                                            mpesa_code,
                                            user["full_name"],
                                        ),
                                    )
                                    cur.execute(
                                        """
                                        INSERT INTO cbe_wallet_ledger (
                                            teacher_id, txn_type, amount_kes, reference, description
                                        ) VALUES (%s, 'CREDIT', %s, %s, %s);
                                        """,
                                        (
                                            user["id"],
                                            float(paid_kes),
                                            mpesa_code,
                                            f"Absa Paybill {absa_paybill} Acc {absa_acct} ({mpesa_code})",
                                        ),
                                    )
                                    cur.execute(
                                        """
                                        UPDATE cbe_teachers
                                        SET wallet_balance_kes = COALESCE(wallet_balance_kes, 0) + %s
                                        WHERE id = %s
                                        RETURNING wallet_balance_kes;
                                        """,
                                        (float(paid_kes), user["id"]),
                                    )
                                    new_bal = float(cur.fetchone()["wallet_balance_kes"])
                                    conn.commit()
                                    st.session_state["teacher_user"]["wallet_balance_kes"] = new_bal
                                    st.success(f"Credited KES {paid_kes:,.2f}! New balance: KES {new_bal:,.2f}")
                                    st.rerun()
                        finally:
                            conn.close()

    if st.sidebar.button("Sign Out", use_container_width=True):
        st.session_state.pop("teacher_user", None)
        st.session_state.pop("unlocked_schemes", None)
        st.rerun()

# ==============================================================================
# 5. TEACHER LOGIN & SELF-REGISTRATION (WITH 1 FREE SCHEME WELCOME CREDIT)
# ==============================================================================
def require_teacher_login() -> dict | None:
    if "teacher_user" in st.session_state and st.session_state["teacher_user"]:
        user = st.session_state["teacher_user"]
        render_sidebar_profile_and_wallet(user)
        return user

    st.title("Kenya Schemes of Work Portal (CBC/CBE & 8-4-4)")
    st.caption("Prepare, roll over, and download KICD-aligned Schemes of Work in Landscape PDF & Word")

    tab_login, tab_reg = st.tabs(["Sign In", "Create Teacher Account (1 Free Scheme)"])

    with tab_login:
        with st.form("login_form"):
            phone = st.text_input("Phone Number", placeholder="e.g. 0712345678")
            pw = st.text_input("Password", type="password")
            if st.form_submit_button("Sign In", type="primary"):
                norm = normalize_ke_phone(phone)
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
                    st.error("Invalid phone number or password.")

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
                if not full_name.strip() or not norm or not school_name.strip() or not pass1:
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
    return None
# ==============================================================================
# 6. CURRICULUM DROPDOWN BANK (CBC/CBE & 8-4-4) & BULK SYLLABUS IMPORTER
# ==============================================================================
def render_curriculum_bank_section(selected_curriculum: str) -> dict:
    conn = get_db_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT * FROM cbe_curriculum_bank
                WHERE curriculum = %s
                ORDER BY grade, learning_area, strand, sub_strand;
                """,
                (selected_curriculum,),
            )
            all_rows = [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()

    is_844 = selected_curriculum == "8-4-4"
    lbl_grade = "Form / Class" if is_844 else "Grade"
    lbl_area = "Subject" if is_844 else "Learning Area"
    lbl_strand = "Topic" if is_844 else "Strand"
    lbl_sub = "Sub-Topic" if is_844 else "Sub-Strand"

    selected_entry = {}
    with st.container(border=True):
        st.markdown(f"**KICD {selected_curriculum} Auto-Fill Bank (Select to Pre-Fill)**")
        if all_rows:
            c1, c2, c3, c4 = st.columns(4)
            grades = sorted({r["grade"] for r in all_rows})
            sel_grade = c1.selectbox(f"1. {lbl_grade}", grades, key=f"bank_g_{selected_curriculum}")

            areas = sorted({r["learning_area"] for r in all_rows if r["grade"] == sel_grade})
            sel_area = c2.selectbox(f"2. {lbl_area}", areas, key=f"bank_la_{selected_curriculum}")

            strands = sorted({
                r["strand"] for r in all_rows
                if r["grade"] == sel_grade and r["learning_area"] == sel_area
            })
            sel_strand = c3.selectbox(f"3. {lbl_strand}", strands, key=f"bank_st_{selected_curriculum}")

            subs = [
                r for r in all_rows
                if r["grade"] == sel_grade and r["learning_area"] == sel_area and r["strand"] == sel_strand
            ]
            sub_map = {r["sub_strand"]: r for r in subs}
            sel_sub = c4.selectbox(f"4. {lbl_sub}", list(sub_map.keys()), key=f"bank_sub_{selected_curriculum}")
            selected_entry = sub_map.get(sel_sub, {})
        else:
            st.caption("No seeded items for this curriculum yet. Use the bulk uploader below to import rows.")

        with st.expander("Bulk Upload KICD Syllabus Table (CSV / Excel)"):
            sample_df = pd.DataFrame(CURRICULUM_SEED_DATA[:2])
            st.download_button(
                "Download Syllabus Bank CSV Template",
                data=sample_df.to_csv(index=False).encode("utf-8"),
                file_name="kicd_syllabus_bank_template.csv",
                mime="text/csv",
                key="dl_bank_tpl",
            )
            up_bank = st.file_uploader("Upload Syllabus CSV/Excel", type=["csv", "xlsx"], key="up_bank_csv")
            if up_bank:
                df = read_tabular_file(up_bank)
                df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
                req = {"grade", "learning_area", "strand", "sub_strand", "learning_outcomes"}
                if not req.issubset(set(df.columns)):
                    st.error(f"Missing required columns: {req - set(df.columns)}")
                else:
                    if "curriculum" not in df.columns:
                        df["curriculum"] = selected_curriculum
                    opt_cols = [
                        "key_inquiry_q", "learning_experiences", "learning_resources",
                        "coursebook_1", "coursebook_2", "coursebook_3", "assessment_methods",
                    ]
                    for col in opt_cols:
                        if col not in df.columns:
                            df[col] = ""
                    df = df.fillna("")
                    valid = df[
                        (df["grade"].astype(str).str.strip() != "")
                        & (df["strand"].astype(str).str.strip() != "")
                        & (df["sub_strand"].astype(str).str.strip() != "")
                    ].drop_duplicates(
                        subset=["curriculum", "grade", "learning_area", "strand", "sub_strand"],
                        keep="last",
                    )

                    st.dataframe(valid.head(8), use_container_width=True)
                    if st.button("Import Rows into Curriculum Bank", type="primary", key="btn_imp_bank"):
                        recs = [
                            (
                                str(r["curriculum"]).strip() or selected_curriculum,
                                str(r["grade"]).strip(),
                                str(r["learning_area"]).strip(),
                                str(r["strand"]).strip(),
                                str(r["sub_strand"]).strip(),
                                str(r["learning_outcomes"]).strip(),
                                str(r["key_inquiry_q"]).strip(),
                                str(r["learning_experiences"]).strip(),
                                str(r["learning_resources"]).strip(),
                                str(r["coursebook_1"]).strip(),
                                str(r["coursebook_2"]).strip(),
                                str(r["coursebook_3"]).strip(),
                                str(r["assessment_methods"]).strip(),
                            )
                            for _, r in valid.iterrows()
                        ]
                        conn = get_db_conn()
                        try:
                            with conn.cursor() as cur:
                                execute_values(
                                    cur,
                                    """
                                    INSERT INTO cbe_curriculum_bank (
                                        curriculum, grade, learning_area, strand, sub_strand,
                                        learning_outcomes, key_inquiry_q, learning_experiences,
                                        learning_resources, coursebook_1, coursebook_2, coursebook_3,
                                        assessment_methods
                                    ) VALUES %s
                                    ON CONFLICT (curriculum, grade, learning_area, strand, sub_strand)
                                    DO UPDATE SET
                                        learning_outcomes = EXCLUDED.learning_outcomes,
                                        key_inquiry_q = EXCLUDED.key_inquiry_q,
                                        learning_experiences = EXCLUDED.learning_experiences,
                                        learning_resources = EXCLUDED.learning_resources,
                                        coursebook_1 = EXCLUDED.coursebook_1,
                                        coursebook_2 = EXCLUDED.coursebook_2,
                                        coursebook_3 = EXCLUDED.coursebook_3,
                                        assessment_methods = EXCLUDED.assessment_methods;
                                    """,
                                    recs,
                                )
                            conn.commit()
                            st.success(f"Imported {len(recs)} entries into the Curriculum Bank!")
                            st.rerun()
                        finally:
                            conn.close()

    return selected_entry

# ==============================================================================
# 7. UNCOVERED CONTENT ROLLOVER SECTION (PREVIOUS TERMS / YEARS)
# ==============================================================================
def render_uncovered_rollover_section(
    teacher: dict,
    curriculum: str,
    target_grade: str,
    target_area: str,
    target_term: str,
    target_year: int,
    default_cb1: str = "",
    default_cb2: str = "",
    default_cb3: str = "",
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

        selected_labels = st.multiselect(
            "Select Uncovered Lessons to Carry Forward",
            options=list(option_map.keys()),
            default=list(option_map.keys()),
            key=f"ro_sel_{curriculum}_{target_grade}_{target_area}_{target_term}_{target_year}",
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
                    src.get("learning_resources", ""),
                    src.get("coursebook_1") or default_cb1,
                    src.get("coursebook_2") or default_cb2,
                    src.get("coursebook_3") or default_cb3,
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
                            key_inquiry_q, learning_experiences, learning_resources,
                            coursebook_1, coursebook_2, coursebook_3,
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
                st.success(f"Rolled over {len(new_records)} uncovered lesson(s) into {target_term} {target_year}!")
                st.rerun()
            finally:
                conn.close()

# ==============================================================================
# 8. ADMIN ABSA PAYBILL 303030 (ACC Hcl6#) RECONCILIATION PANEL
# ==============================================================================
def render_admin_absa_reconciliation(teacher: dict):
    admin_phone = normalize_ke_phone(st.secrets.get("ADMIN_PHONE", DEFAULT_ADMIN_PHONE))
    if normalize_ke_phone(teacher.get("phone_number", "")) != admin_phone:
        return

    st.divider()
    with st.expander("Admin: Absa Paybill 303030 (Acc Hcl6#) Reconciliation & Audit", expanded=False):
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

# ==============================================================================
# 9. MAIN SCHEMES OF WORK WORKSPACE
# ==============================================================================
def render_schemes_workspace(teacher: dict):
    st.title("Schemes of Work Generator (CBC/CBE & 8-4-4)")

    # 1. Curriculum System Selector
    curr_col1, curr_col2 = st.columns([2, 3])
    selected_curr = curr_col1.radio(
        "Curriculum System",
        options=CURRICULUM_OPTIONS,
        horizontal=True,
        key="active_curriculum",
    )
    is_844 = selected_curr == "8-4-4"
    lbl_grade = "Form / Class" if is_844 else "Target Grade"
    lbl_area = "Subject" if is_844 else "Target Learning Area"
    lbl_strand = "Topic" if is_844 else "Strand"
    lbl_sub = "Sub-Topic" if is_844 else "Sub-Strand"
    lbl_outcomes = "Specific Objectives" if is_844 else "Specific Learning Outcomes"
    lbl_experiences = "Teaching / Learning Activities" if is_844 else "Learning Experiences"
    lbl_resources = "Teaching / Learning Aids" if is_844 else "Learning Resources"
    lbl_refl = "Remarks" if is_844 else "Reflection"

    # 2. Curriculum Dropdown Auto-Fill Bank
    kicd = render_curriculum_bank_section(selected_curr)

    # 3. Target Scheme Header Filters
    assigned_grades = parse_csv_list(teacher.get("assigned_grades", ""))
    assigned_areas = parse_csv_list(teacher.get("assigned_learning_areas", ""))

    fallback_grade = "Form 1" if is_844 else "Grade 7"
    fallback_area = "Biology" if is_844 else "Integrated Science"

    default_grade = kicd.get("grade") or (assigned_grades[0] if assigned_grades else fallback_grade)
    default_area = kicd.get("learning_area") or (assigned_areas[0] if assigned_areas else fallback_area)

    c1, c2, c3, c4 = st.columns(4)
    s_grade = c1.text_input(lbl_grade, value=default_grade, key="sw_grade")
    s_area = c2.text_input(lbl_area, value=default_area, key="sw_area")
    s_term = c3.selectbox("Term", ["Term 1", "Term 2", "Term 3"], key="sw_term")
    s_year = c4.number_input("Year", min_value=2024, max_value=2035, value=datetime.now().year, key="sw_year")

    # 4. 3 Coursebooks Bar (Applies across the Term & Pre-fills Lesson Rows)
    cb1, cb2, cb3 = st.columns(3)
    term_cb1 = cb1.text_input(
        "Coursebook 1 (Main Learner's Book)",
        value=kicd.get("coursebook_1", ""),
        placeholder="e.g. KLB Learner's Book",
        key="sw_cb1",
    )
    term_cb2 = cb2.text_input(
        "Coursebook 2 (Supplementary / Workbook)",
        value=kicd.get("coursebook_2", ""),
        placeholder="e.g. Oxford / Longhorn Book",
        key="sw_cb2",
    )
    term_cb3 = cb3.text_input(
        "Coursebook 3 (Teacher's Guide / KICD Design)",
        value=kicd.get("coursebook_3", ""),
        placeholder="e.g. Teacher's Guide & Curriculum Design",
        key="sw_cb3",
    )

    # 5. Carry Forward Uncovered Content from Previous Terms
    render_uncovered_rollover_section(
        teacher=teacher,
        curriculum=selected_curr,
        target_grade=s_grade,
        target_area=s_area,
        target_term=s_term,
        target_year=int(s_year),
        default_cb1=term_cb1,
        default_cb2=term_cb2,
        default_cb3=term_cb3,
    )

    # 6. Single Lesson Entry Form
    with st.expander("Add Single Scheme Lesson Entry", expanded=True):
        with st.form("add_scheme_row_form"):
            r1a, r1b, r1c, r1d = st.columns([1, 1, 2, 2])
            wk = r1a.number_input("Week", min_value=1, max_value=14, value=1)
            lsn = r1b.number_input("Lesson", min_value=1, max_value=10, value=1)
            strand = r1c.text_input(lbl_strand, value=kicd.get("strand", ""))
            sub_strand = r1d.text_input(lbl_sub, value=kicd.get("sub_strand", ""))

            r2a, r2b = st.columns(2)
            outcomes = r2a.text_area(lbl_outcomes, value=kicd.get("learning_outcomes", ""), height=95)
            experiences = r2b.text_area(lbl_experiences, value=kicd.get("learning_experiences", ""), height=95)

            b1, b2, b3 = st.columns(3)
            cb1_val = b1.text_input("Coursebook 1 & Pages", value=term_cb1, placeholder="e.g. KLB Bk pp. 12-15")
            cb2_val = b2.text_input("Coursebook 2 & Pages", value=term_cb2, placeholder="e.g. Oxford Bk pp. 8-10")
            cb3_val = b3.text_input("Coursebook 3 & Pages", value=term_cb3, placeholder="e.g. Teacher's Guide pp. 4-6")

            r3a, r3b, r3c, r3d = st.columns(4)
            kiq = r3a.text_input("Key Inquiry Questions", value=kicd.get("key_inquiry_q", ""))
            resources = r3b.text_input(lbl_resources, value=kicd.get("learning_resources", ""))
            assessment = r3c.text_input("Assessment Methods", value=kicd.get("assessment_methods", ""))
            refl = r3d.text_input(lbl_refl, value="")

            if st.form_submit_button("Save Lesson to Scheme", type="primary"):
                if strand.strip() and sub_strand.strip() and outcomes.strip():
                    conn = get_db_conn()
                    try:
                        with conn.cursor() as cur:
                            cur.execute(
                                """
                                INSERT INTO cbe_schemes (
                                    school_id, teacher_id, curriculum, facilitator_name, grade, learning_area,
                                    term, year, week, lesson, strand, sub_strand, learning_outcomes,
                                    key_inquiry_q, learning_experiences, learning_resources,
                                    coursebook_1, coursebook_2, coursebook_3,
                                    assessment_methods, reflection
                                ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s);
                                """,
                                (
                                    teacher.get("school_id", 1), teacher["id"], selected_curr, teacher["full_name"],
                                    s_grade.strip(), s_area.strip(), s_term, int(s_year),
                                    int(wk), int(lsn), strand.strip(), sub_strand.strip(), outcomes.strip(),
                                    kiq.strip(), experiences.strip(), resources.strip(),
                                    cb1_val.strip(), cb2_val.strip(), cb3_val.strip(),
                                    assessment.strip(), refl.strip(),
                                ),
                            )
                        conn.commit()
                        st.success(f"Saved Week {wk}, Lesson {lsn}.")
                        st.rerun()
                    finally:
                        conn.close()
                else:
                    st.warning(f"{lbl_strand}, {lbl_sub}, and {lbl_outcomes} are required.")

    # 7. Bulk 13-Week Scheme CSV/Excel Uploader
    with st.expander("Bulk Upload Full-Term Scheme Spreadsheet (CSV / Excel)"):
        sample_scheme = pd.DataFrame([
            {
                "week": 1, "lesson": 1,
                "strand": "Scientific Investigation",
                "sub_strand": "Introduction to Integrated Science",
                "learning_outcomes": "By the end of the lesson, the learner should be able to explain the meaning of Integrated Science.",
                "key_inquiry_q": "How does science help us in daily life?",
                "learning_experiences": "Learners discuss applications of science in groups.",
                "learning_resources": "Charts, Grade 7 Integrated Science Bk",
                "coursebook_1": term_cb1 or "KLB Grade 7 Bk pp. 1-4",
                "coursebook_2": term_cb2 or "Oxford Grade 7 Bk pp. 1-3",
                "coursebook_3": term_cb3 or "Teacher's Guide pp. 1-2",
                "assessment_methods": "Oral questions, observation",
                "reflection": "",
            }
        ])
        st.download_button(
            "Download 13-Week Scheme CSV Template",
            data=sample_scheme.to_csv(index=False).encode("utf-8"),
            file_name="scheme_13_weeks_template.csv",
            mime="text/csv",
            key="dl_sw_tpl",
        )
        up_sw = st.file_uploader("Upload Scheme File (.csv or .xlsx)", type=["csv", "xlsx"], key="up_sw_bulk")
        if up_sw:
            df = read_tabular_file(up_sw)
            df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
            req = {"week", "lesson", "strand", "sub_strand", "learning_outcomes"}
            if not req.issubset(set(df.columns)):
                st.error(f"Missing required columns: {req - set(df.columns)}")
            else:
                opt_cols = [
                    "key_inquiry_q", "learning_experiences", "learning_resources",
                    "coursebook_1", "coursebook_2", "coursebook_3", "assessment_methods", "reflection",
                ]
                for col in opt_cols:
                    if col not in df.columns:
                        df[col] = ""
                df["week"] = pd.to_numeric(df["week"], errors="coerce")
                df["lesson"] = pd.to_numeric(df["lesson"], errors="coerce")
                df = df.fillna("")
                valid = df[
                    df["week"].notna() & df["lesson"].notna()
                    & (df["strand"].astype(str).str.strip() != "")
                    & (df["sub_strand"].astype(str).str.strip() != "")
                ].copy()

                st.dataframe(valid.head(10), use_container_width=True)
                replace_existing = st.checkbox("Replace existing rows for this Grade/Form, Subject & Term")
                if st.button("Import Scheme Spreadsheet", type="primary", key="btn_imp_sw"):
                    recs = [
                        (
                            teacher.get("school_id", 1), teacher["id"], selected_curr, teacher["full_name"],
                            s_grade.strip(), s_area.strip(), s_term, int(s_year),
                            int(r["week"]), int(r["lesson"]), str(r["strand"]).strip(),
                            str(r["sub_strand"]).strip(), str(r["learning_outcomes"]).strip(),
                            str(r["key_inquiry_q"]).strip(), str(r["learning_experiences"]).strip(),
                            str(r["learning_resources"]).strip(),
                            str(r["coursebook_1"]).strip() or term_cb1,
                            str(r["coursebook_2"]).strip() or term_cb2,
                            str(r["coursebook_3"]).strip() or term_cb3,
                            str(r["assessment_methods"]).strip(),
                            str(r["reflection"]).strip(),
                        )
                        for _, r in valid.iterrows()
                    ]
                    conn = get_db_conn()
                    try:
                        with conn.cursor() as cur:
                            if replace_existing:
                                cur.execute(
                                    """
                                    DELETE FROM cbe_schemes
                                    WHERE teacher_id=%s AND COALESCE(curriculum, 'CBC / CBE')=%s
                                      AND grade=%s AND learning_area ILIKE %s
                                      AND term=%s AND year=%s;
                                    """,
                                    (teacher["id"], selected_curr, s_grade.strip(), s_area.strip(), s_term, int(s_year)),
                                )
                            execute_values(
                                cur,
                                """
                                INSERT INTO cbe_schemes (
                                    school_id, teacher_id, curriculum, facilitator_name, grade, learning_area,
                                    term, year, week, lesson, strand, sub_strand, learning_outcomes,
                                    key_inquiry_q, learning_experiences, learning_resources,
                                    coursebook_1, coursebook_2, coursebook_3,
                                    assessment_methods, reflection
                                ) VALUES %s;
                                """,
                                recs,
                            )
                        conn.commit()
                        st.success(f"Imported {len(recs)} scheme lessons!")
                        st.rerun()
                    finally:
                        conn.close()

    # 8. Saved Scheme Entries (With Covered / Not Covered Toggle)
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
        st.info("No scheme entries saved yet for this Grade/Form, Subject, and Term.")
        render_admin_absa_reconciliation(teacher)
        return

    st.subheader(f"Saved {selected_curr} Scheme: {s_grade} — {s_area} ({s_term} {s_year}) [{len(scheme_rows)} Lessons]")
    for row in scheme_rows:
        c_txt, c_cov, c_del = st.columns([6, 2, 1])
        carried_note = f" *({row['carried_from_term']})*" if row.get("carried_from_term") else ""
        c_txt.write(
            f"**Wk {row['week']} Lsn {row['lesson']}** | {row['strand']} -> *{row['sub_strand']}*{carried_note}"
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

    # 9. Download Gate: 1 Free Scheme Welcome Credit / KES 25 Per Scheme Per Session
    s_key = f"{teacher['id']}|{selected_curr}|{s_grade.strip()}|{s_area.strip().lower()}|{s_term}|{int(s_year)}"
    if "unlocked_schemes" not in st.session_state:
        st.session_state["unlocked_schemes"] = set()

    meta = {
        "curriculum": selected_curr,
        "school_name": teacher["school_name"],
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
        dl1.download_button(
            "Download Scheme of Work (PDF)",
            data=build_scheme_pdf(scheme_rows, meta),
            file_name=f"Scheme_{s_grade}_{s_area}_{s_term}.pdf".replace(" ", "_"),
            mime="application/pdf",
            type="primary",
            key=f"dl_pdf_{s_key}",
        )
        dl2.download_button(
            "Download Scheme of Work (Word .docx)",
            data=build_scheme_docx(scheme_rows, meta),
            file_name=f"Scheme_{s_grade}_{s_area}_{s_term}.docx".replace(" ", "_"),
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            key=f"dl_docx_{s_key}",
        )
    else:
        balance = get_teacher_balance(teacher["id"])
        absa_paybill = st.secrets.get("ABSA_PAYBILL", DEFAULT_ABSA_PAYBILL)
        absa_acct = st.secrets.get("ABSA_ACCOUNT_NO", DEFAULT_ABSA_ACCOUNT)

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

    # 10. Admin Absa 303030 Reconciliation Panel (Visible only to ADMIN_PHONE 0704470022)
    render_admin_absa_reconciliation(teacher)

# ==============================================================================
# 10. APP ENTRY POINT
# ==============================================================================
def main():
    st.set_page_config(page_title="Kenya Schemes of Work Portal", layout="wide")
    init_all_tables()
    teacher = require_teacher_login()
    if teacher:
        render_schemes_workspace(teacher)

if __name__ == "__main__":
    main()
