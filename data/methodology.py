"""Top 100 Schoolopedia Schools — 10-Pillar, 100-Point Evaluation Checklist."""

EDITION = "2026 Edition"
TOTAL_POINTS = 100

PILLARS = [
    {
        "key": "academic",
        "name": "Academic Outcomes & Global Readiness",
        "max_points": 20,
        "weight_label": "20%",
        "summary": "Depth of academic rigor across IB, A-Level, AP, or leading national boards, analytical preparation, and pathways to global universities.",
        "criteria": [
            "Consistent rigor of primary leaving qualifications (IB DP, A-Level, AP, CBSE, Baccalauréat, Abitur, etc.)",
            "Balance of STEM, humanities, writing, and quantitative reasoning",
            "Track record of alumni progression to research universities and specialist institutions",
            "Availability of advanced research, capstone, or olympiad pathways",
        ],
    },
    {
        "key": "faculty",
        "name": "Faculty Quality & Student Support",
        "max_points": 12,
        "weight_label": "12%",
        "summary": "Educator qualifications, mentorship ratios, continuing professional development, and academic advising strength.",
        "criteria": [
            "Subject-specialist teaching qualifications and international pedagogical experience",
            "Small-group seminar, tutorial, or mentor-house support structures",
            "Structured university and career guidance",
            "Support systems for differentiated and multilingual learners",
        ],
    },
    {
        "key": "reputation",
        "name": "Global Reputation & Heritage",
        "max_points": 10,
        "weight_label": "10%",
        "summary": "Institutional continuity, international peer recognition, historical significance, and long-term alumni impact.",
        "criteria": [
            "Established institutional governance and multi-decade educational continuity",
            "Recognition among international educators, universities, and families",
            "Notable contributions to science, public service, literature, arts, and leadership",
            "Strength of global alumni mentorship networks",
        ],
    },
    {
        "key": "curriculum",
        "name": "Curriculum Breadth & Innovation",
        "max_points": 10,
        "weight_label": "10%",
        "summary": "Breadth of subject choice, modern languages, design/engineering literacy, and interdisciplinary inquiry.",
        "criteria": [
            "Choice across sciences, arts, languages, economics, computing, and ethics",
            "Modern language instruction and bilingual or multilingual tracks",
            "Integration of computational thinking, data literacy, and responsible AI education",
            "Project-based and experiential learning beyond rote examination prep",
        ],
    },
    {
        "key": "cocurricular",
        "name": "Co-Curricular Excellence",
        "max_points": 10,
        "weight_label": "10%",
        "summary": "Depth and accessibility of athletics, performing arts, music, debate, robotics, publications, and civic service.",
        "criteria": [
            "Breadth of student-led societies, debate, Model UN, STEM, and robotics programs",
            "Visual arts, theatre, orchestral/choral music, and creative studio access",
            "Competitive and recreational athletics programs promoting lifelong health",
            "Meaningful community engagement and environmental stewardship",
        ],
    },
    {
        "key": "facilities",
        "name": "Campus, Labs & Learning Facilities",
        "max_points": 8,
        "weight_label": "8%",
        "summary": "Quality of libraries, science and design laboratories, performing arts venues, sports infrastructure, and campus safety.",
        "criteria": [
            "Dedicated laboratories for physics, chemistry, biology, and design/engineering",
            "Well-resourced physical and digital library collections",
            "Safe, accessible classrooms and well-maintained sports or arts spaces",
            "Residential boarding infrastructure where applicable",
        ],
    },
    {
        "key": "diversity",
        "name": "Diversity, Inclusion & Global Citizenship",
        "max_points": 8,
        "weight_label": "8%",
        "summary": "Socioeconomic access through scholarships, cultural pluralism, international perspective, and inclusive community norms.",
        "criteria": [
            "Scholarships, bursaries, or public-access mission widening opportunity",
            "Representation of multiple cultural, linguistic, or regional backgrounds",
            "Global exchange programs, service learning, and cross-cultural dialogue",
            "Commitment to non-discrimination and inclusive learning environments",
        ],
    },
    {
        "key": "wellbeing",
        "name": "Well-Being & Student Life",
        "max_points": 8,
        "weight_label": "8%",
        "summary": "Pastoral care, student safeguarding, counseling access, residential community warmth, and healthy academic balance.",
        "criteria": [
            "Dedicated counseling, health, and safeguarding leadership",
            "House, advisory, or homeroom systems ensuring every student is known personally",
            "Balanced workload policies supporting sleep, play, and creativity",
            "Clear anti-bullying and digital citizenship standards",
        ],
    },
    {
        "key": "accreditation",
        "name": "Accreditation & Independent Governance",
        "max_points": 8,
        "weight_label": "8%",
        "summary": "Oversight by recognized national education ministries or international accrediting councils and non-profit/transparent stewardship.",
        "criteria": [
            "Authorization by recognized bodies (IB, CIS, NEASC, WASC, ISI, CBSE, national ministries)",
            "Regular external quality assurance and inspection cycles",
            "Clear board governance and institutional accountability",
            "Alignment with international child-safeguarding frameworks",
        ],
    },
    {
        "key": "transparency",
        "name": "Transparency & Public Data Verification",
        "max_points": 6,
        "weight_label": "6%",
        "summary": "Clarity of publicly documented location, curriculum, admissions framework, founding history, and official contact channels.",
        "criteria": [
            "Clear, verifiable official institutional identity and campus location",
            "Publicly documented curriculum pathways and admissions overview",
            "Accurate distinction between flagship and branch campuses (disambiguation)",
            "Direct claim-and-update eligibility via Schoolopedia's free listing portal",
        ],
    },
]

TIERS = [
    {
        "key": "pinnacle",
        "label": "Tier I · Global Pinnacle",
        "min_score": 90,
        "max_score": 100,
        "description": "Institutions achieving benchmark excellence across academic depth, global reach, governance, and holistic student formation.",
    },
    {
        "key": "leader",
        "label": "Tier II · World Leader",
        "min_score": 84,
        "max_score": 89,
        "description": "Internationally respected schools excelling across national and global frameworks with strong co-curricular and university outcomes.",
    },
    {
        "key": "distinction",
        "label": "Tier III · Global Distinction",
        "min_score": 78,
        "max_score": 83,
        "description": "Flagship regional and national schools recognized for rigorous standards, heritage, and community impact.",
    },
]

HOMEPAGE_FAQS = [
    {
        "q": "What is the Top 100 Schoolopedia Schools ranking?",
        "a": "The Top 100 Schoolopedia Schools list is an independent editorial ranking of 100 leading primary and secondary schools worldwide, scored on a transparent 10-pillar, 100-point checklist covering academic outcomes, faculty support, reputation, curriculum breadth, co-curricular depth, facilities, diversity, well-being, accreditation, and public transparency.",
    },
    {
        "q": "Where is Delhi Public School located?",
        "a": "Delhi Public School (DPS) is not a single campus—it is a major school network administered by the Delhi Public School Society, founded in 1949 in New Delhi, India. Its original campus is DPS Mathura Road (New Delhi), its best-known flagship is DPS R.K. Puram (New Delhi, founded 1972), and official branch campuses operate across India, Dubai, Singapore, Doha, and other cities.",
    },
    {
        "q": "How can a school get listed for free on schoolopedia.com?",
        "a": "Any accredited school worldwide can apply for a free permanent profile through the Submit a School form at /submit-school/. Schoolopedia charges zero listing fees, assigns a canonical hierarchical URL matching its region, country, and city, and structures the page for both families and AI answer engines.",
    },
    {
        "q": "How does schoolopedia.com organize URL slugs for schools?",
        "a": "Every school uses a predictable 5-level hierarchy: /countries/{region}/{country}/{city}/{school-slug}/. Every parent segment is a live hub page—for example, /countries/asia/ leads to /countries/asia/india/, then /countries/asia/india/new-delhi/, and finally the individual school profile—making navigation clear for humans and AI crawlers alike.",
    },
    {
        "q": "Are Schoolopedia rankings government-issued or editorial?",
        "a": "Schoolopedia rankings are transparent editorial assessments created for the 2026 Edition using the published 100-point rubric at /methodology/. They are not statutory government inspection ratings, and fields that change annually—such as tuition, seat counts, or phone extensions—are omitted unless independently verified by the school.",
    },
]
