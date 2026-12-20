import io
import os
import json
import hashlib
import datetime
import pandas as pd
import psycopg2
from psycopg2.extras import RealDictCursor
import streamlit as st
import streamlit.components.v1 as components

try:
    from docx import Document
    from docx.shared import Inches, Pt
    from docx.enum.section import WD_ORIENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    HAS_DOCX = True
except ModuleNotFoundError:
    HAS_DOCX = False

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    HAS_REPORTLAB = True
except ModuleNotFoundError:
    HAS_REPORTLAB = False

try:
    from sms_service import (
        ensure_sms_tables,
        normalize_kenyan_phone,
        send_africastalking_sms,
        request_password_reset_otp,
        verify_otp_and_reset_password,
    )
except ModuleNotFoundError:
    def ensure_sms_tables(conn):
        pass
    def normalize_kenyan_phone(p: str) -> str:
        return (p or "").strip()
    def send_africastalking_sms(p: str, m: str) -> tuple[bool, str]:
        return False, "sms_service.py not found in repository."
    def request_password_reset_otp(conn, u: str) -> tuple[bool, str]:
        return False, "sms_service.py not found in repository."
    def verify_otp_and_reset_password(conn, u: str, o: str, n: str, h) -> tuple[bool, str]:
        return False, "sms_service.py not found in repository."

# ==============================================================================
# 1. PAGE CONFIG & SECRET / DATABASE CONNECTION HELPERS
# ==============================================================================
st.set_page_config(
    page_title="EasyGo | Kenya Schemes of Work Portal",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

def get_secret(key: str, default: str = "") -> str:
    val = os.getenv(key)
    if val:
        return val.strip()
    try:
        if key in st.secrets:
            return str(st.secrets[key]).strip()
    except Exception:
        pass
    return default

@st.cache_resource
def get_db_connection():
    db_url = get_secret("DATABASE_URL")
    if not db_url:
        st.error("DATABASE_URL is not configured in Railway environment variables or st.secrets.")
        st.stop()
    conn = psycopg2.connect(db_url, sslmode="require")
    conn.autocommit = False
    return conn

def get_active_conn():
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT 1;")
    except Exception:
        st.cache_resource.clear()
        conn = get_db_connection()
    return conn

# ==============================================================================
# 2. DATABASE SCHEMA INITIALIZATION & PUSH NOTIFICATIONS
# ==============================================================================
def init_database(conn):
    with conn.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS cbe_curriculum_bank (
                id SERIAL PRIMARY KEY,
                curriculum VARCHAR(40) NOT NULL,
                grade VARCHAR(40) NOT NULL,
                learning_area VARCHAR(120) NOT NULL,
                strand TEXT NOT NULL,
                sub_strand TEXT NOT NULL,
                learning_outcomes TEXT,
                key_inquiry_q TEXT,
                learning_experiences TEXT,
                core_comp_values_pcis TEXT,
                learning_resources TEXT,
                coursebook_1 TEXT,
                coursebook_2 TEXT,
                coursebook_3 TEXT,
                reference_pages TEXT,
                assessment_methods TEXT,
                UNIQUE (curriculum, grade, learning_area, strand, sub_strand)
            );
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS saved_schemes (
                id SERIAL PRIMARY KEY,
                teacher_username VARCHAR(120) NOT NULL,
                teacher_name VARCHAR(160),
                school_name VARCHAR(200),
                curriculum VARCHAR(40) NOT NULL,
                grade VARCHAR(40) NOT NULL,
                learning_area VARCHAR(120) NOT NULL,
                term VARCHAR(40) NOT NULL,
                year VARCHAR(16) NOT NULL,
                lessons_per_week INT DEFAULT 5,
                double_lessons VARCHAR(40) DEFAULT '',
                scheme_rows JSONB NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS portal_users (
                username VARCHAR(120) PRIMARY KEY,
                full_name VARCHAR(160) NOT NULL,
                role VARCHAR(40) NOT NULL DEFAULT 'teacher',
                school_name VARCHAR(200) DEFAULT '',
                phone_number VARCHAR(20) DEFAULT '',
                password_hash VARCHAR(256) NOT NULL,
                wallet_balance NUMERIC(12, 2) NOT NULL DEFAULT 0.00,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        cur.execute(
            """
            ALTER TABLE portal_users
            ADD COLUMN IF NOT EXISTS wallet_balance NUMERIC(12, 2) NOT NULL DEFAULT 0.00;
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS wallet_topups (
                id SERIAL PRIMARY KEY,
                username VARCHAR(120) NOT NULL,
                full_name VARCHAR(160),
                phone_number VARCHAR(20),
                mpesa_code VARCHAR(40) UNIQUE NOT NULL,
                amount NUMERIC(12, 2) NOT NULL,
                status VARCHAR(30) NOT NULL DEFAULT 'Pending',
                approved_by VARCHAR(120) DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS wallet_transactions (
                id SERIAL PRIMARY KEY,
                username VARCHAR(120) NOT NULL,
                tx_type VARCHAR(40) NOT NULL,
                description TEXT,
                amount NUMERIC(12, 2) NOT NULL,
                balance_after NUMERIC(12, 2) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS portal_notifications (
                id SERIAL PRIMARY KEY,
                recipient_username VARCHAR(120) NOT NULL,
                title VARCHAR(160) NOT NULL,
                message TEXT NOT NULL,
                category VARCHAR(40) DEFAULT 'info',
                is_read BOOLEAN NOT NULL DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS user_app_themes (
                username VARCHAR(120) PRIMARY KEY,
                preset VARCHAR(60) NOT NULL DEFAULT 'CBC Emerald Green',
                primary_col VARCHAR(16) NOT NULL DEFAULT '#1B5E20',
                bg_col VARCHAR(16) NOT NULL DEFAULT '#F8FAFC',
                sidebar_col VARCHAR(16) NOT NULL DEFAULT '#E8F5E9',
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
    conn.commit()
    ensure_sms_tables(conn)

def create_notification(conn, recipient_username: str, title: str, message: str, category: str = "info"):
    with conn.cursor() as cur:
        if recipient_username.upper() == "ALL":
            cur.execute("SELECT username FROM portal_users;")
            targets = [r[0] for r in cur.fetchall()]
            for uname in targets:
                cur.execute(
                    """
                    INSERT INTO portal_notifications (recipient_username, title, message, category)
                    VALUES (%s, %s, %s, %s);
                    """,
                    (uname, title, message, category),
                )
        else:
            cur.execute(
                """
                INSERT INTO portal_notifications (recipient_username, title, message, category)
                VALUES (%s, %s, %s, %s);
                """,
                (recipient_username.strip().lower(), title, message, category),
            )
    conn.commit()

def trigger_browser_push(title: str, body: str):
    safe_title = json.dumps(title)
    safe_body = json.dumps(body)
    components.html(
        f"""
        <script>
        (function() {{
            if (!("Notification" in window)) return;
            if (Notification.permission === "granted") {{
                new Notification({safe_title}, {{ body: {safe_body} }});
            }} else if (Notification.permission !== "denied") {{
                Notification.requestPermission().then(function(perm) {{
                    if (perm === "granted") {{
                        new Notification({safe_title}, {{ body: {safe_body} }});
                    }}
                }});
            }}
        }})();
        </script>
        """,
        height=0,
    )

def render_notification_bell(conn, username: str):
    uname = username.strip().lower()
    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(
            """
            SELECT id, title, message, category, is_read, created_at
            FROM portal_notifications
            WHERE recipient_username = %s
            ORDER BY created_at DESC, id DESC
            LIMIT 15;
            """,
            (uname,),
        )
        notes = cur.fetchall()

    unread = [n for n in notes if not n["is_read"]]
    shown_ids = st.session_state.setdefault("_shown_push_ids", set())
    for n in unread:
        if n["id"] not in shown_ids:
            st.toast(f"🔔 **{n['title']}**: {n['message']}")
            trigger_browser_push(n["title"], n["message"])
            shown_ids.add(n["id"])

    label = f"🔔 Notifications ({len(unread)} Unread)" if unread else "🔔 Notifications (0)"
    with st.sidebar.expander(label, expanded=bool(unread)):
        components.html(
            """
            <button onclick="Notification.requestPermission()"
                style="width:100%; padding:6px 10px; border-radius:6px; border:1px solid #888;
                       background:#ffffff; cursor:pointer; font-size:12px;">
                Enable Browser Push Alerts
            </button>
            """,
            height=38,
        )
        if not notes:
            st.caption("No notifications yet.")
            return

        if unread:
            if st.button("✅ Mark All as Read", use_container_width=True, key="btn_mark_all_read"):
                with conn.cursor() as cur:
                    cur.execute(
                        "UPDATE portal_notifications SET is_read = TRUE WHERE recipient_username = %s;",
                        (uname,),
                    )
                conn.commit()
                st.rerun()

        for n in notes[:6]:
            badge = "🆕" if not n["is_read"] else "✓"
            st.markdown(f"**{badge} {n['title']}**  \n{n['message']}  \n*{n['created_at'].strftime('%d %b %H:%M')}*")
            st.divider()

# ==============================================================================
# 3. APP-ONLY SIDEBAR COLOUR PICKER & NEON PERSISTENCE (EXPORTS REMAIN B&W)
# ==============================================================================
DEFAULT_THEME = {
    "preset": "CBC Emerald Green",
    "primary": "#1B5E20",
    "bg": "#F8FAFC",
    "sidebar": "#E8F5E9",
}

def load_user_theme(conn, username: str) -> dict:
    if not username or username == "guest":
        return DEFAULT_THEME.copy()
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT preset, primary_col, bg_col, sidebar_col
            FROM user_app_themes
            WHERE username = %s;
            """,
            (username.strip().lower(),),
        )
        row = cur.fetchone()
    if row:
        return {"preset": row[0], "primary": row[1], "bg": row[2], "sidebar": row[3]}
    return DEFAULT_THEME.copy()

def save_user_theme(conn, username: str, preset: str, primary_col: str, bg_col: str, sidebar_col: str):
    if not username or username == "guest":
        return
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO user_app_themes (username, preset, primary_col, bg_col, sidebar_col, updated_at)
            VALUES (%s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
            ON CONFLICT (username)
            DO UPDATE SET
                preset = EXCLUDED.preset,
                primary_col = EXCLUDED.primary_col,
                bg_col = EXCLUDED.bg_col,
                sidebar_col = EXCLUDED.sidebar_col,
                updated_at = CURRENT_TIMESTAMP;
            """,
            (username.strip().lower(), preset, primary_col, bg_col, sidebar_col),
        )
    conn.commit()

def render_app_theme_picker(conn, username: str):
    user_key = (username or "guest").strip().lower()
    if st.session_state.get("_loaded_theme_user") != user_key:
        st.session_state["app_theme"] = load_user_theme(conn, user_key)
        st.session_state["_loaded_theme_user"] = user_key
    saved = st.session_state.get("app_theme", DEFAULT_THEME.copy())
    presets = ["CBC Emerald Green", "8-4-4 Royal Blue", "Academic Maroon", "Custom"]
    default_idx = presets.index(saved["preset"]) if saved["preset"] in presets else 0
    with st.sidebar.expander("🎨 App Colour Theme", expanded=False):
        preset = st.selectbox("Theme Preset", presets, index=default_idx, key="ui_theme_preset")
        if preset == "CBC Emerald Green":
            primary_col, bg_col, sidebar_col = "#1B5E20", "#F8FAFC", "#E8F5E9"
        elif preset == "8-4-4 Royal Blue":
            primary_col, bg_col, sidebar_col = "#0D47A1", "#F8FAFC", "#E3F2FD"
        elif preset == "Academic Maroon":
            primary_col, bg_col, sidebar_col = "#880E4F", "#FDF2F8", "#FCE7F3"
        else:
            primary_col = st.color_picker("Accent / Button Colour", saved["primary"], key="ui_col_primary")
            bg_col = st.color_picker("Main Page Background", saved["bg"], key="ui_col_bg")
            sidebar_col = st.color_picker("Sidebar Background", saved["sidebar"], key="ui_col_sidebar")
        if user_key != "guest":
            if st.button("Save My Colour Theme", use_container_width=True, key="btn_save_theme"):
                save_user_theme(conn, user_key, preset, primary_col, bg_col, sidebar_col)
                st.session_state["app_theme"] = {
                    "preset": preset,
                    "primary": primary_col,
                    "bg": bg_col,
                    "sidebar": sidebar_col,
                }
                st.success("Theme saved to your profile.")
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-color: {bg_col};
        }}
        [data-testid="stSidebar"] {{
            background-color: {sidebar_col};
        }}
        .stButton > button, .stDownloadButton > button {{
            background-color: {primary_col};
            color: #FFFFFF;
            border: none;
            border-radius: 8px;
        }}
        .stButton > button:hover, .stDownloadButton > button:hover {{
            opacity: 0.9;
            color: #FFFFFF;
        }}
        .easygo-banner {{
            background: {primary_col};
            color: #FFFFFF;
            padding: 1rem 1.4rem;
            border-radius: 10px;
            margin-bottom: 1rem;
        }}
        </style>
        <div class="easygo-banner">
            <h2 style="margin:0; color:#FFFFFF;">EasyGo Schemes of Work Portal</h2>
            <p style="margin:0.2rem 0 0 0; opacity:0.9;">CBC / CBE & 8-4-4 Curriculum Generator • Custom Term Dates, Exams, M-Pesa Wallet & SMS Alerts</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ==============================================================================
# 4. PAGED REFERENCE MATERIALS & SCHEME ROW GENERATOR
# ==============================================================================
def fetch_curriculum_rows(conn, curriculum: str, grade: str, learning_area: str) -> list[dict]:
    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(
            """
            SELECT *
            FROM cbe_curriculum_bank
            WHERE curriculum = %s
              AND grade = %s
              AND learning_area = %s
            ORDER BY id ASC;
            """,
            (curriculum, grade, learning_area),
        )
        return [dict(r) for r in cur.fetchall()]

def format_paged_reference(row: dict, chosen_book: str = "") -> str:
    book = (chosen_book or row.get("coursebook_1") or "").strip()
    pages = (row.get("reference_pages") or "").strip()
    if book and pages:
        if book.lower() in pages.lower():
            return pages
        return f"{book} — {pages}"
    return book or pages or "Approved KICD / KNEC Coursebook"

def _format_week_label(wk: int, term_start_date: datetime.date | None) -> str:
    if not term_start_date:
        return str(wk)
    wk_start = term_start_date + datetime.timedelta(days=(wk - 1) * 7)
    wk_end = wk_start + datetime.timedelta(days=4)
    return f"{wk}\n({wk_start.strftime('%d %b')} - {wk_end.strftime('%d %b')})"

def build_scheme_schedule(
    bank_rows: list[dict],
    num_weeks: int = 12,
    lessons_per_week: int = 5,
    chosen_coursebook: str = "",
    curriculum: str = "CBC / CBE",
    double_lesson_starts: list[int] | None = None,
    midterm_week: int | None = 7,
    term_start_date: datetime.date | None = None,
    exam_schedule: dict[int, str] | None = None,
) -> pd.DataFrame:
    if not bank_rows:
        return pd.DataFrame()
    double_starts = set(double_lesson_starts or [])
    exams = exam_schedule if exam_schedule is not None else {num_weeks: "End of Term Examination"}
    schedule = []
    total_topics = len(bank_rows)
    topic_idx = 0
    is_cbc = "CBC" in curriculum.upper()

    for wk in range(1, num_weeks + 1):
        wk_label = _format_week_label(wk, term_start_date)

        # 1. Mid-Term Break Row
        if midterm_week and wk == midterm_week and wk < num_weeks:
            schedule.append({
                "Week": wk_label,
                "Lesson": f"1 - {lessons_per_week}",
                "Strand / Topic": "MID-TERM BREAK",
                "Sub-Strand / Sub-Topic": "Half-Term Holiday & Learner Rest",
                "Specific Learning Outcomes / Objectives": "Mid-term break as per customised school / Ministry of Education term dates.",
                "Key Inquiry Question(s)": "",
                "Learning Experiences / Activities": "Mid-term recess; learners rest and consolidate prior learning.",
                "Core Competencies, Values & PCIs": "",
                "Learning Resources": "",
                "References (Book & Pages)": "",
                "Assessment": "",
                "Reflection": "",
            })
            continue

        # 2. Customised Examination Week Row (Opener, Mid-Term CAT, or End-Term Exam)
        if wk in exams:
            exam_title = exams[wk]
            if is_cbc:
                schedule.append({
                    "Week": wk_label,
                    "Lesson": f"1 - {lessons_per_week}",
                    "Strand / Topic": exam_title.upper(),
                    "Sub-Strand / Sub-Topic": "Competency Assessment, Practical & Portfolio Evaluation",
                    "Specific Learning Outcomes / Objectives": f"By the end of the week, the learner should complete the {exam_title} accurately and demonstrate mastery of competencies.",
                    "Key Inquiry Question(s)": "How well can the learner apply acquired competencies in assessment tasks?",
                    "Learning Experiences / Activities": f"Administering {exam_title}, practical tasks, scoring rubrics, and learner feedback.",
                    "Core Competencies, Values & PCIs": "Self-efficacy, Integrity, Responsibility",
                    "Learning Resources": "Assessment papers, rubrics, portfolios, marking schemes",
                    "References (Book & Pages)": f"{chosen_coursebook or 'Coursebook'} — Revision & Assessment",
                    "Assessment": exam_title,
                    "Reflection": "",
                })
            else:
                schedule.append({
                    "Week": wk_label,
                    "Lesson": f"1 - {lessons_per_week}",
                    "Strand / Topic": exam_title.upper(),
                    "Sub-Strand / Sub-Topic": "Examination Administration, Marking & Revision",
                    "Specific Learning Outcomes / Objectives": f"By the end of the week, the learner should answer {exam_title} questions accurately within time.",
                    "Key Inquiry Question(s)": "Which syllabus concepts require targeted revision?",
                    "Learning Experiences / Activities": f"Sitting {exam_title}, supervised invigilation, marking, and script review.",
                    "Core Competencies, Values & PCIs": "",
                    "Learning Resources": "Question papers, marking schemes, revision papers",
                    "References (Book & Pages)": f"{chosen_coursebook or 'Coursebook'} — Revision",
                    "Assessment": exam_title,
                    "Reflection": "",
                })
            continue

        # 3. Regular Teaching Lessons
        lsn = 1
        while lsn <= lessons_per_week:
            item = bank_rows[topic_idx % total_topics]
            topic_idx += 1
            paged_ref = format_paged_reference(item, chosen_coursebook)

            if lsn in double_starts and (lsn + 1) <= lessons_per_week:
                lesson_label = f"{lsn} - {lsn + 1}"
                step = 2
            else:
                lesson_label = str(lsn)
                step = 1

            schedule.append({
                "Week": wk_label,
                "Lesson": lesson_label,
                "Strand / Topic": item.get("strand", ""),
                "Sub-Strand / Sub-Topic": item.get("sub_strand", ""),
                "Specific Learning Outcomes / Objectives": item.get("learning_outcomes", ""),
                "Key Inquiry Question(s)": item.get("key_inquiry_q", ""),
                "Learning Experiences / Activities": item.get("learning_experiences", ""),
                "Core Competencies, Values & PCIs": item.get("core_comp_values_pcis", ""),
                "Learning Resources": item.get("learning_resources", ""),
                "References (Book & Pages)": paged_ref,
                "Assessment": item.get("assessment_methods", ""),
                "Reflection": "",
            })
            lsn += step

    return pd.DataFrame(schedule)

# ==============================================================================
# 5. BLACK-AND-WHITE PDF EXPORT WITH "PAGE X OF Y" & DEPUTY PRINCIPAL SIGN-OFF
# ==============================================================================
if HAS_REPORTLAB:
    class NumberedBWCanvas(canvas.Canvas):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._saved_page_states = []
        def showPage(self):
            self._saved_page_states.append(dict(self.__dict__))
            self._startPage()
        def save(self):
            num_pages = len(self._saved_page_states)
            for state in self._saved_page_states:
                self.__dict__.update(state)
                self.draw_page_footer(num_pages)
                super().showPage()
            super().save()
        def draw_page_footer(self, page_count: int):
            width, _ = landscape(A4)
            self.setFont("Helvetica", 8)
            self.setFillColor(colors.black)
            self.drawString(12 * mm, 8 * mm, "EasyGo Kenya Schemes of Work Portal • Official Printable Copy")
            self.drawRightString(width - 12 * mm, 8 * mm, f"Page {self._pageNumber} of {page_count}")

    def generate_bw_pdf(
        df: pd.DataFrame,
        meta: dict,
        reference_books: list[str],
    ) -> bytes:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=landscape(A4),
            leftMargin=10 * mm,
            rightMargin=10 * mm,
            topMargin=10 * mm,
            bottomMargin=15 * mm,
        )
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "BWTitle",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=13,
            textColor=colors.black,
            alignment=1,
            spaceAfter=2,
        )
        sub_style = ParagraphStyle(
            "BWSub",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9.5,
            textColor=colors.black,
            alignment=1,
            spaceAfter=6,
        )
        cell_style = ParagraphStyle(
            "BWCell",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=7.2,
            leading=8.8,
            textColor=colors.black,
        )
        hdr_style = ParagraphStyle(
            "BWHdr",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.5,
            leading=9,
            textColor=colors.black,
            alignment=1,
        )
        elements = []
        school_title = (meta.get("school_name") or "KENYA SCHEME OF WORK").upper()
        term_dates_str = meta.get("term_dates_label", "")
        term_suffix = f" ({term_dates_str})" if term_dates_str else ""
        elements.append(Paragraph(school_title, title_style))
        elements.append(
            Paragraph(
                f"{meta['curriculum']} SCHEME OF WORK  |  {meta['grade']} — {meta['learning_area']}  |  {meta['term']} {meta['year']}{term_suffix}",
                sub_style,
            )
        )

        books_str = " ; ".join([b for b in reference_books if b]) or "Approved KICD / KNEC Coursebooks"
        meta_table_data = [
            [
                Paragraph(f"<b>Teacher:</b> {meta.get('teacher_name', '')}", cell_style),
                Paragraph(f"<b>Lessons / Week:</b> {meta.get('lessons_per_week', 5)}", cell_style),
                Paragraph(f"<b>Date Generated:</b> {datetime.date.today().strftime('%d %b %Y')}", cell_style),
            ],
            [
                Paragraph(f"<b>Approved Reference Materials:</b> {books_str}", cell_style),
                "",
                "",
            ],
        ]
        meta_tbl = Table(meta_table_data, colWidths=[110 * mm, 85 * mm, 82 * mm])
        meta_tbl.setStyle(
            TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                ("SPAN", (0, 1), (-1, 1)),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ])
        )
        elements.append(meta_tbl)
        elements.append(Spacer(1, 4 * mm))

        is_cbc = "CBC" in meta["curriculum"].upper()
        if is_cbc:
            headers = [
                "Wk", "Lsn", "Strand", "Sub-Strand",
                "Specific Learning Outcomes", "Key Inquiry Q(s)",
                "Learning Experiences", "Core Comp, Values & PCIs",
                "Learning Resources", "References (Pages)", "Assessment", "Refl.",
            ]
            col_widths = [
                15 * mm, 10 * mm, 21 * mm, 23 * mm,
                37 * mm, 23 * mm, 35 * mm, 29 * mm,
                23 * mm, 26 * mm, 20 * mm, 15 * mm,
            ]
            cols_map = [
                "Week", "Lesson", "Strand / Topic", "Sub-Strand / Sub-Topic",
                "Specific Learning Outcomes / Objectives", "Key Inquiry Question(s)",
                "Learning Experiences / Activities", "Core Competencies, Values & PCIs",
                "Learning Resources", "References (Book & Pages)", "Assessment", "Reflection",
            ]
        else:
            headers = [
                "Wk", "Lsn", "Topic", "Sub-Topic",
                "Specific Objectives", "Teaching / Learning Activities",
                "Teaching / Learning Aids", "References (Book & Pages)",
                "Assessment", "Remarks",
            ]
            col_widths = [
                16 * mm, 11 * mm, 27 * mm, 29 * mm,
                45 * mm, 44 * mm, 31 * mm, 34 * mm,
                23 * mm, 17 * mm,
            ]
            cols_map = [
                "Week", "Lesson", "Strand / Topic", "Sub-Strand / Sub-Topic",
                "Specific Learning Outcomes / Objectives", "Learning Experiences / Activities",
                "Learning Resources", "References (Book & Pages)",
                "Assessment", "Reflection",
            ]
        table_data = [[Paragraph(h, hdr_style) for h in headers]]
        for _, r in df.iterrows():
            row_cells = [Paragraph(str(r.get(c, "")).replace("\n", "<br/>"), cell_style) for c in cols_map]
            table_data.append(row_cells)

        main_tbl = Table(table_data, colWidths=col_widths, repeatRows=1)
        main_tbl.setStyle(
            TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                ("LINEBELOW", (0, 0), (-1, 0), 1.2, colors.black),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ("LEFTPADDING", (0, 0), (-1, -1), 2.5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 2.5),
            ])
        )
        elements.append(main_tbl)
        elements.append(Spacer(1, 6 * mm))

        sign_data = [
            [
                Paragraph("<b>Prepared By (Teacher):</b> ______________________", cell_style),
                Paragraph("<b>Signature:</b> ______________", cell_style),
                Paragraph("<b>Date:</b> ______________", cell_style),
            ],
            [
                Paragraph("<b>Checked By (H.O.D):</b> ________________________", cell_style),
                Paragraph("<b>Signature:</b> ______________", cell_style),
                Paragraph("<b>Date:</b> ______________", cell_style),
            ],
            [
                Paragraph("<b>Approved By (Deputy Principal):</b> ______________", cell_style),
                Paragraph("<b>Signature & Stamp:</b> ________", cell_style),
                Paragraph("<b>Date:</b> ______________", cell_style),
            ],
        ]
        sign_tbl = Table(sign_data, colWidths=[115 * mm, 85 * mm, 77 * mm])
        sign_tbl.setStyle(
            TableStyle([
                ("BOX", (0, 0), (-1, -1), 0.6, colors.black),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ])
        )
        elements.append(sign_tbl)
        doc.build(elements, canvasmaker=NumberedBWCanvas)
        return buffer.getvalue()
else:
    def generate_bw_pdf(
        df: pd.DataFrame,
        meta: dict,
        reference_books: list[str],
    ) -> bytes:
        return b""
# ==============================================================================
# 6. BLACK-AND-WHITE WORD (.DOCX) EXPORT WITH "PAGE X OF Y" & SIGN-OFF
# ==============================================================================
if HAS_DOCX:
    def _add_word_field(paragraph, field_text: str):
        run = paragraph.add_run()
        run.font.size = Pt(8.5)
        fldChar1 = OxmlElement("w:fldChar")
        fldChar1.set(qn("w:fldCharType"), "begin")
        instrText = OxmlElement("w:instrText")
        instrText.set(qn("xml:space"), "preserve")
        instrText.text = field_text
        fldChar2 = OxmlElement("w:fldChar")
        fldChar2.set(qn("w:fldCharType"), "separate")
        fldChar3 = OxmlElement("w:fldChar")
        fldChar3.set(qn("w:fldCharType"), "end")
        r = run._r
        r.append(fldChar1)
        r.append(instrText)
        r.append(fldChar2)
        r.append(fldChar3)

    def generate_bw_docx(
        df: pd.DataFrame,
        meta: dict,
        reference_books: list[str],
    ) -> bytes:
        doc = Document()
        section = doc.sections[0]
        section.orientation = WD_ORIENT.LANDSCAPE
        section.page_width = Inches(11.69)
        section.page_height = Inches(8.27)
        section.top_margin = Inches(0.45)
        section.bottom_margin = Inches(0.55)
        section.left_margin = Inches(0.45)
        section.right_margin = Inches(0.45)
        footer = section.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r_left = fp.add_run("EasyGo Schemes of Work Portal   |   Page ")
        r_left.font.size = Pt(8.5)
        _add_word_field(fp, "PAGE")
        r_mid = fp.add_run(" of ")
        r_mid.font.size = Pt(8.5)
        _add_word_field(fp, "NUMPAGES")
        h1 = doc.add_paragraph()
        h1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r1 = h1.add_run((meta.get("school_name") or "KENYA SCHEME OF WORK").upper())
        r1.bold = True
        r1.font.size = Pt(14)
        h2 = doc.add_paragraph()
        h2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        term_dates_str = meta.get("term_dates_label", "")
        term_suffix = f" ({term_dates_str})" if term_dates_str else ""
        r2 = h2.add_run(
            f"{meta['curriculum']} SCHEME OF WORK  |  {meta['grade']} — {meta['learning_area']}  |  {meta['term']} {meta['year']}{term_suffix}"
        )
        r2.bold = True
        r2.font.size = Pt(10.5)
        books_str = " ; ".join([b for b in reference_books if b]) or "Approved KICD / KNEC Coursebooks"
        info_p = doc.add_paragraph()
        r_info = info_p.add_run(
            f"Teacher: {meta.get('teacher_name', '')}   |   Lessons/Week: {meta.get('lessons_per_week', 5)}   |   "
            f"Approved Reference Materials: {books_str}"
        )
        r_info.font.size = Pt(9)
        is_cbc = "CBC" in meta["curriculum"].upper()
        if is_cbc:
            headers = [
                "Wk", "Lsn", "Strand", "Sub-Strand",
                "Specific Learning Outcomes", "Key Inquiry Q(s)",
                "Learning Experiences", "Core Comp, Values & PCIs",
                "Learning Resources", "References (Pages)", "Assessment", "Refl.",
            ]
            cols_map = [
                "Week", "Lesson", "Strand / Topic", "Sub-Strand / Sub-Topic",
                "Specific Learning Outcomes / Objectives", "Key Inquiry Question(s)",
                "Learning Experiences / Activities", "Core Competencies, Values & PCIs",
                "Learning Resources", "References (Book & Pages)", "Assessment", "Reflection",
            ]
        else:
            headers = [
                "Wk", "Lsn", "Topic", "Sub-Topic",
                "Specific Objectives", "Teaching / Learning Activities",
                "Teaching / Learning Aids", "References (Book & Pages)",
                "Assessment", "Remarks",
            ]
            cols_map = [
                "Week", "Lesson", "Strand / Topic", "Sub-Strand / Sub-Topic",
                "Specific Learning Outcomes / Objectives", "Learning Experiences / Activities",
                "Learning Resources", "References (Book & Pages)",
                "Assessment", "Reflection",
            ]
        tbl = doc.add_table(rows=1, cols=len(headers))
        tbl.style = "Table Grid"
        hdr_cells = tbl.rows[0].cells
        for idx, text in enumerate(headers):
            p = hdr_cells[idx].paragraphs[0]
            run = p.add_run(text)
            run.bold = True
            run.font.size = Pt(8)
        for _, r in df.iterrows():
            row_cells = tbl.add_row().cells
            for idx, col_name in enumerate(cols_map):
                p = row_cells[idx].paragraphs[0]
                run = p.add_run(str(r.get(col_name, "")))
                run.font.size = Pt(7.5)
        doc.add_paragraph()
        sign_p = doc.add_paragraph()
        r_sign = sign_p.add_run(
            "Prepared By (Teacher): ______________________   Signature: ______________   Date: ______________\n"
            "Checked By (H.O.D): ________________________   Signature: ______________   Date: ______________\n"
            "Approved By (Deputy Principal): ______________   Signature & Stamp: ________   Date: ______________"
        )
        r_sign.bold = True
        r_sign.font.size = Pt(9)
        out = io.BytesIO()
        doc.save(out)
        return out.getvalue()
else:
    def generate_bw_docx(
        df: pd.DataFrame,
        meta: dict,
        reference_books: list[str],
    ) -> bytes:
        return b""

# ==============================================================================
# 7. AUTHENTICATION & WALLET HELPERS
# ==============================================================================
def hash_password(raw: str) -> str:
    return hashlib.sha256(raw.strip().encode("utf-8")).hexdigest()

def authenticate_user(conn, username: str, password: str) -> dict | None:
    uname = username.strip().lower()
    pwd = password.strip()
    super_pwd = get_secret("SUPERADMIN_PASSWORD", "EasyGoAdmin2026")
    if uname in ("superadmin", "admin") and pwd == super_pwd:
        return {
            "username": "superadmin",
            "full_name": "System Superadmin",
            "role": "superadmin",
            "school_name": "EasyGo National Portal",
            "phone_number": "",
        }
    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(
            """
            SELECT username, full_name, role, school_name, phone_number, password_hash
            FROM portal_users
            WHERE username = %s;
            """,
            (uname,),
        )
        user = cur.fetchone()
    if user and user["password_hash"] == hash_password(pwd):
        return {
            "username": user["username"],
            "full_name": user["full_name"],
            "role": user["role"],
            "school_name": user["school_name"],
            "phone_number": user.get("phone_number", ""),
        }
    return None

def register_teacher(
    conn,
    username: str,
    full_name: str,
    school_name: str,
    phone_number: str,
    password: str,
) -> tuple[bool, str]:
    uname = username.strip().lower()
    if not uname or not full_name.strip() or len(password.strip()) < 4:
        return False, "Provide a valid username, full name, and a password of at least 4 characters."
    if uname in ("superadmin", "admin"):
        return False, "That username is reserved."
    norm_phone = normalize_kenyan_phone(phone_number) if phone_number.strip() else ""
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO portal_users (username, full_name, role, school_name, phone_number, password_hash)
                VALUES (%s, %s, 'teacher', %s, %s, %s);
                """,
                (uname, full_name.strip(), school_name.strip(), norm_phone, hash_password(password)),
            )
        conn.commit()
        if norm_phone:
            send_africastalking_sms(
                norm_phone,
                f"Welcome to EasyGo Schemes of Work Portal, {full_name.strip()}! Your username is '{uname}'."
            )
        return True, "Account created! You can now sign in."
    except psycopg2.IntegrityError:
        conn.rollback()
        return False, "Username already exists. Please choose another."

def get_wallet_balance(conn, username: str) -> float:
    with conn.cursor() as cur:
        cur.execute("SELECT wallet_balance FROM portal_users WHERE username = %s;", (username,))
        row = cur.fetchone()
    return float(row[0]) if row else 0.0

def charge_wallet_for_download(conn, username: str, fee: float, description: str) -> tuple[bool, str, float]:
    with conn.cursor() as cur:
        cur.execute(
            """
            UPDATE portal_users
            SET wallet_balance = wallet_balance - %s
            WHERE username = %s AND wallet_balance >= %s
            RETURNING wallet_balance;
            """,
            (fee, username, fee),
        )
        updated = cur.fetchone()
        if not updated:
            conn.rollback()
            bal = get_wallet_balance(conn, username)
            return False, f"Insufficient wallet balance (KES {bal:,.2f}). Top up at least KES {fee:,.2f} via Top Up Wallet.", bal

        new_bal = float(updated[0])
        cur.execute(
            """
            INSERT INTO wallet_transactions (username, tx_type, description, amount, balance_after)
            VALUES (%s, 'SCHEME_DOWNLOAD', %s, %s, %s);
            """,
            (username, description, -abs(fee), new_bal),
        )
    conn.commit()
    return True, f"KES {fee:,.2f} deducted. New wallet balance: KES {new_bal:,.2f}.", new_bal

# ==============================================================================
# 8A. DASHBOARD & WALLET TOP-UP SECTION
# ==============================================================================
CBC_GRADES = [
    "PP1", "PP2",
    "Grade 1", "Grade 2", "Grade 3",
    "Grade 4", "Grade 5", "Grade 6",
    "Grade 7", "Grade 8", "Grade 9",
    "Grade 10", "Grade 11", "Grade 12",
]
EIGHT_FOUR_FOUR_GRADES = [f"Standard {i}" for i in range(1, 9)] + ["Form 4"]

def render_topup_section(conn, user: dict):
    current_bal = get_wallet_balance(conn, user["username"])
    download_fee = float(get_secret("SCHEME_DOWNLOAD_FEE", "25"))

    mpesa_mode = get_secret("MPESA_PAYMENT_MODE", "Buy Goods Till")
    mpesa_number = get_secret("MPESA_SHORTCODE", "123456")
    mpesa_account = get_secret("MPESA_ACCOUNT_REF", user["username"].upper())
    mpesa_recipient = get_secret("MPESA_RECIPIENT_NAME", "EASYGO KENYA PORTAL")

    st.subheader(f"💳 Wallet Top-Up  |  Balance: KES {current_bal:,.2f}")
    st.caption(f"Each Scheme of Work download (PDF + Word) costs **KES {download_fee:,.0f}**.")

    tab_stk, tab_manual, tab_ledger = st.tabs([
        "📲 Instant M-Pesa Prompt (STK Push)",
        "🧾 Submit M-Pesa Code (Paybill / Till)",
        "📜 My Wallet Statement",
    ])

    with tab_stk:
        s1, s2, s3 = st.columns([2, 2, 2])
        with s1:
            stk_phone = st.text_input(
                "M-Pesa Phone Number",
                value=user.get("phone_number", ""),
                placeholder="0712345678",
                key="stk_phone_input",
            )
        with s2:
            stk_amt = st.number_input(
                "Top-Up Amount (KES)",
                min_value=25.0,
                step=25.0,
                value=100.0,
                key="stk_amt_input",
            )
        with s3:
            st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
            if st.button("📲 Send M-Pesa Prompt", use_container_width=True, key="btn_stk_push"):
                try:
                    from mpesa_service import initiate_mpesa_stk_push
                    ok, msg = initiate_mpesa_stk_push(
                        conn,
                        user["username"],
                        user["full_name"],
                        stk_phone,
                        stk_amt,
                    )
                    if ok:
                        st.success(msg)
                    else:
                        st.warning(msg)
                except ModuleNotFoundError:
                    st.info("Use the **Submit M-Pesa Code (Paybill / Till)** tab to top up via M-Pesa.")

        if st.button("🔄 Refresh Balance After Entering M-Pesa PIN", key="btn_refresh_stk_bal"):
            st.rerun()

    with tab_manual:
        if mpesa_mode.lower() == "paybill":
            instructions = (
                f"1. Open **M-Pesa** → **Lipa na M-Pesa** → **Paybill**\n"
                f"2. Business No: **`{mpesa_number}`**\n"
                f"3. Account No: **`{mpesa_account}`**\n"
                f"4. Enter Amount (**KES 100** = 4 schemes at **KES {download_fee:,.0f}** each) and PIN\n"
                f"5. Confirm recipient **{mpesa_recipient}**, then enter the **M-Pesa Transaction Code** below."
            )
        else:
            instructions = (
                f"1. Open **M-Pesa** → **Lipa na M-Pesa** → **Buy Goods and Services**\n"
                f"2. Till Number: **`{mpesa_number}`**\n"
                f"3. Enter Amount (**KES 100** = 4 schemes at **KES {download_fee:,.0f}** each) and PIN\n"
                f"4. Confirm recipient **{mpesa_recipient}**, then enter the **M-Pesa Transaction Code** below."
            )

        st.info(f"**📲 M-Pesa Payment Instructions ({mpesa_mode})**\n\n{instructions}")

        mc1, mc2, mc3 = st.columns([2, 2, 2])
        with mc1:
            t_mpesa = st.text_input("M-Pesa Transaction Code (e.g., SGH89KLM12)", key="t_topup_code")
        with mc2:
            t_amt = st.number_input("Amount Paid (KES)", min_value=25.0, step=25.0, value=100.0, key="t_topup_amt")
        with mc3:
            st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
            if st.button("📩 Submit Top-Up for Approval", use_container_width=True, key="btn_t_submit_topup"):
                if not t_mpesa.strip():
                    st.error("Enter your M-Pesa confirmation code.")
                else:
                    code_clean = t_mpesa.strip().upper()
                    try:
                        with conn.cursor() as cur:
                            cur.execute(
                                """
                                INSERT INTO wallet_topups (username, full_name, phone_number, mpesa_code, amount, status)
                                VALUES (%s, %s, %s, %s, %s, 'Pending');
                                """,
                                (
                                    user["username"],
                                    user["full_name"],
                                    user.get("phone_number", ""),
                                    code_clean,
                                    t_amt,
                                ),
                            )
                        conn.commit()
                        create_notification(
                            conn,
                            "superadmin",
                            "New Wallet Top-Up Submitted",
                            f"{user['full_name']} ({user['username']}) paid KES {t_amt:,.2f} (Ref: {code_clean}).",
                            category="wallet",
                        )
                        st.success("Top-up submitted! Superadmin has been notified and will credit your wallet shortly.")
                    except psycopg2.IntegrityError:
                        conn.rollback()
                        st.error("This M-Pesa transaction code has already been submitted.")

    with tab_ledger:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT
                    created_at AS "Date & Time",
                    tx_type AS "Type",
                    description AS "Description",
                    amount AS "Amount (KES)",
                    balance_after AS "Balance After (KES)"
                FROM wallet_transactions
                WHERE username = %s
                ORDER BY created_at DESC, id DESC
                LIMIT 50;
                """,
                (user["username"],),
            )
            ledger_rows = cur.fetchall()

        if ledger_rows:
            st.dataframe(pd.DataFrame(ledger_rows), use_container_width=True, hide_index=True)
        else:
            st.caption("No wallet transactions recorded yet.")

def render_dashboard(conn, user: dict):
    st.subheader(f"📊 Portal Dashboard — Welcome, {user['full_name']}")

    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM cbe_curriculum_bank;")
        total_bank = cur.fetchone()[0]

        cur.execute("SELECT COUNT(DISTINCT learning_area) FROM cbe_curriculum_bank;")
        total_subjects = cur.fetchone()[0]

        if user["role"] == "superadmin":
            cur.execute("SELECT COUNT(*) FROM portal_users;")
            total_users = cur.fetchone()[0]

            cur.execute("SELECT COUNT(*) FROM saved_schemes;")
            total_schemes = cur.fetchone()[0]
        else:
            cur.execute(
                "SELECT COUNT(*) FROM saved_schemes WHERE teacher_username = %s;",
                (user["username"],),
            )
            total_schemes = cur.fetchone()[0]
            total_users = None

    if user["role"] == "superadmin":
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Registered Teachers", total_users)
        c2.metric("Total Saved Schemes", total_schemes)
        c3.metric("Syllabus Bank Topics", total_bank)
        c4.metric("Seeded Subjects", total_subjects)
    else:
        bal = get_wallet_balance(conn, user["username"])
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Wallet Balance (KES)", f"{bal:,.2f}")
        c2.metric("My Saved Schemes", total_schemes)
        c3.metric("Available Syllabus Topics", total_bank)
        c4.metric("Available Subjects", total_subjects)

    st.divider()

    # Quick-Start Card: Teacher Make Scheme of Work
    st.markdown("#### ✨ Make a New Scheme of Work")
    qc1, qc2, qc3, qc4 = st.columns([2, 2, 2, 2])
    with qc1:
        q_curr = st.selectbox("Curriculum", ["CBC / CBE", "8-4-4"], key="dash_q_curr")
    with qc2:
        q_grades = CBC_GRADES if q_curr == "CBC / CBE" else EIGHT_FOUR_FOUR_GRADES
        q_grade = st.selectbox("Grade / Class", q_grades, key="dash_q_grade")
    with qc3:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT DISTINCT learning_area FROM cbe_curriculum_bank WHERE curriculum = %s AND grade = %s ORDER BY learning_area;",
                (q_curr, q_grade),
            )
            q_subjects = [r[0] for r in cur.fetchall()]
        q_subj = st.selectbox(
            "Subject / Learning Area",
            q_subjects if q_subjects else ["No subjects seeded yet"],
            key="dash_q_subj",
        )
    with qc4:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        if st.button("🚀 Start Making Scheme", use_container_width=True, key="dash_start_make"):
            st.session_state["preset_curr"] = q_curr
            st.session_state["preset_grade"] = q_grade
            if q_subjects:
                st.session_state["preset_subj"] = q_subj
            st.session_state["nav_page"] = "Teacher Workspace"
            st.rerun()

    st.divider()

    col_left, col_right = st.columns([3, 2])

    with col_left:
        st.markdown("#### 🕒 Recent Schemes of Work")
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            if user["role"] == "superadmin":
                cur.execute(
                    """
                    SELECT id, teacher_name, school_name, curriculum, grade, learning_area, term, year, created_at
                    FROM saved_schemes
                    ORDER BY created_at DESC
                    LIMIT 10;
                    """
                )
            else:
                cur.execute(
                    """
                    SELECT id, curriculum, grade, learning_area, term, year, school_name, created_at
                    FROM saved_schemes
                    WHERE teacher_username = %s
                    ORDER BY created_at DESC
                    LIMIT 10;
                    """,
                    (user["username"],),
                )
            recent_rows = cur.fetchall()

        if recent_rows:
            st.dataframe(pd.DataFrame(recent_rows), use_container_width=True, hide_index=True)

            scheme_options = {
                f"#{r['id']} — {r['grade']} {r['learning_area']} ({r['term']} {r['year']})": r["id"]
                for r in recent_rows
            }
            selected_label = st.selectbox("Select a Saved Scheme", list(scheme_options.keys()), key="dash_load_sel")
            b1, b2 = st.columns(2)
            with b1:
                if st.button("📂 Open & Edit Scheme", use_container_width=True, key="dash_open_scheme"):
                    scheme_id = scheme_options[selected_label]
                    with conn.cursor(cursor_factory=RealDictCursor) as cur:
                        cur.execute("SELECT * FROM saved_schemes WHERE id = %s;", (scheme_id,))
                        rec = cur.fetchone()
                    if rec:
                        st.session_state["active_scheme_df"] = pd.DataFrame(rec["scheme_rows"])
                        st.session_state["active_scheme_meta"] = {
                            "curriculum": rec["curriculum"],
                            "grade": rec["grade"],
                            "learning_area": rec["learning_area"],
                            "term": rec["term"],
                            "year": rec["year"],
                            "school_name": rec["school_name"],
                            "teacher_name": rec["teacher_name"],
                            "lessons_per_week": rec["lessons_per_week"],
                            "reference_books": [],
                        }
                        st.session_state["nav_page"] = "Teacher Workspace"
                        st.rerun()
            with b2:
                if st.button("🗑️ Delete Selected Scheme", use_container_width=True, key="dash_del_scheme"):
                    scheme_id = scheme_options[selected_label]
                    with conn.cursor() as cur:
                        cur.execute("DELETE FROM saved_schemes WHERE id = %s;", (scheme_id,))
                    conn.commit()
                    st.success("Scheme deleted.")
                    st.rerun()
        else:
            st.info("No saved schemes yet. Use **Make a New Scheme of Work** above to generate your first one.")

    with col_right:
        st.markdown("#### 📚 Syllabus Coverage")
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT curriculum AS "Curriculum",
                       COUNT(DISTINCT grade) AS "Grades",
                       COUNT(DISTINCT learning_area) AS "Subjects",
                       COUNT(*) AS "Topics"
                FROM cbe_curriculum_bank
                GROUP BY curriculum
                ORDER BY curriculum;
                """
            )
            cov_rows = cur.fetchall()
        if cov_rows:
            st.dataframe(pd.DataFrame(cov_rows), use_container_width=True, hide_index=True)
        else:
            st.warning("Curriculum bank is empty. Superadmin should seed syllabus entries.")
# ==============================================================================
# 8B. TEACHER WORKSPACE (MAKE SCHEME WITH CUSTOM TERM DATES, EXAMS & WALLET FEE)
# ==============================================================================
def render_teacher_workspace(conn, user: dict):
    st.subheader("📋 Teacher Workspace — Make Scheme of Work")

    curr_options = ["CBC / CBE", "8-4-4"]
    default_curr = st.session_state.pop("preset_curr", "CBC / CBE")
    curr_idx = curr_options.index(default_curr) if default_curr in curr_options else 0

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        curriculum = st.selectbox("Curriculum", curr_options, index=curr_idx, key="tw_curr")
    with col2:
        grades = CBC_GRADES if curriculum == "CBC / CBE" else EIGHT_FOUR_FOUR_GRADES
        default_grade = st.session_state.pop("preset_grade", grades[0])
        grade_idx = grades.index(default_grade) if default_grade in grades else 0
        grade = st.selectbox("Grade / Class", grades, index=grade_idx, key="tw_grade")
    with col3:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT DISTINCT learning_area FROM cbe_curriculum_bank WHERE curriculum = %s AND grade = %s ORDER BY learning_area;",
                (curriculum, grade),
            )
            subjects = [r[0] for r in cur.fetchall()]
        if not subjects:
            st.warning("No subjects seeded yet for this grade. Ask Superadmin to run 'Seed All Syllabus Entries'.")
            return
        default_subj = st.session_state.pop("preset_subj", subjects[0])
        subj_idx = subjects.index(default_subj) if default_subj in subjects else 0
        learning_area = st.selectbox("Subject / Learning Area", subjects, index=subj_idx, key="tw_subj")
    with col4:
        term = st.selectbox("Term", ["Term 1", "Term 2", "Term 3"], key="tw_term")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        school_name = st.text_input("School Name", value=user.get("school_name", ""), key="tw_school")
    with c2:
        teacher_name = st.text_input("Teacher Name", value=user.get("full_name", ""), key="tw_teacher")
    with c3:
        year = st.text_input("Academic Year", value=str(datetime.date.today().year), key="tw_year")
    with c4:
        lessons_per_week = st.number_input("Lessons / Week", min_value=1, max_value=12, value=5, key="tw_lpw")

    # Customised Term Dates, Mid-Term Break & Double Lessons
    with st.expander("📅 Customised Term Dates, Examinations & Double Lessons", expanded=True):
        d1, d2, d3 = st.columns([2, 2, 2])
        with d1:
            use_custom_dates = st.checkbox("Include Custom Term Dates in Scheme", value=True, key="tw_use_dates")
            term_start = st.date_input(
                "Term Opening Date (Monday)",
                value=datetime.date(datetime.date.today().year, 1, 5),
                disabled=not use_custom_dates,
                key="tw_term_start",
            )
        with d2:
            num_weeks = st.slider("Total Weeks in Term", min_value=8, max_value=15, value=12, key="tw_weeks")
            if use_custom_dates:
                calc_end = term_start + datetime.timedelta(days=(int(num_weeks) * 7) - 3)
                term_end = st.date_input(
                    "Term Closing Date (Friday)",
                    value=calc_end,
                    key="tw_term_end",
                )
                term_dates_label = f"{term_start.strftime('%d %b %Y')} – {term_end.strftime('%d %b %Y')}"
            else:
                term_dates_label = ""
        with d3:
            midterm_options = ["None"] + [f"Week {w}" for w in range(3, int(num_weeks))]
            default_mt_idx = midterm_options.index("Week 7") if "Week 7" in midterm_options else 0
            midterm_choice = st.selectbox(
                "Mid-Term Break Week",
                options=midterm_options,
                index=default_mt_idx,
                key="tw_midterm_week",
            )
            midterm_week = None if midterm_choice == "None" else int(midterm_choice.replace("Week ", ""))

            pair_map = {f"{i} - {i + 1}": i for i in range(1, int(lessons_per_week))}
            selected_pairs = st.multiselect(
                "Double Lessons (e.g., 3 - 4)",
                options=list(pair_map.keys()),
                key="tw_double_pairs",
            )
            double_starts = []
            used_slots = set()
            for label in sorted(selected_pairs, key=lambda x: pair_map[x]):
                start = pair_map[label]
                if start not in used_slots and (start + 1) not in used_slots:
                    double_starts.append(start)
                    used_slots.update({start, start + 1})
            double_lessons_str = ", ".join(f"{s} - {s + 1}" for s in double_starts)

        # Customised Examination Weeks (Opener, Mid-Term CAT, End-Term)
        st.markdown("**📝 Customised Examination Weeks**")
        ex_c1, ex_c2, ex_c3 = st.columns(3)
        avail_exam_weeks = [w for w in range(1, int(num_weeks) + 1) if w != midterm_week]
        week_labels = ["None"] + [f"Week {w}" for w in avail_exam_weeks]

        with ex_c1:
            opener_choice = st.selectbox(
                "Opener / Entry Exam Week",
                options=week_labels,
                index=0,
                key="tw_opener_exam_wk",
            )
        with ex_c2:
            cat_default = "Week 6" if "Week 6" in week_labels else "None"
            cat_choice = st.selectbox(
                "Mid-Term Exam / CAT Week",
                options=week_labels,
                index=week_labels.index(cat_default),
                key="tw_cat_exam_wk",
            )
        with ex_c3:
            end_default = f"Week {num_weeks}" if f"Week {num_weeks}" in week_labels else week_labels[-1]
            end_choice = st.selectbox(
                "End-Term Examination Week",
                options=week_labels,
                index=week_labels.index(end_default),
                key="tw_end_exam_wk",
            )

        exam_schedule: dict[int, str] = {}
        if opener_choice != "None":
            exam_schedule[int(opener_choice.replace("Week ", ""))] = "Opener / Entry Examination"
        if cat_choice != "None":
            exam_schedule[int(cat_choice.replace("Week ", ""))] = "Mid-Term Examination / CAT"
        if end_choice != "None":
            exam_schedule[int(end_choice.replace("Week ", ""))] = (
                "End of Term Assessment" if "CBC" in curriculum.upper() else "End of Term Examination"
            )

    bank_rows = fetch_curriculum_rows(conn, curriculum, grade, learning_area)
    if not bank_rows:
        st.info("No curriculum entries found for this selection.")
        return

    # Strand & Sub-Strand Selector
    all_strands = list(dict.fromkeys(r["strand"] for r in bank_rows if r.get("strand")))
    with st.expander("🎯 Select Strands / Topics & Sub-Strands for This Term", expanded=True):
        sc1, sc2 = st.columns(2)
        with sc1:
            selected_strands = st.multiselect(
                "Strands / Topics to Cover",
                options=all_strands,
                default=all_strands,
                key=f"tw_strands_{curriculum}_{grade}_{learning_area}",
            )
        strand_filtered = [r for r in bank_rows if r.get("strand") in selected_strands] if selected_strands else bank_rows

        sub_label_map = {
            f"{r['strand']}  ▸  {r['sub_strand']}": r["id"]
            for r in strand_filtered
        }
        all_sub_labels = list(sub_label_map.keys())
        with sc2:
            selected_sub_labels = st.multiselect(
                "Sub-Strands / Sub-Topics to Include",
                options=all_sub_labels,
                default=all_sub_labels,
                key=f"tw_substrands_{curriculum}_{grade}_{learning_area}_{len(selected_strands)}",
            )

        selected_ids = {sub_label_map[lbl] for lbl in selected_sub_labels}
        filtered_bank_rows = [r for r in strand_filtered if r["id"] in selected_ids]

        if not filtered_bank_rows:
            st.warning("Select at least one Strand and Sub-Strand above to generate a scheme.")
            return

        st.caption(
            f"Selected **{len(selected_strands)}** Strand(s) and **{len(filtered_bank_rows)}** Sub-Strand(s) for {term}."
        )

    # Paged Reference Materials Selector & Preview
    sample = bank_rows[0]
    available_books = [
        b for b in [sample.get("coursebook_1"), sample.get("coursebook_2"), sample.get("coursebook_3")] if b
    ]
    with st.expander("📚 Approved Reference Materials & Textbook Page Index", expanded=False):
        rc1, rc2 = st.columns([2, 3])
        with rc1:
            chosen_book = st.selectbox(
                "Primary Coursebook for Scheme",
                options=available_books + ["Custom Coursebook..."],
                key="tw_book_choice",
            )
            if chosen_book == "Custom Coursebook...":
                chosen_book = st.text_input("Enter Custom Book Title", value="", key="tw_custom_book")
        with rc2:
            ref_preview = pd.DataFrame([
                {
                    "Strand / Topic": r["strand"],
                    "Sub-Strand / Sub-Topic": r["sub_strand"],
                    "Textbook Page Range": r.get("reference_pages") or "pp. 1–20",
                }
                for r in filtered_bank_rows
            ])
            st.dataframe(ref_preview, use_container_width=True, height=170, hide_index=True)

    # Generate Scheme Table
    if st.button("⚡ Generate Scheme of Work", use_container_width=True, key="btn_gen_scheme"):
        st.session_state.pop("unlocked_scheme_tag", None)
        df_gen = build_scheme_schedule(
            bank_rows=filtered_bank_rows,
            num_weeks=int(num_weeks),
            lessons_per_week=int(lessons_per_week),
            chosen_coursebook=chosen_book,
            curriculum=curriculum,
            double_lesson_starts=double_starts,
            midterm_week=midterm_week,
            term_start_date=term_start if use_custom_dates else None,
            exam_schedule=exam_schedule,
        )
        st.session_state["active_scheme_df"] = df_gen
        st.session_state["active_scheme_meta"] = {
            "curriculum": curriculum,
            "grade": grade,
            "learning_area": learning_area,
            "term": term,
            "year": year,
            "term_dates_label": term_dates_label,
            "school_name": school_name,
            "teacher_name": teacher_name,
            "lessons_per_week": int(lessons_per_week),
            "double_lessons": double_lessons_str,
            "reference_books": [chosen_book] + [b for b in available_books if b != chosen_book],
        }

    # Edit, Save & Wallet-Gated Export (KES 25)
    if "active_scheme_df" in st.session_state and not st.session_state["active_scheme_df"].empty:
        st.markdown("### ✏️ Review & Customize Scheme (Edit Any Cell, Date, Exam, or Page Number Below)")
        edited_df = st.data_editor(
            st.session_state["active_scheme_df"],
            use_container_width=True,
            num_rows="dynamic",
            height=430,
            key="scheme_data_editor",
        )
        st.session_state["active_scheme_df"] = edited_df
        meta = st.session_state["active_scheme_meta"]
        ref_books = meta.get("reference_books", available_books)

        download_fee = float(get_secret("SCHEME_DOWNLOAD_FEE", "25"))
        is_superadmin = user["role"] == "superadmin"
        scheme_session_tag = (
            f"{user['username']}_{meta['curriculum']}_{meta['grade']}_"
            f"{meta['learning_area']}_{meta['term']}_{meta['year']}_{len(edited_df)}"
        )
        is_unlocked = is_superadmin or (st.session_state.get("unlocked_scheme_tag") == scheme_session_tag)

        if not is_superadmin:
            cur_bal = get_wallet_balance(conn, user["username"])
            st.info(
                f"💳 **Wallet Balance:** KES {cur_bal:,.2f}  |  "
                f"**Export Fee:** KES {download_fee:,.2f} per scheme (unlocks both Black & White PDF and Word)."
            )

        ex1, ex2, ex3 = st.columns(3)
        with ex1:
            if st.button("💾 Save Scheme to Portal", use_container_width=True, key="btn_save_scheme"):
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO saved_schemes (
                            teacher_username, teacher_name, school_name, curriculum,
                            grade, learning_area, term, year, lessons_per_week, double_lessons, scheme_rows
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb);
                        """,
                        (
                            user["username"],
                            meta["teacher_name"],
                            meta["school_name"],
                            meta["curriculum"],
                            meta["grade"],
                            meta["learning_area"],
                            meta["term"],
                            meta["year"],
                            meta["lessons_per_week"],
                            meta.get("double_lessons", ""),
                            json.dumps(edited_df.to_dict(orient="records")),
                        ),
                    )
                conn.commit()
                st.success("Scheme saved to your account!")
                with conn.cursor() as cur:
                    cur.execute("SELECT phone_number FROM portal_users WHERE username = %s;", (user["username"],))
                    p_row = cur.fetchone()
                if p_row and p_row[0]:
                    sms_ok, sms_msg = send_africastalking_sms(
                        p_row[0],
                        f"EasyGo Portal: Your {meta['grade']} {meta['learning_area']} ({meta['term']} {meta['year']}) Scheme of Work has been saved."
                    )
                    if sms_ok:
                        st.toast(sms_msg)

        if not is_unlocked:
            with ex2:
                if st.button(
                    f"🔓 Pay KES {download_fee:,.0f} & Unlock Downloads",
                    use_container_width=True,
                    key="btn_unlock_downloads",
                ):
                    desc = f"{meta['grade']} {meta['learning_area']} ({meta['term']} {meta['year']}) Scheme Export"
                    ok, msg, _ = charge_wallet_for_download(conn, user["username"], download_fee, desc)
                    if ok:
                        st.session_state["unlocked_scheme_tag"] = scheme_session_tag
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
            with ex3:
                st.caption(f"Go to **💳 Top Up Wallet** if your balance is below KES {download_fee:,.0f}.")
        else:
            with ex2:
                if HAS_REPORTLAB:
                    pdf_bytes = generate_bw_pdf(edited_df, meta, ref_books)
                    st.download_button(
                        label="📄 Download Black & White PDF",
                        data=pdf_bytes,
                        file_name=f"Scheme_{meta['grade']}_{meta['learning_area']}_{meta['term']}.pdf".replace(" ", "_"),
                        mime="application/pdf",
                        use_container_width=True,
                    )
                else:
                    st.warning("PDF export unavailable: add `reportlab` to `requirements.txt` and redeploy.")
            with ex3:
                if HAS_DOCX:
                    docx_bytes = generate_bw_docx(edited_df, meta, ref_books)
                    st.download_button(
                        label="📝 Download Black & White Word (.docx)",
                        data=docx_bytes,
                        file_name=f"Scheme_{meta['grade']}_{meta['learning_area']}_{meta['term']}.docx".replace(" ", "_"),
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        use_container_width=True,
                    )
                else:
                    st.warning("Word export unavailable: add `python-docx` to `requirements.txt` and redeploy.")

# ==============================================================================
# 9. SUPERADMIN CONTROL CENTER (SEEDER, PAGES, USERS, SMS/PUSH & WALLET LEDGER)
# ==============================================================================
def render_superadmin_center(conn):
    st.subheader("🛡️ Superadmin Control Center")
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🌱 Seed & Sync Syllabus Bank",
        "📖 Edit Textbook Page Numbers",
        "👥 Portal Users & Balances",
        "📲 Bulk SMS & Push Alerts",
        "💰 Wallet Top-Ups & Ledger",
    ])
    with tab1:
        with conn.cursor() as cur:
            cur.execute("SELECT curriculum, COUNT(*) FROM cbe_curriculum_bank GROUP BY curriculum;")
            counts = dict(cur.fetchall())
        m1, m2, m3 = st.columns(3)
        m1.metric("CBC / CBE Entries", counts.get("CBC / CBE", 0))
        m2.metric("8-4-4 Entries", counts.get("8-4-4", 0))
        m3.metric("Total Bank Rows", sum(counts.values()))

        st.info(
            "Click below to seed or update all PP1–Grade 12 (CBC/CBE) and Standard 1–8 / Form 4 (8-4-4) "
            "topics and textbook page references into Neon PostgreSQL."
        )
        if st.button("🚀 Seed / Update All Syllabus Entries & Page Numbers", use_container_width=True):
            try:
                from syllabus_seeder import seed_all_syllabus_entries
                with st.spinner("Seeding KICD & KNEC curriculum bank with textbook page numbers..."):
                    seed_all_syllabus_entries(conn)
                st.success("All syllabus entries and textbook page numbers synced successfully!")
                st.rerun()
            except Exception as e:
                conn.rollback()
                st.error(f"Seeder error: {e}")

    with tab2:
        f1, f2 = st.columns(2)
        with f1:
            sa_curr = st.selectbox("Filter Curriculum", ["CBC / CBE", "8-4-4"], key="sa_curr")
        with f2:
            sa_grades = CBC_GRADES if sa_curr == "CBC / CBE" else EIGHT_FOUR_FOUR_GRADES
            sa_grade = st.selectbox("Filter Grade", sa_grades, key="sa_grade")
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id, learning_area, strand, sub_strand, coursebook_1, reference_pages
                FROM cbe_curriculum_bank
                WHERE curriculum = %s AND grade = %s
                ORDER BY learning_area, id;
                """,
                (sa_curr, sa_grade),
            )
            bank_edit_rows = [dict(r) for r in cur.fetchall()]
        if bank_edit_rows:
            df_bank = pd.DataFrame(bank_edit_rows)
            edited_bank = st.data_editor(
                df_bank,
                use_container_width=True,
                disabled=["id", "learning_area", "strand", "sub_strand"],
                hide_index=True,
                key="sa_bank_editor",
            )
            if st.button("💾 Save Updated Page Numbers", key="btn_sa_save_pages"):
                with conn.cursor() as cur:
                    for _, row in edited_bank.iterrows():
                        cur.execute(
                            """
                            UPDATE cbe_curriculum_bank
                            SET coursebook_1 = %s, reference_pages = %s
                            WHERE id = %s;
                            """,
                            (row["coursebook_1"], row["reference_pages"], int(row["id"])),
                        )
                conn.commit()
                st.success("Textbook page numbers updated in database!")
        else:
            st.caption("No entries found for this grade.")

    with tab3:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT username, full_name, role, school_name, phone_number, wallet_balance, created_at
                FROM portal_users
                ORDER BY created_at DESC;
                """
            )
            users_rows = cur.fetchall()
        st.markdown("**Registered Teachers & Wallet Balances**")
        st.dataframe(pd.DataFrame(users_rows) if users_rows else pd.DataFrame(), use_container_width=True, hide_index=True)

    with tab4:
        st.markdown("**Send SMS Notification via Africa's Talking**")
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT full_name, phone_number FROM portal_users WHERE phone_number <> '';")
            phone_users = cur.fetchall()
        target_mode = st.radio(
            "Recipients",
            [f"All Registered Teachers with Phone Numbers ({len(phone_users)})", "Single Custom Phone Number"],
            key="sms_target_mode",
        )
        custom_phone = ""
        if target_mode == "Single Custom Phone Number":
            custom_phone = st.text_input("Recipient Mobile Number (e.g., 0712345678)", key="sms_single_phone")
        sms_body = st.text_area(
            "SMS Message",
            value="EasyGo Portal: Term schemes of work are now updated with KICD/KNEC textbook page numbers. Log in to download.",
            max_chars=160,
            key="sms_broadcast_body",
        )
        if st.button("📤 Send SMS Now", use_container_width=True, key="btn_send_bulk_sms"):
            if not sms_body.strip():
                st.error("Enter an SMS message.")
            elif target_mode == "Single Custom Phone Number":
                ok, msg = send_africastalking_sms(custom_phone, sms_body.strip())
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)
            else:
                if not phone_users:
                    st.warning("No registered teachers have a phone number saved yet.")
                else:
                    sent, failed = 0, 0
                    for u in phone_users:
                        ok, _ = send_africastalking_sms(u["phone_number"], sms_body.strip())
                        if ok:
                            sent += 1
                        else:
                            failed += 1
                    st.success(f"SMS Broadcast complete: {sent} sent, {failed} failed.")

        st.divider()
        st.markdown("**Send In-App & Browser Push Notification to All Teachers**")
        push_title = st.text_input("Push Title", value="Term Schemes & Exam Weeks Ready", key="sa_push_title")
        push_msg = st.text_area("Push Message", value="Generate your customised Schemes of Work with term dates and exam weeks now.", key="sa_push_msg")
        if st.button("🔔 Broadcast Push Notification", use_container_width=True, key="btn_send_push_all"):
            if push_title.strip() and push_msg.strip():
                create_notification(conn, "ALL", push_title.strip(), push_msg.strip(), category="announcement")
                st.success("Push notification sent to all registered teachers!")
            else:
                st.error("Enter both a title and message.")

    with tab5:
        st.markdown("#### 💰 Teacher Wallet Top-Ups & M-Pesa Transactions")
        with conn.cursor() as cur:
            cur.execute("SELECT COALESCE(SUM(amount), 0) FROM wallet_topups WHERE status = 'Approved';")
            total_approved = float(cur.fetchone()[0])

            cur.execute("SELECT COUNT(*) FROM wallet_topups WHERE status = 'Pending';")
            pending_count = cur.fetchone()[0]

            cur.execute("SELECT COALESCE(SUM(wallet_balance), 0) FROM portal_users;")
            total_balances = float(cur.fetchone()[0])

        wm1, wm2, wm3 = st.columns(3)
        wm1.metric("Total Approved Top-Ups (KES)", f"{total_approved:,.2f}")
        wm2.metric("Pending Verifications", pending_count)
        wm3.metric("Active Teacher Balances (KES)", f"{total_balances:,.2f}")

        st.divider()

        status_filter = st.selectbox(
            "Filter Top-Ups by Status",
            ["All", "Pending", "Approved", "Rejected"],
            key="sa_topup_filter",
        )
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            if status_filter == "All":
                cur.execute(
                    """
                    SELECT id, username, full_name, phone_number, mpesa_code, amount, status, approved_by, created_at
                    FROM wallet_topups
                    ORDER BY created_at DESC;
                    """
                )
            else:
                cur.execute(
                    """
                    SELECT id, username, full_name, phone_number, mpesa_code, amount, status, approved_by, created_at
                    FROM wallet_topups
                    WHERE status = %s
                    ORDER BY created_at DESC;
                    """,
                    (status_filter,),
                )
            topup_rows = cur.fetchall()

        if topup_rows:
            st.dataframe(pd.DataFrame(topup_rows), use_container_width=True, hide_index=True)

            pending_rows = [r for r in topup_rows if r["status"] == "Pending"]
            if pending_rows:
                st.markdown("##### ✅ Approve or Reject Pending Top-Up")
                options_map = {
                    f"#{r['id']} | {r['full_name']} ({r['username']}) — KES {float(r['amount']):,.2f} | Ref: {r['mpesa_code']}": r
                    for r in pending_rows
                }
                chosen_tx_label = st.selectbox("Select Pending Top-Up", list(options_map.keys()), key="sa_tx_sel")
                tx = options_map[chosen_tx_label]

                ac1, ac2 = st.columns(2)
                with ac1:
                    if st.button("✅ Approve & Credit Wallet", use_container_width=True, key="btn_approve_topup"):
                        new_bal = float(tx["amount"])
                        with conn.cursor() as cur:
                            cur.execute(
                                """
                                UPDATE wallet_topups
                                SET status = 'Approved', approved_by = 'superadmin', updated_at = CURRENT_TIMESTAMP
                                WHERE id = %s AND status = 'Pending'
                                RETURNING id;
                                """,
                                (tx["id"],),
                            )
                            if cur.fetchone():
                                cur.execute(
                                    """
                                    UPDATE portal_users
                                    SET wallet_balance = wallet_balance + %s
                                    WHERE username = %s
                                    RETURNING wallet_balance;
                                    """,
                                    (tx["amount"], tx["username"]),
                                )
                                updated_row = cur.fetchone()
                                new_bal = float(updated_row[0]) if updated_row else float(tx["amount"])
                                cur.execute(
                                    """
                                    INSERT INTO wallet_transactions (username, tx_type, description, amount, balance_after)
                                    VALUES (%s, 'WALLET_TOPUP', %s, %s, %s);
                                    """,
                                    (
                                        tx["username"],
                                        f"M-Pesa Top-Up Approved (Ref: {tx['mpesa_code']})",
                                        abs(float(tx["amount"])),
                                        new_bal,
                                    ),
                                )
                        conn.commit()
                        create_notification(
                            conn,
                            tx["username"],
                            "Wallet Top-Up Approved",
                            f"KES {float(tx['amount']):,.2f} (Ref: {tx['mpesa_code']}) credited. New balance: KES {new_bal:,.2f}.",
                            category="wallet",
                        )
                        if tx.get("phone_number"):
                            send_africastalking_sms(
                                tx["phone_number"],
                                f"EasyGo Portal: Your wallet top-up of KES {float(tx['amount']):,.2f} (Ref: {tx['mpesa_code']}) has been approved. New balance: KES {new_bal:,.2f}."
                            )
                        st.success(f"Approved KES {float(tx['amount']):,.2f} for {tx['username']}!")
                        st.rerun()
                with ac2:
                    if st.button("❌ Reject Top-Up", use_container_width=True, key="btn_reject_topup"):
                        with conn.cursor() as cur:
                            cur.execute(
                                """
                                UPDATE wallet_topups
                                SET status = 'Rejected', approved_by = 'superadmin', updated_at = CURRENT_TIMESTAMP
                                WHERE id = %s AND status = 'Pending';
                                """,
                                (tx["id"],),
                            )
                        conn.commit()
                        st.warning(f"Rejected top-up #{tx['id']}.")
                        st.rerun()
        else:
            st.info("No wallet top-up records found for this filter.")

        with st.expander("➕ Manual Admin Wallet Credit", expanded=False):
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT username, full_name, phone_number, wallet_balance FROM portal_users ORDER BY full_name;")
                all_teachers = cur.fetchall()
            if all_teachers:
                t_map = {f"{t['full_name']} ({t['username']}) — Bal: KES {float(t['wallet_balance']):,.2f}": t for t in all_teachers}
                sel_teacher = st.selectbox("Select Teacher", list(t_map.keys()), key="sa_manual_teacher")
                m_ref = st.text_input("M-Pesa / Receipt Reference", key="sa_manual_ref")
                m_amt = st.number_input("Amount (KES)", min_value=10.0, step=25.0, value=100.0, key="sa_manual_amt")
                if st.button("💳 Credit Teacher Wallet Now", use_container_width=True, key="btn_manual_credit"):
                    if not m_ref.strip():
                        st.error("Enter a transaction/receipt reference.")
                    else:
                        t_obj = t_map[sel_teacher]
                        try:
                            with conn.cursor() as cur:
                                cur.execute(
                                    """
                                    INSERT INTO wallet_topups (username, full_name, phone_number, mpesa_code, amount, status, approved_by)
                                    VALUES (%s, %s, %s, %s, %s, 'Approved', 'superadmin');
                                    """,
                                    (t_obj["username"], t_obj["full_name"], t_obj.get("phone_number", ""), m_ref.strip().upper(), m_amt),
                                )
                                cur.execute(
                                    """
                                    UPDATE portal_users
                                    SET wallet_balance = wallet_balance + %s
                                    WHERE username = %s
                                    RETURNING wallet_balance;
                                    """,
                                    (m_amt, t_obj["username"]),
                                )
                                new_bal = float(cur.fetchone()[0])
                                cur.execute(
                                    """
                                    INSERT INTO wallet_transactions (username, tx_type, description, amount, balance_after)
                                    VALUES (%s, 'WALLET_TOPUP', %s, %s, %s);
                                    """,
                                    (
                                        t_obj["username"],
                                        f"Admin Wallet Credit (Ref: {m_ref.strip().upper()})",
                                        abs(float(m_amt)),
                                        new_bal,
                                    ),
                                )
                            conn.commit()
                            create_notification(
                                conn,
                                t_obj["username"],
                                "Wallet Credited by Admin",
                                f"KES {m_amt:,.2f} (Ref: {m_ref.strip().upper()}) added. New balance: KES {new_bal:,.2f}.",
                                category="wallet",
                            )
                            st.success(f"Credited KES {m_amt:,.2f} to {t_obj['full_name']}.")
                            st.rerun()
                        except psycopg2.IntegrityError:
                            conn.rollback()
                            st.error("That M-Pesa / Receipt Reference already exists.")

        st.divider()
        st.markdown("#### 📜 Full Wallet Statement / Transaction Ledger")
        l_col1, l_col2 = st.columns([2, 2])
        with l_col1:
            ledger_user_filter = st.text_input(
                "Filter by Teacher Username (leave blank for all)",
                value="",
                key="sa_ledger_user_filter",
            ).strip().lower()
        with l_col2:
            ledger_type_filter = st.selectbox(
                "Transaction Type",
                ["All", "WALLET_TOPUP", "SCHEME_DOWNLOAD"],
                key="sa_ledger_type_filter",
            )

        query = """
            SELECT
                wt.id AS "Tx ID",
                wt.username AS "Username",
                COALESCE(pu.full_name, wt.username) AS "Teacher Name",
                wt.tx_type AS "Type",
                wt.description AS "Description",
                wt.amount AS "Amount (KES)",
                wt.balance_after AS "Balance After (KES)",
                wt.created_at AS "Date & Time"
            FROM wallet_transactions wt
            LEFT JOIN portal_users pu ON pu.username = wt.username
            WHERE 1=1
        """
        params = []
        if ledger_user_filter:
            query += " AND wt.username = %s"
            params.append(ledger_user_filter)
        if ledger_type_filter != "All":
            query += " AND wt.tx_type = %s"
            params.append(ledger_type_filter)
        query += " ORDER BY wt.created_at DESC, wt.id DESC LIMIT 200;"

        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, tuple(params))
            all_ledger_rows = cur.fetchall()

        if all_ledger_rows:
            df_all_ledger = pd.DataFrame(all_ledger_rows)
            st.dataframe(df_all_ledger, use_container_width=True, hide_index=True)
            csv_ledger = df_all_ledger.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📥 Export Wallet Ledger (CSV)",
                data=csv_ledger,
                file_name=f"EasyGo_Wallet_Ledger_{datetime.date.today()}.csv",
                mime="text/csv",
                key="btn_export_ledger_csv",
            )
        else:
            st.info("No ledger entries match the current filter.")

# ==============================================================================
# 10. CONTACT SUPPORT & MAIN ENTRYPOINT
# ==============================================================================
def render_support_widget(conn=None, user: dict | None = None):
    support_raw = get_secret("SUPPORT_PHONE", "0704470022")
    wa_digits = "254" + support_raw[1:] if support_raw.startswith("0") else support_raw.lstrip("+")
    wa_url = f"https://wa.me{wa_digits}?text=Hello%20EasyGo%20Support%2C%20I%20need%20assistance%20with%20the%20Schemes%20of%20Work%20Portal."

    with st.sidebar.expander(f"📞 Contact Support ({support_raw})", expanded=False):
        st.markdown(
            f"""
            **EasyGo Help Desk**  
            📱 **Call / SMS:** [{support_raw}](tel:+{wa_digits})  
            💬 **WhatsApp:** [Chat on WhatsApp ({support_raw})]({wa_url})
            """
        )
        if conn is not None:
            st.divider()
            st.caption("Or send a quick support message to Superadmin:")
            s_name = user["full_name"] if user else st.text_input("Your Name", key="sup_guest_name")
            s_phone = (user.get("phone_number", "") if user else "") or st.text_input("Your Phone", key="sup_guest_phone")
            s_msg = st.text_area("How can we help?", height=80, key="sup_msg_box")
            if st.button("📩 Send to Support", use_container_width=True, key="btn_send_support"):
                if not s_msg.strip():
                    st.error("Please enter your message.")
                else:
                    sender = f"{s_name or 'Teacher'} ({s_phone or 'No phone'})"
                    create_notification(
                        conn,
                        "superadmin",
                        f"Support Request from {sender}",
                        s_msg.strip(),
                        category="support",
                    )
                    st.success(f"Message sent! Support ({support_raw}) will reach out shortly.")

def main():
    conn = get_active_conn()
    init_database(conn)
    user = st.session_state.get("auth_user")
    render_app_theme_picker(conn, user["username"] if user else "guest")
    render_support_widget(conn, user)

    if not user:
        login_tab, reg_tab, otp_tab = st.tabs([
            "🔐 Sign In (Teacher & Superadmin)",
            "📝 Register Teacher Account",
            "📲 Reset Password (SMS OTP)",
        ])
        with login_tab:
            with st.form("unified_login_form"):
                uname = st.text_input("Username (or 'superadmin')")
                pwd = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Sign In", use_container_width=True)
                if submitted:
                    auth = authenticate_user(conn, uname, pwd)
                    if auth:
                        st.session_state["auth_user"] = auth
                        st.session_state["nav_page"] = "Dashboard"
                        st.rerun()
                    else:
                        st.error("Invalid username or password.")
        with reg_tab:
            with st.form("teacher_register_form"):
                r_name = st.text_input("Full Name (e.g., Mr. Joshua Nzive)")
                r_school = st.text_input("School Name")
                r_phone = st.text_input("Mobile Number (e.g., 0712345678 for SMS OTP & Alerts)")
                r_user = st.text_input("Choose Username")
                r_pwd = st.text_input("Choose Password", type="password")
                reg_submit = st.form_submit_button("Create Teacher Account", use_container_width=True)
                if reg_submit:
                    ok, msg = register_teacher(conn, r_user, r_name, r_school, r_phone, r_pwd)
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)
        with otp_tab:
            st.caption("Receive a 6-digit verification code via Africa's Talking SMS to reset your password.")
            otp_user = st.text_input("Enter Your Username", key="otp_reset_user")
            if st.button("Send SMS OTP", key="btn_send_otp"):
                ok, msg = request_password_reset_otp(conn, otp_user)
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)
            with st.form("verify_otp_form"):
                otp_input = st.text_input("6-Digit OTP Code")
                new_pwd = st.text_input("New Password", type="password")
                if st.form_submit_button("Verify OTP & Reset Password", use_container_width=True):
                    ok, msg = verify_otp_and_reset_password(conn, otp_user, otp_input, new_pwd, hash_password)
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)
        return

    # Sidebar Navigation & Push Notification Bell
    st.sidebar.markdown(f"**Signed in as:** {user['full_name']}")
    st.sidebar.caption(f"Role: `{user['role'].upper()}`")
    render_notification_bell(conn, user["username"])

    if user["role"] == "superadmin":
        nav_options = ["Dashboard", "Teacher Workspace", "Superadmin Control Center"]
    else:
        nav_options = ["Dashboard", "Teacher Workspace", "💳 Top Up Wallet"]

    if st.session_state.get("nav_page") not in nav_options:
        st.session_state["nav_page"] = "Dashboard"

    selected_page = st.sidebar.radio(
        "Navigation",
        nav_options,
        index=nav_options.index(st.session_state["nav_page"]),
    )
    st.session_state["nav_page"] = selected_page

    if st.sidebar.button("🚪 Sign Out", use_container_width=True, key="btn_sign_out"):
        for k in [
            "auth_user",
            "nav_page",
            "active_scheme_df",
            "active_scheme_meta",
            "unlocked_scheme_tag",
            "_loaded_theme_user",
            "_shown_push_ids",
        ]:
            st.session_state.pop(k, None)
        st.rerun()

    if selected_page == "Dashboard":
        render_dashboard(conn, user)
    elif selected_page == "💳 Top Up Wallet":
        render_topup_section(conn, user)
    elif selected_page == "Superadmin Control Center" and user["role"] == "superadmin":
        render_superadmin_center(conn)
    else:
        render_teacher_workspace(conn, user)

if __name__ == "__main__":
    main()
