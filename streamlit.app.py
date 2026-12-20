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

CBC_PRE_PRIMARY_AREAS = [
    "Language Activities",
    "Mathematical Activities",
    "Environmental Activities",
    "Psychomotor and Creative Activities",
    "Religious Education Activities (CRE / IRE / HRE)",
]

CBC_LOWER_PRIMARY_AREAS = [
    "Indigenous Language Activities",
    "Kiswahili Language Activities / KSL",
    "English Language Activities",
    "Mathematical Activities",
    "Religious Education Activities (CRE / IRE / HRE)",
    "Environmental Activities",
    "Creative Activities",
]

CBC_UPPER_PRIMARY_AREAS = [
    "English",
    "Kiswahili / Kenyan Sign Language (KSL)",
    "Mathematics",
    "Religious Education (CRE / IRE / HRE)",
    "Science and Technology",
    "Agriculture and Nutrition",
    "Social Studies",
    "Creative Arts",
]

CBC_JUNIOR_SCHOOL_AREAS = [
    "English",
    "Kiswahili / Kenyan Sign Language (KSL)",
    "Mathematics",
    "Religious Education (CRE / IRE / HRE)",
    "Social Studies",
    "Integrated Science",
    "Pre-Technical Studies",
    "Agriculture and Nutrition",
    "Creative Arts and Sports",
]

CBC_SENIOR_SCHOOL_AREAS = [
    "English",
    "Kiswahili / Kenyan Sign Language (KSL)",
    "Core Mathematics",
    "Essential Mathematics",
    "Community Service Learning (CSL)",
    "Biology (STEM)",
    "Chemistry (STEM)",
    "Physics (STEM)",
    "General Science (STEM)",
    "Agriculture (STEM)",
    "Computer Studies (STEM)",
    "Home Science (STEM)",
    "Drawing and Design (STEM)",
    "Aviation Technology (STEM)",
    "Building and Construction (STEM)",
    "Electrical Technology (STEM)",
    "Metal Technology (STEM)",
    "Power Mechanics (STEM)",
    "Wood Technology (STEM)",
    "Literature in English (Social Sciences)",
    "Fasihi ya Kiswahili (Social Sciences)",
    "History and Citizenship (Social Sciences)",
    "Geography (Social Sciences)",
    "Business Studies (Social Sciences)",
    "CRE / IRE / HRE (Social Sciences)",
    "French / German / Arabic (Social Sciences)",
    "Fine Arts (Arts & Sports)",
    "Music and Dance (Arts & Sports)",
    "Theatre and Film (Arts & Sports)",
    "Sports and Recreation (Arts & Sports)",
]

CBC_ALL_LEARNING_AREAS = sorted(set(
    CBC_PRE_PRIMARY_AREAS
    + CBC_LOWER_PRIMARY_AREAS
    + CBC_UPPER_PRIMARY_AREAS
    + CBC_JUNIOR_SCHOOL_AREAS
    + CBC_SENIOR_SCHOOL_AREAS
))

EIGHT_FOUR_FOUR_SUBJECTS = [
    "Mathematics",
    "English",
    "Kiswahili",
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
    "HRE",
    "French",
    "German",
    "Arabic",
    "Music",
    "Art and Design",
    "Building Construction",
    "Electricity",
    "Metalwork",
    "Woodwork",
    "Power Mechanics",
    "Drawing and Design",
    "Aviation Technology",
]

COMMON_LEARNING_AREAS = sorted(set(CBC_ALL_LEARNING_AREAS + EIGHT_FOUR_FOUR_SUBJECTS))

def get_subjects_for_level(curriculum: str, grade: str) -> list[str]:
    if curriculum == "8-4-4":
        return EIGHT_FOUR_FOUR_SUBJECTS
    if grade in {"PP1", "PP2"}:
        return CBC_PRE_PRIMARY_AREAS
    if grade in {"Grade 1", "Grade 2", "Grade 3"}:
        return CBC_LOWER_PRIMARY_AREAS
    if grade in {"Grade 4", "Grade 5", "Grade 6"}:
        return CBC_UPPER_PRIMARY_AREAS
    if grade in {"Grade 7", "Grade 8", "Grade 9"}:
        return CBC_JUNIOR_SCHOOL_AREAS
    if grade in {"Grade 10", "Grade 11", "Grade 12"}:
        return CBC_SENIOR_SCHOOL_AREAS
    return CBC_ALL_LEARNING_AREAS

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

CURRICULUM_SEED_DATA = [
    {
        "curriculum": "CBC / CBE",
        "grade": "Grade 4",
        "learning_area": "Science and Technology",
        "strand": "Living Things and Their Environment",
        "sub_strand": "Plants",
        "learning_outcomes": "By the end of the sub-strand, the learner should be able to:\na) identify the main parts of a plant,\nb) state the functions of roots, stem, and leaves,\nc) appreciate the importance of plants in the environment.",
        "key_inquiry_q": "How do different parts help a plant to survive?",
        "learning_experiences": "Learners take a nature walk within the school compound to uproot a small weed, observe its parts, and draw a labelled diagram.",
        "core_comp_values_pcis": "Competencies: Critical thinking, Communication | Values: Responsibility, Respect | PCIs: Environmental conservation",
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
        "core_comp_values_pcis": "Competencies: Collaboration, Creativity | Values: Responsibility, Unity | PCIs: Sustainable agriculture",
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
        "core_comp_values_pcis": "Competencies: Critical thinking, Digital literacy | Values: Integrity, Accuracy | PCIs: Financial literacy",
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
        "core_comp_values_pcis": "Competencies: Self-efficacy, Collaboration | Values: Responsibility, Care | PCIs: Lab safety & disaster risk reduction",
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
        "core_comp_values_pcis": "Competencies: Problem solving, Learning to learn | Values: Unity, Responsibility | PCIs: Water hygiene & sanitation",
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
        "core_comp_values_pcis": "Competencies: Citizenship, Critical thinking | Values: Responsibility, Patriotism | PCIs: Occupational health & safety",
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
        "core_comp_values_pcis": "Competencies: Critical thinking, Collaboration | Values: Integrity, Respect | PCIs: Financial & scientific numeracy",
        "learning_resources": "Number cards, scientific calculators",
        "coursebook_1": "KLB Top Scholar Mathematics Grade 9",
        "coursebook_2": "Oxford Active Mathematics Grade 9",
        "coursebook_3": "KLB Grade 9 Teacher's Guide",
        "assessment_methods": "Worked examples review, peer marking, written exercise",
    },
    {
        "curriculum": "8-4-4",
        "grade": "Form 1",
        "learning_area": "Biology",
        "strand": "Introduction to Biology",
        "sub_strand": "Definition, Branches and Importance of Biology",
        "learning_outcomes": "By the end of the lesson, the learner should be able to:\na) define the term Biology,\nb) state the main branches of Biology (Botany and Zoology),\nc) explain the importance of studying Biology in daily life.",
        "key_inquiry_q": "How is the study of living things relevant to medicine, agriculture, and conservation?",
        "learning_experiences": "Teacher leads class discussion on branches of Biology; learners list careers related to Biology in groups.",
        "core_comp_values_pcis": "",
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
        "core_comp_values_pcis": "",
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
        "core_comp_values_pcis": "",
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
        "core_comp_values_pcis": "",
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
            cur.execute("ALTER TABLE cbe_schemes ADD COLUMN IF NOT EXISTS is_covered BOOLEAN DEFAULT FALSE;")
            cur.execute("ALTER TABLE cbe_schemes ADD COLUMN IF NOT EXISTS carried_from_term TEXT DEFAULT '';")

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
                    core_comp_values_pcis TEXT DEFAULT '',
                    learning_resources TEXT DEFAULT '',
                    coursebook_1 TEXT DEFAULT '',
                    coursebook_2 TEXT DEFAULT '',
                    coursebook_3 TEXT DEFAULT '',
                    assessment_methods TEXT DEFAULT '',
                    UNIQUE (curriculum, grade, learning_area, strand, sub_strand)
                );
            """)
            cur.execute("ALTER TABLE cbe_curriculum_bank ADD COLUMN IF NOT EXISTS curriculum TEXT DEFAULT 'CBC / CBE';")
            cur.execute("ALTER TABLE cbe_curriculum_bank ADD COLUMN IF NOT EXISTS core_comp_values_pcis TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_curriculum_bank ADD COLUMN IF NOT EXISTS coursebook_1 TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_curriculum_bank ADD COLUMN IF NOT EXISTS coursebook_2 TEXT DEFAULT '';")
            cur.execute("ALTER TABLE cbe_curriculum_bank ADD COLUMN IF NOT EXISTS coursebook_3 TEXT DEFAULT '';")

            cur.execute("SELECT COUNT(*) AS cnt FROM cbe_curriculum_bank;")
            if cur.fetchone()["cnt"] == 0:
                rows = [
                    (
                        r["curriculum"], r["grade"], r["learning_area"], r["strand"], r["sub_strand"],
                        r["learning_outcomes"], r["key_inquiry_q"], r["learning_experiences"],
                        r["core_comp_values_pcis"], r["learning_resources"],
                        r["coursebook_1"], r["coursebook_2"], r["coursebook_3"],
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
                        core_comp_values_pcis, learning_resources,
                        coursebook_1, coursebook_2, coursebook_3,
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
# 3. SCHEME OF WORK PDF & WORD BUILDERS (CUSTOM HEADERS, 3 BOOKS, CC/VALUES/PCIs)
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
    lvl = meta.get("level_badge", "")
    lvl_tag = f" | {lvl.upper()}" if lvl else ""
    is_844 = curr == "8-4-4"
    show_cc = (not is_844) and bool(meta.get("include_cc_col"))

    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 6.5, clean_txt(meta.get("school_name", "SCHOOL NAME").upper()), ln=True, align="C")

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
        meta.get("coursebook_1", "").strip(),
        meta.get("coursebook_2", "").strip(),
        meta.get("coursebook_3", "").strip(),
    ]
    active_cbs = [f"Bk {i}: {b}" for i, b in enumerate(cb_list, start=1) if b]
    if active_cbs:
        pdf.set_font("Helvetica", "I", 7.8)
        pdf.cell(0, 4.8, clean_txt("Coursebooks: " + "  |  ".join(active_cbs)), ln=True, align="C")
    pdf.ln(2)

    if is_844:
        headers = [
            "Wk", "Lsn", "Topic", "Sub-Topic", "Specific Objectives",
            "Key Inquiry Qs", "Teaching / Learning Activities", "T/L Aids",
            "Coursebooks (1-3)", "Assessment", "Remarks"
        ]
        col_widths = (9, 9, 23, 25, 43, 28, 43, 24, 33, 22, 18)
        aligns = ("C", "C", "L", "L", "L", "L", "L", "L", "L", "L", "L")
    elif show_cc:
        headers = [
            "Wk", "Lsn", "Strand", "Sub-Strand", "Specific Learning Outcomes",
            "Key Inquiry Qs", "Learning Experiences", "Competencies, Values & PCIs",
            "Resources", "Coursebooks (1-3)", "Assessment", "Refl."
        ]
        col_widths = (8, 8, 21, 22, 38, 24, 37, 34, 21, 28, 20, 16)
        aligns = ("C", "C", "L", "L", "L", "L", "L", "L", "L", "L", "L", "L")
    else:
        headers = [
            "Wk", "Lsn", "Strand", "Sub-Strand", "Specific Learning Outcomes",
            "Key Inquiry Qs", "Learning Experiences", "Resources",
            "Coursebooks (1-3)", "Assessment", "Refl."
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
            row.cell(clean_txt(format_coursebooks_cell(r)))
            row.cell(clean_txt(r.get("assessment_methods", "")))
            row.cell(clean_txt(r.get("reflection", "")))

    if meta.get("include_signoff", True):
        pdf.ln(6)
        pdf.set_font("Helvetica", "B", 8)
        pdf.cell(92, 5, clean_txt(f"Prepared By: {meta['facilitator']}"), border=0)
        pdf.cell(92, 5, "Checked By (HOD): ________________________", border=0)
        pdf.cell(92, 5, "Approved By (Principal): ___________________", border=0, ln=True)
        pdf.set_font("Helvetica", "", 8)
        pdf.cell(92, 5, "Sign & Date: _____________________________", border=0)
        pdf.cell(92, 5, "Sign & Date: _____________________________", border=0)
        pdf.cell(92, 5, "Sign & Stamp: ____________________________", border=0, ln=True)

    return bytes(pdf.output())

def build_scheme_docx(rows: list, meta: dict) -> bytes:
    doc = Document()
    section = doc.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width, section.page_height = section.page_height, section.page_width
    section.top_margin = section.bottom_margin = Inches(0.45)
    section.left_margin = section.right_margin = Inches(0.45)

    curr = meta.get("curriculum", "CBC / CBE")
    lvl = meta.get("level_badge", "")
    lvl_tag = f" | {lvl.upper()}" if lvl else ""
    is_844 = curr == "8-4-4"
    show_cc = (not is_844) and bool(meta.get("include_cc_col"))

    p = doc.add_paragraph()
    p.alignment = 1
    header_lines = [meta.get("school_name", "SCHOOL").upper()]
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
            "Coursebooks (1-3)", "Assessment", "Remarks"
        ]
    elif show_cc:
        headers = [
            "Wk", "Lsn", "Strand", "Sub-Strand", "Specific Learning Outcomes",
            "Key Inquiry Questions", "Learning Experiences", "Competencies, Values & PCIs",
            "Learning Resources", "Coursebooks (1-3)", "Assessment", "Reflection"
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
        ]
        if show_cc:
            vals.append(r.get("core_comp_values_pcis") or "")
        vals.extend([
            r.get("learning_resources") or "",
            format_coursebooks_cell(r),
            r.get("assessment_methods") or "",
            r.get("reflection") or "",
        ])
        for i, v in enumerate(vals):
            cells[i].text = v

    if meta.get("include_signoff", True):
        p_foot = doc.add_paragraph()
        p_foot.add_run(
            f"\nPrepared By: {meta['facilitator']} (Sign: ____________)    |    "
            f"Checked By HOD: ________________ (Sign: ____________)    |    "
            f"Approved By Principal: ________________ (Stamp & Sign)"
        )

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
# ==============================================================================
# 4. SIDEBAR: MY PROFILE, ABSA 303030 (ACC Hcl6#) TOP-UP & TRANSACTION HISTORY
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

    # --- ACCOUNT WALLET, ABSA 303030 TOP-UP & TRANSACTION HISTORY ---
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
    st.caption("Prepare, roll over, customize, and download KICD-aligned Schemes of Work in PDF & Word")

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
# 6. SYNCED CURRICULUM AUTO-FILL BANK & BULK SYLLABUS IMPORTER
# ==============================================================================
def render_curriculum_bank_section(
    selected_curriculum: str,
    target_grade: str,
    target_area: str,
) -> dict:
    conn = get_db_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT * FROM cbe_curriculum_bank
                WHERE curriculum = %s
                  AND grade = %s
                  AND learning_area ILIKE %s
                ORDER BY strand, sub_strand;
                """,
                (selected_curriculum, target_grade.strip(), target_area.strip()),
            )
            matching_rows = [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()

    is_844 = selected_curriculum == "8-4-4"
    lbl_strand = "Topic" if is_844 else "Strand"
    lbl_sub = "Sub-Topic" if is_844 else "Sub-Strand"

    selected_entry = {}
    with st.container(border=True):
        st.markdown(f"**KICD {selected_curriculum} Auto-Fill Bank — {target_grade} ({target_area})**")
        if matching_rows:
            c1, c2 = st.columns(2)
            strands = sorted({r["strand"] for r in matching_rows})
            sel_strand = c1.selectbox(
                f"1. Select {lbl_strand}",
                options=strands,
                key=f"bank_st_{selected_curriculum}_{target_grade}_{target_area}",
            )

            subs = [r for r in matching_rows if r["strand"] == sel_strand]
            sub_map = {r["sub_strand"]: r for r in subs}
            sel_sub = c2.selectbox(
                f"2. Select {lbl_sub}",
                options=list(sub_map.keys()),
                key=f"bank_sub_{selected_curriculum}_{target_grade}_{target_area}_{sel_strand}",
            )
            selected_entry = sub_map.get(sel_sub, {})
        else:
            st.caption(
                f"No pre-seeded {lbl_strand.lower()}s yet for **{target_grade} — {target_area}**. "
                "Type your lesson details below (with 'Save to Auto-Fill Bank' ticked) or bulk-upload a syllabus CSV."
            )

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
                        "key_inquiry_q", "learning_experiences", "core_comp_values_pcis",
                        "learning_resources", "coursebook_1", "coursebook_2", "coursebook_3",
                        "assessment_methods",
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
                                str(r["core_comp_values_pcis"]).strip(),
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
                                        core_comp_values_pcis, learning_resources,
                                        coursebook_1, coursebook_2, coursebook_3,
                                        assessment_methods
                                    ) VALUES %s
                                    ON CONFLICT (curriculum, grade, learning_area, strand, sub_strand)
                                    DO UPDATE SET
                                        learning_outcomes = EXCLUDED.learning_outcomes,
                                        key_inquiry_q = EXCLUDED.key_inquiry_q,
                                        learning_experiences = EXCLUDED.learning_experiences,
                                        core_comp_values_pcis = EXCLUDED.core_comp_values_pcis,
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
# 7. UNCOVERED CONTENT ROLLOVER & ONE-CLICK TERM MILESTONES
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
                    src.get("core_comp_values_pcis", ""),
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
                            key_inquiry_q, learning_experiences, core_comp_values_pcis, learning_resources,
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

def render_term_milestones_helper(
    teacher: dict,
    curriculum: str,
    grade: str,
    learning_area: str,
    term: str,
    year: int,
):
    is_844 = curriculum == "8-4-4"

    with st.expander("One-Click: Insert Standard Term Milestones (Opener, Mid-Term & End-Term)", expanded=False):
        st.caption(
            f"Quickly insert standard school calendar rows into **{grade} — {learning_area} ({term} {year})**."
        )

        m1, m2, m3, m4 = st.columns(4)
        inc_opener = m1.checkbox("Week 1: Reporting & Opener Exam", value=True, key="ms_opener")
        mid_wk = m2.number_input("Mid-Term CATs & Break Week", min_value=4, max_value=10, value=7, key="ms_mid_wk")
        exam_wk = m3.number_input("End-Term Exams Week", min_value=9, max_value=14, value=12, key="ms_exam_wk")
        close_wk = m4.number_input("Revision, Marking & Closing Week", min_value=10, max_value=14, value=13, key="ms_close_wk")

        c1, c2, c3 = st.columns(3)
        inc_mid = c1.checkbox(f"Include Week {mid_wk} Mid-Term", value=True, key="ms_inc_mid")
        inc_exam = c2.checkbox(f"Include Week {exam_wk} End-Term Exams", value=True, key="ms_inc_exam")
        inc_close = c3.checkbox(f"Include Week {close_wk} Closing", value=True, key="ms_inc_close")

        if st.button("Insert Selected Term Milestones", type="primary", key="btn_insert_milestones"):
            milestones = []

            if inc_opener:
                milestones.append((
                    1, 1,
                    "REPORTING & OPENER ASSESSMENT" if is_844 else "REPORTING & DIAGNOSTIC ASSESSMENT",
                    "School Opening, Book Issue & Opener Revision",
                    "By the end of the lesson, the learner should be able to:\na) settle into class and receive learning materials,\nb) review previous term concepts through an opener diagnostic assessment.",
                    "What key concepts from last term do we need to reinforce?",
                    "Learners receive textbooks/stationery, review holiday assignments, and sit a diagnostic opener test.",
                    "Competencies: Self-efficacy, Learning to learn | Values: Responsibility, Integrity | PCIs: Life skills",
                    "Opener test papers, marking schemes, exercise books",
                    "Diagnostic opener test, oral review",
                ))

            if inc_mid:
                milestones.append((
                    int(mid_wk), 1,
                    "MID-TERM ASSESSMENT & BREAK",
                    "Mid-Term Continuous Assessment Test (CAT) & Half-Term Break",
                    "By the end of the week, the learner should be able to:\na) demonstrate mastery of concepts covered in Weeks 1-6,\nb) proceed for scheduled mid-term break.",
                    "How well have learners mastered the first half of the term's syllabus?",
                    "Learners sit supervised Mid-Term CATs, review corrections with the facilitator, and break for half-term.",
                    "Competencies: Critical thinking, Self-efficacy | Values: Integrity, Responsibility | PCIs: Self-awareness",
                    "Mid-term exam papers, KNEC/KICD assessment rubrics",
                    "Written Mid-Term CAT, scoring rubric",
                ))

            if inc_exam:
                milestones.append((
                    int(exam_wk), 1,
                    "END-OF-TERM EXAMINATIONS",
                    f"{term} Summative Assessment / End-Term Examinations",
                    f"By the end of the week, the learner should be able to:\na) complete {term} summative written and practical assessments under exam conditions.",
                    "Have learners achieved the term's specific learning outcomes?",
                    f"Learners sit {term} summative examinations supervised by facilitators.",
                    "Competencies: Critical thinking, Self-efficacy | Values: Integrity, Honesty | PCIs: Exam ethics",
                    "Printed exam papers, answer sheets, practical apparatus",
                    "Summative end-term examination",
                ))

            if inc_close:
                milestones.append((
                    int(close_wk), 1,
                    "MARKING, REPORT CARDS & CLOSING",
                    "Exam Revision, Script Return, Report Issuance & Closing",
                    "By the end of the week, the learner should be able to:\na) review marked scripts and correct misconceptions,\nb) receive termly progress reports and holiday tasks.",
                    "Which areas require remedial support or holiday practice?",
                    "Facilitators mark scripts, compile marksheets/report cards, conduct revision, and issue holiday assignments before closing.",
                    "Competencies: Learning to learn, Communication | Values: Responsibility, Respect | PCIs: Guidance & counseling",
                    "Marked scripts, report forms, holiday assignment sheets",
                    "Script review, termly progress report",
                ))

            if not milestones:
                st.warning("Select at least one milestone to insert.")
                return

            records = [
                (
                    teacher.get("school_id", 1),
                    teacher["id"],
                    curriculum,
                    teacher["full_name"],
                    grade.strip(),
                    learning_area.strip(),
                    term,
                    int(year),
                    wk,
                    lsn,
                    strand,
                    sub_strand,
                    outcomes,
                    kiq,
                    experiences,
                    "" if is_844 else cc_pcis,
                    resources,
                    "", "", "",
                    assessment,
                    "",
                )
                for (wk, lsn, strand, sub_strand, outcomes, kiq, experiences, cc_pcis, resources, assessment) in milestones
            ]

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
                            coursebook_1, coursebook_2, coursebook_3,
                            assessment_methods, reflection
                        ) VALUES %s;
                        """,
                        records,
                    )
                conn.commit()
                st.success(f"Inserted {len(records)} term milestone(s) into {term} {year}!")
                st.rerun()
            finally:
                conn.close()

# ==============================================================================
# 8. INLINE SCHEME CUSTOMIZER & ADMIN ABSA 303030 RECONCILIATION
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
            "Include HOD / Principal Sign-Off Block",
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
    curr_col1, _ = st.columns([2, 3])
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

    # 2. Target Scheme Header Filters (Single Source of Truth for Grade & Subject)
    assigned_grades = parse_csv_list(teacher.get("assigned_grades", ""))
    assigned_areas = parse_csv_list(teacher.get("assigned_learning_areas", ""))

    level_pool = EIGHT_FOUR_FOUR_FORMS if is_844 else CBC_GRADES
    matching_grades = [g for g in assigned_grades if g in level_pool]
    grade_options = list(dict.fromkeys(matching_grades + level_pool))
    default_grade = matching_grades[0] if matching_grades else ("Form 1" if is_844 else "Grade 7")
    grade_idx = grade_options.index(default_grade) if default_grade in grade_options else 0

    c1, c2, c3, c4 = st.columns(4)
    s_grade = c1.selectbox(lbl_grade, options=grade_options, index=grade_idx, key=f"sw_grade_{selected_curr}")
    level_badge = get_level_badge(selected_curr, s_grade)
    c1.caption(f"Level: **{level_badge}**")

    subject_pool = get_subjects_for_level(selected_curr, s_grade)
    matching_areas = [a for a in assigned_areas if a in subject_pool]
    subject_options = list(dict.fromkeys(matching_areas + subject_pool)) + ["+ Other (Type Custom Subject)"]
    default_area = matching_areas[0] if matching_areas else subject_pool[0]
    area_idx = subject_options.index(default_area) if default_area in subject_options else 0

    picked_area = c2.selectbox(
        lbl_area,
        options=subject_options,
        index=area_idx,
        key=f"sw_area_sel_{selected_curr}_{s_grade}",
    )
    c2.caption(f"Showing **{len(subject_pool)}** level subjects")

    s_term = c3.selectbox("Term", ["Term 1", "Term 2", "Term 3"], key="sw_term")
    s_year = c4.number_input("Year", min_value=2024, max_value=2035, value=datetime.now().year, key="sw_year")

    if picked_area == "+ Other (Type Custom Subject)":
        s_area = st.text_input(
            f"Enter Custom {lbl_area} Name",
            placeholder="e.g. Sign Language, Aviation, Woodwork",
            key=f"sw_area_custom_{selected_curr}_{s_grade}",
        ).strip() or "General"
    else:
        s_area = picked_area

    # 3. Synced Curriculum Auto-Fill Bank
    kicd = render_curriculum_bank_section(selected_curr, s_grade, s_area)

    # 4. 3 Coursebooks Bar
    cb1, cb2, cb3 = st.columns(3)
    term_cb1 = cb1.text_input(
        "Coursebook 1 (Main Learner's Book)",
        value=kicd.get("coursebook_1", ""),
        placeholder="e.g. KLB Learner's Book",
        key=f"sw_cb1_{selected_curr}_{s_grade}_{s_area}",
    )
    term_cb2 = cb2.text_input(
        "Coursebook 2 (Supplementary / Workbook)",
        value=kicd.get("coursebook_2", ""),
        placeholder="e.g. Oxford / Longhorn Book",
        key=f"sw_cb2_{selected_curr}_{s_grade}_{s_area}",
    )
    term_cb3 = cb3.text_input(
        "Coursebook 3 (Teacher's Guide / KICD Design)",
        value=kicd.get("coursebook_3", ""),
        placeholder="e.g. Teacher's Guide & Curriculum Design",
        key=f"sw_cb3_{selected_curr}_{s_grade}_{s_area}",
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

    # 6. Single Lesson Entry Form (With Save to Auto-Fill Bank)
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

            if not is_844:
                cc_val = st.text_input(
                    "Core Competencies, Values & PCIs",
                    value=kicd.get(
                        "core_comp_values_pcis",
                        "Competencies: Critical thinking, Collaboration | Values: Responsibility, Unity | PCIs: Environmental conservation",
                    ),
                )
            else:
                cc_val = ""

            b1, b2, b3 = st.columns(3)
            cb1_val = b1.text_input("Coursebook 1 & Pages", value=term_cb1, placeholder="e.g. KLB Bk pp. 12-15")
            cb2_val = b2.text_input("Coursebook 2 & Pages", value=term_cb2, placeholder="e.g. Oxford Bk pp. 8-10")
            cb3_val = b3.text_input("Coursebook 3 & Pages", value=term_cb3, placeholder="e.g. Teacher's Guide pp. 4-6")

            r3a, r3b, r3c, r3d = st.columns(4)
            kiq = r3a.text_input("Key Inquiry Questions", value=kicd.get("key_inquiry_q", ""))
            resources = r3b.text_input(lbl_resources, value=kicd.get("learning_resources", ""))
            assessment = r3c.text_input("Assessment Methods", value=kicd.get("assessment_methods", ""))
            refl = r3d.text_input(lbl_refl, value="")

            save_to_bank = st.checkbox(
                f"Save this {lbl_strand} & {lbl_sub} to Auto-Fill Bank for future use",
                value=True,
            )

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
                                    key_inquiry_q, learning_experiences, core_comp_values_pcis, learning_resources,
                                    coursebook_1, coursebook_2, coursebook_3,
                                    assessment_methods, reflection
                                ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s);
                                """,
                                (
                                    teacher.get("school_id", 1), teacher["id"], selected_curr, teacher["full_name"],
                                    s_grade.strip(), s_area.strip(), s_term, int(s_year),
                                    int(wk), int(lsn), strand.strip(), sub_strand.strip(), outcomes.strip(),
                                    kiq.strip(), experiences.strip(), cc_val.strip(), resources.strip(),
                                    cb1_val.strip(), cb2_val.strip(), cb3_val.strip(),
                                    assessment.strip(), refl.strip(),
                                ),
                            )

                            if save_to_bank:
                                cur.execute(
                                    """
                                    INSERT INTO cbe_curriculum_bank (
                                        curriculum, grade, learning_area, strand, sub_strand,
                                        learning_outcomes, key_inquiry_q, learning_experiences,
                                        core_comp_values_pcis, learning_resources,
                                        coursebook_1, coursebook_2, coursebook_3,
                                        assessment_methods
                                    ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                                    ON CONFLICT (curriculum, grade, learning_area, strand, sub_strand)
                                    DO UPDATE SET
                                        learning_outcomes = EXCLUDED.learning_outcomes,
                                        key_inquiry_q = EXCLUDED.key_inquiry_q,
                                        learning_experiences = EXCLUDED.learning_experiences,
                                        core_comp_values_pcis = EXCLUDED.core_comp_values_pcis,
                                        learning_resources = EXCLUDED.learning_resources,
                                        coursebook_1 = EXCLUDED.coursebook_1,
                                        coursebook_2 = EXCLUDED.coursebook_2,
                                        coursebook_3 = EXCLUDED.coursebook_3,
                                        assessment_methods = EXCLUDED.assessment_methods;
                                    """,
                                    (
                                        selected_curr, s_grade.strip(), s_area.strip(),
                                        strand.strip(), sub_strand.strip(), outcomes.strip(),
                                        kiq.strip(), experiences.strip(), cc_val.strip(), resources.strip(),
                                        cb1_val.strip(), cb2_val.strip(), cb3_val.strip(), assessment.strip(),
                                    ),
                                )
                        conn.commit()
                        msg = f"Saved Week {wk}, Lesson {lsn}" + (" and added to Auto-Fill Bank!" if save_to_bank else ".")
                        st.success(msg)
                        st.rerun()
                    finally:
                        conn.close()
                else:
                    st.warning(f"{lbl_strand}, {lbl_sub}, and {lbl_outcomes} are required.")

    # 7. Bulk 13-Week Scheme CSV/Excel Uploader & One-Click Term Milestones
    with st.expander("Bulk Upload Full-Term Scheme Spreadsheet (CSV / Excel)"):
        sample_scheme = pd.DataFrame([
            {
                "week": 1, "lesson": 1,
                "strand": "Scientific Investigation",
                "sub_strand": "Introduction to Integrated Science",
                "learning_outcomes": "By the end of the lesson, the learner should be able to explain the meaning of Integrated Science.",
                "key_inquiry_q": "How does science help us in daily life?",
                "learning_experiences": "Learners discuss applications of science in groups.",
                "core_comp_values_pcis": "Competencies: Critical thinking | Values: Responsibility | PCIs: Life skills",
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
                    "key_inquiry_q", "learning_experiences", "core_comp_values_pcis",
                    "learning_resources", "coursebook_1", "coursebook_2", "coursebook_3",
                    "assessment_methods", "reflection",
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
                            "" if is_844 else str(r["core_comp_values_pcis"]).strip(),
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
                                    key_inquiry_q, learning_experiences, core_comp_values_pcis, learning_resources,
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

    render_term_milestones_helper(
        teacher=teacher,
        curriculum=selected_curr,
        grade=s_grade,
        learning_area=s_area,
        term=s_term,
        year=int(s_year),
    )

    # 8. Saved Scheme Entries, Coverage Metrics & Customizer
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

    # Coverage Metrics (View-only; uncovered lessons are NOT downloadable)
    covered_count = sum(1 for r in scheme_rows if r.get("is_covered"))
    uncovered_count = len(scheme_rows) - covered_count
    pct_covered = (covered_count / len(scheme_rows) * 100) if scheme_rows else 0.0
    m1, m2, m3 = st.columns(3)
    m1.metric("Total Planned", f"{len(scheme_rows)} Lsns")
    m2.metric("Covered", f"{covered_count} ({pct_covered:.0f}%)")
    m3.metric("Not Covered (For Next Term Rollover)", f"{uncovered_count} Lsns")

    # Inline Scheme Customizer
    cust_opts = render_scheme_customizer(teacher, scheme_rows, is_844)

    # 9. Download Gate: Schemes Only (1 Free Welcome Credit / KES 25 Per Scheme Per Session)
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
        dl1.download_button(
            "Download Scheme of Work (PDF)",
            data=build_scheme_pdf(scheme_rows, meta),
            file_name=f"Scheme_{s_grade}_{s_area}_{s_term}.pdf".replace(" ", "_"),
            mime="application/pdf",
            type="primary",
            use_container_width=True,
            key=f"dl_pdf_{s_key}",
        )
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
