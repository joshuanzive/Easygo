from psycopg2.extras import execute_values

# ==============================================================================
# ORGANIZED SUBJECT MAPS BY LEVEL (CBC/CBE & 8-4-4)
# ==============================================================================
CBC_LEVEL_SUBJECT_MAP = {
    "PP1": [
        "Language Activities",
        "Mathematical Activities",
        "Environmental Activities",
        "Hygiene & Nutrition (Home Science)",
        "Digital Literacy & Computer Play",
        "Creative & Psychomotor Activities",
        "Religious Education Activities (CRE/IRE/HRE)",
    ],
    "PP2": [
        "Language Activities",
        "Mathematical Activities",
        "Environmental Activities",
        "Hygiene & Nutrition (Home Science)",
        "Digital Literacy & Computer Play",
        "Creative & Psychomotor Activities",
        "Religious Education Activities (CRE/IRE/HRE)",
    ],
    "Grade 1": [
        "English Activities",
        "Kiswahili Activities",
        "Indigenous Language Activities",
        "Mathematical Activities",
        "Environmental Activities",
        "Hygiene & Nutrition (Home Science)",
        "Digital Literacy & Computer Basics",
        "Creative Activities",
        "CRE",
        "IRE",
    ],
    "Grade 2": [
        "English Activities",
        "Kiswahili Activities",
        "Indigenous Language Activities",
        "Mathematical Activities",
        "Environmental Activities",
        "Hygiene & Nutrition (Home Science)",
        "Digital Literacy & Computer Basics",
        "Creative Activities",
        "CRE",
        "IRE",
    ],
    "Grade 3": [
        "English Activities",
        "Kiswahili Activities",
        "Indigenous Language Activities",
        "Mathematical Activities",
        "Environmental Activities",
        "Hygiene & Nutrition (Home Science)",
        "Digital Literacy & Computer Basics",
        "Creative Activities",
        "CRE",
        "IRE",
    ],
    "Grade 4": [
        "English",
        "Kiswahili",
        "Mathematics",
        "Science & Technology (Computer & Coding)",
        "Home Science",
        "Agriculture & Nutrition",
        "Social Studies",
        "Creative Arts",
        "CRE",
        "IRE",
    ],
    "Grade 5": [
        "English",
        "Kiswahili",
        "Mathematics",
        "Science & Technology (Computer & Coding)",
        "Home Science",
        "Agriculture & Nutrition",
        "Social Studies",
        "Creative Arts",
        "CRE",
        "IRE",
    ],
    "Grade 6": [
        "English",
        "Kiswahili",
        "Mathematics",
        "Science & Technology (Computer & Coding)",
        "Home Science",
        "Agriculture & Nutrition",
        "Social Studies",
        "Creative Arts",
        "CRE",
        "IRE",
    ],
    "Grade 7": [
        "English",
        "Kiswahili",
        "Mathematics",
        "Integrated Science",
        "Pre-Technical Studies (Computer & Technical)",
        "Agriculture & Nutrition (Home Science)",
        "Social Studies",
        "Creative Arts & Sports",
        "CRE",
        "IRE",
    ],
    "Grade 8": [
        "English",
        "Kiswahili",
        "Mathematics",
        "Integrated Science",
        "Pre-Technical Studies (Computer & Technical)",
        "Agriculture & Nutrition (Home Science)",
        "Social Studies",
        "Creative Arts & Sports",
        "CRE",
        "IRE",
    ],
    "Grade 9": [
        "English",
        "Kiswahili",
        "Mathematics",
        "Integrated Science",
        "Pre-Technical Studies (Computer & Technical)",
        "Agriculture & Nutrition (Home Science)",
        "Social Studies",
        "Creative Arts & Sports",
        "CRE",
        "IRE",
    ],
    "Grade 10": [
        "Core Mathematics",
        "Essential Mathematics",
        "English",
        "Kiswahili",
        "Community Service Learning (CSL)",
        "Physics",
        "Chemistry",
        "Biology",
        "Computer Science",
        "Home Science",
        "Agriculture",
        "History & Citizenship",
        "Geography",
        "Business Studies",
        "CRE",
        "IRE",
        "Fine Arts",
        "Sports & Recreation",
    ],
    "Grade 11": [
        "Core Mathematics",
        "Essential Mathematics",
        "English",
        "Kiswahili",
        "Community Service Learning (CSL)",
        "Physics",
        "Chemistry",
        "Biology",
        "Computer Science",
        "Home Science",
        "Agriculture",
        "History & Citizenship",
        "Geography",
        "Business Studies",
        "CRE",
        "IRE",
        "Fine Arts",
        "Sports & Recreation",
    ],
    "Grade 12": [
        "Core Mathematics",
        "Essential Mathematics",
        "English",
        "Kiswahili",
        "Community Service Learning (CSL)",
        "Physics",
        "Chemistry",
        "Biology",
        "Computer Science",
        "Home Science",
        "Agriculture",
        "History & Citizenship",
        "Geography",
        "Business Studies",
        "CRE",
        "IRE",
        "Fine Arts",
        "Sports & Recreation",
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
    "Home Science",
    "Computer Studies",
]

EIGHT_FOUR_FOUR_SECONDARY_SUBJECTS = [
    "Mathematics",
    "English",
    "Kiswahili",
    "Biology",
    "Chemistry",
    "Physics",
    "History & Government",
    "Geography",
    "CRE",
    "IRE",
    "Business Studies",
    "Agriculture",
    "Home Science",
    "Computer Studies",
]


def _build_entry(
    curriculum: str,
    grade: str,
    learning_area: str,
    seq_order: int,
    strand: str,
    sub_strand: str,
    outcomes: str,
    kiq: str,
    experiences: str,
    pcis: str,
    resources: str,
    cb1: str,
    cb2: str,
    cb3: str,
    pages: str,
    assessment: str,
):
    return (
        curriculum, grade, learning_area, seq_order, strand, sub_strand,
        outcomes, kiq, experiences, pcis, resources, cb1, cb2, cb3, pages, assessment
    )


def seed_all_syllabus_entries(conn):
    """
    Populates cbe_curriculum_bank in strict numbered syllabus order across
    PP1-Grade 12 (CBC/CBE) and Std 1-Form 4 (8-4-4), including Home Science & Computer.
    """
    entries = []

    # --------------------------------------------------------------------------
    # SAMPLE ORGANIZED ENTRIES (8-4-4 Form 4 & CBC Key Subjects)
    # --------------------------------------------------------------------------
    # 8-4-4 Form 4 Mathematics (Ordered 1 -> 10 across Term 1, Term 2, Term 3)
    f4_math = [
        (1, "1. Matrices and Transformations", "1.1 Transformation Matrices & Unit Square", "pp. 1-10"),
        (2, "1. Matrices and Transformations", "1.2 Successive Transformations, Area Scale Factor & Inverse", "pp. 11-28"),
        (3, "2. Statistics II", "2.1 Measures of Central Tendency (Assumed Mean & Coding)", "pp. 29-40"),
        (4, "2. Statistics II", "2.2 Cumulative Frequency Curves (Ogives), Quartiles & Percentiles", "pp. 41-50"),
        (5, "2. Statistics II", "2.3 Measures of Dispersion (Variance & Standard Deviation)", "pp. 51-60"),
        (6, "3. Loci", "3.1 Common Loci, Perpendicular & Angle Bisectors", "pp. 61-72"),
        (7, "3. Loci", "3.2 Constant Angle Loci, Intersecting Loci & Inequalities", "pp. 73-84"),
        (8, "4. Trigonometry III", "4.1 Trigonometric Ratios (>90°), Graphs & Equations", "pp. 85-112"),
        (9, "5. Three-Dimensional Geometry", "5.1 Angles Between Lines & Planes and Two Planes", "pp. 113-138"),
        (10, "6. Longitudes and Latitudes", "6.1 Great/Small Circles, Distance (nm/km) & Time", "pp. 139-166"),
        (11, "7. Linear Programming", "7.1 Forming Inequalities, Feasible Region & Optimisation", "pp. 167-194"),
        (12, "8. Differentiation", "8.1 Gradient of a Curve, Tangents, Normals & Stationary Points", "pp. 195-228"),
        (13, "9. Area Approximation", "9.1 Trapezoidal Rule & Mid-Ordinate Rule", "pp. 229-244"),
        (14, "10. Integration", "10.1 Indefinite/Definite Integrals, Area Under Curves & Kinematics", "pp. 245-264"),
    ]
    for seq, topic, sub, pgs in f4_math:
        entries.append(_build_entry(
            "8-4-4", "Form 4", "Mathematics", seq, topic, sub,
            f"By the end of the lesson, the learner should be able to:\na) explain key concepts under {sub},\nb) apply principles of {sub} to solve KCSE-level questions.",
            f"How do we apply {sub} to solve real-life and examination problems?",
            f"Exposition, class discussion, worked examples, and structured practice on {sub}.",
            "",
            "KLB Sec Math Bk 4, geometrical set, mathematical tables, calculators, past KCSE papers",
            "KLB Secondary Mathematics Bk 4",
            "Oxford Advancing in Mathematics Bk 4",
            "Longhorn Secondary Mathematics Bk 4",
            pgs,
            "Oral questions, structured calculation tasks, CAT",
        ))

    # 8-4-4 Form 4 Computer Studies
    f4_comp = [
        (1, "1. Introduction to Networking and Data Communication", "1.1 Data Communication Modes, Transmission Media & Network Topologies", "pp. 1-24"),
        (2, "1. Introduction to Networking and Data Communication", "1.2 Network Devices, Software, OSI Model & Network Security", "pp. 25-48"),
        (3, "2. Application Areas of ICT", "2.1 Financial, Retail, Reservation, Educational, Industrial & Health Systems", "pp. 49-82"),
        (4, "3. Impact of ICT on Society", "3.1 Employment, Automated Production, Health Issues, Environmental & Ethical Effects", "pp. 83-108"),
        (5, "4. Career Opportunities in ICT", "4.1 Roles of System Analyst, Programmer, Network Admin & Further Training Pathways", "pp. 109-130"),
        (6, "5. KCSE Computer Project (451/3)", "5.1 System Analysis, Database Design, Coding, Testing & Documentation", "Project Guide"),
    ]
    for seq, topic, sub, pgs in f4_comp:
        entries.append(_build_entry(
            "8-4-4", "Form 4", "Computer Studies", seq, topic, sub,
            f"By the end of the lesson, the learner should be able to:\na) describe concepts under {sub},\nb) demonstrate practical ICT skills related to {sub}.",
            f"How does {sub} improve efficiency and security in modern organisations?",
            f"Demonstration, computer lab practicals, group discussion, and case study analysis on {sub}.",
            "",
            "Computer lab, network cables/router, DBMS software, KLB Computer Studies Bk 4",
            "KLB Secondary Computer Studies Bk 4",
            "Longhorn Secondary Computer Studies Bk 4",
            "",
            pgs,
            "Practical lab tasks, project milestones, written tests",
        ))

    # 8-4-4 Form 4 Home Science
    f4_hs = [
        (1, "1. Care of the Sick at Home", "1.1 Reasons for Home Care, Sickroom Layout, Hygiene & Nutrition for the Sick", "pp. 1-22"),
        (2, "2. Ventilation", "2.1 Importance of Ventilation, Natural vs Mechanical Ventilation & Air Pollutants", "pp. 23-40"),
        (3, "3. Fuels in the Home", "3.1 Types of Fuels (Wood, Charcoal, Gas, Electricity, Biogas), Conservation & Safety", "pp. 41-60"),
        (4, "4. Lighting in the Home", "4.1 Sources of Light, Lighting Methods (Direct, Indirect, Semi-Direct) & Care of Fixtures", "pp. 61-78"),
        (5, "5. Soft Furnishings in the Home", "5.1 Choice, Colour Schemes, Arrangement & Construction of Curtains/Cushions", "pp. 79-102"),
        (6, "6. Food Preservation", "6.1 Traditional & Modern Preservation Methods (Drying, Smoking, Canning, Freezing)", "pp. 103-126"),
        (7, "7. Convenience Foods & Rechauffe Cookery", "7.1 Advantages/Disadvantages of Convenience Foods & Creative Use of Leftovers", "pp. 127-148"),
        (8, "8. Clothing Construction Processes", "8.1 Collars, Cuffs, Set-In Sleeves, Interfacings & Final Garment Pressing", "pp. 149-184"),
        (9, "9. Consumer Protection", "9.1 Consumer Rights, Government Bodies (KEBS, CAK) & Non-Governmental Consumer Groups", "pp. 185-204"),
    ]
    for seq, topic, sub, pgs in f4_hs:
        entries.append(_build_entry(
            "8-4-4", "Form 4", "Home Science", seq, topic, sub,
            f"By the end of the lesson, the learner should be able to:\na) explain principles of {sub},\nb) apply practical Home Science skills in {sub}.",
            f"How does {sub} promote family health, safety, and resource management?",
            f"Practical demonstration, group work, meal/garment workshop, and note-taking on {sub}.",
            "",
            "Home Science lab, sewing machines, fabrics, ingredients, KLB Home Science Bk 4",
            "KLB Secondary Home Science Bk 4",
            "Oxford Focus on Home Science Bk 4",
            "",
            pgs,
            "Practical assessment, oral questions, structured theory tests",
        ))

    # CBC PP1 - Grade 12 & Remaining 8-4-4 Subjects Auto-Structured Generator
    # Ensures EVERY grade and subject in CBC_LEVEL_SUBJECT_MAP & 8-4-4 has numbered, ordered strands
    cbc_templates = {
        "Language Activities": [
            (1, "1.0 Listening and Speaking", "1.1 Greetings, Polite Requests & Action Songs", "pp. 1-24"),
            (2, "2.0 Pre-Reading & Phonics", "2.1 Picture Reading, Letter Sounds & Blending", "pp. 25-54"),
            (3, "3.0 Pre-Writing & Handwriting", "3.1 Pattern Tracing, Letter Formation & Name Writing", "pp. 55-84"),
        ],
        "Mathematical Activities": [
            (1, "1.0 Pre-Number & Classification", "1.1 Sorting, Grouping, Matching & Ordering Objects", "pp. 1-28"),
            (2, "2.0 Numbers & Operations", "2.1 Counting, Number Value, Addition & Subtraction", "pp. 29-68"),
            (3, "3.0 Measurement & Geometry", "3.1 Length, Mass, Capacity, Time, Money & 2D/3D Shapes", "pp. 69-104"),
        ],
        "Hygiene & Nutrition (Home Science)": [
            (1, "1.0 Personal & Oral Hygiene", "1.1 Handwashing, Care of Teeth, Hair, Nails & Personal Items", "pp. 1-24"),
            (2, "2.0 Healthy Foods & Kitchen Hygiene", "2.1 Balanced Meals, Washing Fruits, Safe Food Storage & Utensils", "pp. 25-52"),
            (3, "3.0 Care of Clothes & Home Safety", "3.1 Folding/Washing Clothes, Tidying Rooms & Preventing Home Accidents", "pp. 53-80"),
        ],
        "Digital Literacy & Computer Play": [
            (1, "1.0 Digital Devices Around Us", "1.1 Identifying Phones, Tablets, Computers, TVs & Safe Handling", "pp. 1-20"),
            (2, "2.0 Basic Computer Parts & Operations", "2.1 Monitor, Keyboard, Mouse, Switching On/Off & Touchscreen Use", "pp. 21-44"),
            (3, "3.0 Educational Drawing & Interactive Games", "3.1 Drawing Shapes, Colouring & Matching Letters/Numbers Digitally", "pp. 45-68"),
        ],
        "Home Science": [
            (1, "1.0 Healthy Living & Grooming", "1.1 Personal Hygiene, Adolescent Wellness & Care of Personal Belongings", "pp. 1-30"),
            (2, "2.0 Consumer Education & Home Care", "2.1 Wise Buying, Budgeting, Cleaning Surfaces & Household Safety", "pp. 31-62"),
            (3, "3.0 Foods, Nutrition & Cookery", "3.1 Food Nutrients, Hygiene, Preservation & Moist/Dry Heat Cooking", "pp. 63-102"),
            (4, "4.0 Clothing, Textiles & Laundry", "4.1 Stitches, Seams, Garment Construction, Stain Removal & Laundry", "pp. 103-144"),
        ],
        "Science & Technology (Computer & Coding)": [
            (1, "1.0 Living Things & Human Body", "1.1 Plants, Animals, Sense Organs, Breathing & Circulatory Systems", "pp. 1-42"),
            (2, "2.0 Computer Systems & Productivity Tools", "2.1 Hardware/Software, Word Processing, Spreadsheets & Presentations", "pp. 43-88"),
            (3, "3.0 Visual Coding & Digital Citizenship", "3.1 Algorithms, Scratch Programming, Internet Safety & Cyber Ethics", "pp. 89-128"),
            (4, "4.0 Matter, Force, Energy & Earth/Space", "4.1 Mixtures, Light, Heat, Sound, Simple Machines & Moon Phases", "pp. 129-174"),
        ],
        "Pre-Technical Studies (Computer & Technical)": [
            (1, "1.0 Foundations & Workshop/Data Safety", "1.1 Work Environment Safety, Fire Safety & Computer Data Protection", "pp. 1-44"),
            (2, "2.0 Technical Drawing & ICT Communication", "2.1 Plane/Isometric/Oblique Projection, Dimensioning & Networking", "pp. 45-92"),
            (3, "3.0 Materials, Tools & Production", "3.1 Metals, Wood, Plastics, Ceramics, Hand Tools & Fabrication", "pp. 93-140"),
            (4, "4.0 Computer Applications, Coding & Entrepreneurship", "4.1 Spreadsheets, Visual Programming, Bookkeeping & Business Plans", "pp. 141-196"),
        ],
        "Agriculture & Nutrition (Home Science)": [
            (1, "1.0 Conservation of Resources", "1.1 Soil Erosion Control, Water Harvesting & Conserving Biodiversity", "pp. 1-38"),
            (2, "2.0 Crop & Animal Production", "2.1 Kitchen Gardens, Nursery Management, Poultry/Rabbit Rearing", "pp. 39-88"),
            (3, "3.0 Home Science: Hygiene & Home Care", "3.1 Personal/Kitchen Hygiene, Cleaning Surfaces, Laundry & Pest Control", "pp. 89-134"),
            (4, "4.0 Home Science: Nutrition, Cookery & Sewing", "4.1 Nutrient Conservation, Meal Preparation, Seams & Knitting/Crocheting", "pp. 135-188"),
        ],
        "Computer Science": [
            (1, "1.0 Computer Architecture & Data Representation", "1.1 CPU, Memory, Number Systems, Binary Arithmetic & Boolean Logic", "pp. 1-48"),
            (2, "2.0 Networking, Cloud & Cybersecurity", "2.1 Network Topologies, TCP/IP, Cryptography & Data Protection", "pp. 49-98"),
            (3, "3.0 Algorithms & Structured Programming (Python)", "3.1 Flowcharts, Pseudocode, Control Structures, Data Structures & Functions", "pp. 99-168"),
            (4, "4.0 Relational Databases, Web & AI", "4.1 ERD, SQL, HTML/CSS/JS, Artificial Intelligence & Capstone Project", "pp. 169-240"),
        ],
    }

    existing_keys = {(e[0], e[1], e[2]) for e in entries}

    # Populate all CBC levels
    for grade, subjects in CBC_LEVEL_SUBJECT_MAP.items():
        for subj in subjects:
            if ("CBC / CBE", grade, subj) in existing_keys:
                continue
            units = cbc_templates.get(subj) or [
                (1, f"1.0 Foundations & Core Concepts in {subj}", f"1.1 Introductory Principles & Inquiry in {subj}", "pp. 1-42"),
                (2, f"2.0 Applied Skills & Analysis in {subj}", f"2.1 Practical Application & Problem Solving in {subj}", "pp. 43-94"),
                (3, f"3.0 Synthesis, Projects & Assessment in {subj}", f"3.1 Extended Projects & Competency Consolidation in {subj}", "pp. 95-148"),
            ]
            for seq, strand, sub_strand, pgs in units:
                entries.append(_build_entry(
                    "CBC / CBE", grade, subj, seq, strand, sub_strand,
                    f"By the end of the lesson, the learner should be able to:\na) explain key concepts in {sub_strand},\nb) demonstrate core competencies through practical activities in {sub_strand}.",
                    f"How can we apply knowledge and skills from {sub_strand} in daily life?",
                    f"Guided discovery, group discussion, hands-on learner activities, and reflection on {sub_strand}.",
                    "Competencies: Critical thinking, Communication & collaboration, Digital literacy | Values: Responsibility, Integrity | PCIs: Life skills & citizenship",
                    f"KICD-approved {grade} {subj} Learner's Book, charts, digital devices, realia",
                    f"KLB {grade} {subj} Learner's Book",
                    f"Oxford {grade} {subj} Learner's Book",
                    "",
                    pgs,
                    "Observation checklist, oral questioning, portfolio, written tasks",
                ))

    # Populate remaining 8-4-4 Primary & Secondary subjects
    for grade in EIGHT_FOUR_FOUR_PRIMARY_SUBJECTS and [f"Standard {i}" for i in range(1, 9)]:
        for subj in EIGHT_FOUR_FOUR_PRIMARY_SUBJECTS:
            if ("8-4-4", grade, subj) in existing_keys:
                continue
            for seq, topic, sub, pgs in [
                (1, f"1. Core Foundations in {subj}", f"1.1 Fundamental Concepts & Skills in {subj}", "pp. 1-45"),
                (2, f"2. Intermediate Applications in {subj}", f"2.1 Structured Practice & Problem Solving in {subj}", "pp. 46-95"),
                (3, f"3. Consolidation & Revision in {subj}", f"3.1 Topical Review & Assessment Drills in {subj}", "pp. 96-140"),
            ]:
                entries.append(_build_entry(
                    "8-4-4", grade, subj, seq, topic, sub,
                    f"By the end of the lesson, the learner should be able to:\na) state key facts under {sub},\nb) solve structured exercises on {sub}.",
                    f"What are the main principles of {sub}?",
                    f"Explanation, class discussion, worked examples, and exercises on {sub}.",
                    "",
                    f"KLB Primary {subj} {grade}, chalkboard, charts",
                    f"KLB Primary {subj} {grade}",
                    f"Oxford New Progressive {subj} {grade}",
                    "",
                    pgs,
                    "Oral questions, written exercises, CAT",
                ))

    for grade in ["Form 1", "Form 2", "Form 3", "Form 4"]:
        for subj in EIGHT_FOUR_FOUR_SECONDARY_SUBJECTS:
            if ("8-4-4", grade, subj) in existing_keys:
                continue
            for seq, topic, sub, pgs in [
                (1, f"1. Introductory Topics in {grade} {subj}", f"1.1 Core Concepts, Principles & Theory in {subj}", "pp. 1-55"),
                (2, f"2. Intermediate Topics in {grade} {subj}", f"2.1 Applications, Practicals & Analytical Skills in {subj}", "pp. 56-115"),
                (3, f"3. Advanced Topics & Revision in {grade} {subj}", f"3.1 Synthesis & KCSE-Level Problem Solving in {subj}", "pp. 116-175"),
            ]:
                entries.append(_build_entry(
                    "8-4-4", grade, subj, seq, topic, sub,
                    f"By the end of the lesson, the learner should be able to:\na) explain key concepts under {sub},\nb) apply principles of {sub} to answer KCSE-level questions.",
                    f"How are concepts of {sub} tested and applied in real contexts?",
                    f"Exposition, class discussion, worked examples, and structured practice on {sub}.",
                    "",
                    f"KLB Secondary {subj} Bk {grade[-1]}, charts, past KCSE papers",
                    f"KLB Secondary {subj} Bk {grade[-1]}",
                    f"Longhorn Secondary {subj} Bk {grade[-1]}",
                    "",
                    pgs,
                    "Oral questions, structured essay/calculation tasks, CAT",
                ))

    with conn.cursor() as cur:
        cur.execute("ALTER TABLE cbe_curriculum_bank ADD COLUMN IF NOT EXISTS seq_order INT DEFAULT 1;")
        execute_values(
            cur,
            """
            INSERT INTO cbe_curriculum_bank (
                curriculum, grade, learning_area, seq_order, strand, sub_strand,
                learning_outcomes, key_inquiry_q, learning_experiences,
                core_comp_values_pcis, learning_resources,
                coursebook_1, coursebook_2, coursebook_3,
                reference_pages, assessment_methods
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
            entries,
        )
    conn.commit()
