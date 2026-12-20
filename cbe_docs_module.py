import io
import os
import tempfile
from datetime import date, datetime
import streamlit as st
import psycopg2
from psycopg2.extras import RealDictCursor
from fpdf import FPDF
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.section import WD_ORIENT
from PIL import Image

# ==============================================================================
# 1. DATABASE CONNECTION & SCHEMA INITIALIZATION
# ==============================================================================
def get_db_conn():
    db_url = st.secrets.get("DATABASE_URL") or os.environ.get("DATABASE_URL")
    return psycopg2.connect(db_url, cursor_factory=RealDictCursor)

def init_cbe_docs_tables():
    conn = get_db_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS cbe_schemes (
                    id SERIAL PRIMARY KEY,
                    school_id INT DEFAULT 1,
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
                    key_inquiry_q TEXT,
                    learning_experiences TEXT,
                    learning_resources TEXT,
                    assessment_methods TEXT,
                    reflection TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT NOW()
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS cbe_lesson_plans (
                    id SERIAL PRIMARY KEY,
                    school_id INT DEFAULT 1,
                    facilitator_name TEXT NOT NULL,
                    grade TEXT NOT NULL,
                    learning_area TEXT NOT NULL,
                    lesson_date DATE NOT NULL,
                    lesson_time TEXT,
                    roll_boys INT DEFAULT 0,
                    roll_girls INT DEFAULT 0,
                    strand TEXT NOT NULL,
                    sub_strand TEXT NOT NULL,
                    learning_outcomes TEXT NOT NULL,
                    core_competencies TEXT,
                    values_list TEXT,
                    pcis TEXT,
                    learning_resources TEXT,
                    intro_activity TEXT,
                    dev_activity TEXT,
                    conclusion_activity TEXT,
                    extended_activity TEXT,
                    reflection TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT NOW()
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS cbe_portfolio_items (
                    id SERIAL PRIMARY KEY,
                    school_id INT DEFAULT 1,
                    owner_name TEXT NOT NULL,
                    portfolio_type TEXT NOT NULL,
                    category TEXT NOT NULL,
                    title TEXT NOT NULL,
                    evidence_date DATE NOT NULL,
                    description TEXT,
                    image_bytes BYTEA,
                    created_at TIMESTAMP DEFAULT NOW()
                );
            """)
        conn.commit()
    finally:
        conn.close()

# ==============================================================================
# 2. TEXT SANITIZER (Prevents Latin-1 Unicode crashes in FPDF)
# ==============================================================================
def clean_txt(val) -> str:
    if val is None:
        return ""
    s = str(val)
    replacements = {
        "\u2013": "-", "\u2014": "-", "\u2018": "'", "\u2019": "'",
        "\u201c": '"', "\u201d": '"', "\u2022": "*", "\u2026": "..."
    }
    for k, v in replacements.items():
        s = s.replace(k, v)
    return s.encode("latin-1", errors="replace").decode("latin-1")

# ==============================================================================
# 3. DOCUMENT BUILDERS: SCHEME OF WORK (LANDSCAPE PDF & DOCX)
# ==============================================================================
def build_scheme_pdf(rows: list, meta: dict) -> bytes:
    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 7, clean_txt(meta.get("school_name", "SCHOOL NAME").upper()), ln=True, align="C")
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 6, clean_txt(f"CBE SCHEME OF WORK - {meta['learning_area'].upper()} ({meta['grade']})"), ln=True, align="C")
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(
        0, 6,
        clean_txt(f"Facilitator: {meta['facilitator']}   |   Term: {meta['term']}   |   Year: {meta['year']}"),
        ln=True, align="C"
    )
    pdf.ln(3)

    headers = [
        "Wk", "Lsn", "Strand", "Sub-Strand", "Specific Learning Outcomes",
        "Key Inquiry Qs", "Learning Experiences", "Resources", "Assessment", "Refl."
    ]
    col_widths = (10, 10, 26, 28, 48, 32, 48, 28, 25, 22)

    pdf.set_font("Helvetica", size=7.5)
    with pdf.table(
        col_widths=col_widths,
        text_align=("C", "C", "L", "L", "L", "L", "L", "L", "L", "L"),
        line_height=4.2
    ) as table:
        hdr_row = table.row()
        pdf.set_font("Helvetica", "B", 7.5)
        for h in headers:
            hdr_row.cell(clean_txt(h))

        pdf.set_font("Helvetica", "", 7.5)
        for r in rows:
            row = table.row()
            row.cell(clean_txt(r["week"]))
            row.cell(clean_txt(r["lesson"]))
            row.cell(clean_txt(r["strand"]))
            row.cell(clean_txt(r["sub_strand"]))
            row.cell(clean_txt(r["learning_outcomes"]))
            row.cell(clean_txt(r["key_inquiry_q"]))
            row.cell(clean_txt(r["learning_experiences"]))
            row.cell(clean_txt(r["learning_resources"]))
            row.cell(clean_txt(r["assessment_methods"]))
            row.cell(clean_txt(r["reflection"]))

    return bytes(pdf.output())

def build_scheme_docx(rows: list, meta: dict) -> bytes:
    doc = Document()
    section = doc.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width, section.page_height = section.page_height, section.page_width
    section.top_margin = section.bottom_margin = Inches(0.5)
    section.left_margin = section.right_margin = Inches(0.5)

    p = doc.add_paragraph()
    p.alignment = 1
    run = p.add_run(f"{meta.get('school_name', 'SCHOOL').upper()}\nCBE SCHEME OF WORK: {meta['learning_area']} - {meta['grade']}\n")
    run.bold = True
    run.font.size = Pt(12)
    p.add_run(f"Facilitator: {meta['facilitator']}  |  Term: {meta['term']}  |  Year: {meta['year']}")

    headers = [
        "Wk", "Lsn", "Strand", "Sub-Strand", "Specific Learning Outcomes",
        "Key Inquiry Questions", "Learning Experiences", "Learning Resources", "Assessment", "Reflection"
    ]
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.style = "Table Grid"
    for i, h in enumerate(headers):
        tbl.rows[0].cells[i].text = h

    for r in rows:
        cells = tbl.add_row().cells
        vals = [
            str(r["week"]), str(r["lesson"]), r["strand"], r["sub_strand"],
            r["learning_outcomes"], r["key_inquiry_q"] or "", r["learning_experiences"] or "",
            r["learning_resources"] or "", r["assessment_methods"] or "", r["reflection"] or ""
        ]
        for i, v in enumerate(vals):
            cells[i].text = v

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()

# ==============================================================================
# 4. DOCUMENT BUILDERS: CBE LESSON PLAN (PORTRAIT PDF & DOCX)
# ==============================================================================
def build_lesson_plan_pdf(lp: dict, school_name: str) -> bytes:
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 7, clean_txt(school_name.upper()), ln=True, align="C")
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 6, "COMPETENCY-BASED EDUCATION (CBE) LESSON PLAN", ln=True, align="C")
    pdf.ln(3)

    total_roll = int(lp.get("roll_boys", 0)) + int(lp.get("roll_girls", 0))
    pdf.set_font("Helvetica", "", 9)
    with pdf.table(col_widths=(48, 47, 48, 47), line_height=5) as t:
        r1 = t.row()
        r1.cell(f"Grade: {clean_txt(lp['grade'])}")
        r1.cell(f"Learning Area: {clean_txt(lp['learning_area'])}")
        r1.cell(f"Date: {clean_txt(lp['lesson_date'])}")
        r1.cell(f"Time: {clean_txt(lp['lesson_time'])}")

        r2 = t.row()
        r2.cell(f"Boys: {lp['roll_boys']}")
        r2.cell(f"Girls: {lp['roll_girls']}")
        r2.cell(f"Total Roll: {total_roll}")
        r2.cell(f"Facilitator: {clean_txt(lp['facilitator_name'])}")

    pdf.ln(3)
    sections = [
        ("STRAND", lp["strand"]),
        ("SUB-STRAND", lp["sub_strand"]),
        ("SPECIFIC LEARNING OUTCOMES (By the end of the lesson, the learner should be able to:)", lp["learning_outcomes"]),
        ("CORE COMPETENCIES TO BE DEVELOPED", lp["core_competencies"]),
        ("VALUES", lp["values_list"]),
        ("PERTINENT & CONTEMPORARY ISSUES (PCIs)", lp["pcis"]),
        ("LEARNING RESOURCES", lp["learning_resources"]),
        ("LESSON ORGANIZATION - 1. INTRODUCTION", lp["intro_activity"]),
        ("LESSON ORGANIZATION - 2. LESSON DEVELOPMENT", lp["dev_activity"]),
        ("LESSON ORGANIZATION - 3. CONCLUSION", lp["conclusion_activity"]),
        ("EXTENDED ACTIVITY", lp["extended_activity"]),
        ("SELF-EVALUATION / REFLECTION", lp["reflection"]),
    ]
    for title, body in sections:
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_fill_color(235, 240, 245)
        pdf.cell(0, 6, clean_txt(title), border=1, ln=True, fill=True)
        pdf.set_font("Helvetica", "", 9)
        pdf.multi_cell(0, 5, clean_txt(body or " "), border=1)
        pdf.ln(1.5)

    return bytes(pdf.output())

def build_lesson_plan_docx(lp: dict, school_name: str) -> bytes:
    doc = Document()
    p = doc.add_paragraph()
    p.alignment = 1
    r = p.add_run(f"{school_name.upper()}\nCBE LESSON PLAN")
    r.bold = True
    r.font.size = Pt(13)

    total_roll = int(lp.get("roll_boys", 0)) + int(lp.get("roll_girls", 0))
    meta_tbl = doc.add_table(rows=2, cols=4)
    meta_tbl.style = "Table Grid"
    meta_tbl.rows[0].cells[0].text = f"Grade: {lp['grade']}"
    meta_tbl.rows[0].cells[1].text = f"Learning Area: {lp['learning_area']}"
    meta_tbl.rows[0].cells[2].text = f"Date: {lp['lesson_date']}"
    meta_tbl.rows[0].cells[3].text = f"Time: {lp['lesson_time']}"
    meta_tbl.rows[1].cells[0].text = f"Boys: {lp['roll_boys']}"
    meta_tbl.rows[1].cells[1].text = f"Girls: {lp['roll_girls']}"
    meta_tbl.rows[1].cells[2].text = f"Total Roll: {total_roll}"
    meta_tbl.rows[1].cells[3].text = f"Facilitator: {lp['facilitator_name']}"

    doc.add_paragraph()
    sections = [
        ("STRAND", lp["strand"]),
        ("SUB-STRAND", lp["sub_strand"]),
        ("SPECIFIC LEARNING OUTCOMES", lp["learning_outcomes"]),
        ("CORE COMPETENCIES", lp["core_competencies"]),
        ("VALUES", lp["values_list"]),
        ("PCIs", lp["pcis"]),
        ("LEARNING RESOURCES", lp["learning_resources"]),
        ("1. INTRODUCTION", lp["intro_activity"]),
        ("2. LESSON DEVELOPMENT", lp["dev_activity"]),
        ("3. CONCLUSION", lp["conclusion_activity"]),
        ("EXTENDED ACTIVITY", lp["extended_activity"]),
        ("REFLECTION", lp["reflection"]),
    ]
    body_tbl = doc.add_table(rows=len(sections), cols=2)
    body_tbl.style = "Table Grid"
    for idx, (label, val) in enumerate(sections):
        body_tbl.rows[idx].cells[0].text = label
        body_tbl.rows[idx].cells[1].text = val or ""

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()

# ==============================================================================
# 5. DOCUMENT BUILDER: TPAD / LEARNER PORTFOLIO BOOKLET (PDF)
# ==============================================================================
def compress_image_bytes(raw_bytes: bytes, max_width: int = 900) -> bytes:
    img = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
    if img.width > max_width:
        ratio = max_width / float(img.width)
        img = img.resize((max_width, int(img.height * ratio)), Image.Resampling.LANCZOS)
    out = io.BytesIO()
    img.save(out, format="JPEG", quality=78, optimize=True)
    return out.getvalue()

def build_portfolio_pdf(items: list, owner_name: str, portfolio_type: str, school_name: str) -> bytes:
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)

    # Cover Page
    pdf.add_page()
    pdf.ln(35)
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 10, clean_txt(school_name.upper()), ln=True, align="C")
    pdf.ln(8)
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, clean_txt(f"{portfolio_type.upper()} PORTFOLIO"), ln=True, align="C")
    pdf.ln(6)
    pdf.set_font("Helvetica", "", 12)
    pdf.cell(0, 8, clean_txt(f"Prepared By / For: {owner_name}"), ln=True, align="C")
    pdf.cell(0, 8, clean_txt(f"Compiled On: {date.today().strftime('%d %B %Y')}"), ln=True, align="C")

    # Table of Contents
    pdf.ln(15)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, "EVIDENCE INDEX", ln=True)
    pdf.set_font("Helvetica", "", 9.5)
    for idx, it in enumerate(items, start=1):
        pdf.cell(0, 6, clean_txt(f"{idx}. [{it['category']}] {it['title']} ({it['evidence_date']})"), ln=True)

    # Evidence Pages
    for idx, it in enumerate(items, start=1):
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 7, clean_txt(f"EVIDENCE #{idx}: {it['title']}"), ln=True)
        pdf.set_font("Helvetica", "I", 9.5)
        pdf.cell(0, 6, clean_txt(f"Category: {it['category']}   |   Date: {it['evidence_date']}"), ln=True)
        pdf.ln(2)
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 5.5, clean_txt(it["description"] or ""))
        pdf.ln(4)

        if it.get("image_bytes"):
            tmp_path = None
            try:
                with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
                    tmp.write(bytes(it["image_bytes"]))
                    tmp_path = tmp.name
                pdf.image(tmp_path, x=15, w=175)
            finally:
                if tmp_path and os.path.exists(tmp_path):
                    os.remove(tmp_path)

    return bytes(pdf.output())

# ==============================================================================
# 6. STREAMLIT UI MODULE
# ==============================================================================
def render_cbe_documents_module(
    school_id: int = 1,
    facilitator_name: str = "Facilitator",
    school_name: str = "School Management Portal"
):
    init_cbe_docs_tables()
    st.subheader("CBE Schemes of Work, Lesson Plans & Portfolios")

    tab_scheme, tab_lesson, tab_portfolio = st.tabs([
        "1. Schemes of Work",
        "2. CBE Lesson Plans",
        "3. TPAD & Learner Portfolios"
    ])

    # --------------------------------------------------------------------------
    # TAB 1: SCHEMES OF WORK
    # --------------------------------------------------------------------------
    with tab_scheme:
        c1, c2, c3, c4 = st.columns(4)
        s_grade = c1.selectbox("Grade", ["PP1", "PP2", "Grade 1", "Grade 2", "Grade 3", "Grade 4", "Grade 5", "Grade 6", "Grade 7", "Grade 8", "Grade 9", "Grade 10", "Grade 11", "Grade 12"], index=6, key="sw_grade")
        s_area = c2.text_input("Learning Area", value="Integrated Science", key="sw_area")
        s_term = c3.selectbox("Term", ["Term 1", "Term 2", "Term 3"], key="sw_term")
        s_year = c4.number_input("Year", min_value=2024, max_value=2035, value=datetime.now().year, key="sw_year")

        with st.expander("Add Scheme of Work Entry", expanded=True):
            with st.form("add_scheme_form", clear_on_submit=True):
                r1a, r1b, r1c, r1d = st.columns([1, 1, 2, 2])
                wk = r1a.number_input("Week", min_value=1, max_value=14, value=1)
                lsn = r1b.number_input("Lesson", min_value=1, max_value=10, value=1)
                strand = r1c.text_input("Strand", placeholder="e.g. Living Things and Their Environment")
                sub_strand = r1d.text_input("Sub-Strand", placeholder="e.g. Functions of Parts of a Plant")

                r2a, r2b = st.columns(2)
                outcomes = r2a.text_area("Specific Learning Outcomes", height=90, placeholder="By the end of the lesson, the learner should be able to...")
                experiences = r2b.text_area("Learning Experiences", height=90, placeholder="Learners in groups observe...")

                r3a, r3b, r3c, r3d = st.columns(4)
                kiq = r3a.text_input("Key Inquiry Questions", placeholder="How do plants make food?")
                resources = r3b.text_input("Learning Resources", placeholder="KLB Grade 7 Bk, realia, charts")
                assessment = r3c.text_input("Assessment Methods", placeholder="Observation, oral questions, checklist")
                refl = r3d.text_input("Reflection", placeholder="Optional")

                if st.form_submit_button("Save Scheme Row", type="primary"):
                    if strand.strip() and sub_strand.strip() and outcomes.strip():
                        conn = get_db_conn()
                        try:
                            with conn.cursor() as cur:
                                cur.execute("""
                                    INSERT INTO cbe_schemes (
                                        school_id, facilitator_name, grade, learning_area, term, year,
                                        week, lesson, strand, sub_strand, learning_outcomes,
                                        key_inquiry_q, learning_experiences, learning_resources,
                                        assessment_methods, reflection
                                    ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                                """, (
                                    school_id, facilitator_name, s_grade, s_area.strip(), s_term, int(s_year),
                                    int(wk), int(lsn), strand.strip(), sub_strand.strip(), outcomes.strip(),
                                    kiq.strip(), experiences.strip(), resources.strip(), assessment.strip(), refl.strip()
                                ))
                            conn.commit()
                            st.success(f"Saved Week {wk}, Lesson {lsn}.")
                            st.rerun()
                        finally:
                            conn.close()
                    else:
                        st.warning("Strand, Sub-Strand, and Specific Learning Outcomes are required.")

        conn = get_db_conn()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT * FROM cbe_schemes
                    WHERE school_id=%s AND grade=%s AND learning_area ILIKE %s AND term=%s AND year=%s
                    ORDER BY week ASC, lesson ASC
                """, (school_id, s_grade, s_area.strip(), s_term, int(s_year)))
                scheme_rows = cur.fetchall()
        finally:
            conn.close()

        if scheme_rows:
            st.markdown(f"**Saved Entries ({len(scheme_rows)} lessons)**")
            for row in scheme_rows:
                col_txt, col_btn, col_del = st.columns([6, 2, 1])
                col_txt.write(f"**Wk {row['week']} Lsn {row['lesson']}** | {row['strand']} -> *{row['sub_strand']}*")
                if col_btn.button("Auto-Fill Lesson Plan", key=f"autofill_{row['id']}"):
                    st.session_state["prefill_lp"] = dict(row)
                    st.info("Loaded into '2. CBE Lesson Plans' tab. Switch to that tab to complete and export.")
                if col_del.button("Delete", key=f"del_sw_{row['id']}"):
                    conn = get_db_conn()
                    try:
                        with conn.cursor() as cur:
                            cur.execute("DELETE FROM cbe_schemes WHERE id=%s", (row["id"],))
                        conn.commit()
                        st.rerun()
                    finally:
                        conn.close()

            meta = {
                "school_name": school_name,
                "facilitator": facilitator_name,
                "grade": s_grade,
                "learning_area": s_area.strip(),
                "term": s_term,
                "year": s_year
            }
            dl1, dl2 = st.columns(2)
            dl1.download_button(
                "Download Scheme of Work (PDF)",
                data=build_scheme_pdf(scheme_rows, meta),
                file_name=f"Scheme_{s_grade}_{s_area}_{s_term}.pdf".replace(" ", "_"),
                mime="application/pdf"
            )
            dl2.download_button(
                "Download Scheme of Work (Word .docx)",
                data=build_scheme_docx(scheme_rows, meta),
                file_name=f"Scheme_{s_grade}_{s_area}_{s_term}.docx".replace(" ", "_"),
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
        else:
            st.info("No scheme rows saved yet for this Grade, Learning Area, and Term.")

    # --------------------------------------------------------------------------
    # TAB 2: CBE LESSON PLANS
    # --------------------------------------------------------------------------
    with tab_lesson:
        prefill = st.session_state.get("prefill_lp", {})
        if prefill:
            st.success(f"Pre-filled from Scheme of Work: Week {prefill.get('week')}, Lesson {prefill.get('lesson')}")

        with st.form("lesson_plan_form"):
            a1, a2, a3, a4 = st.columns(4)
            lp_grade = a1.text_input("Grade", value=prefill.get("grade", "Grade 7"))
            lp_area = a2.text_input("Learning Area", value=prefill.get("learning_area", "Integrated Science"))
            lp_date = a3.date_input("Date", value=date.today())
            lp_time = a4.text_input("Time", value="8:20 AM - 9:00 AM")

            b1, b2, b3, b4 = st.columns(4)
            boys = b1.number_input("Roll (Boys)", min_value=0, value=22)
            girls = b2.number_input("Roll (Girls)", min_value=0, value=24)
            lp_strand = b3.text_input("Strand", value=prefill.get("strand", ""))
            lp_sub = b4.text_input("Sub-Strand", value=prefill.get("sub_strand", ""))

            lp_outcomes = st.text_area("Specific Learning Outcomes", value=prefill.get("learning_outcomes", ""), height=80)

            c1, c2, c3 = st.columns(3)
            lp_comp = c1.text_input("Core Competencies", value="Critical thinking & problem solving, Collaboration")
            lp_vals = c2.text_input("Values", value="Responsibility, Unity, Respect")
            lp_pcis = c3.text_input("PCIs", value="Environmental conservation, Safety")

            lp_res = st.text_input("Learning Resources", value=prefill.get("learning_resources", ""))
            lp_intro = st.text_area("1. Introduction (5 mins)", height=65, placeholder="Review previous lesson and pose Key Inquiry Question...")
            lp_dev = st.text_area("2. Lesson Development (25 mins)", value=prefill.get("learning_experiences", ""), height=95)
            lp_conc = st.text_area("3. Conclusion (5 mins)", height=65, placeholder="Oral recap questions and summary of key concepts...")

            d1, d2 = st.columns(2)
            lp_ext = d1.text_input("Extended Activity", placeholder="Home/community observation task")
            lp_refl = d2.text_input("Self-Evaluation / Reflection", placeholder="Lesson objectives achieved...")

            if st.form_submit_button("Save & Prepare Lesson Plan", type="primary"):
                lp_record = {
                    "school_id": school_id,
                    "facilitator_name": facilitator_name,
                    "grade": lp_grade.strip(),
                    "learning_area": lp_area.strip(),
                    "lesson_date": lp_date,
                    "lesson_time": lp_time.strip(),
                    "roll_boys": int(boys),
                    "roll_girls": int(girls),
                    "strand": lp_strand.strip(),
                    "sub_strand": lp_sub.strip(),
                    "learning_outcomes": lp_outcomes.strip(),
                    "core_competencies": lp_comp.strip(),
                    "values_list": lp_vals.strip(),
                    "pcis": lp_pcis.strip(),
                    "learning_resources": lp_res.strip(),
                    "intro_activity": lp_intro.strip(),
                    "dev_activity": lp_dev.strip(),
                    "conclusion_activity": lp_conc.strip(),
                    "extended_activity": lp_ext.strip(),
                    "reflection": lp_refl.strip(),
                }
                conn = get_db_conn()
                try:
                    with conn.cursor() as cur:
                        cur.execute("""
                            INSERT INTO cbe_lesson_plans (
                                school_id, facilitator_name, grade, learning_area, lesson_date, lesson_time,
                                roll_boys, roll_girls, strand, sub_strand, learning_outcomes,
                                core_competencies, values_list, pcis, learning_resources,
                                intro_activity, dev_activity, conclusion_activity, extended_activity, reflection
                            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                        """, tuple(lp_record.values()))
                    conn.commit()
                    st.session_state["latest_lp"] = lp_record
                    st.session_state.pop("prefill_lp", None)
                    st.success("Lesson plan saved. Use the download buttons below.")
                finally:
                    conn.close()

        if "latest_lp" in st.session_state:
            lp_data = st.session_state["latest_lp"]
            p1, p2 = st.columns(2)
            p1.download_button(
                "Download Lesson Plan (PDF)",
                data=build_lesson_plan_pdf(lp_data, school_name),
                file_name=f"LessonPlan_{lp_data['grade']}_{lp_data['lesson_date']}.pdf".replace(" ", "_"),
                mime="application/pdf"
            )
            p2.download_button(
                "Download Lesson Plan (Word .docx)",
                data=build_lesson_plan_docx(lp_data, school_name),
                file_name=f"LessonPlan_{lp_data['grade']}_{lp_data['lesson_date']}.docx".replace(" ", "_"),
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )

    # --------------------------------------------------------------------------
    # TAB 3: TPAD & LEARNER PORTFOLIOS
    # --------------------------------------------------------------------------
    with tab_portfolio:
        p_col1, p_col2 = st.columns(2)
        p_type = p_col1.selectbox("Portfolio Type", ["Teacher TPAD Appraisal", "Learner Assessment Portfolio"], key="pf_type")
        p_owner = p_col2.text_input("Teacher / Learner Full Name", value=facilitator_name, key="pf_owner")

        tpad_cats = [
            "1. Professional Knowledge & Practice",
            "2. Comprehensive Learning Environment",
            "3. Teacher Professional Development",
            "4. Teacher Conduct & Professionalism",
            "5. Participation in Professional Learning Communities"
        ]
        learner_cats = [
            "Formative Assessment Tasks",
            "Practical / Project Work",
            "Creative Arts & Sports Evidence",
            "Community Service Learning (CSL)",
            "Teacher & Parent Reflections"
        ]
        cats = tpad_cats if p_type == "Teacher TPAD Appraisal" else learner_cats

        with st.form("portfolio_upload_form", clear_on_submit=True):
            f1, f2, f3 = st.columns([2, 2, 1])
            ev_cat = f1.selectbox("Evidence Category", cats)
            ev_title = f2.text_input("Evidence Title", placeholder="e.g. Grade 7 Practical Observation Checklist")
            ev_date = f3.date_input("Evidence Date", value=date.today())
            ev_desc = st.text_area("Reflection / Description of Evidence", height=75)
            ev_img = st.file_uploader("Upload Photo / Scan of Evidence (JPG/PNG)", type=["jpg", "jpeg", "png"])

            if st.form_submit_button("Add Evidence to Portfolio", type="primary"):
                if ev_title.strip():
                    img_blob = compress_image_bytes(ev_img.read()) if ev_img else None
                    conn = get_db_conn()
                    try:
                        with conn.cursor() as cur:
                            cur.execute("""
                                INSERT INTO cbe_portfolio_items (
                                    school_id, owner_name, portfolio_type, category, title,
                                    evidence_date, description, image_bytes
                                ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
                            """, (
                                school_id, p_owner.strip(), p_type, ev_cat, ev_title.strip(),
                                ev_date, ev_desc.strip(), psycopg2.Binary(img_blob) if img_blob else None
                            ))
                        conn.commit()
                        st.success("Evidence added to portfolio.")
                        st.rerun()
                    finally:
                        conn.close()
                else:
                    st.warning("Please enter an Evidence Title.")

        conn = get_db_conn()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT * FROM cbe_portfolio_items
                    WHERE school_id=%s AND owner_name ILIKE %s AND portfolio_type=%s
                    ORDER BY category ASC, evidence_date ASC
                """, (school_id, p_owner.strip(), p_type))
                pf_items = cur.fetchall()
        finally:
            conn.close()

        if pf_items:
            st.markdown(f"**Portfolio Items ({len(pf_items)})**")
            for item in pf_items:
                c_info, c_rm = st.columns([7, 1])
                c_info.write(f"**{item['category']}** — {item['title']} (*{item['evidence_date']}*)")
                if c_rm.button("Remove", key=f"rm_pf_{item['id']}"):
                    conn = get_db_conn()
                    try:
                        with conn.cursor() as cur:
                            cur.execute("DELETE FROM cbe_portfolio_items WHERE id=%s", (item["id"],))
                        conn.commit()
                        st.rerun()
                    finally:
                        conn.close()

            st.download_button(
                "Compile & Download Full Portfolio Booklet (PDF)",
                data=build_portfolio_pdf(pf_items, p_owner.strip(), p_type, school_name),
                file_name=f"Portfolio_{p_owner.strip()}.pdf".replace(" ", "_"),
                mime="application/pdf"
            )
        else:
            st.info("No portfolio evidence uploaded yet for this person.")

if __name__ == "__main__":
    st.set_page_config(page_title="CBE Document Generator", layout="wide")
    render_cbe_documents_module()
