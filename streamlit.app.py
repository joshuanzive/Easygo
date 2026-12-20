import io
import os
import json
import hashlib
import datetime
import pandas as pd
import psycopg2
from psycopg2.extras import RealDictCursor
import streamlit as st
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
# 2. DATABASE SCHEMA INITIALIZATION (CURRICULUM BANK, SCHEMES, USERS & THEMES)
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
            <p style="margin:0.2rem 0 0 0; opacity:0.9;">CBC / CBE & 8-4-4 Curriculum Generator • Paged Reference Materials & SMS Alerts</p>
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
def build_scheme_schedule(
    bank_rows: list[dict],
    num_weeks: int = 12,
    lessons_per_week: int = 5,
    chosen_coursebook: str = "",
    curriculum: str = "CBC / CBE",
) -> pd.DataFrame:
    if not bank_rows:
        return pd.DataFrame()
    schedule = []
    total_topics = len(bank_rows)
    topic_idx = 0
    for wk in range(1, num_weeks + 1):
        if wk == num_weeks:
            if "CBC" in curriculum.upper():
                schedule.append({
                    "Week": wk,
                    "Lesson": f"1 - {lessons_per_week}",
                    "Strand / Topic": "End of Term Assessment",
                    "Sub-Strand / Sub-Topic": "Summative Portfolio & Competency Evaluation",
                    "Specific Learning Outcomes / Objectives": "By the end of the week, the learner should demonstrate mastery of termly competencies.",
                    "Key Inquiry Question(s)": "How have the term's competencies enhanced real-life problem solving?",
                    "Learning Experiences / Activities": "Learners complete written, practical, and portfolio assessments.",
                    "Core Competencies, Values & PCIs": "Self-efficacy, Integrity, Responsibility",
                    "Learning Resources": "Assessment rubrics, portfolios, exam papers",
                    "References (Book & Pages)": f"{chosen_coursebook or 'Coursebook'} — Revision & End-Term Review",
                    "Assessment": "Summative test, portfolio rubric",
                    "Reflection": "",
                })
            else:
                schedule.append({
                    "Week": wk,
                    "Lesson": f"1 - {lessons_per_week}",
                    "Strand / Topic": "End of Term Examinations",
                    "Sub-Strand / Sub-Topic": "Revision, Marking & Closing",
                    "Specific Learning Outcomes / Objectives": "By the end of the week, the learner should answer KCSE/KCPE-standard exam questions accurately.",
                    "Key Inquiry Question(s)": "What key concepts require reinforcement ahead of next term?",
                    "Learning Experiences / Activities": "Sitting end-of-term exams, supervised revision, and script review.",
                    "Core Competencies, Values & PCIs": "",
                    "Learning Resources": "Exam papers, marking schemes, past papers",
                    "References (Book & Pages)": f"{chosen_coursebook or 'Coursebook'} — End-Term Revision",
                    "Assessment": "End of Term Examination",
                    "Reflection": "",
                })
            continue
        for lsn in range(1, lessons_per_week + 1):
            item = bank_rows[topic_idx % total_topics]
            topic_idx += 1
            paged_ref = format_paged_reference(item, chosen_coursebook)
            schedule.append({
                "Week": wk,
                "Lesson": str(lsn),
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
        elements.append(Paragraph(school_title, title_style))
        elements.append(
            Paragraph(
                f"{meta['curriculum']} SCHEME OF WORK  |  {meta['grade']} — {meta['learning_area']}  |  {meta['term']} {meta['year']}",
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
                9 * mm, 10 * mm, 22 * mm, 24 * mm,
                40 * mm, 24 * mm, 36 * mm, 30 * mm,
                24 * mm, 26 * mm, 20 * mm, 12 * mm,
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
                10 * mm, 11 * mm, 28 * mm, 30 * mm,
                48 * mm, 46 * mm, 32 * mm, 34 * mm,
                23 * mm, 15 * mm,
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
        r2 = h2.add_run(
            f"{meta['curriculum']} SCHEME OF WORK  |  {meta['grade']} — {meta['learning_area']}  |  {meta['term']} {meta['year']}"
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
# 7. AUTHENTICATION HELPERS (UNIFIED TEACHER & SUPERADMIN LOGIN + SMS OTP)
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
# ==============================================================================
# 8. TEACHER WORKSPACE (PAGED REFERENCE MATERIALS & SCHEME GENERATOR)
# ==============================================================================
CBC_GRADES = [
    "PP1", "PP2",
    "Grade 1", "Grade 2", "Grade 3",
    "Grade 4", "Grade 5", "Grade 6",
    "Grade 7", "Grade 8", "Grade 9",
    "Grade 10", "Grade 11", "Grade 12",
]
EIGHT_FOUR_FOUR_GRADES = [f"Standard {i}" for i in range(1, 9)] + ["Form 4"]
def render_teacher_workspace(conn, user: dict):
    st.subheader("📋 Teacher Workspace — Scheme of Work Generator")
    # Step 1: Curriculum, Class & Subject Selection
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        curriculum = st.selectbox("Curriculum", ["CBC / CBE", "8-4-4"], key="tw_curr")
    with col2:
        grades = CBC_GRADES if curriculum == "CBC / CBE" else EIGHT_FOUR_FOUR_GRADES
        grade = st.selectbox("Grade / Class", grades, key="tw_grade")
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
        learning_area = st.selectbox("Subject / Learning Area", subjects, key="tw_subj")
    with col4:
        term = st.selectbox("Term", ["Term 1", "Term 2", "Term 3"], key="tw_term")
    # Step 2: School, Teacher & Timetable Details
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        school_name = st.text_input("School Name", value=user.get("school_name", ""), key="tw_school")
    with c2:
        teacher_name = st.text_input("Teacher Name", value=user.get("full_name", ""), key="tw_teacher")
    with c3:
        year = st.text_input("Academic Year", value=str(datetime.date.today().year), key="tw_year")
    with c4:
        lessons_per_week = st.number_input("Lessons / Week", min_value=1, max_value=12, value=5, key="tw_lpw")
    num_weeks = st.slider("Number of Weeks in Term", min_value=8, max_value=14, value=12, key="tw_weeks")
    bank_rows = fetch_curriculum_rows(conn, curriculum, grade, learning_area)
    if not bank_rows:
        st.info("No curriculum entries found for this selection.")
        return
    # Step 3: Paged Reference Materials Selector & Preview
    sample = bank_rows[0]
    available_books = [
        b for b in [sample.get("coursebook_1"), sample.get("coursebook_2"), sample.get("coursebook_3")] if b
    ]
    with st.expander("📚 Approved Reference Materials & Textbook Page Index", expanded=True):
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
                for r in bank_rows
            ])
            st.dataframe(ref_preview, use_container_width=True, height=170, hide_index=True)
    # Step 4: Generate & Edit Scheme Table
    if st.button("⚡ Generate Scheme of Work", use_container_width=True, key="btn_gen_scheme"):
        df_gen = build_scheme_schedule(
            bank_rows=bank_rows,
            num_weeks=int(num_weeks),
            lessons_per_week=int(lessons_per_week),
            chosen_coursebook=chosen_book,
            curriculum=curriculum,
        )
        st.session_state["active_scheme_df"] = df_gen
        st.session_state["active_scheme_meta"] = {
            "curriculum": curriculum,
            "grade": grade,
            "learning_area": learning_area,
            "term": term,
            "year": year,
            "school_name": school_name,
            "teacher_name": teacher_name,
            "lessons_per_week": int(lessons_per_week),
            "reference_books": [chosen_book] + [b for b in available_books if b != chosen_book],
        }
    if "active_scheme_df" in st.session_state and not st.session_state["active_scheme_df"].empty:
        st.markdown("### ✏️ Review & Customize Scheme (Edit Any Cell or Page Number Below)")
        edited_df = st.data_editor(
            st.session_state["active_scheme_df"],
            use_container_width=True,
            num_rows="dynamic",
            height=420,
            key="scheme_data_editor",
        )
        st.session_state["active_scheme_df"] = edited_df
        meta = st.session_state["active_scheme_meta"]
        ref_books = meta.get("reference_books", available_books)
        # Step 5: Save to Database (+ SMS Notification) & Export Black-and-White PDF / Word
        ex1, ex2, ex3 = st.columns(3)
        with ex1:
            if st.button("💾 Save Scheme to Portal", use_container_width=True, key="btn_save_scheme"):
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO saved_schemes (
                            teacher_username, teacher_name, school_name, curriculum,
                            grade, learning_area, term, year, lessons_per_week, scheme_rows
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb);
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
    # Saved Schemes History
    with st.expander("🗂️ My Saved Schemes", expanded=False):
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id, curriculum, grade, learning_area, term, year, school_name, created_at
                FROM saved_schemes
                WHERE teacher_username = %s
                ORDER BY created_at DESC LIMIT 25;
                """,
                (user["username"],),
            )
            saved_list = cur.fetchall()
        if saved_list:
            st.dataframe(pd.DataFrame(saved_list), use_container_width=True, hide_index=True)
        else:
            st.caption("No saved schemes yet.")
# ==============================================================================
# 9. SUPERADMIN CONTROL CENTER (SEEDER, PAGE EDITOR, USERS & BULK SMS)
# ==============================================================================
def render_superadmin_center(conn):
    st.subheader("🛡️ Superadmin Control Center")
    tab1, tab2, tab3, tab4 = st.tabs([
        "🌱 Seed & Sync Syllabus Bank",
        "📖 Edit Textbook Page Numbers",
        "👥 Portal Users & Saved Schemes",
        "📲 Africa's Talking Bulk SMS",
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
                "SELECT username, full_name, role, school_name, phone_number, created_at FROM portal_users ORDER BY created_at DESC;"
            )
            users_rows = cur.fetchall()
        st.markdown("**Registered Teachers**")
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
# ==============================================================================
# 10. MAIN ENTRYPOINT (UNIFIED LOGIN + SMS OTP + ONE-CLICK WORKSPACE SWITCHER)
# ==============================================================================
def main():
    conn = get_active_conn()
    init_database(conn)
    user = st.session_state.get("auth_user")
    render_app_theme_picker(conn, user["username"] if user else "guest")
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
                        st.session_state["active_view"] = (
                            "Superadmin Control Center" if auth["role"] == "superadmin" else "Teacher Workspace"
                        )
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
    # Sidebar Navigation & One-Click Workspace Switcher
    st.sidebar.markdown(f"**Signed in as:** {user['full_name']}")
    st.sidebar.caption(f"Role: `{user['role'].upper()}`")

    if user["role"] == "superadmin":
        current_view = st.session_state.get("active_view", "Superadmin Control Center")
        target_view = (
            "Teacher Workspace"
            if current_view == "Superadmin Control Center"
            else "Superadmin Control Center"
        )
        if st.sidebar.button(f"🔄 Switch to {target_view}", use_container_width=True, key="btn_switch_ws"):
            st.session_state["active_view"] = target_view
            st.rerun()
    else:
        st.session_state["active_view"] = "Teacher Workspace"
    if st.sidebar.button("🚪 Sign Out", use_container_width=True, key="btn_sign_out"):
        for k in ["auth_user", "active_view", "active_scheme_df", "active_scheme_meta", "_loaded_theme_user"]:
            st.session_state.pop(k, None)
        st.rerun()
    if st.session_state.get("active_view") == "Superadmin Control Center" and user["role"] == "superadmin":
        render_superadmin_center(conn)
    else:
        render_teacher_workspace(conn, user)
if __name__ == "__main__":
    main()
