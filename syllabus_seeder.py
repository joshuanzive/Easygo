from psycopg2.extras import execute_values

# ==============================================================================
# 1. LEVEL & SUBJECT DEFINITIONS (ALL GRADES PP1-GRADE 12 & STD 1-FORM 4)
# ==============================================================================
CBC_LEVEL_SUBJECT_MAP = {
    "PP1": [
        "Language Activities",
        "Mathematical Activities",
        "Environmental Activities",
        "Psychomotor and Creative Activities",
        "Religious Education Activities (CRE / IRE / HRE)",
    ],
    "PP2": [
        "Language Activities",
        "Mathematical Activities",
        "Environmental Activities",
        "Psychomotor and Creative Activities",
        "Religious Education Activities (CRE / IRE / HRE)",
    ],
    "Grade 1": [
        "Indigenous Language Activities",
        "Kiswahili Language Activities / KSL",
        "English Language Activities",
        "Mathematical Activities",
        "Religious Education Activities (CRE / IRE / HRE)",
        "Environmental Activities",
        "Creative Activities",
    ],
    "Grade 2": [
        "Indigenous Language Activities",
        "Kiswahili Language Activities / KSL",
        "English Language Activities",
        "Mathematical Activities",
        "Religious Education Activities (CRE / IRE / HRE)",
        "Environmental Activities",
        "Creative Activities",
    ],
    "Grade 3": [
        "Indigenous Language Activities",
        "Kiswahili Language Activities / KSL",
        "English Language Activities",
        "Mathematical Activities",
        "Religious Education Activities (CRE / IRE / HRE)",
        "Environmental Activities",
        "Creative Activities",
    ],
    "Grade 4": [
        "English",
        "Kiswahili / Kenyan Sign Language (KSL)",
        "Mathematics",
        "Religious Education (CRE / IRE / HRE)",
        "Science and Technology",
        "Agriculture and Nutrition",
        "Social Studies",
        "Creative Arts",
    ],
    "Grade 5": [
        "English",
        "Kiswahili / Kenyan Sign Language (KSL)",
        "Mathematics",
        "Religious Education (CRE / IRE / HRE)",
        "Science and Technology",
        "Agriculture and Nutrition",
        "Social Studies",
        "Creative Arts",
    ],
    "Grade 6": [
        "English",
        "Kiswahili / Kenyan Sign Language (KSL)",
        "Mathematics",
        "Religious Education (CRE / IRE / HRE)",
        "Science and Technology",
        "Agriculture and Nutrition",
        "Social Studies",
        "Creative Arts",
    ],
    "Grade 7": [
        "English",
        "Kiswahili / Kenyan Sign Language (KSL)",
        "Mathematics",
        "Religious Education (CRE / IRE / HRE)",
        "Social Studies",
        "Integrated Science",
        "Pre-Technical Studies",
        "Agriculture and Nutrition",
        "Creative Arts and Sports",
    ],
    "Grade 8": [
        "English",
        "Kiswahili / Kenyan Sign Language (KSL)",
        "Mathematics",
        "Religious Education (CRE / IRE / HRE)",
        "Social Studies",
        "Integrated Science",
        "Pre-Technical Studies",
        "Agriculture and Nutrition",
        "Creative Arts and Sports",
    ],
    "Grade 9": [
        "English",
        "Kiswahili / Kenyan Sign Language (KSL)",
        "Mathematics",
        "Religious Education (CRE / IRE / HRE)",
        "Social Studies",
        "Integrated Science",
        "Pre-Technical Studies",
        "Agriculture and Nutrition",
        "Creative Arts and Sports",
    ],
    "Grade 10": [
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
    ],
    "Grade 11": [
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
    ],
    "Grade 12": [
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
    ],
}

EIGHT_FOUR_FOUR_PRIMARY_SUBJECTS = [
    "Mathematics",
    "English",
    "Kiswahili",
    "Science",
    "Social Studies",
    "CRE",
    "IRE",
    "HRE",
]

EIGHT_FOUR_FOUR_SECONDARY_SUBJECTS = [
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

# ==============================================================================
# 2. SUBJECT-SPECIFIC STRAND / TOPIC TEMPLATES (USED ACROSS ALL LEVELS)
# ==============================================================================
SUBJECT_TOPIC_TEMPLATES = {
    "math": [
        ("Numbers & Numeration", "Place Value, Total Value & Number Operations"),
        ("Numbers & Numeration", "Fractions, Decimals, Percentages & Ratios"),
        ("Algebra & Patterns", "Algebraic Expressions, Linear Equations & Inequalities"),
        ("Measurement", "Length, Perimeter, Area, Volume & Capacity"),
        ("Measurement", "Mass, Time, Speed & Money / Financial Literacy"),
        ("Geometry", "Properties of Angles, Triangles, Polygons & Circles"),
        ("Data Handling & Probability", "Data Collection, Bar Graphs, Pie Charts & Mean/Mode/Median"),
    ],
    "english": [
        ("Listening and Speaking", "Pronunciation, Stress, Intonation & Oral Narratives"),
        ("Listening and Speaking", "Polite Language, Dialogue & Public Speaking"),
        ("Reading", "Intensive Reading: Comprehension, Inference & Summary"),
        ("Reading", "Extensive Reading: Literary Appreciation & Character Analysis"),
        ("Grammar in Use", "Word Classes: Nouns, Pronouns, Verbs & Tenses"),
        ("Grammar in Use", "Adjectives, Adverbs, Prepositions & Sentence Structure"),
        ("Writing", "Functional Writing: Letters, Reports, Minutes & Essays"),
    ],
    "kiswahili": [
        ("Kusikiliza na Kuzungumza", "Matamshi Bora, Maamkuzi na Mazungumzo"),
        ("Kusikiliza na Kuzungumza", "Fasihi Simulizi: Hadithi, Methali na Vitendawili"),
        ("Kusoma", "Kusoma kwa Ufahamu na Ufupisho"),
        ("Kusoma", "Kusoma kwa Kina: Uchambuzi wa Riwaya na Tamthilia"),
        ("Sarufi", "Aina za Maneno: Nomino, Vitenzi, Vivumishi na Vielezi"),
        ("Sarufi", "Nyakati, Hali na Uundaji wa Sentensi"),
        ("Kuandika", "Insha za Kiubunifu na Insha za Kiuamilifu"),
    ],
    "science": [
        ("Scientific Investigation", "Laboratory Safety, Apparatus & Measurement Skills"),
        ("Living Things & Environment", "Classification of Plants & Animals and Cell Structure"),
        ("Human Body Systems", "Digestive, Circulatory, Respiratory & Reproductive Systems"),
        ("Matter & Chemical Reactions", "States of Matter, Mixtures, Elements, Acids & Bases"),
        ("Force, Energy & Machines", "Forms of Energy, Light, Sound, Electricity & Magnetism"),
        ("Environment & Conservation", "Pollution Control, Climate Change & Biodiversity"),
    ],
    "agriculture": [
        ("Conservation of Resources", "Soil Erosion Control, Water Harvesting & Organic Manure"),
        ("Crop Production", "Land Preparation, Planting, Nursery Management & Crop Care"),
        ("Crop Protection", "Identification & Control of Common Crop Pests and Diseases"),
        ("Animal Production", "Poultry, Dairy & Small Livestock Housing, Feeding & Health"),
        ("Food & Nutrition", "Balanced Diet, Food Preservation & Hygienic Meal Preparation"),
        ("Agribusiness & Value Addition", "Farm Record Keeping, Value Addition & Marketing"),
    ],
    "pretech": [
        ("Foundations of Pre-Technical Studies", "Workshop Safety, Hazard Signs & Personal Protective Equipment"),
        ("Communication & Technical Drawing", "Freehand Sketching, Geometric Construction & Orthographic Projection"),
        ("Materials for Production", "Properties & Uses of Wood, Metals, Plastics & Ceramics"),
        ("Tools and Production", "Measuring, Marking Out, Cutting & Joining Hand Tools"),
        ("Entrepreneurship & Financial Literacy", "Business Ideas, Budgeting, Bookkeeping & Consumer Protection"),
        ("Digital Literacy & ICT", "Computer Hardware, Word Processing, Spreadsheets & Online Safety"),
    ],
    "social": [
        ("Natural and Built Environments", "Map Reading, Compass Direction, Latitudes & Longitudes"),
        ("People, Population & Social Organization", "Migration, Settlement Patterns & Cultural Diversity"),
        ("Resources and Economic Activities", "Agriculture, Trade, Transport, Communication & Tourism"),
        ("Political Systems and Governance", "Constitution of Kenya, National Values, Democracy & Human Rights"),
        ("Citizenship & Global Issues", "Peaceful Conflict Resolution, Regional Cooperation & Conservation"),
    ],
    "creative": [
        ("Foundations of Creative Arts & Sports", "Elements of Art, Music Notation & Physical Fitness"),
        ("Creating and Performing in Visual Arts", "Drawing, Painting, Graphic Design, Sculpture & Weaving"),
        ("Creating and Performing in Music & Dance", "Rhythm, Melody, Folk Songs, Kenyan Dances & Instruments"),
        ("Athletics & Ball Games", "Track & Field Events, Football, Netball, Volleyball & Teamwork"),
        ("Swimming & Indigenous Games", "Water Safety, Basic Strokes & Traditional Kenyan Games"),
    ],
    "religion": [
        ("Creation and Sacred Scriptures", "Origin of Creation, Stewardship & Authority of Sacred Texts"),
        ("Faith, Prophets and Founders", "Covenants, Prophetic Teachings & Early Religious Communities"),
        ("Worship and Christian/Islamic/Hindu Living", "Prayer, Sacraments/Pillars, Festivals & Moral Values"),
        ("Contemporary Moral Issues", "Integrity, Family Life, Responsible Use of Media & Drug Abuse Prevention"),
        ("Social Justice and Service", "Care for the Vulnerable, Peacebuilding & Environmental Stewardship"),
    ],
    "business": [
        ("Introduction to Business & Entrepreneurship", "Production, Factors of Production & Entrepreneurial Traits"),
        ("Business Environment & Forms of Ownership", "Sole Proprietorships, Partnerships, Companies & Cooperatives"),
        ("Office Administration & Trade", "Home Trade, Documents Used in Trade & Means of Payment"),
        ("Financial Records & Accounting", "Source Documents, Books of Original Entry, Ledger & Trial Balance"),
        ("Money, Banking & Public Finance", "Commercial Banks, Central Bank, Mobile FinTech & Taxation"),
    ],
    "computer": [
        ("Introduction to Computers", "Computer Generations, Hardware Components & System Software"),
        ("Operating Systems & File Management", "Desktop Environment, Folder Organization & System Utilities"),
        ("Word Processing & Spreadsheets", "Document Formatting, Tables, Formulas, Functions & Charts"),
        ("Databases & Desktop Publishing", "Relational Tables, Queries, Forms, Reports & Publication Layout"),
        ("Networking, Internet & Data Security", "Network Topologies, Cloud Services, Cybersecurity & Ethics"),
    ],
    "default": [
        ("Foundations and Core Concepts", "Introduction, Key Terminology & Historical Development"),
        ("Principles, Processes and Systems", "Core Principles, Classification & Practical Applications"),
        ("Analysis and Problem Solving", "Case Studies, Structured Analysis & Field/Lab Investigation"),
        ("Applied Skills and Project Work", "Practical Demonstration, Group Project & Portfolio Compilation"),
        ("Contemporary Issues and Innovation", "Emerging Trends, Ethics, Sustainability & Career Pathways"),
    ],
}

def _classify_subject_bucket(subject_name: str) -> str:
    s = subject_name.lower()
    if "math" in s:
        return "math"
    if "english" in s or "literature" in s:
        return "english"
    if "kiswahili" in s or "fasihi" in s:
        return "kiswahili"
    if any(k in s for k in ["science", "biology", "chemistry", "physics", "environment"]):
        return "science"
    if "agric" in s or "home science" in s:
        return "agriculture"
    if any(k in s for k in ["pre-technical", "building", "electric", "metal", "wood", "power", "drawing", "aviation"]):
        return "pretech"
    if any(k in s for k in ["social", "history", "geography"]):
        return "social"
    if any(k in s for k in ["creative", "art", "music", "theatre", "sport", "psychomotor"]):
        return "creative"
    if any(k in s for k in ["cre", "ire", "hre", "relig"]):
        return "religion"
    if "business" in s:
        return "business"
    if "computer" in s:
        return "computer"
    return "default"

def _build_coursebooks(curriculum: str, grade: str, subject: str) -> tuple[str, str, str]:
    clean_subj = subject.split("(")[0].strip()
    if curriculum == "8-4-4":
        return (
            f"KLB {clean_subj} {grade} Students' Book",
            f"Oxford / Longhorn {clean_subj} {grade}",
            f"KLB {clean_subj} {grade} Teachers' Guide",
        )
    return (
        f"KLB {clean_subj} {grade} Learner's Book",
        f"Oxford / Moran {clean_subj} {grade}",
        f"KICD {clean_subj} {grade} Curriculum Design & TG",
    )

def generate_complete_kenya_syllabus() -> list[dict]:
    """
    Generates a full baseline syllabus covering ALL CBC/CBE grades (PP1-Grade 12)
    and ALL 8-4-4 classes/forms (Standard 1-8 & Form 1-4) across every subject.
    """
    all_entries = []

    # 1. All CBC / CBE Grades (PP1 -> Grade 12)
    for grade, subjects in CBC_LEVEL_SUBJECT_MAP.items():
        for subj in subjects:
            bucket = _classify_subject_bucket(subj)
            topics = SUBJECT_TOPIC_TEMPLATES[bucket]
            cb1, cb2, cb3 = _build_coursebooks("CBC / CBE", grade, subj)
            clean_subj = subj.split("(")[0].strip()

            for strand, sub_strand in topics:
                all_entries.append({
                    "curriculum": "CBC / CBE",
                    "grade": grade,
                    "learning_area": subj,
                    "strand": strand,
                    "sub_strand": sub_strand,
                    "learning_outcomes": (
                        f"By the end of the sub-strand, the learner should be able to:\n"
                        f"a) explain key concepts related to {sub_strand.lower()} in {clean_subj},\n"
                        f"b) demonstrate practical skills and procedures on {sub_strand.lower()},\n"
                        f"c) appreciate the application of {sub_strand.lower()} in daily life."
                    ),
                    "key_inquiry_q": f"How does {sub_strand.lower()} apply to real-life problem solving?",
                    "learning_experiences": (
                        f"Learners in groups observe, discuss, and carry out guided practical/learning "
                        f"activities on {sub_strand.lower()} using locally available materials and digital resources."
                    ),
                    "core_comp_values_pcis": (
                        "Competencies: Critical thinking & problem solving, Communication & collaboration | "
                        "Values: Responsibility, Integrity, Respect | PCIs: Life skills & environmental awareness"
                    ),
                    "learning_resources": f"Charts, realia, digital devices, {cb1}",
                    "coursebook_1": cb1,
                    "coursebook_2": cb2,
                    "coursebook_3": cb3,
                    "assessment_methods": "Observation checklist, oral questions, written exercise, practical rubric",
                })

    # 2. All 8-4-4 Classes & Forms (Standard 1-8 & Form 1-4)
    all_844_levels = (
        [(f"Standard {i}", EIGHT_FOUR_FOUR_PRIMARY_SUBJECTS) for i in range(1, 9)]
        + [(f"Form {i}", EIGHT_FOUR_FOUR_SECONDARY_SUBJECTS) for i in range(1, 5)]
    )
    for form_name, subjects in all_844_levels:
        for subj in subjects:
            bucket = _classify_subject_bucket(subj)
            topics = SUBJECT_TOPIC_TEMPLATES[bucket]
            cb1, cb2, cb3 = _build_coursebooks("8-4-4", form_name, subj)

            for topic, sub_topic in topics:
                all_entries.append({
                    "curriculum": "8-4-4",
                    "grade": form_name,
                    "learning_area": subj,
                    "strand": topic,
                    "sub_strand": sub_topic,
                    "learning_outcomes": (
                        f"By the end of the lesson, the learner should be able to:\n"
                        f"a) define and explain key terms under {sub_topic.lower()},\n"
                        f"b) solve structured problems and illustrate concepts on {sub_topic.lower()},\n"
                        f"c) apply knowledge of {sub_topic.lower()} in examination and real-life contexts."
                    ),
                    "key_inquiry_q": f"What are the core principles and applications of {sub_topic.lower()}?",
                    "learning_experiences": (
                        f"Teacher introduces {sub_topic.lower()} through demonstration and guided questioning; "
                        f"learners take notes, work through examples in pairs, and complete practice exercises."
                    ),
                    "core_comp_values_pcis": "",
                    "learning_resources": f"Chalkboard, wall charts, apparatus/models, {cb1}",
                    "coursebook_1": cb1,
                    "coursebook_2": cb2,
                    "coursebook_3": cb3,
                    "assessment_methods": "Oral questioning, written class exercise, structured test, assignment",
                })

    return all_entries

def seed_all_syllabus_entries(conn):
    """
    Populates cbe_curriculum_bank across ALL grades (PP1-Grade 12 & Std 1-Form 4)
    and ALL subjects idempotently.
    """
    entries = generate_complete_kenya_syllabus()
    rows = [
        (
            r["curriculum"],
            r["grade"],
            r["learning_area"],
            r["strand"],
            r["sub_strand"],
            r["learning_outcomes"],
            r["key_inquiry_q"],
            r["learning_experiences"],
            r["core_comp_values_pcis"],
            r["learning_resources"],
            r["coursebook_1"],
            r["coursebook_2"],
            r["coursebook_3"],
            r["assessment_methods"],
        )
        for r in entries
    ]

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
            DO NOTHING;
            """,
            rows,
            page_size=500,
        )
    conn.commit()
