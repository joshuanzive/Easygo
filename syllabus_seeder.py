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

# ==============================================================================
# 2. CBC / CBE CLASS-SPECIFIC STRANDS & SUB-STRANDS (ISOLATED PER GRADE)
# ==============================================================================
CBC_COURSEBOOKS = {
    "Mathematics": ("KLB Top Scholar Mathematics", "Moran Mentor Mathematics", "Longhorn Champion Mathematics"),
    "Core Mathematics": ("KLB Senior School Core Mathematics", "Moran Senior Mathematics", "Oxford Senior Mathematics"),
    "Essential Mathematics": ("KLB Essential Mathematics", "Moran Essential Mathematics", "Longhorn Essential Mathematics"),
    "English": ("KLB Skills in English", "Moran Excelling in English", "Oxford Head Start English"),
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

CBC_SPECIFIC_SYLLABUS = {
    ("Grade 7", "Integrated Science"): [
        ("1.0 Scientific Investigation", "1.1 Introduction to Integrated Science"),
        ("1.0 Scientific Investigation", "1.2 Laboratory Safety and Apparatus"),
        ("1.0 Scientific Investigation", "1.3 Basic Science Skills & SI Units"),
        ("2.0 Mixtures, Elements and Compounds", "2.1 Mixtures and Methods of Separation"),
        ("2.0 Mixtures, Elements and Compounds", "2.2 Acids, Bases and Indicators"),
        ("3.0 Living Things and Their Environment", "3.1 Human Reproductive System"),
        ("3.0 Living Things and Their Environment", "3.2 Human Excretory System (Skin & Urinary)"),
        ("4.0 Force and Energy", "4.1 Static Electricity"),
        ("4.0 Force and Energy", "4.2 Electrical Energy & Simple Circuits"),
        ("4.0 Force and Energy", "4.3 Magnetism"),
    ],
    ("Grade 8", "Integrated Science"): [
        ("1.0 Mixtures, Elements and Compounds", "1.1 Elements, Compounds and Chemical Symbols"),
        ("1.0 Mixtures, Elements and Compounds", "1.2 Physical and Chemical Changes"),
        ("1.0 Mixtures, Elements and Compounds", "1.3 Fire Safety & Classes of Fire"),
        ("2.0 Living Things and Their Environment", "2.1 The Cell (Plant & Animal Cell Structure)"),
        ("2.0 Living Things and Their Environment", "2.2 Movement of Materials In and Out of the Cell"),
        ("2.0 Living Things and Their Environment", "2.3 Reproduction in Human Beings & Menstrual Cycle"),
        ("3.0 Force and Energy", "3.1 Transformation of Energy"),
        ("3.0 Force and Energy", "3.2 Pressure in Solids and Liquids"),
    ],
    ("Grade 9", "Integrated Science"): [
        ("1.0 Mixtures, Elements and Compounds", "1.1 Structure of the Atom & Periodic Table"),
        ("1.0 Mixtures, Elements and Compounds", "1.2 Metals and Alloys"),
        ("1.0 Mixtures, Elements and Compounds", "1.3 Water Hardness and Softening"),
        ("2.0 Living Things and Their Environment", "2.1 Nutrition in Plants (Photosynthesis)"),
        ("2.0 Living Things and Their Environment", "2.2 Nutrition in Animals (Digestion)"),
        ("2.0 Living Things and Their Environment", "2.3 Reproduction in Plants (Pollination & Fertilization)"),
        ("2.0 Living Things and Their Environment", "2.4 Interdependence of Life & Ecosystems"),
        ("3.0 Force and Energy", "3.1 Curved Mirrors (Concave & Convex)"),
        ("3.0 Force and Energy", "3.2 Waves (Properties & Applications)"),
    ],
    ("Grade 7", "Mathematics"): [
        ("1.0 Numbers", "1.1 Whole Numbers, Place Value & Rounding Off"),
        ("1.0 Numbers", "1.2 Factors, Multiples, GCD & LCM"),
        ("1.0 Numbers", "1.3 Fractions and Decimals"),
        ("1.0 Numbers", "1.4 Squares and Square Roots"),
        ("2.0 Algebra", "2.1 Algebraic Expressions"),
        ("2.0 Algebra", "2.2 Linear Equations in One Unknown"),
        ("2.0 Algebra", "2.3 Linear Inequalities"),
        ("3.0 Measurements", "3.1 Pythagorean Relationship"),
        ("3.0 Measurements", "3.2 Length, Perimeter and Area"),
        ("3.0 Measurements", "3.3 Volume and Capacity"),
        ("4.0 Geometry", "4.1 Angles and Geometric Constructions"),
        ("5.0 Data Handling and Probability", "5.1 Data Collection, Representation & Bar Graphs"),
    ],
    ("Grade 8", "Mathematics"): [
        ("1.0 Numbers", "1.1 Integers and Number Line Operations"),
        ("1.0 Numbers", "1.2 Fractions, Decimals & Percentages"),
        ("1.0 Numbers", "1.3 Cubes and Cube Roots"),
        ("1.0 Numbers", "1.4 Indices and Standard Form"),
        ("2.0 Algebra", "2.1 Algebraic Expressions & Factorization"),
        ("2.0 Algebra", "2.2 Simultaneous Linear Equations"),
        ("3.0 Measurements", "3.1 Circles (Circumference & Area)"),
        ("3.0 Measurements", "3.2 Surface Area and Volume of Solids"),
        ("3.0 Measurements", "3.3 Money (Profit, Loss, Discount & Commission)"),
        ("4.0 Geometry", "4.1 Geometrical Constructions & Polygons"),
        ("4.0 Geometry", "4.2 Coordinates and Graphs"),
        ("5.0 Data Handling and Probability", "5.1 Measures of Central Tendency & Probability"),
    ],
    ("Grade 9", "Mathematics"): [
        ("1.0 Numbers", "1.1 Integers & Combined Operations"),
        ("1.0 Numbers", "1.2 Cubes, Cube Roots & Surds"),
        ("1.0 Numbers", "1.3 Indices and Logarithms"),
        ("1.0 Numbers", "1.4 Compound Proportions & Rates of Work"),
        ("2.0 Algebra", "2.1 Matrices (Order, Addition & Multiplication)"),
        ("2.0 Algebra", "2.2 Equations of Straight Lines"),
        ("2.0 Algebra", "2.3 Linear Inequalities & Graphical Solutions"),
        ("3.0 Measurements", "3.1 Area of Polygons & Surface Area of Cones/Spheres"),
        ("3.0 Measurements", "3.2 Volume of Pyramids, Cones and Spheres"),
        ("3.0 Measurements", "3.3 Mass, Density, Time, Speed & Money (Compound Interest)"),
        ("4.0 Geometry", "4.1 Angles in a Circle & Cyclic Quadrilaterals"),
        ("4.0 Geometry", "4.2 Scale Drawing & Bearings"),
        ("5.0 Data Handling and Probability", "5.1 Grouped Data & Experimental Probability"),
    ],
}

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
                    (f"1.0 Foundations of {subj} ({grade})", f"1.1 Core Concepts and Terminology in {subj}"),
                    (f"1.0 Foundations of {subj} ({grade})", f"1.2 Practical Inquiry & Observation in {subj}"),
                    (f"2.0 Core Skills in {subj} ({grade})", f"2.1 Guided Practice & Application ({grade})"),
                    (f"2.0 Core Skills in {subj} ({grade})", f"2.2 Collaborative Problem Solving in {subj}"),
                    (f"3.0 Applied Projects in {subj} ({grade})", f"3.1 Community & Real-Life Integration"),
                    (f"3.0 Applied Projects in {subj} ({grade})", f"3.2 Portfolio & Competency Assessment"),
                ]

            for strand, sub_strand in topics:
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
                resources = f"Approved {grade} {subj} coursebooks, charts, digital devices, realia"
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
                    "",
                    assessment,
                ))
    return rows
# ==============================================================================
# 3. 8-4-4 CLASS-SPECIFIC SYLLABI (STANDARD 1-8 & FORM 4 ISOLATED)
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
        ("1. Financial Statements", "Trading, Profit and Loss Account & Balance Sheet"),
        ("2. Money and Banking", "Money, Commercial Banks, Central Bank & Non-Bank Financial Institutions"),
        ("3. Public Finance", "Sources of Public Finance, Government Expenditure & Taxation"),
        ("4. Inflation", "Types, Causes, Effects and Control of Inflation"),
        ("5. International Trade", "Terms of Trade, Balance of Payments, Exchange Rates & Economic Integration"),
        ("6. Economic Development and Planning", "Economic Growth vs. Development, Underdevelopment & Development Planning"),
        ("7. Emerging Issues in Business Studies", "Contemporary Trends in Business, E-Commerce, Governance & Environment"),
    ],
    "Mathematics": [
        ("1. Matrices and Transformations", "Transformation Matrices, Area Scale Factor & Inverse Transformations"),
        ("2. Statistics II", "Measures of Central Tendency, Quartiles, Percentiles & Measures of Dispersion"),
        ("3. Loci", "Common Loci, Perpendicular Bisectors, Angle Bisectors & Intersecting Loci"),
        ("4. Trigonometry III", "Trigonometric Identities, Equations & Graphs of Trigonometric Functions"),
        ("5. Three-Dimensional Geometry", "Angles Between Lines and Planes & Angles Between Two Planes"),
        ("6. Longitudes and Latitudes", "Great and Small Circles, Distance Along Meridians/Parallels & Time"),
        ("7. Linear Programming", "Forming Linear Inequalities, Feasible Regions & Optimization"),
        ("8. Differentiation", "Gradient of a Curve, Derivatives of Polynomials, Turning Points & Kinematics"),
        ("9. Integration", "Reverse Differentiation, Indefinite & Definite Integrals and Area Under a Curve"),
    ],
    "Biology": [
        ("1. Genetics", "Chromosomes, DNA, Mendel's Laws, Sex Linkage, Mutations & Practical Applications"),
        ("2. Evolution", "Origin of Life, Evidence for Organic Evolution & Mechanism of Evolution (Natural Selection)"),
        ("3. Reception, Response and Coordination", "Irritability in Plants & Animals, Nervous System, Sense Organs & Endocrine System"),
        ("4. Support and Movement in Plants and Animals", "Support Tissues in Plants, Exoskeleton, Endoskeleton & Human Skeleton/Muscles"),
    ],
    "Chemistry": [
        ("1. Acids, Bases and Salts", "Strength of Acids/Bases, Amphoteric Oxides, Solubility & Water Hardness"),
        ("2. Energy Changes in Chemical and Physical Processes", "Endothermic & Exothermic Reactions, Enthalpy Changes & Hess's Law"),
        ("3. Reaction Rates and Reversible Reactions", "Factors Affecting Reaction Rates, Chemical Equilibrium & Le Chatelier's Principle"),
        ("4. Electrochemistry", "Redox Reactions, Electrochemical Cells, Standard Electrode Potentials & Electrolysis"),
        ("5. Metals", "Extraction, Properties and Uses of Sodium, Aluminium, Iron, Zinc, Lead & Copper"),
        ("6. Organic Chemistry II (Alkanols and Alkanoic Acids)", "Nomenclature, Preparation, Properties & Uses of Alkanols, Alkanoic Acids, Esters & Detergents"),
        ("7. Radioactivity", "Alpha, Beta & Gamma Radiation, Half-Life, Nuclear Equations & Applications"),
    ],
    "Physics": [
        ("1. Thin Lenses", "Converging & Diverging Lenses, Ray Diagrams, Lens Formula & Optical Instruments"),
        ("2. Uniform Circular Motion", "Angular Velocity, Centripetal Acceleration/Force & Applications"),
        ("3. Floating and Sinking", "Archimedes' Principle, Law of Flotation, Relative Density & Hydrometers"),
        ("4. Electromagnetic Spectrum", "Properties, Sources, Detection & Applications of EM Waves"),
        ("5. Electromagnetic Induction", "Faraday's & Lenz's Laws, AC/DC Generators, Transformers & Power Transmission"),
        ("6. Mains Electricity", "Domestic Wiring, Fuses, Circuit Breakers, Earthing & Electrical Power Costing"),
        ("7. Cathode Rays and Cathode Ray Tube", "Production & Properties of Cathode Rays, CRO & Television Tube"),
        ("8. X-Rays", "Production, Properties, Dangers & Uses of X-Rays"),
        ("9. Photoelectric Effect", "Quantum Theory of Light, Work Function, Threshold Frequency & Photocells"),
        ("10. Radioactivity", "Nuclear Decay, Half-Life, Detectors, Nuclear Fission & Fusion"),
        ("11. Electronics", "Conductors, Semiconductors, P-N Junction Diodes & Rectification"),
    ],
    "Geography": [
        ("1. Statistical Methods", "Age-Sex Pyramids, Dot Maps & Choropleth Maps"),
        ("2. Land Reclamation and Rehabilitation", "Methods of Land Reclamation in Kenya (Mwea, Perkerra, Yala) & Netherlands"),
        ("3. Fishing", "Factors Influencing Fishing, Major World Fishing Grounds & Fishing in Kenya/Japan"),
        ("4. Wildlife and Tourism", "Wildlife Conservation, National Parks & Significance of Tourism in Kenya/Switzerland"),
        ("5. Energy", "Renewable & Non-Renewable Energy Sources, HEP Projects & Energy Crisis"),
        ("6. Industry", "Factors Influencing Industrial Location, Cottage & Heavy Industries in Kenya/Germany/Japan"),
        ("7. Transport and Communication", "Modes of Transport, Major Trade Routes & Role of ICT in Communication"),
        ("8. Trade", "Domestic & International Trade, Balance of Trade & Regional Trading Blocs"),
        ("9. Population", "Population Growth, Structure, Distribution & Migration in Kenya and Sweden"),
        ("10. Settlement", "Rural & Urban Settlements, Urbanization & Functional Zones of Urban Centres"),
        ("11. Management and Conservation of the Environment", "Environmental Hazards, Pollution & Conservation Measures"),
    ],
    "History and Government": [
        ("1. World Wars", "Causes, Course and Results of First and Second World Wars"),
        ("2. International Relations", "United Nations (UN), Commonwealth, Non-Aligned Movement & Cold War"),
        ("3. Co-operation in Africa", "Pan-Africanism, OAU/AU, EAC, ECOWAS & COMESA"),
        ("4. National Philosophies (Kenya)", "African Socialism, Harambee & Nyayoism"),
        ("5. Social, Economic and Political Developments in Kenya Since Independence", "Political, Economic & Social Challenges and Reforms Since 1963"),
        ("6. Devolved Government", "Objectives, Structure, Functions & Challenges of County Governments in Kenya"),
        ("7. Public Revenue and Expenditure in Kenya", "National & County Budgets, Sources of Revenue & Financial Control"),
        ("8. The Electoral Process and Functions of Governments in Other Parts of the World", "Electoral Systems & Arms of Government in USA, Britain & India"),
    ],
    "Christian Religious Education (CRE)": [
        ("1. Introduction to Christian Ethics", "Basis of Christian Ethics & Moral Decision Making"),
        ("2. Christian Approaches to Human Sexuality, Marriage and Family", "Christian Teaching on Sexuality, Courtship, Marriage & Family Challenges"),
        ("3. Christian Approaches to Work", "Biblical Teaching on Work, Virtues, Moral Duties & Professional Ethics"),
        ("4. Christian Approaches to Leisure", "Meaning, Forms, Proper Use and Misuse of Leisure"),
        ("5. Christian Approaches to Wealth, Money and Poverty", "Biblical Teaching on Wealth Creation, Poverty & Social Justice"),
        ("6. Christian Approaches to Law, Order and Justice", "Rule of Law, Rights and Duties of Citizens & Church-State Relations"),
        ("7. Christian Approaches to Selected Issues Related to Modern Science, Technology and Environment", "Euthanasia, Blood Transfusion, Organ Transplant, Plastic Surgery & Environmental Conservation"),
    ],
    "Agriculture": [
        ("1. Livestock Production V (Poultry)", "Parts of an Egg, Incubation, Brooding, Rearing Systems & Poultry Diseases"),
        ("2. Livestock Production VI (Cattle)", "Raising Calves, Milk Secretion, Milking Procedure & Clean Milk Production"),
        ("3. Farm Power and Machinery", "Sources of Farm Power, Tractor Systems, Tillage Implements & Maintenance"),
        ("4. Agricultural Economics III (Production Economics)", "Factors of Production, Production Functions, Laws of Returns & Farm Planning"),
        ("5. Agricultural Economics IV (Farm Accounts)", "Financial Documents, Books of Account, Balance Sheet & Profit and Loss Account"),
        ("6. Agricultural Economics V (Agricultural Marketing and Organizations)", "Marketing Functions, Problems, Cooperative Societies & Statutory Boards"),
        ("7. Agroforestry", "Forms of Agroforestry, Tree Nursery Management & Importance of Agroforestry"),
    ],
    "Computer Studies": [
        ("1. Introduction to Networking and Data Communication", "Data Communication Concepts, Network Types (LAN/MAN/WAN), Topologies & Transmission Media"),
        ("2. Application Areas of Information and Communication Technology (ICT)", "ICT in Financial Systems, Retail, Education, Health, Transport & Communication"),
        ("3. Impact of Information and Communication Technology (ICT) on Society", "Effects on Employment, Automated Production, Health Issues, Environment & Cultural Effects"),
        ("4. Career Opportunities in ICT", "ICT Career Roles, Further Training & Higher Education Opportunities"),
    ],
}

def _build_844_entries() -> list[tuple]:
    rows = []

    # 1. Primary (Standard 1 - Standard 8) isolated per class
    primary_classes = [f"Standard {i}" for i in range(1, 9)]
    for std in primary_classes:
        for subj in EIGHT_FOUR_FOUR_PRIMARY_SUBJECTS:
            cb1 = f"KLB Primary {subj} ({std})"
            cb2 = f"Longhorn Primary {subj} ({std})"
            cb3 = f"Oxford Primary {subj} ({std})"
            topics = [
                (f"1. Unit 1: Core Foundations ({std})", f"1.1 Fundamental Concepts in {subj} ({std})"),
                (f"1. Unit 1: Core Foundations ({std})", f"1.2 Guided Practice and Examples ({std})"),
                (f"2. Unit 2: Skill Development ({std})", f"2.1 Intermediate Applications in {subj} ({std})"),
                (f"2. Unit 2: Skill Development ({std})", f"2.2 Problem Solving and Exercises ({std})"),
                (f"3. Unit 3: Consolidation & Revision ({std})", f"3.1 Topical Review & KCPE Preparation ({std})"),
            ]
            for topic, sub_topic in topics:
                objectives = (
                    f"By the end of the lesson, the learner should be able to:\n"
                    f"a) define and explain key terms in {sub_topic},\n"
                    f"b) solve structured problems based on {sub_topic}."
                )
                kiq = f"What are the main principles of {sub_topic}?"
                activities = f"Teacher explanation, guided chalkboard examples, and individual written exercises on {sub_topic}."
                aids = f"{std} {subj} textbooks, wall charts, chalk/whiteboard, past papers"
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
                    "",
                    assessment,
                ))

    # 2. Secondary (Form 4 only — each subject has its own isolated Form 4 topics)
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
                (f"1. Form 4 Core Concepts in {subj}", f"1.1 Advanced Principles and Analysis in {subj}"),
                (f"2. Form 4 Applied Skills in {subj}", f"2.1 Practical and Analytical Tasks in {subj}"),
                (f"3. Form 4 Synthesis & Evaluation in {subj}", f"3.1 Contemporary Applications & KCSE Revision"),
            ]

        for topic, sub_topic in topics:
            objectives = (
                f"By the end of the lesson, the learner should be able to:\n"
                f"a) explain key concepts under {sub_topic},\n"
                f"b) apply principles of {sub_topic} to solve KCSE-level questions."
            )
            kiq = f"How do we apply {sub_topic} in real-life and exam contexts?"
            activities = (
                f"Exposition, class discussion, worked examples, and structured practice on {sub_topic}."
            )
            aids = f"Form 4 {subj} textbooks, charts, past KCSE papers, reference notes"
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
                "",
                assessment,
            ))

    return rows

# ==============================================================================
# 4. MASTER DATABASE SEEDER FUNCTION
# ==============================================================================
def seed_all_syllabus_entries(conn):
    all_records = _build_cbc_entries() + _build_844_entries()
    with conn.cursor() as cur:
        # Remove deprecated Form 1-3 rows so Form 4 remains isolated
        cur.execute(
            """
            DELETE FROM cbe_curriculum_bank
            WHERE curriculum = '8-4-4'
              AND grade IN ('Form 1', 'Form 2', 'Form 3');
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
                assessment_methods = EXCLUDED.assessment_methods;
            """,
            all_records,
        )
    conn.commit()
