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
# 7. INLINE SCHEME CUSTOMIZER, BULK PAGE AUTO-FILL & ADMIN RECONCILIATION
# ==============================================================================
def auto_distribute_page_ranges(
    scheme_rows: list[dict],
    start_page: int,
    end_page: int,
    prefix: str = "pp.",
    skip_non_teaching: bool = True,
) -> list[tuple[str, int]]:
    non_teaching_strands = {
        "REPORTING & OPENER ASSESSMENT",
        "REPORTING & DIAGNOSTIC ASSESSMENT",
        "MID-TERM ASSESSMENT & BREAK",
        "END-OF-TERM EXAMINATIONS",
        "MARKING, REPORT CARDS & CLOSING",
    }
    target_rows = [
        r for r in scheme_rows
        if not (skip_non_teaching and r.get("strand") in non_teaching_strands)
    ]
    if not target_rows:
        return []

    n_lessons = len(target_rows)
    start_p = int(start_page)
    end_p = max(start_p, int(end_page))
    total_pages = end_p - start_p + 1
    clean_prefix = f"{prefix.strip()} " if prefix.strip() else ""

    updates = []
    for i, r in enumerate(target_rows):
        p1 = start_p + (i * total_pages) // n_lessons
        p2 = start_p + ((i + 1) * total_pages) // n_lessons - 1
        if p2 < p1:
            p2 = p1
        pg_label = f"{clean_prefix}{p1}" if p1 == p2 else f"{clean_prefix}{p1}-{p2}"
        updates.append((pg_label, int(r["id"])))

    return updates

def render_scheme_customizer(
    teacher: dict,
    scheme_rows: list,
    is_844: bool,
) -> dict:
    with st.expander("Customize Scheme Header, Bulk Auto-Fill Pages & Edit Lessons Inline", expanded=False):
        st.markdown("**1. Customize Document Header (Class/Stream, Term, Year), Columns & Sign-Off Footer**")
        d1, d2, d3 = st.columns([1.5, 1.2, 1.0])
        custom_class_lbl = d1.text_input(
            "Class / Stream Label on Header",
            value=scheme_rows[0]["grade"],
            placeholder="e.g. Form 4 East / Grade 7 Blue",
            key="cust_class_lbl",
        )
        custom_term_lbl = d2.text_input(
            "Term on Header",
            value=scheme_rows[0]["term"],
            placeholder="e.g. Term 1",
            key="cust_term_lbl",
        )
        custom_year_val = d3.number_input(
            "Year on Header",
            min_value=2024,
            max_value=2035,
            value=int(scheme_rows[0]["year"]),
            key="cust_year_val",
        )

        h1, h2, h3 = st.columns([2, 2, 1.5])
        school_motto = h1.text_input(
            "School Motto / Address (Optional)",
            placeholder="e.g. Strive to Excel | P.O. Box 123, Nairobi",
            key="cust_motto",
        )
        dept_name = h2.text_input(
            "Department (Optional)",
            placeholder="e.g. Department of Humanities & Business",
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
        st.markdown("**2. Bulk Auto-Fill Reference Page Numbers Across Lessons**")
        pg1, pg2, pg3, pg4, pg5 = st.columns([1.2, 1.2, 1.5, 1.8, 1.5])
        bulk_start_pg = pg1.number_input("Start Page", min_value=1, max_value=2000, value=1, key="bulk_pg_start")
        bulk_end_pg = pg2.number_input("End Page", min_value=1, max_value=2000, value=60, key="bulk_pg_end")
        bulk_pg_prefix = pg3.text_input("Label Prefix", value="pp.", placeholder="e.g. Bk 1 pp.", key="bulk_pg_pref")
        skip_exams = pg4.checkbox("Skip Exam/Break Weeks", value=True, key="bulk_pg_skip_exams")

        if pg5.button("Auto-Fill Pages", use_container_width=True, key="btn_bulk_fill_pages"):
            if int(bulk_end_pg) < int(bulk_start_pg):
                st.error("End Page must be >= Start Page.")
            else:
                pg_updates = auto_distribute_page_ranges(
                    scheme_rows=scheme_rows,
                    start_page=int(bulk_start_pg),
                    end_page=int(bulk_end_pg),
                    prefix=bulk_pg_prefix,
                    skip_non_teaching=skip_exams,
                )
                if pg_updates:
                    conn = get_db_conn()
                    try:
                        with conn.cursor() as cur:
                            cur.executemany(
                                "UPDATE cbe_schemes SET reference_pages = %s WHERE id = %s AND teacher_id = %s;",
                                [(pg_txt, row_id, teacher["id"]) for pg_txt, row_id in pg_updates],
                            )
                        conn.commit()
                        st.success(f"Auto-filled page ranges across {len(pg_updates)} lessons!")
                        st.rerun()
                    finally:
                        conn.close()

        st.divider()
        st.markdown("**3. Edit Scheme Rows Inline (Double-click any cell to modify)**")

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
        "custom_grade": custom_class_lbl.strip() or scheme_rows[0]["grade"],
        "custom_term": custom_term_lbl.strip() or scheme_rows[0]["term"],
        "custom_year": int(custom_year_val),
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
# 7. INLINE SCHEME CUSTOMIZER, BULK PAGE AUTO-FILL & ADMIN RECONCILIATION
# ==============================================================================
def auto_distribute_page_ranges(
    scheme_rows: list[dict],
    start_page: int,
    end_page: int,
    prefix: str = "pp.",
    skip_non_teaching: bool = True,
) -> list[tuple[str, int]]:
    non_teaching_strands = {
        "REPORTING & OPENER ASSESSMENT",
        "REPORTING & DIAGNOSTIC ASSESSMENT",
        "MID-TERM ASSESSMENT & BREAK",
        "END-OF-TERM EXAMINATIONS",
        "MARKING, REPORT CARDS & CLOSING",
    }
    target_rows = [
        r for r in scheme_rows
        if not (skip_non_teaching and r.get("strand") in non_teaching_strands)
    ]
    if not target_rows:
        return []

    n_lessons = len(target_rows)
    start_p = int(start_page)
    end_p = max(start_p, int(end_page))
    total_pages = end_p - start_p + 1
    clean_prefix = f"{prefix.strip()} " if prefix.strip() else ""

    updates = []
    for i, r in enumerate(target_rows):
        p1 = start_p + (i * total_pages) // n_lessons
        p2 = start_p + ((i + 1) * total_pages) // n_lessons - 1
        if p2 < p1:
            p2 = p1
        pg_label = f"{clean_prefix}{p1}" if p1 == p2 else f"{clean_prefix}{p1}-{p2}"
        updates.append((pg_label, int(r["id"])))

    return updates

def render_scheme_customizer(
    teacher: dict,
    scheme_rows: list,
    is_844: bool,
) -> dict:
    with st.expander("Customize Scheme Header, Bulk Auto-Fill Pages & Edit Lessons Inline", expanded=False):
        st.markdown("**1. Customize Document Header (Class/Stream, Term, Year), Columns & Sign-Off Footer**")
        d1, d2, d3 = st.columns([1.5, 1.2, 1.0])
        custom_class_lbl = d1.text_input(
            "Class / Stream Label on Header",
            value=scheme_rows[0]["grade"],
            placeholder="e.g. Form 4 East / Grade 7 Blue",
            key="cust_class_lbl",
        )
        custom_term_lbl = d2.text_input(
            "Term on Header",
            value=scheme_rows[0]["term"],
            placeholder="e.g. Term 1",
            key="cust_term_lbl",
        )
        custom_year_val = d3.number_input(
            "Year on Header",
            min_value=2024,
            max_value=2035,
            value=int(scheme_rows[0]["year"]),
            key="cust_year_val",
        )

        h1, h2, h3 = st.columns([2, 2, 1.5])
        school_motto = h1.text_input(
            "School Motto / Address (Optional)",
            placeholder="e.g. Strive to Excel | P.O. Box 123, Nairobi",
            key="cust_motto",
        )
        dept_name = h2.text_input(
            "Department (Optional)",
            placeholder="e.g. Department of Humanities & Business",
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
        st.markdown("**2. Bulk Auto-Fill Reference Page Numbers Across Lessons**")
        pg1, pg2, pg3, pg4, pg5 = st.columns([1.2, 1.2, 1.5, 1.8, 1.5])
        bulk_start_pg = pg1.number_input("Start Page", min_value=1, max_value=2000, value=1, key="bulk_pg_start")
        bulk_end_pg = pg2.number_input("End Page", min_value=1, max_value=2000, value=60, key="bulk_pg_end")
        bulk_pg_prefix = pg3.text_input("Label Prefix", value="pp.", placeholder="e.g. Bk 1 pp.", key="bulk_pg_pref")
        skip_exams = pg4.checkbox("Skip Exam/Break Weeks", value=True, key="bulk_pg_skip_exams")

        if pg5.button("Auto-Fill Pages", use_container_width=True, key="btn_bulk_fill_pages"):
            if int(bulk_end_pg) < int(bulk_start_pg):
                st.error("End Page must be >= Start Page.")
            else:
                pg_updates = auto_distribute_page_ranges(
                    scheme_rows=scheme_rows,
                    start_page=int(bulk_start_pg),
                    end_page=int(bulk_end_pg),
                    prefix=bulk_pg_prefix,
                    skip_non_teaching=skip_exams,
                )
                if pg_updates:
                    conn = get_db_conn()
                    try:
                        with conn.cursor() as cur:
                            cur.executemany(
                                "UPDATE cbe_schemes SET reference_pages = %s WHERE id = %s AND teacher_id = %s;",
                                [(pg_txt, row_id, teacher["id"]) for pg_txt, row_id in pg_updates],
                            )
                        conn.commit()
                        st.success(f"Auto-filled page ranges across {len(pg_updates)} lessons!")
                        st.rerun()
                    finally:
                        conn.close()

        st.divider()
        st.markdown("**3. Edit Scheme Rows Inline (Double-click any cell to modify)**")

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
        "custom_grade": custom_class_lbl.strip() or scheme_rows[0]["grade"],
        "custom_term": custom_term_lbl.strip() or scheme_rows[0]["term"],
        "custom_year": int(custom_year_val),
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
        admin_phone = normalize_ke_phone(st.secrets.get("ADMIN_PHONE", DEFAULT_ADMIN_PHONE))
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
                        (admin_phone, hash_password("Super@123")),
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

# ==============================================================================
# 8. MAIN SCHEMES OF WORK WORKSPACE (4-STEP DROPDOWN + TERM SPREADER)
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
    lbl_grade = "Class / Form" if is_844 else "Class / Grade"
    lbl_area = "Subject" if is_844 else "Subject / Learning Area"
    lbl_strand = "Topic" if is_844 else "Strand"
    lbl_sub = "Sub-Topic" if is_844 else "Sub-Strand"

    # 2. Pick Class (Grade/Form), Subject, Term & Year
    assigned_grades = parse_csv_list(teacher.get("assigned_grades", ""))
    assigned_areas = parse_csv_list(teacher.get("assigned_learning_areas", ""))

    level_pool = EIGHT_FOUR_FOUR_FORMS if is_844 else CBC_GRADES
    matching_grades = [g for g in assigned_grades if g in level_pool]
    grade_options = list(dict.fromkeys(matching_grades + level_pool))
    default_grade = matching_grades[0] if matching_grades else ("Form 4" if is_844 else "Grade 7")
    grade_idx = grade_options.index(default_grade) if default_grade in grade_options else 0

    c1, c2, c3, c4 = st.columns([1.4, 1.8, 1.1, 1.0])
    s_grade = c1.selectbox(
        f"1. Select {lbl_grade}",
        options=grade_options,
        index=grade_idx,
        key=f"sw_grade_{selected_curr}",
    )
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

    s_term = c3.selectbox("3. Term", ["Term 1", "Term 2", "Term 3"], key="sw_term")
    s_year = c4.number_input("4. Year", min_value=2024, max_value=2035, value=datetime.now().year, key="sw_year")

    # 3. Carry Forward Uncovered Content from Previous Terms
    render_uncovered_rollover_section(
        teacher=teacher,
        curriculum=selected_curr,
        target_grade=s_grade,
        target_area=s_area,
        target_term=s_term,
        target_year=int(s_year),
    )

    # 4. Fetch Pre-Populated Topics & Sub-Topics (Strict Per-Class Filter)
    conn = get_db_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT * FROM cbe_curriculum_bank
                WHERE curriculum = %s
                  AND grade = %s
                  AND learning_area ILIKE %s
                ORDER BY id ASC;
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
                    ORDER BY id ASC;
                    """,
                    (selected_curr, s_grade.strip(), s_area.strip()),
                )
                matching_rows = [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()

    term_cb1 = matching_rows[0].get("coursebook_1", "") if matching_rows else ""
    term_cb2 = matching_rows[0].get("coursebook_2", "") if matching_rows else ""
    term_cb3 = matching_rows[0].get("coursebook_3", "") if matching_rows else ""

    # 5. Multi-Topic Selector, Content Customizer & Teacher-Controlled Term Spreader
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

        # Pre-generation Content & Reference Page Customizer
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
                        value=item.get("learning_outcomes", ""),
                        height=85,
                        key=f"{item_key}_out",
                    )
                    c_exp = e2.text_area(
                        "Learning Experiences / Activities",
                        value=item.get("learning_experiences", ""),
                        height=85,
                        key=f"{item_key}_exp",
                    )
                    r1, r2, r3, r4 = st.columns([2, 2, 2, 1.5])
                    c_cb1 = r1.text_input("Coursebook 1", value=item.get("coursebook_1", ""), key=f"{item_key}_cb1")
                    c_cb2 = r2.text_input("Coursebook 2", value=item.get("coursebook_2", ""), key=f"{item_key}_cb2")
                    c_cb3 = r3.text_input("Coursebook 3", value=item.get("coursebook_3", ""), key=f"{item_key}_cb3")
                    c_pg = r4.text_input(
                        "Ref Page Nos",
                        value=item.get("reference_pages", ""),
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

        # Optional Custom Topic / Sub-Topic Adder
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
            term_cb1 = chosen_items[0].get("coursebook_1", "")
            term_cb2 = chosen_items[0].get("coursebook_2", "")
            term_cb3 = chosen_items[0].get("coursebook_3", "")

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

        st.markdown("**Bulk Reference Page Range Auto-Fill (Optional)**")
        bpg1, bpg2, bpg3, bpg4 = st.columns([1.4, 1.1, 1.1, 1.6])
        pre_auto_pages = bpg1.checkbox("Auto-fill pages on generate", value=False, key="pre_auto_pg_chk")
        pre_start_pg = bpg2.number_input("From Page", min_value=1, max_value=2000, value=1, key="pre_start_pg")
        pre_end_pg = bpg3.number_input("To Page", min_value=1, max_value=2000, value=60, key="pre_end_pg")
        pre_pg_prefix = bpg4.text_input("Page Prefix", value="pp.", placeholder="e.g. Bk 1 pp.", key="pre_pg_prefix")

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

                if pre_auto_pages and int(pre_end_pg) >= int(pre_start_pg):
                    non_teaching = {
                        "REPORTING & OPENER ASSESSMENT",
                        "REPORTING & DIAGNOSTIC ASSESSMENT",
                        "MID-TERM ASSESSMENT & BREAK",
                        "END-OF-TERM EXAMINATIONS",
                        "MARKING, REPORT CARDS & CLOSING",
                    }
                    teaching_rows = [r for r in spread_rows if r["strand"] not in non_teaching]
                    n_teach = len(teaching_rows)
                    if n_teach > 0:
                        s_p, e_p = int(pre_start_pg), int(pre_end_pg)
                        tot_p = e_p - s_p + 1
                        pfx = f"{pre_pg_prefix.strip()} " if pre_pg_prefix.strip() else ""
                        for idx, r in enumerate(teaching_rows):
                            p1 = s_p + (idx * tot_p) // n_teach
                            p2 = max(p1, s_p + ((idx + 1) * tot_p) // n_teach - 1)
                            r["reference_pages"] = f"{pfx}{p1}" if p1 == p2 else f"{pfx}{p1}-{p2}"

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
                        r.get("key_inquiry_q", ""),
                        r.get("learning_experiences", ""),
                        "" if is_844 else r.get("core_comp_values_pcis", ""),
                        r.get("learning_resources", ""),
                        r.get("coursebook_1", ""),
                        r.get("coursebook_2", ""),
                        r.get("coursebook_3", ""),
                        r.get("reference_pages", ""),
                        r.get("assessment_methods", ""),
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
                    st.success(
                        f"Generated {len(records)} scheme lessons across {s_term} {s_year}!"
                    )
                    st.rerun()
                finally:
                    conn.close()

    # 6. Saved Scheme Entries, Coverage Metrics & Customizer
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

    # 7. Download Gate: Schemes Only (1 Free Welcome Credit / KES 25 Per Scheme Per Session)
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
        "grade": cust_opts["custom_grade"],
        "learning_area": s_area.strip(),
        "term": cust_opts["custom_term"],
        "year": cust_opts["custom_year"],
        "coursebook_1": term_cb1,
        "coursebook_2": term_cb2,
        "coursebook_3": term_cb3,
    }

    if s_key in st.session_state["unlocked_schemes"]:
        st.success(f"Scheme unlocked for this session ({cust_opts['custom_grade']} {s_area} - {cust_opts['custom_term']} {cust_opts['custom_year']}).")
        dl1, dl2 = st.columns(2)
        dl1.download_button(
            "Download Scheme of Work (PDF)",
            data=build_scheme_pdf(scheme_rows, meta),
            file_name=f"Scheme_{cust_opts['custom_grade']}_{s_area}_{cust_opts['custom_term']}.pdf".replace(" ", "_"),
            mime="application/pdf",
            type="primary",
            use_container_width=True,
            key=f"dl_pdf_{s_key}",
        )
        dl2.download_button(
            "Download Scheme of Work (Word .docx)",
            data=build_scheme_docx(scheme_rows, meta),
            file_name=f"Scheme_{cust_opts['custom_grade']}_{s_area}_{cust_opts['custom_term']}.docx".replace(" ", "_"),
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

    render_admin_absa_reconciliation(teacher)

# ==============================================================================
# 9. APP ENTRY POINT
# ==============================================================================
def main():
    try:
        init_all_tables()
    except Exception as e:
        st.error(f"Database initialization error: {e}")
        st.info("Check DATABASE_URL in Streamlit App Settings -> Secrets, then refresh the page.")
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

main()
