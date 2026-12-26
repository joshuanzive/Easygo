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
    "literature": "Competencies: Communication and collaboration, Critical thinking, Creativity and imagination | Values: Empathy, Respect, Integrity | PCIs: Social cohesion, Human rights",
    "fasihi": "Competencies: Communication and collaboration, Critical thinking, Creativity and imagination | Values: Patriotism, Respect, Unity | PCIs: Cultural heritage, Social cohesion",
    "french": "Competencies: Communication and collaboration, Citizenship, Digital literacy | Values: Respect, Unity, Peace | PCIs: Global citizenship, Cultural diversity",
    "german": "Competencies: Communication and collaboration, Citizenship, Digital literacy | Values: Respect, Unity, Peace | PCIs: Global citizenship, Cultural diversity",
    "arabic": "Competencies: Communication and collaboration, Citizenship, Digital literacy | Values: Respect, Unity, Peace | PCIs: Global citizenship, Cultural diversity",
    "mandarin": "Competencies: Communication and collaboration, Citizenship, Digital literacy | Values: Respect, Unity, Peace | PCIs: Global citizenship, Cultural diversity",
    "science": "Competencies: Critical thinking and problem solving, Creativity and imagination, Digital literacy | Values: Responsibility, Integrity, Love | PCIs: Environmental conservation, Health education",
    "biology": "Competencies: Critical thinking and problem solving, Self-efficacy, Digital literacy | Values: Responsibility, Respect, Integrity | PCIs: Health education, Environmental conservation",
    "chemistry": "Competencies: Critical thinking and problem solving, Learning to learn, Digital literacy | Values: Responsibility, Integrity, Unity | PCIs: Environmental conservation, Safety and security",
    "physics": "Competencies: Critical thinking and problem solving, Creativity and imagination, Digital literacy | Values: Responsibility, Integrity, Patriotism | PCIs: Disaster risk reduction, Safety",
    "agriculture": "Competencies: Creativity and imagination, Critical thinking, Self-efficacy | Values: Responsibility, Unity, Patriotism | PCIs: Food security, Environmental conservation, Health and nutrition",
    "home science": "Competencies: Creativity and imagination, Self-efficacy, Critical thinking | Values: Responsibility, Love, Integrity | PCIs: Health and nutrition, Consumer education, Hygiene",
    "pre-technical": "Competencies: Creativity and imagination, Critical thinking, Digital literacy | Values: Responsibility, Integrity, Unity | PCIs: Safety and security, Financial literacy, Career guidance",
    "computer": "Competencies: Digital literacy, Critical thinking and problem solving, Creativity | Values: Integrity, Responsibility | PCIs: Cyber safety, Technological innovation",
    "building": "Competencies: Creativity and imagination, Critical thinking, Self-efficacy | Values: Responsibility, Integrity, Unity | PCIs: Occupational safety, Environmental conservation",
    "electricity": "Competencies: Critical thinking and problem solving, Digital literacy, Self-efficacy | Values: Responsibility, Integrity | PCIs: Electrical safety, Energy conservation",
    "electronics": "Competencies: Digital literacy, Critical thinking and problem solving, Creativity | Values: Responsibility, Integrity | PCIs: E-waste management, Safety",
    "metalwork": "Competencies: Creativity and imagination, Critical thinking, Self-efficacy | Values: Responsibility, Integrity, Unity | PCIs: Workshop safety, Entrepreneurship",
    "woodwork": "Competencies: Creativity and imagination, Critical thinking, Self-efficacy | Values: Responsibility, Integrity, Unity | PCIs: Forest conservation, Workshop safety",
    "aviation": "Competencies: Critical thinking and problem solving, Digital literacy, Self-efficacy | Values: Responsibility, Integrity, Patriotism | PCIs: Aviation safety, Technological innovation",
    "power mechanics": "Competencies: Critical thinking and problem solving, Creativity, Self-efficacy | Values: Responsibility, Integrity | PCIs: Road safety, Environmental pollution control",
    "social studies": "Competencies: Citizenship, Critical thinking, Communication and collaboration | Values: Patriotism, Peace, Social justice, Unity | PCIs: Human rights, Governance, Environmental conservation",
    "history": "Competencies: Citizenship, Critical thinking, Communication and collaboration | Values: Patriotism, Peace, Unity, Social justice | PCIs: Governance, National cohesion",
    "geography": "Competencies: Critical thinking, Digital literacy, Citizenship | Values: Responsibility, Patriotism, Unity | PCIs: Climate change, Environmental conservation, Disaster risk reduction",
    "business": "Competencies: Critical thinking, Self-efficacy, Digital literacy | Values: Integrity, Responsibility, Patriotism | PCIs: Financial literacy, Consumer protection, Entrepreneurship",
    "religious": "Competencies: Self-efficacy, Citizenship, Communication and collaboration | Values: Love, Peace, Unity, Integrity, Respect | PCIs: Moral values, Social cohesion, Life skills",
    "creative": "Competencies: Creativity and imagination, Self-efficacy, Communication and collaboration | Values: Respect, Unity, Patriotism, Love | PCIs: Talent development, Cultural heritage, Health and wellness",
    "fine arts": "Competencies: Creativity and imagination, Self-efficacy, Digital literacy | Values: Respect, Patriotism, Integrity | PCIs: Cultural heritage, Entrepreneurship",
    "music": "Competencies: Creativity and imagination, Communication and collaboration, Self-efficacy | Values: Unity, Patriotism, Respect | PCIs: Cultural heritage, Social cohesion",
    "theatre": "Competencies: Communication and collaboration, Creativity and imagination, Self-efficacy | Values: Respect, Unity, Empathy | PCIs: Social cohesion, Life skills",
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
from psycopg2.extras import execute_values

# ==============================================================================
# 1. SUBJECT MAPPINGS (CBC PP1 - GRADE 12 & 8-4-4)
# ==============================================================================
CBC_LEVEL_SUBJECT_MAP = {
    # Early Years: Pre-Primary (PP1 - PP2)
    "PP1": [
        "Language Activities",
        "Mathematical Activities",
        "Environmental Activities",
        "Psychomotor and Creative Activities",
        "Religious Education Activities (CRE/IRE/HRE)",
    ],
    "PP2": [
        "Language Activities",
        "Mathematical Activities",
        "Environmental Activities",
        "Psychomotor and Creative Activities",
        "Religious Education Activities (CRE/IRE/HRE)",
    ],
    # Lower Primary (Grades 1 - 3)
    "Grade 1": [
        "Indigenous Language Activities",
        "Kiswahili Language Activities",
        "English Language Activities",
        "Mathematical Activities",
        "Environmental Activities",
        "Religious Education Activities (CRE/IRE/HRE)",
        "Creative Activities",
    ],
    "Grade 2": [
        "Indigenous Language Activities",
        "Kiswahili Language Activities",
        "English Language Activities",
        "Mathematical Activities",
        "Environmental Activities",
        "Religious Education Activities (CRE/IRE/HRE)",
        "Creative Activities",
    ],
    "Grade 3": [
        "Indigenous Language Activities",
        "Kiswahili Language Activities",
        "English Language Activities",
        "Mathematical Activities",
        "Environmental Activities",
        "Religious Education Activities (CRE/IRE/HRE)",
        "Creative Activities",
    ],
    # Upper Primary (Grades 4 - 6)
    "Grade 4": [
        "English",
        "Kiswahili",
        "Mathematics",
        "Science and Technology",
        "Social Studies",
        "Agriculture and Nutrition",
        "Creative Arts",
        "Christian Religious Education (CRE)",
        "Islamic Religious Education (IRE)",
        "Hindu Religious Education (HRE)",
    ],
    "Grade 5": [
        "English",
        "Kiswahili",
        "Mathematics",
        "Science and Technology",
        "Social Studies",
        "Agriculture and Nutrition",
        "Creative Arts",
        "Christian Religious Education (CRE)",
        "Islamic Religious Education (IRE)",
        "Hindu Religious Education (HRE)",
    ],
    "Grade 6": [
        "English",
        "Kiswahili",
        "Mathematics",
        "Science and Technology",
        "Social Studies",
        "Agriculture and Nutrition",
        "Creative Arts",
        "Christian Religious Education (CRE)",
        "Islamic Religious Education (IRE)",
        "Hindu Religious Education (HRE)",
    ],
    # Junior School (Grades 7 - 9)
    "Grade 7": [
        "English",
        "Kiswahili",
        "Mathematics",
        "Integrated Science",
        "Social Studies",
        "Pre-Technical Studies",
        "Agriculture and Nutrition",
        "Creative Arts and Sports",
        "Christian Religious Education (CRE)",
        "Islamic Religious Education (IRE)",
        "Hindu Religious Education (HRE)",
    ],
    "Grade 8": [
        "English",
        "Kiswahili",
        "Mathematics",
        "Integrated Science",
        "Social Studies",
        "Pre-Technical Studies",
        "Agriculture and Nutrition",
        "Creative Arts and Sports",
        "Christian Religious Education (CRE)",
        "Islamic Religious Education (IRE)",
        "Hindu Religious Education (HRE)",
    ],
    "Grade 9": [
        "English",
        "Kiswahili",
        "Mathematics",
        "Integrated Science",
        "Social Studies",
        "Pre-Technical Studies",
        "Agriculture and Nutrition",
        "Creative Arts and Sports",
        "Christian Religious Education (CRE)",
        "Islamic Religious Education (IRE)",
        "Hindu Religious Education (HRE)",
    ],
    # Senior School (Grades 10 - 12) - Expanded in Part 2B
    "Grade 10": ["English", "Kiswahili", "Mathematics", "Biology", "Chemistry", "Physics", "History and Citizenship", "Geography", "Business Studies", "Computer Studies"],
    "Grade 11": ["English", "Kiswahili", "Mathematics", "Biology", "Chemistry", "Physics", "History and Citizenship", "Geography", "Business Studies", "Computer Studies"],
    "Grade 12": ["English", "Kiswahili", "Mathematics", "Biology", "Chemistry", "Physics", "History and Citizenship", "Geography", "Business Studies", "Computer Studies"],
}

EIGHT_FOUR_FOUR_PRIMARY_SUBJECTS = [
    "Mathematics", "English", "Kiswahili", "Science", "Social Studies", "CRE", "IRE"
]

EIGHT_FOUR_FOUR_SECONDARY_SUBJECTS = [
    "Mathematics", "English", "Kiswahili", "Biology", "Chemistry", "Physics",
    "History and Government", "Geography", "CRE", "IRE", "Business Studies",
    "Agriculture", "Computer Studies", "Home Science", "French", "German"
]

# ==============================================================================
# 2. CORE COMPETENCIES, VALUES & PCIs MAPPER
# ==============================================================================
def get_subject_cc_values_pcis(learning_area: str) -> str:
    area = (learning_area or "").lower()
    if "math" in area:
        return "Competencies: Critical thinking & problem solving, Digital literacy | Values: Integrity, Responsibility | PCIs: Financial literacy"
    if "english" in area or "kiswahili" in area or "language" in area:
        return "Competencies: Communication & collaboration, Self-efficacy | Values: Respect, Patriotism | PCIs: Social cohesion, Life skills"
    if "science" in area or "biology" in area or "chemistry" in area or "physics" in area:
        return "Competencies: Critical thinking, Learning to learn, Digital literacy | Values: Responsibility, Unity | PCIs: Environmental conservation, Health education"
    if "social" in area or "history" in area or "geography" in area:
        return "Competencies: Citizenship, Critical thinking | Values: Patriotism, Peace, Social justice | PCIs: Human rights, Governance"
    if "agriculture" in area or "nutrition" in area:
        return "Competencies: Creativity & imagination, Self-efficacy | Values: Responsibility, Love | PCIs: Food security, Environmental conservation"
    if "religious" in area or "cre" in area or "ire" in area or "hre" in area:
        return "Competencies: Self-efficacy, Citizenship | Values: Love, Integrity, Peace, Respect | PCIs: Moral values, Peer pressure resistance"
    if "creative" in area or "sports" in area or "psychomotor" in area:
        return "Competencies: Creativity & imagination, Communication & collaboration | Values: Unity, Responsibility | PCIs: Health & fitness, Talent development"
    if "pre-technical" in area or "computer" in area or "business" in area:
        return "Competencies: Digital literacy, Critical thinking, Creativity | Values: Integrity, Responsibility | PCIs: Safety, Entrepreneurship"
    return "Competencies: Communication & collaboration, Critical thinking | Values: Responsibility, Respect | PCIs: Life skills, Citizenship"


# ==============================================================================
# 3. PART 2A SYLLABUS ENTRIES (PP1-PP2, GRADES 1-3, GRADES 4-6, GRADES 7-9)
# Format: (curriculum, grade, learning_area, seq_order, strand, sub_strand,
#          learning_outcomes, key_inquiry_q, learning_experiences,
#          core_comp_values_pcis, learning_resources, cb1, cb2, cb3, ref_pages, assessment)
# ==============================================================================
SYLLABUS_PART_2A = [
    # --------------------------------------------------------------------------
    # PRE-PRIMARY (PP1 - PP2)
    # --------------------------------------------------------------------------
    (
        "CBC / CBE", "PP1", "Language Activities", 1,
        "Listening and Speaking", "Greetings and Farewell",
        "By the end of the sub-strand, the learner should be able to:\na) respond appropriately to greetings at home and school,\nb) use polite farewell words when leaving.",
        "How do we greet people at different times of the day?",
        "Learners sing greeting songs, role-play greeting teachers and peers, and practice waving goodbye.",
        "Competencies: Communication & collaboration, Self-efficacy | Values: Respect, Love | PCIs: Social cohesion",
        "Charts, flashcards, puppets, audio recordings",
        "KLB Skillgrow Language Activities PP1", "Longhorn Early Years Language PP1", "", "pp. 1-6",
        "Observation, oral questions, checklist"
    ),
    (
        "CBC / CBE", "PP1", "Mathematical Activities", 1,
        "Pre-Number Activities", "Sorting and Grouping",
        "By the end of the sub-strand, the learner should be able to:\na) identify similarities and differences among play objects,\nb) group objects according to colour, size, and shape.",
        "How can we group these play items together?",
        "Learners collect safe objects from the environment and sort them by colour and size in small groups.",
        "Competencies: Critical thinking & problem solving, Learning to learn | Values: Responsibility, Unity | PCIs: Environmental awareness",
        "Bottle tops, blocks, leaves, seeds, sorting trays",
        "KLB Skillgrow Mathematical Activities PP1", "Oxford Let's Do Mathematics PP1", "", "pp. 1-8",
        "Observation schedule, practical sorting tasks"
    ),
    (
        "CBC / CBE", "PP2", "Environmental Activities", 1,
        "Social Environment", "Myself and My Family",
        "By the end of the sub-strand, the learner should be able to:\na) state their full name, age, and gender,\nb) name immediate family members and their roles at home.",
        "Who are the members of your family?",
        "Learners recite rhymes about themselves, view family pictures, and role-play family chores.",
        "Competencies: Self-efficacy, Citizenship | Values: Love, Respect, Responsibility | PCIs: Family life education",
        "Family photos, charts, drawing books, crayons",
        "KLB Skillgrow Environmental Activities PP2", "Moran Early Years Environmental PP2", "", "pp. 1-7",
        "Oral questions, portfolio drawings, observation"
    ),
    (
        "CBC / CBE", "PP2", "Psychomotor and Creative Activities", 1,
        "Picture Making Techniques", "Scribbling, Doodling and Colouring",
        "By the end of the sub-strand, the learner should be able to:\na) hold crayons and pencils using proper tripod grip,\nb) colour simple outlined shapes neatly within boundaries.",
        "Which colours do you see around our classroom?",
        "Learners practice finger exercises, scribble freely on paper, and colour outlined fruits and animals.",
        "Competencies: Creativity & imagination, Self-efficacy | Values: Responsibility, Patience | PCIs: Safety with materials",
        "Crayons, coloured pencils, manila paper, colouring templates",
        "KLB Psychomotor & Creative Activities PP2", "", "", "pp. 2-9",
        "Portfolio assessment, observation checklist"
    ),

    # --------------------------------------------------------------------------
    # LOWER PRIMARY (GRADES 1 - 3)
    # --------------------------------------------------------------------------
    (
        "CBC / CBE", "Grade 1", "English Language Activities", 1,
        "Listening and Speaking", "Attentive Listening & Greetings",
        "By the end of the sub-strand, the learner should be able to:\na) listen attentively to simple instructions and stories,\nb) use appropriate greetings for morning, afternoon, and evening.",
        "Why is it important to look at someone when they are speaking?",
        "Learners sit upright in a circle, listen to a short story, and practice greeting peers in pairs.",
        "Competencies: Communication & collaboration, Self-efficacy | Values: Respect, Unity | PCIs: Life skills",
        "Storybooks, picture cards, digital audio player",
        "KLB Early Grade English Grade 1", "Oxford New Progressive Primary English Gr 1", "", "pp. 1-5",
        "Oral questions, observation, peer assessment"
    ),
    (
        "CBC / CBE", "Grade 2", "Mathematical Activities", 1,
        "Numbers", "Number Concept and Place Value (Up to 100)",
        "By the end of the sub-strand, the learner should be able to:\na) count numbers forward and backward up to 100,\nb) represent numbers up to 100 using bundles of tens and ones.",
        "How many tens and ones make 47?",
        "Learners tie sticks into bundles of ten, use place value tins, and play number matching games.",
        "Competencies: Critical thinking & problem solving, Digital literacy | Values: Integrity, Responsibility | PCIs: Financial literacy",
        "Counting sticks, place value tins, abacus, number cards",
        "KLB Tusome Early Grade Mathematics Gr 2", "Spotlight Mathematics Grade 2", "", "pp. 1-10",
        "Written exercises, practical abacus tasks"
    ),
    (
        "CBC / CBE", "Grade 3", "Environmental Activities", 1,
        "Social Environment", "Our Living Environment (Weather & Safety)",
        "By the end of the sub-strand, the learner should be able to:\na) identify favourable and unfavourable weather conditions,\nb) explain ways of keeping safe during extreme weather.",
        "How do we protect ourselves during heavy rains or hot sun?",
        "Learners observe daily weather, draw weather symbols, and discuss safety measures during floods or strong winds.",
        "Competencies: Critical thinking, Citizenship | Values: Responsibility, Care | PCIs: Disaster risk reduction",
        "Weather charts, flashcards, local environment",
        "KLB Visionary Environmental Activities Gr 3", "Longhorn Environmental Activities Gr 3", "", "pp. 1-9",
        "Oral questions, written quizzes, weather log"
    ),
    (
        "CBC / CBE", "Grade 3", "Kiswahili Language Activities", 1,
        "Kusikiliza na Kuzungumza", "Maamkizi na Maagano",
        "Kufikia mwisho wa mada ndogo, mwanafunzi aweze:\na) kutambua maamkizi ya nyakati mbalimbali za siku,\nb) kutumia maamkizi na maagano kwa adabu darasani na nyumbani.",
        "Je, tunawaamkua wakubwa wetu vipi asubuhi?",
        "Wanafunzi wanaigiza maamkizi kama vile 'Shikamoo', 'Habari za asubuhi' na kuagana kwa heshima.",
        "Umilisi: Mawasiliano na ushirikiano, Kujiamini | Maadili: Heshima, Upendo | Masuala Mtambuka: Stadi za maisha",
        "Chati za maamkizi, kadi za maneno, picha",
        "KLB Tusome Kiswahili Gredi ya 3", "Oxford Kiswahili Dadisi Gredi ya 3", "", "uk. 1-6",
        "Maswali ya mdomo, uchunguzi, igizo"
    ),

    # --------------------------------------------------------------------------
    # UPPER PRIMARY (GRADES 4 - 6)
    # --------------------------------------------------------------------------
    (
        "CBC / CBE", "Grade 4", "Science and Technology", 1,
        "Living Things and Their Environment", "Plants: Characteristics & Classification",
        "By the end of the sub-strand, the learner should be able to:\na) identify characteristics of plants as living things,\nb) classify plants into flowering and non-flowering plants.",
        "How do we tell that a plant is a living thing?",
        "Learners take a nature walk around the school compound wearing protective gear to observe and group flowering and non-flowering plants.",
        "Competencies: Learning to learn, Critical thinking, Digital literacy | Values: Responsibility, Respect | PCIs: Environmental conservation, Safety",
        "School compound plants, hand lenses, gloves, digital camera/tablet",
        "KLB Visionary Science & Technology Gr 4", "Spotlight Science & Technology Gr 4", "", "pp. 1-11",
        "Observation checklist, project portfolio, written test"
    ),
    (
        "CBC / CBE", "Grade 5", "Agriculture and Nutrition", 1,
        "Conservation of Resources", "Soil Conservation & Organic Gardening",
        "By the end of the sub-strand, the learner should be able to:\na) identify sites for soil improvement in the school or community,\nb) construct an organic waste pit for soil fertility.",
        "How can kitchen and farm waste improve poor soil?",
        "Learners dig a shallow organic waste pit, layer green and dry plant materials, and monitor decomposition.",
        "Competencies: Creativity & imagination, Critical thinking | Values: Responsibility, Unity | PCIs: Environmental conservation, Food security",
        "Jembe, spade, organic kitchen waste, dry leaves, watering can",
        "KLB Visionary Agriculture & Nutrition Gr 5", "Moran Agriculture & Nutrition Gr 5", "", "pp. 1-10",
        "Practical project rubric, oral questions"
    ),
    (
        "CBC / CBE", "Grade 6", "Social Studies", 1,
        "Natural and the Built Environments", "Position and Size of Countries in Eastern Africa",
        "By the end of the sub-strand, the learner should be able to:\na) name the countries that make up Eastern Africa,\nb) locate Eastern African countries using latitudes and longitudes.",
        "How do latitudes and longitudes help us locate places on a map?",
        "Learners use atlases and wall maps to trace borders of Eastern African countries and read their coordinate positions.",
        "Competencies: Citizenship, Digital literacy, Critical thinking | Values: Patriotism, Peace, Unity | PCIs: Regional cooperation",
        "Wall map of Eastern Africa, Kenya Primary School Atlas, globe",
        "KLB Visionary Social Studies Grade 6", "Oxford Our Lives Today Social Studies Gr 6", "", "pp. 1-12",
        "Map work exercise, written test, oral questions"
    ),
    (
        "CBC / CBE", "Grade 6", "Mathematics", 1,
        "Numbers", "Whole Numbers: Place Value & Total Value up to Millions",
        "By the end of the sub-strand, the learner should be able to:\na) identify place value and total value of digits up to millions,\nb) read and write numbers up to millions in symbols and words.",
        "Where do we use large numbers in daily life?",
        "Learners use place value charts and number cards to form 7-digit numbers and read population or budget figures.",
        "Competencies: Critical thinking & problem solving, Communication | Values: Integrity, Accuracy | PCIs: Financial literacy",
        "Place value charts, abacus, number cards, newspaper cuttings",
        "KLB Visionary Mathematics Grade 6", "Spotlight Mathematics Grade 6", "", "pp. 1-9",
        "Written exercises, peer marking, oral drill"
    ),

    # --------------------------------------------------------------------------
    # JUNIOR SCHOOL (GRADES 7 - 9)
    # --------------------------------------------------------------------------
    (
        "CBC / CBE", "Grade 7", "Integrated Science", 1,
        "Scientific Investigation", "Introduction to Integrated Science & Lab Safety",
        "By the end of the sub-strand, the learner should be able to:\na) explain the components of Integrated Science,\nb) identify common laboratory hazards and safety rules.",
        "Why is it necessary to observe safety rules in a science laboratory?",
        "Learners tour the Junior School laboratory, examine hazard symbols on chemical containers, and role-play first aid responses.",
        "Competencies: Critical thinking, Communication & collaboration, Learning to learn | Values: Responsibility, Integrity | PCIs: Laboratory safety, Health education",
        "Hazard symbol charts, lab apparatus, first aid kit, safety goggles",
        "KLB Top Scholar Integrated Science Gr 7", "Spotlight Integrated Science Gr 7", "Oxford Active Integrated Science Gr 7", "pp. 1-14",
        "Practical safety quiz, observation checklist, written assignment"
    ),
    (
        "CBC / CBE", "Grade 7", "Pre-Technical Studies", 1,
        "Foundations of Pre-Technical Studies", "Safety in the Immediate Environment & Personal Safety",
        "By the end of the sub-strand, the learner should be able to:\na) identify potential safety threats in a work environment,\nb) select and use appropriate Personal Protective Equipment (PPE).",
        "How does wearing PPE prevent workplace injuries?",
        "Learners inspect workshop tools, match tasks to required PPE (gloves, goggles, apron), and practice safe tool handling.",
        "Competencies: Critical thinking, Self-efficacy, Digital literacy | Values: Responsibility, Care | PCIs: Occupational safety, Disaster preparedness",
        "Safety goggles, gloves, dust coat, safety posters, workshop tools",
        "KLB Top Scholar Pre-Technical Studies Gr 7", "Moran Pre-Technical Studies Gr 7", "", "pp. 1-12",
        "Practical demonstration, oral questions, written test"
    ),
    (
        "CBC / CBE", "Grade 8", "Mathematics", 1,
        "Numbers", "Integers: Operations on Number Lines",
        "By the end of the sub-strand, the learner should be able to:\na) represent integers on a number line,\nb) carry out addition, subtraction, multiplication, and division of integers.",
        "How are negative numbers applied in temperature and banking?",
        "Learners draw floor number lines, step forward and backward to model integer operations, and solve real-life temperature problems.",
        "Competencies: Critical thinking & problem solving, Learning to learn | Values: Integrity, Responsibility | PCIs: Financial literacy",
        "Number line charts, thermometer models, Manila cards",
        "KLB Top Scholar Mathematics Grade 8", "Spotlight Mathematics Grade 8", "Longhorn Mathematics Grade 8", "pp. 1-11",
        "Written exercises, structured CAT, peer review"
    ),
    (
        "CBC / CBE", "Grade 8", "Integrated Science", 1,
        "Mixtures, Elements and Compounds", "Elements, Compounds and the Periodic Table (First 20 Elements)",
        "By the end of the sub-strand, the learner should be able to:\na) distinguish between an element and a compound,\nb) write chemical symbols for the first 20 elements of the periodic table.",
        "How are chemical symbols derived from element names?",
        "Learners use element flashcards to match names with symbols and construct models of simple molecules using clay or beads.",
        "Competencies: Learning to learn, Digital literacy, Critical thinking | Values: Responsibility, Unity | PCIs: Environmental awareness",
        "Periodic table wall chart, element flashcards, modelling clay",
        "KLB Top Scholar Integrated Science Gr 8", "Spotlight Integrated Science Gr 8", "", "pp. 1-15",
        "Symbol matching quiz, written test, model assessment"
    ),
    (
        "CBC / CBE", "Grade 9", "Social Studies", 1,
        "People and Relationships", "Socio-Economic Practices of Early Humans in Africa",
        "By the end of the sub-strand, the learner should be able to:\na) describe the tools used by early humans during the Stone Age,\nb) explain how the discovery of fire transformed early human life.",
        "How did Stone Age tools improve early human survival?",
        "Learners examine images of Oldowan and Acheulean tools, watch a documentary clip on early humans, and discuss the uses of fire.",
        "Competencies: Critical thinking, Digital literacy, Citizenship | Values: Respect, Patriotism | PCIs: Cultural heritage",
        "Pictures of Stone Age tools, digital projector, atlas, charts",
        "KLB Top Scholar Social Studies Grade 9", "Oxford Active Social Studies Grade 9", "", "pp. 1-13",
        "Group presentation, structured essay, written quiz"
    ),
    (
        "CBC / CBE", "Grade 9", "Creative Arts and Sports", 1,
        "Foundations of Creative Arts and Sports", "Elements of Music, Visual Arts & Athletics",
        "By the end of the sub-strand, the learner should be able to:\na) analyze the relationship between rhythm, movement, and visual composition,\nb) perform basic warm-up and coordination drills.",
        "How do rhythm and coordination enhance athletic and artistic performance?",
        "Learners clap rhythmic patterns, sketch dynamic human figures in motion, and execute track warm-up routines.",
        "Competencies: Creativity & imagination, Communication & collaboration, Self-efficacy | Values: Unity, Discipline | PCIs: Physical fitness & health",
        "Percussion instruments, sketchbooks, whistle, cones, field track",
        "KLB Top Scholar Creative Arts & Sports Gr 9", "Moran Creative Arts & Sports Gr 9", "", "pp. 1-14",
        "Practical performance rubric, portfolio, observation"
    ),
]


def seed_part_2a_entries(conn):
    """Upserts all Part 2A (PP1 - Grade 9) entries into cbe_curriculum_bank."""
    with conn.cursor() as cur:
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
            ON CONFLICT (curriculum, grade, learning_area, strand, sub_strand)
            DO UPDATE SET
                seq_order = EXCLUDED.seq_order,
                learning_outcomes = EXCLUDED.learning_outcomes,
                key_inquiry_q = EXCLUDED.key_inquiry_q,
                learning_experiences = EXCLUDED.learning_experiences,
                core_comp_values_pcis = EXCLUDED.core_comp_values_pcis,
                learning_resources = EXCLUDED.learning_resources,
                coursebook_1 = EXCLUDED.coursebook_1,
                coursebook_2 = EXCLUDED.coursebook_2,
                coursebook_3 = EXCLUDED.coursebook_3,
                reference_pages = EXCLUDED.reference_pages,
                assessment_methods = EXCLUDED.assessment_methods;
            """,
            SYLLABUS_PART_2A,
        )
from psycopg2.extras import execute_values

# ==============================================================================
# 4. SENIOR SCHOOL (GRADES 10 - 12) SUBJECT MAPPINGS (KICD PATHWAYS)
# ==============================================================================
SENIOR_SCHOOL_SUBJECTS = [
    # Core Subjects (All Pathways)
    "English",
    "Kiswahili",
    "Kenya Sign Language (KSL)",
    "Core Mathematics",
    "Essential Mathematics",
    "Community Service Learning (CSL)",
    "Physical Education (PE)",
    # STEM Pathway
    "Biology",
    "Chemistry",
    "Physics",
    "General Science",
    "Agriculture",
    "Computer Studies",
    "Home Science",
    "Aviation Technology",
    "Building Construction",
    "Electricity",
    "Electronics",
    "Metalwork",
    "Power Mechanics",
    "Woodwork",
    # Social Sciences Pathway
    "History and Citizenship",
    "Geography",
    "Business Studies",
    "Christian Religious Education (CRE)",
    "Islamic Religious Education (IRE)",
    "Hindu Religious Education (HRE)",
    "Literature in English",
    "Fasihi ya Kiswahili",
    "French",
    "German",
    "Arabic",
    # Arts & Sports Science Pathway
    "Fine Arts",
    "Music and Dance",
    "Theatre and Film",
    "Sports and Recreation",
]

# Update Grades 10-12 in CBC_LEVEL_SUBJECT_MAP (merge with Part 2A)
SENIOR_LEVEL_MAP_UPDATE = {
    "Grade 10": SENIOR_SCHOOL_SUBJECTS,
    "Grade 11": SENIOR_SCHOOL_SUBJECTS,
    "Grade 12": SENIOR_SCHOOL_SUBJECTS,
}


# ==============================================================================
# 5. PART 2B SYLLABUS ENTRIES (SENIOR SCHOOL GRADES 10-12 & 8-4-4 FORM 3-4)
# Format: (curriculum, grade, learning_area, seq_order, strand, sub_strand,
#          learning_outcomes, key_inquiry_q, learning_experiences,
#          core_comp_values_pcis, learning_resources, cb1, cb2, cb3, ref_pages, assessment)
# ==============================================================================
SYLLABUS_PART_2B = [
    # --------------------------------------------------------------------------
    # SENIOR SCHOOL PATHWAYS (GRADES 10 - 12)
    # --------------------------------------------------------------------------
    (
        "CBC / CBE", "Grade 10", "Core Mathematics", 1,
        "Numbers and Algebra", "Real Numbers, Indices and Logarithms",
        "By the end of the sub-strand, the learner should be able to:\na) classify real numbers into rational and irrational numbers,\nb) apply laws of indices and logarithms to solve algebraic equations.",
        "How do logarithms simplify complex calculations in science and finance?",
        "Learners derive laws of indices through pattern recognition, use scientific calculators and log tables, and solve exponential growth problems.",
        "Competencies: Critical thinking & problem solving, Digital literacy | Values: Integrity, Responsibility | PCIs: Financial literacy",
        "Scientific calculators, KNEC mathematical tables, graphing software",
        "KLB Senior School Core Mathematics Gr 10", "Oxford Advancing in Mathematics Gr 10", "", "pp. 1-18",
        "Written exercises, structured CAT, digital quiz"
    ),
    (
        "CBC / CBE", "Grade 10", "Biology", 1,
        "Cell Biology and Biodiversity", "Ultrastructure of the Cell & Microscopy",
        "By the end of the sub-strand, the learner should be able to:\na) relate the ultrastructure of cell organelles to their functions,\nb) prepare temporary wet mounts and calculate magnification.",
        "How do specialized cell organelles coordinate life processes?",
        "Learners prepare onion epidermis and cheek cell slides, observe them under light microscopes, and compare light vs electron micrographs.",
        "Competencies: Critical thinking, Learning to learn, Digital literacy | Values: Responsibility, Care | PCIs: Health education, Lab safety",
        "Light microscopes, glass slides, cover slips, iodine stain, micrographs",
        "KLB Senior School Biology Grade 10", "Longhorn Senior Biology Grade 10", "", "pp. 1-20",
        "Practical microscopy rubric, labelled biological drawings, written test"
    ),
    (
        "CBC / CBE", "Grade 10", "Chemistry", 1,
        "Inorganic Chemistry", "Atomic Structure, Electron Configuration & Periodicity",
        "By the end of the sub-strand, the learner should be able to:\na) write s, p, d electron configurations for elements up to atomic number 36,\nb) explain periodic trends in atomic radius, ionization energy, and electronegativity.",
        "How does electron arrangement determine an element's chemical reactivity?",
        "Learners construct orbital diagrams, analyze ionization energy graphs, and predict chemical properties across periods and down groups.",
        "Competencies: Critical thinking & problem solving, Learning to learn | Values: Responsibility, Integrity | PCIs: Chemical safety",
        "Modern periodic table, atomic models, data booklets, graphing charts",
        "KLB Senior School Chemistry Grade 10", "Spotlight Senior Chemistry Grade 10", "", "pp. 1-22",
        "Structured questions, data interpretation exercise, written CAT"
    ),
    (
        "CBC / CBE", "Grade 10", "Physics", 1,
        "Mechanics and Thermal Physics", "Scalars, Vectors and Linear Motion",
        "By the end of the sub-strand, the learner should be able to:\na) resolve vectors into perpendicular components,\nb) derive and apply equations of uniformly accelerated linear motion.",
        "How do engineers predict the trajectory and stopping distance of moving vehicles?",
        "Learners use ticker-timers and motion sensors to plot displacement-time and velocity-time graphs and calculate acceleration.",
        "Competencies: Critical thinking & problem solving, Digital literacy | Values: Responsibility, Accuracy | PCIs: Road safety",
        "Ticker-timer, runway, trolleys, stopwatch, metre rule, graph paper",
        "KLB Senior School Physics Grade 10", "Moran Senior Physics Grade 10", "", "pp. 1-19",
        "Practical lab report, graph plotting assessment, written test"
    ),
    (
        "CBC / CBE", "Grade 11", "History and Citizenship", 1,
        "Governance and Citizenship", "Constitutionalism and Devolution in Kenya",
        "By the end of the sub-strand, the learner should be able to:\na) trace the evolution of constitutionalism in Kenya since independence,\nb) evaluate the achievements and challenges of devolved governance under the 2010 Constitution.",
        "How has devolution transformed service delivery and citizen participation in Kenya?",
        "Learners analyze excerpts of the Constitution of Kenya (2010), debate county budget allocation, and simulate a County Assembly session.",
        "Competencies: Citizenship, Communication & collaboration, Critical thinking | Values: Patriotism, Social justice, Integrity | PCIs: Good governance, Human rights",
        "Constitution of Kenya (2010), Hansard extracts, county budget charts",
        "KLB Senior History & Citizenship Gr 11", "Oxford Senior History & Citizenship Gr 11", "", "pp. 1-21",
        "Debate rubric, structured essay, document analysis test"
    ),
    (
        "CBC / CBE", "Grade 11", "Business Studies", 1,
        "Entrepreneurship and Finance", "Business Plan Development & Financial Statements",
        "By the end of the sub-strand, the learner should be able to:\na) prepare a bankable business plan for a micro-enterprise,\nb) interpret income statements and statements of financial position.",
        "Why do viable business ideas fail without proper financial planning?",
        "Learners draft executive summaries, market analyses, and cash flow projections for a school-based enterprise project.",
        "Competencies: Creativity & imagination, Critical thinking, Self-efficacy | Values: Integrity, Responsibility | PCIs: Financial literacy, Entrepreneurship",
        "Sample business plans, accounting ledgers, spreadsheet templates",
        "KLB Senior Business Studies Grade 11", "Longhorn Senior Business Studies Gr 11", "", "pp. 1-24",
        "Business plan portfolio, accounting calculation test, oral pitch"
    ),
    (
        "CBC / CBE", "Grade 12", "Geography", 1,
        "Physical and Human Geography", "Climate Change, Sustainable Development & GIS Applications",
        "By the end of the sub-strand, the learner should be able to:\na) analyze evidence and impacts of climate change in Kenya and globally,\nb) apply basic Geographic Information Systems (GIS) and remote sensing to map land-use changes.",
        "How can spatial data help mitigate climate-related disasters in Kenya?",
        "Learners interpret satellite imagery, map deforestation or urban sprawl trends, and propose climate adaptation strategies.",
        "Competencies: Digital literacy, Critical thinking, Citizenship | Values: Responsibility, Patriotism | PCIs: Environmental conservation, Climate action",
        "Topographical maps, satellite printouts, GIS viewer/computers, climate data tables",
        "KLB Senior Geography Grade 12", "Oxford Senior Geography Grade 12", "", "pp. 1-25",
        "Map & GIS practical task, research project, written examination"
    ),
    (
        "CBC / CBE", "Grade 12", "English", 1,
        "Listening, Speaking, Reading and Writing", "Critical Reading, Academic Essay Writing & Oral Presentation",
        "By the end of the sub-strand, the learner should be able to:\na) evaluate tone, bias, and persuasive devices in non-fiction texts,\nb) write cohesive argumentative essays with proper citation and formal register.",
        "How do writers use language to shape public opinion?",
        "Learners deconstruct newspaper editorials, synthesize multiple viewpoints, and deliver structured persuasive speeches.",
        "Competencies: Communication & collaboration, Critical thinking, Self-efficacy | Values: Respect, Integrity | PCIs: Media literacy, Ethics",
        "Editorial articles, academic style guides, audio-visual speeches",
        "KLB Senior English Grade 12", "Oxford Head Start Senior English Gr 12", "", "pp. 1-19",
        "Argumentative essay rubric, oral presentation assessment, comprehension test"
    ),

    # --------------------------------------------------------------------------
    # 8-4-4 SECONDARY SYSTEM (FORM 3 & FORM 4)
    # --------------------------------------------------------------------------
    (
        "8-4-4", "Form 3", "Mathematics", 1,
        "Quadratic Expressions and Equations (II)", "Completing the Square, Quadratic Formula & Graphs",
        "By the end of the sub-strand, the learner should be able to:\na) solve quadratic equations by completing the square and using the quadratic formula,\nb) draw quadratic graphs and use them to solve related equations.",
        "How are quadratic equations applied to determine maximum profit or projectile height?",
        "Learners derive the quadratic formula, plot smooth parabolic curves on graph paper, and determine roots and turning points.",
        "Competencies: Critical thinking & problem solving, Learning to learn | Values: Integrity, Accuracy | PCIs: Financial literacy",
        "Graph paper, scientific calculators, KNEC mathematical tables",
        "KLB Secondary Mathematics Book 3", "Advancing in Mathematics Form 3", "Discovering Secondary Mathematics Bk 3", "pp. 1-22",
        "Written exercises, graph work assessment, topical CAT"
    ),
    (
        "8-4-4", "Form 3", "Chemistry", 1,
        "Gas Laws", "Boyle's Law, Charles' Law, Combined Gas Law & Graham's Law of Diffusion",
        "By the end of the sub-strand, the learner should be able to:\na) state Boyle's, Charles', and Graham's laws and express them mathematically,\nb) solve numerical problems involving pressure, volume, temperature, and rates of gas diffusion.",
        "How do changes in temperature and pressure affect the volume and diffusion rate of gases?",
        "Learners perform ammonia-hydrochloric acid cotton wool diffusion experiments, plot P-V and V-T graphs, and solve gas law problems.",
        "Competencies: Critical thinking & problem solving, Learning to learn | Values: Responsibility, Unity | PCIs: Laboratory safety",
        "Glass combustion tube, concentrated ammonia, concentrated HCl, cotton wool, stopwatch",
        "KLB Secondary Chemistry Form 3", "Principles of Chemistry Form 3", "Longhorn Secondary Chemistry Bk 3", "pp. 1-24",
        "Practical observation, numerical problem test, written CAT"
    ),
    (
        "8-4-4", "Form 3", "Chemistry", 2,
        "The Mole: Formulae and Chemical Equations", "Relative Atomic Mass, Avogadro's Constant & Empirical/Molecular Formulae",
        "By the end of the sub-strand, the learner should be able to:\na) define the mole and relate it to relative atomic/molecular mass and Avogadro's constant,\nb) determine empirical and molecular formulae from percentage composition data.",
        "How do chemists count atoms and molecules by weighing substances?",
        "Learners weigh molar quantities of common elements and compounds, burn magnesium ribbon to determine empirical formula of MgO, and solve mole calculations.",
        "Competencies: Critical thinking & problem solving, Accuracy | Values: Integrity, Responsibility | PCIs: Laboratory safety",
        "Electronic balance, magnesium ribbon, crucible with lid, Bunsen burner, periodic table",
        "KLB Secondary Chemistry Form 3", "Principles of Chemistry Form 3", "", "pp. 25-56",
        "Practical lab report, structured mole calculations test"
    ),
    (
        "8-4-4", "Form 3", "Biology", 1,
        "Classification II", "General Principles of Classification & Kingdoms Monera, Protoctista and Fungi",
        "By the end of the sub-strand, the learner should be able to:\na) explain the binomial nomenclature system of naming organisms,\nb) describe the main characteristics and economic importance of Kingdoms Monera, Protoctista, and Fungi.",
        "Why do scientists use Latin binomial names instead of common local names?",
        "Learners examine bread mould (Rhizopus), mushrooms, and pond water slides under microscopes and construct dichotomous keys.",
        "Competencies: Critical thinking, Learning to learn | Values: Responsibility, Respect | PCIs: Health & hygiene, Environmental conservation",
        "Microscopes, prepared slides, bread mould, mushrooms, hand lenses",
        "KLB Secondary Biology Form 3", "Principles of Biology Form 3", "", "pp. 1-28",
        "Dichotomous key construction, practical microscopy, written test"
    ),
    (
        "8-4-4", "Form 3", "Physics", 1,
        "Linear Motion", "Displacement, Velocity, Acceleration & Equations of Linear Motion",
        "By the end of the sub-strand, the learner should be able to:\na) distinguish between distance and displacement, speed and velocity,\nb) determine acceleration due to gravity (g) using a ticker-timer or free-fall apparatus.",
        "How can we determine acceleration due to gravity using simple laboratory apparatus?",
        "Learners analyze ticker-tape dot patterns, calculate uniform acceleration, and solve free-fall motion numerical problems.",
        "Competencies: Critical thinking & problem solving, Digital literacy | Values: Responsibility, Accuracy | PCIs: Road safety",
        "Ticker-timer, power supply, carbon disc, paper tape, inclined plane, trolley",
        "KLB Secondary Physics Form 3", "Comprehensive Secondary Physics Bk 3", "", "pp. 1-26",
        "Practical report, graph interpretation, written CAT"
    ),
    (
        "8-4-4", "Form 4", "Mathematics", 1,
        "Matrices and Transformations", "Transformation Matrices, Combined Transformations & Area Scale Factor",
        "By the end of the sub-strand, the learner should be able to:\na) find the matrix of a given geometric transformation,\nb) relate the determinant of a transformation matrix to the area scale factor.",
        "How do computer graphics engines rotate, reflect, and enlarge shapes on a screen?",
        "Learners plot unit squares on Cartesian grids, apply 2x2 transformation matrices, and verify that |det(M)| equals Area Scale Factor.",
        "Competencies: Critical thinking & problem solving, Digital literacy | Values: Integrity, Accuracy | PCIs: ICT & Design",
        "Graph paper, geometric sets, scientific calculators",
        "KLB Secondary Mathematics Book 4", "Advancing in Mathematics Form 4", "Discovering Secondary Mathematics Bk 4", "pp. 1-24",
        "Grid plotting exercise, structured KCSE-style questions"
    ),
    (
        "8-4-4", "Form 4", "Chemistry", 1,
        "Acids, Bases and Salts", "Strength of Acids/Bases, Amphoteric Oxides, Complex Ions & Water Hardness",
        "By the end of the sub-strand, the learner should be able to:\na) distinguish between strong and weak acids/bases in terms of degree of dissociation,\nb) explain the causes and methods of removing temporary and permanent water hardness.",
        "How does water hardness affect domestic soap usage and industrial boilers?",
        "Learners test electrical conductivity of HCl vs ethanoic acid, investigate amphoteric hydroxides (Zn, Al, Pb), and titrate hard water with soap solution.",
        "Competencies: Critical thinking & problem solving, Learning to learn | Values: Responsibility, Care | PCIs: Environmental conservation, Water quality",
        "Conductivity apparatus, 0.1M HCl, 0.1M CH3COOH, Zn/Al/Pb salt solutions, soap solution, burettes",
        "KLB Secondary Chemistry Form 4", "Principles of Chemistry Form 4", "Longhorn Secondary Chemistry Bk 4", "pp. 1-30",
        "Qualitative analysis practical, structured essay & calculation test"
    ),
    (
        "8-4-4", "Form 4", "Biology", 1,
        "Genetics", "Concepts of Inheritance, Mendel's First Law & Sex-Linked Traits",
        "By the end of the sub-strand, the learner should be able to:\na) distinguish between continuous and discontinuous variation,\nb) solve monohybrid inheritance problems including complete dominance, co-dominance, and ABO blood groups.",
        "How are traits such as blood groups and haemophilia inherited from parents to offspring?",
        "Learners measure class height/tongue-rolling variations, draw Punnett squares for monohybrid crosses, and analyze pedigree charts.",
        "Competencies: Critical thinking & problem solving, Communication | Values: Respect, Empathy | PCIs: Health education, Genetic counseling",
        "Genetic cross charts, beads/beans for probability simulation, pedigree diagrams",
        "KLB Secondary Biology Form 4", "Principles of Biology Form 4", "", "pp. 1-34",
        "Genetic cross problem set, pedigree analysis, KCSE topical test"
    ),
    (
        "8-4-4", "Form 4", "History and Government", 1,
        "World Wars", "Causes, Course and Results of the First and Second World Wars",
        "By the end of the sub-strand, the learner should be able to:\na) analyze the long-term and immediate causes of World War I and World War II,\nb) evaluate the political, economic, and social impacts of the World Wars on Africa and the world.",
        "How did the World Wars accelerate the rise of African nationalism?",
        "Learners examine historical maps of European alliances, discuss the role of the League of Nations and UNO, and write analytical essays.",
        "Competencies: Citizenship, Critical thinking, Communication | Values: Peace, Patriotism, Social justice | PCIs: Conflict resolution, International relations",
        "World history wall maps, primary source excerpts, timeline charts",
        "KLB History and Government Form 4", "Evolving World History Form 4", "", "pp. 1-28",
        "KCSE essay questions, map identification, oral discussion"
    ),
    (
        "8-4-4", "Form 4", "Business Studies", 1,
        "Source Documents and Books of Original Entry", "Cash Books, Journals, Ledgers and Trial Balance",
        "By the end of the sub-strand, the learner should be able to:\na) record business transactions from source documents into appropriate journals and three-column cash books,\nb) post entries to ledger accounts and extract a Trial Balance.",
        "How do books of original entry prevent fraud and errors in business accounting?",
        "Learners examine sample invoices, credit notes, and receipts, record transactions in a three-column cash book, and balance ledger accounts.",
        "Competencies: Critical thinking & problem solving, Integrity | Values: Honesty, Accountability, Responsibility | PCIs: Financial literacy, Anti-corruption",
        "Sample invoices, receipts, ledger ruling sheets, calculators",
        "KLB Secondary Business Studies Form 4", "Inventor Secondary Business Studies Bk 4", "", "pp. 1-36",
        "Practical bookkeeping exercise, Trial Balance extraction test"
    ),
]


# ==============================================================================
# 6. MASTER SYLLABUS SEEDER & LEGACY CLEANUP FUNCTION (IMPORTED BY app.py)
# ==============================================================================
def seed_all_syllabus_entries(conn):
    """
    Seeds both Part 2A (PP1 - Grade 9) and Part 2B (Grades 10 - 12 & 8-4-4 Form 3 - 4)
    into cbe_curriculum_bank, and cleans out deprecated legacy rows (e.g., Stoichiometry).
    """
    # Import Part 2A entries if split across two files, or reference directly if merged
    try:
        from syllabus_seeder_part2a import seed_part_2a_entries
        seed_part_2a_entries(conn)
    except ImportError:
        if "seed_part_2a_entries" in globals():
            globals()["seed_part_2a_entries"](conn)

    with conn.cursor() as cur:
        # 1. Clean deprecated/legacy entries (e.g., Stoichiometry removed per Superadmin tool)
        cur.execute("""
            DELETE FROM cbe_curriculum_bank
            WHERE strand ILIKE '%Stoichiometry%'
               OR sub_strand ILIKE '%Stoichiometry%';
        """)

        # 2. Upsert Part 2B entries (Senior School Grades 10-12 & 8-4-4 Form 3-4)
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
            ON CONFLICT (curriculum, grade, learning_area, strand, sub_strand)
            DO UPDATE SET
                seq_order = EXCLUDED.seq_order,
                learning_outcomes = EXCLUDED.learning_outcomes,
                key_inquiry_q = EXCLUDED.key_inquiry_q,
                learning_experiences = EXCLUDED.learning_experiences,
                core_comp_values_pcis = EXCLUDED.core_comp_values_pcis,
                learning_resources = EXCLUDED.learning_resources,
                coursebook_1 = EXCLUDED.coursebook_1,
                coursebook_2 = EXCLUDED.coursebook_2,
                coursebook_3 = EXCLUDED.coursebook_3,
                reference_pages = EXCLUDED.reference_pages,
                assessment_methods = EXCLUDED.assessment_methods;
            """,
            SYLLABUS_PART_2B,
        )
    conn.commit()
