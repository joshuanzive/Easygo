# Tuple format:
# (curriculum, grade_level, subject, term, seq_order, topic, sub_topic, lessons_needed, page_ref)

SEED_PART_1_EARLY_YEARS = [
    # =========================================================================
    # PP1 | PRE-PRIMARY 1 (CBC / CBE)
    # =========================================================================

    # --- PP1 Language Activities (5 lessons/wk) ---
    ("CBC", "PP1", "Language Activities", "Term 1", 1, "1. Listening and Speaking", "Greetings, Polite Expressions, Self-Introduction & Responding to Simple Instructions", 15, "pp. 1–18"),
    ("CBC", "PP1", "Language Activities", "Term 1", 2, "2. Pre-Reading Skills", "Picture Reading, Visual Discrimination, Left-to-Right Eye Movement & Phonics Sounds (a–h)", 15, "pp. 19–36"),
    ("CBC", "PP1", "Language Activities", "Term 1", 3, "3. Pre-Writing Skills", "Scribbling, Colouring Within Borders, Tracing Lines/Patterns & Proper Pencil Grip", 15, "pp. 37–54"),

    ("CBC", "PP1", "Language Activities", "Term 2", 1, "1. Listening and Speaking", "Naming Family Members, Domestic Animals, Classroom Objects & Singing Action Songs", 15, "pp. 55–72"),
    ("CBC", "PP1", "Language Activities", "Term 2", 2, "2. Reading Readiness", "Phonics Letter Sounds (i–q), Matching Letters to Pictures & Rhyming Words", 15, "pp. 73–90"),
    ("CBC", "PP1", "Language Activities", "Term 2", 3, "3. Writing Readiness", "Tracing Curves, Circles & Lowercase Letters (a–m) on Sand and Paper", 15, "pp. 91–108"),

    ("CBC", "PP1", "Language Activities", "Term 3", 1, "1. Listening and Speaking", "Storytelling, Retelling Short Events, Riddles & Expressing Needs Clearly", 12, "pp. 109–124"),
    ("CBC", "PP1", "Language Activities", "Term 3", 2, "2. Reading Readiness", "Phonics Letter Sounds (r–z), Blending Two-Letter Sounds & Picture Book Handling", 12, "pp. 125–140"),
    ("CBC", "PP1", "Language Activities", "Term 3", 3, "3. Writing Readiness", "Tracing & Copying Lowercase Letters (n–z) and Writing Own First Name", 11, "pp. 141–156"),

    # --- PP1 Mathematical Activities (5 lessons/wk) ---
    ("CBC", "PP1", "Mathematical Activities", "Term 1", 1, "1. Pre-Number Activities", "Sorting & Grouping Objects by Colour, Size, Shape & Texture", 15, "pp. 1–18"),
    ("CBC", "PP1", "Mathematical Activities", "Term 1", 2, "1. Pre-Number Activities", "Matching & Pairing Equal Sets, Ordering Objects (Big/Small, Tall/Short) & Simple Patterns", 15, "pp. 19–36"),
    ("CBC", "PP1", "Mathematical Activities", "Term 1", 3, "2. Numbers (1–5)", "Rote Counting 1–5, Counting Concrete Objects 1–5 & Tracing Number Symbols 1–5", 15, "pp. 37–54"),

    ("CBC", "PP1", "Mathematical Activities", "Term 2", 1, "2. Numbers (6–10)", "Counting Concrete Objects 6–10, Number Value & Tracing Number Symbols 6–10", 18, "pp. 55–76"),
    ("CBC", "PP1", "Mathematical Activities", "Term 2", 2, "3. Measurement", "Comparing Heavy vs Light, Long vs Short & Full vs Empty Using Safe Containers", 15, "pp. 77–94"),
    ("CBC", "PP1", "Mathematical Activities", "Term 2", 3, "4. Geometry", "Identifying Basic Shapes (Circle, Triangle, Square, Rectangle) in the Environment", 12, "pp. 95–110"),

    ("CBC", "PP1", "Mathematical Activities", "Term 3", 1, "2. Numbers (1–10 Consolidation)", "Sequencing Numbers 1–10, Putting Together (Add 1) & Taking Away (Take 1) Practically", 15, "pp. 111–128"),
    ("CBC", "Grade PP1", "Mathematical Activities", "Term 3", 2, "3. Measurement: Time & Money", "Daily Routines (Morning, Afternoon, Night) & Identifying Kenyan Coins Through Play", 10, "pp. 129–142"),
    ("CBC", "PP1", "Mathematical Activities", "Term 3", 3, "4. Geometry & Spatial Awareness", "Positions (In, Out, On, Under, Top, Bottom) & Shape Collage Activities", 10, "pp. 143–156"),

    # --- PP1 Environmental, Hygiene & Home Science Activities (4 lessons/wk) ---
    ("CBC", "PP1", "Environmental & Hygiene Activities", "Term 1", 1, "1. Myself & Personal Hygiene", "Parts of the Body, Handwashing Steps, Toothbrushing & Toilet Etiquette", 12, "pp. 1–16"),
    ("CBC", "PP1", "Environmental & Hygiene Activities", "Term 1", 2, "2. Home Science: Care of Personal Items & Clothes", "Identifying Personal Items (Handkerchief, Comb, Shoes), Folding Clothes & Tidying Up", 12, "pp. 17–32"),
    ("CBC", "PP1", "Environmental & Hygiene Activities", "Term 1", 3, "3. My Family & Home Environment", "Family Members, Rooms in a House, Safe Kitchen Practices & Avoiding Sharp/Hot Objects", 12, "pp. 33–48"),

    ("CBC", "PP1", "Environmental & Hygiene Activities", "Term 2", 1, "4. Home Science: Healthy Foods & Table Manners", "Identifying Fruits, Vegetables & Healthy Snacks; Washing Fruits & Eating Etiquette", 12, "pp. 49–64"),
    ("CBC", "PP1", "Environmental & Hygiene Activities", "Term 2", 2, "5. Plants & Animals Around Us", "Common Plants, Domestic Animals, Animal Sounds & Caring for Pets/Plants", 12, "pp. 65–80"),
    ("CBC", "PP1", "Environmental & Hygiene Activities", "Term 2", 3, "6. Water & Weather", "Sources of Water, Safe Drinking Water, Sunny/Rainy/Windy Weather & Dressing Appropriately", 12, "pp. 81–96"),

    ("CBC", "PP1", "Environmental & Hygiene Activities", "Term 3", 1, "7. Safety & Clean Environment", "Classroom & Playground Safety, Road Crossing Rules & Putting Litter in Dustbins", 14, "pp. 97–114"),
    ("CBC", "PP1", "Environmental & Hygiene Activities", "Term 3", 2, "8. Digital Literacy & Computer Play", "Identifying Digital Devices (Phone, Tablet, Computer, TV), Screen Safety & Simple Interactive Games", 14, "pp. 115–132"),

    # --- PP1 Creative & Psychomotor Activities (4 lessons/wk) ---
    ("CBC", "PP1", "Creative Activities", "Term 1", 1, "1. Picture Making & Modelling", "Free Drawing, Finger Painting, Paper Tearing/Pasting & Clay/Plasticine Modelling", 18, "pp. 1–22"),
    ("CBC", "PP1", "Creative Activities", "Term 1", 2, "2. Gross & Fine Motor Skills", "Walking on a Line, Jumping, Throwing/Catching Soft Balls & Threading Beads", 18, "pp. 23–44"),
    ("CBC", "PP1", "Creative Activities", "Term 2", 1, "3. Music, Rhythm & Movement", "Singing Kenyan Lullabies/Folk Songs, Clapping Rhythms & Playing Simple Percussion Shakers", 18, "pp. 45–66"),
    ("CBC", "PP1", "Creative Activities", "Term 2", 2, "4. Paper Craft & Weaving", "Paper Folding, Leaf Printing, Sand Play & Simple Paper Weaving", 18, "pp. 67–88"),
    ("CBC", "PP1", "Creative Activities", "Term 3", 1, "5. Dramatic Play & Outdoor Games", "Role-Playing Family/Market Scenes, Balancing Games & End-of-Year Showcase", 28, "pp. 89–118"),

    # =========================================================================
    # PP2 | PRE-PRIMARY 2 (CBC / CBE)
    # =========================================================================

    # --- PP2 Language Activities (5 lessons/wk) ---
    ("CBC", "PP2", "Language Activities", "Term 1", 1, "1. Listening and Speaking", "Conversational Skills, Following Two-Step Instructions, News Telling & Tongue Twisters", 15, "pp. 1–20"),
    ("CBC", "PP2", "Language Activities", "Term 1", 2, "2. Reading Skills", "Review of Phonics Sounds (a–z), Three-Letter CVC Words & Sight Words", 15, "pp. 21–40"),
    ("CBC", "PP2", "Language Activities", "Term 1", 3, "3. Writing Skills", "Writing Uppercase & Lowercase Letters Correctly on Lined Paper", 15, "pp. 41–60"),

    ("CBC", "PP2", "Language Activities", "Term 2", 1, "1. Listening and Speaking", "Describing Pictures, Asking & Answering 'Wh-' Questions & Reciting Poems", 15, "pp. 61–80"),
    ("CBC", "PP2", "Language Activities", "Term 2", 2, "2. Reading Skills", "Reading Short Simple Sentences, Consonant Blends & Picture Story Comprehension", 15, "pp. 81–100"),
    ("CBC", "PP2", "Language Activities", "Term 2", 3, "3. Writing Skills", "Copying Simple Words, Spacing Between Words & Writing Full Name", 15, "pp. 101–120"),

    ("CBC", "PP2", "Language Activities", "Term 3", 1, "1. Listening, Reading & Writing Consolidation", "Reading Short Paragraphs, Dictation of Three-Letter Words & Writing Two-Word Phrases", 20, "pp. 121–146"),
    ("CBC", "PP2", "Language Activities", "Term 3", 2, "2. Grade 1 Transition Readiness", "Oral Storytelling, Vocabulary Games & Pre-Primary Portfolio Review", 15, "pp. 147–164"),

    # --- PP2 Mathematical Activities (5 lessons/wk) ---
    ("CBC", "PP2", "Mathematical Activities", "Term 1", 1, "1. Classification & Patterns", "Sorting by Multiple Attributes, Number & Shape Patterns and One-to-One Correspondence", 15, "pp. 1–20"),
    ("CBC", "PP2", "Mathematical Activities", "Term 1", 2, "2. Numbers (1–20)", "Counting 1–20, Number Recognition, Ordering Numbers & Writing Symbols 1–20", 15, "pp. 21–42"),
    ("CBC", "PP2", "Mathematical Activities", "Term 1", 3, "3. Addition (Sum up to 10)", "Putting Together Concrete Objects & Simple Horizontal Addition up to 10", 15, "pp. 43–62"),

    ("CBC", "PP2", "Mathematical Activities", "Term 2", 1, "4. Subtraction (Within 10)", "Taking Away Concrete Objects & Simple Horizontal Subtraction Within 10", 15, "pp. 63–82"),
    ("CBC", "PP2", "Mathematical Activities", "Term 2", 2, "5. Numbers (21–50)", "Rote Counting up to 50, Counting in Tens (10, 20, 30, 40, 50) & Missing Numbers", 15, "pp. 83–102"),
    ("CBC", "PP2", "Mathematical Activities", "Term 2", 3, "6. Measurement", "Measuring Length Using Non-Standard Units (Handspans, Sticks), Mass & Capacity", 15, "pp. 103–122"),

    ("CBC", "PP2", "Mathematical Activities", "Term 3", 1, "7. Time & Kenyan Currency", "Days of the Week, Months of the Year & Identifying Kenyan Coins (KSh 1, 5, 10, 20)", 18, "pp. 123–144"),
    ("CBC", "PP2", "Mathematical Activities", "Term 3", 2, "8. Geometry & Grade 1 Readiness", "2D Shapes, 3D Objects (Ball, Box, Tin) & Number Operations Review", 17, "pp. 145–166"),

    # --- PP2 Environmental, Hygiene & Home Science Activities (4 lessons/wk) ---
    ("CBC", "PP2", "Environmental & Hygiene Activities", "Term 1", 1, "1. Personal & Oral Hygiene", "Caring for Eyes, Ears, Nose, Teeth & Nails; Cleanliness Habits at Home and School", 12, "pp. 1–18"),
    ("CBC", "PP2", "Environmental & Hygiene Activities", "Term 1", 2, "2. Home Science: Food Hygiene & Utensils", "Identifying Kitchen Utensils, Washing Hands Before Meals & Covering Food From Flies", 12, "pp. 19–36"),
    ("CBC", "PP2", "Environmental & Hygiene Activities", "Term 1", 3, "3. Home Science: Care of Clothes & Shelter", "Matching Clothes to Weather, Keeping Shoes Clean & Sweeping/Dusting Living Spaces", 12, "pp. 37–54"),

    ("CBC", "PP2", "Environmental & Hygiene Activities", "Term 2", 1, "4. Our Neighbourhood & Community Helpers", "Teachers, Doctors, Police, Farmers, Shopkeepers & Means of Transport", 12, "pp. 55–72"),
    ("CBC", "PP2", "Environmental & Hygiene Activities", "Term 2", 2, "5. Plants, Animals & Water Conservation", "Parts of a Plant, Wild vs Domestic Animals, Uses of Water & Turning Off Taps", 12, "pp. 73–90"),
    ("CBC", "PP2", "Environmental & Hygiene Activities", "Term 2", 3, "6. Digital Literacy & Basic Computer Parts", "Identifying Monitor, Keyboard, Mouse, System Unit & Tablet; Turning Devices On/Off Safely", 12, "pp. 91–108"),

    ("CBC", "PP2", "Environmental & Hygiene Activities", "Term 3", 1, "7. First Aid Basics & Child Safety", "Reporting Injuries, Stranger Danger, Fire/Electrical Safety & Safe Play", 14, "pp. 109–126"),
    ("CBC", "PP2", "Environmental & Hygiene Activities", "Term 3", 2, "8. Digital Drawing & Educational Games", "Using Mouse/Touchscreen to Draw Shapes, Colour Pictures & Match Letters/Numbers", 14, "pp. 127–144"),

    # --- PP2 Creative & Psychomotor Activities (4 lessons/wk) ---
    ("CBC", "PP2", "Creative Activities", "Term 1", 1, "1. Drawing, Painting & Collage", "Drawing Family/Animals, Brush Painting, Mosaic & Nature Collage", 18, "pp. 1–24"),
    ("CBC", "PP2", "Creative Activities", "Term 1", 2, "2. Athletics & Coordination", "Running, Hopping, Skipping Rope, Balancing & Ball Games", 18, "pp. 25–48"),
    ("CBC", "PP2", "Creative Activities", "Term 2", 1, "3. Music, Dance & Kenyan Cultural Songs", "National Anthem First Stanza, Singing Games, Traditional Dances & Rhythm Instruments", 18, "pp. 49–72"),
    ("CBC", "PP2", "Creative Activities", "Term 2", 2, "4. Modelling, Construction & Weaving", "Clay Pinch Pots, Box Construction & Two-Colour Paper/Fibre Weaving", 18, "pp. 73–96"),
    ("CBC", "PP2", "Creative Activities", "Term 3", 1, "5. Creative Exhibition & Graduation Showcase", "Art Portfolio Assembly, Musical Performance & Psychomotor Assessment", 28, "pp. 97–124"),

    # =========================================================================
    # LOWER PRIMARY | GRADES 1 - 3 (CBC / CBE)
    # =========================================================================

    # --- Grade 1 Mathematics (5 lessons/wk) ---
    ("CBC", "Grade 1", "Mathematics", "Term 1", 1, "1. Numbers: Pre-Number & Whole Numbers (1–50)", "Sorting, Matching, Ordering, Counting 1–50, Place Value (Ones & Tens) & Reading/Writing Numbers", 22, "pp. 1–32"),
    ("CBC", "Grade 1", "Mathematics", "Term 1", 2, "1. Numbers: Addition (Sum up to 50)", "Adding Single-Digit & Two-Digit Numbers Without Regrouping & Number Line Addition", 23, "pp. 33–64"),
    ("CBC", "Grade 1", "Mathematics", "Term 2", 1, "1. Numbers: Whole Numbers (51–100) & Subtraction", "Counting to 100, Counting in 2s/5s/10s, Subtraction Within 50 & Missing Numbers", 25, "pp. 65–100"),
    ("CBC", "Grade 1", "Mathematics", "Term 2", 2, "2. Measurement: Length, Mass & Capacity", "Comparing & Measuring Length, Mass and Capacity Using Arbitrary/Non-Standard Units", 20, "pp. 101–128"),
    ("CBC", "Grade 1", "Mathematics", "Term 3", 1, "2. Measurement: Time & Money", "Days of the Week, Months, Kenyan Coins & Notes (up to KSh 100) and Shopping Role-Play", 18, "pp. 129–152"),
    ("CBC", "Grade 1", "Mathematics", "Term 3", 2, "3. Geometry: Lines & Shapes", "Straight & Curved Lines, Rectangles, Squares, Triangles, Circles & Pattern Making", 17, "pp. 153–176"),

    # --- Grade 1 English Activities (5 lessons/wk) ---
    ("CBC", "Grade 1", "English Activities", "Term 1", 1, "1. Welcome and Greetings & School", "Listening, Speaking, Phonics Blends, Vocabulary & Simple Sentences on School", 22, "pp. 1–32"),
    ("CBC", "Grade 1", "English Activities", "Term 1", 2, "2. Family & Home", "Pronouns (I, You, He, She), Singular/Plural Nouns, Reading Short Stories & Guided Writing", 23, "pp. 33–64"),
    ("CBC", "Grade 1", "English Activities", "Term 2", 1, "3. Time, Weather & Environment", "Present Continuous Tense (-ing), Describing Weather, Comprehension & Sentence Writing", 23, "pp. 65–96"),
    ("CBC", "Grade 1", "English Activities", "Term 2", 2, "4. Hygiene, Nutrition & Safety", "Imperatives (Commands), Adjectives of Size/Colour, Reading Passages & Punctuation", 22, "pp. 97–128"),
    ("CBC", "Grade 1", "English Activities", "Term 3", 1, "5. Transport, Shopping & Technology", "Prepositions (in, on, under, near), Simple Past Tense, Reading Fluency & Short Compositions", 35, "pp. 129–172"),

    # --- Grade 1 Environmental, Home Science & Digital Activities (4 lessons/wk) ---
    ("CBC", "Grade 1", "Environmental & Hygiene Activities", "Term 1", 1, "1. Home Science: Personal Hygiene & Healthy Habits", "Handwashing, Bathing, Care of Teeth/Hair, Healthy vs Unhealthy Foods & Table Etiquette", 18, "pp. 1–26"),
    ("CBC", "Grade 1", "Environmental & Hygiene Activities", "Term 1", 2, "2. Weather, Water & Soil", "Recording Daily Weather, Sources/Uses of Water & Exploring Clay, Loam and Sand Soils", 18, "pp. 27–52"),
    ("CBC", "Grade 1", "Environmental & Hygiene Activities", "Term 2", 1, "3. Home Science: Cleaning Home & Kitchen Safety", "Cleaning Utensils, Sweeping/Mopping, Safe Storage of Medicines/Chemicals & Fire Safety", 18, "pp. 53–78"),
    ("CBC", "Grade 1", "Environmental & Hygiene Activities", "Term 2", 2, "4. Plants & Animals in Our Environment", "Parts of Plants, Caring for Plants, Domestic Animals & Animal Products", 18, "pp. 79–104"),
    ("CBC", "Grade 1", "Environmental & Hygiene Activities", "Term 3", 1, "5. Digital Literacy & Basic Computer Operations", "Parts of a Computer/Tablet, Proper Posture, Switching On/Off, Mouse Click/Drag & Typing Letters", 28, "pp. 105–140"),

    # --- Grade 2 Mathematics (5 lessons/wk) ---
    ("CBC", "Grade 2", "Mathematics", "Term 1", 1, "1. Numbers: Whole Numbers (1–500) & Place Value", "Counting up to 500, Place Value (Ones, Tens, Hundreds), Number Patterns & Fractions (1/2, 1/4)", 22, "pp. 1–34"),
    ("CBC", "Grade 2", "Mathematics", "Term 1", 2, "1. Numbers: Addition (Sum up to 500)", "Adding 2-Digit & 3-Digit Numbers With and Without Regrouping & Word Problems", 23, "pp. 35–68"),
    ("CBC", "Grade 2", "Mathematics", "Term 2", 1, "1. Numbers: Subtraction, Multiplication & Division", "Subtraction Within 500, Multiplication as Repeated Addition (up to 5x5) & Sharing Equally", 25, "pp. 69–106"),
    ("CBC", "Grade 2", "Mathematics", "Term 2", 2, "2. Measurement: Length (Metres), Mass (kg) & Capacity (Litres)", "Measuring Length in Metres, Mass in Kilograms & Capacity in Litres", 20, "pp. 107–136"),
    ("CBC", "Grade 2", "Mathematics", "Term 3", 1, "2. Measurement: Time & Money (up to KSh 500)", "Reading Clock Face (Hour & Half-Hour), Kenyan Notes/Coins & Calculating Change", 18, "pp. 137–162"),
    ("CBC", "Grade 2", "Mathematics", "Term 3", 2, "3. Geometry: Lines, Shapes & Patterns", "Straight/Curved Lines, Ovals, Rectangles, Squares, Triangles & Geometric Patterns", 17, "pp. 163–188"),

    # --- Grade 2 Environmental, Home Science & Digital Activities (4 lessons/wk) ---
    ("CBC", "Grade 2", "Environmental & Hygiene Activities", "Term 1", 1, "1. Home Science: Food Groups & Kitchen Hygiene", "Energy-Giving, Body-Building & Protective Foods; Washing & Storing Kitchen Utensils", 18, "pp. 1–28"),
    ("CBC", "Grade 2", "Environmental & Hygiene Activities", "Term 1", 2, "2. Weather, Air & Water Purification", "Weather Instruments, Importance of Clean Air & Boiling/Filtering Water for Drinking", 18, "pp. 29–56"),
    ("CBC", "Grade 2", "Environmental & Hygiene Activities", "Term 2", 1, "3. Home Science: Care of Clothes & First Aid", "Sorting & Washing Handkerchiefs/Socks, Making a Bed & First Aid for Minor Cuts/Burns", 18, "pp. 57–84"),
    ("CBC", "Grade 2", "Environmental & Hygiene Activities", "Term 2", 2, "4. Soil, Plants & Conservation", "Uses of Soil, Planting Seeds, Weeding, Watering & Conserving Trees", 18, "pp. 85–112"),
    ("CBC", "Grade 2", "Environmental & Hygiene Activities", "Term 3", 1, "5. Digital Literacy: Keyboarding & Paint/Drawing Tools", "Using Keyboard Keys (Spacebar, Enter, Backspace, Shift), Digital Drawing & Online Safety Rules", 28, "pp. 113–148"),

    # --- Grade 3 Mathematics (5 lessons/wk) ---
    ("CBC", "Grade 3", "Mathematics", "Term 1", 1, "1. Numbers: Whole Numbers (1–1,000) & Fractions", "Place Value up to Thousands, Ordering Numbers, Fractions (1/2, 1/4, 1/8, 1/3, 1/5) & Comparing Fractions", 22, "pp. 1–36"),
    ("CBC", "Grade 3", "Mathematics", "Term 1", 2, "1. Numbers: Addition & Subtraction (Within 1,000)", "Addition & Subtraction of 3-Digit Numbers With Regrouping & Multi-Step Word Problems", 23, "pp. 37–72"),
    ("CBC", "Grade 3", "Mathematics", "Term 2", 1, "1. Numbers: Multiplication & Division", "Multiplication Tables up to 10x10, Division by Single-Digit Numbers & Relationship Between x and ÷", 25, "pp. 73–110"),
    ("CBC", "Grade 3", "Mathematics", "Term 2", 2, "2. Measurement: Length, Mass & Capacity", "Converting Metres/Centimetres, Adding/Subtracting Mass (kg) & Capacity (Litres)", 20, "pp. 111–142"),
    ("CBC", "Grade 3", "Mathematics", "Term 3", 1, "2. Measurement: Time & Money (up to KSh 1,000)", "Reading Time to Quarter-Hour & 5 Minutes, Kenyan Currency Notes/Coins & Shopping Bills", 18, "pp. 143–170"),
    ("CBC", "Grade 3", "Mathematics", "Term 3", 2, "3. Geometry: Position, Direction & Shapes", "Clockwise/Anti-Clockwise Turns, Combined Shapes & Grade 3 Summative Assessment", 17, "pp. 171–198"),

    # --- Grade 3 Environmental, Home Science & Digital Activities (4 lessons/wk) ---
    ("CBC", "Grade 3", "Environmental & Hygiene Activities", "Term 1", 1, "1. Home Science: Balanced Diet & Food Preservation", "Planning a Balanced Meal, Healthy Eating Habits & Simple Food Preservation (Drying, Refrigeration)", 18, "pp. 1–28"),
    ("CBC", "Grade 3", "Environmental & Hygiene Activities", "Term 1", 2, "2. Soil Types, Water & Waste Management", "Properties of Sand, Clay & Loam; Water Harvesting & Reducing/Reusing/Recycling Waste", 18, "pp. 29–56"),
    ("CBC", "Grade 3", "Environmental & Hygiene Activities", "Term 2", 1, "3. Home Science: Laundry, Needlework & Home Care", "Washing & Ironing Clothes Safely, Simple Running Stitch & Cleaning Floors/Furniture", 18, "pp. 57–84"),
    ("CBC", "Grade 3", "Environmental & Hygiene Activities", "Term 2", 2, "4. Energy, Light, Heat & Sound", "Sources of Light/Heat/Sound, Saving Electricity & Protecting Ears/Eyes", 18, "pp. 85–112"),
    ("CBC", "Grade 3", "Environmental & Hygiene Activities", "Term 3", 1, "5. Digital Literacy: Word Processing & Educational Apps", "Creating & Saving Simple Text Documents, Formatting Text, Basic Coding Blocks (ScratchJr) & Cyber Safety", 28, "pp. 113–150"),
]
# Tuple format:
# (curriculum, grade_level, subject, term, seq_order, topic, sub_topic, lessons_needed, page_ref)

SEED_PART_2_UPPER_PRIMARY = [
    # =========================================================================
    # GRADE 4 | UPPER PRIMARY (CBC / CBE)
    # =========================================================================

    # --- Grade 4 Mathematics (5 lessons/wk) ---
    ("CBC", "Grade 4", "Mathematics", "Term 1", 1, "1. Numbers: Whole Numbers & Place Value", "Place Value up to Tens of Thousands, Rounding Off to Nearest 10/100, Roman Numerals (I–X) & Factors/Multiples", 22, "pp. 1–36"),
    ("CBC", "Grade 4", "Mathematics", "Term 1", 2, "1. Numbers: Addition, Subtraction, Multiplication & Division", "Operations up to 10,000, Multiplying 2-Digit Numbers & Long Division With/Without Remainders", 23, "pp. 37–74"),
    ("CBC", "Grade 4", "Mathematics", "Term 2", 1, "1. Numbers: Fractions & Decimals", "Proper, Improper & Mixed Fractions, Equivalent Fractions, Tenths & Hundredths", 22, "pp. 75–112"),
    ("CBC", "Grade 4", "Mathematics", "Term 2", 2, "2. Measurement: Length, Mass, Capacity & Area", "Centimetres/Metres/Kilometres, Perimeter of Rectangles/Squares, Area by Counting Unit Squares & Litres/Millilitres", 23, "pp. 113–152"),
    ("CBC", "Grade 4", "Mathematics", "Term 3", 1, "2. Measurement: Time & Money", "Reading Clock to the Minute, Seconds/Minutes/Hours, Duration & Kenyan Currency Conversions/Shopping Bills", 18, "pp. 153–180"),
    ("CBC", "Grade 4", "Mathematics", "Term 3", 2, "3. Geometry, Algebra & Data Handling", "Angles (Right, Acute, Obtuse), 2D/3D Shapes, Simple Equations With Letters & Tally/Bar Graphs", 17, "pp. 181–210"),

    # --- Grade 4 Science & Technology / Computer (4 lessons/wk) ---
    ("CBC", "Grade 4", "Science & Technology", "Term 1", 1, "1. Living Things: Plants & Animals", "Characteristics of Living Things, Flowering vs Non-Flowering Plants, Vertebrates & Invertebrates", 18, "pp. 1–30"),
    ("CBC", "Grade 4", "Science & Technology", "Term 1", 2, "2. Human Body Systems", "Digestive System Parts & Functions, Healthy Teeth & Care of the Digestive System", 18, "pp. 31–60"),
    ("CBC", "Grade 4", "Science & Technology", "Term 2", 1, "3. Computer & Digital Devices", "Functions of Computer Hardware (Input, Processing, Output, Storage), Booting & File/Folder Management", 18, "pp. 61–92"),
    ("CBC", "Grade 4", "Science & Technology", "Term 2", 2, "4. Word Processing & Visual Coding", "Creating, Formatting & Saving Documents in Word Processor; Introduction to Visual Coding (Scratch)", 18, "pp. 93–124"),
    ("CBC", "Grade 4", "Science & Technology", "Term 3", 1, "5. Matter, Force, Energy & Earth/Space", "States of Matter, Floating & Sinking, Light/Heat/Sound Energy, Shadows & Phases of the Moon", 28, "pp. 125–166"),

    # --- Grade 4 Home Science (3 lessons/wk) ---
    ("CBC", "Grade 4", "Home Science", "Term 1", 1, "1. Healthy Living & Personal Grooming", "Adolescent Pre-Teen Hygiene, Care of Skin/Hair/Nails, Posture & Care of Personal Items", 14, "pp. 1–24"),
    ("CBC", "Grade 4", "Home Science", "Term 1", 2, "2. Home Care & Cleaning Materials", "Cleaning Equipment & Materials, Sweeping, Dusting, Mopping & Care of Shoes", 13, "pp. 25–48"),
    ("CBC", "Grade 4", "Home Science", "Term 2", 1, "3. Foods and Nutrition", "Food Nutrients (Carbohydrates, Proteins, Vitamins, Minerals), Food Hygiene & Safe Kitchen Practices", 14, "pp. 49–74"),
    ("CBC", "Grade 4", "Home Science", "Term 2", 2, "4. Cooking Methods & Milk/Egg Cookery", "Boiling, Steaming & Shallow Frying; Preparing Nutritious Snacks & Safe Food Storage", 13, "pp. 75–98"),
    ("CBC", "Grade 4", "Home Science", "Term 3", 1, "5. Clothing, Needlework & Laundry", "Needlework Tools, Basic Stitches (Tacking, Running, Hemming), Fixing Buttons & Laundry Steps", 21, "pp. 99–132"),

    # --- Grade 4 English (5 lessons/wk) ---
    ("CBC", "Grade 4", "English", "Term 1", 1, "1. The Family, Celebrations & Etiquette", "Listening, Speaking, Articles (a, an, the), Plurals, Reading Comprehension & Guided Paragraph Writing", 22, "pp. 1–38"),
    ("CBC", "Grade 4", "English", "Term 1", 2, "2. Accidents/First Aid & Nutrition", "Pronouns, Quantifiers, Reading Fluency, Vocabulary & Narrative Composition Writing", 23, "pp. 39–76"),
    ("CBC", "Grade 4", "English", "Term 2", 1, "3. Internet/Email & Technology", "Tenses (Present, Past, Future), Adjectives, Reading Digital Texts & Writing Friendly Letters/Emails", 23, "pp. 77–114"),
    ("CBC", "Grade 4", "English", "Term 2", 2, "4. Wildlife, Tourism & Environment", "Adverbs, Prepositions, Conjunctions, Poetry Recitation & Descriptive Compositions", 22, "pp. 115–152"),
    ("CBC", "Grade 4", "English", "Term 3", 1, "5. Hygiene, Sanitation & Savings", "Interrogatives, Punctuation, Extensive Reading & Grade 4 Summative Assessment", 35, "pp. 153–198"),

    # --- Grade 4 Kiswahili (4 lessons/wk) ---
    ("CBC", "Grade 4", "Kiswahili", "Term 1", 1, "1. Nyumbani, Nidhamu na Mapambo", "Kusikiliza, Kuzungumza, Nomino, Vitenzi, Kusoma Ufahamu na Kuandika Insha Fupi", 18, "uk. 1–32"),
    ("CBC", "Grade 4", "Kiswahili", "Term 1", 2, "2. Elimu, Mazingira na Ndege wa Porini", "Vivumishi, Viwakilishi, Ngeli ya A-WA na U-I, Kusoma kwa Ufasaha na Insha ya Masimulizi", 18, "uk. 33–64"),
    ("CBC", "Grade 4", "Kiswahili", "Term 2", 1, "3. Afya Bora, Magonjwa na Tarakilishi", "Nyakati (Uliopo, Uliopita, Ujao), Msamiati wa Kompyuta na Kuandika Barua ya Kirafiki", 18, "uk. 65–96"),
    ("CBC", "Grade 4", "Kiswahili", "Term 2", 2, "4. Haki za Watoto na Sherehe", "Vielezi, Viunganishi, Mashairi Mepesi na Insha ya Maelezo", 18, "uk. 97–128"),
    ("CBC", "Grade 4", "Kiswahili", "Term 3", 1, "5. Usalama Barabarani, Wanyama na Uchumi", "Vihusishi, Vihisishi, Methali/Nahau za Msingi na Marudio ya Mwaka", 28, "uk. 129–168"),

    # --- Grade 4 Social Studies & Agriculture (4 lessons/wk) ---
    ("CBC", "Grade 4", "Social Studies", "Term 1", 1, "1. Natural & Built Environments in the County", "Compass Directions (4 & 8 Points), Physical Features, Weather/Climate & Historic Built Environments", 18, "pp. 1–30"),
    ("CBC", "Grade 4", "Social Studies", "Term 1", 2, "2. People, Population & Social Organisation", "Interdependence of People, Population Distribution in the County & Cultural Heritage", 18, "pp. 31–60"),
    ("CBC", "Grade 4", "Social Studies", "Term 2", 1, "3. Resources & Economic Activities in the County", "Agriculture, Trade, Industries, Tourism & Sustainable Conservation of County Resources", 18, "pp. 61–92"),
    ("CBC", "Grade 4", "Social Studies", "Term 2", 2, "4. Citizenship & Governance in Kenya", "Good Citizenship, Child Rights, Peace in School & County Government Structure", 18, "pp. 93–124"),
    ("CBC", "Grade 4", "Social Studies", "Term 3", 1, "5. Agriculture: Soil, Crops & Domestic Animals", "Soil Conservation, Compost Manure, Drip Irrigation, Growing Vegetables & Caring for Domestic Animals", 28, "pp. 125–164"),

    # --- Grade 4 CRE & Creative Arts (3 lessons/wk each) ---
    ("CBC", "Grade 4", "CRE", "Term 1", 1, "1. Creation & The Holy Bible", "Self-Awareness, God as Creator, Respect for the Bible, Zacchaeus & Balaam's Donkey", 27, "pp. 1–48"),
    ("CBC", "Grade 4", "CRE", "Term 2", 1, "2. The Life of Jesus Christ", "Birth of Jesus, Miracles (Blind Bartimaeus, Ten Lepers), Parables & Forgiveness", 27, "pp. 49–96"),
    ("CBC", "Grade 4", "CRE", "Term 3", 1, "3. Christian Values & The Church", "Trust, Truthfulness, Obedience, Holiness, The Lord's Prayer & Grade 4 Review", 21, "pp. 97–136"),

    ("CBC", "Grade 4", "Creative Arts", "Term 1", 1, "1. Picture Making, Drawing & Craft", "Smudge Technique, Crayon Etching, Montage, Clay Modelling & Leatherwork/Weaving", 27, "pp. 1–46"),
    ("CBC", "Grade 4", "Creative Arts", "Term 2", 1, "2. Music, Folk Songs & Athletics", "Kenyan Folk Songs, Percussion Instruments, Descants Recorder Basics & Track Events", 27, "pp. 47–92"),
    ("CBC", "Grade 4", "Creative Arts", "Term 3", 1, "3. Ball Games, Gymnastics & Creative Showcase", "Mini-Football, Netball, Gymnastics Rolls & End-of-Year Art/Sports Exhibition", 21, "pp. 93–130"),

    # =========================================================================
    # GRADE 5 | UPPER PRIMARY (CBC / CBE)
    # =========================================================================

    # --- Grade 5 Mathematics (5 lessons/wk) ---
    ("CBC", "Grade 5", "Mathematics", "Term 1", 1, "1. Numbers: Whole Numbers (up to Hundreds of Thousands)", "Place Value, Rounding Off to Nearest 1,000, Divisibility Tests (2, 5, 10), Prime Numbers, HCF & LCM", 22, "pp. 1–38"),
    ("CBC", "Grade 5", "Mathematics", "Term 1", 2, "1. Numbers: Operations, Fractions & Decimals", "Multiplication & Division of Large Numbers, Adding/Subtracting Fractions & Decimals up to Thousandths", 23, "pp. 39–78"),
    ("CBC", "Grade 5", "Mathematics", "Term 2", 1, "2. Measurement: Length, Area & Volume", "Kilometres/Metres/Centimetres, Area of Triangles & Rectangles, Volume of Cubes and Cuboids", 23, "pp. 79–118"),
    ("CBC", "Grade 5", "Mathematics", "Term 2", 2, "2. Measurement: Mass, Capacity, Time & Money", "Kilograms/Grams, Litres/Millilitres, Time Conversions, Budgets, Taxes & Banking Services", 22, "pp. 119–156"),
    ("CBC", "Grade 5", "Mathematics", "Term 3", 1, "3. Geometry, Algebra & Data Handling", "Measuring Angles With Protractor, Perpendicular/Parallel Lines, Algebraic Equations & Frequency Tables", 35, "pp. 157–204"),

    # --- Grade 5 Science & Technology / Computer (4 lessons/wk) ---
    ("CBC", "Grade 5", "Science & Technology", "Term 1", 1, "1. Living Things & Human Body Systems", "Classification of Plants/Animals, Sense Organs, Breathing System & Prevention of Respiratory Illnesses", 18, "pp. 1–32"),
    ("CBC", "Grade 5", "Science & Technology", "Term 1", 2, "2. Health Education & Environment", "Waterborne Diseases, Waste Management, Pollution Control & Conservation", 18, "pp. 33–64"),
    ("CBC", "Grade 5", "Science & Technology", "Term 2", 1, "3. Computer Systems & Word Processing", "Input/Output/Storage Devices, Managing Files, Tables & Images in Word Processor", 18, "pp. 65–96"),
    ("CBC", "Grade 5", "Science & Technology", "Term 2", 2, "4. Visual Programming & Digital Citizenship", "Creating Interactive Animations/Games in Scratch, Internet Browsing & Cyber Ethics", 18, "pp. 97–128"),
    ("CBC", "Grade 5", "Science & Technology", "Term 3", 1, "5. Matter, Mixtures, Force & Energy", "Separating Mixtures (Filtration, Decanting, Sieving, Magnetism), Gravity, Friction, Sound & Heat Transfer", 28, "pp. 129–170"),

    # --- Grade 5 Home Science (3 lessons/wk) ---
    ("CBC", "Grade 5", "Home Science", "Term 1", 1, "1. Healthy Living & Adolescent Changes", "Physical & Emotional Changes in Pre-Teens, Personal Hygiene, Good Grooming & Time Management", 14, "pp. 1–26"),
    ("CBC", "Grade 5", "Home Science", "Term 1", 2, "2. Consumer Education & Household Surfaces", "Wise Buying, Budgeting, Care of Wooden/Glass/Plastic/Earthenware Surfaces & Cleaning Agents", 13, "pp. 27–50"),
    ("CBC", "Grade 5", "Home Science", "Term 2", 1, "3. Foods and Nutrition", "Food Preservation Methods, Kitchen Hygiene, Food Safety & Nutritional Deficiency Diseases", 14, "pp. 51–76"),
    ("CBC", "Grade 5", "Home Science", "Term 2", 2, "4. Cooking Methods & Meal Preparation", "Dry & Moist Heat Cooking (Roasting, Baking, Stewing, Boiling) & Preparing Balanced Meals", 13, "pp. 77–102"),
    ("CBC", "Grade 5", "Home Science", "Term 3", 1, "5. Clothing, Embroidery & Laundry Work", "Permanent & Decorative Stitches, Mending Tears, Stain Removal & Laundering Coloured/White Clothes", 21, "pp. 103–138"),

    # --- Grade 5 English (5 lessons/wk) ---
    ("CBC", "Grade 5", "English", "Term 1", 1, "1. Child Rights, National Celebrations & Etiquette", "Oral Skills, Collective & Abstract Nouns, Demonstratives, Reading Comprehension & Narrative Essays", 22, "pp. 1–40"),
    ("CBC", "Grade 5", "English", "Term 1", 2, "2. Road Safety, Traditional Foods & Jobs", "Possessive Pronouns, Order of Adjectives, Vocabulary & Descriptive Compositions", 23, "pp. 41–80"),
    ("CBC", "Grade 5", "English", "Term 2", 1, "3. Technology, Cash Crops & Health", "Future Tense, Comparative/Superlative Adjectives, Reading Passages & Functional Writing (Letters/Forms)", 23, "pp. 81–120"),
    ("CBC", "Grade 5", "English", "Term 2", 2, "4. Leisure, Sports & Music", "Adverbs of Manner/Time/Place, Conjunctions, Poetry & Dialogue Writing", 22, "pp. 121–160"),
    ("CBC", "Grade 5", "English", "Term 3", 1, "5. Environmental Conservation & Money/Trade", "Direct Speech, Question Tags, Extensive Reading & Grade 5 Summative Assessment", 35, "pp. 161–208"),

    # --- Grade 5 Kiswahili (4 lessons/wk) ---
    ("CBC", "Grade 5", "Kiswahili", "Term 1", 1, "1. Mapishi, Huduma ya Kwanza na Mapambo", "Kusikiliza, Kusoma, Ngeli ya KI-VI na LI-YA, Uakifishaji na Insha ya Masimulizi", 18, "uk. 1–34"),
    ("CBC", "Grade 5", "Kiswahili", "Term 1", 2, "2. Saa na Majira, Kukabiliana na Umaskini na Maadili", "Vitenzi na Mnyambuliko (Kutenda, Kutendea, Kutendwa), Ufahamu na Insha ya Maelezo", 18, "uk. 35–68"),
    ("CBC", "Grade 5", "Kiswahili", "Term 2", 1, "3. Elimu ya Mazingira, Ndege na Magonjwa", "Ngeli ya I-ZI na U-ZI, Ukanushaji wa Nyakati na Barua Rasmi/Kirafiki", 18, "uk. 69–102"),
    ("CBC", "Grade 5", "Kiswahili", "Term 2", 2, "4. Teknolojia ya Mawasiliano na Utalii", "Msamiati wa Intaneti/Simu, Ushairi wa Tarbia na Ufupisho wa Habari", 18, "uk. 103–136"),
    ("CBC", "Grade 5", "Kiswahili", "Term 3", 1, "5. Michezo, Uwekezaji na Haki za Binadamu", "Methali, Tashbihi, Vitendawili na Marudio ya Mwaka", 28, "uk. 137–178"),

    # --- Grade 5 Social Studies & Agriculture (4 lessons/wk) ---
    ("CBC", "Grade 5", "Social Studies", "Term 1", 1, "1. Natural & Built Environments in Kenya", "Position & Size of Kenya, Major Physical Features, Drainage, Climate & Historic Sites", 18, "pp. 1–32"),
    ("CBC", "Grade 5", "Social Studies", "Term 1", 2, "2. People & Population in Kenya", "Language Groups in Kenya (Bantu, Nilotes, Cushites), Interdependence & Population Distribution", 18, "pp. 33–64"),
    ("CBC", "Grade 5", "Social Studies", "Term 2", 1, "3. Resources & Economic Activities in Kenya", "Dairy/Beef Farming, Horticulture, Mining, Fishing, Wildlife/Tourism & Transport", 18, "pp. 65–96"),
    ("CBC", "Grade 5", "Social Studies", "Term 2", 2, "4. Political Systems & Governance in Kenya", "Traditional Forms of Government, Early Visitors, National Unity, Arms of Government & Democracy", 18, "pp. 97–128"),
    ("CBC", "Grade 5", "Social Studies", "Term 3", 1, "5. Agriculture: Soil Erosion, Water & Crop/Animal Care", "Soil Erosion Control, Organic Gardening, Nursery Bed Practices, Poultry & Small Domestic Animals", 28, "pp. 129–170"),

    # --- Grade 5 CRE & Creative Arts (3 lessons/wk each) ---
    ("CBC", "Grade 5", "CRE", "Term 1", 1, "1. Creation, The Bible & Wisdom", "Talents/Abilities, The Fall of Man, King Solomon's Wisdom, Noah & Daniel in the Lions' Den", 27, "pp. 1–50"),
    ("CBC", "Grade 5", "CRE", "Term 2", 1, "2. Life of Jesus & Miracles", "John the Baptist, Baptism of Jesus, Calming the Storm, Feeding 5,000 & Healing the Paralytic", 27, "pp. 51–100"),
    ("CBC", "Grade 5", "CRE", "Term 3", 1, "3. The Church, Holy Spirit & Christian Living", "Fruits of the Holy Spirit, Peter's Miraculous Rescue, Child Rights & Grade 5 Review", 21, "pp. 101–142"),

    ("CBC", "Grade 5", "Creative Arts", "Term 1", 1, "1. Drawing, Painting, Collage & Sculpture", "Cross-Hatching, Still-Life Painting, Mosaic, Pottery Coil Technique & Puppetry", 27, "pp. 1–48"),
    ("CBC", "Grade 5", "Creative Arts", "Term 2", 1, "2. Music, Rhythm, Wind Instruments & Athletics", "Solfa Notation (d, r, m, f, s), Kenyan Traditional Dances, Relays & Long Jump", 27, "pp. 49–96"),
    ("CBC", "Grade 5", "Creative Arts", "Term 3", 1, "3. Volleyball, Rounders, Swimming & Art Showcase", "Volleyball Serving/Digging, Rounders, Water Safety & Grade 5 Creative Portfolio", 21, "pp. 97–136"),

    # =========================================================================
    # GRADE 6 | UPPER PRIMARY & KPSEA READINESS (CBC / CBE)
    # =========================================================================

    # --- Grade 6 Mathematics (5 lessons/wk) ---
    ("CBC", "Grade 6", "Mathematics", "Term 1", 1, "1. Numbers: Whole Numbers (up to Millions)", "Place Value, Rounding Off to Nearest 10,000, Squares, Square Roots, LCM & GCD", 22, "pp. 1–38"),
    ("CBC", "Grade 6", "Mathematics", "Term 1", 2, "1. Numbers: Fractions, Decimals & Percentages", "Operations on Fractions & Decimals, Converting Fractions/Decimals to Percentages & Applications", 23, "pp. 39–78"),
    ("CBC", "Grade 6", "Mathematics", "Term 2", 1, "2. Measurement: Length, Area, Volume & Capacity", "Circumference of Circles, Area of Triangles/Combined Shapes, Volume of Cuboids & Capacity Conversions", 23, "pp. 79–118"),
    ("CBC", "Grade 6", "Mathematics", "Term 2", 2, "2. Measurement: Mass, Time, Speed & Money", "Tonnes/Kilograms, Speed (Distance/Time), Profit/Loss, Budgets, Taxes & Banking", 22, "pp. 119–156"),
    ("CBC", "Grade 6", "Mathematics", "Term 3", 1, "3. Geometry, Algebra, Data Handling & KPSEA Revision", "Angles in Triangles/Quadrilaterals, 3D Nets, Algebraic Inequalities, Pie Charts & KPSEA Practice", 35, "pp. 157–210"),

    # --- Grade 6 Science & Technology / Computer (4 lessons/wk) ---
    ("CBC", "Grade 6", "Science & Technology", "Term 1", 1, "1. Living Things & Human Body Systems", "Parts of a Flower, Pollination, Fertilisation, Human Circulatory System & Reproductive System Basics", 18, "pp. 1–34"),
    ("CBC", "Grade 6", "Science & Technology", "Term 1", 2, "2. Health Education & Environment", "Communicable & Non-Communicable Diseases, HIV/AIDS Awareness, First Aid & Environmental Conservation", 18, "pp. 35–68"),
    ("CBC", "Grade 6", "Science & Technology", "Term 2", 1, "3. Spreadsheets & Presentation Software", "Creating Spreadsheets, Simple Formulas (SUM, AVERAGE), Charts & Designing Slide Presentations", 18, "pp. 69–102"),
    ("CBC", "Grade 6", "Science & Technology", "Term 2", 2, "4. Coding, Robotics Concepts & Cyber Security", "Loops & Conditionals in Scratch, Digital Footprint, Strong Passwords & Online Safety", 18, "pp. 103–136"),
    ("CBC", "Grade 6", "Science & Technology", "Term 3", 1, "5. Matter, Light, Electricity, Machines & KPSEA Revision", "Properties of Gases, Reflection/Refraction of Light, Simple Electric Circuits, Levers/Pulleys & KPSEA Drills", 28, "pp. 137–182"),

    # --- Grade 6 Home Science (3 lessons/wk) ---
    ("CBC", "Grade 6", "Home Science", "Term 1", 1, "1. Healthy Living & Pre-Adolescent Care", "Physical/Emotional Wellness, Puberty Hygiene, Cosmetics Safety & Non-Communicable Disease Prevention", 14, "pp. 1–28"),
    ("CBC", "Grade 6", "Home Science", "Term 1", 2, "2. Consumer Education & Home Management", "Consumer Rights, Comparative Shopping, Care of Kitchen Equipment & First Aid Kit Management", 13, "pp. 29–54"),
    ("CBC", "Grade 6", "Home Science", "Term 2", 1, "3. Foods, Nutrition & Special Diets", "Nutritional Needs of Children, Elderly, Sick & Pregnant Mothers; Food Hygiene & Preservation", 14, "pp. 55–82"),
    ("CBC", "Grade 6", "Home Science", "Term 2", 2, "4. Meal Planning & Baking/Cooking Practicals", "Planning & Preparing Two-Course Meals, Baking Flour Mixtures & Table Presentation", 13, "pp. 83–110"),
    ("CBC", "Grade 6", "Home Science", "Term 3", 1, "5. Clothing Construction, Knitting/Crocheting & KPSEA Review", "Simple Garment Construction, Crocheting/Knitting Basics, Laundry & KPSEA Practical Portfolio", 21, "pp. 111–148"),

    # --- Grade 6 English (5 lessons/wk) ---
    ("CBC", "Grade 6", "English", "Term 1", 1, "1. Child Labour, Cultural Heritage & Etiquette", "Determiners, Phrasal Verbs, Reading Comprehension, Summary & Narrative Compositions", 22, "pp. 1–42"),
    ("CBC", "Grade 6", "English", "Term 1", 2, "2. Communication, Sea Travel & Sports", "Relative Pronouns, Prepositions, Similes/Metaphors & Descriptive Compositions", 23, "pp. 43–84"),
    ("CBC", "Grade 6", "English", "Term 2", 1, "3. Science & Technology, Proper Nutrition & Jobs", "Active & Passive Voice, Direct/Indirect Speech & Formal/Informal Letter Writing", 23, "pp. 85–126"),
    ("CBC", "Grade 6", "English", "Term 2", 2, "4. Animal Welfare, Environment & Money/Banking", "Conditionals (If-Clauses), Conjunctions, Poetry Analysis & Expository Writing", 22, "pp. 127–168"),
    ("CBC", "Grade 6", "English", "Term 3", 1, "5. KPSEA English Language & Composition Readiness", "Cloze Tests, Grammar Drills, Comprehension Techniques & Timed KPSEA Composition Practice", 35, "KPSEA Revision"),

    # --- Grade 6 Kiswahili (4 lessons/wk) ---
    ("CBC", "Grade 6", "Kiswahili", "Term 1", 1, "1. Viungo vya Mwili, Michezo na Mahusiano", "Ngeli ya U-YA, KU na PA-KU-MU, Ufahamu na Insha ya Masimulizi", 18, "uk. 1–36"),
    ("CBC", "Grade 6", "Kiswahili", "Term 1", 2, "2. Misimu, Mshikamano wa Kitaifa na Usawa wa Kijinsia", "Mnyambuliko wa Vitenzi, Vinyume, Visawe na Insha ya Maelezo", 18, "uk. 37–72"),
    ("CBC", "Grade 6", "Kiswahili", "Term 2", 1, "3. Majanga, Wanyama wa Majini na Afya ya Akili", "Usemi Halisi na Usemi wa Taarifa, Uakifishaji na Barua Rasmi", 18, "uk. 73–108"),
    ("CBC", "Grade 6", "Kiswahili", "Term 2", 2, "4. Kukabiliana na Ugaidi, Ushuru na Teknolojia", "Ushairi, Maghani, Ufupisho na Insha ya Hotuba/Mdahalo", 18, "uk. 109–144"),
    ("CBC", "Grade 6", "Kiswahili", "Term 3", 1, "5. Maandalizi ya Mtihani wa KPSEA (Kiswahili)", "Mazoezi ya Sarufi, Ufahamu, Msamiati na Insha za KPSEA", 28, "Marudio ya KPSEA"),

    # --- Grade 6 Social Studies & Agriculture (4 lessons/wk) ---
    ("CBC", "Grade 6", "Social Studies", "Term 1", 1, "1. Natural & Built Environments in Eastern Africa", "Countries of Eastern Africa, Relief Features, Rift Valley, Lakes, Climate & Vegetation Zones", 18, "pp. 1–34"),
    ("CBC", "Grade 6", "Social Studies", "Term 1", 2, "2. People, Population & Social Organisation in Eastern Africa", "Migration & Settlement of Communities in Eastern Africa, Population & Regional Co-operation (EAC)", 18, "pp. 35–68"),
    ("CBC", "Grade 6", "Social Studies", "Term 2", 1, "3. Resources & Economic Activities in Eastern Africa", "Cash Crops, Pastoralism, Mining, Fishing, Transport Corridors & Tourism in Eastern Africa", 18, "pp. 69–102"),
    ("CBC", "Grade 6", "Social Studies", "Term 2", 2, "4. Political Systems, Citizenship & Governance", "Traditional Kingdoms (Buganda, Wanga), Struggle for Independence in Kenya, Constitution & Human Rights", 18, "pp. 103–136"),
    ("CBC", "Grade 6", "Social Studies", "Term 3", 1, "5. Agriculture & KPSEA Integrated Revision", "Water Conservation, Soil Recovery, Organic Farming, Poultry/Rabbit Rearing & KPSEA Practice", 28, "KPSEA Revision"),

    # --- Grade 6 CRE & Creative Arts (3 lessons/wk each) ---
    ("CBC", "Grade 6", "CRE", "Term 1", 1, "1. Creation, The Bible & Call of Prophets", "Talents, Marriage/Family Values, Ten Commandments, Call of Elijah & Elisha", 27, "pp. 1–52"),
    ("CBC", "Grade 6", "CRE", "Term 2", 1, "2. Life & Teachings of Jesus Christ", "Call of the Disciples, Temptations of Jesus, Roman Centurion's Servant & Lazarus", 27, "pp. 53–104"),
    ("CBC", "Grade 6", "CRE", "Term 3", 1, "3. The Church, Social Media & KPSEA Revision", "Apostles' Creed, Unity of Believers, Responsible Use of Social Media & KPSEA Drills", 21, "KPSEA Revision"),

    ("CBC", "Grade 6", "Creative Arts", "Term 1", 1, "1. Drawing, Painting, Graphic Design & Craft", "Stippling Technique, Colour Wheel/Tonal Value, Stencil Printing, Basketry & Wood Carving", 27, "pp. 1–50"),
    ("CBC", "Grade 6", "Creative Arts", "Term 2", 1, "2. Music, String/Wind Instruments & Athletics", "Major Scale (C Major), Kenyan Folk Songs, High Jump, Shot Put & Hurdles", 27, "pp. 51–100"),
    ("CBC", "Grade 6", "Creative Arts", "Term 3", 1, "3. Handball, Softball, Swimming & KPSEA Portfolio", "Handball Passing/Shooting, Softball Rules, Backstroke & KPSEA Integrated Creative Review", 21, "KPSEA Revision"),
]
import streamlit as st
from seed_all_curricula import ALL_CURRICULA_SEED

st.subheader("National Curriculum Bank Sync (PP1 – Form 4 / Grade 10)")
st.caption(
    "Loads or updates all granular sequential syllabus units across Early Years (PP1–PP2), "
    "Lower Primary (Grades 1–3), Upper Primary (Grades 4–6), Junior School (Grades 7–9), "
    "Senior School (Grade 10), and 8-4-4 Form 4."
)

col_sync_1, col_sync_2 = st.columns([2, 1])
with col_sync_1:
    clean_legacy = st.checkbox(
        "Clean legacy repeated-topic rows before syncing",
        value=True,
        key="clean_legacy_rows_chk",
    )
with col_sync_2:
    run_full_sync = st.button(
        "Sync All PP1–Form 4 Syllabi",
        type="primary",
        use_container_width=True,
        key="btn_sync_all_syllabi",
    )

if run_full_sync:
    conn = get_db_connection()
    inserted_count = 0
    updated_count = 0
    total_items = len(ALL_CURRICULA_SEED)

    progress_bar = st.progress(0, text="Preparing curriculum bank...")
    try:
        with conn.cursor() as cur:
            cur.execute("""
                ALTER TABLE cbe_curriculum_bank
                ADD COLUMN IF NOT EXISTS seq_order INTEGER DEFAULT 1,
                ADD COLUMN IF NOT EXISTS lessons_needed INTEGER DEFAULT 3;
            """)

            if clean_legacy:
                cur.execute("""
                    DELETE FROM cbe_curriculum_bank
                    WHERE curriculum = '8-4-4'
                      AND grade_level = 'Form 4'
                      AND subject = 'Mathematics'
                      AND term = 'Term 1'
                      AND page_ref IN (
                          'pp. 1-28', 'pp. 1–28',
                          'pp. 29-60', 'pp. 29–60',
                          'pp. 61-84', 'pp. 61–84',
                          'pp. 113-138', 'pp. 113–138'
                      );
                """)

            for idx, row in enumerate(ALL_CURRICULA_SEED, start=1):
                # Normalize any stray 'Grade PP1' label to 'PP1'
                curriculum, grade_level, subject, term, seq_order, topic, sub_topic, lessons_needed, page_ref = row
                if grade_level == "Grade PP1":
                    grade_level = "PP1"

                cur.execute("""
                    SELECT id FROM cbe_curriculum_bank
                    WHERE curriculum = %s AND grade_level = %s AND subject = %s
                      AND term = %s AND topic = %s AND sub_topic = %s
                """, (curriculum, grade_level, subject, term, topic, sub_topic))
                existing = cur.fetchone()

                if existing:
                    cur.execute("""
                        UPDATE cbe_curriculum_bank
                        SET seq_order = %s, lessons_needed = %s, page_ref = %s
                        WHERE id = %s
                    """, (int(seq_order), int(lessons_needed), page_ref, existing[0]))
                    updated_count += 1
                else:
                    cur.execute("""
                        INSERT INTO cbe_curriculum_bank
                        (curriculum, grade_level, subject, term, seq_order, topic, sub_topic, lessons_needed, page_ref)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        curriculum,
                        grade_level,
                        subject,
                        term,
                        int(seq_order),
                        topic,
                        sub_topic,
                        int(lessons_needed),
                        page_ref,
                    ))
                    inserted_count += 1

                if idx % 20 == 0 or idx == total_items:
                    progress_bar.progress(
                        idx / total_items,
                        text=f"Syncing syllabus units ({idx}/{total_items})...",
                    )

        conn.commit()
        progress_bar.empty()
        st.success(
            f"Sync complete! {inserted_count} new syllabus units added and "
            f"{updated_count} existing units updated across PP1–Form 4 / Grade 10."
        )
    except Exception as exc:
        conn.rollback()
        progress_bar.empty()
        st.error(f"Syllabus sync failed: {exc}")
    finally:
        conn.close()
