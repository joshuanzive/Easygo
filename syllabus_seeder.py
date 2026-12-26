from psycopg2.extras import execute_values

# ==============================================================================
# 1. KICD RATIONALIZED CBC / CBE LEVEL-TO-SUBJECT MAP (PP1 - GRADE 12)
# ==============================================================================
CBC_LEVEL_SUBJECT_MAP = {
    "PP1": [
        "Language Activities",
        "Mathematical Activities",
        "Environmental Activities",
        "Creative Activities",
        "Religious Education (CRE/IRE/HRE)",
    ],
    "PP2": [
        "Language Activities",
        "Mathematical Activities",
        "Environmental Activities",
        "Creative Activities",
        "Religious Education (CRE/IRE/HRE)",
    ],
    "Grade 1": [
        "English",
        "Kiswahili / KSL",
        "Indigenous Languages",
        "Mathematics",
        "Environmental Activities",
        "Creative Activities",
        "Religious Education (CRE/IRE/HRE)",
    ],
    "Grade 2": [
        "English",
        "Kiswahili / KSL",
        "Indigenous Languages",
        "Mathematics",
        "Environmental Activities",
        "Creative Activities",
        "Religious Education (CRE/IRE/HRE)",
    ],
    "Grade 3": [
        "English",
        "Kiswahili / KSL",
        "Indigenous Languages",
        "Mathematics",
        "Environmental Activities",
        "Creative Activities",
        "Religious Education (CRE/IRE/HRE)",
    ],
    "Grade 4": [
        "English",
        "Kiswahili / KSL",
        "Mathematics",
        "Science and Technology",
        "Social Studies",
        "Agriculture and Nutrition",
        "Creative Arts",
        "Religious Education (CRE/IRE/HRE)",
    ],
    "Grade 5": [
        "English",
        "Kiswahili / KSL",
        "Mathematics",
        "Science and Technology",
        "Social Studies",
        "Agriculture and Nutrition",
        "Creative Arts",
        "Religious Education (CRE/IRE/HRE)",
    ],
    "Grade 6": [
        "English",
        "Kiswahili / KSL",
        "Mathematics",
        "Science and Technology",
        "Social Studies",
        "Agriculture and Nutrition",
        "Creative Arts",
        "Religious Education (CRE/IRE/HRE)",
    ],
    "Grade 7": [
        "English",
        "Kiswahili / KSL",
        "Mathematics",
        "Integrated Science",
        "Social Studies",
        "Agriculture and Nutrition",
        "Pre-Technical Studies",
        "Creative Arts and Sports",
        "Religious Education (CRE/IRE/HRE)",
    ],
    "Grade 8": [
        "English",
        "Kiswahili / KSL",
        "Mathematics",
        "Integrated Science",
        "Social Studies",
        "Agriculture and Nutrition",
        "Pre-Technical Studies",
        "Creative Arts and Sports",
        "Religious Education (CRE/IRE/HRE)",
    ],
    "Grade 9": [
        "English",
        "Kiswahili / KSL",
        "Mathematics",
        "Integrated Science",
        "Social Studies",
        "Agriculture and Nutrition",
        "Pre-Technical Studies",
        "Creative Arts and Sports",
        "Religious Education (CRE/IRE/HRE)",
    ],
    "Grade 10": [
        "English",
        "Kiswahili / KSL",
        "Core Mathematics",
        "Essential Mathematics",
        "Community Service Learning (CSL)",
        "Biology",
        "Chemistry",
        "Physics",
        "General Science",
        "Agriculture",
        "Computer Studies",
        "Home Science",
        "Building Construction",
        "Electricity",
        "Electronics",
        "Metalwork",
        "Woodwork",
        "Aviation Technology",
        "Power Mechanics",
        "History and Citizenship",
        "Geography",
        "Business Studies",
        "Christian Religious Education (CRE)",
        "Islamic Religious Education (IRE)",
        "Hindu Religious Education (HRE)",
        "Literature in English",
        "Fasihi ya Kiswahili",
        "Indigenous Languages",
        "French",
        "German",
        "Arabic",
        "Mandarin Chinese",
        "Fine Arts",
        "Music and Dance",
        "Theatre and Film",
        "Sports and Recreation",
    ],
    "Grade 11": [
        "English",
        "Kiswahili / KSL",
        "Core Mathematics",
        "Essential Mathematics",
        "Community Service Learning (CSL)",
        "Biology",
        "Chemistry",
        "Physics",
        "General Science",
        "Agriculture",
        "Computer Studies",
        "Home Science",
        "Building Construction",
        "Electricity",
        "Electronics",
        "Metalwork",
        "Woodwork",
        "Aviation Technology",
        "Power Mechanics",
        "History and Citizenship",
        "Geography",
        "Business Studies",
        "Christian Religious Education (CRE)",
        "Islamic Religious Education (IRE)",
        "Hindu Religious Education (HRE)",
        "Literature in English",
        "Fasihi ya Kiswahili",
        "Indigenous Languages",
        "French",
        "German",
        "Arabic",
        "Mandarin Chinese",
        "Fine Arts",
        "Music and Dance",
        "Theatre and Film",
        "Sports and Recreation",
    ],
    "Grade 12": [
        "English",
        "Kiswahili / KSL",
        "Core Mathematics",
        "Essential Mathematics",
        "Community Service Learning (CSL)",
        "Biology",
        "Chemistry",
        "Physics",
        "General Science",
        "Agriculture",
        "Computer Studies",
        "Home Science",
        "Building Construction",
        "Electricity",
        "Electronics",
        "Metalwork",
        "Woodwork",
        "Aviation Technology",
        "Power Mechanics",
        "History and Citizenship",
        "Geography",
        "Business Studies",
        "Christian Religious Education (CRE)",
        "Islamic Religious Education (IRE)",
        "Hindu Religious Education (HRE)",
        "Literature in English",
        "Fasihi ya Kiswahili",
        "Indigenous Languages",
        "French",
        "German",
        "Arabic",
        "Mandarin Chinese",
        "Fine Arts",
        "Music and Dance",
        "Theatre and Film",
        "Sports and Recreation",
    ],
}

# ==============================================================================
# 2. 8-4-4 SUBJECT LISTS
# ==============================================================================
EIGHT_FOUR_FOUR_PRIMARY_SUBJECTS = [
    "English",
    "Kiswahili",
    "Mathematics",
    "Science",
    "Social Studies",
    "Christian Religious Education (CRE)",
    "Islamic Religious Education (IRE)",
    "Hindu Religious Education (HRE)",
]

EIGHT_FOUR_FOUR_SECONDARY_SUBJECTS = [
    "English",
    "Kiswahili",
    "Mathematics",
    "Biology",
    "Chemistry",
    "Physics",
    "History and Government",
    "Geography",
    "Christian Religious Education (CRE)",
    "Islamic Religious Education (IRE)",
    "Hindu Religious Education (HRE)",
    "Agriculture",
    "Business Studies",
    "Computer Studies",
    "Home Science",
    "French",
    "German",
    "Arabic",
    "Music",
    "Art and Design",
    "Building Construction",
    "Electricity",
    "Woodwork",
    "Metalwork",
    "Power Mechanics",
]

# ==============================================================================
# 3. CORE COMPETENCIES, VALUES & PCIs + KICD WEEKLY LESSON COUNTS
# ==============================================================================
SUBJECT_CC_VALUES_PCIS = {
    "mathematics": "Competencies: Critical thinking and problem solving, Learning to learn | Values: Integrity, Responsibility, Unity | PCIs: Financial literacy, Life skills",
    "english": "Competencies: Communication and collaboration, Self-efficacy, Digital literacy | Values: Respect, Responsibility, Patriotism | PCIs: Social cohesion, Citizenship",
    "kiswahili": "Competencies: Communication and collaboration, Citizenship, Self-efficacy | Values: Patriotism, Unity, Respect | PCIs: Cultural awareness, Social cohesion",
    "indigenous": "Competencies: Communication and collaboration, Citizenship | Values: Respect, Peace, Unity | PCIs: Cultural heritage, Social cohesion",
    "science": "Competencies: Critical thinking and problem solving, Creativity and imagination, Digital literacy | Values: Responsibility, Integrity, Love | PCIs: Environmental conservation, Health education",
    "biology": "Competencies: Critical thinking and problem solving, Self-efficacy, Digital literacy | Values: Responsibility, Respect, Integrity | PCIs: Health education, Environmental conservation",
    "chemistry": "Competencies: Critical thinking and problem solving, Learning to learn, Digital literacy | Values: Responsibility, Integrity, Unity | PCIs: Environmental conservation, Safety and security",
    "physics": "Competencies: Critical thinking and problem solving, Creativity and imagination, Digital literacy | Values: Responsibility, Integrity, Patriotism | PCIs: Disaster risk reduction, Safety",
    "agriculture": "Competencies: Creativity and imagination, Critical thinking, Self-efficacy | Values: Responsibility, Unity, Patriotism | PCIs: Food security, Environmental conservation, Health and nutrition",
    "pre-technical": "Competencies: Creativity and imagination, Critical thinking, Digital literacy | Values: Responsibility, Integrity, Unity | PCIs: Safety and security, Financial literacy, Career guidance",
    "computer": "Competencies: Digital literacy, Critical thinking and problem solving, Creativity | Values: Integrity, Responsibility | PCIs: Cyber safety, Technological innovation",
    "social studies": "Competencies: Citizenship, Critical thinking, Communication and collaboration | Values: Patriotism, Peace, Social justice, Unity | PCIs: Human rights, Governance, Environmental conservation",
    "history": "Competencies: Citizenship, Critical thinking, Communication and collaboration | Values: Patriotism, Peace, Unity, Social justice | PCIs: Governance, National cohesion",
    "geography": "Competencies: Critical thinking, Digital literacy, Citizenship | Values: Responsibility, Patriotism, Unity | PCIs: Climate change, Environmental conservation, Disaster risk reduction",
    "business": "Competencies: Critical thinking, Self-efficacy, Digital literacy | Values: Integrity, Responsibility, Patriotism | PCIs: Financial literacy, Consumer protection, Entrepreneurship",
    "religious": "Competencies: Self-efficacy, Citizenship, Communication and collaboration | Values: Love, Peace, Unity, Integrity, Respect | PCIs: Moral values, Social cohesion, Life skills",
    "creative": "Competencies: Creativity and imagination, Self-efficacy, Communication and collaboration | Values: Respect, Unity, Patriotism, Love | PCIs: Talent development, Cultural heritage, Health and wellness",
    "sports": "Competencies: Self-efficacy, Communication and collaboration, Creativity | Values: Unity, Respect, Fair play, Responsibility | PCIs: Health and wellness, Safety, Life skills",
    "environmental": "Competencies: Critical thinking, Citizenship, Communication and collaboration | Values: Responsibility, Love, Respect | PCIs: Environmental conservation, Hygiene and safety",
    "csl": "Competencies: Citizenship, Self-efficacy, Communication and collaboration | Values: Patriotism, Love, Responsibility, Unity | PCIs: Community service, Life skills, Environmental care",
}

DEFAULT_CC_VALUES_PCIS = (
    "Competencies: Communication and collaboration, Critical thinking and problem solving, Self-efficacy | "
    "Values: Responsibility, Respect, Integrity, Unity | "
    "PCIs: Life skills, Citizenship, Environmental awareness"
)

def get_subject_cc_values_pcis(learning_area: str) -> str:
    if not learning_area:
        return DEFAULT_CC_VALUES_PCIS
    low = learning_area.strip().lower()
    for key, val in SUBJECT_CC_VALUES_PCIS.items():
        if key in low:
            return val
    return DEFAULT_CC_VALUES_PCIS

def get_kicd_default_lessons(grade: str, subject: str) -> int:
    subj = (subject or "").strip().lower()
    if grade in {"PP1", "PP2"}:
        if any(k in subj for k in ("language", "math", "environmental")):
            return 5
        if "creative" in subj:
            return 6
        return 3
    if grade in {"Grade 1", "Grade 2", "Grade 3"}:
        if "english" in subj or "math" in subj:
            return 5
        if "kiswahili" in subj or "environmental" in subj:
            return 4
        if "creative" in subj:
            return 7
        if "indigenous" in subj:
            return 2
        return 3
    if grade in {"Grade 4", "Grade 5", "Grade 6"}:
        if "english" in subj or "math" in subj:
            return 5
        if "creative" in subj:
            return 6
        if any(k in subj for k in ("kiswahili", "science", "agriculture")):
            return 4
        return 3
    if grade in {"Grade 7", "Grade 8", "Grade 9"}:
        if any(k in subj for k in ("english", "math", "integrated science", "creative")):
            return 5
        return 4
    if "csl" in subj or "community service" in subj:
        return 3
    return 5

# ==============================================================================
# 4. IDEMPOTENT DATABASE MIGRATIONS (CURRICULUM BANK & TEACHER PROFILES)
# ==============================================================================
def migrate_legacy_cbc_rationalization(conn) -> None:
    merges = [
        (("PP1", "PP2"), ("Psychomotor and Creative Activities", "Art and Craft", "Music"), "Creative Activities"),
        (("PP1", "PP2"), ("CRE", "IRE", "HRE", "Religious Education"), "Religious Education (CRE/IRE/HRE)"),
        (("Grade 1", "Grade 2", "Grade 3"), ("Hygiene and Nutrition", "Hygiene and Nutrition Activities"), "Environmental Activities"),
        (("Grade 1", "Grade 2", "Grade 3"), ("Movement and Creative Activities", "Art and Craft", "Music", "Physical and Health Education"), "Creative Activities"),
        (("Grade 1", "Grade 2", "Grade 3"), ("English Activities",), "English"),
        (("Grade 1", "Grade 2", "Grade 3"), ("Kiswahili Activities", "Kiswahili", "Kenya Sign Language"), "Kiswahili / KSL"),
        (("Grade 1", "Grade 2", "Grade 3"), ("Mathematical Activities",), "Mathematics"),
        (("Grade 1", "Grade 2", "Grade 3"), ("CRE", "IRE", "HRE", "Religious Education"), "Religious Education (CRE/IRE/HRE)"),
        (("Grade 4", "Grade 5", "Grade 6"), ("Agriculture", "Home Science"), "Agriculture and Nutrition"),
        (("Grade 4", "Grade 5", "Grade 6"), ("Art and Craft", "Music", "Physical and Health Education", "Physical Education"), "Creative Arts"),
        (("Grade 4", "Grade 5", "Grade 6"), ("Kiswahili", "Kenya Sign Language"), "Kiswahili / KSL"),
        (("Grade 4", "Grade 5", "Grade 6"), ("CRE", "IRE", "HRE", "Religious Education"), "Religious Education (CRE/IRE/HRE)"),
        (("Grade 7", "Grade 8", "Grade 9"), ("Agriculture", "Home Science"), "Agriculture and Nutrition"),
        (("Grade 7", "Grade 8", "Grade 9"), ("Computer Studies", "Business Studies", "Pre-Technical and Pre-Career Education"), "Pre-Technical Studies"),
        (("Grade 7", "Grade 8", "Grade 9"), ("Health Education",), "Integrated Science"),
        (("Grade 7", "Grade 8", "Grade 9"), ("Life Skills Education", "Life Skills"), "Social Studies"),
        (("Grade 7", "Grade 8", "Grade 9"), ("Visual Arts", "Performing Arts", "Physical Education and Sports", "Sports and Physical Education"), "Creative Arts and Sports"),
        (("Grade 7", "Grade 8", "Grade 9"), ("Kiswahili", "Kenya Sign Language"), "Kiswahili / KSL"),
        (("Grade 7", "Grade 8", "Grade 9"), ("CRE", "IRE", "HRE", "Religious Education"), "Religious Education (CRE/IRE/HRE)"),
    ]

    with conn.cursor() as cur:
        for grades, legacy_areas, new_area in merges:
            cur.execute(
                """
                DELETE FROM cbe_curriculum_bank old_r
                USING cbe_curriculum_bank new_r
                WHERE COALESCE(old_r.curriculum, 'CBC / CBE') = 'CBC / CBE'
                  AND COALESCE(new_r.curriculum, 'CBC / CBE') = 'CBC / CBE'
                  AND old_r.grade = ANY(%s)
                  AND new_r.grade = old_r.grade
                  AND old_r.learning_area = ANY(%s)
                  AND new_r.learning_area = %s
                  AND old_r.strand = new_r.strand
                  AND old_r.sub_strand = new_r.sub_strand;
                """,
                (list(grades), list(legacy_areas), new_area),
            )
            cur.execute(
                """
                DELETE FROM cbe_curriculum_bank a
                USING cbe_curriculum_bank b
                WHERE a.id > b.id
                  AND COALESCE(a.curriculum, 'CBC / CBE') = 'CBC / CBE'
                  AND COALESCE(b.curriculum, 'CBC / CBE') = 'CBC / CBE'
                  AND a.grade = ANY(%s)
                  AND b.grade = a.grade
                  AND a.learning_area = ANY(%s)
                  AND b.learning_area = ANY(%s)
                  AND a.strand = b.strand
                  AND a.sub_strand = b.sub_strand;
                """,
                (list(grades), list(legacy_areas), list(legacy_areas)),
            )
            cur.execute(
                """
                UPDATE cbe_curriculum_bank
                SET learning_area = %s
                WHERE COALESCE(curriculum, 'CBC / CBE') = 'CBC / CBE'
                  AND grade = ANY(%s)
                  AND learning_area = ANY(%s);
                """,
                (new_area, list(grades), list(legacy_areas)),
            )

        cur.execute(
            """
            DELETE FROM cbe_curriculum_bank
            WHERE COALESCE(curriculum, 'CBC / CBE') = 'CBC / CBE'
              AND grade IN ('Grade 7', 'Grade 8', 'Grade 9')
              AND learning_area IN ('French', 'German', 'Arabic', 'Mandarin', 'Mandarin Chinese', 'Indigenous Languages');
            """
        )

def migrate_teacher_assigned_areas(conn) -> None:
    pp_grades = {"PP1", "PP2"}
    lower_primary = {"Grade 1", "Grade 2", "Grade 3"}
    upper_primary = {"Grade 4", "Grade 5", "Grade 6"}
    junior_school = {"Grade 7", "Grade 8", "Grade 9"}
    senior_or_844 = {"Grade 10", "Grade 11", "Grade 12", "Form 3", "Form 4"}

    pp_map = {
        "Psychomotor and Creative Activities": "Creative Activities",
        "Art and Craft": "Creative Activities",
        "Music": "Creative Activities",
        "CRE": "Religious Education (CRE/IRE/HRE)",
        "IRE": "Religious Education (CRE/IRE/HRE)",
        "HRE": "Religious Education (CRE/IRE/HRE)",
        "Religious Education": "Religious Education (CRE/IRE/HRE)",
    }
    lp_map = {
        "Hygiene and Nutrition": "Environmental Activities",
        "Hygiene and Nutrition Activities": "Environmental Activities",
        "Movement and Creative Activities": "Creative Activities",
        "Art and Craft": "Creative Activities",
        "Music": "Creative Activities",
        "Physical and Health Education": "Creative Activities",
        "English Activities": "English",
        "Kiswahili Activities": "Kiswahili / KSL",
        "Kiswahili": "Kiswahili / KSL",
        "Kenya Sign Language": "Kiswahili / KSL",
        "Mathematical Activities": "Mathematics",
        "CRE": "Religious Education (CRE/IRE/HRE)",
        "IRE": "Religious Education (CRE/IRE/HRE)",
        "HRE": "Religious Education (CRE/IRE/HRE)",
        "Religious Education": "Religious Education (CRE/IRE/HRE)",
    }
    up_map = {
        "Agriculture": "Agriculture and Nutrition",
        "Home Science": "Agriculture and Nutrition",
        "Art and Craft": "Creative Arts",
        "Music": "Creative Arts",
        "Physical and Health Education": "Creative Arts",
        "Physical Education": "Creative Arts",
        "Kiswahili": "Kiswahili / KSL",
        "Kenya Sign Language": "Kiswahili / KSL",
        "CRE": "Religious Education (CRE/IRE/HRE)",
        "IRE": "Religious Education (CRE/IRE/HRE)",
        "HRE": "Religious Education (CRE/IRE/HRE)",
        "Religious Education": "Religious Education (CRE/IRE/HRE)",
    }
    js_map = {
        "Agriculture": "Agriculture and Nutrition",
        "Home Science": "Agriculture and Nutrition",
        "Computer Studies": "Pre-Technical Studies",
        "Business Studies": "Pre-Technical Studies",
        "Pre-Technical and Pre-Career Education": "Pre-Technical Studies",
        "Health Education": "Integrated Science",
        "Life Skills Education": "Social Studies",
        "Life Skills": "Social Studies",
        "Visual Arts": "Creative Arts and Sports",
        "Performing Arts": "Creative Arts and Sports",
        "Physical Education and Sports": "Creative Arts and Sports",
        "Sports and Physical Education": "Creative Arts and Sports",
        "Kiswahili": "Kiswahili / KSL",
        "Kenya Sign Language": "Kiswahili / KSL",
        "CRE": "Religious Education (CRE/IRE/HRE)",
        "IRE": "Religious Education (CRE/IRE/HRE)",
        "HRE": "Religious Education (CRE/IRE/HRE)",
        "Religious Education": "Religious Education (CRE/IRE/HRE)",
    }
    senior_standalone = {"Agriculture", "Home Science", "Computer Studies", "Business Studies", "Kiswahili", "Kenya Sign Language"}

    with conn.cursor() as cur:
        cur.execute("SELECT id, assigned_grades, assigned_learning_areas FROM cbe_teachers WHERE COALESCE(assigned_learning_areas, '') <> '';")
        for t in cur.fetchall():
            raw_grades = [g.strip() for g in (t["assigned_grades"] or "").split(",") if g.strip()]
            raw_areas = [a.strip() for a in (t["assigned_learning_areas"] or "").split(",") if a.strip()]
            if not raw_areas:
                continue

            grade_set = set(raw_grades)
            teaches_senior = bool(grade_set & senior_or_844)
            active_map = {}
            if not grade_set or (grade_set & pp_grades):
                active_map.update(pp_map)
            if not grade_set or (grade_set & lower_primary):
                active_map.update(lp_map)
            if not grade_set or (grade_set & upper_primary):
                active_map.update(up_map)
            if not grade_set or (grade_set & junior_school):
                active_map.update(js_map)

            updated_areas = []
            for area in raw_areas:
                mapped = active_map.get(area)
                if mapped:
                    if teaches_senior and area in senior_standalone and area not in updated_areas:
                        updated_areas.append(area)
                    if mapped not in updated_areas:
                        updated_areas.append(mapped)
                elif area not in updated_areas:
                    updated_areas.append(area)

            new_csv = ", ".join(updated_areas)
            if new_csv != (t["assigned_learning_areas"] or "").strip():
                cur.execute("UPDATE cbe_teachers SET assigned_learning_areas = %s WHERE id = %s;", (new_csv, t["id"]))
# ==============================================================================
# 5. EXPANDED KICD-ALIGNED CURRICULUM TEMPLATES & SEEDER
# ==============================================================================
def _build_default_starter_entries() -> list[tuple]:
    rows = []

    # Grade-specific KICD curriculum templates
    grade_subject_templates = {
        ("Grade 10", "Chemistry"): [
            (
                1,
                "1.0 Inorganic Chemistry",
                "1.1 Introduction to Chemistry",
                "explain the meaning and branches of Chemistry, identify career opportunities, and evaluate effects of drug and substance abuse.",
                "How does Chemistry contribute to national development and everyday life?",
                "Learners discuss branches of Chemistry, research career pathways, and analyze case studies on drug and substance abuse.",
                "KICD Senior School Chemistry Design, charts, digital devices, career brochures",
                "KICD Grade 10 Chemistry Curriculum Design",
                "Oral questions, group presentation, written quiz",
            ),
            (
                2,
                "1.0 Inorganic Chemistry",
                "1.2 The Atom",
                "describe the structure of the atom, calculate relative atomic mass from isotopic data, and write s and p electron configurations for elements 1-20.",
                "How does atomic structure determine the identity and properties of an element?",
                "Learners construct atomic models, calculate RAM from given isotope abundances, and write s and p configurations.",
                "Atomic model kits, periodic table charts, worksheets",
                "KICD Grade 10 Chemistry Curriculum Design",
                "Written calculations, structured assignment",
            ),
            (
                3,
                "1.0 Inorganic Chemistry",
                "1.3 The Periodic Table",
                "relate electron arrangement to group and period, predict ion formation, derive chemical formulae, and balance chemical equations.",
                "How does the Periodic Table organize elements and predict chemical reactions?",
                "Learners locate elements in groups and periods, derive formulae of binary/polyatomic compounds, and balance equations.",
                "Modern Periodic Table charts, valency cards, manila papers",
                "KICD Grade 10 Chemistry Curriculum Design",
                "Written exercise, peer assessment, topical CAT",
            ),
            (
                4,
                "1.0 Inorganic Chemistry",
                "1.4 Chemical Bonding",
                "explain ionic, covalent, dative, and metallic bonding and relate giant and simple structures to physical properties.",
                "Why do substances have different melting points, hardness, and electrical conductivity?",
                "Learners draw dot-and-cross diagrams and test electrical conductivity and solubility of ionic, molecular, and metallic substances.",
                "Dot-and-cross templates, dry cells, bulbs, graphite, NaCl, wax, metals",
                "KICD Grade 10 Chemistry Curriculum Design",
                "Practical observation, lab report, written test",
            ),
            (
                5,
                "1.0 Inorganic Chemistry",
                "1.5 Periodicity",
                "describe physical and chemical trends across Period 3 and down Groups I, II, VII, and VIII, and prepare chlorine gas safely.",
                "How do properties of elements change across a period and down a group?",
                "Learners observe reactions of Group I/II metals with water/air, displacement reactions of halogens, and fume-hood preparation of chlorine.",
                "Sodium/calcium/magnesium samples, halide solutions, fume chamber, charts",
                "KICD Grade 10 Chemistry Curriculum Design",
                "Practical checklist, lab report, written exam",
            ),
            (
                6,
                "2.0 Physical Chemistry",
                "2.1 Acids and Bases",
                "distinguish strong and weak acids/bases using indicators and conductivity, and investigate reactions of acids with metals, bases, and carbonates.",
                "How can we differentiate strong acids and bases from weak ones in the laboratory?",
                "Learners test solutions with universal indicator/pH meters, compare brightness of bulbs in circuit tests, and test gas evolution with metals/carbonates.",
                "HCl, ethanoic acid, NaOH, ammonia solution, universal indicator, pH meter, Mg ribbon, CaCO3",
                "KICD Grade 10 Chemistry Curriculum Design",
                "Practical assessment, oral questions, written quiz",
            ),
            (
                7,
                "2.0 Physical Chemistry",
                "2.2 Introduction to Salts",
                "classify salts, prepare soluble and insoluble salts, investigate hygroscopic/deliquescent/efflorescent behaviour, and assess impacts of inorganic fertilizers.",
                "How are different salts prepared and what is their impact on the environment?",
                "Learners prepare salts by neutralization, reaction with metals/carbonates, and precipitation; observe salts exposed to air; and discuss fertilizer runoff.",
                "Dilute acids, CuO, NaOH, Pb(NO3)2, KI, evaporating dishes, filter funnels, anhydrous CaCl2",
                "KICD Grade 10 Chemistry Curriculum Design",
                "Practical rubric, lab report, end-term exam",
            ),
            (
                8,
                "3.0 Organic Chemistry",
                "3.1 Foundations of Organic Chemistry",
                "explain the unique bonding nature of carbon (catenation and tetravalency) and identify common organic compounds in daily life.",
                "Why is carbon able to form millions of diverse organic compounds?",
                "Learners use molecular model kits to build carbon chains/rings and classify everyday organic materials (fuels, plastics, foods).",
                "Molecular model kits, samples of organic products, charts",
                "KICD Grade 10 Chemistry Curriculum Design",
                "Model construction checklist, written exercise",
            ),
        ],
    }

    # Subject-wide KICD templates for PP1-Grade 9
    subject_templates = {
        "Mathematics": [
            (1, "Numbers", "Whole Numbers & Place Value", "identify place value and total value of digits in whole numbers.", "How do we use place value in daily life?", "Learners use place value charts and number cards to read and write numbers.", "Place value charts, abacus, number cards", "KICD Rationalized Mathematics Design", "Written exercise, oral questions"),
            (2, "Numbers", "Addition and Subtraction", "add and subtract whole numbers accurately in real-life contexts.", "How do addition and subtraction help us solve everyday problems?", "Learners work in groups to solve word problems involving addition and subtraction.", "Counters, number lines, workbooks", "KICD Rationalized Mathematics Design", "Observation, written test"),
            (3, "Measurement", "Length, Mass and Capacity", "estimate and measure length, mass, and capacity using standard units.", "Why do we use standard units of measurement?", "Learners measure classroom objects using metre rules, beam balances, and graduated containers.", "Metre rules, weighing scales, measuring cylinders", "KICD Rationalized Mathematics Design", "Practical task, checklist"),
            (4, "Geometry", "Lines, Angles and Plane Figures", "identify and draw different types of lines, angles, and 2D shapes.", "Where do we see geometric shapes in our environment?", "Learners trace, cut out, and classify plane figures and measure angles using protractors.", "Geometrical sets, cut-out shapes, charts", "KICD Rationalized Mathematics Design", "Portfolio, written exercise"),
        ],
        "Integrated Science": [
            (1, "Scientific Investigation", "Introduction to Integrated Science & Lab Safety", "explain the components of Integrated Science and observe laboratory safety rules.", "Why is safety important when working in a science laboratory?", "Learners tour the laboratory, identify hazard symbols, and role-play safety procedures.", "Hazard symbol charts, lab apparatus, first aid kit", "KICD Junior School Integrated Science Design", "Oral questions, observation checklist"),
            (2, "Mixtures, Elements and Compounds", "Separation of Mixtures", "separate different types of mixtures using appropriate physical methods.", "How can we obtain pure substances from mixtures?", "Learners carry out filtration, decantation, distillation, and chromatography experiments.", "Filter paper, funnels, beakers, magnets, chromatography paper", "KICD Junior School Integrated Science Design", "Practical assessment, lab report"),
            (3, "Living Things and Their Environment", "Human Reproductive & Excretory Systems", "describe the structure and functions of human excretory organs and promote healthy habits.", "How does the human body remove metabolic waste?", "Learners observe models/charts of the skin and urinary system and discuss healthy lifestyle habits.", "Anatomical charts, models, digital simulations", "KICD Junior School Integrated Science Design", "Written quiz, group presentation"),
            (4, "Force and Energy", "Forms of Energy & Energy Transformation", "demonstrate energy transformations in everyday appliances and devices.", "How does energy change from one form to another?", "Learners set up simple electric circuits and observe energy changes in bulbs, buzzers, and motors.", "Dry cells, connecting wires, bulbs, solar panels", "KICD Junior School Integrated Science Design", "Practical demonstration, rubric"),
        ],
        "Agriculture and Nutrition": [
            (1, "Conservation of Resources", "Soil Conservation & Water Harvesting", "identify methods of conserving soil and harvesting rainwater for domestic and farm use.", "How can we prevent soil erosion and conserve water at school and home?", "Learners construct simple terraces/mulching beds and inspect school water harvesting gutters.", "Jembes, mulching grass, watering cans, charts", "KICD Rationalized Agriculture & Nutrition Design", "Project work, observation"),
            (2, "Food Production Processes", "Crop Establishment & Kitchen Gardening", "establish and manage a small vegetable plot or container garden.", "How do we prepare a seedbed and care for growing crops?", "Learners prepare nursery beds/containers, sow seeds, water, and weed crops.", "Seeds, containers, organic manure, garden tools", "KICD Rationalized Agriculture & Nutrition Design", "Practical project, portfolio"),
            (3, "Hygiene Practices", "Personal, Food and Kitchen Hygiene", "practise proper food handling, storage, and kitchen hygiene to prevent foodborne illnesses.", "Why is hygiene essential during food preparation and storage?", "Learners demonstrate handwashing, cleaning kitchen surfaces, and safe food preservation.", "Cleaning detergents, food storage containers, charts", "KICD Rationalized Agriculture & Nutrition Design", "Observation checklist, oral Q&A"),
            (4, "Production Techniques", "Nutritious Meal Planning & Preparation", "plan and prepare a balanced meal using locally available foods.", "What makes a meal balanced and nutritious?", "Learners group local foods into energy-giving, body-building, and protective foods and prepare a simple dish.", "Locally available foodstuffs, cooking utensils, recipe cards", "KICD Rationalized Agriculture & Nutrition Design", "Practical assessment, rubric"),
        ],
        "Pre-Technical Studies": [
            (1, "Foundations of Pre-Technical Studies", "Safety in the Work Environment", "identify potential hazards and observe safety rules in workshops and computer labs.", "How do we ensure personal and equipment safety in a technical workspace?", "Learners inspect workshop tools, PPE, and fire extinguishers and demonstrate safe handling.", "PPE (goggles, gloves), safety charts, workshop tools", "KICD Junior School Pre-Technical Studies Design", "Observation checklist, oral review"),
            (2, "Communication in Pre-Technical Studies", "Technical Drawing & Sketching", "draw basic geometric constructions and freehand isometric sketches.", "How do engineers and designers communicate ideas visually?", "Learners use drawing boards, T-squares, and set squares to construct lines, angles, and blocks.", "Drawing boards, T-squares, set squares, pencils", "KICD Junior School Pre-Technical Studies Design", "Drawing portfolio, rubric"),
            (3, "Computer Studies & Digital Literacy", "Computer Hardware, Software & Digital Citizenship", "classify computer hardware components and practise responsible online behaviour.", "How do hardware and software work together to process information?", "Learners assemble/identify system unit parts and discuss cyber safety and data protection.", "Desktop computers, peripheral devices, projector", "KICD Junior School Pre-Technical Studies Design", "Practical task, written quiz"),
            (4, "Entrepreneurship & Business Studies", "Entrepreneurship, Money & Financial Literacy", "explain qualities of an entrepreneur and prepare a simple personal or business budget.", "How does budgeting promote financial success?", "Learners role-play business scenarios and draft simple income and expenditure budgets.", "Sample budgets, Kenyan currency specimens, case studies", "KICD Junior School Pre-Technical Studies Design", "Group presentation, written exercise"),
        ],
        "Creative Arts and Sports": [
            (1, "Foundations of Creative Arts and Sports", "Elements of Visual Arts, Music and Movement", "identify basic elements of art, rhythm, and physical fitness.", "How do visual arts, music, and sports complement each other?", "Learners explore line, colour, beat, and warm-up routines through integrated group activities.", "Drawing materials, percussion instruments, whistles, balls", "KICD Rationalized Creative Arts & Sports Design", "Observation, practical performance"),
            (2, "Creating and Performing", "Drawing, Painting & Craftwork", "create expressive artworks using shading, colour mixing, and locally available materials.", "How can we use local materials to create functional and aesthetic art?", "Learners sketch still-life compositions and weave/mould decorative crafts.", "Pencils, paints, brushes, clay, sisal/reeds", "KICD Rationalized Creative Arts & Sports Design", "Artwork portfolio, rubric"),
            (3, "Creating and Performing", "Kenyan Folk Songs, Dance & Descant Recorder", "perform indigenous Kenyan folk songs/dances and play simple melodies on a descant recorder.", "How do folk songs and dances preserve Kenyan cultural heritage?", "Learners rehearse traditional songs with accompaniment and practise recorder fingerings.", "Descant recorders, drums, kayamba, audio recordings", "KICD Rationalized Creative Arts & Sports Design", "Performance rubric, peer review"),
            (4, "Sports and Physical Fitness", "Athletics, Ball Games & First Aid", "demonstrate correct techniques in track/field events and team ball games while observing safety.", "How do sports promote teamwork and physical wellness?", "Learners practise relay baton exchange, dribbling/passing skills, and basic sports first aid.", "Track cones, batons, footballs/netballs, first aid kit", "KICD Rationalized Creative Arts & Sports Design", "Practical skills checklist"),
        ],
    }

    for grade, subjects in CBC_LEVEL_SUBJECT_MAP.items():
        for subj in subjects:
            cc_val = get_subject_cc_values_pcis(subj)
            matched_tpl = grade_subject_templates.get((grade, subj))

            if not matched_tpl:
                for tpl_key, tpl_list in subject_templates.items():
                    if tpl_key.lower() == subj.lower():
                        matched_tpl = tpl_list
                        break

            if matched_tpl:
                for seq, strand, sub_strand, outcome_tail, kiq, exp, res, cb1, assess in matched_tpl:
                    rows.append((
                        "CBC / CBE",
                        grade,
                        subj,
                        seq,
                        strand,
                        sub_strand,
                        f"By the end of the lesson, the learner should be able to:\na) {outcome_tail}",
                        kiq,
                        exp,
                        cc_val,
                        res,
                        cb1,
                        "",
                        "",
                        "",
                        assess,
                    ))
            else:
                generic_units = [
                    (1, f"Foundations of {subj}", f"Introduction & Core Concepts in {subj}", f"identify key concepts and apply foundational skills in {subj} in everyday life."),
                    (2, f"Core Skills in {subj}", f"Guided Practice & Application", f"demonstrate practical competence and problem-solving in {subj}."),
                    (3, f"Communication & Collaboration in {subj}", f"Interactive Group Tasks & Projects", f"collaborate with peers to complete structured activities in {subj}."),
                    (4, f"Consolidation & Assessment in {subj}", f"Review, Extended Practice & Reflection", f"evaluate own progress and apply {subj} competencies to real-world situations."),
                ]
                for seq, strand, sub_strand, outcome_tail in generic_units:
                    rows.append((
                        "CBC / CBE",
                        grade,
                        subj,
                        seq,
                        strand,
                        sub_strand,
                        f"By the end of the lesson, the learner should be able to:\na) {outcome_tail}",
                        f"How do we apply {sub_strand.lower()} in our daily lives?",
                        f"Learners engage in guided discovery, group discussions, and hands-on tasks on {sub_strand.lower()}.",
                        cc_val,
                        "KICD Curriculum Design, approved coursebooks, charts, digital devices",
                        f"KICD Rationalized {grade} {subj} Design",
                        "",
                        "",
                        "",
                        "Observation, oral questions, written exercise, rubric",
                    ))

    # 8-4-4 Form 3 & Form 4 starter entries
    for form in ("Form 3", "Form 4"):
        for subj in EIGHT_FOUR_FOUR_SECONDARY_SUBJECTS:
            cc_val = get_subject_cc_values_pcis(subj)
            units_844 = [
                (1, f"{form} {subj} - Unit 1", "Core Concepts & Principles", f"define and explain foundational principles in {form} {subj}."),
                (2, f"{form} {subj} - Unit 2", "Analytical & Practical Applications", f"apply {form} {subj} concepts to solve structured and essay problems."),
                (3, f"{form} {subj} - Unit 3", "Advanced Topics & Synthesis", f"analyse complex scenarios and complete practical/project tasks in {subj}."),
                (4, f"{form} {subj} - Unit 4", "KCSE Revision & Exam Preparation", f"synthesize {form} {subj} topics and answer KCSE-style questions accurately."),
            ]
            for seq, strand, sub_strand, outcome_tail in units_844:
                rows.append((
                    "8-4-4",
                    form,
                    subj,
                    seq,
                    strand,
                    sub_strand,
                    f"By the end of the lesson, the learner should be able to:\na) {outcome_tail}",
                    f"What are the key principles under {sub_strand.lower()}?",
                    f"Teacher explanation, class discussion, worked examples, and structured exercises on {sub_strand.lower()}.",
                    cc_val,
                    "KIE/KICD Secondary Syllabus, approved textbooks, past KCSE papers, charts",
                    f"KIE/KICD {form} {subj} Coursebook",
                    "",
                    "",
                    "",
                    "Oral questions, written assignments, topical CAT",
                ))

    return rows

def seed_all_syllabus_entries(conn) -> None:
    """
    1. Migrates legacy un-rationalized CBC rows in `cbe_curriculum_bank`.
    2. Migrates legacy subject names in `cbe_teachers.assigned_learning_areas`.
    3. Seeds baseline KICD-rationalized CBC (PP1-Grade 12) and 8-4-4 (Form 3-4) entries.
    """
    migrate_legacy_cbc_rationalization(conn)
    migrate_teacher_assigned_areas(conn)

    entries = _build_default_starter_entries()
    with conn.cursor() as cur:
        cur.execute(
            """
            DELETE FROM cbe_curriculum_bank
            WHERE learning_area ILIKE 'Chemistry'
              AND (strand ILIKE '%%Stoichiometry%%' OR sub_strand ILIKE '%%Stoichiometry%%');
            """
        )

        execute_values(
            cur,
            """
            INSERT INTO cbe_curriculum_bank (
                curriculum, grade, learning_area, seq_order, strand, sub_strand,
                learning_outcomes, key_inquiry_q, learning_experiences,
                core_comp_values_pcis, learning_resources,
                coursebook_1, coursebook_2, coursebook_3, reference_pages,
                assessment_methods
            ) VALUES %s
            ON CONFLICT (curriculum, grade, learning_area, strand, sub_strand) DO NOTHING;
            """,
            entries,
        )
    conn.commit()
