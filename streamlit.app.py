import hashlib
import io
import json
import os
import re
from datetime import date, datetime, timedelta
from xml.sax.saxutils import escape

import pandas as pd
import psycopg2
import streamlit as st
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Mm, Pt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from seed_all_curricula import ALL_CURRICULA_SEED

st.set_page_config(
    page_title="EasyGo Kenya Schemes of Work Portal",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =============================================================================
# 1. CONSTANTS & SUBJECT DEFAULTS
# =============================================================================
GRADE_SORT_ORDER = {
    "PP1": 1,
    "PP2": 2,
    "Grade 1": 3,
    "Grade 2": 4,
    "Grade 3": 5,
    "Grade 4": 6,
    "Grade 5": 7,
    "Grade 6": 8,
    "Grade 7": 9,
    "Grade 8": 10,
    "Grade 9": 11,
    "Grade 10": 12,
    "Grade 11": 13,
    "Grade 12": 14,
    "Form 1": 15,
    "Form 2": 16,
    "Form 3": 17,
    "Form 4": 18,
}

DEFAULT_WEEKLY_LESSONS = {
    "Mathematics": 5,
    "Mathematical Activities": 5,
    "Core Mathematics": 5,
    "English": 5,
    "English Activities": 5,
    "Kiswahili": 4,
    "Language Activities": 5,
    "Science & Technology": 4,
    "Integrated Science": 4,
    "Pre-Technical Studies": 4,
    "Agriculture and Nutrition": 4,
    "Home Science": 3,
    "Environmental & Hygiene Activities": 4,
    "Creative Arts": 3,
    "Creative Arts and Sports": 4,
    "Creative Activities": 4,
    "Social Studies": 3,
    "CRE": 3,
    "Physics": 5,
    "Chemistry": 5,
    "Biology": 5,
    "History and Citizenship": 4,
    "History and Government": 3,
    "Geography": 4,
    "Business Studies": 4,
    "Agriculture": 4,
    "Computer Science": 4,
    "Fine Arts": 4,
    "Sports and Recreation": 4,
}

PRACTICAL_DEFAULT_DOUBLES = {
    "Biology": ["1 - 2"],
    "Chemistry": ["1 - 2"],
    "Physics": ["1 - 2"],
    "Integrated Science": ["1 - 2"],
    "Science & Technology": ["1 - 2"],
    "Agriculture": ["1 - 2"],
    "Agriculture and Nutrition": ["1 - 2"],
    "Home Science": ["1 - 2"],
    "Computer Science": ["1 - 2"],
    "Pre-Technical Studies": ["1 - 2"],
    "Fine Arts": ["1 - 2"],
    "Creative Arts": ["1 - 2"],
    "Creative Arts and Sports": ["1 - 2"],
    "Sports and Recreation": ["1 - 2"],
}

APPROVED_BOOKS_BY_SUBJECT = {
    "Mathematics": "Oxford / Longhorn Mathematics ; KLB Secondary Mathematics Students' Book & Teachers' Guide",
    "Core Mathematics": "KLB Top Scholar / Longhorn Senior School Core Mathematics Grade 10",
    "Mathematical Activities": "KLB Visionary / Moran Mathematical Activities Learner's Book",
    "English": "KLB Excelling in English / Head Start Secondary English",
    "English Activities": "KLB Early Grade English / Oxford New Progressive Primary English",
    "Kiswahili": "KLB Chemchemi za Kiswahili / Longhorn Kiswahili Kitukuzwe",
    "Language Activities": "KLB Early Years Language Activities Learner's Book",
    "Biology": "KLB Secondary Biology Students' Book & Teachers' Guide",
    "Chemistry": "KLB Secondary Chemistry Students' Book & Teachers' Guide",
    "Physics": "KLB Secondary Physics Students' Book & Teachers' Guide",
    "Integrated Science": "KLB Top Scholar Integrated Science Learner's Book",
    "Science & Technology": "Oxford / KLB Science and Technology Learner's Book",
    "Pre-Technical Studies": "KLB Top Scholar Pre-Technical Studies Learner's Book",
    "Agriculture and Nutrition": "KLB Top Scholar Agriculture and Nutrition Learner's Book",
    "Home Science": "Oxford / KLB Home Science Learner's Book",
    "Computer Science": "KLB Senior School Computer Science Grade 10",
    "History and Government": "KLB History and Government Students' Book",
    "History and Citizenship": "KLB Senior School History and Citizenship Grade 10",
    "Geography": "KLB Secondary Geography Students' Book",
    "CRE": "KLB Christian Religious Education Students' Book",
    "Business Studies": "KLB Inventor Business Studies Students' Book",
    "Agriculture": "KLB Secondary Agriculture Students' Book",
}

# =============================================================================
# 2. DATABASE CONNECTION & INITIALIZATION
# =============================================================================
def get_db_connection():
    db_url = st.secrets.get("DATABASE_URL") or os.environ.get("DATABASE_URL")
    if not db_url:
        st.error("DATABASE_URL is not configured in st.secrets or environment variables.")
        st.stop()
    return psycopg2.connect(db_url)

def init_db():
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS cbe_curriculum_bank (
                    id SERIAL PRIMARY KEY,
                    curriculum VARCHAR(50) NOT NULL,
                    grade_level VARCHAR(50) NOT NULL,
                    subject VARCHAR(120) NOT NULL,
                    term VARCHAR(50) NOT NULL,
                    seq_order INTEGER DEFAULT 1,
                    topic TEXT NOT NULL,
                    sub_topic TEXT NOT NULL,
                    lessons_needed INTEGER DEFAULT 3,
                    page_ref VARCHAR(120) DEFAULT ''
                );
            """)
            cur.execute("""
                ALTER TABLE cbe_curriculum_bank
                ADD COLUMN IF NOT EXISTS seq_order INTEGER DEFAULT 1,
                ADD COLUMN IF NOT EXISTS lessons_needed INTEGER DEFAULT 3;
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS saved_schemes (
                    id SERIAL PRIMARY KEY,
                    owner_username VARCHAR(120) NOT NULL,
                    scheme_title VARCHAR(255) NOT NULL,
                    curriculum VARCHAR(50) NOT NULL,
                    grade_level VARCHAR(50) NOT NULL,
                    subject VARCHAR(120) NOT NULL,
                    term VARCHAR(50) NOT NULL,
                    academic_year VARCHAR(20) DEFAULT '2026',
                    lessons_per_week INTEGER DEFAULT 5,
                    reference_materials TEXT DEFAULT '',
                    scheme_json JSONB NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cur.execute("""
                ALTER TABLE saved_schemes
                ADD COLUMN IF NOT EXISTS scheme_title VARCHAR(255) DEFAULT 'Untitled Scheme',
                ADD COLUMN IF NOT EXISTS academic_year VARCHAR(20) DEFAULT '2026',
                ADD COLUMN IF NOT EXISTS lessons_per_week INTEGER DEFAULT 5,
                ADD COLUMN IF NOT EXISTS reference_materials TEXT DEFAULT '',
                ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP;
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS portal_users (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(80) UNIQUE NOT NULL,
                    full_name VARCHAR(150) NOT NULL,
                    tsc_number VARCHAR(50) DEFAULT '',
                    school_name VARCHAR(180) DEFAULT '',
                    phone_number VARCHAR(30) DEFAULT '',
                    role VARCHAR(30) DEFAULT 'teacher',
                    password_salt VARCHAR(64) NOT NULL,
                    password_hash VARCHAR(128) NOT NULL,
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

            # Auto-seed if curriculum bank is empty
            cur.execute("SELECT COUNT(*) FROM cbe_curriculum_bank")
            if cur.fetchone()[0] == 0:
                for row in ALL_CURRICULA_SEED:
                    c_sys, g_lvl, subj, trm, seq_o, top, sub_t, lsns, pg = row
                    if g_lvl == "Grade PP1":
                        g_lvl = "PP1"
                    cur.execute(
                        """
                        INSERT INTO cbe_curriculum_bank
                        (curriculum, grade_level, subject, term, seq_order, topic, sub_topic, lessons_needed, page_ref)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        (c_sys, g_lvl, subj, trm, int(seq_o), top, sub_t, int(lsns), pg),
                    )
        conn.commit()
    finally:
        conn.close()

# =============================================================================
# 3. PASSWORD HASHING & USER AUTHENTICATION
# =============================================================================
def hash_password(password: str, salt_hex: str | None = None) -> tuple[str, str]:
    if salt_hex is None:
        salt_bytes = os.urandom(16)
        salt_hex = salt_bytes.hex()
    else:
        salt_bytes = bytes.fromhex(salt_hex)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt_bytes, 120_000)
    return salt_hex, dk.hex()

def verify_password(password: str, salt_hex: str, stored_hash: str) -> bool:
    _, computed_hash = hash_password(password, salt_hex)
    return computed_hash == stored_hash

def register_teacher_account(
    username: str,
    full_name: str,
    tsc_number: str,
    school_name: str,
    phone_number: str,
    password: str,
) -> tuple[bool, str]:
    clean_user = username.strip().lower()
    if not re.match(r"^[a-z0-9_.-]{4,30}$", clean_user):
        return False, "Username must be 4–30 characters (letters, numbers, dots, underscores, or hyphens)."
    if clean_user in {"superadmin", "admin", "root"}:
        return False, "That username is reserved."
    if len(full_name.strip()) < 3:
        return False, "Please enter your full name."
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."

    salt_hex, pwd_hash = hash_password(password)
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM portal_users WHERE LOWER(username) = %s", (clean_user,))
            if cur.fetchone():
                return False, "Username is already taken. Please choose another one."

            cur.execute(
                """
                INSERT INTO portal_users
                (username, full_name, tsc_number, school_name, phone_number, role, password_salt, password_hash)
                VALUES (%s, %s, %s, %s, %s, 'teacher', %s, %s)
                """,
                (
                    clean_user,
                    full_name.strip(),
                    tsc_number.strip(),
                    school_name.strip(),
                    phone_number.strip(),
                    salt_hex,
                    pwd_hash,
                ),
            )
        conn.commit()
        return True, "Account created! You can now sign in."
    except Exception as exc:
        conn.rollback()
        return False, f"Registration error: {exc}"
    finally:
        conn.close()

def authenticate_portal_user(username: str, password: str) -> dict | None:
    clean_user = username.strip().lower()
    superadmin_user = str(st.secrets.get("SUPERADMIN_USER", "superadmin")).strip().lower()
    superadmin_pass = str(st.secrets.get("SUPERADMIN_PASS", "EasyGo2026!"))
    if clean_user == superadmin_user and password == superadmin_pass:
        return {
            "username": superadmin_user,
            "full_name": "System Superadmin",
            "tsc_number": "",
            "school_name": "EasyGo National Portal",
            "role": "superadmin",
        }

    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT username, full_name, tsc_number, school_name, role,
                       password_salt, password_hash, is_active
                FROM portal_users
                WHERE LOWER(username) = %s
                """,
                (clean_user,),
            )
            row = cur.fetchone()
            if not row:
                return None
            u_name, f_name, tsc_no, sch_name, role, salt_hex, pwd_hash, is_active = row
            if not is_active:
                return None
            if verify_password(password, salt_hex, pwd_hash):
                return {
                    "username": u_name,
                    "full_name": f_name,
                    "tsc_number": tsc_no or "",
                    "school_name": sch_name or "",
                    "role": role or "teacher",
                }
            return None
    finally:
        conn.close()

def get_teacher_profile(username: str) -> dict | None:
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, username, full_name, tsc_number, school_name, phone_number, role
                FROM portal_users
                WHERE LOWER(username) = %s
                """,
                (username.strip().lower(),),
            )
            row = cur.fetchone()
            if not row:
                return None
            cols = [d[0] for d in cur.description]
            return dict(zip(cols, row))
    finally:
        conn.close()

def update_teacher_profile_details(
    username: str, full_name: str, tsc_number: str, school_name: str, phone_number: str
) -> tuple[bool, str]:
    if len(full_name.strip()) < 3:
        return False, "Full name must be at least 3 characters."
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE portal_users
                SET full_name = %s, tsc_number = %s, school_name = %s, phone_number = %s
                WHERE LOWER(username) = %s
                """,
                (full_name.strip(), tsc_number.strip(), school_name.strip(), phone_number.strip(), username.strip().lower()),
            )
        conn.commit()
        return True, "Profile updated successfully."
    except Exception as exc:
        conn.rollback()
        return False, f"Could not update profile: {exc}"
    finally:
        conn.close()

def change_teacher_own_password(username: str, current_password: str, new_password: str) -> tuple[bool, str]:
    if len(new_password) < 6:
        return False, "New password must be at least 6 characters long."
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT password_salt, password_hash FROM portal_users WHERE LOWER(username) = %s",
                (username.strip().lower(),),
            )
            row = cur.fetchone()
            if not row:
                return False, "Account record not found."
            salt_hex, stored_hash = row
            if not verify_password(current_password, salt_hex, stored_hash):
                return False, "Current password is incorrect."
            new_salt, new_hash = hash_password(new_password)
            cur.execute(
                "UPDATE portal_users SET password_salt = %s, password_hash = %s WHERE LOWER(username) = %s",
                (new_salt, new_hash, username.strip().lower()),
            )
        conn.commit()
        return True, "Password changed successfully."
    except Exception as exc:
        conn.rollback()
        return False, f"Could not change password: {exc}"
    finally:
        conn.close()
# =============================================================================
# 4. CACHED CURRICULUM LOOKUPS & SEQUENTIAL SCHEME ENGINE
# =============================================================================
@st.cache_data(ttl=60)
def get_available_curricula() -> list[str]:
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT DISTINCT curriculum
                FROM cbe_curriculum_bank
                WHERE curriculum IS NOT NULL AND TRIM(curriculum) <> ''
                ORDER BY curriculum ASC
            """)
            rows = [r[0] for r in cur.fetchall()]
            return rows if rows else ["CBC", "8-4-4"]
    finally:
        conn.close()

@st.cache_data(ttl=60)
def get_grades_for_curriculum(curriculum: str) -> list[str]:
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT DISTINCT grade_level
                FROM cbe_curriculum_bank
                WHERE curriculum = %s
                  AND grade_level IS NOT NULL
                  AND TRIM(grade_level) <> ''
            """, (curriculum,))
            grades = [r[0] for r in cur.fetchall()]
            return sorted(grades, key=lambda g: (GRADE_SORT_ORDER.get(g, 99), g))
    finally:
        conn.close()

@st.cache_data(ttl=60)
def get_subjects_for_grade(curriculum: str, grade_level: str) -> list[str]:
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT DISTINCT subject
                FROM cbe_curriculum_bank
                WHERE curriculum = %s
                  AND grade_level = %s
                  AND subject IS NOT NULL
                  AND TRIM(subject) <> ''
                ORDER BY subject ASC
            """, (curriculum, grade_level))
            return [r[0] for r in cur.fetchall()]
    finally:
        conn.close()

@st.cache_data(ttl=60)
def get_terms_for_subject(curriculum: str, grade_level: str, subject: str) -> list[str]:
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT DISTINCT term
                FROM cbe_curriculum_bank
                WHERE curriculum = %s
                  AND grade_level = %s
                  AND subject = %s
                  AND term IS NOT NULL
                  AND TRIM(term) <> ''
                ORDER BY term ASC
            """, (curriculum, grade_level, subject))
            terms = [r[0] for r in cur.fetchall()]
            return terms if terms else ["Term 1", "Term 2", "Term 3"]
    finally:
        conn.close()

def fetch_ordered_units(conn, curriculum: str, grade_level: str, subject: str, term: str) -> list[dict]:
    with conn.cursor() as cur:
        cur.execute("""
            SELECT topic, sub_topic, page_ref,
                   COALESCE(seq_order, id) AS seq_order,
                   COALESCE(lessons_needed, 3) AS lessons_needed
            FROM cbe_curriculum_bank
            WHERE curriculum = %s
              AND grade_level = %s
              AND subject = %s
              AND term = %s
            ORDER BY COALESCE(seq_order, id) ASC, id ASC
        """, (curriculum, grade_level, subject, term))
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]

def build_weekly_lesson_slots(lessons_per_week: int, double_pairs: list[tuple[int, int]]) -> list[tuple[int, int]]:
    pair_map = {start: end for start, end in double_pairs}
    slots = []
    cursor = 1
    while cursor <= lessons_per_week:
        if cursor in pair_map and pair_map[cursor] <= lessons_per_week:
            end_lsn = pair_map[cursor]
            slots.append((cursor, end_lsn))
            cursor = end_lsn + 1
        else:
            slots.append((cursor, cursor))
            cursor += 1
    return slots

def build_scheme_dataframe(
    units: list[dict],
    curriculum: str,
    grade_level: str,
    subject: str,
    term_start_date,
    total_weeks: int = 13,
    lessons_per_week: int = 5,
    double_pairs: list[tuple[int, int]] | None = None,
    primary_book: str = "",
    opener_wk: int = 4,
    midterm_exam_wk: int = 6,
    midterm_break_wk: int = 8,
    endterm_exam_wk: int = 12,
) -> pd.DataFrame:
    if double_pairs is None:
        double_pairs = []

    special_weeks = {}
    if opener_wk:
        special_weeks[opener_wk] = ("OPENER / ENTRY EXAMINATION", "Examination Administration, Marking & Revision")
    if midterm_exam_wk:
        special_weeks[midterm_exam_wk] = ("MID-TERM EXAMINATION / CAT", "Examination Administration, Marking & Revision")
    if midterm_break_wk:
        special_weeks[midterm_break_wk] = ("MID-TERM BREAK", "Half-Term Holiday & Learner Rest")
    if endterm_exam_wk:
        special_weeks[endterm_exam_wk] = ("END OF TERM EXAMINATION", "Examination Administration, Marking & Revision")

    lesson_queue = []
    for u in units:
        n_lessons = max(1, int(u.get("lessons_needed") or 3))
        for _ in range(n_lessons):
            lesson_queue.append(u)

    weekly_slots = build_weekly_lesson_slots(lessons_per_week, double_pairs)
    rows = []
    q_idx = 0
    total_queued = len(lesson_queue)
    level_exam_label = "KCSE-level" if curriculum == "8-4-4" else "competency-based"

    for wk in range(1, total_weeks + 1):
        wk_start = term_start_date + timedelta(days=(wk - 1) * 7)
        wk_end = wk_start + timedelta(days=4)
        wk_label = f"{wk}\n({wk_start.strftime('%d %b')} - {wk_end.strftime('%d %b')})"

        if wk in special_weeks:
            sp_topic, sp_sub = special_weeks[wk]
            is_break = "BREAK" in sp_topic
            rows.append({
                "Wk": wk_label,
                "Lsn": f"1 - {lessons_per_week}",
                "Topic": sp_topic,
                "Sub-Topic": sp_sub,
                "Specific Objectives": (
                    "Mid-term break as per customised school / Ministry of Education term dates."
                    if is_break
                    else f"By the end of the week, the learner should answer {sp_topic.title()} questions accurately within time."
                ),
                "Teaching / Learning Activities": (
                    "Mid-term recess; learners rest and consolidate prior learning."
                    if is_break
                    else f"Sitting {sp_topic.title()}, supervised invigilation, marking, and script review."
                ),
                "Teaching / Learning Aids": "" if is_break else "Question papers, marking schemes, revision papers",
                "References (Book & Pages)": "" if is_break else f"{primary_book} — Revision".strip(" —"),
                "Assessment": "" if is_break else sp_topic.title(),
                "Remarks": "",
            })
            continue

        for start_lsn, end_lsn in weekly_slots:
            lsn_str = str(start_lsn) if start_lsn == end_lsn else f"{start_lsn} - {end_lsn}"
            slot_span = end_lsn - start_lsn + 1
            is_double = slot_span >= 2

            if q_idx >= total_queued:
                rows.append({
                    "Wk": wk_label,
                    "Lsn": lsn_str,
                    "Topic": "Topical Revision & Consolidation",
                    "Sub-Topic": f"Mixed {subject} Revision {'& Practical ' if is_double else ''}Exercises",
                    "Specific Objectives": f"By the end of the lesson, the learner should be able to solve mixed {level_exam_label} questions accurately.",
                    "Teaching / Learning Activities": (
                        "Practical/lab drills, timed problem solving, group discussion, and marking scheme review."
                        if is_double
                        else "Timed practice, worked examples, oral questions, and marking scheme review."
                    ),
                    "Teaching / Learning Aids": f"{grade_level} {subject} textbooks ({primary_book}), past papers, reference notes",
                    "References (Book & Pages)": f"{primary_book} — Revision".strip(" —"),
                    "Assessment": "Practical observation, oral questions, structured tasks, CAT" if is_double else "Oral questions, structured calculation/essay tasks, CAT",
                    "Remarks": "",
                })
                continue

            curr = lesson_queue[q_idx]
            sub_topic = curr["sub_topic"]
            page_ref = curr.get("page_ref") or ""
            ref_text = f"{primary_book} {page_ref}".strip()

            activities_text = (
                f"Practical/laboratory activity, demonstration, guided group work, and structured practice on {sub_topic}."
                if is_double
                else f"Exposition, class discussion, worked examples, and structured practice on {sub_topic}."
            )
            assessment_text = (
                "Practical/lab checklist, observation, oral questions, structured tasks"
                if is_double
                else "Oral questions, structured essay/calculation tasks, CAT"
            )

            rows.append({
                "Wk": wk_label,
                "Lsn": lsn_str,
                "Topic": curr["topic"],
                "Sub-Topic": sub_topic,
                "Specific Objectives": (
                    f"By the end of the lesson, the learner should be able to:\n"
                    f"a) explain key concepts under {sub_topic},\n"
                    f"b) apply principles of {sub_topic} to solve {level_exam_label} questions."
                ),
                "Teaching / Learning Activities": activities_text,
                "Teaching / Learning Aids": f"{grade_level} {subject} textbooks ({ref_text}), charts, past papers, reference notes",
                "References (Book & Pages)": ref_text,
                "Assessment": assessment_text,
                "Remarks": "",
            })

            q_idx += slot_span

    return pd.DataFrame(rows)

# =============================================================================
# 5. INLINE DOUBLE-LESSON MERGE / SPLIT HELPERS
# =============================================================================
def _parse_lsn_bounds(lsn_val: str) -> tuple[int, int] | None:
    nums = [int(x) for x in re.findall(r"\d+", str(lsn_val or ""))]
    if len(nums) == 1:
        return (nums[0], nums[0])
    if len(nums) >= 2:
        return (nums[0], nums[1])
    return None

def merge_consecutive_lessons_in_week(df: pd.DataFrame, target_wk: str, start_lsn: int) -> pd.DataFrame:
    rows = df.to_dict("records")
    new_rows = []
    i = 0
    while i < len(rows):
        curr = rows[i]
        if curr["Wk"] == target_wk and i + 1 < len(rows) and rows[i + 1]["Wk"] == target_wk:
            b1 = _parse_lsn_bounds(curr["Lsn"])
            b2 = _parse_lsn_bounds(rows[i + 1]["Lsn"])
            if b1 == (start_lsn, start_lsn) and b2 == (start_lsn + 1, start_lsn + 1):
                nxt = rows[i + 1]
                merged = dict(curr)
                merged["Lsn"] = f"{start_lsn} - {start_lsn + 1}"
                if curr["Sub-Topic"] != nxt["Sub-Topic"]:
                    merged["Sub-Topic"] = f"{curr['Sub-Topic']} & {nxt['Sub-Topic']}"
                    merged["Specific Objectives"] = f"{curr['Specific Objectives']}\n{nxt['Specific Objectives']}"
                merged["Teaching / Learning Activities"] = (
                    f"Practical/double-lesson session: {merged['Sub-Topic']} — "
                    f"demonstration, guided group work, and structured practice."
                )
                merged["Assessment"] = "Practical/lab checklist, observation, oral questions, structured tasks"
                new_rows.append(merged)
                i += 2
                continue
        new_rows.append(curr)
        i += 1
    return pd.DataFrame(new_rows)

def split_double_lesson_in_week(df: pd.DataFrame, target_wk: str, start_lsn: int, end_lsn: int) -> pd.DataFrame:
    rows = df.to_dict("records")
    new_rows = []
    for curr in rows:
        if curr["Wk"] == target_wk and _parse_lsn_bounds(curr["Lsn"]) == (start_lsn, end_lsn):
            for lsn_num in range(start_lsn, end_lsn + 1):
                single = dict(curr)
                single["Lsn"] = str(lsn_num)
                single["Teaching / Learning Activities"] = (
                    f"Exposition, class discussion, worked examples, and structured practice on {single['Sub-Topic']}."
                )
                single["Assessment"] = "Oral questions, structured essay/calculation tasks, CAT"
                new_rows.append(single)
        else:
            new_rows.append(curr)
    return pd.DataFrame(new_rows)

# =============================================================================
# 6. SAVED SCHEMES CLOUD LIBRARY CRUD
# =============================================================================
def save_or_update_teacher_scheme(
    owner_username: str,
    scheme_title: str,
    curriculum: str,
    grade_level: str,
    subject: str,
    term: str,
    academic_year: str,
    lessons_per_week: int,
    reference_materials: str,
    scheme_df: pd.DataFrame,
    existing_scheme_id: int | None = None,
) -> int:
    payload = json.dumps(scheme_df.to_dict("records"), ensure_ascii=False)
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            if existing_scheme_id:
                cur.execute(
                    """
                    UPDATE saved_schemes
                    SET scheme_title = %s, curriculum = %s, grade_level = %s, subject = %s,
                        term = %s, academic_year = %s, lessons_per_week = %s,
                        reference_materials = %s, scheme_json = %s::jsonb,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = %s AND owner_username = %s
                    RETURNING id
                    """,
                    (
                        scheme_title.strip(), curriculum, grade_level, subject, term,
                        academic_year.strip(), int(lessons_per_week), reference_materials.strip(),
                        payload, int(existing_scheme_id), owner_username,
                    ),
                )
                row = cur.fetchone()
                if row:
                    conn.commit()
                    return int(row[0])

            cur.execute(
                """
                INSERT INTO saved_schemes
                (owner_username, scheme_title, curriculum, grade_level, subject, term,
                 academic_year, lessons_per_week, reference_materials, scheme_json)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb)
                RETURNING id
                """,
                (
                    owner_username, scheme_title.strip(), curriculum, grade_level, subject,
                    term, academic_year.strip(), int(lessons_per_week),
                    reference_materials.strip(), payload,
                ),
            )
            new_id = int(cur.fetchone()[0])
        conn.commit()
        return new_id
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def list_user_saved_schemes(owner_username: str) -> list[dict]:
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, scheme_title, curriculum, grade_level, subject, term,
                       academic_year, lessons_per_week, reference_materials, updated_at
                FROM saved_schemes
                WHERE owner_username = %s
                ORDER BY updated_at DESC, id DESC
                """,
                (owner_username,),
            )
            cols = [d[0] for d in cur.description]
            return [dict(zip(cols, r)) for r in cur.fetchall()]
    finally:
        conn.close()

def load_saved_scheme_by_id(scheme_id: int, owner_username: str) -> dict | None:
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, scheme_title, curriculum, grade_level, subject, term,
                       academic_year, lessons_per_week, reference_materials, scheme_json
                FROM saved_schemes
                WHERE id = %s AND owner_username = %s
                """,
                (int(scheme_id), owner_username),
            )
            row = cur.fetchone()
            if not row:
                return None
            cols = [d[0] for d in cur.description]
            record = dict(zip(cols, row))
            raw_json = record["scheme_json"]
            if isinstance(raw_json, str):
                raw_json = json.loads(raw_json)
            record["scheme_df"] = pd.DataFrame(raw_json)
            return record
    finally:
        conn.close()

def delete_saved_scheme(scheme_id: int, owner_username: str) -> None:
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM saved_schemes WHERE id = %s AND owner_username = %s",
                (int(scheme_id), owner_username),
            )
        conn.commit()
    finally:
        conn.close()

# =============================================================================
# 7. PRINTABLE PDF & WORD (.DOCX) EXPORTERS
# =============================================================================
def _p(text: str, style: ParagraphStyle) -> Paragraph:
    safe = escape(str(text or "")).replace("\n", "<br/>")
    return Paragraph(safe, style)

def build_bw_scheme_pdf(
    rows: list[dict],
    curriculum: str,
    grade_level: str,
    subject: str,
    term: str,
    term_dates_label: str = "05 Jan 2026 – 03 Apr 2026",
    teacher_name: str = "Teacher",
    tsc_number: str = "",
    school_name: str = "",
    lessons_per_week: int = 5,
    reference_materials: str = "",
) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        leftMargin=10 * mm,
        rightMargin=10 * mm,
        topMargin=10 * mm,
        bottomMargin=12 * mm,
    )

    styles = getSampleStyleSheet()
    school_style = ParagraphStyle(
        "SchoolBanner", parent=styles["Heading1"], fontName="Helvetica-Bold",
        fontSize=13, leading=15, alignment=1, textColor=colors.black, spaceAfter=1 * mm,
    )
    portal_style = ParagraphStyle(
        "PortalHeader", parent=styles["Heading2"], fontName="Helvetica-Bold",
        fontSize=10.5, leading=13, alignment=1, textColor=colors.black, spaceAfter=1 * mm,
    )
    sub_banner_style = ParagraphStyle(
        "SubBanner", parent=styles["Normal"], fontName="Helvetica-Bold",
        fontSize=9.5, leading=12, alignment=1, textColor=colors.black, spaceAfter=3 * mm,
    )
    meta_style = ParagraphStyle(
        "MetaCell", parent=styles["Normal"], fontName="Helvetica",
        fontSize=7.5, leading=9.5, textColor=colors.black,
    )
    th_style = ParagraphStyle(
        "TableHeader", parent=styles["Normal"], fontName="Helvetica-Bold",
        fontSize=7.5, leading=9, alignment=1, textColor=colors.black,
    )
    td_style = ParagraphStyle(
        "TableCell", parent=styles["Normal"], fontName="Helvetica",
        fontSize=7.0, leading=8.8, textColor=colors.black,
    )

    elements = []
    if school_name.strip():
        elements.append(_p(school_name.strip().upper(), school_style))
    elements.append(_p("EASYGO NATIONAL PORTAL", portal_style))
    elements.append(
        _p(
            f"{curriculum} SCHEME OF WORK | {grade_level} — {subject} | {term} ({term_dates_label})",
            sub_banner_style,
        )
    )

    generated_str = datetime.now().strftime("%d %b %Y")
    tsc_display = tsc_number.strip() if tsc_number.strip() else "N/A"
    teacher_display = f"<b>Teacher:</b> {escape(teacher_name)} &nbsp;&nbsp;|&nbsp;&nbsp; <b>TSC No:</b> {escape(tsc_display)}"

    meta_data = [
        [
            Paragraph(teacher_display, meta_style),
            Paragraph(f"<b>Lessons / Week:</b> {lessons_per_week}", meta_style),
            Paragraph(f"<b>Date Generated:</b> {generated_str}", meta_style),
        ],
        [
            Paragraph(f"<b>Approved Reference Materials:</b> {escape(reference_materials)}", meta_style),
            "",
            "",
        ],
    ]

    page_w = landscape(A4)[0] - 20 * mm
    meta_table = Table(meta_data, colWidths=[page_w * 0.50, page_w * 0.25, page_w * 0.25])
    meta_table.setStyle(
        TableStyle([
            ("BOX", (0, 0), (-1, -1), 0.75, colors.black),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.black),
            ("SPAN", (0, 1), (2, 1)),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ])
    )
    elements.append(meta_table)
    elements.append(Spacer(1, 3 * mm))

    headers = [
        "Wk", "Lsn",
        "Strand / Topic" if curriculum == "CBC" else "Topic",
        "Sub-Strand / Sub-Topic" if curriculum == "CBC" else "Sub-Topic",
        "Specific Learning Outcomes" if curriculum == "CBC" else "Specific Objectives",
        "Teaching / Learning Activities",
        "Teaching / Learning Aids",
        "References (Book & Pages)",
        "Assessment",
        "Remarks",
    ]
    table_data = [[_p(h, th_style) for h in headers]]
    for r in rows:
        table_data.append([
            _p(r.get("Wk", ""), td_style),
            _p(r.get("Lsn", ""), td_style),
            _p(r.get("Topic", ""), td_style),
            _p(r.get("Sub-Topic", ""), td_style),
            _p(r.get("Specific Objectives", ""), td_style),
            _p(r.get("Teaching / Learning Activities", ""), td_style),
            _p(r.get("Teaching / Learning Aids", ""), td_style),
            _p(r.get("References (Book & Pages)", ""), td_style),
            _p(r.get("Assessment", ""), td_style),
            _p(r.get("Remarks", ""), td_style),
        ])

    col_widths = [
        page_w * 0.065, page_w * 0.045, page_w * 0.105, page_w * 0.115,
        page_w * 0.175, page_w * 0.165, page_w * 0.105, page_w * 0.095,
        page_w * 0.075, page_w * 0.055,
    ]
    scheme_table = Table(table_data, colWidths=col_widths, repeatRows=1)
    scheme_table.setStyle(
        TableStyle([
            ("BOX", (0, 0), (-1, -1), 0.75, colors.black),
            ("INNERGRID", (0, 0), (-1, -1), 0.45, colors.black),
            ("BACKGROUND", (0, 0), (-1, 0), colors.whitesmoke),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 3.5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 3.5),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ])
    )
    elements.append(scheme_table)
    elements.append(Spacer(1, 5 * mm))

    sign_data = [
        [
            Paragraph(f"<b>Prepared By (Teacher):</b> {escape(teacher_name)} (TSC: {escape(tsc_display)})", meta_style),
            Paragraph("<b>Signature:</b> ________________________", meta_style),
            Paragraph("<b>Date:</b> ________________", meta_style),
        ],
        [
            Paragraph("<b>Checked By (H.O.D):</b> ________________________", meta_style),
            Paragraph("<b>Signature:</b> ________________________", meta_style),
            Paragraph("<b>Date:</b> ________________", meta_style),
        ],
        [
            Paragraph("<b>Approved By (Deputy Principal):</b> _________________", meta_style),
            Paragraph("<b>Signature & Stamp:</b> ________________", meta_style),
            Paragraph("<b>Date:</b> ________________", meta_style),
        ],
    ]
    sign_table = Table(sign_data, colWidths=[page_w * 0.44, page_w * 0.34, page_w * 0.22])
    sign_table.setStyle(
        TableStyle([
            ("BOX", (0, 0), (-1, -1), 0.6, colors.black),
            ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.black),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ])
    )
    elements.append(sign_table)

    def _draw_footer(canvas, doc_obj):
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        footer_left = f"{school_name.strip()} • EasyGo Kenya Schemes of Work Portal" if school_name.strip() else "EasyGo Kenya Schemes of Work Portal • Official Printable Copy"
        canvas.drawString(10 * mm, 6.5 * mm, footer_left)
        canvas.drawRightString(landscape(A4)[0] - 10 * mm, 6.5 * mm, f"Page {canvas.getPageNumber()}")
        canvas.restoreState()

    doc.build(elements, onFirstPage=_draw_footer, onLaterPages=_draw_footer)
    return buffer.getvalue()

def build_scheme_docx(
    rows: list[dict],
    curriculum: str,
    grade_level: str,
    subject: str,
    term: str,
    term_dates_label: str = "05 Jan 2026 – 03 Apr 2026",
    teacher_name: str = "Teacher",
    tsc_number: str = "",
    school_name: str = "",
    lessons_per_week: int = 5,
    reference_materials: str = "",
) -> bytes:
    doc = Document()
    section = doc.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width = Mm(297)
    section.page_height = Mm(210)
    section.left_margin = Mm(10)
    section.right_margin = Mm(10)
    section.top_margin = Mm(10)
    section.bottom_margin = Mm(10)

    if school_name.strip():
        p_sch = doc.add_paragraph()
        p_sch.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_sch = p_sch.add_run(school_name.strip().upper())
        r_sch.bold = True
        r_sch.font.size = Pt(13)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = p_title.add_run("EASYGO NATIONAL PORTAL")
    r_title.bold = True
    r_title.font.size = Pt(11)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_sub = p_sub.add_run(f"{curriculum} SCHEME OF WORK | {grade_level} — {subject} | {term} ({term_dates_label})")
    r_sub.bold = True
    r_sub.font.size = Pt(10)

    tsc_display = tsc_number.strip() if tsc_number.strip() else "N/A"
    generated_str = datetime.now().strftime("%d %b %Y")

    meta_tbl = doc.add_table(rows=2, cols=3)
    meta_tbl.style = "Table Grid"
    meta_tbl.cell(0, 0).text = f"Teacher: {teacher_name}  |  TSC No: {tsc_display}"
    meta_tbl.cell(0, 1).text = f"Lessons / Week: {lessons_per_week}"
    meta_tbl.cell(0, 2).text = f"Date Generated: {generated_str}"
    merged_ref = meta_tbl.cell(1, 0).merge(meta_tbl.cell(1, 2))
    merged_ref.text = f"Approved Reference Materials: {reference_materials}"

    for row in meta_tbl.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(8)

    doc.add_paragraph("")

    headers = [
        "Wk", "Lsn",
        "Strand / Topic" if curriculum == "CBC" else "Topic",
        "Sub-Strand / Sub-Topic" if curriculum == "CBC" else "Sub-Topic",
        "Specific Learning Outcomes" if curriculum == "CBC" else "Specific Objectives",
        "Teaching / Learning Activities",
        "Teaching / Learning Aids",
        "References (Book & Pages)",
        "Assessment",
        "Remarks",
    ]
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.style = "Table Grid"

    for idx, h in enumerate(headers):
        cell = tbl.rows[0].cells[idx]
        cell.text = h
        for p in cell.paragraphs:
            for run in p.runs:
                run.bold = True
                run.font.size = Pt(7.5)

    for r in rows:
        row_cells = tbl.add_row().cells
        vals = [
            r.get("Wk", ""), r.get("Lsn", ""), r.get("Topic", ""), r.get("Sub-Topic", ""),
            r.get("Specific Objectives", ""), r.get("Teaching / Learning Activities", ""),
            r.get("Teaching / Learning Aids", ""), r.get("References (Book & Pages)", ""),
            r.get("Assessment", ""), r.get("Remarks", ""),
        ]
        for idx, val in enumerate(vals):
            row_cells[idx].text = str(val or "")
            for p in row_cells[idx].paragraphs:
                for run in p.runs:
                    run.font.size = Pt(7)

    doc.add_paragraph("")

    sign_tbl = doc.add_table(rows=3, cols=3)
    sign_tbl.style = "Table Grid"
    sign_rows = [
        (f"Prepared By (Teacher): {teacher_name} (TSC: {tsc_display})", "Signature: ___________________", "Date: ____________"),
        ("Checked By (H.O.D): _______________________", "Signature: ___________________", "Date: ____________"),
        ("Approved By (Deputy Principal): ____________", "Signature & Stamp: ___________", "Date: ____________"),
    ]
    for r_idx, tup in enumerate(sign_rows):
        for c_idx, txt in enumerate(tup):
            sign_tbl.cell(r_idx, c_idx).text = txt
            for p in sign_tbl.cell(r_idx, c_idx).paragraphs:
                for run in p.runs:
                    run.font.size = Pt(8)

    out = io.BytesIO()
    doc.save(out)
    return out.getvalue()
# =============================================================================
# 8. AUTH GATE (SIGN IN & CREATE TEACHER ACCOUNT)
# =============================================================================
def render_auth_gate():
    st.markdown("## EasyGo Kenya Schemes of Work Portal")
    st.caption("Official CBC / CBE & 8-4-4 Scheme of Work Generator • Sign in or create a teacher account.")

    tab_login, tab_register = st.tabs(["Sign In", "Create Teacher Account"])

    with tab_login:
        with st.form("portal_login_form", clear_on_submit=False):
            login_user = st.text_input("Username", placeholder="e.g., jkamau")
            login_pass = st.text_input("Password", type="password")
            submitted_login = st.form_submit_button("Sign In", type="primary", use_container_width=True)

            if submitted_login:
                user_profile = authenticate_portal_user(login_user, login_pass)
                if user_profile:
                    st.session_state["authenticated"] = True
                    st.session_state["username"] = user_profile["username"]
                    st.session_state["teacher_full_name"] = user_profile["full_name"]
                    st.session_state["teacher_tsc"] = user_profile["tsc_number"]
                    st.session_state["teacher_school"] = user_profile["school_name"]
                    st.session_state["user_role"] = user_profile["role"]
                    st.rerun()
                else:
                    st.error("Invalid username or password, or account suspended.")

    with tab_register:
        with st.form("teacher_signup_form", clear_on_submit=False):
            r_col1, r_col2 = st.columns(2)
            with r_col1:
                reg_full_name = st.text_input("Full Name *", placeholder="e.g., Jane Wanjiku Kamau")
                reg_username = st.text_input("Choose Username *", placeholder="e.g., jkamau")
                reg_password = st.text_input("Create Password (min 6 chars) *", type="password")
            with r_col2:
                reg_tsc = st.text_input("TSC Number (Optional)", placeholder="e.g., 654321")
                reg_school = st.text_input("School Name", placeholder="e.g., St. Mary's Secondary School")
                reg_phone = st.text_input("Phone Number (Optional)", placeholder="e.g., 0712345678")

            reg_confirm = st.text_input("Confirm Password *", type="password")
            auto_login_after_signup = st.checkbox("Sign me in automatically after creating account", value=True)
            submitted_signup = st.form_submit_button("Create Teacher Account", type="primary", use_container_width=True)

            if submitted_signup:
                if reg_password != reg_confirm:
                    st.error("Passwords do not match.")
                else:
                    ok, msg = register_teacher_account(
                        username=reg_username,
                        full_name=reg_full_name,
                        tsc_number=reg_tsc,
                        school_name=reg_school,
                        phone_number=reg_phone,
                        password=reg_password,
                    )
                    if ok:
                        if auto_login_after_signup:
                            st.session_state["authenticated"] = True
                            st.session_state["username"] = reg_username.strip().lower()
                            st.session_state["teacher_full_name"] = reg_full_name.strip()
                            st.session_state["teacher_tsc"] = reg_tsc.strip()
                            st.session_state["teacher_school"] = reg_school.strip()
                            st.session_state["user_role"] = "teacher"
                            st.rerun()
                        else:
                            st.success(msg)
                    else:
                        st.error(msg)

# =============================================================================
# 9. SIDEBAR PROFILE & PASSWORD MANAGER
# =============================================================================
def render_sidebar_teacher_profile():
    username = st.session_state.get("username", "")
    role = st.session_state.get("user_role", "teacher").lower()

    with st.sidebar:
        st.markdown("### EasyGo National Portal")
        if st.button("Sign Out", use_container_width=True, key="btn_sidebar_logout"):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.rerun()

        st.divider()
        st.markdown("### My Account")

        if role == "superadmin":
            st.info(
                f"**{st.session_state.get('teacher_full_name', 'System Superadmin')}** (`@{username}`)\n\n"
                f"Role: **Superadmin**"
            )
            return

        profile = get_teacher_profile(username)
        if not profile:
            st.caption(f"Signed in as `@{username}`")
            return

        st.session_state["teacher_full_name"] = profile["full_name"]
        st.session_state["teacher_tsc"] = profile["tsc_number"] or ""
        st.session_state["teacher_school"] = profile["school_name"] or ""

        with st.container(border=True):
            st.markdown(f"**{profile['full_name']}**")
            st.caption(
                f"Username: `@{profile['username']}`  \n"
                f"TSC No: **{profile['tsc_number'] or 'Not set'}**  \n"
                f"School: **{profile['school_name'] or 'Not set'}**  \n"
                f"Phone: **{profile['phone_number'] or 'Not set'}**"
            )

        with st.expander("Edit Profile Details", expanded=False):
            with st.form("sidebar_edit_profile_form", clear_on_submit=False):
                edit_name = st.text_input("Full Name", value=profile["full_name"])
                edit_tsc = st.text_input("TSC Number", value=profile["tsc_number"] or "")
                edit_school = st.text_input("School Name", value=profile["school_name"] or "")
                edit_phone = st.text_input("Phone Number", value=profile["phone_number"] or "")

                if st.form_submit_button("Save Profile", type="primary", use_container_width=True):
                    ok, msg = update_teacher_profile_details(
                        username=username,
                        full_name=edit_name,
                        tsc_number=edit_tsc,
                        school_name=edit_school,
                        phone_number=edit_phone,
                    )
                    if ok:
                        st.session_state["teacher_full_name"] = edit_name.strip()
                        st.session_state["teacher_tsc"] = edit_tsc.strip()
                        st.session_state["teacher_school"] = edit_school.strip()
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

        with st.expander("Change Password", expanded=False):
            with st.form("sidebar_change_pwd_form", clear_on_submit=True):
                curr_pwd = st.text_input("Current Password", type="password")
                new_pwd = st.text_input("New Password (min 6 chars)", type="password")
                conf_pwd = st.text_input("Confirm New Password", type="password")

                if st.form_submit_button("Update Password", use_container_width=True):
                    if new_pwd != conf_pwd:
                        st.error("New passwords do not match.")
                    else:
                        ok, msg = change_teacher_own_password(
                            username=username,
                            current_password=curr_pwd,
                            new_password=new_pwd,
                        )
                        if ok:
                            st.success(msg)
                        else:
                            st.error(msg)

# =============================================================================
# 10. TEACHER SCHEME GENERATOR WORKSPACE
# =============================================================================
def render_teacher_workspace():
    current_user = st.session_state.get("username", "teacher")
    is_superadmin = st.session_state.get("user_role", "").lower() == "superadmin"

    st.markdown("### Scheme of Work Generator Workspace")

    # Saved Schemes Cloud Library Expander
    with st.expander("My Saved Schemes (Reload, Clone or Delete Past Schemes)", expanded=False):
        saved_list = list_user_saved_schemes(current_user)
        if not saved_list:
            st.info("No saved schemes yet. Generate a scheme below and click 'Save as New Copy' to store it here.")
        else:
            scheme_lookup = {
                item["id"]: (
                    f"{item['scheme_title']}  |  {item['grade_level']} {item['subject']} "
                    f"({item['term']}) — Updated {item['updated_at'].strftime('%d %b %Y %H:%M')}"
                )
                for item in saved_list
            }
            chosen_saved_id = st.selectbox(
                "Select a Saved Scheme",
                options=list(scheme_lookup.keys()),
                format_func=lambda sid: scheme_lookup[sid],
                key="history_scheme_selector",
            )
            h_col1, h_col2, h_col3 = st.columns(3)
            with h_col1:
                if st.button("Load Into Editor", type="primary", use_container_width=True, key="btn_load_saved"):
                    loaded = load_saved_scheme_by_id(chosen_saved_id, current_user)
                    if loaded:
                        st.session_state["scheme_df"] = loaded["scheme_df"]
                        st.session_state["active_saved_scheme_id"] = loaded["id"]
                        st.session_state["active_saved_scheme_title"] = loaded["scheme_title"]
                        st.rerun()
            with h_col2:
                if st.button("Clone as Copy", use_container_width=True, key="btn_clone_saved"):
                    loaded = load_saved_scheme_by_id(chosen_saved_id, current_user)
                    if loaded:
                        clone_title = f"{loaded['scheme_title']} (Copy)"
                        new_clone_id = save_or_update_teacher_scheme(
                            owner_username=current_user,
                            scheme_title=clone_title,
                            curriculum=loaded["curriculum"],
                            grade_level=loaded["grade_level"],
                            subject=loaded["subject"],
                            term=loaded["term"],
                            academic_year=loaded["academic_year"],
                            lessons_per_week=loaded["lessons_per_week"],
                            reference_materials=loaded["reference_materials"],
                            scheme_df=loaded["scheme_df"],
                            existing_scheme_id=None,
                        )
                        st.session_state["scheme_df"] = loaded["scheme_df"]
                        st.session_state["active_saved_scheme_id"] = new_clone_id
                        st.session_state["active_saved_scheme_title"] = clone_title
                        st.rerun()
            with h_col3:
                if st.button("Delete Scheme", use_container_width=True, key="btn_delete_saved"):
                    delete_saved_scheme(chosen_saved_id, current_user)
                    if st.session_state.get("active_saved_scheme_id") == chosen_saved_id:
                        st.session_state.pop("active_saved_scheme_id", None)
                        st.session_state.pop("active_saved_scheme_title", None)
                    st.rerun()

    # Cascading Curriculum -> Grade -> Subject -> Term Selectors
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        selected_curriculum = st.selectbox(
            "Curriculum System",
            options=get_available_curricula(),
            key="ws_curriculum_select",
        )
    with c2:
        grade_options = get_grades_for_curriculum(selected_curriculum)
        selected_grade = st.selectbox("Grade / Form", options=grade_options, key="ws_grade_select") if grade_options else None
    with c3:
        subject_options = get_subjects_for_grade(selected_curriculum, selected_grade) if selected_grade else []
        selected_subject = st.selectbox("Subject / Learning Area", options=subject_options, key="ws_subject_select") if subject_options else None
    with c4:
        term_options = get_terms_for_subject(selected_curriculum, selected_grade, selected_subject) if (selected_grade and selected_subject) else ["Term 1", "Term 2", "Term 3"]
        selected_term = st.selectbox("Term", options=term_options, key="ws_term_select")

    # Term Dates, Pacing & Double-Lesson Slots
    d1, d2, d3, d4 = st.columns([1.1, 1.1, 0.9, 1.4])
    with d1:
        term_start_date = st.date_input("Term Start Date", value=date(2026, 1, 5), key="ws_term_start")
    with d2:
        default_weeks = 9 if selected_term == "Term 3" else 13
        total_weeks = st.number_input("Total Weeks", min_value=6, max_value=16, value=default_weeks, key=f"ws_weeks_{selected_term}")
    with d3:
        suggested_lessons = DEFAULT_WEEKLY_LESSONS.get(selected_subject or "", 5)
        lessons_per_week = st.number_input(
            "Lessons / Week",
            min_value=1,
            max_value=12,
            value=suggested_lessons,
            key=f"ws_lessons_{selected_curriculum}_{selected_grade}_{selected_subject}",
        )
    with d4:
        valid_double_pairs = [f"{i} - {i + 1}" for i in range(1, int(lessons_per_week))]
        raw_defaults = PRACTICAL_DEFAULT_DOUBLES.get(selected_subject or "", [])
        default_doubles = [p for p in raw_defaults if p in valid_double_pairs]
        selected_double_pairs = st.multiselect(
            "Double Lesson Pairs (Lab / Practical)",
            options=valid_double_pairs,
            default=default_doubles,
            key=f"ws_doubles_{selected_curriculum}_{selected_grade}_{selected_subject}_{lessons_per_week}",
        )

    cleaned_double_pairs = []
    used_lsns = set()
    for pair in sorted(selected_double_pairs, key=lambda x: int(x.split("-")[0].strip())):
        a, b = [int(p.strip()) for p in pair.split("-")]
        if a not in used_lsns and b not in used_lsns:
            cleaned_double_pairs.append((a, b))
            used_lsns.update({a, b})

    # Exam & Break Milestones
    with st.expander("Term Exam & Mid-Term Break Weeks", expanded=False):
        m1, m2, m3, m4 = st.columns(4)
        opener_week = m1.number_input("Opener Exam Week (0=None)", min_value=0, max_value=16, value=4 if total_weeks >= 11 else 0)
        midterm_exam_week = m2.number_input("Mid-Term Exam Week (0=None)", min_value=0, max_value=16, value=6 if total_weeks >= 11 else 4)
        midterm_break_week = m3.number_input("Mid-Term Break Week (0=None)", min_value=0, max_value=16, value=8 if total_weeks >= 11 else 0)
        endterm_exam_week = m4.number_input("End-Term Exam Week (0=None)", min_value=0, max_value=16, value=int(total_weeks) - 1)

    # Textbook Reference Input
    default_book = APPROVED_BOOKS_BY_SUBJECT.get(
        selected_subject or "",
        f"KLB / Oxford {selected_grade or ''} {selected_subject or ''} Learner's Book".strip(),
    )
    approved_refs = st.text_input("Approved Reference Materials", value=default_book, key="ws_approved_refs")

    # Fetch Ordered Units & Render Strand/Sub-Strand Customizer
    available_units = []
    if selected_grade and selected_subject and selected_term:
        conn = get_db_connection()
        try:
            available_units = fetch_ordered_units(conn, selected_curriculum, selected_grade, selected_subject, selected_term)
        finally:
            conn.close()

    strand_label = "Strand / Topic" if selected_curriculum == "CBC" else "Topic"
    sub_strand_label = "Sub-Strand / Sub-Topic" if selected_curriculum == "CBC" else "Sub-Topic"
    selected_units_for_generation = available_units

    if available_units:
        with st.expander(f"Customize {strand_label}s & {sub_strand_label}s ({len(available_units)} units loaded)", expanded=False):
            unique_strands = list(dict.fromkeys(u["topic"] for u in available_units))
            chosen_strands = st.multiselect(
                f"Filter by {strand_label}",
                options=unique_strands,
                default=unique_strands,
                key=f"filter_strands_{selected_curriculum}_{selected_grade}_{selected_subject}_{selected_term}",
            )
            filtered_units = [u for u in available_units if u["topic"] in chosen_strands]
            config_df = pd.DataFrame([
                {
                    "Include": True,
                    "Order": int(u.get("seq_order") or idx + 1),
                    strand_label: u["topic"],
                    sub_strand_label: u["sub_topic"],
                    "Lessons": int(u.get("lessons_needed") or 3),
                    "Pages": u.get("page_ref") or "",
                }
                for idx, u in enumerate(filtered_units)
            ])
            edited_config_df = st.data_editor(
                config_df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Include": st.column_config.CheckboxColumn("Include", default=True),
                    "Order": st.column_config.NumberColumn("Order", min_value=1, max_value=100, step=1),
                    strand_label: st.column_config.TextColumn(strand_label, disabled=True),
                    sub_strand_label: st.column_config.TextColumn(sub_strand_label, disabled=True),
                    "Lessons": st.column_config.NumberColumn("Lessons", min_value=1, max_value=40, step=1),
                    "Pages": st.column_config.TextColumn("Pages"),
                },
                key=f"unit_editor_{selected_curriculum}_{selected_grade}_{selected_subject}_{selected_term}",
            )
            active_rows = edited_config_df[edited_config_df["Include"] == True].sort_values(by="Order", ascending=True)
            selected_units_for_generation = [
                {
                    "seq_order": int(r["Order"]),
                    "topic": str(r[strand_label]),
                    "sub_topic": str(r[sub_strand_label]),
                    "lessons_needed": int(r["Lessons"]),
                    "page_ref": str(r["Pages"]),
                }
                for _, r in active_rows.iterrows()
            ]
            total_planned_lessons = sum(u["lessons_needed"] for u in selected_units_for_generation)
            st.info(f"Selected **{len(selected_units_for_generation)}** units totaling **{total_planned_lessons} lessons**.")

            if is_superadmin:
                if st.button(
                    "Save Custom Lesson Pacing Back to Database",
                    use_container_width=True,
                    key=f"save_pacing_{selected_curriculum}_{selected_grade}_{selected_subject}_{selected_term}",
                ):
                    conn = get_db_connection()
                    try:
                        with conn.cursor() as cur:
                            for _, r in edited_config_df.iterrows():
                                cur.execute(
                                    """
                                    UPDATE cbe_curriculum_bank
                                    SET seq_order = %s, lessons_needed = %s, page_ref = %s
                                    WHERE curriculum = %s AND grade_level = %s AND subject = %s
                                      AND term = %s AND topic = %s AND sub_topic = %s
                                    """,
                                    (
                                        int(r["Order"]), int(r["Lessons"]), str(r["Pages"]).strip(),
                                        selected_curriculum, selected_grade, selected_subject,
                                        selected_term, str(r[strand_label]).strip(), str(r[sub_strand_label]).strip(),
                                    ),
                                )
                        conn.commit()
                        st.cache_data.clear()
                        st.success("Default pacing and page references saved to database.")
                    finally:
                        conn.close()

    # Generate Scheme Button
    if st.button("Generate Scheme of Work", type="primary", use_container_width=True, key="btn_generate_scheme"):
        if not selected_units_for_generation:
            st.warning("No syllabus units selected. Please sync the curriculum bank or select at least one unit.")
        else:
            primary_short_book = approved_refs.split(";")[0].strip()
            scheme_df = build_scheme_dataframe(
                units=selected_units_for_generation,
                curriculum=selected_curriculum,
                grade_level=selected_grade,
                subject=selected_subject,
                term_start_date=term_start_date,
                total_weeks=int(total_weeks),
                lessons_per_week=int(lessons_per_week),
                double_pairs=cleaned_double_pairs,
                primary_book=primary_short_book,
                opener_wk=int(opener_week),
                midterm_exam_wk=int(midterm_exam_week),
                midterm_break_wk=int(midterm_break_week),
                endterm_exam_wk=int(endterm_exam_week),
            )
            st.session_state["scheme_df"] = scheme_df
            st.session_state.pop("active_saved_scheme_id", None)
            st.session_state["active_saved_scheme_title"] = f"{selected_grade} {selected_subject} — {selected_term} 2026"
            st.success(f"Generated {len(scheme_df)} sequential scheme rows across {total_weeks} weeks.")

    # Active Scheme Editor, Inline Merge/Split, Cloud Save & Printable Downloads
    if "scheme_df" in st.session_state and not st.session_state["scheme_df"].empty:
        current_df = st.session_state["scheme_df"]

        # Inline Quick-Merge / Split Toolbar
        teaching_weeks = [wk_val for wk_val, grp in current_df.groupby("Wk", sort=False) if len(grp) > 1]
        if teaching_weeks:
            with st.expander("Quick-Merge or Split Double Lessons in a Specific Week", expanded=False):
                c_wk, c_merge, c_split = st.columns([1.4, 1.3, 1.3])
                with c_wk:
                    chosen_wk = st.selectbox(
                        "Select Teaching Week",
                        options=teaching_weeks,
                        format_func=lambda w: w.replace("\n", " "),
                        key="inline_wk_selector",
                    )
                wk_rows = current_df[current_df["Wk"] == chosen_wk].to_dict("records")
                mergeable_pairs, splittable_doubles = [], []
                for idx, r in enumerate(wk_rows):
                    bounds = _parse_lsn_bounds(r["Lsn"])
                    if not bounds:
                        continue
                    s_lsn, e_lsn = bounds
                    if e_lsn > s_lsn:
                        splittable_doubles.append((s_lsn, e_lsn))
                    elif idx + 1 < len(wk_rows) and _parse_lsn_bounds(wk_rows[idx + 1]["Lsn"]) == (s_lsn + 1, s_lsn + 1):
                        mergeable_pairs.append(s_lsn)

                with c_merge:
                    if mergeable_pairs:
                        pair_to_merge = st.selectbox(
                            "Consecutive Singles to Merge",
                            options=mergeable_pairs,
                            format_func=lambda s: f"Merge Lsn {s} & {s + 1} → {s} - {s + 1}",
                            key=f"merge_sel_{chosen_wk}",
                        )
                        if st.button("Merge Into Double Lesson", use_container_width=True, key=f"btn_merge_{chosen_wk}"):
                            st.session_state["scheme_df"] = merge_consecutive_lessons_in_week(current_df, chosen_wk, pair_to_merge)
                            st.rerun()
                    else:
                        st.caption("No consecutive singles available to merge.")

                with c_split:
                    if splittable_doubles:
                        dbl_to_split = st.selectbox(
                            "Double Lesson to Split",
                            options=splittable_doubles,
                            format_func=lambda b: f"Split Lsn {b[0]} - {b[1]} → {b[0]} & {b[1]}",
                            key=f"split_sel_{chosen_wk}",
                        )
                        if st.button("Split Into Single Lessons", use_container_width=True, key=f"btn_split_{chosen_wk}"):
                            st.session_state["scheme_df"] = split_double_lesson_in_week(current_df, chosen_wk, dbl_to_split[0], dbl_to_split[1])
                            st.rerun()
                    else:
                        st.caption("No double lessons available to split.")

        edited_df = st.data_editor(
            st.session_state["scheme_df"],
            use_container_width=True,
            num_rows="dynamic",
            key="main_scheme_data_editor",
        )
        st.session_state["scheme_df"] = edited_df

        # Cloud Save Bar
        active_saved_id = st.session_state.get("active_saved_scheme_id")
        default_title = st.session_state.get(
            "active_saved_scheme_title",
            f"{selected_grade} {selected_subject} — {selected_term} 2026",
        )
        s1, s2, s3 = st.columns([2.2, 1.1, 1.1])
        with s1:
            scheme_title_input = st.text_input("Scheme Title", value=default_title, key="save_scheme_title_input")
        with s2:
            st.write("")
            st.write("")
            if st.button("Save as New Copy", type="primary", use_container_width=True, key="btn_save_new_scheme"):
                saved_id = save_or_update_teacher_scheme(
                    owner_username=current_user,
                    scheme_title=scheme_title_input or default_title,
                    curriculum=selected_curriculum,
                    grade_level=selected_grade,
                    subject=selected_subject,
                    term=selected_term,
                    academic_year="2026",
                    lessons_per_week=int(lessons_per_week),
                    reference_materials=approved_refs,
                    scheme_df=edited_df,
                    existing_scheme_id=None,
                )
                st.session_state["active_saved_scheme_id"] = saved_id
                st.session_state["active_saved_scheme_title"] = scheme_title_input
                st.success(f"Saved '{scheme_title_input}' to your scheme library.")
        with s3:
            st.write("")
            st.write("")
            if st.button("Update Existing", disabled=active_saved_id is None, use_container_width=True, key="btn_update_existing"):
                save_or_update_teacher_scheme(
                    owner_username=current_user,
                    scheme_title=scheme_title_input or default_title,
                    curriculum=selected_curriculum,
                    grade_level=selected_grade,
                    subject=selected_subject,
                    term=selected_term,
                    academic_year="2026",
                    lessons_per_week=int(lessons_per_week),
                    reference_materials=approved_refs,
                    scheme_df=edited_df,
                    existing_scheme_id=active_saved_id,
                )
                st.session_state["active_saved_scheme_title"] = scheme_title_input
                st.success(f"Updated '{scheme_title_input}'.")

        # Printable PDF & Word Download Buttons
        term_end_date = term_start_date + timedelta(days=int(total_weeks) * 7 - 3)
        term_dates_label = f"{term_start_date.strftime('%d %b %Y')} – {term_end_date.strftime('%d %b %Y')}"
        teacher_name_val = st.session_state.get("teacher_full_name", "Teacher")
        teacher_tsc_val = st.session_state.get("teacher_tsc", "")
        teacher_school_val = st.session_state.get("teacher_school", "")
        scheme_records = edited_df.to_dict("records")

        pdf_bytes = build_bw_scheme_pdf(
            rows=scheme_records,
            curriculum=selected_curriculum,
            grade_level=selected_grade or "",
            subject=selected_subject or "",
            term=selected_term,
            term_dates_label=term_dates_label,
            teacher_name=teacher_name_val,
            tsc_number=teacher_tsc_val,
            school_name=teacher_school_val,
            lessons_per_week=int(lessons_per_week),
            reference_materials=approved_refs,
        )
        docx_bytes = build_scheme_docx(
            rows=scheme_records,
            curriculum=selected_curriculum,
            grade_level=selected_grade or "",
            subject=selected_subject or "",
            term=selected_term,
            term_dates_label=term_dates_label,
            teacher_name=teacher_name_val,
            tsc_number=teacher_tsc_val,
            school_name=teacher_school_val,
            lessons_per_week=int(lessons_per_week),
            reference_materials=approved_refs,
        )

        safe_fname = re.sub(r"[^A-Za-z0-9_-]+", "_", f"{selected_grade}_{selected_subject}_{selected_term}_2026")
        dl1, dl2 = st.columns(2)
        with dl1:
            st.download_button(
                "Download Official Printable PDF",
                data=pdf_bytes,
                file_name=f"{safe_fname}.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True,
            )
        with dl2:
            st.download_button(
                "Download Editable Word (.docx)",
                data=docx_bytes,
                file_name=f"{safe_fname}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
            )

# =============================================================================
# 11. SUPERADMIN CONTROL CENTER
# =============================================================================
def fetch_all_portal_teachers() -> list[dict]:
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT u.id, u.username, u.full_name, u.tsc_number, u.school_name,
                       u.phone_number, u.is_active, u.created_at,
                       COUNT(s.id) AS saved_schemes_count
                FROM portal_users u
                LEFT JOIN saved_schemes s ON LOWER(s.owner_username) = LOWER(u.username)
                WHERE LOWER(u.role) = 'teacher'
                GROUP BY u.id, u.username, u.full_name, u.tsc_number,
                         u.school_name, u.phone_number, u.is_active, u.created_at
                ORDER BY u.created_at DESC, u.id DESC
            """)
            cols = [d[0] for d in cur.description]
            return [dict(zip(cols, r)) for r in cur.fetchall()]
    finally:
        conn.close()

def render_superadmin_control_center():
    st.markdown("### Superadmin Control Center")

    sa_tab1, sa_tab2, sa_tab3 = st.tabs([
        "Curriculum Sync & Reset",
        "Bulk Import (CSV / JSON)",
        "Registered Teachers Manager",
    ])

    # Tab 1: Full PP1–Form 4 Sync & Single-Subject Reset
    with sa_tab1:
        st.subheader("National Curriculum Bank Sync (PP1 – Form 4 / Grade 10)")
        c1, c2 = st.columns([2, 1])
        clean_legacy = c1.checkbox("Clean legacy repeated-topic rows before syncing", value=True, key="clean_legacy_chk")
        if c2.button("Sync All PP1–Form 4 Syllabi", type="primary", use_container_width=True, key="btn_full_sync"):
            conn = get_db_connection()
            inserted, updated = 0, 0
            total = len(ALL_CURRICULA_SEED)
            prog = st.progress(0, text="Syncing national curriculum bank...")
            try:
                with conn.cursor() as cur:
                    if clean_legacy:
                        cur.execute("""
                            DELETE FROM cbe_curriculum_bank
                            WHERE curriculum = '8-4-4' AND grade_level = 'Form 4'
                              AND subject = 'Mathematics' AND term = 'Term 1'
                              AND page_ref IN ('pp. 1-28', 'pp. 1–28', 'pp. 29-60', 'pp. 29–60', 'pp. 61-84', 'pp. 61–84', 'pp. 113-138', 'pp. 113–138');
                        """)
                    for idx, row in enumerate(ALL_CURRICULA_SEED, start=1):
                        c_sys, g_lvl, subj, trm, seq_o, top, sub_t, lsns, pg = row
                        if g_lvl == "Grade PP1":
                            g_lvl = "PP1"
                        cur.execute(
                            """
                            SELECT id FROM cbe_curriculum_bank
                            WHERE curriculum = %s AND grade_level = %s AND subject = %s
                              AND term = %s AND topic = %s AND sub_topic = %s
                            """,
                            (c_sys, g_lvl, subj, trm, top, sub_t),
                        )
                        ex = cur.fetchone()
                        if ex:
                            cur.execute(
                                "UPDATE cbe_curriculum_bank SET seq_order=%s, lessons_needed=%s, page_ref=%s WHERE id=%s",
                                (int(seq_o), int(lsns), pg, ex[0]),
                            )
                            updated += 1
                        else:
                            cur.execute(
                                """
                                INSERT INTO cbe_curriculum_bank
                                (curriculum, grade_level, subject, term, seq_order, topic, sub_topic, lessons_needed, page_ref)
                                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                                """,
                                (c_sys, g_lvl, subj, trm, int(seq_o), top, sub_t, int(lsns), pg),
                            )
                            inserted += 1
                        if idx % 25 == 0 or idx == total:
                            prog.progress(idx / total, text=f"Syncing ({idx}/{total})...")
                conn.commit()
                st.cache_data.clear()
                prog.empty()
                st.success(f"Sync complete: {inserted} added, {updated} updated.")
            except Exception as exc:
                conn.rollback()
                prog.empty()
                st.error(f"Sync failed: {exc}")
            finally:
                conn.close()

        st.divider()
        st.subheader("Reset & Re-Seed Single Subject")
        norm_seed = [
            ("PP1" if r[1] == "Grade PP1" else r[1], r[0], r[2], r[3], r[4], r[5], r[6], r[7], r[8])
            for r in ALL_CURRICULA_SEED
        ]
        rc1, rc2, rc3, rc4 = st.columns([1.1, 1.2, 1.5, 1.1])
        reset_curr = rc1.selectbox("Curriculum", sorted({r[1] for r in norm_seed}), key="reset_curr")
        reset_grade = rc2.selectbox(
            "Grade / Form",
            sorted({r[0] for r in norm_seed if r[1] == reset_curr}, key=lambda g: (GRADE_SORT_ORDER.get(g, 99), g)),
            key="reset_grade",
        )
        reset_subj = rc3.selectbox(
            "Subject",
            sorted({r[2] for r in norm_seed if r[1] == reset_curr and r[0] == reset_grade}),
            key="reset_subj",
        )
        reset_scope = rc4.selectbox("Term Scope", ["All Terms (1–3)", "Term 1", "Term 2", "Term 3"], key="reset_scope")

        target_units = [
            r for r in norm_seed
            if r[1] == reset_curr and r[0] == reset_grade and r[2] == reset_subj
            and (reset_scope == "All Terms (1–3)" or r[3] == reset_scope)
        ]
        confirm_wipe = st.checkbox(f"Confirm wipe & rebuild for {reset_grade} {reset_subj} ({reset_scope})", key="chk_wipe")
        if st.button("Reset & Re-Seed Selected Subject", disabled=not confirm_wipe or not target_units, use_container_width=True):
            conn = get_db_connection()
            try:
                with conn.cursor() as cur:
                    if reset_scope == "All Terms (1–3)":
                        cur.execute("DELETE FROM cbe_curriculum_bank WHERE curriculum=%s AND grade_level=%s AND subject=%s", (reset_curr, reset_grade, reset_subj))
                    else:
                        cur.execute("DELETE FROM cbe_curriculum_bank WHERE curriculum=%s AND grade_level=%s AND subject=%s AND term=%s", (reset_curr, reset_grade, reset_subj, reset_scope))
                    for g_lvl, c_sys, subj, trm, seq_o, top, sub_t, lsns, pg in target_units:
                        cur.execute(
                            """
                            INSERT INTO cbe_curriculum_bank
                            (curriculum, grade_level, subject, term, seq_order, topic, sub_topic, lessons_needed, page_ref)
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                            """,
                            (c_sys, g_lvl, subj, trm, int(seq_o), top, sub_t, int(lsns), pg),
                        )
                conn.commit()
                st.cache_data.clear()
                st.success(f"Rebuilt {reset_grade} {reset_subj} ({reset_scope}) with {len(target_units)} units.")
            finally:
                conn.close()

    # Tab 2: CSV / JSON Bulk Import
    with sa_tab2:
        st.subheader("Bulk Import Granular Syllabus (CSV / JSON)")
        sample_df = pd.DataFrame([{
            "curriculum": "CBC", "grade_level": "Grade 10", "subject": "Physics", "term": "Term 1",
            "seq_order": 1, "topic": "1. Mechanics and Thermal Physics",
            "sub_topic": "Physical Quantities, SI Units & Vernier Callipers", "lessons_needed": 7, "page_ref": "pp. 1–24",
        }])
        st.download_button("Download CSV Template", data=sample_df.to_csv(index=False).encode("utf-8"), file_name="easygo_syllabus_template.csv", mime="text/csv")
        up_file = st.file_uploader("Upload .csv or .json", type=["csv", "json"], key="bulk_up")
        if up_file is not None:
            imp_df = pd.read_csv(up_file) if up_file.name.lower().endswith(".csv") else pd.DataFrame(json.load(io.TextIOWrapper(up_file, encoding="utf-8")))
            st.dataframe(imp_df, use_container_width=True)
            if st.button("Import & Upsert Syllabus", type="primary"):
                conn = get_db_connection()
                ins, upd = 0, 0
                try:
                    with conn.cursor() as cur:
                        for _, r in imp_df.fillna("").iterrows():
                            cur.execute(
                                """
                                SELECT id FROM cbe_curriculum_bank
                                WHERE curriculum=%s AND grade_level=%s AND subject=%s AND term=%s AND topic=%s AND sub_topic=%s
                                """,
                                (str(r["curriculum"]).strip(), str(r["grade_level"]).strip(), str(r["subject"]).strip(), str(r["term"]).strip(), str(r["topic"]).strip(), str(r["sub_topic"]).strip()),
                            )
                            ex = cur.fetchone()
                            if ex:
                                cur.execute("UPDATE cbe_curriculum_bank SET seq_order=%s, lessons_needed=%s, page_ref=%s WHERE id=%s", (int(r["seq_order"]), int(r["lessons_needed"]), str(r["page_ref"]).strip(), ex[0]))
                                upd += 1
                            else:
                                cur.execute(
                                    """
                                    INSERT INTO cbe_curriculum_bank (curriculum, grade_level, subject, term, seq_order, topic, sub_topic, lessons_needed, page_ref)
                                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                                    """,
                                    (str(r["curriculum"]).strip(), str(r["grade_level"]).strip(), str(r["subject"]).strip(), str(r["term"]).strip(), int(r["seq_order"]), str(r["topic"]).strip(), str(r["sub_topic"]).strip(), int(r["lessons_needed"]), str(r["page_ref"]).strip()),
                                )
                                ins += 1
                    conn.commit()
                    st.cache_data.clear()
                    st.success(f"Imported {ins} new units, updated {upd} existing units.")
                finally:
                    conn.close()

    # Tab 3: Registered Teachers Manager
    with sa_tab3:
        st.subheader("Registered Teachers Manager")
        teachers = fetch_all_portal_teachers()
        m1, m2, m3 = st.columns(3)
        m1.metric("Registered Teachers", len(teachers))
        m2.metric("Active Accounts", sum(1 for t in teachers if t["is_active"]))
        m3.metric("Saved Schemes", sum(int(t["saved_schemes_count"] or 0) for t in teachers))

        if teachers:
            q = st.text_input("Search Teacher by Name, Username, TSC, School or Phone", key="sa_t_search").strip().lower()
            filt = [t for t in teachers if not q or any(q in str(t[k]).lower() for k in ("full_name", "username", "tsc_number", "school_name", "phone_number"))]
            st.dataframe(pd.DataFrame([
                {
                    "Username": t["username"], "Full Name": t["full_name"], "TSC": t["tsc_number"] or "—",
                    "School": t["school_name"] or "—", "Phone": t["phone_number"] or "—",
                    "Schemes": int(t["saved_schemes_count"] or 0),
                    "Status": "Active" if t["is_active"] else "Suspended",
                }
                for t in filt
            ]), use_container_width=True, hide_index=True)

            if filt:
                opts = {t["id"]: f"{t['full_name']} (@{t['username']})" for t in filt}
                tid = st.selectbox("Select Teacher", list(opts.keys()), format_func=lambda x: opts[x], key="sa_t_sel")
                trec = next(t for t in filt if t["id"] == tid)
                ac1, ac2 = st.columns(2)
                with ac1:
                    new_st = not trec["is_active"]
                    lbl = "Activate Account" if new_st else "Suspend Account"
                    if st.button(lbl, use_container_width=True, key=f"sa_tog_{tid}"):
                        conn = get_db_connection()
                        try:
                            with conn.cursor() as cur:
                                cur.execute("UPDATE portal_users SET is_active=%s WHERE id=%s", (new_st, tid))
                            conn.commit()
                            st.rerun()
                        finally:
                            conn.close()
                with ac2:
                    npwd = st.text_input("New Temporary Password", type="password", key=f"sa_npwd_{tid}")
                    if st.button("Reset Password", use_container_width=True, key=f"sa_rst_{tid}"):
                        if len(npwd) < 6:
                            st.error("Minimum 6 characters required.")
                        else:
                            sh, ph = hash_password(npwd)
                            conn = get_db_connection()
                            try:
                                with conn.cursor() as cur:
                                    cur.execute("UPDATE portal_users SET password_salt=%s, password_hash=%s WHERE id=%s", (sh, ph, tid))
                                conn.commit()
                                st.success("Password reset.")
                            finally:
                                conn.close()

# =============================================================================
# 12. MAIN ENTRYPOINT
# =============================================================================
def main():
    init_db()

    if not st.session_state.get("authenticated"):
        render_auth_gate()
        return

    render_sidebar_teacher_profile()

    role = st.session_state.get("user_role", "teacher").lower()
    if role == "superadmin":
        mode_tab1, mode_tab2 = st.tabs(["Teacher Scheme Workspace", "Superadmin Control Center"])
        with mode_tab1:
            render_teacher_workspace()
        with mode_tab2:
            render_superadmin_control_center()
    else:
        render_teacher_workspace()

if __name__ == "__main__":
    main()
