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
# 2. UPDATED KICD RATIONALIZED CURRICULUM DESIGNS (PP1 - GRADE 12)
# ==============================================================================
KICD_RATIONALIZED_STRANDS = {
    # --- PRE-PRIMARY (PP1 - PP2) ---
    "Language Activities": [
        ("1.0 Listening and Speaking", "1.1 Common Greetings, Farewell & Polite Language"),
        ("1.0 Listening and Speaking", "1.2 Listening for Comprehension & Auditory Discrimination"),
        ("1.0 Listening and Speaking", "1.3 Self-Expression, Naming Objects & Storytelling"),
        ("2.0 Reading", "2.1 Book Handling, Print Awareness & Picture Reading"),
        ("2.0 Reading", "2.2 Letter Sounds (Phonics) & Visual Discrimination"),
        ("3.0 Writing", "3.1 Eye-Hand Coordination, Scribbling & Pattern Writing"),
        ("3.0 Writing", "3.2 Letter Formation & Copying Simple Words"),
    ],
    "Mathematical Activities": [
        ("1.0 Pre-Number Activities", "1.1 Sorting, Grouping, Matching & Pairing Objects"),
        ("1.0 Pre-Number Activities", "1.2 Ordering, Sequencing & Creating Patterns"),
        ("2.0 Numbers", "2.1 Rote Counting, Number Recognition & Counting Concrete Objects (1-20)"),
        ("2.0 Numbers", "2.2 Number Value, Number Writing & Putting Together / Taking Away"),
        ("3.0 Measurement", "3.1 Sides of Objects, Mass (Heavy/Light) & Capacity (Full/Empty)"),
        ("3.0 Measurement", "3.2 Time (Daily Routine), Kenyan Currency & Area of Surfaces"),
        ("4.0 Geometry", "4.1 Lines, Circles, Rectangles, Triangles & Ovals"),
    ],
    "Environmental Activities": [
        ("1.0 Myself", "1.1 External Body Parts, Uses & Personal Hygiene"),
        ("1.0 Myself", "1.2 Dressing, Feeding & Safe Handling of Personal Items"),
        ("2.0 Our Family", "2.1 Family Members, Relationships & Family Roles"),
        ("3.0 Our Home", "3.1 Rooms in the House, Utensils, Furniture & Home Safety"),
        ("4.0 Our School", "4.1 People in Our School, Class Rules & School Compound Care"),
        ("5.0 Our Environment", "5.1 Plants, Domestic/Wild Animals, Weather & Water Sources"),
    ],
    "Psychomotor and Creative Activities": [
        ("1.0 Picture Making", "1.1 Scribbling, Doodling, Colouring & Painting"),
        ("1.0 Picture Making", "1.2 Mosaic, Collage & Printing Techniques"),
        ("2.0 Modelling & Construction", "2.1 Ball & Coil Modelling, Weaving & Paper Folding"),
        ("3.0 Performing Arts", "3.1 Singing Games, Action Songs, Rhymes & Rhythm"),
        ("4.0 Movement & Play", "4.1 Locomotor Skills (Walking, Jumping, Hopping) & Ball Games"),
    ],

    # --- LOWER PRIMARY (GRADES 1 - 3 RATIONALIZED) ---
    "English Language Activities": [
        ("1.0 Listening and Speaking", "1.1 Attentive Listening, Pronunciation & Vocabulary"),
        ("1.0 Listening and Speaking", "1.2 Polite Language, Instructions & Oral Narratives"),
        ("2.0 Reading", "2.1 Phonemic Awareness, Phonic Reading & Word Attack"),
        ("2.0 Reading", "2.2 Reading Fluency, Comprehension & Story Sequencing"),
        ("3.0 Language Use (Grammar)", "3.1 Nouns, Pronouns, Verbs (Present/Past) & Articles"),
        ("3.0 Language Use (Grammar)", "3.2 Adjectives, Prepositions, Conjunctions & Punctuation"),
        ("4.0 Writing", "4.1 Handwriting, Spelling, Guided Sentences & Short Paragraphs"),
    ],
    "Kiswahili Language Activities / KSL": [
        ("1.0 Kusikiliza na Kuzungumza", "1.1 Maamkuzi, Adabu, Matamshi Bora na Msamiati"),
        ("1.0 Kusikiliza na Kuzungumza", "1.2 Masimulizi, Maagizo na Mazungumzo ya Kila Siku"),
        ("2.0 Kusoma", "2.1 Kusoma Silabi, Maneno, Sentensi na Hadithi Fupi"),
        ("2.0 Kusoma", "2.2 Kusoma kwa Ufahamu na Kutambua Mawazo Makuu"),
        ("3.0 Kuandika", "3.1 Hati Nadhifu, Imla na Uandishi wa Sentensi Sahihi"),
        ("4.0 Sarufi", "4.1 Nomino, Vitenzi, Vivumishi, Viwakilishi na Nyakati"),
    ],
    "Creative Activities": [
        ("1.0 Creating and Executing", "1.1 Drawing, Painting, Pattern Making & Collage"),
        ("1.0 Creating and Executing", "1.2 Rhythm, Melody, Singing Games & Percussion Instruments"),
        ("2.0 Performing and Displaying", "2.1 Locomotor & Non-Locomotor Movements, Gymnastics & Swimming"),
        ("2.0 Performing and Displaying", "2.2 Traditional Dances, Simple Ball Games & Athletics"),
        ("3.0 Appreciation", "3.1 Displaying & Talking About Own and Peers' Creative Works"),
    ],

    # --- UPPER PRIMARY (GRADES 4 - 6 RATIONALIZED) ---
    "Science and Technology": [
        ("1.0 Living Things and Their Environment", "1.1 Plants: Classification, Parts, Functions & Reproduction"),
        ("1.0 Living Things and Their Environment", "1.2 Animals: Vertebrates, Invertebrates & Adaptations"),
        ("1.0 Living Things and Their Environment", "1.3 Human Body Systems: Digestive, Respiratory & Circulatory Systems"),
        ("2.0 Matter", "2.1 States of Matter, Properties, Change of State & Mixtures"),
        ("2.0 Matter", "2.2 Acids, Bases, Water Pollution & Air Composition"),
        ("3.0 Force and Energy", "3.1 Light, Sound, Heat Transfer, Gravity & Simple Machines"),
        ("3.0 Force and Energy", "3.2 Electricity, Magnetism & Digital Technology (Coding/Scratch)"),
    ],
    "Agriculture and Nutrition": [
        ("1.0 Conservation of Resources", "1.1 Soil Conservation, Organic Manure, Water Harvesting & Fuel Conservation"),
        ("2.0 Food Production Processes", "2.1 Kitchen & Innovative Gardening, Nursery Management & Crop Care"),
        ("2.0 Food Production Processes", "2.2 Rearing Small Domestic Animals (Poultry, Rabbits & Guinea Pigs)"),
        ("3.0 Hygiene Practices", "3.1 Personal Hygiene, Domestic Hygiene & Food Hygiene"),
        ("4.0 Production Techniques", "4.1 Food Nutrients, Meal Planning, Cooking Methods & Food Preservation"),
        ("4.0 Production Techniques", "4.2 Laundry Work, Needlework Stitches & Repairing Garments"),
    ],
    "Social Studies": [
        ("1.0 Natural and Built Environments", "1.1 Maps, Compass Direction, Physical Features & Climate of Kenya/Eastern Africa"),
        ("2.0 People and Population", "2.1 Language Groups, Migration, Settlement & Population Distribution"),
        ("3.0 Culture and Social Organization", "3.1 Cultural Heritage, School Administration & Community Leadership"),
        ("4.0 Resources and Economic Activities", "4.1 Agriculture, Fishing, Forestry, Wildlife, Tourism, Trade & Transport"),
        ("5.0 Political Systems and Governance", "5.1 National Unity, Human Rights, Democracy & Structure of Government"),
    ],
    "Creative Arts": [
        ("1.0 Creating and Executing", "1.1 Drawing (Still Life/Smudge/Cross-Hatching), Painting & Graphic Design"),
        ("1.0 Creating and Executing", "1.2 Indigenous Kenyan Crafts: Weaving, Pottery, Leatherwork & Beadwork"),
        ("1.0 Creating and Executing", "1.3 Music Notation, Rhythm, Melody & Kenyan Folk Songs/Instruments"),
        ("2.0 Performing and Displaying", "2.1 Athletics (Track & Field), Gymnastics, Ball Games & Swimming"),
        ("3.0 Appreciation in Creative Arts", "3.1 Analysis, Critique & Exhibition of Artworks and Performances"),
    ],

    # --- JUNIOR SCHOOL (GRADES 7 - 9 RATIONALIZED) ---
    "Integrated Science": [
        ("1.0 Scientific Investigation", "1.1 Introduction to Integrated Science, Lab Safety & Apparatus"),
        ("1.0 Scientific Investigation", "1.2 Basic Scientific Skills, SI Units & Derived Quantities"),
        ("2.0 Mixtures, Elements and Compounds", "2.1 Separation of Mixtures (Filtration, Distillation, Chromatography)"),
        ("2.0 Mixtures, Elements and Compounds", "2.2 Acids, Bases, Indicators, Atoms, Elements, Metals & Alloys"),
        ("3.0 Living Things and Their Environment", "3.1 Human Reproductive, Excretory & Transport Systems"),
        ("3.0 Living Things and Their Environment", "3.2 Cell Structure, Nutrition in Plants/Animals & Interdependence"),
        ("4.0 Force and Energy", "4.1 Static & Current Electricity, Magnetism, Light, Sound & Pressure"),
    ],
    "Pre-Technical Studies": [
        ("1.0 Foundations of Pre-Technical Studies", "1.1 Safety in the Work Environment, Fire & Electrical Safety"),
        ("1.0 Foundations of Pre-Technical Studies", "1.2 Computer Concepts, Hardware, Software & Online Safety"),
        ("2.0 Communication in Pre-Technical Studies", "2.1 Freehand Sketching, Technical Drawing Instruments & Plane Geometry"),
        ("2.0 Communication in Pre-Technical Studies", "2.2 Orthographic & Isometric Projection and ICT Communication Tools"),
        ("3.0 Materials for Production", "3.1 Economic Importance & Properties of Wood, Metals, Plastics & Ceramics"),
        ("4.0 Tools and Production", "4.1 Measuring, Marking Out, Cutting, Holding & Joining Tools"),
        ("5.0 Entrepreneurship", "5.1 Business Opportunities, Financial Goals, Budgeting, Bookkeeping & Marketing"),
    ],
    "Creative Arts and Sports": [
        ("1.0 Foundations of Creative Arts and Sports", "1.1 Introduction, Components of Fitness & Elements of Music/Visual Arts"),
        ("2.0 Creating and Performing", "2.1 Athletics (Middle/Long Distance, Javelin, Shot Put) & Ball Games"),
        ("2.0 Creating and Performing", "2.2 Music Composition, Sol-fa Notation, Descant Recorder & Kenyan Folk Dance"),
        ("2.0 Creating and Performing", "2.3 Visual Arts: Picture Making, Sculpture, Graphic Design & Basketry"),
        ("2.0 Creating and Performing", "2.4 Drama, Playwriting, Storytelling & Swimming Strokes"),
        ("3.0 Appreciation in Creative Arts and Sports", "3.1 Adjudication, Sportsmanship & Critiquing Creative Performances"),
    ],

    # --- SENIOR SCHOOL CORE & PATHWAYS (GRADES 10 - 12) ---
    "Community Service Learning (CSL)": [
        ("1.0 Citizenship and Leadership", "1.1 Civic Responsibility, Ethical Leadership & Community Governance"),
        ("2.0 Community Needs Assessment", "2.1 Identifying Community Challenges, Stakeholder Mapping & Action Planning"),
        ("3.0 Project Implementation", "3.1 Executing Community Service Projects, Teamwork & Resource Mobilization"),
        ("4.0 Reflection and Reporting", "4.1 Evaluating Project Impact, Portfolio Documentation & Public Presentation"),
    ],
    "Core Mathematics": [
        ("1.0 Numbers and Algebra", "1.1 Real Numbers, Surds, Indices, Logarithms & Sequences/Series"),
        ("1.0 Numbers and Algebra", "1.2 Quadratic Equations, Polynomials, Matrices & Linear Programming"),
        ("2.0 Measurements and Geometry", "2.1 Trigonometry, Circle Geometry, 3D Geometry, Vectors & Loci"),
        ("3.0 Calculus", "3.1 Differentiation, Rates of Change, Optimization & Integration"),
        ("4.0 Statistics and Probability", "4.1 Measures of Dispersion, Correlation, Regression & Probability Distributions"),
    ],
    "Essential Mathematics": [
        ("1.0 Commercial & Financial Mathematics", "1.1 Taxation, Loans, Hire Purchase, Investments & Foreign Exchange"),
        ("2.0 Measurement & Spatial Reasoning", "2.1 Scale Drawing, Area, Volume, Navigation & Map Scales"),
        ("3.0 Data & Decision Making", "3.1 Statistical Graphs, Averages, Spread & Everyday Probability"),
        ("4.0 Algebraic & Graphical Modeling", "4.1 Linear Relationships, Break-Even Analysis & Travel Graphs"),
    ],
    "Biology (STEM)": [
        ("1.0 Cell Biology and Biodiversity", "1.1 Cell Ultra-Structure, Specialization & Microscopy"),
        ("1.0 Cell Biology and Biodiversity", "1.2 Classification, Binomial Nomenclature & Dichotomous Keys"),
        ("2.0 Anatomy and Physiology of Plants and Animals", "2.1 Plant Nutrition, Transport & Gaseous Exchange"),
        ("2.0 Anatomy and Physiology of Plants and Animals", "2.2 Mammalian Digestion, Circulation, Respiration & Excretion"),
        ("2.0 Anatomy and Physiology of Plants and Animals", "2.3 Nervous & Endocrine Coordination, Support & Locomotion"),
        ("3.0 Genetics, Evolution and Ecology", "3.1 Mendelian Genetics, Chromosomes, Mutations & Biotechnology"),
        ("3.0 Genetics, Evolution and Ecology", "3.2 Origin of Life, Natural Selection, Ecosystems & Conservation"),
    ],
    "Chemistry (STEM)": [
        ("1.0 Inorganic Chemistry", "1.1 Atomic Structure, Orbitals, Periodicity & Chemical Bonding"),
        ("1.0 Inorganic Chemistry", "1.2 Chemical Equations, Stoichiometry, Titration & Gas Laws"),
        ("2.0 Physical Chemistry", "2.1 Thermochemistry, Enthalpy Changes & Hess's Law"),
        ("2.0 Physical Chemistry", "2.2 Reaction Kinetics, Chemical Equilibrium & Electrochemistry"),
        ("3.0 Organic Chemistry", "3.1 Hydrocarbons (Alkanes, Alkenes, Alkynes) & Isomerism"),
        ("3.0 Organic Chemistry", "3.2 Alkanols, Alkanoic Acids, Esters, Soaps & Polymers"),
        ("4.0 Industrial and Environmental Chemistry", "4.1 Extraction of Metals, Haber/Contact Processes & Green Chemistry"),
    ],
    "Physics (STEM)": [
        ("1.0 Mechanics and Thermal Physics", "1.1 Kinematics, Newton's Laws, Work, Energy & Circular Motion"),
        ("1.0 Mechanics and Thermal Physics", "1.2 Properties of Matter, Fluid Flow, Gas Laws & Thermodynamics"),
        ("2.0 Waves and Optics", "2.1 Wave Motion, Sound, Reflection, Refraction & Thin Lenses"),
        ("2.0 Waves and Optics", "2.2 Electromagnetic Spectrum, Interference & Diffraction"),
        ("3.0 Electricity and Magnetism", "3.1 Electrostatics, Current Electricity, DC Circuits & Capacitors"),
        ("3.0 Electricity and Magnetism", "3.2 Electromagnetism, Electromagnetic Induction & AC Mains"),
        ("4.0 Modern Physics and Electronics", "4.1 Semiconductors, Diodes, Logic Gates, X-Rays & Radioactivity"),
    ],
    "General Science (STEM)": [
        ("1.0 Living Systems and Health", "1.1 Cell Organization, Human Body Systems & Disease Prevention"),
        ("2.0 Matter and Chemical Processes", "2.1 Elements, Compounds, Acids/Bases, Water & Everyday Chemicals"),
        ("3.0 Energy, Forces and Machines", "3.1 Forms of Energy, Simple Machines, Electricity & Safety"),
        ("4.0 Earth, Space and Environment", "4.1 Weather, Climate Change, Waste Management & Sustainability"),
    ],
    "Agriculture (STEM)": [
        ("1.0 Soil and Water Engineering", "1.1 Soil Chemistry, Soil Fertility Management, Irrigation & Drainage"),
        ("2.0 Crop Production and Protection", "2.1 Agronomy of Cash & Food Crops, Greenhouse Farming & IPM"),
        ("3.0 Livestock Production and Health", "3.1 Animal Nutrition, Breeding, Dairy/Poultry Systems & Disease Control"),
        ("4.0 Agricultural Economics and Agribusiness", "4.1 Farm Financial Accounts, Value Chains, AgTech & Marketing"),
    ],
    "Computer Studies (STEM)": [
        ("1.0 Computer Architecture and Operating Systems", "1.1 Hardware Systems, Number Systems, Logic Gates & OS Management"),
        ("2.0 Productivity Software and Databases", "2.1 Advanced Spreadsheets, Relational Databases (SQL) & DTP"),
        ("3.0 Programming and Algorithms", "3.1 Flowcharts, Pseudocode, Structured & Object-Oriented Programming"),
        ("4.0 Networking, Cybersecurity and Emerging Tech", "4.1 Network Topologies, Cloud Computing, Data Security & AI Ethics"),
    ],
    "Home Science (STEM)": [
        ("1.0 Foods, Nutrition and Dietetics", "1.1 Macronutrients, Therapeutic Diets, Meal Planning & Food Preservation"),
        ("2.0 Textiles and Clothing Technology", "2.1 Textile Fibres, Pattern Drafting, Garment Construction & Laundry"),
        ("3.0 Home Management and Interior Design", "3.1 Housing, Sanitation, Energy Conservation & Soft Furnishings"),
        ("4.0 Maternal, Child and Family Health", "4.1 Reproductive Health, Antenatal Care, Child Immunization & Consumer Rights"),
    ],
    "Literature in English (Social Sciences)": [
        ("1.0 Oral Literature", "1.1 Oral Narratives, Songs, Proverbs, Riddles & Fieldwork Research"),
        ("2.0 Poetry", "2.1 Poetic Structure, Imagery, Sound Devices, Tone & Thematic Analysis"),
        ("3.0 Prose Fiction (Novel and Short Story)", "3.1 Plot, Characterization, Setting, Style & Critical Essay Writing"),
        ("4.0 Drama", "4.1 Dramatic Techniques, Conflict, Stagecraft & Performance Critique"),
    ],
    "Fasihi ya Kiswahili (Social Sciences)": [
        ("1.0 Fasihi Simulizi", "1.1 Hadithi, Ushairi Simulizi, Semi, Maigizo na Ukusanyaji wa Data"),
        ("2.0 Ushairi Andishi", "2.1 Bahari za Ushairi, Arudhi, Mashairi Huru na Uchambuzi wa Mashairi"),
        ("3.0 Riwaya na Hadithi Fupi", "3.1 Dhamira, Maudhui, Wahusika, Mandhari na Mbinu za Lugha"),
        ("4.0 Tamthilia", "4.1 Muundo wa Tamthilia, Migogoro, Uigizaji na Uhakiki wa Kifasihi"),
    ],
    "History and Citizenship (Social Sciences)": [
        ("1.0 Foundations of History and Historiography", "1.1 Historical Sources, Archaeology & Early African Civilizations"),
        ("2.0 Pre-Colonial and Colonial Africa", "2.1 Kenyan Communities, Scramble & Partition, Colonial Rule & Resistance"),
        ("3.0 Nationalism and Post-Independence Kenya", "3.1 Liberation Movements, Constitutional Evolution & Devolved Governance"),
        ("4.0 Global Governance and International Relations", "4.1 World Wars, United Nations, African Union, EAC & Global Diplomacy"),
    ],
    "Geography (Social Sciences)": [
        ("1.0 Practical Geography and Geomatics", "1.1 Topographical Map Reading, Photograph Interpretation, GIS & Fieldwork"),
        ("2.0 Physical Geography", "2.1 Earth Movements, Vulcanicity, Weathering, Rivers, Coasts & Glaciation"),
        ("3.0 Climatology and Biogeography", "3.1 Weather Elements, Climate Change, Soil Profiles & World Vegetation"),
        ("4.0 Human and Economic Geography", "4.1 Population, Urbanization, Mining, Agriculture, Energy, Industry & Trade"),
    ],
    "Business Studies (Social Sciences)": [
        ("1.0 Entrepreneurship and Business Environment", "1.1 Business Opportunities, Business Plan Development & Forms of Business"),
        ("2.0 Trade, Logistics and Risk Management", "2.1 Home & International Trade, Transport, Warehousing & Insurance"),
        ("3.0 Financial Accounting and Reporting", "3.1 Double-Entry Bookkeeping, Cash Books, Journals & Financial Statements"),
        ("4.0 Economics, Money and Public Finance", "4.1 Demand & Supply, National Income, Banking, FinTech, Taxation & Inflation"),
    ],
    "Fine Arts (Arts & Sports)": [
        ("1.0 Two-Dimensional Art", "1.1 Observational Drawing, Painting Techniques, Printmaking & Graphic Design"),
        ("2.0 Three-Dimensional Art", "2.1 Sculpture, Ceramics, Pottery, Weaving & Basketry"),
        ("3.0 Art History, Critique and Exhibition", "3.1 Kenyan & Global Art Movements, Portfolio Curation & Art Entrepreneurship"),
    ],
    "Music and Dance (Arts & Sports)": [
        ("1.0 Music Theory and Composition", "1.1 Staff & Sol-fa Notation, Harmony, Melody Writing & Digital Audio"),
        ("2.0 Performance (Vocal and Instrumental)", "2.1 Solo/Choral Singing, African Traditional & Western Instruments"),
        ("3.0 Kenyan and World Dance", "3.1 Indigenous Kenyan Folk Dances, Choreography & Stage Production"),
    ],
    "Theatre and Film (Arts & Sports)": [
        ("1.0 Playwriting and Script Development", "1.1 Dramatic Structure, Dialogue, Screenwriting & Storyboarding"),
        ("2.0 Acting, Directing and Stagecraft", "2.1 Voice, Movement, Set Design, Lighting, Costume & Directing"),
        ("3.0 Film Production and Media Critique", "3.1 Cinematography, Sound Recording, Video Editing & Film Analysis"),
    ],
    "Sports and Recreation (Arts & Sports)": [
        ("1.0 Exercise Physiology and Fitness", "1.1 Musculoskeletal & Cardiorespiratory Systems, Conditioning & Nutrition"),
        ("2.0 Athletics, Aquatics and Team Sports", "2.1 Track & Field, Swimming Strokes, Football, Basketball, Volleyball & Rugby"),
        ("3.0 Sports Management, First Aid and Ethics", "3.1 Sports Injuries, First Aid, Officiating, Anti-Doping & Sports Careers"),
    ],
}
# ==============================================================================
# 3. COMPLETE 8-4-4 KCSE TOPIC LISTS BY SUBJECT (FORMS 1 - 4)
# ==============================================================================
KCSE_TOPICS_BY_SUBJECT = {
    "Mathematics": [
        ("1. Natural Numbers", "Place Value, Rounding Off & Operations on Natural Numbers"),
        ("2. Factors", "Factors of Composite Numbers, Prime Factorization & Factor Trees"),
        ("3. Divisibility Tests", "Divisibility Tests for 2, 3, 4, 5, 6, 8, 9, 10 and 11"),
        ("4. Greatest Common Divisor (GCD)", "Finding GCD/HCF & Real-Life Applications"),
        ("5. Least Common Multiple (LCM)", "Finding LCM & Solving Periodic/Scheduling Problems"),
        ("6. Integers", "Number Line, Addition, Subtraction, Multiplication & Division of Integers"),
        ("7. Fractions", "Proper, Improper, Mixed Fractions & Combined Operations"),
        ("8. Decimals", "Place Value, Recurring Decimals & Operations on Decimals"),
        ("9. Squares and Square Roots", "Squares & Square Roots by Factorization and Mathematical Tables"),
        ("10. Algebraic Expressions", "Simplification, Factorization & Substitution in Algebraic Expressions"),
        ("11. Rates, Ratio, Percentages & Proportion", "Direct & Inverse Proportion, Ratios & Percentage Change"),
        ("12. Length", "Units of Length, Perimeter of Plane Figures & Circumference of Circles"),
        ("13. Area", "Area of Triangles, Quadrilaterals, Polygons, Circles & Surface Area of Solids"),
        ("14. Volume and Capacity", "Volume of Prisms, Cylinders & Conversion Between Volume and Capacity"),
        ("15. Mass, Density and Weight", "Units of Mass, Density Calculations & Weight"),
        ("16. Time", "12-Hour & 24-Hour Clock Systems, Travel Timetables & Time Zones"),
        ("17. Linear Equations", "Solving Linear Equations in One Unknown & Word Problems"),
        ("18. Commercial Arithmetic (I)", "Currency Exchange, Profit, Loss, Discount & Commission"),
        ("19. Coordinates and Graphs", "Cartesian Plane, Plotting Linear Graphs & Graphical Solutions"),
        ("20. Angles and Plane Figures", "Angle Properties of Parallel Lines, Triangles & Polygons"),
        ("21. Geometrical Constructions", "Bisecting Lines/Angles, Constructing Triangles & Quadrilaterals"),
        ("22. Scale Drawing", "Bearings, Angles of Elevation & Depression and Surveying"),
        ("23. Common Solids", "Nets, Surface Area & Volume of Pyramids, Cones, Frustums & Spheres"),
        ("24. Cubes and Cube Roots", "Cubes & Cube Roots by Factorization and Mathematical Tables"),
        ("25. Reciprocals", "Reciprocals of Numbers by Division and Mathematical Tables"),
        ("26. Indices and Logarithms", "Laws of Indices, Standard Form & Computation Using Log Tables"),
        ("27. Gradients and Equations of Straight Lines", "Gradient, y = mx + c, Parallel & Perpendicular Lines"),
        ("28. Reflection and Congruence", "Lines of Symmetry, Reflection in Cartesian Plane & Congruent Triangles"),
        ("29. Rotation", "Centre and Angle of Rotation & Rotational Symmetry"),
        ("30. Similarity and Enlargement", "Scale Factors (Linear, Area & Volume) and Enlargement"),
        ("31. Pythagoras Theorem", "Proof & Applications of Pythagoras Theorem in Right-Angled Triangles"),
        ("32. Trigonometry (I)", "Tangent, Sine & Cosine of Acute Angles and Special Angles (30, 45, 60)"),
        ("33. Area of a Triangle", "Area Using A = 1/2 ab sin C and Hero's Formula"),
        ("34. Area of Quadrilaterals & Other Polygons", "Area of Parallelograms, Rhombuses, Trapeziums & Regular Polygons"),
        ("35. Area of Part of a Circle", "Area of Sectors, Segments & Intersecting Circles"),
        ("36. Surface Area of Solids", "Total Surface Area of Prisms, Pyramids, Cones, Frustums & Spheres"),
        ("37. Volume of Solids", "Volume of Pyramids, Cones, Frustums, Spheres & Composite Solids"),
        ("38. Quadratic Expressions and Equations (I)", "Expansion, Factorization & Solving Quadratic Equations"),
        ("39. Linear Inequalities", "Solving & Graphing Linear Inequalities in One and Two Unknowns"),
        ("40. Linear Motion", "Displacement, Velocity, Acceleration & Distance/Velocity-Time Graphs"),
        ("41. Statistics (I)", "Collection, Frequency Tables, Mean, Mode, Median, Histograms & Frequency Polygons"),
        ("42. Angle Properties of a Circle", "Angles Subtended by Arcs, Cyclic Quadrilaterals & Alternate Segment Theorem"),
        ("43. Vectors (I)", "Column Vectors, Magnitude, Scalar Multiplication & Translation"),
        ("44. Quadratic Expressions and Equations (II)", "Completing the Square, Quadratic Formula & Graphical Solutions"),
        ("45. Approximations and Errors", "Rounding, Truncation, Absolute, Relative & Percentage Errors"),
        ("46. Trigonometry (II)", "Unit Circle, Trigonometric Ratios of Obtuse/Reflex Angles, Sine & Cosine Rules"),
        ("47. Surds", "Simplification, Operations on Surds & Rationalizing the Denominator"),
        ("48. Further Logarithms", "Laws of Logarithms, Logarithmic Equations & Exponential Equations"),
        ("49. Commercial Arithmetic (II)", "Compound Interest, Appreciation, Depreciation, Hire Purchase & Income Tax"),
        ("50. Circles: Chords and Tangents", "Intersecting Chords, Tangent Properties & Direct/Transverse Common Tangents"),
        ("51. Matrices", "Order of Matrices, Addition, Subtraction, Multiplication, Determinants & Inverses"),
        ("52. Formulae and Variations", "Changing Subject of Formula, Direct, Inverse, Joint & Partial Variation"),
        ("53. Sequences and Series", "Arithmetic Progressions (AP), Geometric Progressions (GP) & Sum of Series"),
        ("54. Vectors (II)", "3D Coordinates, Ratio Theorem, Collinearity & Vector Proofs"),
        ("55. Binomial Expansions", "Pascal's Triangle, Binomial Theorem & Numerical Approximations"),
        ("56. Probability", "Experimental & Theoretical Probability, Tree Diagrams & Combined Events"),
        ("57. Compound Proportions and Rates of Work", "Proportional Parts, Mixtures & Rates of Work"),
        ("58. Graphical Methods", "Tables of Values, Cubic Curves, Graphical Solution of Equations & Tangents"),
        ("59. Matrices and Transformations", "Transformation Matrices, Area Scale Factor & Combined Transformations"),
        ("60. Statistics (II)", "Grouped Data, Quartiles, Percentiles, Ogives, Variance & Standard Deviation"),
        ("61. Loci", "Perpendicular Bisector, Angle Bisector, Constant Angle & Intersecting Loci"),
        ("62. Trigonometry (III)", "Trigonometric Identities, Wave Graphs (y = a sin(bx + c)) & Equations"),
        ("63. Three-Dimensional Geometry", "Angle Between Line & Plane, Angle Between Two Planes & Skew Lines"),
        ("64. Longitudes and Latitudes", "Great & Small Circles, Distance in Nautical Miles/km, Speed & Local Time"),
        ("65. Linear Programming", "Forming Inequalities, Feasible Region, Objective Function & Optimization"),
        ("66. Differentiation & Integration (Calculus)", "Gradient of Curves, Turning Points, Kinematics, Definite Integrals & Area Under Curves"),
    ],
    "Biology": [
        ("1. Introduction to Biology", "Definition, Branches & Importance of Biology"),
        ("2. Classification (I)", "External Features of Plants & Animals and Binomial Nomenclature"),
        ("3. The Cell", "Light & Electron Microscope, Cell Organelles & Specialized Cells"),
        ("4. Cell Physiology", "Diffusion, Osmosis, Active Transport & Turgor/Plasmolysis"),
        ("5. Nutrition in Plants and Animals", "Photosynthesis, Leaf Structure, Enzymes, Mammalian Teeth & Digestion"),
        ("6. Transport in Plants and Animals", "Xylem, Phloem, Transpiration, Mammalian Heart, Blood & Immunity"),
        ("7. Gaseous Exchange", "Stomata, Lenticels, Gill Structure in Fish, Tracheal System & Mammalian Lungs"),
        ("8. Respiration", "Aerobic & Anaerobic Respiration, Glycolysis, Krebs Cycle & Oxygen Debt"),
        ("9. Excretion and Homeostasis", "Plant Excretory Products, Human Skin, Kidney Nephron, Liver & Thermoregulation"),
        ("10. Classification (II)", "Kingdoms Monera, Protoctista, Fungi, Plantae, Animalia & Dichotomous Keys"),
        ("11. Ecology", "Ecosystems, Food Chains/Webs, Energy Flow, Population Estimation & Pollution"),
        ("12. Reproduction in Plants and Animals", "Mitosis, Meiosis, Pollination, Fertilization, Menstrual Cycle & STIs"),
        ("13. Growth and Development", "Seed Germination, Meristems, Metamorphosis in Insects & Hormones"),
        ("14. Genetics", "Mendel's Laws, Monohybrid Inheritance, Sex Linkage, Mutations & Genetic Engineering"),
        ("15. Evolution, Reception, Response & Coordination", "Origin of Life, Natural Selection, Tropisms, Nervous System, Eye, Ear & Skeleton"),
    ],
    "Chemistry": [
        ("1. Introduction to Chemistry", "States of Matter, Laboratory Apparatus, Bunsen Burner & Safety Rules"),
        ("2. Simple Classification of Substances", "Pure Substances, Separation of Mixtures & Kinetic Theory of Matter"),
        ("3. Acids, Bases and Indicators", "Plant Extracts, Commercial Indicators, Neutralization & pH Scale"),
        ("4. Air and Combustion", "Composition of Air, Active Part of Air, Rusting & Preparation of Oxygen"),
        ("5. Water and Hydrogen", "Reactions of Metals with Water, Preparation & Uses of Hydrogen"),
        ("6. Structure of the Atom and the Periodic Table", "Atomic Number, Mass Number, Isotopes, Electron Configuration & Periodic Trends"),
        ("7. Chemical Families: Patterns in Properties", "Alkali Metals, Alkaline Earth Metals, Halogens & Noble Gases"),
        ("8. Structure and Bonding", "Ionic, Covalent, Coordinate, Metallic & Hydrogen Bonding and Giant Structures"),
        ("9. Salts", "Preparation of Soluble & Insoluble Salts, Action of Heat & Solubility Rules"),
        ("10. Effect of Electric Current on Substances", "Conductors, Non-Conductors, Electrolytes & Electrolysis of Binary Compounds"),
        ("11. Carbon and Some of Its Compounds", "Allotropes of Carbon, Carbon(IV) Oxide, Carbon(II) Oxide & Solvay Process"),
        ("12. Gas Laws", "Boyle's Law, Charles' Law, Combined Gas Equation & Graham's Law of Diffusion"),
        ("13. The Mole: Formulae and Chemical Equations", "Relative Atomic Mass, Avogadro Constant, Empirical/Molecular Formulae & Titration"),
        ("14. Organic Chemistry (I) - Hydrocarbons", "Alkanes, Alkenes, Alkynes, Isomerism, Nomenclature & Chemical Reactions"),
        ("15. Nitrogen and Its Compounds", "Fractional Distillation of Liquid Air, Haber Process, Nitric(V) Acid & Nitrates"),
        ("16. Sulphur and Its Compounds", "Extraction of Sulphur (Frasch Process), Contact Process & Sulphuric(VI) Acid"),
        ("17. Chlorine and Its Compounds", "Laboratory Preparation of Chlorine, Bleaching Action & Hydrochloric Acid"),
        ("18. Acids, Bases and Salts (Further)", "Strength of Acids/Bases, Amphoterism, Complex Ions & Water Hardness"),
        ("19. Energy Changes in Chemical and Physical Processes", "Endothermic/Exothermic Reactions, Hess's Law, Enthalpy of Combustion & Neutralization"),
        ("20. Reaction Rates and Reversible Reactions", "Factors Affecting Reaction Rates, Chemical Equilibrium & Le Chatelier's Principle"),
        ("21. Electrochemistry, Metals & Radioactivity", "Redox, Electrochemical Cells, Extraction of Metals, Alkanols/Alkanoic Acids & Radioactivity"),
    ],
    "Physics": [
        ("1. Introduction to Physics", "Branches of Physics, Relation to Other Subjects & Laboratory Safety"),
        ("2. Measurement (I)", "SI Units, Length, Area, Volume, Mass, Density & Time"),
        ("3. Force", "Types of Forces, Mass vs Weight, Scalar & Vector Quantities and Surface Tension"),
        ("4. Pressure", "Pressure in Solids & Liquids, Atmospheric Pressure, Barometer & Hydraulic Press"),
        ("5. Particulate Nature of Matter", "Brownian Motion, States of Matter & Diffusion"),
        ("6. Thermal Expansion", "Expansion in Solids, Liquids & Gases, Bimetallic Strip & Anomalous Expansion of Water"),
        ("7. Heat Transfer", "Conduction, Convection, Radiation, Vacuum Flask & Greenhouse Effect"),
        ("8. Rectilinear Propagation of Light & Reflection", "Shadows, Eclipses, Pinhole Camera, Laws of Reflection & Periscope"),
        ("9. Electrostatics (I)", "Charging by Friction/Contact/Induction, Gold-Leaf Electroscope & Lightning Arrestor"),
        ("10. Cells and Simple Circuits", "Primary & Secondary Cells, Circuit Symbols, Current & Potential Difference"),
        ("11. Magnetism", "Properties of Magnets, Magnetic Field Patterns, Domain Theory & Magnetization"),
        ("12. Measurement (II)", "Vernier Callipers, Micrometer Screw Gauge & Estimation of Oil Molecule Size"),
        ("13. Turning Effect of a Force", "Moments, Principle of Moments, Parallel Forces & Couple"),
        ("14. Equilibrium and Centre of Gravity", "Centre of Gravity & States of Equilibrium (Stable, Unstable, Neutral)"),
        ("15. Reflection at Curved Surfaces", "Concave & Convex Mirrors, Ray Diagrams, Mirror Formula & Magnification"),
        ("16. Magnetic Effect of an Electric Current", "Right-Hand Grip Rule, Solenoid, Electromagnets, Electric Bell & DC Motor"),
        ("17. Hooke's Law", "Stretching of Springs, Spring Constant, Series/Parallel Springs & Elastic Limit"),
        ("18. Waves (I)", "Transverse & Longitudinal Waves, Wavelength, Frequency, Period & Wave Equation"),
        ("19. Sound", "Production & Propagation of Sound, Speed of Sound, Echoes & Factors Affecting Speed"),
        ("20. Fluid Flow", "Streamline vs Turbulent Flow, Equation of Continuity & Bernoulli's Principle"),
        ("21. Linear Motion", "Speed, Velocity, Acceleration, Motion Graphs & Equations of Linear Motion"),
        ("22. Refraction of Light", "Laws of Refraction, Refractive Index, Total Internal Reflection & Optical Fibres"),
        ("23. Newton's Laws of Motion", "Inertia, Momentum, Impulse, Conservation of Momentum & Friction"),
        ("24. Work, Energy, Power and Machines", "Kinetic & Potential Energy, Conservation of Energy, Efficiency, Levers & Pulleys"),
        ("25. Current Electricity (II)", "Ohm's Law, Resistance, Resistors in Series/Parallel, EMF & Internal Resistance"),
        ("26. Waves (II)", "Reflection, Refraction, Diffraction & Interference of Water Waves"),
        ("27. Electrostatics (II)", "Electric Field Patterns, Charge Distribution, Capacitors & Capacitance"),
        ("28. Heating Effect of an Electric Current", "Joule's Law, Electrical Power, Domestic Wiring, Fuses & Circuit Breakers"),
        ("29. Quantity of Heat", "Heat Capacity, Specific Heat Capacity, Latent Heat of Fusion & Vaporization"),
        ("30. Gas Laws", "Boyle's Law, Charles' Law, Pressure Law & Kinetic Theory of Gases"),
        ("31. Thin Lenses", "Converging & Diverging Lenses, Ray Diagrams, Lens Formula & Optical Instruments"),
        ("32. Uniform Circular Motion", "Angular Velocity, Centripetal Acceleration/Force, Banked Tracks & Centrifuge"),
        ("33. Floating and Sinking", "Archimedes' Principle, Law of Flotation, Hydrometer & Submarines"),
        ("34. Electromagnetic Spectrum", "Radio Waves, Microwaves, Infrared, Visible Light, UV, X-Rays & Gamma Rays"),
        ("35. Electromagnetic Induction", "Faraday's & Lenz's Laws, AC/DC Generators, Transformers & Power Transmission"),
        ("36. Mains Electricity & Electronics", "Domestic Ring Main, Semiconductors, Diodes, Rectification & Logic Gates"),
        ("37. Cathode Rays, X-Rays & Photoelectric Effect", "CRO, X-Ray Tube, Work Function, Planck's Constant & Einstein's Photoelectric Equation"),
        ("38. Radioactivity", "Alpha, Beta & Gamma Decay, Half-Life, Nuclear Fission/Fusion & Radiation Safety"),
    ],
    "Business Studies": [
        ("1. Introduction to Business Studies", "Meaning, Scope & Importance of Business Studies in Society"),
        ("2. Business and Its Environment", "Internal & External Business Environments and Impact on Operations"),
        ("3. Satisfaction of Human Wants", "Characteristics of Human Wants, Goods & Services, Scarcity, Choice & Opportunity Cost"),
        ("4. Production", "Direct & Indirect Production, Levels of Production, Factors of Production & Division of Labour"),
        ("5. Entrepreneurship", "Role of Entrepreneurs, Entrepreneurial Traits, Business Ideas, Opportunities & Business Plan"),
        ("6. The Office", "Functions of an Office, Office Layout, Office Equipment, Staff Roles & Office Etiquette"),
        ("7. Home Trade", "Retail & Wholesale Trade, Documents Used in Home Trade & Means of Payment"),
        ("8. Forms of Business Units", "Sole Proprietorships, Partnerships, Cooperatives, Limited Companies & Public Corporations"),
        ("9. Government and Business", "Reasons for Government Involvement, Methods of Regulation & Consumer Protection"),
        ("10. Transport", "Elements of Transport, Modes of Transport (Land, Water, Air, Pipeline) & Containerization"),
        ("11. Communication", "Forms & Means of Communication, Barriers to Effective Communication & Modern Trends"),
        ("12. Warehousing", "Importance of Warehousing, Essentials of a Warehouse & Types of Warehouses"),
        ("13. Insurance", "Principles of Insurance, Classes of Insurance (Life & General) & Claim Procedures"),
        ("14. Product Promotion", "Methods of Product Promotion, Advertising Media, Sales Promotion & Personal Selling"),
        ("15. Demand and Supply", "Laws of Demand & Supply, Determinants, Shifts vs Movements & Equilibrium Price"),
        ("16. Size and Location of a Firm", "Factors Determining Size of Firm, Location, Localization & Delocalization of Firms"),
        ("17. Product Markets", "Perfect Competition, Monopoly, Monopolistic Competition & Oligopoly"),
        ("18. Chain of Distribution", "Channels of Distribution for Local & Imported Goods and Role of Intermediaries"),
        ("19. National Income", "Circular Flow of Income, Approaches to Measuring National Income (GDP/GNP) & Per Capita Income"),
        ("20. Population and Employment", "Population Growth, Demographic Transition, Unemployment Types & Remedies"),
        ("21. Net Worth of a Business", "Basic Accounting Equation (Assets = Capital + Liabilities) & Simple Balance Sheet"),
        ("22. Business Transactions", "Cash & Credit Transactions and Effects of Transactions on the Balance Sheet"),
        ("23. The Ledger", "Rules of Debit & Credit, Posting to General/Subsidiary Ledgers & Balancing Ledger Accounts"),
        ("24. The Cash Book", "Single-Column, Two-Column, Three-Column & Petty Cash Books and Contra Entries"),
        ("25. Source Documents and Books of Original Entry", "Invoices, Receipts, Credit/Debit Notes, Sales/Purchases Journals & Returns Journals"),
        ("26. Financial Statements", "Trading, Profit and Loss Account, Statement of Financial Position & Financial Ratios"),
        ("27. Money and Banking", "Evolution & Functions of Money, Commercial Banks, Central Bank of Kenya & Mobile FinTech"),
        ("28. Public Finance", "Sources of Public Revenue, Principles of Taxation, Types of Taxes & Government Expenditure"),
        ("29. Inflation", "Meaning, Types & Causes of Inflation, Effects on the Economy & Control Measures"),
        ("30. International Trade", "Advantages & Disadvantages of International Trade, Balance of Trade/Payments & Terms of Trade"),
        ("31. Economic Development and Planning", "Economic Growth vs Development, Characteristics of Developing Countries & Development Planning"),
        ("32. Emerging Issues and Trends in Business", "E-Commerce, Globalisation, Business Ethics, Corporate Social Responsibility & Environmental Issues"),
        ("33. Financial Markets and Capital Raising", "Nairobi Securities Exchange (NSE), Shares, Debentures & Capital Market Authority"),
        ("34. Business Ethics, Governance and Consumer Rights", "Ethical Practices, Statutory Regulations, KEBS Standards & Consumer Dispute Resolution"),
    ],
    "History and Government": [
        ("1. Introduction to History and Government", "Meaning, Sources of Information & Importance of Studying History and Government"),
        ("2. Early Man", "Origin of Man, Evolution Stages & Cultural/Economic Practices in Stone Age"),
        ("3. Development of Agriculture", "Early Agriculture in Mesopotamia, Egypt, Agrarian Revolution & Food Security in Africa"),
        ("4. The Peoples of Kenya up to the 19th Century", "Migration, Settlement & Interaction of Bantu, Nilotes and Cushites"),
        ("5. Social, Economic & Political Organization of Kenyan Societies", "Organization of Agikuyu, Ameru, Akamba, Luo, Nandi, Maasai, Borana & Somali"),
        ("6. Contacts Between East Africa & Outside World up to 19th Century", "Early Visitors, Indian Ocean Trade, Swahili Civilization & Spread of Islam/Christianity"),
        ("7. Citizenship", "Acquisition & Revocation of Kenyan Citizenship, Rights, Freedoms & Responsibilities"),
        ("8. National Integration", "Meaning, Factors Promoting & Limiting National Unity and Peaceful Conflict Resolution"),
        ("9. Trade", "Local, Regional (Trans-Saharan) & International (Trans-Atlantic) Trade"),
        ("10. Development of Transport and Communication", "Traditional & Modern Forms of Transport and Impact of Telecommunication"),
        ("11. Development of Industry", "Early Metals, Industrial Revolution in Britain/Europe & Industrialization in Third World"),
        ("12. Urbanization", "Early Urban Centres (Cairo, Meroe, Kilwa), Modern Cities (Nairobi, Johannesburg) & Challenges"),
        ("13. Social, Economic & Political Organization of African Societies (19th C)", "The Baganda, Asante and Shona Kingdoms"),
        ("14. Constitutions and Constitution Making", "Types of Constitutions, Independence Constitution & Constitutional Amendments in Kenya"),
        ("15. Democracy and Human Rights", "Principles of Democracy, UN Charter on Human Rights & Kenya Bill of Rights"),
        ("16. European Invasion of Africa and the Process of Colonization", "Scramble & Partition, Berlin Conference (1884-85) & African Reactions"),
        ("17. Establishment of Colonial Rule in Kenya", "IBEACo, Maasai Agreements, Nandi Resistance & Colonial Administration"),
        ("18. Colonial Administration", "Indirect Rule (British in Kenya/Nigeria), Direct Rule (Zimbabwe) & Assimilation (Senegal)"),
        ("19. Social and Economic Developments During Colonial Period in Kenya", "Uganda Railway, Settler Farming, Land Policies, Education & Health"),
        ("20. Political Developments and Struggle for Independence in Kenya (1919-1963)", "Early Political Associations, KAU, Mau Mau Movement, Lancaster Conferences & Independence"),
        ("21. Rise of African Nationalism", "Nationalism in Ghana, Mozambique and South Africa"),
        ("22. Lives and Contributions of Kenyan Leaders", "Jomo Kenyatta, Tom Mboya, Ronald Ngala, Oginga Odinga, Daniel arap Moi & Wangari Maathai"),
        ("23. The Formation, Structure and Functions of the Government of Kenya", "IEBC, Legislature, Executive, Judiciary & National Security Organs"),
        ("24. World Wars", "Causes, Course & Results of World War I (1914-1918) and World War II (1939-1945)"),
        ("25. International Relations", "United Nations (UN), Commonwealth, Non-Aligned Movement & Cold War"),
        ("26. Co-operation in Africa", "Pan-Africanism, OAU, African Union (AU), EAC, ECOWAS & COMESA"),
        ("27. National Philosophies (Kenya)", "African Socialism, Harambee and Nyayoism"),
        ("28. Social, Economic & Political Developments & Challenges in Kenya Since 1963", "Multi-Party Politics, Land Issues, Education, Health & Economic Reforms"),
        ("29. Social, Economic & Political Developments & Challenges in Africa Since Independence", "Case Studies of DRC and Tanzania"),
        ("30. Devolved Government & Public Revenue and Expenditure in Kenya", "County Governments, Commission on Revenue Allocation & National Budget Process"),
    ],
    "Geography": [
        ("1. Introduction to Geography", "Definition, Branches (Physical & Human) & Relationship with Other Disciplines"),
        ("2. The Earth and the Solar System", "Origin of Solar System, Shape, Rotation, Revolution & Structure of the Earth"),
        ("3. Weather", "Elements of Weather, Weather Station Instruments, Cloud Types & Weather Forecasting"),
        ("4. Statistical Methods (I & II)", "Data Collection, Simple/Comparative Bar Graphs, Pie Charts & Divided Rectangles"),
        ("5. Maps and Map Work", "Types of Maps, Marginal Information, Grid References, Bearings, Distance & Area"),
        ("6. Field Work", "Types of Field Work, Preparation, Data Collection Methods & Report Writing"),
        ("7. Minerals and Rocks", "Characteristics of Minerals & Classification of Igneous, Sedimentary and Metamorphic Rocks"),
        ("8. Mining", "Factors Influencing Mining, Methods of Mining & Case Studies (Trona, Gold, Diamond, Petroleum)"),
        ("9. Internal Land Forming Processes", "Earth Movements, Folding, Faulting, Vulcanicity & Earthquakes"),
        ("10. Photograph Work", "Ground, Aerial & Satellite Photographs, Parts of a Photograph & Interpretation"),
        ("11. Climate", "Factors Influencing Climate, Climatic Regions of Kenya & World Climatic Zones"),
        ("12. Vegetation", "Factors Influencing Vegetation, Vegetation Zones of Kenya & World Biomes"),
        ("13. Forestry", "Types of Forests, Importance of Forestry, Deforestation & Forest Conservation in Kenya/Canada"),
        ("14. External Land Forming Processes: Weathering & Mass Wasting", "Mechanical, Chemical & Biological Weathering and Types of Mass Movement"),
        ("15. The Hydrological Cycle & Action of Rivers", "River Erosion, Transportation, Deposition, River Profiles & Drainage Patterns"),
        ("16. Lakes", "Formation of Lakes (Tectonic, Volcanic, Glacial, Man-Made) & Economic Significance"),
        ("17. Oceans, Seas and Their Coasts", "Wave Erosion & Deposition, Coastal Landforms & Coral Reefs"),
        ("18. Action of Wind and Water in Arid Areas", "Desert Landforms Produced by Wind & Water Erosion and Deposition"),
        ("19. Underground Water & Karst Scenery", "Water Table, Aquifers, Springs, Artesian Basins & Limestone Caves"),
        ("20. Glaciation", "Glacial Erosion & Deposition Landforms in Highland and Lowland Areas"),
        ("21. Soil", "Soil Formation, Soil Profile, Soil Catena, Soil Erosion & Soil Conservation"),
        ("22. Agriculture", "Subsistence & Plantation Farming, Tea, Coffee, Wheat, Maize, Dairy & Beef Farming"),
        ("23. Land Reclamation and Rehabilitation", "Mwea Tebere, Perkerra Irrigation Schemes & Zuyder Zee Project in Netherlands"),
        ("24. Fishing", "Fishing Grounds, Methods of Fishing & Fishing in Kenya, Uganda, Tanzania and Japan"),
        ("25. Wildlife and Tourism", "National Parks/Reserves, Human-Wildlife Conflict & Eco-Tourism in Kenya/Switzerland"),
        ("26. Energy", "Renewable & Non-Renewable Energy Sources, HEP Projects (Seven Forks) & Energy Crisis"),
        ("27. Industry", "Factors for Industrial Location, Jua Kali Sector & Industrialization in Kenya, Ruhr & Japan"),
        ("28. Transport, Communication, Trade, Population, Settlement & Management", "Roads/Railways/Ports, Regional Trade Blocs, Demographic Trends, Urbanization & Pollution"),
    ],
    "Agriculture": [
        ("1. Introduction to Agriculture", "Definition, Branches of Agriculture, Farming Systems & Role in Kenya's Economy"),
        ("2. Factors Influencing Agriculture", "Human, Biotic, Climatic & Edaphic (Soil) Factors"),
        ("3. Farm Tools and Equipment", "Garden, Workshop, Livestock & Masonry Tools and Maintenance Practices"),
        ("4. Crop Production (I) - Land Preparation", "Land Clearing, Primary & Secondary Cultivation and Tertiary Operations"),
        ("5. Water Supply, Irrigation and Drainage", "Sources of Farm Water, Water Treatment, Surface/Overhead/Drip Irrigation & Drainage"),
        ("6. Soil Fertility (I) - Organic Manures", "Green Manure, Farmyard Manure & Compost Manure Preparation"),
        ("7. Livestock Production (I) - Common Breeds", "Indigenous & Exotic Breeds of Cattle, Sheep, Goats, Pigs, Poultry & Rabbits"),
        ("8. Agricultural Economics (I) - Basic Concepts", "Scarcity, Preference & Choice, Opportunity Cost & Farm Records"),
        ("9. Soil Fertility (II) - Inorganic Fertilizers", "Macro & Micro Nutrients, Straight & Compound Fertilizers and Fertilizer Application"),
        ("10. Crop Production (II) - Planting", "Seeds vs Vegetative Materials, Seed Selection, Dormancy Breaking & Spacing"),
        ("11. Crop Production (III) - Nursery Practices", "Seedbed Preparation, Pricking Out, Hardening Off & Grafting/Budding/Layering"),
        ("12. Crop Production (IV) - Field Practices", "Crop Rotation, Mulching, Thinning, Gapping, Pruning, Staking & Harvesting"),
        ("13. Crop Production (V) - Vegetables", "Production of Tomatoes, Cabbages, Carrots & Onions"),
        ("14. Livestock Health (I) - Introduction", "Signs of Good & Ill Health, Predisposing Factors & Disease Control Measures"),
        ("15. Livestock Health (II) - Parasites", "Life Cycles, Effects & Control of External (Ticks, Tsetse) and Internal Parasites"),
        ("16. Livestock Production (II) - Nutrition", "Components of Feed, Digestive Systems of Ruminants vs Non-Ruminants & Rationing"),
        ("17. Livestock Production (III) - Selection and Breeding", "Heritability, Selection Methods, Breeding Systems & Artificial Insemination"),
        ("18. Livestock Production (IV) - Livestock Rearing Practices", "Routine Management: Dehorning, Castration, Docking, Milking & Apiculture/Fish Farming"),
        ("19. Farm Structures", "Siting, Construction Materials, Fences, Cattle Dips, Spray Races & Stores"),
        ("20. Agricultural Economics (II) - Land Tenure and Reform", "Land Ownership Systems, Land Adjudication, Consolidation & Registration"),
        ("21. Soil and Water Conservation", "Types of Soil Erosion, Cultural & Structural Conservation Measures & Water Harvesting"),
        ("22. Weeds and Weed Control", "Identification of Common Weeds, Harmful Effects & Mechanical/Chemical/Biological Control"),
        ("23. Crop Pests and Diseases", "Classification of Pests & Diseases, Damage Caused & Integrated Pest Management"),
        ("24. Crop Production (VI) - Field Practices (II)", "Production of Maize, Beans, Sorghum, Millet & Root Crops"),
        ("25. Forage Crops", "Pasture Establishment, Grazing Systems & Fodder Conservation (Hay & Silage)"),
        ("26. Livestock Health (III) - Diseases", "Protozoan, Bacterial, Viral & Nutritional Livestock Diseases"),
        ("27. Livestock Production (V) - Poultry", "Deep Litter, Fold & Battery Cage Systems, Incubation, Brooding & Egg Marketing"),
        ("28. Livestock Production (VI) - Cattle", "Calf Rearing, Milk Secretion, Clean Milk Production & Mastitis Control"),
        ("29. Farm Power and Machinery", "Sources of Farm Power, Tractor Systems, Tractor-Drawn Implements & Maintenance"),
        ("30. Agricultural Economics (III) - Production Economics", "Law of Diminishing Returns, Production Functions, Farm Budgeting & Gross Margin"),
        ("31. Agricultural Economics (IV) - Farm Accounts, Marketing & Agroforestry", "Balance Sheet, Profit & Loss Account, Marketing Boards, Cooperatives & Agroforestry"),
    ],
    "CRE": [
        ("1. Meaning of Christian Religious Education", "Importance of CRE & The Bible as the Word of God (Versions & Translations)"),
        ("2. Creation and the Fall of Human Beings", "Biblical Accounts of Creation, Stewardship, Origin of Sin & Consequences"),
        ("3. Faith and God's Promises: Abraham", "Call of Abraham, Covenant Ceremonies & Relevance of Faith to Christians"),
        ("4. Sinai Covenant: Moses", "Call of Moses, Ten Plagues, Exodus, Making & Breaking of Sinai Covenant"),
        ("5. Leadership in Israel: David and Solomon", "Reasons for Kingship, Achievements & Failures of Saul, David and Solomon"),
        ("6. Loyalty to God: Elijah", "Idolatry in Israel, Mount Carmel Contest & Corruption/Injustice"),
        ("7. Selected Aspects in African Religious Heritage", "African Concept of God, Spirits, Ancestors, Worship & Moral Values"),
        ("8. African Moral and Cultural Values", "Rites of Passage (Birth, Initiation, Marriage, Death) & Community Kinship"),
        ("9. Old Testament Prophecies About the Messiah", "Prophecies of Isaiah, Jeremiah, Micah, Nathan & Psalmist and John the Baptist"),
        ("10. The Infancy and Early Life of Jesus", "Annunciation, Birth of Jesus, Dedication & Boy Jesus in the Temple"),
        ("11. The Galilean Ministry", "Baptism, Temptations, Rejection at Nazareth, Calling Disciples & Sermon on the Plain"),
        ("12. Some Works and Teachings of Jesus", "Miracles of Jesus (Healing, Nature, Raising the Dead) & Parables of the Kingdom"),
        ("13. The Journey to Jerusalem", "Duties of Discipleship, Parables of Lost/Wealth & Blind Bartimaeus"),
        ("14. Jesus' Ministry in Jerusalem", "Triumphant Entry, Cleansing the Temple, Conflicts with Jewish Leaders & Eschatology"),
        ("15. The Passion, Death and Resurrection of Jesus", "Last Supper, Gethsemane, Trials, Crucifixion, Burial & Resurrection Appearances"),
        ("16. The Gifts of the Holy Spirit", "Day of Pentecost, Peter's Message, Teaching on Spiritual Gifts & Fruit of the Spirit"),
        ("17. Unity of Believers", "New Testament Metaphors (Body of Christ, Vine & Branches, Bride) & Ecumenism"),
        ("18. Selected Old Testament Prophets and Their Teachings", "Role of Prophets in Israel & True vs False Prophets"),
        ("19. Amos", "Historical Background, Call of Amos, Visions, Social Justice & Day of the Lord"),
        ("20. Jeremiah", "Call of Jeremiah, Temple Sermon, Symbolic Acts, Suffering & New Covenant"),
        ("21. Nehemiah", "Background, Rebuilding the Wall of Jerusalem, Dedication & Reforms"),
        ("22. Introduction to Christian Ethics", "Bases of Christian Ethics, Conscience & Moral Decision Making"),
        ("23. Christian Approaches to Human Sexuality, Marriage and Family", "Responsible Sexuality, Courtship, Christian Marriage & Family Challenges"),
        ("24. Christian Approaches to Work", "Biblical Teaching on Work, Professional Ethics, Child Labour & Unemployment"),
        ("25. Christian Approaches to Leisure", "Meaning of Leisure, Traditional vs Modern Leisure & Drug/Substance Abuse"),
        ("26. Christian Approaches to Wealth, Money, Poverty, Law, Order, Justice & Science", "Stewardship of Wealth, Bribery/Corruption, Rule of Law & Bioethics/Environment"),
    ],
    "Computer Studies": [
        ("1. Introduction to Computers", "Definition, Parts of a Computer, Classification, Generations & Computer Lab Safety"),
        ("2. Computer Systems", "Input, Processing (CPU), Output, Primary/Secondary Storage & Hardware/Software Selection"),
        ("3. Operating Systems (OS)", "Functions & Types of OS, Disk Management & File/Folder Organization"),
        ("4. Word Processors", "Creating, Editing, Formatting Documents, Tables, Mail Merge & Printing"),
        ("5. Spreadsheets", "Cell Referencing, Formulas, Built-in Functions, Data Sorting/Filtering & Charts"),
        ("6. Databases", "Database Models, Designing Tables, Primary Keys, Queries, Forms & Reports"),
        ("7. Desktop Publishing (DTP)", "DTP Software, Page Layout, Master Pages, Typography & Graphic Manipulation"),
        ("8. Internet and E-Mail", "Internet Connectivity, Web Browsers, Search Engines, E-Mail & Internet Ethics"),
        ("9. Data Security and Controls", "Data Threats (Viruses, Hacking), Security Controls, Privacy & Cyber Laws"),
        ("10. Data Representation in a Computer", "Number Systems (Binary, Octal, Hexadecimal), Conversions & Binary Arithmetic"),
        ("11. Data Processing", "Data Processing Cycle, Modes (Batch, Online, Real-Time) & File Organization Methods"),
        ("12. Elementary Programming Principles", "Programming Levels, Algorithm Design (Pseudocode & Flowcharts) & Control Structures"),
        ("13. Systems Development", "System Development Life Cycle (SDLC), Fact-Finding, System Design & Implementation"),
        ("14. Introduction to Networking and Data Communication", "Network Types (LAN/MAN/WAN), Transmission Media, Topologies & Network Devices"),
        ("15. Application Areas of ICT", "ICT in Finance, Retail, Education, Health, Transport, Industry & E-Government"),
        ("16. Impact of ICT on Society", "Employment, Automated Production, Health Issues, Environmental & Cultural Effects"),
        ("17. Career Opportunities in ICT", "ICT Roles, Educational Pathways & Emerging Trends (AI, Cloud Computing, IoT)"),
    ],
    "Home Science": [
        ("1. Introduction to Home Science", "Meaning, Importance & Career Opportunities in Home Science"),
        ("2. Personal Hygiene", "Care of Skin, Hair, Hands, Feet, Teeth & Good Grooming in Adolescence"),
        ("3. Safety in the Home and First Aid", "Common Home Accidents, Prevention & First Aid Kit Management"),
        ("4. Housing the Family", "Types of Houses, Methods of Providing Family Shelter & Choosing a House"),
        ("5. Care of the Home", "Cleaning Equipment & Materials, Daily/Weekly/Special Cleaning & Refuse Disposal"),
        ("6. Kitchen Equipment", "Small & Large Kitchen Equipment, Selection, Care & Storage"),
        ("7. Food Hygiene", "Food Spoilage, Food Poisoning, Hygienic Food Handling & Kitchen Sanitation"),
        ("8. Methods of Cooking", "Moist Heat (Boiling, Steaming, Stewing) & Dry Heat (Baking, Roasting, Frying)"),
        ("9. Textile Fibres", "Classification, Properties & Identification of Natural and Man-Made Fibres"),
        ("10. Sewing Tools and Equipment", "Choice, Use & Care of Needlework Tools and Parts of a Sewing Machine"),
        ("11. Stitches", "Temporary, Joining, Neatening & Decorative Stitches"),
        ("12. Environmental Hygiene", "Drainage Systems, Sanitation & Control of Communicable Diseases"),
        ("13. Laundry Equipment and Agents", "Washing/Drying/Ironing Equipment, Soaps, Detergents & Stain Removers"),
        ("14. Laundry Processes", "Sorting, Mending, Soaking, Washing, Rinsing, Drying, Ironing & Storage"),
        ("15. Repair of Clothes and Household Articles", "Darning, Patching & Fixing Fasteners"),
        ("16. Laundering Different Fabrics", "Care of Cotton, Wool, Silk, Nylon, Polyester & Acrylic Garments"),
        ("17. Food Nutrients and Nutritional Disorders", "Proteins, Carbohydrates, Lipids, Vitamins, Minerals & Deficiency Diseases"),
        ("18. Seams", "Open, French, Overlaid & Double-Stitched Seams"),
        ("19. Patterns and Garment Construction", "Body Measurements, Commercial Patterns, Laying Out & Cutting"),
        ("20. Control of Fullness", "Gathers, Pleats, Darts, Tucks & Shirring"),
        ("21. Meal Planning and Management", "Balanced Meals for Special Groups (Infants, Adolescents, Pregnant, Elderly, Invalids)"),
        ("22. Maternal Child Health Care", "Safe Parenthood, Antenatal/Postnatal Care, Immunization & Breastfeeding"),
        ("23. Child Immunization and Habit Training", "KEPI Immunization Schedule, Weaning & Child Development"),
        ("24. Flour Mixtures and Raising Agents", "Types of Flour, Raising Agents & Making Cakes, Pastries and Bread"),
        ("25. Pockets, Collars, Cuffs, Sleeves, Openings & Fastenings", "Construction & Attachment of Garment Components"),
        ("26. Care of the Sick at Home", "Home-Based Care, Diet & Hygiene for Convalescents"),
        ("27. Ventilation, Fuels in the Home & Lighting", "Natural/Artificial Ventilation, Energy Conservation & Lighting Systems"),
        ("28. Soft Furnishings, Food Preservation & Consumer Protection", "Colour Schemes, Flower Arrangement, Food Preservation Methods & Consumer Rights"),
    ],
    "English": [
        ("1. Listening and Speaking: Oral Literature", "Oral Narratives, Songs, Proverbs, Riddles & Performance Techniques"),
        ("2. Listening and Speaking: Etiquette & Speech", "Pronunciation, Stress, Intonation, Polite Language, Debates & Interviews"),
        ("3. Reading: Comprehension & Summary", "Skimming, Scanning, Intensive Reading, Inferential Skills & Note-Making"),
        ("4. Grammar: Nouns, Pronouns & Determiners", "Classification of Nouns, Case, Relative/Reflexive Pronouns & Articles"),
        ("5. Grammar: Verbs, Tenses & Aspect", "Transitive/Intransitive Verbs, Regular/Irregular Verbs, Active & Passive Voice"),
        ("6. Grammar: Adjectives, Adverbs & Prepositions", "Order of Adjectives, Degrees of Comparison, Adverbials & Prepositional Phrases"),
        ("7. Grammar: Clauses, Sentences & Direct/Indirect Speech", "Simple, Compound & Complex Sentences, Conditionals & Reported Speech"),
        ("8. Writing: Creative & Imaginative Composition", "Narrative, Descriptive, Expository & Argumentative Essays"),
        ("9. Writing: Functional Writing", "Formal/Informal Letters, CVs, Minutes, Reports, Memos, Speeches & Book Reviews"),
        ("10. Literature: Set Books & Poetry", "Analysis of Set Novels, Plays, Short Stories & Poetic Devices"),
    ],
    "Kiswahili": [
        ("1. Kusikiliza na Kuzungumza: Matamshi na Maamkuzi", "Sauti za Kiswahili, Silabi, Shadda, Kiimbo na Adabu za Mazungumzo"),
        ("2. Kusikiliza na Kuzungumza: Mazungumzo Rasmi", "Hotuba, Mahojiano, Mijadala, Mawaidha na Utungaji wa Papo kwa Hapo"),
        ("3. Kusoma: Ufahamu na Ufupisho", "Kusoma kwa Kina, Kutambua Mawazo Makuu, Msamiati na Kuandika Muhtasari"),
        ("4. Sarufi: Aina za Maneno (I)", "Nomino, Vivumishi, Vitenzi na Vielezi katika Sentensi"),
        ("5. Sarufi: Aina za Maneno (II) na Ngeli", "Viwakilishi, Viunganishi, Vihusishi, Vihisishi na Upatanisho wa Kisarufi"),
        ("6. Sarufi: Nyakati, Hali na Mnyambuliko wa Vitenzi", "Kauli za Vitenzi (Kutenda, Kutendea, Kutendwa) na Ukanushaji"),
        ("7. Sarufi: Sentensi na Uchanganuzi", "Sentensi Sahili, Ambatanishi na Changamano; Usemi Halisi na Taarifa"),
        ("8. Kuandika: Insha za Kiubunifu", "Insha za Masimulizi, Maelezo, Mdokezo na Methali"),
        ("9. Kuandika: Insha za Kiuamilifu", "Barua Rasmi, Barua za Kirafiki, Ripoti, Kumbukumbu, Tahakiki na Wasifu"),
        ("10. Fasihi Simulizi na Fasihi Andishi", "Uchambuzi wa Riwaya, Tamthilia, Hadithi Fupi, Ushairi na Tanzu za Fasihi Simulizi"),
    ],
}

# ==============================================================================
# 4. FALLBACK SUBJECT TEMPLATES & DATABASE SEEDER ENGINE
# ==============================================================================
FALLBACK_TOPIC_TEMPLATES = {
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
        ("Grammar in Use", "Word Classes: Nouns, Pronouns, Verbs, Tenses & Clauses"),
        ("Writing", "Functional Writing: Letters, Reports, Minutes & Creative Essays"),
    ],
    "kiswahili": [
        ("Kusikiliza na Kuzungumza", "Matamshi Bora, Maamkuzi na Fasihi Simulizi"),
        ("Kusoma", "Kusoma kwa Ufahamu, Ufupisho na Uchambuzi wa Kifasihi"),
        ("Sarufi", "Aina za Maneno, Ngeli, Nyakati na Uundaji wa Sentensi"),
        ("Kuandika", "Insha za Kiubunifu na Insha za Kiuamilifu"),
    ],
    "science": [
        ("Scientific Investigation", "Laboratory Safety, Apparatus & Measurement Skills"),
        ("Living Things & Environment", "Classification of Plants & Animals and Body Systems"),
        ("Matter & Chemical Reactions", "States of Matter, Mixtures, Elements, Acids & Bases"),
        ("Force, Energy & Machines", "Forms of Energy, Light, Sound, Electricity & Magnetism"),
        ("Environment & Conservation", "Pollution Control, Climate Change & Biodiversity"),
    ],
    "religion": [
        ("Creation and Sacred Scriptures", "Origin of Creation, Stewardship & Authority of Sacred Texts"),
        ("Faith, Prophets and Founders", "Covenants, Prophetic Teachings & Early Religious Communities"),
        ("Worship and Moral Living", "Prayer, Sacraments/Pillars, Festivals & Moral Values"),
        ("Contemporary Moral Issues", "Integrity, Family Life, Responsible Media & Peacebuilding"),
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
    if any(k in s for k in ["cre", "ire", "hre", "relig"]):
        return "religion"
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
    all_entries = []

    # 1. All CBC / CBE Grades (PP1 -> Grade 12) using KICD Rationalized Designs
    for grade, subjects in CBC_LEVEL_SUBJECT_MAP.items():
        for subj in subjects:
            if subj in KICD_RATIONALIZED_STRANDS:
                topics = KICD_RATIONALIZED_STRANDS[subj]
            else:
                bucket = _classify_subject_bucket(subj)
                topics = FALLBACK_TOPIC_TEMPLATES[bucket]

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

    # 2. All 8-4-4 Primary Classes (Standard 1-8)
    for i in range(1, 9):
        std_name = f"Standard {i}"
        for subj in EIGHT_FOUR_FOUR_PRIMARY_SUBJECTS:
            bucket = _classify_subject_bucket(subj)
            topics = FALLBACK_TOPIC_TEMPLATES[bucket]
            cb1, cb2, cb3 = _build_coursebooks("8-4-4", std_name, subj)

            for topic, sub_topic in topics:
                all_entries.append({
                    "curriculum": "8-4-4",
                    "grade": std_name,
                    "learning_area": subj,
                    "strand": topic,
                    "sub_strand": sub_topic,
                    "learning_outcomes": (
                        f"By the end of the lesson, the learner should be able to:\n"
                        f"a) state and explain key concepts under {sub_topic.lower()},\n"
                        f"b) work out examples and exercises on {sub_topic.lower()},\n"
                        f"c) apply knowledge of {sub_topic.lower()} in daily life."
                    ),
                    "key_inquiry_q": f"What are the main ideas and uses of {sub_topic.lower()}?",
                    "learning_experiences": (
                        f"Teacher explains {sub_topic.lower()} using wall charts and real objects; "
                        f"learners answer oral questions and complete written exercises."
                    ),
                    "core_comp_values_pcis": "",
                    "learning_resources": f"Chalkboard, wall charts, realia, {cb1}",
                    "coursebook_1": cb1,
                    "coursebook_2": cb2,
                    "coursebook_3": cb3,
                    "assessment_methods": "Oral questions, written exercise, homework",
                })

    # 3. All 8-4-4 Secondary Forms (Form 1-4) with Complete KCSE Topic Lists
    for i in range(1, 5):
        form_name = f"Form {i}"
        for subj in EIGHT_FOUR_FOUR_SECONDARY_SUBJECTS:
            if subj in KCSE_TOPICS_BY_SUBJECT:
                topics = KCSE_TOPICS_BY_SUBJECT[subj]
            else:
                bucket = _classify_subject_bucket(subj)
                topics = FALLBACK_TOPIC_TEMPLATES[bucket]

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
                        f"a) define and explain key concepts under {sub_topic.lower()},\n"
                        f"b) solve structured problems and illustrate principles on {sub_topic.lower()},\n"
                        f"c) apply knowledge of {sub_topic.lower()} in KCSE examination and real-life contexts."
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
    Populates and updates cbe_curriculum_bank across ALL grades (PP1-Grade 12 & Std 1-Form 4)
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
            DO UPDATE SET
                learning_outcomes = EXCLUDED.learning_outcomes,
                key_inquiry_q = EXCLUDED.key_inquiry_q,
                learning_experiences = EXCLUDED.learning_experiences,
                core_comp_values_pcis = EXCLUDED.core_comp_values_pcis,
                learning_resources = EXCLUDED.learning_resources,
                coursebook_1 = EXCLUDED.coursebook_1,
                coursebook_2 = EXCLUDED.coursebook_2,
                coursebook_3 = EXCLUDED.coursebook_3,
                assessment_methods = EXCLUDED.assessment_methods;
            """,
            rows,
            page_size=500,
        )
    conn.commit()
