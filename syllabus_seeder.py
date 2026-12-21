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


def _get_cbc_early_to_junior_catalog() -> dict:
    return {
        # =====================================================================
        # PP1 & PP2 (EARLY YEARS EDUCATION)
        # =====================================================================
        ("PP1", "Language Activities"): [
            (1, "1.0 Listening and Speaking", "1.1 Greetings, Polite Expressions & Self-Introduction", "pp. 1-14"),
            (2, "1.0 Listening and Speaking", "1.2 Naming Family Members, Domestic Animals & Classroom Objects", "pp. 15-28"),
            (3, "2.0 Pre-Reading Skills", "2.1 Picture Reading, Visual Discrimination & Left-to-Right Orientation", "pp. 29-42"),
            (4, "2.0 Pre-Reading Skills", "2.2 Phonics Letter Sounds (a-m) & Rhyming Songs", "pp. 43-58"),
            (5, "2.0 Pre-Reading Skills", "2.3 Phonics Letter Sounds (n-z) & Matching Letters to Pictures", "pp. 59-74"),
            (6, "3.0 Pre-Writing Skills", "3.1 Scribbling, Colouring Within Borders & Pencil Grip", "pp. 75-90"),
            (7, "3.0 Pre-Writing Skills", "3.2 Tracing Lines, Curves, Patterns & Lowercase Letters", "pp. 91-110"),
        ],
        ("PP1", "Mathematical Activities"): [
            (1, "1.0 Pre-Number Activities", "1.1 Sorting & Grouping by Colour, Size, Shape & Texture", "pp. 1-16"),
            (2, "1.0 Pre-Number Activities", "1.2 Matching, Pairing Equal Sets & Ordering (Big/Small, Tall/Short)", "pp. 17-32"),
            (3, "2.0 Numbers (1-10)", "2.1 Rote Counting 1-10 & Counting Concrete Objects 1-5", "pp. 33-48"),
            (4, "2.0 Numbers (1-10)", "2.2 Counting Concrete Objects 6-10 & Tracing Number Symbols 1-10", "pp. 49-66"),
            (5, "3.0 Measurement", "3.1 Comparing Heavy vs Light, Long vs Short & Full vs Empty", "pp. 67-84"),
            (6, "3.0 Measurement", "3.2 Daily Routines (Morning, Afternoon, Night) & Kenyan Coins Play", "pp. 85-98"),
            (7, "4.0 Geometry", "4.1 Basic Shapes (Circle, Triangle, Square, Rectangle) & Positions", "pp. 99-114"),
        ],
        ("PP1", "Hygiene & Nutrition (Home Science)"): [
            (1, "1.0 Personal Hygiene", "1.1 Handwashing Steps, Toothbrushing & Toilet Etiquette", "pp. 1-18"),
            (2, "2.0 Care of Personal Items & Clothes", "2.1 Using Handkerchief/Comb, Cleaning Shoes & Folding Clothes", "pp. 19-36"),
            (3, "3.0 Healthy Foods & Table Manners", "3.1 Identifying Fruits, Vegetables & Healthy Snacks; Washing Fruits", "pp. 37-56"),
            (4, "4.0 Home & Kitchen Safety", "4.1 Safe Handling of Utensils, Tidying Rooms & Avoiding Hot/Sharp Objects", "pp. 57-76"),
        ],
        ("PP1", "Digital Literacy & Computer Play"): [
            (1, "1.0 Digital Devices Around Us", "1.1 Identifying Phones, Tablets, Computers, TVs & Radios", "pp. 1-16"),
            (2, "2.0 Safe Device Handling & Screen Rules", "2.1 Holding Tablets Safely, Sitting Posture & Healthy Screen Time", "pp. 17-32"),
            (3, "3.0 Touch & Mouse Play Activities", "3.1 Tapping, Dragging, Colouring Shapes & Letter/Number Matching Games", "pp. 33-50"),
        ],
        ("PP2", "Language Activities"): [
            (1, "1.0 Listening and Speaking", "1.1 Two-Step Instructions, News Telling, Riddles & Tongue Twisters", "pp. 1-20"),
            (2, "2.0 Reading Readiness", "2.1 Review of Letter Sounds (a-z), Consonant Blends & Sight Words", "pp. 21-44"),
            (3, "2.0 Reading Readiness", "2.2 Reading Three-Letter CVC Words & Short Picture Sentences", "pp. 45-68"),
            (4, "3.0 Writing Readiness", "3.1 Writing Uppercase & Lowercase Letters on Lined Paper", "pp. 69-92"),
            (5, "3.0 Writing Readiness", "3.2 Copying Simple Words, Spacing & Writing Own Full Name", "pp. 93-116"),
        ],
        ("PP2", "Mathematical Activities"): [
            (1, "1.0 Classification & Patterns", "1.1 Sorting by Multiple Attributes, Number & Shape Patterns", "pp. 1-20"),
            (2, "2.0 Numbers (1-50)", "2.1 Counting 1-20, Number Value & Writing Symbols 1-20", "pp. 21-44"),
            (3, "2.0 Numbers (1-50)", "2.2 Rote Counting 21-50, Counting in Tens & Missing Numbers", "pp. 45-64"),
            (4, "3.0 Number Operations", "3.1 Putting Together (Addition up to 10) & Taking Away (Within 10)", "pp. 65-88"),
            (5, "4.0 Measurement & Geometry", "4.1 Non-Standard Length/Mass/Capacity, Days of Week, Kenyan Coins & 3D Objects", "pp. 89-118"),
        ],
        ("PP2", "Hygiene & Nutrition (Home Science)"): [
            (1, "1.0 Personal & Oral Hygiene", "1.1 Care of Eyes, Ears, Nose, Teeth & Nails; Cleanliness Habits", "pp. 1-22"),
            (2, "2.0 Food Hygiene & Kitchen Utensils", "2.1 Identifying Kitchen Utensils, Washing Hands & Covering Food From Flies", "pp. 23-44"),
            (3, "3.0 Care of Clothes & Shelter", "3.1 Matching Clothes to Weather, Sweeping/Dusting & Making a Bed", "pp. 45-68"),
            (4, "4.0 First Aid Basics & Child Safety", "4.1 Reporting Minor Cuts/Burns, Stranger Danger & Fire/Electrical Safety", "pp. 69-90"),
        ],
        ("PP2", "Digital Literacy & Computer Play"): [
            (1, "1.0 Basic Computer Parts", "1.1 Monitor, System Unit, Keyboard, Mouse, Printer & Tablet", "pp. 1-20"),
            (2, "2.0 Turning Devices On/Off Safely", "2.1 Power Buttons, Safe Shutdown & Caring for Digital Devices", "pp. 21-38"),
            (3, "3.0 Digital Drawing & Early Keyboarding", "3.1 Drawing & Colouring in Paint, Typing Own Name & Phonics Games", "pp. 39-58"),
        ],

        # =====================================================================
        # LOWER PRIMARY (GRADES 1 - 3)
        # =====================================================================
        ("Grade 1", "Mathematical Activities"): [
            (1, "1.0 Numbers: Pre-Number & Whole Numbers", "1.1 Sorting, Matching, Ordering & Counting 1-50", "pp. 1-24"),
            (2, "1.0 Numbers: Whole Numbers (1-100)", "1.2 Place Value (Ones & Tens), Counting in 2s/5s/10s & Number Patterns", "pp. 25-52"),
            (3, "1.0 Numbers: Addition & Subtraction", "1.3 Addition (Sum up to 50) & Subtraction Within 50", "pp. 53-88"),
            (4, "2.0 Measurement", "2.1 Length, Mass & Capacity Using Non-Standard Units", "pp. 89-118"),
            (5, "2.0 Measurement", "2.2 Days of the Week, Months & Kenyan Currency (up to KSh 100)", "pp. 119-144"),
            (6, "3.0 Geometry", "3.1 Straight/Curved Lines, Rectangles, Squares, Triangles & Circles", "pp. 145-170"),
        ],
        ("Grade 1", "Hygiene & Nutrition (Home Science)"): [
            (1, "1.0 Healthy Practices & Personal Hygiene", "1.1 Handwashing, Bathing, Care of Teeth/Hair & Healthy Habits", "pp. 1-26"),
            (2, "2.0 Foods & Nutrition", "2.1 Food Sources, Fruits/Vegetables, Healthy Snacks & Table Etiquette", "pp. 27-54"),
            (3, "3.0 Home Care & Cleaning", "3.1 Cleaning Utensils, Sweeping/Mopping & Safe Storage of Medicines", "pp. 55-82"),
            (4, "4.0 Safety & First Aid", "4.1 Preventing Falls, Burns, Cuts & Reporting Emergencies", "pp. 83-108"),
        ],
        ("Grade 1", "Digital Literacy & Computer Basics"): [
            (1, "1.0 Introduction to Digital Devices", "1.1 Types of Digital Devices, Parts of a Desktop/Laptop & Proper Posture", "pp. 1-22"),
            (2, "2.0 Mouse & Touchscreen Operations", "2.1 Pointing, Clicking, Double-Clicking, Dragging & Scrolling", "pp. 23-44"),
            (3, "3.0 Basic Keyboarding & Digital Safety", "3.1 Letter/Number Keys, Spacebar, Enter & Safe Screen Habits", "pp. 45-68"),
        ],
        ("Grade 2", "Mathematical Activities"): [
            (1, "1.0 Numbers: Whole Numbers (1-500)", "1.1 Place Value (Ones, Tens, Hundreds), Ordering & Number Patterns", "pp. 1-30"),
            (2, "1.0 Numbers: Fractions", "1.2 Identifying & Shading Halves (1/2) and Quarters (1/4)", "pp. 31-48"),
            (3, "1.0 Numbers: Addition & Subtraction", "1.3 Addition & Subtraction Within 500 With and Without Regrouping", "pp. 49-86"),
            (4, "1.0 Numbers: Multiplication & Division", "1.4 Multiplication as Repeated Addition (up to 5x5) & Equal Sharing", "pp. 87-112"),
            (5, "2.0 Measurement", "2.1 Length (Metres), Mass (kg), Capacity (Litres), Clock Face & Money (up to KSh 500)", "pp. 113-156"),
            (6, "3.0 Geometry", "3.1 Lines, Ovals, Rectangles, Squares, Triangles & Geometric Patterns", "pp. 157-184"),
        ],
        ("Grade 2", "Hygiene & Nutrition (Home Science)"): [
            (1, "1.0 Food Groups & Balanced Meals", "1.1 Energy-Giving, Body-Building & Protective Foods", "pp. 1-28"),
            (2, "2.0 Kitchen Hygiene & Food Storage", "2.1 Washing/Drying Utensils, Clean Drinking Water & Covering Food", "pp. 29-56"),
            (3, "3.0 Care of Clothes & Bedding", "3.1 Sorting & Washing Handkerchiefs/Socks, Making a Bed & Airing Bedding", "pp. 57-84"),
            (4, "4.0 Basic First Aid & Home Safety", "4.1 Treating Minor Cuts, Nosebleeds, Burns & Safe Handling of Sharp Tools", "pp. 85-110"),
        ],
        ("Grade 2", "Digital Literacy & Computer Basics"): [
            (1, "1.0 Computer Hardware & Peripherals", "1.1 Input, Output & Storage Devices; Connecting Chargers/Cables Safely", "pp. 1-24"),
            (2, "2.0 Keyboarding & Simple Text Entry", "2.1 Shift, Caps Lock, Backspace, Arrow Keys & Typing Short Sentences", "pp. 25-48"),
            (3, "3.0 Digital Drawing & Online Safety", "3.1 Creating Shapes/Patterns in Paint & Basic Cyber Safety Rules", "pp. 49-72"),
        ],
        ("Grade 3", "Mathematical Activities"): [
            (1, "1.0 Numbers: Whole Numbers (1-1,000)", "1.1 Place Value up to Thousands, Ordering Numbers & Number Patterns", "pp. 1-30"),
            (2, "1.0 Numbers: Fractions", "1.2 Fractions (1/2, 1/4, 1/8, 1/3, 1/5) & Comparing Fractions", "pp. 31-52"),
            (3, "1.0 Numbers: Addition & Subtraction", "1.3 Addition & Subtraction Within 1,000 With Regrouping", "pp. 53-86"),
            (4, "1.0 Numbers: Multiplication & Division", "1.4 Multiplication Tables up to 10x10 & Division by Single-Digit Numbers", "pp. 87-120"),
            (5, "2.0 Measurement", "2.1 Metres/Centimetres, Mass (kg), Capacity (Litres), Time & Money (up to KSh 1,000)", "pp. 121-166"),
            (6, "3.0 Geometry", "3.1 Position, Direction (Clockwise/Anti-Clockwise Turns) & Combined Shapes", "pp. 167-194"),
        ],
        ("Grade 3", "Hygiene & Nutrition (Home Science)"): [
            (1, "1.0 Balanced Diet & Food Preservation", "1.1 Planning a Balanced Meal & Simple Preservation (Drying, Refrigeration)", "pp. 1-30"),
            (2, "2.0 Laundry & Ironing Safety", "2.1 Sorting, Washing, Rinsing, Drying & Safe Ironing of Clothes", "pp. 31-60"),
            (3, "3.0 Basic Needlework", "3.1 Needlework Tools, Threading a Needle & Simple Running Stitch", "pp. 61-88"),
            (4, "4.0 Cleaning Home & Waste Management", "4.1 Sweeping, Dusting, Mopping Floors & Sorting Household Waste", "pp. 89-116"),
        ],
        ("Grade 3", "Digital Literacy & Computer Basics"): [
            (1, "1.0 Word Processing Basics", "1.1 Opening, Typing, Formatting Font/Colour, Saving & Closing a Document", "pp. 1-28"),
            (2, "2.0 Introduction to Block Coding (ScratchJr)", "2.1 Sequencing Motion Blocks, Sprites & Simple Interactive Stories", "pp. 29-56"),
            (3, "3.0 Responsible Digital Citizenship", "3.1 Password Privacy, Seeking Adult Help Online & Device Care", "pp. 57-82"),
        ],

        # =====================================================================
        # UPPER PRIMARY (GRADES 4 - 6)
        # =====================================================================
        ("Grade 4", "Mathematics"): [
            (1, "1.0 Numbers: Whole Numbers", "1.1 Place Value up to Tens of Thousands, Rounding Off, Roman Numerals (I-X) & Factors/Multiples", "pp. 1-36"),
            (2, "1.0 Numbers: Four Operations", "1.2 Addition/Subtraction up to 10,000, 2-Digit Multiplication & Long Division", "pp. 37-74"),
            (3, "1.0 Numbers: Fractions & Decimals", "1.3 Proper, Improper & Mixed Fractions; Tenths & Hundredths", "pp. 75-112"),
            (4, "2.0 Measurement", "2.1 Length (km/m/cm), Perimeter, Area by Unit Squares, Mass, Capacity, Time & Money", "pp. 113-168"),
            (5, "3.0 Geometry, Algebra & Data", "3.1 Angles, 2D/3D Shapes, Simple Letter Equations & Tally/Bar Graphs", "pp. 169-208"),
        ],
        ("Grade 4", "Science & Technology (Computer & Coding)"): [
            (1, "1.0 Living Things & Human Body", "1.1 Flowering/Non-Flowering Plants, Vertebrates/Invertebrates & Human Digestive System", "pp. 1-46"),
            (2, "2.0 Computer Hardware & File Management", "2.1 Input, Processing, Output & Storage Devices; Creating Folders & Saving Files", "pp. 47-86"),
            (3, "3.0 Word Processing & Scratch Coding", "3.1 Formatting Documents, Inserting Pictures & Visual Programming Loops in Scratch", "pp. 87-126"),
            (4, "4.0 Matter, Force, Energy & Space", "4.1 States of Matter, Floating/Sinking, Light, Heat, Sound, Shadows & Moon Phases", "pp. 127-166"),
        ],
        ("Grade 4", "Home Science"): [
            (1, "1.0 Healthy Living & Personal Grooming", "1.1 Pre-Teen Hygiene, Care of Skin/Hair/Nails, Posture & Care of Personal Items", "pp. 1-28"),
            (2, "2.0 Home Care & Cleaning Materials", "2.1 Cleaning Equipment, Sweeping, Dusting, Mopping & Care of Leather/Canvas Shoes", "pp. 29-56"),
            (3, "3.0 Foods and Nutrition", "3.1 Food Nutrients, Food Hygiene, Safe Kitchen Practices & Boiling/Steaming/Shallow Frying", "pp. 57-94"),
            (4, "4.0 Clothing, Needlework & Laundry", "4.1 Tacking, Running & Hemming Stitches, Fixing Buttons & Laundering Clothes", "pp. 95-132"),
        ],
        ("Grade 5", "Mathematics"): [
            (1, "1.0 Numbers: Whole Numbers", "1.1 Place Value up to Hundreds of Thousands, Rounding Off, Divisibility Tests, HCF & LCM", "pp. 1-40"),
            (2, "1.0 Numbers: Fractions & Decimals", "1.2 Adding/Subtracting Fractions & Decimals up to Thousandths", "pp. 41-78"),
            (3, "2.0 Measurement", "2.1 Area of Triangles/Rectangles, Volume of Cubes/Cuboids, Time, Budgets & Taxes", "pp. 79-148"),
            (4, "3.0 Geometry, Algebra & Data", "3.1 Measuring Angles With Protractor, Parallel/Perpendicular Lines, Equations & Frequency Tables", "pp. 149-202"),
        ],
        ("Grade 5", "Science & Technology (Computer & Coding)"): [
            (1, "1.0 Living Things, Body Systems & Health", "1.1 Sense Organs, Breathing System, Waterborne Diseases & Waste Management", "pp. 1-54"),
            (2, "2.0 Computer Systems & Word Processing", "2.1 Storage Media, Creating Tables, Page Setup & Formatting in Word Processor", "pp. 55-94"),
            (3, "3.0 Visual Programming & Cyber Ethics", "3.1 Interactive Animations/Games in Scratch, Safe Internet Search & Digital Etiquette", "pp. 95-132"),
            (4, "4.0 Matter, Mixtures, Force & Energy", "4.1 Separating Mixtures (Filtration, Decanting, Magnetism), Gravity, Friction & Heat Transfer", "pp. 133-170"),
        ],
        ("Grade 5", "Home Science"): [
            (1, "1.0 Healthy Living & Adolescent Changes", "1.1 Physical/Emotional Changes in Pre-Teens, Personal Hygiene & Time Management", "pp. 1-28"),
            (2, "2.0 Consumer Education & Surfaces", "2.1 Wise Buying, Budgeting & Care of Wooden, Glass, Plastic & Earthenware Surfaces", "pp. 29-56"),
            (3, "3.0 Foods, Nutrition & Cookery", "3.1 Food Preservation, Deficiency Diseases, Roasting/Baking/Stewing & Balanced Meals", "pp. 57-98"),
            (4, "4.0 Clothing, Embroidery & Laundry", "4.1 Permanent/Decorative Stitches, Mending Tears, Stain Removal & Laundry Work", "pp. 99-138"),
        ],
        ("Grade 6", "Mathematics"): [
            (1, "1.0 Numbers: Whole Numbers, Squares & Roots", "1.1 Place Value up to Millions, Rounding Off, Squares, Square Roots, LCM & GCD", "pp. 1-40"),
            (2, "1.0 Numbers: Fractions, Decimals & Percentages", "1.2 Operations on Fractions/Decimals & Converting to Percentages", "pp. 41-80"),
            (3, "2.0 Measurement", "2.1 Circumference, Area of Combined Shapes, Volume, Speed, Profit/Loss & Banking", "pp. 81-152"),
            (4, "3.0 Geometry, Algebra, Data & KPSEA Review", "3.1 Angles in Polygons, 3D Nets, Algebraic Inequalities, Pie Charts & KPSEA Practice", "pp. 153-210"),
        ],
        ("Grade 6", "Science & Technology (Computer & Coding)"): [
            (1, "1.0 Living Things & Human Systems", "1.1 Flower Parts, Pollination, Circulatory System, Reproductive Health & First Aid", "pp. 1-58"),
            (2, "2.0 Spreadsheets & Presentation Software", "2.1 Entering Data, Formulas (SUM, AVERAGE), Charts & Designing Slide Decks", "pp. 59-102"),
            (3, "3.0 Scratch Coding & Cybersecurity", "3.1 Conditionals, Variables & Loops in Scratch; Digital Footprint & Strong Passwords", "pp. 103-140"),
            (4, "4.0 Matter, Light, Electricity & Machines", "4.1 Properties of Gases, Reflection/Refraction, Electric Circuits, Levers & Pulleys", "pp. 141-182"),
        ],
        ("Grade 6", "Home Science"): [
            (1, "1.0 Healthy Living & Pre-Adolescent Care", "1.1 Puberty Hygiene, Cosmetics Safety & Non-Communicable Disease Prevention", "pp. 1-30"),
            (2, "2.0 Consumer Education & Home Management", "2.1 Consumer Rights, Comparative Shopping, Kitchen Equipment & First Aid Kit", "pp. 31-60"),
            (3, "3.0 Special Diets & Meal Preparation", "3.1 Diets for Children/Elderly/Sick, Two-Course Meals & Baking Flour Mixtures", "pp. 61-106"),
            (4, "4.0 Garment Construction & Knitting/Crochet", "4.1 Simple Garments, Knitting/Crocheting Basics, Laundry & KPSEA Practical Portfolio", "pp. 107-148"),
        ],

        # =====================================================================
        # JUNIOR SCHOOL (GRADES 7 - 9)
        # =====================================================================
        ("Grade 7", "Mathematics"): [
            (1, "1.0 Numbers: Whole Numbers & Factors", "1.1 Place Value, Rounding Off, Divisibility Tests, Prime Factorisation, GCD & LCM", "pp. 1-42"),
            (2, "1.0 Numbers: Fractions, Decimals & Squares", "1.2 Operations on Fractions & Decimals, Squares & Square Roots by Factorisation", "pp. 43-82"),
            (3, "2.0 Algebra", "2.1 Algebraic Expressions, Simplifying Like Terms, Linear Equations & Inequalities", "pp. 83-122"),
            (4, "3.0 Measurements", "3.1 Pythagorean Relationship, Length, Area, Volume, Capacity, Time, Speed & Money", "pp. 123-212"),
            (5, "4.0 Geometry & Data Handling", "4.1 Angles, Geometrical Constructions, Frequency Tables, Bar Graphs & Pie Charts", "pp. 213-272"),
        ],
        ("Grade 7", "Integrated Science"): [
            (1, "1.0 Scientific Investigation", "1.1 Laboratory Safety, Hazard Symbols, Apparatus, SI Units & Scientific Method", "pp. 1-44"),
            (2, "2.0 Mixtures, Elements & Compounds", "2.1 Separating Mixtures (Filtration, Distillation, Chromatography) & Acids, Bases & Indicators", "pp. 45-90"),
            (3, "3.0 Living Things & Their Environment", "3.1 Human Reproductive System, Adolescence & Human Excretory System (Skin & Kidney)", "pp. 91-140"),
            (4, "4.0 Force and Energy", "4.1 Static Electricity, Simple Electric Circuits, Electrical Safety & Magnetism", "pp. 141-208"),
        ],
        ("Grade 7", "Pre-Technical Studies (Computer & Technical)"): [
            (1, "1.0 Foundations & Safety", "1.1 Workshop Safety, Personal Protective Equipment & Computer Hardware/Software Basics", "pp. 1-44"),
            (2, "2.0 Technical Drawing & ICT Communication", "2.1 Plane Geometry, Freehand Sketching, Dimensioning & Digital Communication Tools", "pp. 45-88"),
            (3, "3.0 Materials & Tools for Production", "3.1 Metallic & Non-Metallic Materials, Measuring/Marking Tools & Workshop Care", "pp. 89-132"),
            (4, "4.0 Computer Studies: Office Apps & Coding", "4.1 Word Processing, Spreadsheets (Formulas/Charts), Scratch Programming & Cyber Hygiene", "pp. 133-186"),
            (5, "5.0 Entrepreneurship & Money", "5.1 Entrepreneurial Qualities, Production of Goods/Services & Kenyan Currency Security Features", "pp. 187-232"),
        ],
        ("Grade 7", "Agriculture & Nutrition (Home Science)"): [
            (1, "1.0 Conservation of Resources", "1.1 Controlling Soil Erosion, Water Harvesting & Conserving Wild Animals", "pp. 1-36"),
            (2, "2.0 Food Production Processes", "2.1 Site Selection, Land Preparation, Planting, Crop Management & Animal Husbandry", "pp. 37-84"),
            (3, "3.0 Home Science: Hygiene & Home Care", "3.1 Personal Hygiene, Cleaning Home Surfaces, Laundry of Loose-Coloured Clothes & Pest Control", "pp. 85-128"),
            (4, "4.0 Home Science: Nutrition & Clothing", "4.1 Nutrient Conservation in Cooking, Seam Finishes, Knitting/Crocheting & Suspended Gardens", "pp. 129-224"),
        ],
        ("Grade 8", "Mathematics"): [
            (1, "1.0 Numbers: Integers, Fractions & Standard Form", "1.1 Operations on Integers, Combined Operations on Fractions/Decimals & Standard Form", "pp. 1-48"),
            (2, "1.0 Numbers: Squares, Cubes & Roots", "1.2 Squares/Square Roots from Tables & Cubes/Cube Roots by Factorisation", "pp. 49-96"),
            (3, "2.0 Algebra", "2.1 Algebraic Fractions, Factorisation, Simultaneous Linear Equations & Linear Graphs", "pp. 97-148"),
            (4, "3.0 Measurements", "3.1 Area of Sectors/Segments, Surface Area & Volume of Prisms, Cylinders & Spheres", "pp. 149-196"),
            (5, "4.0 Geometry, Data & Probability", "4.1 Geometrical Constructions, Bearing, Scale Drawing, Polygons, Mean/Mode/Median & Probability", "pp. 197-280"),
        ],
        ("Grade 8", "Integrated Science"): [
            (1, "1.0 Mixtures, Elements & Compounds", "1.1 Elements, Atoms, Molecules, Chemical Symbols, Kinetic Theory & Physical vs Chemical Changes", "pp. 1-54"),
            (2, "2.0 Living Things & Their Environment", "2.1 The Cell & Light Microscope, Diffusion & Osmosis, Human Reproduction & Excretory System", "pp. 55-138"),
            (3, "3.0 Force and Energy", "3.1 Energy Transformation, Pressure in Solids & Liquids, Atmospheric Pressure & Electromagnets", "pp. 139-224"),
        ],
        ("Grade 8", "Pre-Technical Studies (Computer & Technical)"): [
            (1, "1.0 Fire & Computer Data Safety", "1.1 Classes of Fire, Extinguishers, Data Threats, Malware & Backup Protection", "pp. 1-44"),
            (2, "2.0 Technical Drawing & Networking", "2.1 Plain Scale Drawing, Isometric Projection & Computer Networking Fundamentals", "pp. 45-90"),
            (3, "3.0 Materials, Tools & Production", "3.1 Composite Materials, Ceramics, Cutting/Holding Tools & Workshop Fabrication", "pp. 91-136"),
            (4, "4.0 Computer Studies: Spreadsheets & Coding", "4.1 Advanced Spreadsheets (IF, SUMIF), Presentation Design & Visual Coding Projects", "pp. 137-182"),
            (5, "5.0 Entrepreneurship & Bookkeeping", "5.1 Income & Expenditure Records, Marketing, Consumer Protection & Business Ethics", "pp. 183-220"),
        ],
        ("Grade 8", "Agriculture & Nutrition (Home Science)"): [
            (1, "1.0 Soil, Water & Kitchen Gardening", "1.1 Soil Conservation Measures, Water Harvesting/Storage & Multi-Storey Kitchen Gardens", "pp. 1-44"),
            (2, "2.0 Crop & Poultry Production", "2.1 Poultry Rearing in a Fold, Crop Pest/Disease Control & Animal Products Preparation", "pp. 45-88"),
            (3, "3.0 Home Science: Food Preservation & Cookery", "3.1 Preserving Meat and Milk, Cooking Carbohydrate/Protein Foods & Meal Presentation", "pp. 89-136"),
            (4, "4.0 Home Science: Home Care & Sewing", "4.1 Weekly Cleaning of Kitchen/Living Rooms, Special Fabrics, Constructing Aprons & Value Addition", "pp. 137-236"),
        ],
        ("Grade 9", "Mathematics"): [
            (1, "1.0 Numbers: Indices, Logarithms & Rates", "1.1 Laws of Indices, Standard Form, Common Logarithms & Compound Proportions/Rates of Work", "pp. 1-52"),
            (2, "2.0 Algebra: Matrices & Inequalities", "2.1 Matrix Order, Addition, Subtraction, Scalar Multiplication & Linear Inequalities", "pp. 53-102"),
            (3, "3.0 Measurements & Commercial Arithmetic", "3.1 Area of Frustums/Cones/Pyramids, Compound Interest, Hire Purchase, Income Tax & Forex", "pp. 103-156"),
            (4, "4.0 Geometry & Trigonometry", "4.1 Equations of Straight Lines, Similarity & Enlargement, Sine, Cosine & Tangent Ratios", "pp. 157-210"),
            (5, "5.0 Data Handling, Probability & KJSEA Review", "5.1 Grouped Data, Histograms, Theoretical Probability & KJSEA Competency Assessment", "pp. 211-268"),
        ],
        ("Grade 9", "Pre-Technical Studies (Computer & Technical)"): [
            (1, "1.0 Raised Platforms & Hazardous Substances", "1.1 Safety on Raised Platforms, Handling Hazardous Substances & Career Exploration", "pp. 1-36"),
            (2, "2.0 Oblique & Orthographic Projection", "2.1 Oblique Projection, First/Third Angle Orthographic Views & Technical Dimensioning", "pp. 37-82"),
            (3, "3.0 Materials, Tools & Workshop Projects", "3.1 Wood, Ferrous/Non-Ferrous Metals, Plastics, Holding/Driving/Finishing Tools & Waste Safety", "pp. 83-146"),
            (4, "4.0 Computer Studies: Visual Programming & Cyber Safety", "4.1 Event-Driven Visual Programming, Digital Communication & Online Data Protection", "pp. 147-186"),
            (5, "5.0 Entrepreneurship & KJSEA Portfolio", "5.1 Financial Services, Government & Business, Business Plan Preparation & KJSEA Review", "pp. 187-224"),
        ],
        ("Grade 9", "Agriculture & Nutrition (Home Science)"): [
            (1, "1.0 Integrated Farming & Soil Fertility", "1.1 Conserving Animal Feeds, Organic Gardening & Soil Fertility Management", "pp. 1-46"),
            (2, "2.0 Livestock Health & Zoonotic Prevention", "2.1 Rearing Rabbits/Goats, Animal Health Care & Preventing Zoonotic Diseases", "pp. 47-90"),
            (3, "3.0 Home Science: Flour Mixtures & Preservation", "3.1 Cooking Flour Mixtures (Cakes, Mandazi, Chapati), Leftovers & Solar Drying/Canning", "pp. 91-140"),
            (4, "4.0 Home Science: Laundry, Disinfection & Agribusiness", "4.1 Stain Removal, Disinfecting Surfaces, Garment Mending, Farm Budgeting & KJSEA Portfolio", "pp. 141-224"),
        ],
    }
def _get_cbc_senior_catalog() -> dict:
    return {
        # =====================================================================
        # SENIOR SCHOOL PATHWAYS (GRADES 10 - 12)
        # =====================================================================
        ("Grade 10", "Core Mathematics"): [
            (1, "1.0 Numbers and Algebra", "1.1 Real Numbers, Surds Operations, Indices & Laws of Logarithms", "pp. 1-42"),
            (2, "1.0 Numbers and Algebra", "1.2 Quadratic Expressions/Equations, Linear Inequalities, AP & GP Sequences", "pp. 43-120"),
            (3, "2.0 Measurements and Geometry", "2.1 Similarity, Enlargement, Trigonometry (Sine/Cosine Rules), Coordinate Geometry & Circles", "pp. 121-224"),
            (4, "3.0 Vectors, Statistics & Probability", "3.1 2D Column Vectors, Grouped Data Histograms & Combined Probability Events", "pp. 225-308"),
        ],
        ("Grade 10", "Physics"): [
            (1, "1.0 Mechanics and Thermal Physics", "1.1 Physical Quantities, Vernier Callipers/Micrometer, Linear Motion & Newton's Laws", "pp. 1-80"),
            (2, "1.0 Mechanics and Thermal Physics", "1.2 Work, Energy, Power, Simple Machines, Turning Effect of Forces & Fluid Mechanics", "pp. 81-164"),
            (3, "1.0 Mechanics and Thermal Physics", "1.3 Thermometry, Thermal Expansion, Gas Laws, Heat Capacity & Modes of Heat Transfer", "pp. 165-226"),
            (4, "2.0 Waves and Optics", "2.1 Wave Properties, Curved Mirrors, Prisms, Total Internal Reflection, Lenses & Sound Waves", "pp. 227-316"),
        ],
        ("Grade 10", "Chemistry"): [
            (1, "1.0 Inorganic Chemistry", "1.1 Atomic Structure (s, p, d orbitals), Periodic Table Periodicity, Bonding & Salts", "pp. 1-106"),
            (2, "2.0 Physical Chemistry", "2.1 The Mole Concept, Stoichiometry, Volumetric Analysis (Titration) & Thermochemistry", "pp. 107-196"),
            (3, "3.0 Organic Chemistry", "3.1 Homologous Series, Alkanes, Alkenes, Alkynes, Isomerism & Polymerisation", "pp. 197-256"),
            (4, "4.0 Environmental & Industrial Chemistry", "4.1 Air/Water Purification, Green Chemistry, Soda Ash, Cement & Sulphuric Acid Manufacture", "pp. 257-314"),
        ],
        ("Grade 10", "Biology"): [
            (1, "1.0 Cell Biology and Biodiversity", "1.1 Binomial Nomenclature, Five Kingdoms, Dichotomous Keys, Ultrastructure & Cell Physiology", "pp. 1-82"),
            (2, "2.0 Anatomy and Physiology of Plants", "2.1 Leaf Adaptations, Photosynthesis (Light/Dark Stages), Xylem Transpiration & Phloem", "pp. 83-130"),
            (3, "3.0 Anatomy and Physiology of Animals", "3.1 Biomolecules, Enzymes, Digestion, Mammalian Circulation, Immunity, Respiration & Homeostasis", "pp. 131-254"),
            (4, "4.0 Ecology and Conservation", "4.1 Ecosystem Dynamics, Food Webs, Nutrient Cycles & Kenyan Wildlife/Forest Conservation", "pp. 255-314"),
        ],
        ("Grade 10", "Computer Science"): [
            (1, "1.0 Foundation of Computer Science", "1.1 CPU Architecture, Number Systems, Binary Arithmetic, Logic Gates & Operating Systems", "pp. 1-50"),
            (2, "2.0 Computer Networking & Cybersecurity", "2.1 Network Topologies, OSI/TCP-IP Models, Cloud Computing, Cryptography & Data Protection Act", "pp. 51-102"),
            (3, "3.0 Algorithms & Python Programming", "3.1 Flowcharts, Pseudocode, Python Control Structures, Lists/Dicts, Functions & File Handling", "pp. 103-194"),
            (4, "4.0 Databases, Web & Emerging Tech", "4.1 Relational Databases, Normalisation, SQL, HTML5/CSS3/JS, AI/IoT & Capstone Project", "pp. 195-276"),
        ],
        ("Grade 10", "Home Science"): [
            (1, "1.0 Foods and Nutrition", "1.1 Macro/Micronutrients, Deficiency Disorders, Meal Planning, Preservation & Cooking Principles", "pp. 1-60"),
            (2, "2.0 Home Management & Maternal Care", "2.1 Sanitation, Budgeting, Consumer Rights, Antenatal/Postnatal Care & Immunisation", "pp. 61-120"),
            (3, "3.0 Clothing, Textiles & Interior Design", "3.1 Textile Fibres, Laundry, Sewing Machine, Pattern Drafting, Garment Construction & Soft Furnishings", "pp. 121-240"),
            (4, "4.0 Hospitality & Enterprise Portfolio", "4.1 Catering Services, Recipe Costing, Tailoring/Catering Business & Practical Portfolio", "pp. 241-268"),
        ],
        ("Grade 10", "History & Citizenship"): [
            (1, "1.0 Themes in Kenyan History", "1.1 Historical Sources, Evolution of Early Man, Peopling of Kenya & Pre-Colonial Organisation", "pp. 1-72"),
            (2, "2.0 Contacts, Trade & Colonialism", "2.1 Indian Ocean Trade, Swahili City-States, Portuguese/Omani Rule, Scramble & Mau Mau Struggle", "pp. 73-210"),
            (3, "3.0 Citizenship, Governance & Global History", "3.1 Constitution of Kenya (2010), Bill of Rights, Ancient African Civilisations & Industrial Revolution", "pp. 211-294"),
        ],
        ("Grade 10", "Geography"): [
            (1, "1.0 Practical Geography & GIS", "1.1 Topographical Maps (1:50,000), Cross-Sections, GIS, Remote Sensing & Fieldwork", "pp. 1-50"),
            (2, "2.0 Land-Forming Processes", "2.1 Plate Tectonics, Folding, Faulting, Volcanicity, Weathering, Rivers, Glaciation & Coasts", "pp. 51-128"),
            (3, "3.0 Climate, Resources & Spatial Planning", "3.1 Climatic Regions, Soils, Forestry, Mining, Agriculture, Urbanisation & Disaster Reduction", "pp. 129-304"),
        ],
        ("Grade 10", "Business Studies"): [
            (1, "1.0 Business & Money Management", "1.1 Business Environments, Entrepreneurship, Business Plans, Budgeting, Saving & Investment", "pp. 1-72"),
            (2, "2.0 Business Ownership & Governance", "2.1 Sole Proprietorships, Partnerships, Co-operatives, Companies, Ethics & Consumer Protection", "pp. 73-120"),
            (3, "3.0 Trade, Communication & Support Services", "3.1 Factors of Production, Home Trade, E-Commerce, ICT, Warehousing, Transport, Insurance & Banking", "pp. 121-238"),
            (4, "4.0 Financial Records & KRA Taxation", "4.1 Source Documents, Cash Book, Ledger, Trial Balance, KRA PIN, VAT, PAYE & Enterprise Project", "pp. 239-292"),
        ],
        ("Grade 11", "Core Mathematics"): [
            (1, "1.0 Algebra & Functions", "1.1 Polynomials, Remainder/Factor Theorems, Rational Functions & Exponential/Logarithmic Functions", "pp. 1-78"),
            (2, "2.0 Trigonometry & Coordinate Geometry", "2.1 Trigonometric Identities, Compound Angles, Equations of Circles & Parametric Equations", "pp. 79-162"),
            (3, "3.0 Introductory Calculus", "3.1 Limits, Differentiation from First Principles, Tangents/Normals, Optimisation & Definite Integration", "pp. 163-244"),
            (4, "4.0 Probability & Statistical Inference", "4.1 Permutations, Combinations, Binomial Distribution, Measures of Dispersion & Correlation", "pp. 245-312"),
        ],
        ("Grade 11", "Computer Science"): [
            (1, "1.0 Data Structures & Object-Oriented Programming", "1.1 Classes, Objects, Inheritance, Polymorphism, Stacks, Queues & Linked Lists in Python/Java", "pp. 1-92"),
            (2, "2.0 Systems Analysis & Software Engineering", "2.1 SDLC Models (Waterfall, Agile), Requirements Engineering, UML Diagrams & Software Testing", "pp. 93-174"),
            (3, "3.0 Advanced Databases & Full-Stack Web", "3.1 Transactions, Indexing, Stored Procedures, Backend APIs & Dynamic Web Applications", "pp. 175-258"),
        ],
        ("Grade 11", "Home Science"): [
            (1, "1.0 Advanced Nutrition & Diet Therapy", "1.1 Therapeutic Diets (Diabetes, Hypertension, HIV/AIDS), Food Fortification & Food Microbiology", "pp. 1-84"),
            (2, "2.0 Housing, Interior Furnishings & Energy", "2.1 House Selection, Ventilation, Lighting, Fuels Conservation & Soft Furnishing Construction", "pp. 85-168"),
            (3, "3.0 Advanced Garment Construction", "3.1 Tailoring Techniques, Collars, Sleeves, Fastenings, Textile Testing & Fashion Merchandising", "pp. 169-248"),
        ],
        ("Grade 12", "Core Mathematics"): [
            (1, "1.0 Advanced Calculus & Differential Equations", "1.1 Chain/Product/Quotient Rules, Integration by Substitution/Parts & First-Order Differential Equations", "pp. 1-88"),
            (2, "2.0 Vectors in 3D & Linear Programming", "2.1 3D Vectors, Dot/Cross Product, Equations of Lines/Planes & Multi-Constraint Optimisation", "pp. 89-168"),
            (3, "3.0 Numerical Methods & Summative Consolidation", "3.1 Newton-Raphson Method, Trapezoidal/Simpson's Rules & National Assessment Readiness", "pp. 169-236"),
        ],
        ("Grade 12", "Computer Science"): [
            (1, "1.0 Artificial Intelligence, Data Science & Security", "1.1 Machine Learning Pipelines, Data Visualisation, Ethical AI & Enterprise Network Security", "pp. 1-96"),
            (2, "2.0 National Computer Science Capstone Project", "2.1 Full Software System Implementation, User Manual, Testing Report & Portfolio Defence", "Project Guide"),
        ],
        ("Grade 12", "Home Science"): [
            (1, "1.0 Institutional Catering & Hospitality Management", "1.1 Menu Engineering, Event Catering, Quality Assurance & Hospitality Entrepreneurship", "pp. 1-88"),
            (2, "2.0 National Home Science Practical & Portfolio", "2.1 Timed Cookery Practical, Tailored Garment Showcase & Summative Competency Assessment", "Practical Guide"),
        ],
    }


def _get_844_detailed_catalog() -> dict:
    return {
        # =====================================================================
        # 8-4-4 SECONDARY | FORM 1 - FORM 4
        # =====================================================================
        ("Form 1", "Mathematics"): [
            (1, "1. Natural Numbers & Factors", "1.1 Place Value, Rounding Off, Divisibility Tests, Prime Factorisation, GCD & LCM", "pp. 1-42"),
            (2, "2. Integers, Fractions & Decimals", "2.1 Number Line Operations, BODMAS, Recurring Decimals & Standard Form", "pp. 43-94"),
            (3, "3. Squares, Square Roots & Algebraic Expressions", "3.1 Mathematical Tables, Factorisation, Expansion & Simplification", "pp. 95-140"),
            (4, "4. Rates, Ratio, Percentages & Linear Equations", "4.1 Proportions, Percentage Change, Solving Linear Equations & Simultaneous Equations", "pp. 141-194"),
            (5, "5. Commercial Arithmetic I & Coordinates/Graphs", "5.1 Profit, Loss, Discount, Commission, Cartesian Plane & Linear Graphs", "pp. 195-238"),
            (6, "6. Angles, Plane Figures, Constructions & Scale Drawing", "6.1 Parallel Lines, Polygons, Ruler/Compass Constructions, Bearings & Surveying", "pp. 239-296"),
            (7, "7. Length, Area, Volume, Capacity, Mass, Time & Solids", "7.1 Perimeter, Area of Polygons, Volume/Capacity, Density, Time & Nets of Solids", "pp. 297-358"),
        ],
        ("Form 2", "Mathematics"): [
            (1, "1. Cubes, Cube Roots, Reciprocals & Indices/Logarithms", "1.1 Tables of Cubes/Reciprocals, Laws of Indices & Common Logarithms Computation", "pp. 1-58"),
            (2, "2. Equations of Straight Lines & Reflection/Congruence", "2.1 Gradient, y=mx+c, Parallel/Perpendicular Lines, Symmetry & Triangle Congruence", "pp. 59-112"),
            (3, "3. Rotation, Similarity & Enlargement", "3.1 Centre/Angle of Rotation, Linear/Area/Volume Scale Factors & Enlargement", "pp. 113-162"),
            (4, "4. Pythagoras' Theorem & Trigonometry I", "4.1 Right-Angled Triangles, Sine, Cosine & Tangent of Acute Angles & Angles of Elevation", "pp. 163-204"),
            (5, "5. Area of Triangles, Quadrilaterals & Circles", "5.1 Hero's Formula, Area of Rhombus/Trapezium, Arc Length, Sector & Segment Area", "pp. 205-252"),
            (6, "6. Surface Area & Volume of Solids", "6.1 Prisms, Cylinders, Pyramids, Cones, Frustums & Spheres", "pp. 253-298"),
            (7, "7. Quadratic Expressions/Equations, Inequalities & Linear Motion", "7.1 Factorisation, Quadratic Identities, Linear Inequalities, Speed/Velocity Graphs & Statistics I", "pp. 299-364"),
            (8, "8. Angle Properties of a Circle & Vectors I", "8.1 Chords, Cyclic Quadrilaterals, Column Vectors, Magnitude & Translation", "pp. 365-414"),
        ],
        ("Form 3", "Mathematics"): [
            (1, "1. Quadratic Expressions & Equations II", "1.1 Completing the Square, Quadratic Formula, Nature of Roots & Quadratic Graphs", "pp. 1-42"),
            (2, "2. Approximations, Errors & Trigonometry II", "2.1 Truncation/Rounding Errors, Percentage Error, Unit Circle, Sine Rule & Cosine Rule", "pp. 43-96"),
            (3, "3. Surds & Further Logarithms", "3.1 Simplifying Surds, Rationalising Denominators & Solving Logarithmic Equations", "pp. 97-134"),
            (4, "4. Commercial Arithmetic II", "4.1 Compound Interest, Appreciation, Depreciation, Hire Purchase & Income Tax (PAYE)", "pp. 135-176"),
            (5, "5. Circles: Chords and Tangents", "5.1 Intersecting Chords, Tangent Properties, Direct/Transverse Common Tangents & Contact of Circles", "pp. 177-222"),
            (6, "6. Matrices & Formulae and Variations", "6.1 Order, Addition, Multiplication, Determinant/Inverse of 2x2 Matrices & Direct/Inverse/Joint Variation", "pp. 223-278"),
            (7, "7. Sequences and Series & Vectors II", "7.1 Arithmetic & Geometric Progressions (AP/GP), 3D Coordinates, Ratio Theorem & Collinearity", "pp. 279-342"),
            (8, "8. Binomial Expansions, Probability & Compound Proportions", "8.1 Pascal's Triangle, Tree Diagrams, Independent/Mutually Exclusive Events, Rates of Work & Mixtures", "pp. 343-404"),
        ],
        ("Form 4", "Mathematics"): [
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
        ],
        ("Form 1", "Computer Studies"): [
            (1, "1. Introduction to Computers", "1.1 Definition, Parts, Classification, Historical Generations & Uses of Computers", "pp. 1-28"),
            (2, "2. Computer Systems", "2.1 Functional Organisation (CPU, ALU, CU, Memory), Input, Output & Secondary Storage Devices", "pp. 29-74"),
            (3, "3. Computer Software & Hardware Selection", "3.1 System vs Application Software, Criteria for Selecting Hardware/Software & Computer Care", "pp. 75-108"),
            (4, "4. Operating Systems (OS)", "4.1 Functions & Types of OS, Desktop Environment, File/Folder Management & Disk Management", "pp. 109-148"),
        ],
        ("Form 2", "Computer Studies"): [
            (1, "1. Word Processing", "1.1 Creating, Editing, Formatting Documents, Tables, Mail Merge & Printing", "pp. 1-46"),
            (2, "2. Spreadsheets", "2.1 Worksheet Layout, Cell Referencing, Formulas, Built-In Functions, Charts & Data Sorting", "pp. 47-96"),
            (3, "3. Databases (DBMS)", "3.1 Database Concepts, Table Design, Primary Keys, Forms, Queries & Reports", "pp. 97-142"),
            (4, "4. Desktop Publishing (DTP)", "4.1 Publication Layout, Master Pages, Frames, Typography & Graphic Manipulation", "pp. 143-178"),
            (5, "5. Internet, Email & Data Security", "5.1 Internet Connectivity, Web Browsers, Search Engines, Email, Malware & Data Security Controls", "pp. 179-216"),
        ],
        ("Form 3", "Computer Studies"): [
            (1, "1. Data Representation in a Computer", "1.1 Number Systems (Binary, Octal, Hexadecimal), Conversions, Two's Complement & BCD/ASCII", "pp. 1-44"),
            (2, "2. Data Processing", "2.1 Data Processing Cycle, Modes (Batch, Real-Time, Online), File Organisation & Electronic Files", "pp. 45-78"),
            (3, "3. Elementary Programming Principles", "3.1 Program Development Cycle, Algorithms, Pseudocode, Flowcharts & Control Structures", "pp. 79-128"),
            (4, "4. System Development", "4.1 Problem Recognition, Feasibility Study, System Analysis, Design, Coding, Testing & Implementation", "pp. 129-174"),
        ],
        ("Form 4", "Computer Studies"): [
            (1, "1. Introduction to Networking and Data Communication", "1.1 Data Communication Modes, Transmission Media & Network Topologies", "pp. 1-24"),
            (2, "1. Introduction to Networking and Data Communication", "1.2 Network Devices, Software, OSI Model & Network Security", "pp. 25-48"),
            (3, "2. Application Areas of ICT", "2.1 Financial, Retail, Reservation, Educational, Industrial & Health Systems", "pp. 49-82"),
            (4, "3. Impact of ICT on Society", "3.1 Employment, Automated Production, Health Issues, Environmental & Ethical Effects", "pp. 83-108"),
            (5, "4. Career Opportunities in ICT", "4.1 Roles of System Analyst, Programmer, Network Admin & Further Training Pathways", "pp. 109-130"),
            (6, "5. KCSE Computer Project (451/3)", "5.1 System Analysis, Database Design, Coding, Testing & Documentation", "Project Guide"),
        ],
        ("Form 1", "Home Science"): [
            (1, "1. Introduction to Home Science & Personal Hygiene", "1.1 Importance of Home Science, Care of Skin, Hair, Teeth, Hands/Feet & Cosmetics", "pp. 1-34"),
            (2, "2. Safety in the Home & First Aid", "2.1 Common Home Accidents, Burns, Scalds, Cuts, Fractures, Fainting & First Aid Box", "pp. 35-66"),
            (3, "3. Housing the Family & Care of the Home", "3.1 Types of Houses, Kitchen/Living/Bedroom Plans, Cleaning Equipment & Dirt Removal", "pp. 67-108"),
            (4, "4. Kitchen Equipment & Food Hygiene", "4.1 Choice, Use & Care of Kitchen Utensils, Food Spoilage, Poisoning & Kitchen Sanitation", "pp. 109-144"),
            (5, "5. Methods of Cooking & Textile Fibres", "5.1 Moist/Dry Heat Cooking Methods, Classification of Natural/Man-Made Fibres & Sewing Tools", "pp. 145-196"),
            (6, "6. Stitches", "6.1 Temporary Stitches (Tacking) & Permanent Stitches (Joining, Neatening & Decorative)", "pp. 197-224"),
        ],
        ("Form 2", "Home Science"): [
            (1, "1. Environmental Hygiene & Drainage", "1.1 Refuse Disposal, Open/Concealed Drainage Systems & Sanitation-Related Diseases", "pp. 1-32"),
            (2, "2. Laundry Equipment, Detergents & Processes", "2.1 Washing Machines, Irons, Soap vs Soapless Detergents, Sorting, Mending, Washing & Ironing", "pp. 33-82"),
            (3, "3. Laundering Different Fabrics & Special Treatments", "3.1 Cotton, Wool, Silk, Synthetics, Stain Removal, Disinfecting, Blueing & Starching", "pp. 83-122"),
            (4, "4. Seams, Patterns & Garment Construction", "4.1 Open & Overlaid Seams, Commercial/Drafted Patterns, Disposal of Fullness & Apron Construction", "pp. 123-174"),
            (5, "5. Consumer Awareness & Food Nutrients", "5.1 Sources of Consumer Information, Budgeting, Carbohydrates, Proteins, Fats, Vitamins & Minerals", "pp. 175-224"),
        ],
        ("Form 3", "Home Science"): [
            (1, "1. Meal Planning and Management", "1.1 Balanced Meals, Vulnerable Groups (Children, Elderly, Invalids, Expectant/Lactating Mothers)", "pp. 1-42"),
            (2, "2. Maternal Child Health Care", "2.1 Safe Parenthood, Pregnancy Signs, Antenatal/Postnatal Care, Safe Delivery & Immunisation", "pp. 43-88"),
            (3, "3. Child Immunisation, Breastfeeding & Weaning", "3.1 KEPI Schedule, Advantages of Breastfeeding, Supplementary Feeding & Habit Training", "pp. 89-128"),
            (4, "4. Flour Mixtures and Raising Agents", "4.1 Batters, Doughs, Pastry, Cakes, Yeast Cookery & Mechanical/Chemical/Biological Raising Agents", "pp. 129-172"),
            (5, "5. Clothing Construction Processes", "5.1 Collars, Cuffs, Sleeves, Openings, Fastenings & Hem Management", "pp. 173-218"),
            (6, "6. Principles of Wise Buying & Making a Budget", "6.1 Factors Influencing Consumer Buying, Impulse Buying & Family Budget Preparation", "pp. 219-244"),
        ],
        ("Form 4", "Home Science"): [
            (1, "1. Care of the Sick at Home", "1.1 Reasons for Home-Based Care, Sickroom Layout, Hygiene & Nutrition for the Sick", "pp. 1-22"),
            (2, "2. Ventilation", "2.1 Importance of Ventilation, Natural vs Mechanical Ventilation & Air Pollutants", "pp. 23-40"),
            (3, "3. Fuels in the Home", "3.1 Types of Fuels (Wood, Charcoal, Gas, Electricity, Biogas), Conservation & Safety", "pp. 41-60"),
            (4, "4. Lighting in the Home", "4.1 Sources of Light, Lighting Methods (Direct, Indirect, Semi-Direct) & Care of Fixtures", "pp. 61-78"),
            (5, "5. Soft Furnishings in the Home", "5.1 Choice, Colour Schemes, Arrangement & Construction of Curtains/Cushions", "pp. 79-102"),
            (6, "6. Food Preservation", "6.1 Traditional & Modern Preservation Methods (Drying, Smoking, Canning, Freezing)", "pp. 103-126"),
            (7, "7. Convenience Foods & Rechauffe Cookery", "7.1 Advantages/Disadvantages of Convenience Foods & Creative Use of Leftovers", "pp. 127-148"),
            (8, "8. Clothing Construction Processes", "8.1 Collars, Cuffs, Set-In Sleeves, Interfacings & Final Garment Pressing", "pp. 149-184"),
            (9, "9. Consumer Protection", "9.1 Consumer Rights, Government Bodies (KEBS, CAK) & Non-Governmental Consumer Groups", "pp. 185-204"),
        ],
        ("Form 4", "Biology"): [
            (1, "1. Genetics", "1.1 Variation, Chromosomes, Mendel's Laws, Monohybrid Crosses, Blood Groups, Sex-Linkage & Mutations", "pp. 1-52"),
            (2, "2. Evolution", "2.1 Origin of Life, Fossil/Comparative Anatomy Evidence, Lamarck's & Darwin's Natural Selection", "pp. 53-82"),
            (3, "3. Reception, Response and Coordination", "3.1 Tropisms, Plant Hormones, Nervous System, Brain, Endocrine System, Human Eye & Ear", "pp. 83-138"),
            (4, "4. Support and Movement in Plants and Animals", "4.1 Plant Support Tissues, Exoskeleton, Mammalian Axial/Appendicular Skeleton, Joints & Muscles", "pp. 139-190"),
        ],
        ("Form 4", "Chemistry"): [
            (1, "1. Acids, Bases and Salts", "1.1 Strength of Acids/Bases, pH Scale, Amphoteric Oxides, Complex Ions, Solubility & Water Hardness", "pp. 1-42"),
            (2, "2. Energy Changes in Physical & Chemical Processes", "2.1 Exothermic/Endothermic Reactions, Enthalpy of Solution/Neutralisation/Combustion & Hess's Law", "pp. 43-94"),
            (3, "3. Reaction Rates and Reversible Reactions", "3.1 Factors Affecting Reaction Rates, Collision Theory, Dynamic Equilibrium & Le Chatelier's Principle", "pp. 95-132"),
            (4, "4. Electrochemistry", "4.1 Redox Reactions, Electrochemical Cells, Standard Electrode Potentials, Electrolysis & Faraday's Laws", "pp. 133-176"),
            (5, "5. Metals", "5.1 Extraction, Properties & Uses of Sodium, Aluminium, Iron, Zinc, Lead & Copper", "pp. 177-206"),
            (6, "6. Organic Chemistry II & 7. Radioactivity", "6.1 Alkanols, Alkanoic Acids, Esters, Soaps, Polymers & Alpha/Beta/Gamma Radioactivity", "pp. 207-254"),
        ],
        ("Form 4", "Physics"): [
            (1, "1. Thin Lenses", "1.1 Converging/Diverging Lenses, Ray Diagrams, Lens Formula, Magnification, Optical Instruments & Eye Defects", "pp. 1-32"),
            (2, "2. Uniform Circular Motion", "2.1 Angular Velocity, Centripetal Force, Banked Tracks, Conical Pendulum & Centrifuge", "pp. 33-60"),
            (3, "3. Floating and Sinking", "3.1 Archimedes' Principle, Upthrust, Law of Flotation, Relative Density, Hydrometers & Submarines", "pp. 61-92"),
            (4, "4. Electromagnetic Spectrum & 5. Electromagnetic Induction", "4.1 EM Waves, Faraday's & Lenz's Laws, AC/DC Generators, Mutual Induction & Transformers", "pp. 93-134"),
            (5, "6. Mains Electricity, 7. Cathode Rays & 8. X-Rays", "5.1 Power Transmission, Domestic Wiring, CRO, TV Tube & X-Ray Production/Uses", "pp. 135-184"),
            (6, "9. Photoelectric Effect, 10. Radioactivity & 11. Electronics", "6.1 Work Function, Einstein's Equation, Nuclear Half-Life, Semiconductors, Diodes & Rectification", "pp. 185-238"),
        ],
        ("Form 4", "History & Government"): [
            (1, "1. World Wars", "1.1 Causes, Course & Results of WWI, League of Nations & World War II", "pp. 1-36"),
            (2, "2. International Relations", "2.1 United Nations Organisation (UNO), Commonwealth, Non-Aligned Movement & Cold War", "pp. 37-72"),
            (3, "3. Co-operation in Africa", "3.1 Pan-Africanism, OAU, African Union (AU), EAC, ECOWAS & COMESA", "pp. 73-110"),
            (4, "4. National Philosophies & 5. Post-Independence Kenya", "4.1 African Socialism, Harambee, Nyayoism, Political/Economic Developments & Multi-Party Democracy", "pp. 111-152"),
            (5, "6. Devolved Government & 7. Public Revenue/Expenditure", "5.1 County Assemblies/Executives, National Budget, CRA & Public Expenditure Control", "pp. 153-192"),
            (6, "8. Electoral Process & Governments in Other Parts of the World", "6.1 Comparative Governments: USA, Britain & India", "pp. 193-220"),
        ],
        ("Form 4", "Geography"): [
            (1, "1. Statistical Methods & 2. Land Reclamation", "1.1 Age-Sex Pyramids, Dot/Choropleth Maps, Mwea/Perkerra Irrigation & Netherlands Polders", "pp. 1-36"),
            (2, "3. Fishing & 4. Wildlife and Tourism", "2.1 World Fishing Grounds, East Africa vs Japan Fishing, National Parks & Eco-Tourism", "pp. 37-108"),
            (3, "5. Energy & 6. Industry", "3.1 Renewable/Non-Renewable Energy, HEP Projects, Kenyan Industrialisation, Ruhr & Japan", "pp. 109-156"),
            (4, "7. Transport/Communication, 8. Trade & 9. Population", "4.1 African Transport Corridors, St. Lawrence Seaway, Regional Blocs & Population Dynamics", "pp. 157-206"),
            (5, "10. Settlement & 11. Environmental Management/Conservation", "5.1 Urbanisation (Nairobi, Mombasa, Rotterdam, New York) & Environmental Hazards", "pp. 207-234"),
        ],
        ("Form 4", "CRE"): [
            (1, "1. Introduction to Christian Ethics & 2. Human Sexuality/Marriage", "1.1 Sources of Ethics, Sexuality, Responsible Parenthood, Christian Marriage & Family Challenges", "pp. 1-46"),
            (2, "3. Christian Approaches to Work & 4. Leisure", "2.1 Virtues of Work, Child Labour, Strikes, Professional Ethics, Leisure & Substance Abuse", "pp. 47-96"),
            (3, "5. Wealth, Money & Poverty and 6. Law, Order & Justice", "3.1 Fair Distribution of Wealth, Bribery/Corruption, Citizen Rights & Church-State Relations", "pp. 97-152"),
            (4, "7. Modern Science, Technology & Environment", "4.1 Euthanasia, Blood Transfusion, Organ Transplant, Genetic Engineering & Creation Care", "pp. 153-182"),
        ],
        ("Form 4", "Business Studies"): [
            (1, "1. Source Documents and Books of Original Entry", "1.1 Invoices, Credit/Debit Notes, Journals, Three-Column Cash Book & Petty Cash Book", "pp. 1-48"),
            (2, "2. Financial Statements", "2.1 Trading Account, Profit and Loss Account, Balance Sheet & Financial Ratios", "pp. 49-96"),
            (3, "3. Money and Banking & 4. Public Finance", "3.1 Functions of Money, Commercial/Central Banks, Monetary Policy, Taxation & National Budget", "pp. 97-168"),
            (4, "5. Inflation, 6. International Trade & 7. Economic Planning", "4.1 Controlling Inflation, Terms of Trade, Balance of Payments, Exchange Rates & Vision 2030", "pp. 169-244"),
        ],
        ("Form 4", "Agriculture"): [
            (1, "1. Livestock Production V (Poultry)", "1.1 Egg Structure, Natural/Artificial Incubation, Brooder Management, Rearing Systems & Diseases", "pp. 1-36"),
            (2, "2. Livestock Production VI (Cattle)", "2.1 Calf Rearing, Milk Secretion, Clean Milk Production, Milking Techniques & Marketing", "pp. 37-72"),
            (3, "3. Farm Power and Machinery", "3.1 Four-Stroke/Two-Stroke Engines, Tractor Systems & Tractor/Animal-Drawn Implements", "pp. 73-118"),
            (4, "4. Production Economics, 5. Farm Accounts & 6. Marketing/Agroforestry", "4.1 Diminishing Returns, Farm Budgeting, P&L/Balance Sheet, Co-operatives & Agroforestry", "pp. 119-240"),
        ],
    }


def seed_all_syllabus_entries(conn):
    """
    Self-contained seeder that populates cbe_curriculum_bank in strict numbered
    syllabus order across PP1-Grade 12 (CBC/CBE) and Std 1-Form 4 (8-4-4),
    including Home Science and Computer Studies.
    """
    entries = []

    # 1. Detailed CBC Early Years, Primary, Junior & Senior School Catalogs
    cbc_detailed = {}
    cbc_detailed.update(_get_cbc_early_to_junior_catalog())
    cbc_detailed.update(_get_cbc_senior_catalog())

    for (grade, subj), units in cbc_detailed.items():
        for seq, strand, sub, pgs in units:
            entries.append(_build_entry(
                "CBC / CBE",
                grade,
                subj,
                seq,
                strand,
                sub,
                f"By the end of the lesson, the learner should be able to:\na) explain key concepts under {sub},\nb) demonstrate core competencies through practical activities in {sub}.",
                f"How can we apply knowledge and skills from {sub} in daily life?",
                f"Guided discovery, group discussion, hands-on learner activities, and reflection on {sub}.",
                "Competencies: Critical thinking, Communication & collaboration, Digital literacy | Values: Responsibility, Integrity | PCIs: Life skills & citizenship",
                f"KICD-approved {grade} {subj} Learner's Book, charts, digital devices, realia",
                f"KLB {grade} {subj} Learner's Book",
                f"Oxford {grade} {subj} Learner's Book",
                f"Longhorn {grade} {subj} Learner's Book",
                pgs,
                "Observation checklist, oral questioning, portfolio, written tasks",
            ))

    # 2. Detailed 8-4-4 Secondary Catalog
    for (grade, subj), units in _get_844_detailed_catalog().items():
        bk_num = grade.split()[-1]
        for seq, topic, sub, pgs in units:
            entries.append(_build_entry(
                "8-4-4",
                grade,
                subj,
                seq,
                topic,
                sub,
                f"By the end of the lesson, the learner should be able to:\na) explain key concepts under {sub},\nb) apply principles of {sub} to solve KCSE-level questions.",
                f"How are key principles of {sub} applied in practical and examination contexts?",
                f"Exposition, class discussion, worked examples, and structured practice on {sub}.",
                "",
                f"KLB Secondary {subj} Bk {bk_num}, charts, past KCSE papers, reference notes",
                f"KLB Secondary {subj} Bk {bk_num}",
                f"Longhorn Secondary {subj} Bk {bk_num}",
                f"Oxford Secondary {subj} Bk {bk_num}",
                pgs,
                "Oral questions, structured essay/calculation tasks, CAT",
            ))

    existing_keys = {(e[0], e[1], e[2]) for e in entries}

    # 3. Backfill Remaining CBC Grades & Subjects in Numbered Sequence
    for grade, subjects in CBC_LEVEL_SUBJECT_MAP.items():
        for subj in subjects:
            if ("CBC / CBE", grade, subj) in existing_keys:
                continue
            for seq, strand, sub, pgs in [
                (1, f"1.0 Foundations & Core Concepts in {subj}", f"1.1 Introductory Principles & Inquiry in {subj}", "pp. 1-42"),
                (2, f"2.0 Developing Skills & Practice in {subj}", f"2.1 Guided Application & Collaborative Tasks in {subj}", "pp. 43-88"),
                (3, f"3.0 Applied Mastery & Analysis in {subj}", f"3.1 Extended Problem Solving & Real-Life Contexts in {subj}", "pp. 89-136"),
                (4, f"4.0 Synthesis, Projects & Assessment in {subj}", f"4.1 Portfolio Consolidation & Summative Review in {subj}", "pp. 137-180"),
            ]:
                entries.append(_build_entry(
                    "CBC / CBE",
                    grade,
                    subj,
                    seq,
                    strand,
                    sub,
                    f"By the end of the lesson, the learner should be able to:\na) explain key concepts in {sub},\nb) demonstrate core competencies through practical activities in {sub}.",
                    f"How can we apply knowledge and skills from {sub} in daily life?",
                    f"Guided discovery, group discussion, hands-on learner activities, and reflection on {sub}.",
                    "Competencies: Critical thinking, Communication & collaboration, Digital literacy | Values: Responsibility, Integrity | PCIs: Life skills & citizenship",
                    f"KICD-approved {grade} {subj} Learner's Book, charts, digital devices, realia",
                    f"KLB {grade} {subj} Learner's Book",
                    f"Oxford {grade} {subj} Learner's Book",
                    "",
                    pgs,
                    "Observation checklist, oral questioning, portfolio, written tasks",
                ))

    # 4. Backfill 8-4-4 Primary (Standard 1-8) & Remaining Secondary Subjects
    for grade in [f"Standard {i}" for i in range(1, 9)]:
        for subj in EIGHT_FOUR_FOUR_PRIMARY_SUBJECTS:
            if ("8-4-4", grade, subj) in existing_keys:
                continue
            for seq, topic, sub, pgs in [
                (1, f"1. Core Foundations in {subj}", f"1.1 Fundamental Concepts & Skills in {subj}", "pp. 1-45"),
                (2, f"2. Intermediate Applications in {subj}", f"2.1 Structured Practice & Problem Solving in {subj}", "pp. 46-95"),
                (3, f"3. Applied Mastery in {subj}", f"3.1 Real-Life Applications & Topical Drills in {subj}", "pp. 96-135"),
                (4, f"4. Consolidation & KCPE Revision in {subj}", f"4.1 Topical Review & Assessment Drills in {subj}", "pp. 136-175"),
            ]:
                entries.append(_build_entry(
                    "8-4-4",
                    grade,
                    subj,
                    seq,
                    topic,
                    sub,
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
        bk_num = grade.split()[-1]
        for subj in EIGHT_FOUR_FOUR_SECONDARY_SUBJECTS:
            if ("8-4-4", grade, subj) in existing_keys:
                continue
            for seq, topic, sub, pgs in [
                (1, f"1. Introductory Topics in {grade} {subj}", f"1.1 Core Concepts, Principles & Theory in {subj}", "pp. 1-55"),
                (2, f"2. Intermediate Topics in {grade} {subj}", f"2.1 Applications, Practicals & Analytical Skills in {subj}", "pp. 56-115"),
                (3, f"3. Advanced Topics in {grade} {subj}", f"3.1 Synthesis & In-Depth Analysis in {subj}", "pp. 116-165"),
                (4, f"4. Topical Consolidation & KCSE Readiness in {subj}", f"4.1 Past Paper Drills & Marking Scheme Review in {subj}", "pp. 166-210"),
            ]:
                entries.append(_build_entry(
                    "8-4-4",
                    grade,
                    subj,
                    seq,
                    topic,
                    sub,
                    f"By the end of the lesson, the learner should be able to:\na) explain key concepts under {sub},\nb) apply principles of {sub} to answer KCSE-level questions.",
                    f"How are concepts of {sub} tested and applied in real contexts?",
                    f"Exposition, class discussion, worked examples, and structured practice on {sub}.",
                    "",
                    f"KLB Secondary {subj} Bk {bk_num}, charts, past KCSE papers",
                    f"KLB Secondary {subj} Bk {bk_num}",
                    f"Longhorn Secondary {subj} Bk {bk_num}",
                    "",
                    pgs,
                    "Oral questions, structured essay/calculation tasks, CAT",
                ))

    with conn.cursor() as cur:
        cur.execute("ALTER TABLE cbe_curriculum_bank ADD COLUMN IF NOT EXISTS seq_order INT DEFAULT 1;")
        cur.execute("ALTER TABLE cbe_curriculum_bank ADD COLUMN IF NOT EXISTS reference_pages TEXT DEFAULT '';")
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
