from psycopg2.extras import execute_values

# ==============================================================================
# 1. LEVEL-TO-SUBJECT MAPS (CBC/CBE & 8-4-4)
# ==============================================================================
CBC_LEVEL_SUBJECT_MAP = {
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
    "Grade 1": [
        "English",
        "Kiswahili",
        "Indigenous Language",
        "Mathematics",
        "Environmental Activities",
        "Creative Activities",
        "Christian Religious Education (CRE)",
        "Islamic Religious Education (IRE)",
        "Hindu Religious Education (HRE)",
    ],
    "Grade 2": [
        "English",
        "Kiswahili",
        "Indigenous Language",
        "Mathematics",
        "Environmental Activities",
        "Creative Activities",
        "Christian Religious Education (CRE)",
        "Islamic Religious Education (IRE)",
        "Hindu Religious Education (HRE)",
    ],
    "Grade 3": [
        "English",
        "Kiswahili",
        "Indigenous Language",
        "Mathematics",
        "Environmental Activities",
        "Creative Activities",
        "Christian Religious Education (CRE)",
        "Islamic Religious Education (IRE)",
        "Hindu Religious Education (HRE)",
    ],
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
    "Grade 10": [
        "English",
        "Kiswahili",
        "Core Mathematics",
        "Essential Mathematics",
        "Community Service Learning (CSL)",
        "Biology",
        "Chemistry",
        "Physics",
        "Computer Studies",
        "Agriculture",
        "Home Science",
        "Geography",
        "History and Citizenship",
        "Business Studies",
        "Christian Religious Education (CRE)",
        "Islamic Religious Education (IRE)",
        "Music and Dance",
        "Fine Arts",
        "Sports and Recreation",
    ],
    "Grade 11": [
        "English",
        "Kiswahili",
        "Core Mathematics",
        "Essential Mathematics",
        "Community Service Learning (CSL)",
        "Biology",
        "Chemistry",
        "Physics",
        "Computer Studies",
        "Agriculture",
        "Home Science",
        "Geography",
        "History and Citizenship",
        "Business Studies",
        "Christian Religious Education (CRE)",
        "Islamic Religious Education (IRE)",
        "Music and Dance",
        "Fine Arts",
        "Sports and Recreation",
    ],
    "Grade 12": [
        "English",
        "Kiswahili",
        "Core Mathematics",
        "Essential Mathematics",
        "Community Service Learning (CSL)",
        "Biology",
        "Chemistry",
        "Physics",
        "Computer Studies",
        "Agriculture",
        "Home Science",
        "Geography",
        "History and Citizenship",
        "Business Studies",
        "Christian Religious Education (CRE)",
        "Islamic Religious Education (IRE)",
        "Music and Dance",
        "Fine Arts",
        "Sports and Recreation",
    ],
}

EIGHT_FOUR_FOUR_PRIMARY_SUBJECTS = [
    "English",
    "Kiswahili",
    "Mathematics",
    "Science",
    "Social Studies",
    "Christian Religious Education (CRE)",
    "Islamic Religious Education (IRE)",
]

EIGHT_FOUR_FOUR_SECONDARY_SUBJECTS = [
    "English",
    "Kiswahili",
    "Mathematics",
    "Biology",
    "Chemistry",
    "Physics",
    "Geography",
    "History and Government",
    "Christian Religious Education (CRE)",
    "Islamic Religious Education (IRE)",
    "Business Studies",
    "Agriculture",
    "Computer Studies",
    "Home Science",
]

CBC_COURSEBOOKS = {
    "Language Activities": ("KLB Skillgrow Language Activities", "Moran Language Activities", "Longhorn Language Activities"),
    "Mathematical Activities": ("KLB Skillgrow Mathematical Activities", "Moran Mathematical Activities", "Longhorn Mathematical Activities"),
    "Environmental Activities": ("KLB Environmental Activities", "Moran Environmental Activities", "Longhorn Environmental Activities"),
    "Psychomotor and Creative Activities": ("KLB Psychomotor & Creative", "Moran Creative Activities", "Longhorn Creative Activities"),
    "Creative Activities": ("KLB Creative Activities", "Moran Creative Activities", "Longhorn Creative Activities"),
    "Mathematics": ("KLB Visionary / Top Scholar Mathematics", "Moran Mentor Mathematics", "Longhorn Champion Mathematics"),
    "Core Mathematics": ("KLB Senior Core Mathematics", "Moran Senior Mathematics", "Oxford Senior Mathematics"),
    "Essential Mathematics": ("KLB Essential Mathematics", "Moran Essential Mathematics", "Longhorn Essential Mathematics"),
    "English": ("KLB Skills / Visionary English", "Moran Excelling in English", "Oxford Head Start English"),
    "Kiswahili": ("KLB Kiswahili Dadisi", "Moran Kiswahili Fasaha", "Longhorn Kiswahili Kitukuzwe"),
    "Integrated Science": ("KLB Top Scholar Integrated Science", "Moran Integrated Science", "Spotlight Integrated Science"),
    "Science and Technology": ("KLB Science and Technology", "Moran Everyday Science & Tech", "Longhorn Science & Technology"),
    "Pre-Technical Studies": ("KLB Pre-Technical Studies", "Moran Pre-Technical Studies", "Longhorn Pre-Technical Studies"),
    "Agriculture and Nutrition": ("KLB Agriculture & Nutrition", "Moran Agriculture & Nutrition", "Oxford Agriculture & Nutrition"),
    "Social Studies": ("KLB Top Scholar Social Studies", "Moran Social Studies", "Longhorn Social Studies"),
    "Creative Arts and Sports": ("KLB Creative Arts & Sports", "Moran Creative Arts & Sports", "Longhorn Creative Arts & Sports"),
    "Creative Arts": ("KLB Creative Arts", "Moran Creative Arts", "Longhorn Creative Arts"),
    "Biology": ("KLB Senior Biology", "Moran Senior Biology", "Oxford Senior Biology"),
    "Chemistry": ("KLB Senior Chemistry", "Moran Senior Chemistry", "Oxford Senior Chemistry"),
    "Physics": ("KLB Senior Physics", "Moran Senior Physics", "Oxford Senior Physics"),
    "Business Studies": ("KLB Senior Business Studies", "Moran Senior Business Studies", "Longhorn Senior Business Studies"),
}

# ==============================================================================
# PART 1: PRE-PRIMARY (PP1–PP2) & LOWER PRIMARY (GRADE 1–3)
# ==============================================================================
CBC_EARLY_YEARS_SYLLABUS = {
    # ---------------- PP1 ----------------
    ("PP1", "Language Activities"): [
        ("1.0 Listening and Speaking", "1.1 Common Greetings, Farewell & Polite Language", "KLB Skillgrow PP1 pp. 1–16"),
        ("1.0 Listening and Speaking", "1.2 Listening for Enjoyment, Rhymes & Simple Instructions", "KLB Skillgrow PP1 pp. 17–34"),
        ("2.0 Reading Readiness", "2.1 Book Handling, Picture Reading & Letter Sounds (a–m)", "KLB Skillgrow PP1 pp. 35–58"),
        ("3.0 Writing Readiness", "3.1 Scribbling, Pattern Tracing & Letter Formation", "KLB Skillgrow PP1 pp. 59–78"),
    ],
    ("PP1", "Mathematical Activities"): [
        ("1.0 Classification", "1.1 Sorting, Grouping, Matching & Pairing Objects", "KLB Skillgrow Math PP1 pp. 1–24"),
        ("2.0 Numbers", "2.1 Rote Counting (1–10) & Number Recognition (1–5)", "KLB Skillgrow Math PP1 pp. 25–52"),
        ("3.0 Measurement", "3.1 Comparing Size (Big/Small), Length & Daily Routine", "KLB Skillgrow Math PP1 pp. 53–74"),
    ],
    ("PP1", "Environmental Activities"): [
        ("1.0 Social Environment", "1.1 Myself, Parts of the Body & My Family", "KLB Env PP1 pp. 1–26"),
        ("2.0 Health Practices", "2.1 Handwashing, Oral Hygiene & Cleanliness", "KLB Env PP1 pp. 27–48"),
        ("3.0 Natural Environment", "3.1 Plants, Animals & Weather in Our Compound", "KLB Env PP1 pp. 49–72"),
    ],
    ("PP1", "Psychomotor and Creative Activities"): [
        ("1.0 Picture Making & Craft", "1.1 Scribbling, Doodling, Painting & Paper Tearing", "KLB Creative PP1 pp. 1–28"),
        ("2.0 Music & Movement", "2.1 Singing Games, Action Songs & Rhythm Clapping", "KLB Creative PP1 pp. 29–52"),
        ("3.0 Basic Motor Skills", "3.1 Walking, Running, Jumping & Balancing", "KLB Creative PP1 pp. 53–74"),
    ],
    ("PP1", "Religious Education Activities (CRE/IRE/HRE)"): [
        ("1.0 God's Creation", "1.1 Myself, My Family & Plants/Animals Created by God", "KLB RE PP1 pp. 1–24"),
        ("2.0 Worship & Moral Values", "2.1 Simple Prayers, Gratitude, Sharing & Obedience", "KLB RE PP1 pp. 25–48"),
    ],

    # ---------------- PP2 ----------------
    ("PP2", "Language Activities"): [
        ("1.0 Listening and Speaking", "1.1 News Telling, Storytelling & Articulation of Sounds", "KLB Skillgrow PP2 pp. 1–22"),
        ("2.0 Reading", "2.1 Phonic Awareness (a–z), Three-Letter Words & Picture Stories", "KLB Skillgrow PP2 pp. 23–54"),
        ("3.0 Writing", "3.1 Posture, Pencil Grip, Letter Writing & Simple Words", "KLB Skillgrow PP2 pp. 55–82"),
    ],
    ("PP2", "Mathematical Activities"): [
        ("1.0 Classification & Patterns", "1.1 Ordering, Sequencing & Creating Colour/Shape Patterns", "KLB Skillgrow Math PP2 pp. 1–24"),
        ("2.0 Numbers", "2.1 Counting (1–20), Number Value (1–9) & Putting Together", "KLB Skillgrow Math PP2 pp. 25–60"),
        ("3.0 Measurement", "3.1 Mass (Heavy/Light), Capacity, Kenyan Coins & Days of the Week", "KLB Skillgrow Math PP2 pp. 61–88"),
    ],
    ("PP2", "Environmental Activities"): [
        ("1.0 Social Environment", "1.1 Our Home, School Environment & Neighbourhood", "KLB Env PP2 pp. 1–28"),
        ("2.0 Health & Safety", "2.1 Healthy Foods, Toileting & Safe Play", "KLB Env PP2 pp. 29–54"),
        ("3.0 Natural Environment", "3.1 Water Sources, Soil Play & Weather Changes", "KLB Env PP2 pp. 55–80"),
    ],
    ("PP2", "Psychomotor and Creative Activities"): [
        ("1.0 Creative Arts & Craft", "1.1 Colouring, Modelling with Clay/Dough & Collage", "KLB Creative PP2 pp. 1–30"),
        ("2.0 Performing Arts", "2.1 Traditional Singing Games & Percussion Instruments", "KLB Creative PP2 pp. 31–56"),
        ("3.0 Physical Play", "3.1 Throwing, Catching, Skipping & Water Safety", "KLB Creative PP2 pp. 57–80"),
    ],
    ("PP2", "Religious Education Activities (CRE/IRE/HRE)"): [
        ("1.0 Creation & Sacred Texts", "1.1 Caring for Creation & Respecting Holy Books", "KLB RE PP2 pp. 1–28"),
        ("2.0 Places of Worship & Celebrations", "2.1 Church/Mosque/Temple Etiquette & Religious Festivals", "KLB RE PP2 pp. 29–54"),
    ],

    # ---------------- GRADE 1 ----------------
    ("Grade 1", "English"): [
        ("1.0 Listening and Speaking", "1.1 Welcome & Greetings, School & Family Vocabulary", "KLB Early Grade English Bk 1 pp. 1–32"),
        ("2.0 Reading", "2.1 Phonemic Awareness, Blending Sounds & Short Sentences", "KLB Early Grade English Bk 1 pp. 33–74"),
        ("3.0 Language Use (Grammar)", "3.1 Naming Words (Nouns), Action Words (Verbs) & Pronouns", "KLB Early Grade English Bk 1 pp. 75–112"),
        ("4.0 Writing", "4.1 Pre-Writing, Handwriting Legibility & Guided Sentences", "KLB Early Grade English Bk 1 pp. 113–144"),
    ],
    ("Grade 1", "Kiswahili"): [
        ("1.0 Kusikiliza na Kuzungumza", "1.1 Maamkuzi, Adabu, Familia na Mwili Wangu", "KLB Kiswahili Dadisi Gredi 1 uk. 1–34"),
        ("2.0 Kusoma", "2.1 Kutambua Sauti, Silabi na Maneno Rahisi", "KLB Kiswahili Dadisi Gredi 1 uk. 35–72"),
        ("3.0 Kuandika", "3.1 Kuandika Herufi, Silabi na Maneno kwa Hati Nadhifu", "KLB Kiswahili Dadisi Gredi 1 uk. 73–108"),
        ("4.0 Sarufi", "4.1 Majina ya Vitu, Nafsi na Viashiria", "KLB Kiswahili Dadisi Gredi 1 uk. 109–138"),
    ],
    ("Grade 1", "Mathematics"): [
        ("1.0 Numbers", "1.1 Pre-Number Activities & Whole Numbers up to 100", "KLB Visionary Math Bk 1 pp. 1–42"),
        ("1.0 Numbers", "1.2 Addition & Subtraction up to 20", "KLB Visionary Math Bk 1 pp. 43–78"),
        ("2.0 Measurement", "2.1 Length, Mass, Capacity, Time & Kenyan Currency", "KLB Visionary Math Bk 1 pp. 79–118"),
        ("3.0 Geometry", "3.1 Straight/Curved Lines & Basic Shapes (Circle, Triangle, Rectangle)", "KLB Visionary Math Bk 1 pp. 119–142"),
    ],
    ("Grade 1", "Environmental Activities"): [
        ("1.0 Social Environment", "1.1 Cleaning My Body, Our Home & Family Needs", "KLB Env Activities Bk 1 pp. 1–36"),
        ("2.0 Natural Environment", "2.1 Weather & Sky, Soil & Sound in Our Environment", "KLB Env Activities Bk 1 pp. 37–74"),
        ("3.0 Resources in Our Environment", "3.1 Water Sources, Uses & Caring for Plants/Animals", "KLB Env Activities Bk 1 pp. 75–112"),
    ],
    ("Grade 1", "Creative Activities"): [
        ("1.0 Creating and Executing", "1.1 Drawing Lines/Shapes, Painting & Singing Games", "KLB Creative Activities Bk 1 pp. 1–44"),
        ("2.0 Performing and Displaying", "2.1 Hopping, Stretching, Rhythm & Simple Percussion", "KLB Creative Activities Bk 1 pp. 45–88"),
        ("3.0 Appreciation", "3.1 Displaying & Talking About Own and Others' Artworks", "KLB Creative Activities Bk 1 pp. 89–114"),
    ],
    ("Grade 1", "Christian Religious Education (CRE)"): [
        ("1.0 Creation", "1.1 Self-Awareness, My Family & Creation of Plants/Animals", "KLB CRE Bk 1 pp. 1–28"),
        ("2.0 The Holy Bible", "2.1 Physical Handling of the Bible, David & Goliath, Joseph", "KLB CRE Bk 1 pp. 29–56"),
        ("3.0 The Early Life of Jesus Christ", "3.1 Birth of Jesus, Wise Men & Jesus in the Temple", "KLB CRE Bk 1 pp. 57–84"),
        ("4.0 Christian Values & The Church", "4.1 Sharing, Obedience, Honesty & The Church as a House of God", "KLB CRE Bk 1 pp. 85–112"),
    ],

    # ---------------- GRADE 2 ----------------
    ("Grade 2", "English"): [
        ("1.0 Listening and Speaking", "1.1 Polite Requests, Transport, Time & Weather", "KLB Early Grade English Bk 2 pp. 1–36"),
        ("2.0 Reading", "2.1 Consonant Blends, Digraphs, Fluency & Comprehension", "KLB Early Grade English Bk 2 pp. 37–82"),
        ("3.0 Language Use (Grammar)", "3.1 Plurals, Present/Past Tense, Prepositions & Adjectives", "KLB Early Grade English Bk 2 pp. 83–124"),
        ("4.0 Writing", "4.1 Punctuation (Capital Letters, Full Stop), Spelling & Short Paragraphs", "KLB Early Grade English Bk 2 pp. 125–156"),
    ],
    ("Grade 2", "Kiswahili"): [
        ("1.0 Kusikiliza na Kuzungumza", "1.1 Shuleni, Haki za Watoto, Usafiri na Wanyama", "KLB Kiswahili Dadisi Gredi 2 uk. 1–38"),
        ("2.0 Kusoma", "2.1 Kusoma Vifungu Vifupi kwa Ufasaha na Ufahamu", "KLB Kiswahili Dadisi Gredi 2 uk. 39–80"),
        ("3.0 Kuandika", "3.1 Imla, Alama za Uakifishaji na Insha Fupi", "KLB Kiswahili Dadisi Gredi 2 uk. 81–118"),
        ("4.0 Sarufi", "4.1 Umoja na Wingi, Nyakati (Uliopo/Uliopita) na Vivumishi", "KLB Kiswahili Dadisi Gredi 2 uk. 119–150"),
    ],
    ("Grade 2", "Mathematics"): [
        ("1.0 Numbers", "1.1 Place Value up to 100, Addition & Subtraction up to 100", "KLB Visionary Math Bk 2 pp. 1–52"),
        ("1.0 Numbers", "1.2 Multiplication (up to 5x5), Division & Fractions (1/2, 1/4)", "KLB Visionary Math Bk 2 pp. 53–88"),
        ("2.0 Measurement", "2.1 Metres, Kilograms, Litres, Clock Time & Kenyan Notes/Coins", "KLB Visionary Math Bk 2 pp. 89–132"),
        ("3.0 Geometry", "3.1 Lines, 2D Shapes & Making Patterns", "KLB Visionary Math Bk 2 pp. 133–158"),
    ],
    ("Grade 2", "Environmental Activities"): [
        ("1.0 Social Environment", "1.1 Our Home & School Cleanliness, Child Rights & Responsibilities", "KLB Env Activities Bk 2 pp. 1–40"),
        ("2.0 Natural Environment", "2.1 Weather Conditions, Soil Types & Light/Shadow", "KLB Env Activities Bk 2 pp. 41–82"),
        ("3.0 Resources in Our Environment", "3.1 Water Conservation, Plant Parts & Domestic Animals", "KLB Env Activities Bk 2 pp. 83–122"),
    ],
    ("Grade 2", "Creative Activities"): [
        ("1.0 Creating and Executing", "1.1 Drawing Forms, Paper Craft, Collage & Melodic Songs", "KLB Creative Activities Bk 2 pp. 1–48"),
        ("2.0 Performing and Displaying", "2.1 Jumping for Height, Turning, Dancing & Wind Instruments", "KLB Creative Activities Bk 2 pp. 49–94"),
        ("3.0 Appreciation", "3.1 Critiquing Musical Performances & Visual Artworks", "KLB Creative Activities Bk 2 pp. 95–122"),
    ],
    ("Grade 2", "Christian Religious Education (CRE)"): [
        ("1.0 Creation", "1.1 Self-Awareness, My Relatives & Work/Responsibilities", "KLB CRE Bk 2 pp. 1–28"),
        ("2.0 The Holy Bible", "2.1 Divisions of the Bible, Call of Samuel, Noah & Daniel", "KLB CRE Bk 2 pp. 29–60"),
        ("3.0 The Early Life of Jesus Christ", "3.1 Kindness of Jesus, Calming the Storm & Feeding 5,000", "KLB CRE Bk 2 pp. 61–90"),
        ("4.0 Christian Values & The Church", "4.1 Forgiveness, Responsibility, Prayer & Fellowship", "KLB CRE Bk 2 pp. 91–120"),
    ],

    # ---------------- GRADE 3 ----------------
    ("Grade 3", "English"): [
        ("1.0 Listening and Speaking", "1.1 Activities at Home/School, Occupations, Technology & Safety", "KLB Early Grade English Bk 3 pp. 1–40"),
        ("2.0 Reading", "2.1 Silent Reading, Vocabulary Building & Passage Comprehension", "KLB Early Grade English Bk 3 pp. 41–88"),
        ("3.0 Language Use (Grammar)", "3.1 Irregular Plurals, Conjunctions, Comparatives & Question Tags", "KLB Early Grade English Bk 3 pp. 89–132"),
        ("4.0 Writing", "4.1 Guided Composition, Friendly Notes & Neat Cursive Transition", "KLB Early Grade English Bk 3 pp. 133–168"),
    ],
    ("Grade 3", "Kiswahili"): [
        ("1.0 Kusikiliza na Kuzungumza", "1.1 Uzalendo, Shambani, Miezi ya Mwaka na Afya Bora", "KLB Kiswahili Dadisi Gredi 3 uk. 1–42"),
        ("2.0 Kusoma", "2.1 Hadithi Fupi, Mashairi Rahisi na Maswali ya Ufahamu", "KLB Kiswahili Dadisi Gredi 3 uk. 43–86"),
        ("3.0 Kuandika", "3.1 Insha za Maelezo, Barua Fupi na Tahajia Sahihi", "KLB Kiswahili Dadisi Gredi 3 uk. 87–126"),
        ("4.0 Sarufi", "4.1 Ngeli za Nomino, Vitenzi, Vielezi na Viunganishi", "KLB Kiswahili Dadisi Gredi 3 uk. 127–162"),
    ],
    ("Grade 3", "Mathematics"): [
        ("1.0 Numbers", "1.1 Place Value up to 1,000, Addition & Subtraction up to 1,000", "KLB Visionary Math Bk 3 pp. 1–54"),
        ("1.0 Numbers", "1.2 Multiplication (up to 10x10), Division & Fractions (1/2, 1/4, 1/8)", "KLB Visionary Math Bk 3 pp. 55–96"),
        ("2.0 Measurement", "2.1 Length, Mass, Capacity, Time (Hours/Minutes) & Shopping", "KLB Visionary Math Bk 3 pp. 97–142"),
        ("3.0 Geometry", "3.1 Position & Direction, Shapes & Geometric Patterns", "KLB Visionary Math Bk 3 pp. 143–170"),
    ],
    ("Grade 3", "Environmental Activities"): [
        ("1.0 Social Environment", "1.1 Our Community, Cultural Events & Safe Travel", "KLB Env Activities Bk 3 pp. 1–44"),
        ("2.0 Natural Environment", "2.1 Weather Instruments, Soil Conservation & Heat Energy", "KLB Env Activities Bk 3 pp. 45–88"),
        ("3.0 Resources in Our Environment", "3.1 Water Purification, Plant Care & Animal Welfare", "KLB Env Activities Bk 3 pp. 89–130"),
    ],
    ("Grade 3", "Creative Activities"): [
        ("1.0 Creating and Executing", "1.1 Painting, Mosaic, Pottery & Kenyan Folk Songs", "KLB Creative Activities Bk 3 pp. 1–52"),
        ("2.0 Performing and Displaying", "2.1 Athletics Basics, Gymnastics, Descant Recorder & Dance", "KLB Creative Activities Bk 3 pp. 53–102"),
        ("3.0 Appreciation", "3.1 Exhibiting Artworks & Reviewing Cultural Performances", "KLB Creative Activities Bk 3 pp. 103–132"),
    ],
    ("Grade 3", "Christian Religious Education (CRE)"): [
        ("1.0 Creation", "1.1 Self-Awareness, Emotions & Choice Making", "KLB CRE Bk 3 pp. 1–30"),
        ("2.0 The Holy Bible", "2.1 Moses & The Burning Bush, Jonah, Naaman & Three Hebrew Men", "KLB CRE Bk 3 pp. 31–64"),
        ("3.0 The Early Life of Jesus Christ", "3.1 Miracles of Jesus, The Good Samaritan & The Lost Sheep", "KLB CRE Bk 3 pp. 65–96"),
        ("4.0 Christian Values & The Church", "4.1 Honesty, Thankfulness, Respect & Serving Others in Church", "KLB CRE Bk 3 pp. 97–128"),
    ],
}
# ==============================================================================
# PART 2: UPPER PRIMARY (GRADE 4–6)
# ==============================================================================
CBC_UPPER_PRIMARY_SYLLABUS = {
    # ---------------- GRADE 4 ----------------
    ("Grade 4", "English"): [
        ("1.0 Listening and Speaking", "1.1 Pronunciation & Vocabulary (Family, Celebrations, Etiquette & Technology)", "KLB Visionary English Bk 4 pp. 1–42"),
        ("2.0 Reading", "2.1 Intensive Reading, Dictionary Skills & Comprehension", "KLB Visionary English Bk 4 pp. 43–88"),
        ("3.0 Grammar in Use", "3.1 Determiners, Regular/Irregular Verbs, Tense & Adverbs", "KLB Visionary English Bk 4 pp. 89–134"),
        ("4.0 Writing", "4.1 Guided Narrative Composition, Friendly Letters & Punctuation", "KLB Visionary English Bk 4 pp. 135–172"),
    ],
    ("Grade 4", "Kiswahili"): [
        ("1.0 Kusikiliza na Kuzungumza", "1.1 Matamshi Bora, Maamkuzi, Heshima na Mazingira", "KLB Kiswahili Dadisi Gredi 4 uk. 1–44"),
        ("2.0 Kusoma", "2.1 Kusoma kwa Ufahamu, Hadithi na Matumizi ya Kamusi", "KLB Kiswahili Dadisi Gredi 4 uk. 45–90"),
        ("3.0 Kuandika", "3.1 Insha ya Wasifu, Barua ya Kirafiki na Tahajia", "KLB Kiswahili Dadisi Gredi 4 uk. 91–132"),
        ("4.0 Sarufi", "4.1 Ngeli za Nomino (A-WA, U-I, KI-VI), Vivumishi na Nyakati", "KLB Kiswahili Dadisi Gredi 4 uk. 133–174"),
    ],
    ("Grade 4", "Mathematics"): [
        ("1.0 Numbers", "1.1 Whole Numbers & Place Value up to 10,000", "KLB Visionary Math Bk 4 pp. 1–18"),
        ("1.0 Numbers", "1.2 Addition, Subtraction, Multiplication & Division", "KLB Visionary Math Bk 4 pp. 19–56"),
        ("1.0 Numbers", "1.3 Fractions & Decimals", "KLB Visionary Math Bk 4 pp. 57–82"),
        ("2.0 Measurement", "2.1 Length, Mass, Capacity & Time", "KLB Visionary Math Bk 4 pp. 83–128"),
        ("2.0 Measurement", "2.2 Money (Kenyan Currency & Shopping Bills)", "KLB Visionary Math Bk 4 pp. 129–146"),
        ("3.0 Geometry", "3.1 Position, Direction, Angles & 2D Shapes", "KLB Visionary Math Bk 4 pp. 147–172"),
        ("4.0 Data Handling & Algebra", "4.1 Data Collection, Pictographs & Simple Equations", "KLB Visionary Math Bk 4 pp. 173–196"),
    ],
    ("Grade 4", "Science and Technology"): [
        ("1.0 Living Things", "1.1 Plants (Classification & Characteristics)", "KLB Science & Tech Bk 4 pp. 1–26"),
        ("1.0 Living Things", "1.2 Animals (Vertebrates & Invertebrates)", "KLB Science & Tech Bk 4 pp. 27–52"),
        ("1.0 Living Things", "1.3 Human Digestive System & Teeth Care", "KLB Science & Tech Bk 4 pp. 53–78"),
        ("2.0 Environment & Matter", "2.1 Air, Water Pollution & Sanitation", "KLB Science & Tech Bk 4 pp. 79–106"),
        ("2.0 Environment & Matter", "2.2 States of Matter (Solids, Liquids & Gases)", "KLB Science & Tech Bk 4 pp. 107–130"),
        ("3.0 Force, Energy & Digital Tech", "3.1 Force, Light, Sound & Digital Devices", "KLB Science & Tech Bk 4 pp. 131–164"),
    ],
    ("Grade 4", "Social Studies"): [
        ("1.0 Natural and Built Environments", "1.1 Compass Direction & Physical Features in the County", "KLB Social Studies Bk 4 pp. 1–32"),
        ("2.0 People and Population", "2.1 Interdependence of People & Population Distribution", "KLB Social Studies Bk 4 pp. 33–62"),
        ("3.0 Culture and Social Organizations", "3.1 Aspects of Traditional Culture & School Routine", "KLB Social Studies Bk 4 pp. 63–90"),
        ("4.0 Resources and Economic Activities", "4.1 Economic Activities, Trade & Industries in the County", "KLB Social Studies Bk 4 pp. 91–124"),
        ("5.0 Citizenship & Governance", "5.1 Good Citizenship, Peace & County Governance", "KLB Social Studies Bk 4 pp. 125–156"),
    ],
    ("Grade 4", "Agriculture and Nutrition"): [
        ("1.0 Conservation of Resources", "1.1 Soil Conservation & Water Harvesting", "KLB Agri & Nutrition Bk 4 pp. 1–28"),
        ("2.0 Food Production Processes", "2.1 Growing Fruits, Vegetables & Domestic Animals", "KLB Agri & Nutrition Bk 4 pp. 29–68"),
        ("3.0 Hygiene Practices", "3.1 Personal Hygiene & Home Cleanliness", "KLB Agri & Nutrition Bk 4 pp. 69–96"),
        ("4.0 Production Techniques", "4.1 Basic Sewing Stitches & Kitchen Utensils Care", "KLB Agri & Nutrition Bk 4 pp. 97–128"),
    ],
    ("Grade 4", "Creative Arts"): [
        ("1.0 Creating and Executing", "1.1 Drawing, Crayon Etching, Clay Modelling & Folk Songs", "KLB Creative Arts Bk 4 pp. 1–48"),
        ("2.0 Performing and Displaying", "2.1 Athletics (Sprints), Ball Games, Gymnastics & Descant Recorder", "KLB Creative Arts Bk 4 pp. 49–102"),
        ("3.0 Appreciation", "3.1 Critiquing Visual Artworks & Musical Performances", "KLB Creative Arts Bk 4 pp. 103–134"),
    ],
    ("Grade 4", "Christian Religious Education (CRE)"): [
        ("1.0 Creation", "1.1 Self-Awareness, Thoughts/Feelings & Making Good Choices", "KLB CRE Bk 4 pp. 1–32"),
        ("2.0 The Holy Bible", "2.1 Respect for the Bible, Zacchaeus, Balaam & Samson", "KLB CRE Bk 4 pp. 33–68"),
        ("3.0 The Life of Jesus Christ", "3.1 Birth of John the Baptist, Healing of Blind Bartimaeus & Ten Lepers", "KLB CRE Bk 4 pp. 69–104"),
        ("4.0 Christian Values & The Church", "4.1 Trust, Truthfulness, Obedience & Holy Communion", "KLB CRE Bk 4 pp. 105–138"),
    ],

    # ---------------- GRADE 5 ----------------
    ("Grade 5", "English"): [
        ("1.0 Listening and Speaking", "1.1 Oral Narratives, Debates, Health & Nutrition Vocabulary", "KLB Visionary English Bk 5 pp. 1–44"),
        ("2.0 Reading", "2.1 Extensive Reading, Summarizing & Inference Skills", "KLB Visionary English Bk 5 pp. 45–92"),
        ("3.0 Grammar in Use", "3.1 Collective Nouns, Pronouns, Prepositions, Conjunctions & Order of Adjectives", "KLB Visionary English Bk 5 pp. 93–140"),
        ("4.0 Writing", "4.1 Descriptive Essays, Narrative Compositions & Formal Invitations", "KLB Visionary English Bk 5 pp. 141–178"),
    ],
    ("Grade 5", "Kiswahili"): [
        ("1.0 Kusikiliza na Kuzungumza", "1.1 Mapishi, Mazungumzo ya Simu, Methali na Nahau", "KLB Kiswahili Dadisi Gredi 5 uk. 1–46"),
        ("2.0 Kusoma", "2.1 Kusoma kwa Kina, Mashairi na Makala ya Kisayansi", "KLB Kiswahili Dadisi Gredi 5 uk. 47–94"),
        ("3.0 Kuandika", "3.1 Insha ya Masimulizi, Insha ya Maelezo na Barua Rasmi", "KLB Kiswahili Dadisi Gredi 5 uk. 95–138"),
        ("4.0 Sarufi", "4.1 Ngeli za Nomino (LI-YA, U-ZI, I-ZI), Vinyume na Nyakati", "KLB Kiswahili Dadisi Gredi 5 uk. 139–180"),
    ],
    ("Grade 5", "Mathematics"): [
        ("1.0 Numbers", "1.1 Whole Numbers up to 100,000, LCM & GCD", "KLB Visionary Math Bk 5 pp. 1–32"),
        ("1.0 Numbers", "1.2 Fractions, Decimals & Percentages", "KLB Visionary Math Bk 5 pp. 33–74"),
        ("2.0 Measurement", "2.1 Length, Perimeter, Area, Volume & Capacity", "KLB Visionary Math Bk 5 pp. 75–126"),
        ("2.0 Measurement", "2.2 Mass, Time & Money (Budgets & Taxes)", "KLB Visionary Math Bk 5 pp. 127–162"),
        ("3.0 Geometry", "3.1 Lines, Angles & 3D Objects", "KLB Visionary Math Bk 5 pp. 163–192"),
        ("4.0 Data Handling & Algebra", "4.1 Frequency Tables, Bar Graphs & Algebraic Expressions", "KLB Visionary Math Bk 5 pp. 193–218"),
    ],
    ("Grade 5", "Science and Technology"): [
        ("1.0 Living Things", "1.1 Classification of Plants & Fungi", "KLB Science & Tech Bk 5 pp. 1–28"),
        ("1.0 Living Things", "1.2 Human Breathing & Circulatory Systems", "KLB Science & Tech Bk 5 pp. 29–64"),
        ("2.0 Matter & Mixtures", "2.1 Mixtures, Separating Mixtures & Water Conservation", "KLB Science & Tech Bk 5 pp. 65–98"),
        ("3.0 Force, Energy & Coding", "3.1 Sound, Heat Transfer, Gravity & Scratch Coding", "KLB Science & Tech Bk 5 pp. 99–148"),
    ],
    ("Grade 5", "Social Studies"): [
        ("1.0 Natural and Built Environments", "1.1 Elements of a Map, Position & Size of Kenya", "KLB Social Studies Bk 5 pp. 1–38"),
        ("2.0 People and Population", "2.1 Language Groups in Kenya & Population Distribution", "KLB Social Studies Bk 5 pp. 39–72"),
        ("3.0 Culture and Social Organizations", "3.1 African Traditional Education & School Administration", "KLB Social Studies Bk 5 pp. 73–98"),
        ("4.0 Resources and Economic Activities", "4.1 Agriculture, Mining, Fishing, Wildlife & Transport in Kenya", "KLB Social Studies Bk 5 pp. 99–144"),
        ("5.0 Political Systems & Governance", "5.1 Traditional Leadership, Early Resistance & National Government", "KLB Social Studies Bk 5 pp. 145–182"),
    ],
    ("Grade 5", "Agriculture and Nutrition"): [
        ("1.0 Conservation of Resources", "1.1 Soil Erosion Control & Water Conservation in Farming", "KLB Agri & Nutrition Bk 5 pp. 1–32"),
        ("2.0 Food Production Processes", "2.1 Crop Establishment, Nursery Management & Poultry Rearing", "KLB Agri & Nutrition Bk 5 pp. 33–78"),
        ("3.0 Hygiene Practices", "3.1 Food Hygiene, Preservation & Kitchen Safety", "KLB Agri & Nutrition Bk 5 pp. 79–108"),
        ("4.0 Production Techniques", "4.1 Repairing Garments & Balanced Meal Preparation", "KLB Agri & Nutrition Bk 5 pp. 109–142"),
    ],
    ("Grade 5", "Creative Arts"): [
        ("1.0 Creating and Executing", "1.1 Still-Life Drawing, Montage, Weaving & Kenyan Folk Dances", "KLB Creative Arts Bk 5 pp. 1–52"),
        ("2.0 Performing and Displaying", "2.1 Relays, Hurdles, Volleyball, Swimming & Melodic Composition", "KLB Creative Arts Bk 5 pp. 53–108"),
        ("3.0 Appreciation", "3.1 Analysis of Kenyan Cultural Dances & Craft Exhibitions", "KLB Creative Arts Bk 5 pp. 109–138"),
    ],
    ("Grade 5", "Christian Religious Education (CRE)"): [
        ("1.0 Creation", "1.1 Talents & Abilities, Human Beings as Co-Workers with God", "KLB CRE Bk 5 pp. 1–34"),
        ("2.0 The Holy Bible", "2.1 The Fall of Man, Noah's Covenant, King Solomon & Elijah", "KLB CRE Bk 5 pp. 35–72"),
        ("3.0 The Life of Jesus Christ", "3.1 Baptism of Jesus, Sermon on the Mount & Parables of the Kingdom", "KLB CRE Bk 5 pp. 73–110"),
        ("4.0 The Church & Christian Living", "4.1 The Early Church, Fruits of the Holy Spirit & Substance Abuse Prevention", "KLB CRE Bk 5 pp. 111–146"),
    ],

    # ---------------- GRADE 6 ----------------
    ("Grade 6", "English"): [
        ("1.0 Listening and Speaking", "1.1 Public Speaking, Interviews, Environment & Trade Vocabulary", "KLB Visionary English Bk 6 pp. 1–46"),
        ("2.0 Reading", "2.1 Critical Reading, Note Making & Literary Appreciation", "KLB Visionary English Bk 6 pp. 47–96"),
        ("3.0 Grammar in Use", "3.1 Relative Pronouns, Active/Passive Voice, Direct/Indirect Speech & Conditionals", "KLB Visionary English Bk 6 pp. 97–148"),
        ("4.0 Writing", "4.1 Narrative, Expository & Persuasive Compositions, Official Letters", "KLB Visionary English Bk 6 pp. 149–188"),
    ],
    ("Grade 6", "Kiswahili"): [
        ("1.0 Kusikiliza na Kuzungumza", "1.1 Hotuba, Midahalo, Vitendawili na Misemo", "KLB Kiswahili Dadisi Gredi 6 uk. 1–48"),
        ("2.0 Kusoma", "2.1 Ufahamu wa Kifungu, Ushairi na Uchambuzi wa Wahusika", "KLB Kiswahili Dadisi Gredi 6 uk. 49–98"),
        ("3.0 Kuandika", "3.1 Insha ya Hoja, Hotuba Fupi na Ripoti", "KLB Kiswahili Dadisi Gredi 6 uk. 99–142"),
        ("4.0 Sarufi", "4.1 Ngeli za Nomino (PA-KU-MU, KU), Mnyambuliko wa Vitenzi na Ukanushaji", "KLB Kiswahili Dadisi Gredi 6 uk. 143–188"),
    ],
    ("Grade 6", "Mathematics"): [
        ("1.0 Numbers", "1.1 Whole Numbers up to 1,000,000, Squares & Square Roots", "KLB Visionary Math Bk 6 pp. 1–36"),
        ("1.0 Numbers", "1.2 Fractions, Decimals & Percentages", "KLB Visionary Math Bk 6 pp. 37–78"),
        ("2.0 Measurement", "2.1 Circumference, Area of Triangles/Quadrilaterals & Volume", "KLB Visionary Math Bk 6 pp. 79–134"),
        ("2.0 Measurement", "2.2 Speed, Temperature & Money (Profit, Loss & Simple Interest)", "KLB Visionary Math Bk 6 pp. 135–174"),
        ("3.0 Geometry", "3.1 Construction of Angles, Triangles & Scale Drawing", "KLB Visionary Math Bk 6 pp. 175–206"),
        ("4.0 Data Handling & Algebra", "4.1 Pie Charts, Line Graphs & Linear Equations", "KLB Visionary Math Bk 6 pp. 207–234"),
    ],
    ("Grade 6", "Science and Technology"): [
        ("1.0 Living Things", "1.1 Parts of a Flower, Pollination & Seed Dispersal", "KLB Science & Tech Bk 6 pp. 1–34"),
        ("1.0 Living Things", "1.2 Human Reproductive System & Adolescence Changes", "KLB Science & Tech Bk 6 pp. 35–66"),
        ("2.0 Matter & Environment", "2.1 Composition of Air, Rusting & Waste Management", "KLB Science & Tech Bk 6 pp. 67–102"),
        ("3.0 Force, Energy & Digital Tech", "3.1 Light Refraction, Simple Machines (Levers) & Spreadsheets", "KLB Science & Tech Bk 6 pp. 103–156"),
    ],
    ("Grade 6", "Social Studies"): [
        ("1.0 Natural and Built Environments", "1.1 Position, Size & Physical Features of Eastern Africa", "KLB Social Studies Bk 6 pp. 1–42"),
        ("2.0 People and Population", "2.1 Classification of Communities in Eastern Africa & Migration", "KLB Social Studies Bk 6 pp. 43–78"),
        ("3.0 Resources and Economic Activities", "3.1 Beef Farming, Fishing, Tourism & Trade in Eastern Africa", "KLB Social Studies Bk 6 pp. 79–128"),
        ("4.0 Political Systems & Governance", "4.1 Traditional Forms of Government & Regional Cooperation (EAC)", "KLB Social Studies Bk 6 pp. 129–164"),
        ("5.0 Citizenship & Human Rights", "5.1 Human Rights, Peace & Conflict Resolution", "KLB Social Studies Bk 6 pp. 165–192"),
    ],
    ("Grade 6", "Agriculture and Nutrition"): [
        ("1.0 Conservation of Resources", "1.1 Controlling Soil Erosion & Conserving Water/Wild Animals", "KLB Agri & Nutrition Bk 6 pp. 1–36"),
        ("2.0 Food Production Processes", "2.1 Organic Gardening, Creep Crops & Small Domestic Animals", "KLB Agri & Nutrition Bk 6 pp. 37–84"),
        ("3.0 Hygiene Practices", "3.1 Body Cleanliness, Laundry Work & Stain Removal", "KLB Agri & Nutrition Bk 6 pp. 85–116"),
        ("4.0 Production Techniques", "4.1 Crocheting, Baking & Stewing Meal Preparation", "KLB Agri & Nutrition Bk 6 pp. 117–152"),
    ],
    ("Grade 6", "Creative Arts"): [
        ("1.0 Creating and Executing", "1.1 Perspective Drawing, Tie & Dye, Pottery & East African Folk Songs", "KLB Creative Arts Bk 6 pp. 1–56"),
        ("2.0 Performing and Displaying", "2.1 High Jump, Football, Handball, Gymnastics & Ensemble Playing", "KLB Creative Arts Bk 6 pp. 57–114"),
        ("3.0 Appreciation", "3.1 Adjudicating Music/Drama Festivals & Art Portfolios", "KLB Creative Arts Bk 6 pp. 115–146"),
    ],
    ("Grade 6", "Christian Religious Education (CRE)"): [
        ("1.0 Creation", "1.1 My Purpose, Marriage & Family, Leisure Time Management", "KLB CRE Bk 6 pp. 1–36"),
        ("2.0 The Holy Bible", "2.1 The Ten Commandments, King David, Elisha & Prophets", "KLB CRE Bk 6 pp. 37–76"),
        ("3.0 The Life of Jesus Christ", "3.1 Miracles of Jesus (Lazarus), Passion, Death & Resurrection", "KLB CRE Bk 6 pp. 77–116"),
        ("4.0 The Church & Christian Living", "4.1 Apostles' Creed, Christian Suffering, Social Media & Integrity", "KLB CRE Bk 6 pp. 117–154"),
    ],
}
# ==============================================================================
# PART 3: JUNIOR SCHOOL (GRADE 7–9)
# ==============================================================================
CBC_JUNIOR_SCHOOL_SYLLABUS = {
    # ---------------- GRADE 7 ----------------
    ("Grade 7", "English"): [
        ("1.0 Listening and Speaking", "1.1 Conversational Skills, Oral Narratives, Stress & Intonation", "KLB Skills in English Bk 7 pp. 1–44"),
        ("2.0 Reading", "2.1 Reading Fluency, Intensive Comprehension, Poetry & Class Readers", "KLB Skills in English Bk 7 pp. 45–98"),
        ("3.0 Grammar in Use", "3.1 Word Classes (Nouns, Verbs, Adjectives, Adverbs), Tenses & Conjunctions", "KLB Skills in English Bk 7 pp. 99–148"),
        ("4.0 Writing", "4.1 Paragraphing, Narrative Compositions, Friendly Letters & Mechanics of Writing", "KLB Skills in English Bk 7 pp. 149–192"),
    ],
    ("Grade 7", "Kiswahili"): [
        ("1.0 Kusikiliza na Kuzungumza", "1.1 Maamkuzi, Mazungumzo, Fasihi Simulizi (Hadithi/Nyimbo) na Matamshi", "KLB Kiswahili Dadisi Gredi 7 uk. 1–48"),
        ("2.0 Kusoma", "2.1 Kusoma kwa Ufahamu, Novela, Ushairi na Mbinu za Lugha", "KLB Kiswahili Dadisi Gredi 7 uk. 49–102"),
        ("3.0 Kuandika", "3.1 Insha za Kubuni, Barua ya Kirafiki, Insha za Maelezo na Viakifishi", "KLB Kiswahili Dadisi Gredi 7 uk. 103–148"),
        ("4.0 Sarufi", "4.1 Aina za Maneno, Ngeli za Nomino, Nyakati na Hali", "KLB Kiswahili Dadisi Gredi 7 uk. 149–196"),
    ],
    ("Grade 7", "Mathematics"): [
        ("1.0 Numbers", "1.1 Whole Numbers, Place Value & Rounding Off", "KLB Top Scholar Bk 7 pp. 1–18"),
        ("1.0 Numbers", "1.2 Factors, Multiples, GCD & LCM", "KLB Top Scholar Bk 7 pp. 19–34"),
        ("1.0 Numbers", "1.3 Fractions and Decimals", "KLB Top Scholar Bk 7 pp. 35–58"),
        ("1.0 Numbers", "1.4 Squares and Square Roots", "KLB Top Scholar Bk 7 pp. 59–72"),
        ("2.0 Algebra", "2.1 Algebraic Expressions & Linear Equations", "KLB Top Scholar Bk 7 pp. 73–104"),
        ("2.0 Algebra", "2.2 Linear Inequalities", "KLB Top Scholar Bk 7 pp. 105–118"),
        ("3.0 Measurements", "3.1 Pythagorean Relationship, Area & Volume", "KLB Top Scholar Bk 7 pp. 119–172"),
        ("4.0 Geometry & Data Handling", "4.1 Angles, Constructions & Bar Graphs", "KLB Top Scholar Bk 7 pp. 173–216"),
    ],
    ("Grade 7", "Integrated Science"): [
        ("1.0 Scientific Investigation", "1.1 Introduction to Integrated Science & Lab Safety", "KLB Top Scholar Bk 7 pp. 1–28"),
        ("1.0 Scientific Investigation", "1.2 Basic Science Skills & SI Units", "KLB Top Scholar Bk 7 pp. 29–44"),
        ("2.0 Mixtures, Elements and Compounds", "2.1 Mixtures, Separation Methods, Acids & Bases", "KLB Top Scholar Bk 7 pp. 45–86"),
        ("3.0 Living Things and Their Environment", "3.1 Human Reproductive & Excretory Systems", "KLB Top Scholar Bk 7 pp. 87–124"),
        ("4.0 Force and Energy", "4.1 Static Electricity, Electrical Circuits & Magnetism", "KLB Top Scholar Bk 7 pp. 125–172"),
    ],
    ("Grade 7", "Pre-Technical Studies"): [
        ("1.0 Foundations of Pre-Technical Studies", "1.1 Safety in the Work Environment & Fire Safety", "KLB Pre-Tech Bk 7 pp. 1–28"),
        ("1.0 Foundations of Pre-Technical Studies", "1.2 Computer Concepts, Hardware & Software", "KLB Pre-Tech Bk 7 pp. 29–62"),
        ("2.0 Communication in Pre-Technical Studies", "2.1 Technical Drawing, Freehand Sketching & ICT Tools", "KLB Pre-Tech Bk 7 pp. 63–102"),
        ("3.0 Materials for Production", "3.1 Economic Resources, Metallic & Non-Metallic Materials", "KLB Pre-Tech Bk 7 pp. 103–142"),
        ("4.0 Tools, Production & Entrepreneurship", "4.1 Measuring/Marking Tools, Entrepreneurship & Money", "KLB Pre-Tech Bk 7 pp. 143–186"),
    ],
    ("Grade 7", "Social Studies"): [
        ("1.0 Social Studies & Personal Development", "1.1 Career Opportunities & Self-Exploration", "KLB Social Studies Bk 7 pp. 1–24"),
        ("2.0 People and Relationships", "2.1 Human Origin, Early Civilization & Social Organization", "KLB Social Studies Bk 7 pp. 25–68"),
        ("3.0 Community Service Learning", "3.1 Designing and Implementing a CSL Project", "KLB Social Studies Bk 7 pp. 69–88"),
        ("4.0 Natural and Historic Built Environments", "4.1 Maps, Earth & Solar System, Weather & Climate", "KLB Social Studies Bk 7 pp. 89–138"),
        ("5.0 Political Developments and Governance", "5.1 Constitution of Kenya, Democracy & Human Rights", "KLB Social Studies Bk 7 pp. 139–178"),
    ],
    ("Grade 7", "Agriculture and Nutrition"): [
        ("1.0 Conservation of Resources", "1.1 Soil Pollution Control & Water Retention Structures", "KLB Agri & Nutrition Bk 7 pp. 1–34"),
        ("2.0 Food Production Processes", "2.1 Site Selection, Planting, Crop Management & Honey/Egg Prep", "KLB Agri & Nutrition Bk 7 pp. 35–82"),
        ("3.0 Hygiene Practices", "3.1 Hygiene in Rearing Animals & Laundry of Loose-Coloured Clothes", "KLB Agri & Nutrition Bk 7 pp. 83–114"),
        ("4.0 Production Techniques", "4.1 Sewing Skills (Knitting/Seams) & Framed Suspended Gardens", "KLB Agri & Nutrition Bk 7 pp. 115–154"),
    ],
    ("Grade 7", "Creative Arts and Sports"): [
        ("1.0 Foundations of Creative Arts & Sports", "1.1 Introduction to Creative Arts, Sports & Components of Fitness", "KLB Creative Arts & Sports Bk 7 pp. 1–38"),
        ("2.0 Creating and Performing", "2.1 Rhythm/Melody, Athletics (Javelin/Long Jump), Handball & Drawing", "KLB Creative Arts & Sports Bk 7 pp. 39–112"),
        ("3.0 Appreciation in Creative Arts & Sports", "3.1 Analysis of Kenyan Folk Songs, Sportsmanship & Art Critique", "KLB Creative Arts & Sports Bk 7 pp. 113–148"),
    ],
    ("Grade 7", "Christian Religious Education (CRE)"): [
        ("1.0 Introduction to CRE", "1.1 Importance of Studying CRE & Christian Values", "KLB Top Scholar CRE Bk 7 pp. 1–22"),
        ("2.0 Creation", "2.1 Biblical Accounts of Creation, Stewardship & Natural Resources", "KLB Top Scholar CRE Bk 7 pp. 23–54"),
        ("3.0 The Bible", "3.1 Functions, Divisions, Translations & Leadership in Israel (Moses/Joshua)", "KLB Top Scholar CRE Bk 7 pp. 55–94"),
        ("4.0 Early Life of Jesus Christ & The Church", "4.1 Prophecies of the Messiah, Birth/Childhood of Jesus & Church Worship", "KLB Top Scholar CRE Bk 7 pp. 95–138"),
        ("5.0 Christian Living Today", "5.1 Human Sexuality, Drug Abuse & Responsible Social Media Use", "KLB Top Scholar CRE Bk 7 pp. 139–172"),
    ],

    # ---------------- GRADE 8 ----------------
    ("Grade 8", "English"): [
        ("1.0 Listening and Speaking", "1.1 Polite Interruptions, Oral Poetry, Interviews & Public Speaking", "KLB Skills in English Bk 8 pp. 1–46"),
        ("2.0 Reading", "2.1 Intensive Reading, Plays/Drama, Summary Writing & Inference", "KLB Skills in English Bk 8 pp. 47–102"),
        ("3.0 Grammar in Use", "3.1 Pronouns, Transitive/Intransitive Verbs, Clauses & Active/Passive Voice", "KLB Skills in English Bk 8 pp. 103–154"),
        ("4.0 Writing", "4.1 Descriptive/Expository Essays, Formal Letters & Dialogue Writing", "KLB Skills in English Bk 8 pp. 155–198"),
    ],
    ("Grade 8", "Kiswahili"): [
        ("1.0 Kusikiliza na Kuzungumza", "1.1 Mahojiano, Hotuba, Semi (Methali/Nahau) na Maigizo", "KLB Kiswahili Dadisi Gredi 8 uk. 1–50"),
        ("2.0 Kusoma", "2.1 Kusoma kwa Kina, Tamthilia, Ushairi na Uchambuzi wa Maudhui", "KLB Kiswahili Dadisi Gredi 8 uk. 51–106"),
        ("3.0 Kuandika", "3.1 Barua Rasmi, Insha ya Hoja, Dayolojia na Muhtasari", "KLB Kiswahili Dadisi Gredi 8 uk. 107–154"),
        ("4.0 Sarufi", "4.1 Ngeli za Nomino, Vitenzi Vishirikishi, Vielezi na Sentensi Sahili", "KLB Kiswahili Dadisi Gredi 8 uk. 155–202"),
    ],
    ("Grade 8", "Mathematics"): [
        ("1.0 Numbers", "1.1 Integers, Fractions, Decimals & Percentages", "KLB Top Scholar Bk 8 pp. 1–34"),
        ("1.0 Numbers", "1.2 Cubes, Cube Roots, Indices & Standard Form", "KLB Top Scholar Bk 8 pp. 35–64"),
        ("2.0 Algebra", "2.1 Algebraic Factorization & Simultaneous Equations", "KLB Top Scholar Bk 8 pp. 65–98"),
        ("3.0 Measurements", "3.1 Circles, Surface Area, Volume & Money", "KLB Top Scholar Bk 8 pp. 99–156"),
        ("4.0 Geometry & Data Handling", "4.1 Constructions, Coordinates, Graphs & Probability", "KLB Top Scholar Bk 8 pp. 157–218"),
    ],
    ("Grade 8", "Integrated Science"): [
        ("1.0 Mixtures, Elements and Compounds", "1.1 Elements, Compounds, Physical/Chemical Changes & Fire Safety", "KLB Top Scholar Bk 8 pp. 1–52"),
        ("2.0 Living Things and Their Environment", "2.1 Cell Structure, Diffusion/Osmosis & Human Reproduction", "KLB Top Scholar Bk 8 pp. 53–114"),
        ("3.0 Force and Energy", "3.1 Transformation of Energy & Pressure in Solids and Liquids", "KLB Top Scholar Bk 8 pp. 115–158"),
    ],
    ("Grade 8", "Pre-Technical Studies"): [
        ("1.0 Foundations of Pre-Technical Studies", "1.1 Fire & Data Safety in the Work Environment", "KLB Pre-Tech Bk 8 pp. 1–34"),
        ("2.0 Communication in Pre-Technical Studies", "2.1 Plain Scale Drawing, Visual Programming & Communication", "KLB Pre-Tech Bk 8 pp. 35–82"),
        ("3.0 Materials for Production", "3.1 Composite Materials, Ceramics & Glass", "KLB Pre-Tech Bk 8 pp. 83–118"),
        ("4.0 Tools, Production & Entrepreneurship", "4.1 Cutting/Holding Tools, Bookkeeping & Financial Institutions", "KLB Pre-Tech Bk 8 pp. 119–174"),
    ],
    ("Grade 8", "Social Studies"): [
        ("1.0 Social Studies & Personal Development", "1.1 Self-Improvement, Self-Esteem & Emotional Intelligence", "KLB Social Studies Bk 8 pp. 1–28"),
        ("2.0 People and Relationships", "2.1 Scientific Theory of Human Origin, Trans-Saharan Trade & Population", "KLB Social Studies Bk 8 pp. 29–78"),
        ("3.0 Natural and Historic Built Environments", "3.1 Map Reading, Climate Regions of Africa & Vegetation", "KLB Social Studies Bk 8 pp. 79–134"),
        ("4.0 Political Developments and Governance", "4.1 Constitution of Kenya, Human Rights & African Diasporas", "KLB Social Studies Bk 8 pp. 135–176"),
    ],
    ("Grade 8", "Agriculture and Nutrition"): [
        ("1.0 Conservation of Resources", "1.1 Soil Conservation Measures & Water Harvesting/Storage", "KLB Agri & Nutrition Bk 8 pp. 1–36"),
        ("2.0 Food Production Processes", "2.1 Kitchen Gardening, Poultry Rearing & Crop Pest/Disease Control", "KLB Agri & Nutrition Bk 8 pp. 37–88"),
        ("3.0 Hygiene Practices", "3.1 Cleaning the Kitchen & Disinfecting Clothing/Household Articles", "KLB Agri & Nutrition Bk 8 pp. 89–118"),
        ("4.0 Production Techniques", "4.1 Constructing Seams, Meal Presentation & Innovative Waterers", "KLB Agri & Nutrition Bk 8 pp. 119–158"),
    ],
    ("Grade 8", "Creative Arts and Sports"): [
        ("1.0 Foundations of Creative Arts & Sports", "1.1 Roles of Creative Arts & Sports, Endurance & Agility", "KLB Creative Arts & Sports Bk 8 pp. 1–42"),
        ("2.0 Creating and Performing", "2.1 Verse/Playwriting, Middle-Distance Races, Netball/Volleyball & Painting", "KLB Creative Arts & Sports Bk 8 pp. 43–122"),
        ("3.0 Appreciation in Creative Arts & Sports", "3.1 Reviewing Kenyan Drama, Music & Sports Events", "KLB Creative Arts & Sports Bk 8 pp. 123–158"),
    ],
    ("Grade 8", "Christian Religious Education (CRE)"): [
        ("1.0 Creation", "1.1 Origin & Consequences of Sin, God's Plan for Redemption", "KLB Top Scholar CRE Bk 8 pp. 1–32"),
        ("2.0 The Bible", "2.1 Faith & God's Promises (Abraham), Leadership in Israel (Saul & David)", "KLB Top Scholar CRE Bk 8 pp. 33–74"),
        ("3.0 Miracles & Teachings of Jesus Christ", "3.1 Healing of the Paralytic, Calming the Storm & Parables", "KLB Top Scholar CRE Bk 8 pp. 75–116"),
        ("4.0 The Church & Christian Living Today", "4.1 Pentecost, Sacredness of Life, Bullying & Work Ethics", "KLB Top Scholar CRE Bk 8 pp. 117–168"),
    ],

    # ---------------- GRADE 9 ----------------
    ("Grade 9", "English"): [
        ("1.0 Listening and Speaking", "1.1 Debates, Speeches, Oral Literature & Listening Comprehension", "KLB Skills in English Bk 9 pp. 1–48"),
        ("2.0 Reading", "2.1 Critical Reading, Novels/Short Stories, Poetry & Note Making", "KLB Skills in English Bk 9 pp. 49–108"),
        ("3.0 Grammar in Use", "3.1 Complex Sentences, Conditionals, Direct/Indirect Speech & Phrasal Verbs", "KLB Skills in English Bk 9 pp. 109–162"),
        ("4.0 Writing", "4.1 Argumentative Essays, Reports, Minutes & Curriculum Vitae/Applications", "KLB Skills in English Bk 9 pp. 163–208"),
    ],
    ("Grade 9", "Kiswahili"): [
        ("1.0 Kusikiliza na Kuzungumza", "1.1 Midahalo, Mawaidha, Ushairi Simulizi na Usikilizaji wa Kina", "KLB Kiswahili Dadisi Gredi 9 uk. 1–52"),
        ("2.0 Kusoma", "2.1 Uchambuzi wa Riwaya, Tamthilia, Ushairi na Makala", "KLB Kiswahili Dadisi Gredi 9 uk. 53–110"),
        ("3.0 Kuandika", "3.1 Ripoti, Kumbukumbu za Mikutano, Insha za Kiuamilifu na Tahakiki", "KLB Kiswahili Dadisi Gredi 9 uk. 111–160"),
        ("4.0 Sarufi", "4.1 Sentensi Ambatanishi na Changamano, Mnyambuliko, Uakifishaji na Ngeli", "KLB Kiswahili Dadisi Gredi 9 uk. 161–210"),
    ],
    ("Grade 9", "Mathematics"): [
        ("1.0 Numbers", "1.1 Integers, Cubes/Surds, Indices/Logarithms & Compound Proportions", "KLB Top Scholar Bk 9 pp. 1–72"),
        ("2.0 Algebra", "2.1 Matrices, Equations of Straight Lines & Linear Inequalities", "KLB Top Scholar Bk 9 pp. 73–124"),
        ("3.0 Measurements", "3.1 Area/Volume of Cones, Pyramids & Spheres, Density & Compound Interest", "KLB Top Scholar Bk 9 pp. 125–188"),
        ("4.0 Geometry & Data Handling", "4.1 Angles in a Circle, Scale Drawing, Bearings & Grouped Data", "KLB Top Scholar Bk 9 pp. 189–246"),
    ],
    ("Grade 9", "Integrated Science"): [
        ("1.0 Mixtures, Elements and Compounds", "1.1 Structure of the Atom, Metals/Alloys & Water Hardness", "KLB Top Scholar Bk 9 pp. 1–64"),
        ("2.0 Living Things and Their Environment", "2.1 Photosynthesis, Animal Digestion, Plant Reproduction & Ecosystems", "KLB Top Scholar Bk 9 pp. 65–156"),
        ("3.0 Force and Energy", "3.1 Curved Mirrors (Concave/Convex) & Waves", "KLB Top Scholar Bk 9 pp. 157–198"),
    ],
    ("Grade 9", "Pre-Technical Studies"): [
        ("1.0 Foundations of Pre-Technical Studies", "1.1 Raised Platforms, Hazardous Substances & Online Safety", "KLB Pre-Tech Bk 9 pp. 1–36"),
        ("2.0 Communication in Pre-Technical Studies", "2.1 Oblique & Isometric Projection, Visual Programming", "KLB Pre-Tech Bk 9 pp. 37–88"),
        ("3.0 Materials for Production", "3.1 Wood, Timber Processing & Handling Hazardous Materials", "KLB Pre-Tech Bk 9 pp. 89–124"),
        ("4.0 Tools, Production & Entrepreneurship", "4.1 Holding/Driving Tools, Government & Business, Taxation & Budgeting", "KLB Pre-Tech Bk 9 pp. 125–182"),
    ],
    ("Grade 9", "Social Studies"): [
        ("1.0 Social Studies & Personal Development", "1.1 Social Studies Career Pathways & Pre-Career Support Systems", "KLB Social Studies Bk 9 pp. 1–26"),
        ("2.0 People and Relationships", "2.1 Socio-Economic Practices of Early Humans & Indigenous Knowledge", "KLB Social Studies Bk 9 pp. 27–74"),
        ("3.0 Natural and Historic Built Environments", "3.1 Topographical Maps, Internal Land-Forming Processes & World Heritage", "KLB Social Studies Bk 9 pp. 75–138"),
        ("4.0 Political Developments and Governance", "4.1 Constitution of Kenya (Amendments), Peace & Global Governance", "KLB Social Studies Bk 9 pp. 139–184"),
    ],
    ("Grade 9", "Agriculture and Nutrition"): [
        ("1.0 Conservation of Resources", "1.1 Conserving Animal Feed (Hay/Silage) & Integrated Farming", "KLB Agri & Nutrition Bk 9 pp. 1–38"),
        ("2.0 Food Production Processes", "2.1 Organic Farming, Storage of Crop Produce & Preserving Meat/Milk", "KLB Agri & Nutrition Bk 9 pp. 39–92"),
        ("3.0 Hygiene Practices", "3.1 Cleaning Waste Disposal Facilities & Disinfecting Equipment", "KLB Agri & Nutrition Bk 9 pp. 93–122"),
        ("4.0 Production Techniques", "4.1 Grafting/Budding, Homemade Sun Dryers & Table Setting", "KLB Agri & Nutrition Bk 9 pp. 123–164"),
    ],
    ("Grade 9", "Creative Arts and Sports"): [
        ("1.0 Foundations of Creative Arts & Sports", "1.1 Careers in Creative Arts & Sports, Power & Reaction Time", "KLB Creative Arts & Sports Bk 9 pp. 1–44"),
        ("2.0 Creating and Performing", "2.1 Storytelling/Film, Triple Jump, Rugby/Basketball & Sculpture", "KLB Creative Arts & Sports Bk 9 pp. 45–128"),
        ("3.0 Appreciation in Creative Arts & Sports", "3.1 Critiquing Kenyan Film, Music Production & Sports Tournaments", "KLB Creative Arts & Sports Bk 9 pp. 129–164"),
    ],
    ("Grade 9", "Christian Religious Education (CRE)"): [
        ("1.0 Creation", "1.1 Work: God Worked, Virtues Related to Work & Career Choice", "KLB Top Scholar CRE Bk 9 pp. 1–34"),
        ("2.0 The Bible", "2.1 Christian Moral Values, Judges in Israel & Prophetic Messages", "KLB Top Scholar CRE Bk 9 pp. 35–78"),
        ("3.0 The Life & Ministry of Jesus Christ", "3.1 Passion, Death, Resurrection & Ascension of Jesus Christ", "KLB Top Scholar CRE Bk 9 pp. 79–122"),
        ("4.0 The Church & Christian Living Today", "4.1 Early Church Growth, Courtship/Marriage, Wealth & Leisure", "KLB Top Scholar CRE Bk 9 pp. 123–176"),
    ],
}
# ==============================================================================
# PART 4: SENIOR SCHOOL (GRADE 10–12), 8-4-4, & MASTER DATABASE SEEDER
# ==============================================================================
CBC_SENIOR_SCHOOL_SYLLABUS = {
    # ---------------- GRADE 10 ----------------
    ("Grade 10", "English"): [
        ("1.0 Listening and Speaking", "1.1 Critical Listening, Formal Speeches, Debates & Oral Literature", "KLB Senior English Bk 10 pp. 1–48"),
        ("2.0 Reading", "2.1 Intensive & Extensive Reading, Set Books, Poetry & Summary Skills", "KLB Senior English Bk 10 pp. 49–106"),
        ("3.0 Grammar in Use", "3.1 Noun/Verb Phrases, Clauses, Mood, Tense & Sentence Synthesis", "KLB Senior English Bk 10 pp. 107–158"),
        ("4.0 Writing", "4.1 Functional Writing (Reports, Memos, CVs) & Creative/Argumentative Essays", "KLB Senior English Bk 10 pp. 159–204"),
    ],
    ("Grade 10", "Kiswahili"): [
        ("1.0 Kusikiliza na Kuzungumza", "1.1 Isimujamii, Fasihi Simulizi, Hotuba na Mahojiano", "KLB Kiswahili Dadisi Gredi 10 uk. 1–52"),
        ("2.0 Kusoma", "2.1 Uchambuzi wa Riwaya, Tamthilia, Ushairi na Ufahamu wa Kina", "KLB Kiswahili Dadisi Gredi 10 uk. 53–112"),
        ("3.0 Kuandika", "3.1 Insha za Kiuamilifu (Hotuba, Ripoti, Barua Rasmi) na Insha za Kubuni", "KLB Kiswahili Dadisi Gredi 10 uk. 113–164"),
        ("4.0 Sarufi na Matumizi ya Lugha", "4.1 Mofolojia, Sintaksia, Ngeli na Uchanganuzi wa Sentensi", "KLB Kiswahili Dadisi Gredi 10 uk. 165–214"),
    ],
    ("Grade 10", "Core Mathematics"): [
        ("1.0 Numbers & Algebra", "1.1 Real Numbers, Indices, Logarithms & Surds", "KLB Senior Core Math Bk 10 pp. 1–46"),
        ("1.0 Numbers & Algebra", "1.2 Quadratic Expressions, Equations & Inequalities", "KLB Senior Core Math Bk 10 pp. 47–88"),
        ("2.0 Geometry & Trigonometry", "2.1 Similarity, Enlargement & Reflection/Rotation", "KLB Senior Core Math Bk 10 pp. 89–132"),
        ("2.0 Geometry & Trigonometry", "2.2 Trigonometry I & Area of a Triangle", "KLB Senior Core Math Bk 10 pp. 133–172"),
        ("3.0 Measurements & Commercial Math", "3.1 Surface Area/Volume of Solids & Commercial Arithmetic", "KLB Senior Core Math Bk 10 pp. 173–214"),
        ("4.0 Statistics & Probability", "4.1 Data Representation & Probability", "KLB Senior Core Math Bk 10 pp. 215–248"),
    ],
    ("Grade 10", "Essential Mathematics"): [
        ("1.0 Practical Numbers & Financial Literacy", "1.1 Ratios, Rates, Percentages & Personal Budgeting", "KLB Essential Math Bk 10 pp. 1–48"),
        ("2.0 Applied Measurement & Geometry", "2.1 Scale Drawing, Perimeter, Area, Volume & Time Schedules", "KLB Essential Math Bk 10 pp. 49–98"),
        ("3.0 Data Handling & Everyday Probability", "3.1 Tables, Charts, Averages & Practical Risk/Probability", "KLB Essential Math Bk 10 pp. 99–142"),
    ],
    ("Grade 10", "Community Service Learning (CSL)"): [
        ("1.0 Citizenship & Civic Responsibility", "1.1 Community Needs Assessment & Leadership Ethics", "KLB Senior CSL Bk 10 pp. 1–38"),
        ("2.0 Project Design & Execution", "2.1 Planning, Resource Mobilization & Community Implementation", "KLB Senior CSL Bk 10 pp. 39–84"),
        ("3.0 Reflection & Documentation", "3.1 Impact Evaluation, Portfolio Reporting & Sustainability", "KLB Senior CSL Bk 10 pp. 85–118"),
    ],
    ("Grade 10", "Biology"): [
        ("1.0 Cell Biology & Biodiversity", "1.1 Introduction to Biology & Careers", "KLB Senior Biology Bk 10 pp. 1–20"),
        ("1.0 Cell Biology & Biodiversity", "1.2 Scientific Investigations & Microscopy", "KLB Senior Biology Bk 10 pp. 21–48"),
        ("1.0 Cell Biology & Biodiversity", "1.3 Cell Structure & Specialization", "KLB Senior Biology Bk 10 pp. 49–82"),
        ("1.0 Cell Biology & Biodiversity", "1.4 Chemicals of Life (Carbohydrates, Proteins, Lipids & Enzymes)", "KLB Senior Biology Bk 10 pp. 83–122"),
        ("2.0 Anatomy & Physiology of Plants", "2.1 Nutrition in Plants (Leaf Structure & Photosynthesis)", "KLB Senior Biology Bk 10 pp. 123–164"),
        ("2.0 Anatomy & Physiology of Plants", "2.2 Transport in Plants (Xylem, Phloem & Transpiration)", "KLB Senior Biology Bk 10 pp. 165–204"),
        ("3.0 Anatomy & Physiology of Animals", "3.1 Nutrition in Animals (Dentition & Human Digestion)", "KLB Senior Biology Bk 10 pp. 205–248"),
    ],
    ("Grade 10", "Chemistry"): [
        ("1.0 Inorganic Chemistry", "1.1 Introduction to Chemistry (Branches, Careers & Drug/Substance Use)", "KLB Senior Chemistry Bk 10 pp. 1–18"),
        ("1.0 Inorganic Chemistry", "1.2 The Atom (Sub-atomic Particles, Isotopes, RAM & s/p Electron Arrangement)", "KLB Senior Chemistry Bk 10 pp. 19–48"),
        ("1.0 Inorganic Chemistry", "1.3 The Periodic Table (Groups, Periods, Valency, Formulae & Equations)", "KLB Senior Chemistry Bk 10 pp. 49–82"),
        ("1.0 Inorganic Chemistry", "1.4 Chemical Bonding (Ionic, Covalent, Metallic & Giant Structures)", "KLB Senior Chemistry Bk 10 pp. 83–116"),
        ("1.0 Inorganic Chemistry", "1.5 Periodicity (Trends Down Groups I, II, VII & Across Period 3)", "KLB Senior Chemistry Bk 10 pp. 117–154"),
        ("2.0 Physical Chemistry", "2.1 Acids and Bases (Indicators, pH Scale, Strength & Reactions)", "KLB Senior Chemistry Bk 10 pp. 155–188"),
        ("2.0 Physical Chemistry", "2.2 Introduction to Salts (Classification, Preparation & Behaviour in Air)", "KLB Senior Chemistry Bk 10 pp. 189–224"),
    ],
    ("Grade 10", "Physics"): [
        ("1.0 Mechanics & Thermal Physics", "1.1 Introduction to Physics & Laboratory Safety", "KLB Senior Physics Bk 10 pp. 1–18"),
        ("1.0 Mechanics & Thermal Physics", "1.2 Measurement & Estimation (SI Units, Vernier Calipers & Micrometer Screw Gauge)", "KLB Senior Physics Bk 10 pp. 19–46"),
        ("1.0 Mechanics & Thermal Physics", "1.3 Force, Pressure & Particulate Nature of Matter", "KLB Senior Physics Bk 10 pp. 47–96"),
        ("1.0 Mechanics & Thermal Physics", "1.4 Thermal Expansion & Heat Transfer", "KLB Senior Physics Bk 10 pp. 97–138"),
        ("2.0 Waves & Optics", "2.1 Rectilinear Propagation of Light & Reflection at Plane Surfaces", "KLB Senior Physics Bk 10 pp. 139–174"),
        ("3.0 Electricity & Magnetism", "3.1 Electrostatics I & Simple Electric Cells/Circuits", "KLB Senior Physics Bk 10 pp. 175–218"),
    ],
    ("Grade 10", "Computer Studies"): [
        ("1.0 Foundation of Computer Studies", "1.1 Evolution, Classification & Architecture of Computers", "KLB Senior Computer Studies Bk 10 pp. 1–42"),
        ("1.0 Foundation of Computer Studies", "1.2 Operating Systems & File Management", "KLB Senior Computer Studies Bk 10 pp. 43–82"),
        ("2.0 Networking & Data Communication", "2.1 Computer Networks, Internet & Cyber Security", "KLB Senior Computer Studies Bk 10 pp. 83–128"),
        ("3.0 Software Development & Productivity", "3.1 Word Processing, Spreadsheets & Problem Solving Algorithms", "KLB Senior Computer Studies Bk 10 pp. 129–184"),
    ],
    ("Grade 10", "Agriculture"): [
        ("1.0 Crop Production", "1.1 Agricultural Land, Soil Fertility & Land Preparation", "KLB Senior Agriculture Bk 10 pp. 1–48"),
        ("1.0 Crop Production", "1.2 Crop Establishment, Management & Harvesting", "KLB Senior Agriculture Bk 10 pp. 49–98"),
        ("2.0 Animal Production", "2.1 Livestock Breeds, Housing & Routine Management", "KLB Senior Agriculture Bk 10 pp. 99–148"),
        ("3.0 Agricultural Technologies & Entrepreneurship", "3.1 Farm Tools/Equipment & Agribusiness Record Keeping", "KLB Senior Agriculture Bk 10 pp. 149–192"),
    ],
    ("Grade 10", "Home Science"): [
        ("1.0 Foods & Nutrition", "1.1 Kitchen Equipment, Food Nutrients & Meal Planning", "KLB Senior Home Science Bk 10 pp. 1–54"),
        ("2.0 Home Management", "2.1 Shelter, Environmental Hygiene & Safety in the Home", "KLB Senior Home Science Bk 10 pp. 55–102"),
        ("3.0 Clothing & Textiles", "3.1 Textile Fibres, Sewing Tools & Basic Garment Construction", "KLB Senior Home Science Bk 10 pp. 103–156"),
    ],
    ("Grade 10", "Geography"): [
        ("1.0 Practical Geography", "1.1 Maps, Map Work & Statistical Methods", "KLB Senior Geography Bk 10 pp. 1–44"),
        ("2.0 Physical Geography", "2.1 The Earth & Solar System, Internal Land-Forming Processes", "KLB Senior Geography Bk 10 pp. 45–102"),
        ("2.0 Physical Geography", "2.2 Weather, Climate & Vegetation", "KLB Senior Geography Bk 10 pp. 103–154"),
        ("3.0 Human & Economic Geography", "3.1 Minerals, Rocks & Sustainable Resource Use", "KLB Senior Geography Bk 10 pp. 155–196"),
    ],
    ("Grade 10", "History and Citizenship"): [
        ("1.0 Themes in Kenyan & African History", "1.1 Sources of History, Early Man & Kenyan Communities", "KLB Senior History Bk 10 pp. 1–52"),
        ("2.0 Citizenship & Governance", "2.1 National Integration, Citizenship & The Constitution of Kenya", "KLB Senior History Bk 10 pp. 53–104"),
        ("3.0 Global & Contemporary Issues", "3.1 Democracy, Human Rights & Conflict Resolution", "KLB Senior History Bk 10 pp. 105–152"),
    ],
    ("Grade 10", "Business Studies"): [
        ("1.0 Business & Its Environment", "1.1 Entrepreneurship, Business Structures & Office Operations", "KLB Senior Business Bk 10 pp. 1–54"),
        ("2.0 Commerce & Trade", "2.1 Home Trade, Wholesale/Retail & Payment Documents", "KLB Senior Business Bk 10 pp. 55–108"),
        ("3.0 Financial Literacy & Record Keeping", "3.1 Source Documents, Journals & Cash Books", "KLB Senior Business Bk 10 pp. 109–156"),
    ],
    ("Grade 10", "Christian Religious Education (CRE)"): [
        ("1.0 The Old Testament", "1.1 The Bible as the Word of God, Creation & The Fall", "KLB Senior CRE Bk 10 pp. 1–48"),
        ("1.0 The Old Testament", "1.2 Faith & God's Promises (Abraham, Sinai Covenant & Leadership in Israel)", "KLB Senior CRE Bk 10 pp. 49–104"),
        ("2.0 African Religious Heritage", "2.1 African Concept of God, Spirits, Ancestors & Moral Values", "KLB Senior CRE Bk 10 pp. 105–148"),
    ],
    ("Grade 10", "Islamic Religious Education (IRE)"): [
        ("1.0 Study of the Holy Qur'an", "1.1 Ulum al-Qur'an, Revelation, Compilation & Selected Surahs", "KLB Senior IRE Bk 10 pp. 1–42"),
        ("2.0 Hadith & Sunnah", "2.1 Ulum al-Hadith, Classification & Selected Prophetic Traditions", "KLB Senior IRE Bk 10 pp. 43–78"),
        ("3.0 Pillars of Iman & Ibadah", "3.1 Tawheed, Shirk, Salat, Zakat & Sawm", "KLB Senior IRE Bk 10 pp. 79–124"),
        ("4.0 Akhlaq, Muamalat & Islamic History", "4.1 Islamic Moral Values, Family Law & Life of Prophet Muhammad (PBUH)", "KLB Senior IRE Bk 10 pp. 125–172"),
    ],
    ("Grade 10", "Music and Dance"): [
        ("1.0 Foundations of Music & Dance", "1.1 Rudiments of Music Theory, Rhythm, Melody & Choreography", "KLB Senior Music & Dance Bk 10 pp. 1–44"),
        ("2.0 Performance & Composition", "2.1 Vocal/Instrumental Technique, Kenyan Folk Dances & Songwriting", "KLB Senior Music & Dance Bk 10 pp. 45–98"),
        ("3.0 Music Technology & Appreciation", "3.1 Digital Audio Basics, Kenyan Musical Heritage & Critique", "KLB Senior Music & Dance Bk 10 pp. 99–136"),
    ],
    ("Grade 10", "Fine Arts"): [
        ("1.0 Drawing & Painting", "1.1 Elements & Principles of Art, Observational Drawing & Colour Theory", "KLB Senior Fine Arts Bk 10 pp. 1–48"),
        ("2.0 Graphic Design & Printmaking", "2.1 Typography, Layout Design, Stencil & Block Printing", "KLB Senior Fine Arts Bk 10 pp. 49–96"),
        ("3.0 3D Art, Crafts & Art Appreciation", "3.1 Sculpture, Ceramics, Weaving & Kenyan Art History", "KLB Senior Fine Arts Bk 10 pp. 97–142"),
    ],
    ("Grade 10", "Sports and Recreation"): [
        ("1.0 Foundations of Sports Science", "1.1 Anatomy & Physiology in Exercise, Fitness Testing & Nutrition", "KLB Senior Sports & Rec Bk 10 pp. 1–46"),
        ("2.0 Athletics, Ball Games & Aquatics", "2.1 Track/Field Techniques, Team Tactics & Swimming/First Aid", "KLB Senior Sports & Rec Bk 10 pp. 47–108"),
        ("3.0 Recreation, Coaching & Sports Management", "3.1 Outdoor Recreation, Officiating Rules & Event Organization", "KLB Senior Sports & Rec Bk 10 pp. 109–152"),
    ],

    # ---------------- GRADE 11 ----------------
    ("Grade 11", "Core Mathematics"): [
        ("1.0 Algebra & Functions", "1.1 Polynomials, Rational Functions & Binomial Expansion", "KLB Senior Core Math Bk 11 pp. 1–54"),
        ("2.0 Trigonometry & Calculus I", "2.1 Trigonometry II, Differentiation & Applications of Derivatives", "KLB Senior Core Math Bk 11 pp. 55–122"),
        ("3.0 Matrices & Transformations", "3.1 Matrix Algebra, Determinants & 2D Linear Transformations", "KLB Senior Core Math Bk 11 pp. 123–168"),
        ("4.0 Probability & Distributions", "4.1 Conditional Probability, Permutations & Combinations", "KLB Senior Core Math Bk 11 pp. 169–214"),
    ],
    ("Grade 11", "Biology"): [
        ("1.0 Anatomy & Physiology of Animals", "1.1 Transport in Animals, Gaseous Exchange & Respiration", "KLB Senior Biology Bk 11 pp. 1–64"),
        ("1.0 Anatomy & Physiology of Animals", "1.2 Excretion & Homeostasis", "KLB Senior Biology Bk 11 pp. 65–112"),
        ("2.0 Ecology & Conservation", "2.1 Classification II, Ecology & Environmental Conservation", "KLB Senior Biology Bk 11 pp. 113–174"),
    ],
    ("Grade 11", "Chemistry"): [
        ("1.0 Physical Chemistry", "1.1 The Mole Concept, Stoichiometry & Gas Laws", "KLB Senior Chemistry Bk 11 pp. 1–56"),
        ("1.0 Physical Chemistry", "1.2 Energy Changes in Chemical & Physical Processes", "KLB Senior Chemistry Bk 11 pp. 57–108"),
        ("2.0 Inorganic & Organic Chemistry I", "2.1 Nitrogen, Sulphur, Chlorine & Hydrocarbons", "KLB Senior Chemistry Bk 11 pp. 109–178"),
    ],
    ("Grade 11", "Physics"): [
        ("1.0 Mechanics & Waves", "1.1 Linear Motion, Newton's Laws, Work, Energy & Power", "KLB Senior Physics Bk 11 pp. 1–68"),
        ("1.0 Mechanics & Waves", "1.2 Refraction of Light, Thin Lenses & Wave Motion", "KLB Senior Physics Bk 11 pp. 69–128"),
        ("2.0 Electricity & Magnetism", "2.1 Current Electricity II, Heating Effect & Magnetic Effect of Current", "KLB Senior Physics Bk 11 pp. 129–182"),
    ],

    # ---------------- GRADE 12 ----------------
    ("Grade 12", "Core Mathematics"): [
        ("1.0 Calculus II", "1.1 Integration Techniques, Area Under Curves & Kinematics", "KLB Senior Core Math Bk 12 pp. 1–58"),
        ("2.0 3D Geometry & Vectors", "2.1 Vectors in 3D, Lines, Planes & Longitudes/Latitudes", "KLB Senior Core Math Bk 12 pp. 59–116"),
        ("3.0 Linear Programming & Modelling", "3.1 Mathematical Modelling, Optimization & Numerical Methods", "KLB Senior Core Math Bk 12 pp. 117–164"),
        ("4.0 Inferential Statistics", "4.1 Normal Distribution, Correlation & Regression Analysis", "KLB Senior Core Math Bk 12 pp. 165–212"),
    ],
    ("Grade 12", "Biology"): [
        ("1.0 Reproduction, Growth & Genetics", "1.1 Reproduction in Plants/Animals, Growth & Development", "KLB Senior Biology Bk 12 pp. 1–58"),
        ("1.0 Reproduction, Growth & Genetics", "1.2 Genetics, Biotechnology & Evolution", "KLB Senior Biology Bk 12 pp. 59–118"),
        ("2.0 Coordination & Support", "2.1 Reception, Response, Coordination & Musculoskeletal Support", "KLB Senior Biology Bk 12 pp. 119–178"),
    ],
    ("Grade 12", "Chemistry"): [
        ("1.0 Physical & Electrochemistry", "1.1 Reaction Rates, Reversible Reactions & Electrochemistry", "KLB Senior Chemistry Bk 12 pp. 1–68"),
        ("2.0 Inorganic & Organic Chemistry II", "2.1 Extraction of Metals, Alkanols, Alkanoic Acids & Polymers", "KLB Senior Chemistry Bk 12 pp. 69–134"),
        ("3.0 Nuclear Chemistry", "3.1 Radioactivity, Half-Life & Applications", "KLB Senior Chemistry Bk 12 pp. 135–172"),
    ],
    ("Grade 12", "Physics"): [
        ("1.0 Mechanics & Electromagnetism", "1.1 Uniform Circular Motion, Floating/Sinking & Electromagnetic Induction", "KLB Senior Physics Bk 12 pp. 1–68"),
        ("2.0 Modern & Quantum Physics", "2.1 Cathode Rays, X-Rays, Photoelectric Effect & Radioactivity", "KLB Senior Physics Bk 12 pp. 69–132"),
        ("3.0 Electronics & Mains Electricity", "3.1 Mains Electricity, Semiconductors, Diodes & Rectification", "KLB Senior Physics Bk 12 pp. 133–178"),
    ],
}

# Merge all 4 CBC parts into one master lookup
CBC_SPECIFIC_SYLLABUS = {}
for _d in (
    globals().get("CBC_EARLY_YEARS_SYLLABUS", {}),
    globals().get("CBC_UPPER_PRIMARY_SYLLABUS", {}),
    globals().get("CBC_JUNIOR_SCHOOL_SYLLABUS", {}),
    CBC_SENIOR_SCHOOL_SYLLABUS,
):
    CBC_SPECIFIC_SYLLABUS.update(_d)

def _build_cbc_entries() -> list[tuple]:
    rows = []
    for grade, subjects in CBC_LEVEL_SUBJECT_MAP.items():
        for subj in subjects:
            cb1, cb2, cb3 = CBC_COURSEBOOKS.get(
                subj,
                (f"KLB {grade} {subj}", f"Moran {grade} {subj}", f"Longhorn {grade} {subj}"),
            )
            specific = CBC_SPECIFIC_SYLLABUS.get((grade, subj))
            if specific:
                topics = specific
            else:
                topics = [
                    (f"1.0 Foundations & Core Concepts ({grade})", f"1.1 Fundamental Principles and Terminology in {subj}", f"{cb1} ({grade}) pp. 1–28"),
                    (f"1.0 Foundations & Core Concepts ({grade})", f"1.2 Guided Inquiry and Observation in {subj}", f"{cb1} ({grade}) pp. 29–56"),
                    (f"2.0 Core Competencies & Skill Application ({grade})", f"2.1 Structured Practice and Analysis in {subj}", f"{cb1} ({grade}) pp. 57–88"),
                    (f"2.0 Core Competencies & Skill Application ({grade})", f"2.2 Collaborative Problem Solving in {subj}", f"{cb1} ({grade}) pp. 89–118"),
                    (f"3.0 Applied Projects & Evaluation ({grade})", f"3.1 Real-Life & Community Integration in {subj}", f"{cb1} ({grade}) pp. 119–146"),
                    (f"3.0 Applied Projects & Evaluation ({grade})", f"3.2 Portfolio & Competency Assessment in {subj}", f"{cb1} ({grade}) pp. 147–172"),
                ]

            for strand, sub_strand, ref_pages in topics:
                outcomes = (
                    f"By the end of the lesson, the learner should be able to:\n"
                    f"a) explain key concepts under {sub_strand},\n"
                    f"b) demonstrate practical skills related to {sub_strand},\n"
                    f"c) appreciate the application of {sub_strand} in daily life."
                )
                kiq = f"How does {sub_strand} apply to real-life situations?"
                experiences = (
                    f"In groups or pairs, learners discuss, observe, and carry out guided activities on {sub_strand}."
                )
                cc_pci = (
                    "Competencies: Critical thinking, Communication & collaboration, Self-efficacy | "
                    "Values: Responsibility, Integrity, Respect | "
                    "PCIs: Life skills, Environmental & social awareness"
                )
                resources = f"Approved {grade} {subj} coursebooks ({ref_pages}), charts, digital devices, realia"
                assessment = "Oral questions, observation checklist, written exercise, portfolio"
                rows.append((
                    "CBC / CBE",
                    grade,
                    subj,
                    strand,
                    sub_strand,
                    outcomes,
                    kiq,
                    experiences,
                    cc_pci,
                    resources,
                    f"{cb1} ({grade})",
                    f"{cb2} ({grade})",
                    f"{cb3} ({grade})",
                    ref_pages,
                    assessment,
                ))
    return rows

# ==============================================================================
# 8-4-4 CLASS-SPECIFIC SYLLABI (STANDARD 1–8 & FORM 4 ISOLATED)
# ==============================================================================
EIGHT_FOUR_FOUR_COURSEBOOKS = {
    "Mathematics": ("KLB Secondary Mathematics", "Advancing in Mathematics", "Macmillan Secondary Mathematics"),
    "English": ("Head Start Secondary English (Oxford)", "Integrated English (KLB)", "Excelling in English"),
    "Kiswahili": ("Chemchemi za Kiswahili", "Kiswahili Kitukuzwe", "Uhondo wa Kiswahili"),
    "Biology": ("KLB Secondary Biology", "Principles of Biology", "Longhorn Secondary Biology"),
    "Chemistry": ("KLB Secondary Chemistry", "Principles of Chemistry", "Longhorn Secondary Chemistry"),
    "Physics": ("KLB Secondary Physics", "Comprehensive Secondary Physics", "Longhorn Secondary Physics"),
    "Geography": ("Certificate Geography", "KLB Secondary Geography", "Comprehensive Secondary Geography"),
    "History and Government": ("The Evolving World", "KLB History and Government", "Milestones in History & Govt"),
    "Christian Religious Education (CRE)": ("KLB Secondary CRE", "Living the Promise", "Longhorn Secondary CRE"),
    "Islamic Religious Education (IRE)": ("KLB Secondary IRE", "Longhorn Secondary IRE", "Oxford Secondary IRE"),
    "Business Studies": ("Inventor Secondary Business Studies (KLB)", "Longhorn Secondary Business Studies", "Dynamics of Business Studies"),
    "Agriculture": ("KLB Secondary Agriculture", "Longhorn Secondary Agriculture", "Comprehensive Secondary Agriculture"),
    "Computer Studies": ("Longhorn Secondary Computer Studies", "KLB Secondary Computer Studies", "Log On Computer Studies"),
    "Home Science": ("KLB Secondary Home Science", "Focus on Home Science", "Longhorn Secondary Home Science"),
}

FORM_4_SPECIFIC_SYLLABUS = {
    "Business Studies": [
        ("1. Financial Statements", "Trading, Profit and Loss Account & Balance Sheet", "KLB Inventor Bk 4 pp. 1–42"),
        ("2. Money and Banking", "Money, Commercial Banks, Central Bank & Non-Bank Financial Institutions", "KLB Inventor Bk 4 pp. 43–76"),
        ("3. Public Finance", "Sources of Public Finance, Government Expenditure & Taxation", "KLB Inventor Bk 4 pp. 77–108"),
        ("4. Inflation", "Types, Causes, Effects and Control of Inflation", "KLB Inventor Bk 4 pp. 109–128"),
        ("5. International Trade", "Terms of Trade, Balance of Payments, Exchange Rates & Economic Integration", "KLB Inventor Bk 4 pp. 129–168"),
        ("6. Economic Development and Planning", "Economic Growth vs. Development, Underdevelopment & Development Planning", "KLB Inventor Bk 4 pp. 169–196"),
        ("7. Emerging Issues in Business Studies", "Contemporary Trends in Business, E-Commerce, Governance & Environment", "KLB Inventor Bk 4 pp. 197–220"),
    ],
    "Mathematics": [
        ("1. Matrices and Transformations", "Transformation Matrices, Area Scale Factor & Inverse Transformations", "KLB Sec Math Bk 4 pp. 1–28"),
        ("2. Statistics II", "Measures of Central Tendency, Quartiles, Percentiles & Measures of Dispersion", "KLB Sec Math Bk 4 pp. 29–60"),
        ("3. Loci", "Common Loci, Perpendicular Bisectors, Angle Bisectors & Intersecting Loci", "KLB Sec Math Bk 4 pp. 61–84"),
        ("4. Trigonometry III", "Trigonometric Identities, Equations & Graphs of Trigonometric Functions", "KLB Sec Math Bk 4 pp. 85–112"),
        ("5. Three-Dimensional Geometry", "Angles Between Lines and Planes & Angles Between Two Planes", "KLB Sec Math Bk 4 pp. 113–138"),
        ("6. Longitudes and Latitudes", "Great and Small Circles, Distance Along Meridians/Parallels & Time", "KLB Sec Math Bk 4 pp. 139–162"),
        ("7. Linear Programming", "Forming Linear Inequalities, Feasible Regions & Optimization", "KLB Sec Math Bk 4 pp. 163–184"),
        ("8. Differentiation", "Gradient of a Curve, Derivatives of Polynomials, Turning Points & Kinematics", "KLB Sec Math Bk 4 pp. 185–214"),
        ("9. Integration", "Reverse Differentiation, Indefinite & Definite Integrals and Area Under a Curve", "KLB Sec Math Bk 4 pp. 215–240"),
    ],
    "Biology": [
        ("1. Genetics", "Chromosomes, DNA, Mendel's Laws, Sex Linkage, Mutations & Practical Applications", "KLB Sec Biology Bk 4 pp. 1–48"),
        ("2. Evolution", "Origin of Life, Evidence for Organic Evolution & Mechanism of Evolution (Natural Selection)", "KLB Sec Biology Bk 4 pp. 49–82"),
        ("3. Reception, Response and Coordination", "Irritability in Plants & Animals, Nervous System, Sense Organs & Endocrine System", "KLB Sec Biology Bk 4 pp. 83–136"),
        ("4. Support and Movement in Plants and Animals", "Support Tissues in Plants, Exoskeleton, Endoskeleton & Human Skeleton/Muscles", "KLB Sec Biology Bk 4 pp. 137–184"),
    ],
    "Chemistry": [
        ("1. Acids, Bases and Salts", "Strength of Acids/Bases, Amphoteric Oxides, Solubility & Water Hardness", "KLB Sec Chemistry Bk 4 pp. 1–42"),
        ("2. Energy Changes in Chemical and Physical Processes", "Endothermic & Exothermic Reactions, Enthalpy Changes & Hess's Law", "KLB Sec Chemistry Bk 4 pp. 43–84"),
        ("3. Reaction Rates and Reversible Reactions", "Factors Affecting Reaction Rates, Chemical Equilibrium & Le Chatelier's Principle", "KLB Sec Chemistry Bk 4 pp. 85–126"),
        ("4. Electrochemistry", "Redox Reactions, Electrochemical Cells, Standard Electrode Potentials & Electrolysis", "KLB Sec Chemistry Bk 4 pp. 127–176"),
        ("5. Metals", "Extraction, Properties and Uses of Sodium, Aluminium, Iron, Zinc, Lead & Copper", "KLB Sec Chemistry Bk 4 pp. 177–218"),
        ("6. Organic Chemistry II (Alkanols and Alkanoic Acids)", "Nomenclature, Preparation, Properties & Uses of Alkanols, Alkanoic Acids, Esters & Detergents", "KLB Sec Chemistry Bk 4 pp. 219–256"),
        ("7. Radioactivity", "Alpha, Beta & Gamma Radiation, Half-Life, Nuclear Equations & Applications", "KLB Sec Chemistry Bk 4 pp. 257–286"),
    ],
    "Physics": [
        ("1. Thin Lenses", "Converging & Diverging Lenses, Ray Diagrams, Lens Formula & Optical Instruments", "KLB Sec Physics Bk 4 pp. 1–32"),
        ("2. Uniform Circular Motion", "Angular Velocity, Centripetal Acceleration/Force & Applications", "KLB Sec Physics Bk 4 pp. 33–54"),
        ("3. Floating and Sinking", "Archimedes' Principle, Law of Flotation, Relative Density & Hydrometers", "KLB Sec Physics Bk 4 pp. 55–80"),
        ("4. Electromagnetic Spectrum", "Properties, Sources, Detection & Applications of EM Waves", "KLB Sec Physics Bk 4 pp. 81–98"),
        ("5. Electromagnetic Induction", "Faraday's & Lenz's Laws, AC/DC Generators, Transformers & Power Transmission", "KLB Sec Physics Bk 4 pp. 99–128"),
        ("6. Mains Electricity", "Domestic Wiring, Fuses, Circuit Breakers, Earthing & Electrical Power Costing", "KLB Sec Physics Bk 4 pp. 129–152"),
        ("7. Cathode Rays and Cathode Ray Tube", "Production & Properties of Cathode Rays, CRO & Television Tube", "KLB Sec Physics Bk 4 pp. 153–172"),
        ("8. X-Rays", "Production, Properties, Dangers & Uses of X-Rays", "KLB Sec Physics Bk 4 pp. 173–188"),
        ("9. Photoelectric Effect", "Quantum Theory of Light, Work Function, Threshold Frequency & Photocells", "KLB Sec Physics Bk 4 pp. 189–210"),
        ("10. Radioactivity", "Nuclear Decay, Half-Life, Detectors, Nuclear Fission & Fusion", "KLB Sec Physics Bk 4 pp. 211–236"),
        ("11. Electronics", "Conductors, Semiconductors, P-N Junction Diodes & Rectification", "KLB Sec Physics Bk 4 pp. 237–262"),
    ],
    "Geography": [
        ("1. Statistical Methods", "Age-Sex Pyramids, Dot Maps & Choropleth Maps", "KLB Sec Geography Bk 4 pp. 1–22"),
        ("2. Land Reclamation and Rehabilitation", "Methods of Land Reclamation in Kenya (Mwea, Perkerra, Yala) & Netherlands", "KLB Sec Geography Bk 4 pp. 23–44"),
        ("3. Fishing", "Factors Influencing Fishing, Major World Fishing Grounds & Fishing in Kenya/Japan", "KLB Sec Geography Bk 4 pp. 45–68"),
        ("4. Wildlife and Tourism", "Wildlife Conservation, National Parks & Significance of Tourism in Kenya/Switzerland", "KLB Sec Geography Bk 4 pp. 69–94"),
        ("5. Energy", "Renewable & Non-Renewable Energy Sources, HEP Projects & Energy Crisis", "KLB Sec Geography Bk 4 pp. 95–120"),
        ("6. Industry", "Factors Influencing Industrial Location, Cottage & Heavy Industries in Kenya/Germany/Japan", "KLB Sec Geography Bk 4 pp. 121–148"),
        ("7. Transport and Communication", "Modes of Transport, Major Trade Routes & Role of ICT in Communication", "KLB Sec Geography Bk 4 pp. 149–174"),
        ("8. Trade", "Domestic & International Trade, Balance of Trade & Regional Trading Blocs", "KLB Sec Geography Bk 4 pp. 175–198"),
        ("9. Population", "Population Growth, Structure, Distribution & Migration in Kenya and Sweden", "KLB Sec Geography Bk 4 pp. 199–224"),
        ("10. Settlement", "Rural & Urban Settlements, Urbanization & Functional Zones of Urban Centres", "KLB Sec Geography Bk 4 pp. 225–248"),
        ("11. Management and Conservation of the Environment", "Environmental Hazards, Pollution & Conservation Measures", "KLB Sec Geography Bk 4 pp. 249–272"),
    ],
    "History and Government": [
        ("1. World Wars", "Causes, Course and Results of First and Second World Wars", "KLB History & Govt Bk 4 pp. 1–36"),
        ("2. International Relations", "United Nations (UN), Commonwealth, Non-Aligned Movement & Cold War", "KLB History & Govt Bk 4 pp. 37–72"),
        ("3. Co-operation in Africa", "Pan-Africanism, OAU/AU, EAC, ECOWAS & COMESA", "KLB History & Govt Bk 4 pp. 73–108"),
        ("4. National Philosophies (Kenya)", "African Socialism, Harambee & Nyayoism", "KLB History & Govt Bk 4 pp. 109–128"),
        ("5. Social, Economic and Political Developments in Kenya Since Independence", "Political, Economic & Social Challenges and Reforms Since 1963", "KLB History & Govt Bk 4 pp. 129–166"),
        ("6. Devolved Government", "Objectives, Structure, Functions & Challenges of County Governments in Kenya", "KLB History & Govt Bk 4 pp. 167–188"),
        ("7. Public Revenue and Expenditure in Kenya", "National & County Budgets, Sources of Revenue & Financial Control", "KLB History & Govt Bk 4 pp. 189–210"),
        ("8. The Electoral Process and Functions of Governments in Other Parts of the World", "Electoral Systems & Arms of Government in USA, Britain & India", "KLB History & Govt Bk 4 pp. 211–244"),
    ],
    "Christian Religious Education (CRE)": [
        ("1. Introduction to Christian Ethics", "Basis of Christian Ethics & Moral Decision Making", "KLB Sec CRE Bk 4 pp. 1–18"),
        ("2. Christian Approaches to Human Sexuality, Marriage and Family", "Christian Teaching on Sexuality, Courtship, Marriage & Family Challenges", "KLB Sec CRE Bk 4 pp. 19–56"),
        ("3. Christian Approaches to Work", "Biblical Teaching on Work, Virtues, Moral Duties & Professional Ethics", "KLB Sec CRE Bk 4 pp. 57–84"),
        ("4. Christian Approaches to Leisure", "Meaning, Forms, Proper Use and Misuse of Leisure", "KLB Sec CRE Bk 4 pp. 85–108"),
        ("5. Christian Approaches to Wealth, Money and Poverty", "Biblical Teaching on Wealth Creation, Poverty & Social Justice", "KLB Sec CRE Bk 4 pp. 109–138"),
        ("6. Christian Approaches to Law, Order and Justice", "Rule of Law, Rights and Duties of Citizens & Church-State Relations", "KLB Sec CRE Bk 4 pp. 139–166"),
        ("7. Christian Approaches to Selected Issues Related to Modern Science, Technology and Environment", "Euthanasia, Blood Transfusion, Organ Transplant, Plastic Surgery & Environmental Conservation", "KLB Sec CRE Bk 4 pp. 167–198"),
    ],
    "Agriculture": [
        ("1. Livestock Production V (Poultry)", "Parts of an Egg, Incubation, Brooding, Rearing Systems & Poultry Diseases", "KLB Sec Agriculture Bk 4 pp. 1–38"),
        ("2. Livestock Production VI (Cattle)", "Raising Calves, Milk Secretion, Milking Procedure & Clean Milk Production", "KLB Sec Agriculture Bk 4 pp. 39–74"),
        ("3. Farm Power and Machinery", "Sources of Farm Power, Tractor Systems, Tillage Implements & Maintenance", "KLB Sec Agriculture Bk 4 pp. 75–122"),
        ("4. Agricultural Economics III (Production Economics)", "Factors of Production, Production Functions, Laws of Returns & Farm Planning", "KLB Sec Agriculture Bk 4 pp. 123–158"),
        ("5. Agricultural Economics IV (Farm Accounts)", "Financial Documents, Books of Account, Balance Sheet & Profit and Loss Account", "KLB Sec Agriculture Bk 4 pp. 159–192"),
        ("6. Agricultural Economics V (Agricultural Marketing and Organizations)", "Marketing Functions, Problems, Cooperative Societies & Statutory Boards", "KLB Sec Agriculture Bk 4 pp. 193–226"),
        ("7. Agroforestry", "Forms of Agroforestry, Tree Nursery Management & Importance of Agroforestry", "KLB Sec Agriculture Bk 4 pp. 227–252"),
    ],
    "Computer Studies": [
        ("1. Introduction to Networking and Data Communication", "Data Communication Concepts, Network Types (LAN/MAN/WAN), Topologies & Transmission Media", "Longhorn Comp Studies Bk 4 pp. 1–44"),
        ("2. Application Areas of Information and Communication Technology (ICT)", "ICT in Financial Systems, Retail, Education, Health, Transport & Communication", "Longhorn Comp Studies Bk 4 pp. 45–88"),
        ("3. Impact of Information and Communication Technology (ICT) on Society", "Effects on Employment, Automated Production, Health Issues, Environment & Cultural Effects", "Longhorn Comp Studies Bk 4 pp. 89–124"),
        ("4. Career Opportunities in ICT", "ICT Career Roles, Further Training & Higher Education Opportunities", "Longhorn Comp Studies Bk 4 pp. 125–152"),
    ],
}

def _build_844_entries() -> list[tuple]:
    rows = []

    # 1. Primary (Standard 1 - Standard 8)
    primary_classes = [f"Standard {i}" for i in range(1, 9)]
    for std in primary_classes:
        for subj in EIGHT_FOUR_FOUR_PRIMARY_SUBJECTS:
            cb1 = f"KLB Primary {subj} ({std})"
            cb2 = f"Longhorn Primary {subj} ({std})"
            cb3 = f"Oxford Primary {subj} ({std})"
            topics = [
                (f"1. Unit 1: Core Foundations ({std})", f"1.1 Fundamental Concepts in {subj} ({std})", f"{cb1} pp. 1–28"),
                (f"1. Unit 1: Core Foundations ({std})", f"1.2 Guided Practice and Examples ({std})", f"{cb1} pp. 29–56"),
                (f"2. Unit 2: Skill Development ({std})", f"2.1 Intermediate Applications in {subj} ({std})", f"{cb1} pp. 57–88"),
                (f"2. Unit 2: Skill Development ({std})", f"2.2 Problem Solving and Exercises ({std})", f"{cb1} pp. 89–118"),
                (f"3. Unit 3: Consolidation & Revision ({std})", f"3.1 Topical Review & KCPE Preparation ({std})", f"{cb1} pp. 119–148"),
            ]
            for topic, sub_topic, ref_pages in topics:
                objectives = (
                    f"By the end of the lesson, the learner should be able to:\n"
                    f"a) define and explain key terms in {sub_topic},\n"
                    f"b) solve structured problems based on {sub_topic}."
                )
                kiq = f"What are the main principles of {sub_topic}?"
                activities = f"Teacher explanation, guided chalkboard examples, and individual written exercises on {sub_topic}."
                aids = f"{std} {subj} textbooks ({ref_pages}), wall charts, chalk/whiteboard, past papers"
                assessment = "Oral questioning, written class exercise, topical quiz"
                rows.append((
                    "8-4-4",
                    std,
                    subj,
                    topic,
                    sub_topic,
                    objectives,
                    kiq,
                    activities,
                    "",
                    aids,
                    cb1,
                    cb2,
                    cb3,
                    ref_pages,
                    assessment,
                ))

    # 2. Secondary (Form 4 only)
    for subj in EIGHT_FOUR_FOUR_SECONDARY_SUBJECTS:
        base_cb1, base_cb2, base_cb3 = EIGHT_FOUR_FOUR_COURSEBOOKS.get(
            subj,
            (f"KLB Secondary {subj}", f"Longhorn Secondary {subj}", f"Oxford Secondary {subj}"),
        )
        cb1, cb2, cb3 = f"{base_cb1} Form 4", f"{base_cb2} Form 4", f"{base_cb3} Form 4"

        specific = FORM_4_SPECIFIC_SYLLABUS.get(subj)
        if specific:
            topics = specific
        else:
            topics = [
                (f"1. Form 4 Core Concepts in {subj}", f"1.1 Advanced Principles and Analysis in {subj}", f"{cb1} pp. 1–48"),
                (f"2. Form 4 Applied Skills in {subj}", f"2.1 Practical and Analytical Tasks in {subj}", f"{cb1} pp. 49–96"),
                (f"3. Form 4 Synthesis & Evaluation in {subj}", f"3.1 Contemporary Applications & KCSE Revision", f"{cb1} pp. 97–144"),
            ]

        for topic, sub_topic, ref_pages in topics:
            objectives = (
                f"By the end of the lesson, the learner should be able to:\n"
                f"a) explain key concepts under {sub_topic},\n"
                f"b) apply principles of {sub_topic} to solve KCSE-level questions."
            )
            kiq = f"How do we apply {sub_topic} in real-life and exam contexts?"
            activities = (
                f"Exposition, class discussion, worked examples, and structured practice on {sub_topic}."
            )
            aids = f"Form 4 {subj} textbooks ({ref_pages}), charts, past KCSE papers, reference notes"
            assessment = "Oral questions, structured essay/calculation tasks, CAT"
            rows.append((
                "8-4-4",
                "Form 4",
                subj,
                topic,
                sub_topic,
                objectives,
                kiq,
                activities,
                "",
                aids,
                cb1,
                cb2,
                cb3,
                ref_pages,
                assessment,
            ))

    return rows

# ==============================================================================
# MASTER DATABASE SEEDER FUNCTION
# ==============================================================================
def seed_all_syllabus_entries(conn):
    all_records = _build_cbc_entries() + _build_844_entries()
    with conn.cursor() as cur:
        # Purge deprecated Form 1-3 rows and outdated Grade 10-12 placeholders
        cur.execute(
            """
            DELETE FROM cbe_curriculum_bank
            WHERE (curriculum = '8-4-4' AND grade IN ('Form 1', 'Form 2', 'Form 3'))
               OR (curriculum = 'CBC / CBE' AND grade IN ('Grade 10', 'Grade 11', 'Grade 12'));
            """
        )
        execute_values(
            cur,
            """
            INSERT INTO cbe_curriculum_bank (
                curriculum, grade, learning_area, strand, sub_strand,
                learning_outcomes, key_inquiry_q, learning_experiences,
                core_comp_values_pcis, learning_resources,
                coursebook_1, coursebook_2, coursebook_3,
                reference_pages, assessment_methods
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
                reference_pages = EXCLUDED.reference_pages,
                assessment_methods = EXCLUDED.assessment_methods;
            """,
            all_records,
        )
    conn.commit()
