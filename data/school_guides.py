"""Structured country- and school-type-specific Admissions Guides, Fee Benchmarks,
Locals/International/Parents Checklists, Nearby Amenities, and Tailored FAQs for schoolopedia.com.
"""

from __future__ import annotations
import re
from typing import Any

# Country-specific admissions frameworks, student visas, regulatory bodies & currency fee benchmarks.
# All fee ranges represent estimated 2025/2026 annual benchmarks; schools confirm official term invoices directly.
COUNTRY_PROFILES: dict[str, dict[str, Any]] = {
    "united-kingdom": {
        "currency": "GBP (£)",
        "calendar": "September – July (3 terms: Michaelmas, Lent, Trinity)",
        "regulator": "Ofsted / Independent Schools Inspectorate (ISI) & UK Department for Education",
        "visa": "UK Child Student Visa (ages 4–17) requiring Confirmation of Acceptance for Studies (CAS) and an AEGIS-accredited UK-based educational guardian for international boarders.",
        "assessments": {
            "Boarding": "ISEB Common Pre-Test, UKiset (international applicants), 13+ Common Entrance or school entrance exams, plus pastoral interview & current headteacher reference (register 1–3 years prior for historic colleges).",
            "Day": "11+, 13+, or 16+ (Sixth Form GCSE grade thresholds) entrance papers in English, Mathematics, and reasoning plus academic interview.",
            "Public": "Local authority / selective grammar 11+ admission arrangements; no tuition for UK residents.",
        },
        "fees": {
            "Boarding": ("£45,000 – £65,000 / yr ($57,000 – $83,000 USD)", "£250 – £500", "£1,500 – One Term Deposit", "Uniform, music/sports extras, guardianships, external GCSE/A-Level/IB exam entries."),
            "Day": ("£20,000 – £36,000 / yr ($25,000 – $46,000 USD)", "£150 – £350", "£1,000 – £3,000", "Lunches, coach transport, optional trips, exam fees."),
            "Public": ("£0 tuition (State-funded) / £14,000 – £22,000 boarding if applicable", "£0 – £150", "£0 – £500", "Uniform, meals, optional field excursions."),
        },
    },
    "united-states": {
        "currency": "USD ($)",
        "calendar": "Late August/September – May/June (2 semesters or 3 trimesters)",
        "regulator": "State Department of Education & Regional Accreditors (NEASC, MSA, WASC, Cognia)",
        "visa": "U.S. F-1 Student Visa supported via Form I-20 issued by SEVP-certified boarding or private schools (public magnet schools generally require local district residency).",
        "assessments": {
            "Boarding": "SSAT or ISEE standardized test, Standard Application Online (SAO) or Gateway to Prep Schools, graded essay, teacher recommendations, and campus/virtual interview (typical deadline: January 15).",
            "Day": "ISEE / SSAT or school-specific assessment, transcripts, recommendations, and family interview (typical deadline: January – February).",
            "Public": "District/state residency verification plus competitive STEM/magnet entrance exams (e.g., SHSAT in NYC, specialized STEM rubric for TJHSST/IMSA) with autumn testing.",
        },
        "fees": {
            "Boarding": ("$62,000 – $92,000 / yr (all-inclusive tuition, room & board)", "$100 – $250", "$2,500 – $5,000", "Health insurance (mandatory for international F-1 students), books, athletic equipment, holiday travel."),
            "Day": ("$38,000 – $65,000 / yr", "$100 – $250", "$2,000 – $5,000", "Lunch plan, textbooks, technology device, bus transport."),
            "Public": ("$0 tuition (Tax-funded for in-district/state residents)", "$0", "$0", "AP/lab materials, optional club travel, student activity fees ($50 – $300/yr)."),
        },
    },
    "switzerland": {
        "currency": "CHF",
        "calendar": "Late August/September – June (Northern Alpine 3-term or semester calendar)",
        "regulator": "Swiss Cantonal Departments of Public Education (EDK) & CIS / NEASC / IBO",
        "visa": "Swiss Cantonal Student Residence Permit (Type D Visa / B Permit), requiring official enrollment letter, proof of financial solvency, and Swiss accident/health insurance.",
        "assessments": {
            "Boarding": "Rolling or round-based admissions; previous 2–3 years school transcripts, English/French language diagnostic, confidential teacher reference, and family campus/video interview.",
            "Day": "Rolling admissions subject to seat availability; past academic reports, language screening (English/French/German), and student interview.",
            "Public": "Cantonal residence assignment and language-stream placement; free tuition for residents.",
        },
        "fees": {
            "Boarding": ("CHF 95,000 – CHF 165,000 / yr ($108,000 – $188,000 USD)", "CHF 1,500 – CHF 5,000", "CHF 5,000 – CHF 15,000", "Mandatory Swiss health insurance, alpine ski weeks, uniforms, IB/A-Level exam fees, pocket money account."),
            "Day": ("CHF 28,000 – CHF 55,000 / yr ($32,000 – $63,000 USD)", "CHF 1,000 – CHF 3,000", "CHF 3,000 – CHF 6,000", "Hot lunches, bus shuttles, exam registrations, field expeditions."),
            "Public": ("CHF 0 tuition (Public cantonal school)", "CHF 0", "CHF 0", "Optional supplies and school excursions."),
        },
    },
    "india": {
        "currency": "INR (₹)",
        "calendar": "April – March (CBSE / ICSE) or July/August – May (IB / Cambridge / Heritage Boarding)",
        "regulator": "CBSE, CISCE, IBO, Cambridge Assessment & State Education Departments",
        "visa": "Indian Student Visa (S-Visa) / OCI registration required for foreign nationals; Transfer Certificate (TC) & Birth Certificate mandatory for domestic transfers.",
        "assessments": {
            "Boarding": "Common Entrance / Admission Test in English, Mathematics, Science & General Aptitude (held Nov–Jan for next academic session) followed by student & parent interaction.",
            "Day": "Early-years point-system / interaction (Nursery–Grade 1) or grade-level written assessment + Transfer Certificate from prior recognized school.",
            "Public": "Central/State merit entrance criteria or statutory seat reservation schedules.",
        },
        "fees": {
            "Boarding": ("₹6,50,000 – ₹22,00,000 / yr ($7,800 – $26,500 USD)", "₹10,000 – ₹35,000", "₹1,00,000 – ₹3,50,000 (refundable caution + admission)", "Uniform & sports kit, pocket imprest deposit, external IB/IGCSE/ISC exam charges, excursions."),
            "Day": ("₹1,40,000 – ₹12,00,000 / yr ($1,700 – $14,500 USD; international IB tiers highest)", "₹2,000 – ₹25,000", "₹25,000 – ₹1,50,000", "Bus transport (₹3,000–₹8,000/mo), books/uniforms, annual labs & meals."),
            "Public": ("₹0 – ₹25,000 / yr (Government / Aided)", "₹0 – ₹500", "₹0 – ₹2,000", "Books, exam registration, uniforms."),
        },
    },
    "singapore": {
        "currency": "SGD (S$)",
        "calendar": "January – November (MOE 4-term system) or August – June (International schools)",
        "regulator": "Singapore Ministry of Education (MOE) & Committee for Private Education (EduTrust)",
        "visa": "MOE Student's Pass via ICA SOLAR system (for non-citizens / international schools; foreign applicants to national secondary schools also sit AEIS).",
        "assessments": {
            "Boarding": "PSLE cut-off score / Direct School Admission (DSA-Sec) portfolio or AEIS/S-AEIS centralized exams (for international applicants to IP/national schools); international boarding schools use MAP/school tests.",
            "Day": "International schools assess transcripts, English proficiency (WIDA), and grade placement on rolling waitlists; national schools follow MOE P1/PSLE/DSA postings.",
            "Public": "Singapore Primary School Leaving Examination (PSLE) national posting or DSA-Sec talent selection.",
        },
        "fees": {
            "Boarding": ("S$35,000 – S$68,000 / yr (tuition + boarding; IP national fees much lower for Citizens)", "S$1,000 – S$3,500", "S$3,000 – S$6,000 development/deposit", "Guardianship/hostel extras, IB/A-Level exam fees, uniform, medical insurance."),
            "Day": ("S$30,000 – S$52,000 / yr (International) / S$3,600 – S$22,000 (Autonomous/Independent Citizens vs International)", "S$800 – S$3,500", "S$2,000 – S$5,000", "Bus transport, technology laptop policy, ECA/field trips."),
            "Public": ("~S$300 – S$4,500 / yr (Citizens/PR); ~S$12,000 – S$24,000 / yr (International MOE rates)", "S$0 – S$630 (AEIS)", "S$0 – S$500", "Uniforms, miscellaneous school & national exam fees."),
        },
    },
    "united-arab-emirates": {
        "currency": "AED",
        "calendar": "Late August – June (British/IB/US) or April – March (Indian CBSE schools)",
        "regulator": "KHDA (Dubai), ADEK (Abu Dhabi), SPEA (Sharjah) & UAE Ministry of Education",
        "visa": "Parent-sponsored UAE Residence Visa or Emirates ID required for school registration (some boarding schools sponsor international Student Visas).",
        "assessments": {
            "Boarding": "CAT4 Cognitive Abilities assessment, English & Math placement, previous attested report cards, and interview.",
            "Day": "Age-placement test / CAT4 diagnostic (Grade 3+), UAE-attested Transfer Certificate, and Emirates ID registration.",
            "Public": "UAE citizen / MOE eligibility criteria.",
        },
        "fees": {
            "Boarding": ("AED 95,000 – AED 165,000 / yr ($26,000 – $45,000 USD)", "AED 500 – AED 1,500", "Up to 10% tuition registration deposit (credited to Term 1)", "Bus transport, uniforms, external IGCSE/IB/A-Level exam entries, residential weekend trips."),
            "Day": ("AED 22,000 – AED 105,000 / yr ($6,000 – $28,600 USD; Indian CBSE lower tier, UK/IB premium tier)", "AED 500 – AED 1,000", "Up to 10% deductible registration deposit", "RTA/school bus transport, canteen, uniforms, mandatory medical forms."),
            "Public": ("AED 0 (UAE Citizens)", "AED 0", "AED 0", "Uniform & supplies."),
        },
    },
    "china": {
        "currency": "CNY (¥)",
        "calendar": "September – July (Public national) or August – June (International)",
        "regulator": "China Ministry of Education & Municipal Education Commissions",
        "visa": "Foreign passport / parent work visa (Z/R) required for licensed Foreign-Passport-Only International Schools; Chinese X1/X2 student visa for approved international boarding programs.",
        "assessments": {
            "Boarding": "English & Math entrance diagnostics, interview, and bilingual readiness (Zhongkao scores for Chinese nationals).",
            "Day": "WIDA/MAP admissions test + 2 years report cards + passport/residency verification.",
            "Public": "Municipal Zhongkao high school entrance examination + District selective admission (International Divisions screen foreign/overseas eligibility).",
        },
        "fees": {
            "Boarding": ("¥220,000 – ¥420,000 / yr ($30,500 – $58,000 USD)", "¥2,000 – ¥4,000", "¥15,000 – ¥30,000", "Air-filtered campus boarding extras, uniforms, shuttle bus, IB/AP exam registration."),
            "Day": ("¥180,000 – ¥350,000 / yr ($25,000 – $48,500 USD)", "¥2,000 – ¥3,500", "¥10,000 – ¥25,000", "School lunch, bus transport, capital levy."),
            "Public": ("¥1,600 – ¥3,200 / yr (Chinese National track) / ¥80,000 – ¥160,000 (International Division)", "¥0 – ¥1,000", "¥0 – ¥5,000", "Textbooks, uniforms, exam entries."),
        },
    },
    "japan": {
        "currency": "JPY (¥)",
        "calendar": "April – March (Japanese national schools) or August/September – June (International)",
        "regulator": "MEXT (Ministry of Education, Culture, Sports, Science and Technology) & Prefectural Boards",
        "visa": "Dependent or Student Visa (Certificate of Eligibility) for international school families relocating to Japan.",
        "assessments": {
            "Boarding": "Academic transcripts, English/Math placement assessments, teacher recommendations, and family interview (ISAK/IB boarding emphasizes leadership essays).",
            "Day": "Screening exams & parent/student interviews held Nov–Feb (international schools run rolling rounds from Jan; Japanese national schools hold winter entrance exams).",
            "Public": "National/Prefectural competitive written entrance exams in Jan–Feb.",
        },
        "fees": {
            "Boarding": ("¥3,200,000 – ¥5,500,000 / yr ($21,000 – $36,000 USD)", "¥25,000 – ¥50,000", "¥300,000 – ¥600,000 one-time matriculation/building fee", "Residential meals, ski/outdoor education, IB exams."),
            "Day": ("¥1,800,000 – ¥3,500,000 / yr ($12,000 – $23,000 USD; Private domestic ¥900,000 – ¥1,400,000)", "¥20,000 – ¥45,000", "¥200,000 – ¥500,000 matriculation", "Annual facilities levy, train commuter pass / bus, lunches."),
            "Public": ("¥0 – ¥120,000 / yr (National / Metropolitan)", "¥2,200 – ¥10,000 exam fee", "¥5,650", "PTA fee, club uniforms, field trip savings."),
        },
    },
    "canada": {
        "currency": "CAD ($)",
        "calendar": "September – June (2 semesters or full-year schedule)",
        "regulator": "Provincial Ministries of Education (Ontario, BC, Quebec) & CAIS",
        "visa": "Canadian Study Permit via IRCC + notarized Custodianship Declaration for minors studying without parents in Canada.",
        "assessments": {
            "Boarding": "SSAT / character & academic assessments, 2 years report cards, confidential references, and interview (main deadline: Jan/Feb).",
            "Day": "Age/grade entrance exam or SSAT, transcripts, and student interview (typically Oct–Dec for following Sept).",
            "Public": "District catchment or International Student Program tuition stream.",
        },
        "fees": {
            "Boarding": ("CAD $62,000 – $88,000 / yr (tuition + room & board)", "CAD $150 – $350", "CAD $3,000 – $6,000 registration/endowment", "Medical insurance, laptop, outdoor expeditions, uniform."),
            "Day": ("CAD $28,000 – $48,000 / yr (independent CAIS) / CAD $6,000 – $18,000 Quebec subsidized", "CAD $150 – $300", "CAD $2,000 – $5,000", "Books, uniforms, lunch plan, athletics."),
            "Public": ("CAD $0 (Canadian residents) / CAD $15,000 – $19,000 (International Study Permit)", "CAD $0 – $300", "CAD $0 – $500", "Activity fees & supplies."),
        },
    },
    "australia": {
        "currency": "AUD ($)",
        "calendar": "Late January/February – December (4 school terms)",
        "regulator": "ACARA, State Education Authorities (NESA NSW, VCAA VIC) & CRICOS",
        "visa": "Australian Student Visa (Subclass 500) with Confirmation of Appropriate Accommodation and Welfare (CAAW) for international students under 18.",
        "assessments": {
            "Boarding": "AEAS assessment (international) or ACER scholarship/placement test, school reports, and interview.",
            "Day": "ACER / Edutest placement or waitlist registration (often 2–5 years ahead for major Melbourne/Sydney grammar schools).",
            "Public": "State Selective High School Placement Test (March/May prior year in NSW/VIC/WA) with Australian PR/citizenship requirements.",
        },
        "fees": {
            "Boarding": ("AUD $55,000 – $85,000 / yr (tuition + boarding; higher for CRICOS international)", "AUD $150 – $400", "AUD $1,500 – $4,000 confirmation", "OSHC health cover (international), uniforms, camps, music tuition."),
            "Day": ("AUD $26,000 – $48,000 / yr (Independent Grammar)", "AUD $150 – $350", "AUD $1,000 – $3,500", "Laptop/IT levy, uniforms, excursions, exam fees."),
            "Public": ("AUD $0 – $1,500 voluntary contributions (Citizens/PR) / AUD $16,000 – $20,000 (International)", "AUD $0 – $280", "AUD $0", "Uniforms, textbooks, excursions."),
        },
    },
    "south-africa": {
        "currency": "ZAR (R)",
        "calendar": "January – December (4 school terms)",
        "regulator": "Umalusi, Independent Examinations Board (IEB), Department of Basic Education & ISASA",
        "visa": "South African Study Visa (Section 13) requiring police/medical clearance, medical aid cover, and South African guardian undertaking.",
        "assessments": {
            "Boarding": "Academic entrance papers (English & Mathematics), confidential school report, and interview (applications close mid-year prior).",
            "Day": "Entrance evaluation + Grade 6/7 academic reports + family interview.",
            "Public": "Provincial catchment / heritage admission window & academic/holistic review.",
        },
        "fees": {
            "Boarding": ("ZAR 260,000 – ZAR 380,000 / yr ($14,500 – $21,000 USD)", "ZAR 500 – ZAR 1,500", "ZAR 15,000 – ZAR 45,000", "IEB exam fee, uniforms, sports tours, medical aid."),
            "Day": ("ZAR 110,000 – ZAR 220,000 / yr ($6,000 – $12,000 USD)", "ZAR 500 – ZAR 1,200", "ZAR 10,000 – ZAR 30,000", "Textbooks, blazer/uniform, camps."),
            "Public": ("ZAR 45,000 – ZAR 85,000 / yr (Quintile 5 Model-C fee-paying public); boarding +ZAR 60,000", "ZAR 0 – ZAR 500", "ZAR 0 – ZAR 5,000", "Uniforms & stationery."),
        },
    },
    "kenya": {
        "currency": "KES",
        "calendar": "January – November (KCSE) or September – June (British/IB international)",
        "regulator": "Kenya Ministry of Education (MOE) & Kenya National Examinations Council (KNEC)",
        "visa": "Kenya Pupil's Pass issued by Immigration Services for international students enrolled at accredited schools.",
        "assessments": {
            "Boarding": "CAT4 / UK curriculum entrance assessments (international boarding) or national KPSEA/KJSEA placement into National Schools (January Form 1/Grade 10 intake).",
            "Day": "English/Math diagnostic + previous transcripts + interview (international) or merit placement.",
            "Public": "National Ministry computerized secondary placement based on national exam scores.",
        },
        "fees": {
            "Boarding": ("KES 1,800,000 – KES 3,900,000 / yr (International British) / KES 53,554 statutory cap (Public National Boarding)", "KES 10,000 – KES 40,000 (Int'l)", "One-term refundable caution deposit (Int'l)", "Uniforms, external Cambridge IGCSE/IB exam charges, medical insurance."),
            "Day": ("KES 900,000 – KES 2,600,000 / yr (International) / KES 250,000 – KES 650,000 (Private Kenyan)", "KES 5,000 – KES 25,000", "KES 50,000 – KES 150,000", "Transport, meals, field trips."),
            "Public": ("KES 0 – KES 53,554 / yr (Ministry of Education subsidized public cap)", "KES 0", "KES 0", "Personal boarding kit & uniform (~KES 15,000–25,000 once)."),
        },
    },
    "nigeria": {
        "currency": "NGN (₦)",
        "calendar": "September – July (3 terms)",
        "regulator": "Federal Ministry of Education, WAEC, NECO & COBIS / AISEN",
        "visa": "Nigerian Subject-to-Regularization (STR) / Student Residence Permit for foreign expatriate families.",
        "assessments": {
            "Boarding": "Competitive National / School Common Entrance Examination (Mathematics, English, Verbal & Quantitative Reasoning) in Jan–Apr + oral interview.",
            "Day": "CAT4 / school placement paper in English & Math + prior school transcript.",
            "Public": "Federal Ministry National Common Entrance Examination (NCEE) + state merit quotas for Unity Colleges.",
        },
        "fees": {
            "Boarding": ("₦4,500,000 – ₦14,000,000 / yr ($3,000 – $9,500 USD; higher at dollar-indexed international campuses)", "₦25,000 – ₦150,000", "₦150,000 – ₦500,000 acceptance/caution", "Uniforms, boarding provisions, WAEC/IGCSE exam registration."),
            "Day": ("₦2,500,000 – ₦8,500,000 / yr (Int'l dollar campuses up to $25,000–$38,000 USD)", "₦25,000 – ₦100,000", "₦100,000 – ₦400,000", "School bus, midday meals, books."),
            "Public": ("₦45,000 – ₦150,000 / yr (Federal Unity College subsidized boarding/tuition)", "₦4,500 – ₦10,000 (NCEE)", "₦10,000 – ₦30,000", "Uniforms, PTA levy, WAEC exam fee."),
        },
    },
    "ghana": {
        "currency": "GHS (₵)",
        "calendar": "September – July (International) or MOE academic calendar (SHS)",
        "regulator": "Ghana Education Service (GES) / WAEC / CIS / IBO",
        "visa": "Ghana Immigration Residence / Student Permit for foreign nationals.",
        "assessments": {
            "Boarding": "BECE placement via Ghana Computerized School Selection and Placement System (CSSPS) for Category-A SHS; international boarding uses IB/English diagnostics.",
            "Day": "CAT4 / Cambridge/IB entrance assessment + 2 years reports + parent interview.",
            "Public": "Ghana Basic Education Certificate Examination (BECE) merit placement into Category-A Senior High Schools.",
        },
        "fees": {
            "Boarding": ("Free SHS statutory tuition & boarding (Public Category-A) / $12,000 – $28,000 USD (International IB Boarding)", "GHS 0 – $250 USD", "GHS 0 – $2,000 USD", "House uniforms, prospectus provisions, WASSCE/IB exam charges."),
            "Day": ("$12,000 – $32,000 USD / yr (Accra International) / GHS 15,000 – 45,000 (Private Day)", "$100 – $300 USD", "$1,000 – $3,000 USD", "Bus shuttle, meals, Cambridge/IB exam entries."),
            "Public": ("GHS 0 (Government Free SHS Policy for Ghanaian students)", "GHS 0", "GHS 0", "Personal boarding items per GES harmonized prospectus."),
        },
    },
}

# Regional fallbacks so EVERY one of the 50 countries gets accurate regional calendar, currency & fee guidance
REGION_DEFAULTS: dict[str, dict[str, Any]] = {
    "europe": {
        "currency": "EUR (€) / Local",
        "calendar": "September – June (Northern European / Academic Year)",
        "regulator": "National Ministry of Education & CIS / IBO / NEASC",
        "visa": "EU/Schengen National Student Residence Visa (Type D) plus local municipal registration and health coverage for non-EU families.",
        "assessments": {
            "Boarding": "2–3 years school transcripts, English/host-language diagnostic, confidential reference, and interview.",
            "Day": "Admissions file review, language/math assessment, and family interview.",
            "Public": "Competitive regional secondary admission / language-track screening; public education subsidized or free for residents.",
        },
        "fees": {
            "Boarding": ("€32,000 – €65,000 / yr ($35,000 – $70,000 USD; lower at Nordic state-supported boarding)", "€150 – €500", "€1,500 – €4,000", "IB/Abitur/Bac exam fees, excursions, medical insurance."),
            "Day": ("€14,000 – €34,000 / yr (International) / €2,000 – €9,000 (Subsidized Bilingual/AEFE)", "€100 – €350", "€800 – €2,500", "Cafeteria lunch, school bus, books & laptops."),
            "Public": ("€0 – €1,200 / yr (State-funded for residents; minimal material/activity contributions)", "€0 – €100", "€0", "Textbooks (varies by municipality), transit card, excursions."),
        },
    },
    "asia": {
        "currency": "Local Currency / USD Equivalent",
        "calendar": "August/September – June (International) or Spring/April (East & South Asia)",
        "regulator": "National Ministry of Education & CIS / IBO / WASC / Cambridge",
        "visa": "Host-country Student Visa or Parent Employment/Diplomatic Dependent Pass required for foreign nationals.",
        "assessments": {
            "Boarding": "Previous academic transcripts, English/Math diagnostic testing, essays, and student interview.",
            "Day": "Grade-appropriate MAP/WIDA or written placement + school records + family meeting.",
            "Public": "Competitive national/municipal entrance examinations for selective public schools.",
        },
        "fees": {
            "Boarding": ("$18,000 – $48,000 USD equivalent / yr (lower at national residential colleges)", "$100 – $400 USD", "$1,000 – $4,000 USD", "Boarding laundry/meals extras, uniforms, IB/IGCSE exam registration."),
            "Day": ("$12,000 – $36,000 USD equivalent / yr (International) / $1,500 – $6,000 (National private)", "$50 – $300 USD", "$500 – $3,000 USD", "School bus, midday meals, technology & capital levy."),
            "Public": ("$0 – $2,500 USD equivalent / yr (State-subsidized national stream)", "$0 – $50 USD", "$0 – $200 USD", "Uniforms, national exam registration, books."),
        },
    },
    "north-america": {
        "currency": "USD / Local Currency",
        "calendar": "August/September – May/June",
        "regulator": "National/Regional Ministries & Cognia / MSA / NEASC / IBO",
        "visa": "Host-country Student Permit or Parent Work Residency for foreign families.",
        "assessments": {
            "Boarding": "Academic transcripts, entrance exam (SSAT/MAP/national) & interview.",
            "Day": "Admission exam, bilingual screening, and prior report cards.",
            "Public": "National/District placement exam (e.g., PEP in Jamaica, regional STEM entry) with local residency.",
        },
        "fees": {
            "Boarding": ("$18,000 – $55,000 USD equivalent / yr (Public Grant-Aided Caribbean boarding is largely state-subsidized)", "$50 – $250 USD", "$500 – $2,500 USD", "Uniforms, books, external CSEC/CAPE/IB fees."),
            "Day": ("$8,000 – $24,000 USD equivalent / yr (International Mexico/Central America)", "$100 – $300 USD", "$800 – $2,500 USD registration", "Transport, cafeteria, exam entries."),
            "Public": ("$0 – $800 USD equivalent / yr (Grant-aided / Public schools)", "$0 – $50", "$0", "Uniforms, books, CSEC/CAPE exam fees."),
        },
    },
    "south-america": {
        "currency": "Local Currency / USD Equivalent",
        "calendar": "February/March – December (Southern Cone) or August/September – June (Colombia / US-calendar Intl)",
        "regulator": "National Ministry of Education & Cognia / NEASC / IBO / Cambridge",
        "visa": "Temporary Student Visa or Parent Work/Mercosur Residence Visa required for non-citizens.",
        "assessments": {
            "Boarding": "Previous transcripts, bilingual fluency diagnostic, and family interview.",
            "Day": "Bilingual academic placement evaluation, 2 years transcripts, and family interview.",
            "Public": "Selective university entrance/pre-preparatory course (e.g., CNBA/Pellegrini admission exam).",
        },
        "fees": {
            "Boarding": ("$14,000 – $32,000 USD equivalent / yr", "$100 – $300 USD", "$1,000 – $3,000 USD", "Uniforms, boarding activities, IB/IGCSE fees."),
            "Day": ("$9,000 – $28,000 USD equivalent / yr (International/Bilingual Private)", "$100 – $300 USD", "$1,000 – $4,000 USD capital/matriculation", "School bus, cafeteria lunch, books & external IB/Cambridge exams."),
            "Public": ("$0 – $500 USD equivalent / yr (National university-affiliated colleges)", "$0", "$0", "Course booklets & optional student association dues."),
        },
    },
    "africa": {
        "currency": "Local Currency / USD Equivalent",
        "calendar": "September – June (North/West Africa) or January – November (East/Southern Africa)",
        "regulator": "National Ministry of Education & CIS / COBIS / AEFE / IBO",
        "visa": "Student Pass / Dependent Residence Permit issued via immigration authorities.",
        "assessments": {
            "Boarding": "National selection merit scores or private school Common Entrance / CAT4 evaluation.",
            "Day": "English/French & Mathematics placement tests + prior reports + parent interview.",
            "Public": "Competitive national secondary examination cutoff (NECTA, KCSE, BECE, etc.).",
        },
        "fees": {
            "Boarding": ("$4,000 – $28,000 USD equivalent / yr (Public national boarding far lower)", "$30 – $250 USD", "$200 – $2,000 USD", "Uniforms, boarding kit, medical cover, external exam fees."),
            "Day": ("$6,000 – $26,000 USD equivalent / yr (International Baccalaureate/American/British)", "$50 – $250 USD", "$500 – $2,500 USD", "Bus transport, cafeteria, exam registrations."),
            "Public": ("$0 – $900 USD equivalent / yr (Subsidized National Secondary)", "$0 – $25", "$0 – $100", "Uniforms, supplies, national exam fees."),
        },
    },
    "oceania": {
        "currency": "Local Currency / USD Equivalent",
        "calendar": "Late January/February – December (4 Terms)",
        "regulator": "National/State Education Ministry (NZQA, NESA, VCAA, Fiji MOE)",
        "visa": "Student Visa required for non-citizens/non-residents with approved caregiver/homestay arrangements.",
        "assessments": {
            "Boarding": "Academic transcripts, entrance exam (scholarship/ACER or national Year 8/Year 10 placement), and interview.",
            "Day": "Transcripts + placement interview or regional high school enrollment zone/national merit selection.",
            "Public": "Selective entrance testing or catchment eligibility.",
        },
        "fees": {
            "Boarding": ("$1,500 – $35,000 USD equivalent / yr (Fiji national boarding subsidized; AU/NZ independent highest)", "$20 – $250 USD", "$100 – $2,000 USD", "Uniforms, boarding meals/kit, external exams."),
            "Day": ("$2,000 – $24,000 USD equivalent / yr (Independent/International)", "$50 – $200 USD", "$200 – $1,500 USD", "Bus transport, stationery, sports/music levies."),
            "Public": ("$0 – $600 USD equivalent / yr (Citizens; international student fees higher in AU/NZ)", "$0", "$0", "Uniforms, school contributions, NCEA/national exam charges."),
        },
    },
}

# Verified real hospitals, major transport airports/stations, and parent-friendly hotels by major education hub.
VERIFIED_CITY_AMENITIES: dict[str, dict[str, list[str]]] = {
    "windsor": {
        "hospitals": ["King Edward VII Hospital (Windsor)", "Wexham Park Hospital (Slough, A&E)", "St Mark's Hospital (Maidenhead)"],
        "transport": ["London Heathrow Airport (LHR, ~15 min)", "Windsor & Eton Riverside Rail (South Western Railway to London Waterloo)", "Windsor & Eton Central Rail (GWR via Slough)"],
        "hotels": ["The Christopher Hotel (Eton High Street)", "Macdonald Windsor Hotel", "Sir Christopher Wren Hotel & Spa"],
    },
    "london": {
        "hospitals": ["St Thomas' Hospital (Central London)", "Chelsea and Westminster Hospital", "UCLH University College Hospital", "King's College Hospital"],
        "transport": ["London Heathrow (LHR) & Gatwick (LGW) Airports", "London Underground (District, Piccadilly, Circle lines)", "London St Pancras / Waterloo / Paddington Rail Terminals"],
        "hotels": ["The Bailey's Hotel London", "The Westminster London (Curio Collection)", "Premier Inn London Waterloo / Kensington"],
    },
    "winchester": {
        "hospitals": ["Royal Hampshire County Hospital (Winchester, A&E)"],
        "transport": ["Southampton Airport (SOU, ~15 min)", "London Heathrow Airport (LHR, ~55 min)", "Winchester Railway Station (South Western Railway to London Waterloo)"],
        "hotels": ["The Winchester Hotel & Spa", "Wykeham Arms", "Hotel du Vin Winchester"],
    },
    "andover": {
        "hospitals": ["Lawrence General Hospital (Lawrence, MA)", "Holy Family Hospital (Methuen, MA)", "New London Hospital / Exeter Hospital corridors"],
        "transport": ["Boston Logan International Airport (BOS, ~35 min)", "Manchester-Boston Regional Airport (MHT, ~35 min)", "Andover MBTA Commuter Rail (Haverhill Line to Boston North Station)"],
        "hotels": ["Andover Inn (on Phillips Academy campus)", "SpringHill Suites Boston/Andover", "DoubleTree by Hilton Boston-Andover"],
    },
    "exeter": {
        "hospitals": ["Exeter Hospital (Acute Care & Emergency)", "Portsmouth Regional Hospital (~20 min)"],
        "transport": ["Portsmouth International Airport at Pease (PSM)", "Boston Logan International Airport (BOS, ~60 min)", "Exeter Amtrak Downeaster Station (to Boston North Station)"],
        "hotels": ["The Exeter Inn (campus adjacent)", "Hampton Inn & Suites Exeter", "Fairfield Inn & Suites Portsmouth Exeter"],
    },
    "boston": {
        "hospitals": ["Massachusetts General Hospital (MGH)", "Boston Children's Hospital", "Brigham and Women's Hospital"],
        "transport": ["Boston Logan International Airport (BOS)", "MBTA Green, Orange & Red Rapid Transit Lines", "Boston South Station & Back Bay Amtrak"],
        "hotels": ["Fairmont Copley Plaza", "The Liberty Hotel", "Hilton Boston Back Bay"],
    },
    "new-york-city": {
        "hospitals": ["NewYork-Presbyterian Hospital", "Mount Sinai Hospital", "NYU Langone Health"],
        "transport": ["JFK, LaGuardia (LGA) & Newark (EWR) International Airports", "NYC Subway (MTA)", "Grand Central Terminal & Penn Station"],
        "hotels": ["1 Hotel Central Park", "The Pierre / Upper East Side Residences", "The Plaza New York"],
    },
    "wallingford": {
        "hospitals": ["MidState Medical Center (Meriden, ~10 min)", "Yale New Haven Hospital (~20 min)"],
        "transport": ["Bradley International Airport (BDL, ~35 min)", "Wallingford Amtrak / CTrail Station (Hartford Line)"],
        "hotels": ["Courtyard by Marriott New Haven Wallingford", "Hilton Garden Inn Wallingford/Meriden", "Omni New Haven Hotel at Yale"],
    },
    "concord": {
        "hospitals": ["Concord Hospital (Regional Medical Center)"],
        "transport": ["Manchester-Boston Regional Airport (MHT, ~25 min)", "Boston Logan Airport (BOS, ~75 min)", "Concord Trailways Intercity Coach"],
        "hotels": ["The Hotel Concord", "Centennial Hotel Concord", "Courtyard by Marriott Concord"],
    },
    "rolle": {
        "hospitals": ["Hôpital de Morges (EHC, ~10 min)", "CHUV University Hospital Lausanne (~25 min)", "HUG Geneva University Hospitals"],
        "transport": ["Geneva International Airport (GVA, ~25 min)", "Rolle SBB CFF FFS Railway Station (direct Geneva–Lausanne)"],
        "hotels": ["Hostellerie du Château (Rolle)", "Hotel de la Plage", "La Barcarolle (Prangins)"],
    },
    "geneva": {
        "hospitals": ["Hôpitaux Universitaires de Genève (HUG)", "Hôpital de La Tour (Meyrin)", "Clinique des Grangettes"],
        "transport": ["Geneva International Airport (GVA)", "Gare de Genève-Cornavin (SBB / TGV Lyria)", "TPG Geneva Tram & Léman Express"],
        "hotels": ["Hotel d'Angleterre Geneva", "Mandarin Oriental Geneva", "Novotel Genève Centre"],
    },
    "zurich": {
        "hospitals": ["University Hospital Zurich (USZ)", "University Children's Hospital Zurich", "Klinik Hirslanden"],
        "transport": ["Zurich Airport (ZRH)", "Zürich Hauptbahnhof (SBB)", "VBZ Zurich Tram & S-Bahn"],
        "hotels": ["Baur au Lac", "Hotel Glockenhof Zürich", "Sorell Hotel Seefeld"],
    },
    "paris": {
        "hospitals": ["Hôpital Necker-Enfants Malades", "Hôpital Pitié-Salpêtrière (AP-HP)", "American Hospital of Paris (Neuilly)"],
        "transport": ["Paris Charles de Gaulle (CDG) & Orly (ORY) Airports", "Paris Métro & RER (RER B / Line 10 / Line 4)", "Gare du Nord / Gare Montparnasse"],
        "hotels": ["Hôtel Lutetia", "Select Hotel Rive Gauche (Sorbonne/Quartier Latin)", "Hôtel du Panthéon"],
    },
    "singapore": {
        "hospitals": ["National University Hospital (NUH)", "Gleneagles Hospital (Napier Road)", "Mount Elizabeth Hospital", "KK Women's and Children's Hospital"],
        "transport": ["Singapore Changi Airport (SIN)", "MRT Downtown Line (Tan Kah Kee / Sixth Ave / Botanic Gardens) & North-South Line"],
        "hotels": ["RELC International Hotel", "Shangri-La Singapore", "YOTEL Singapore Orchard Road"],
    },
    "new-delhi": {
        "hospitals": ["All India Institute of Medical Sciences (AIIMS New Delhi)", "Safdarjung Hospital", "Fortis Flt. Lt. Rajan Dhall Hospital (Vasant Kunj)", "Max Super Speciality Hospital (Saket)"],
        "transport": ["Indira Gandhi International Airport (DEL, ~20 min from R.K. Puram)", "Delhi Metro (Magenta Line RK Puram / Violet & Yellow Lines)", "New Delhi Railway Station"],
        "hotels": ["Hyatt Regency Delhi", "Taj Palace New Delhi", "Jaypee Vasant Continental"],
    },
    "dehradun": {
        "hospitals": ["Max Super Speciality Hospital Dehradun", "Shri Mahant Indiresh Hospital", "Synergy Institute of Medical Sciences"],
        "transport": ["Dehradun Jolly Grant Airport (DED, ~45 min)", "Dehradun Railway Station", "Delhi–Dehradun Expressway Corridor"],
        "hotels": ["Hyatt Regency Dehradun Resort & Spa", "Four Points by Sheraton Dehradun", "Hotel Madhuban"],
    },
    "mussoorie": {
        "hospitals": ["Landour Community Hospital (Mussoorie)", "St Mary's Hospital", "Max Super Speciality Hospital (Dehradun foothills)"],
        "transport": ["Dehradun Jolly Grant Airport (DED, ~90 min)", "Dehradun Railway Station (~60 min hill ascent)"],
        "hotels": ["The Claridges Nabha Residence", "JW Marriott Mussoorie Walnut Grove", "Savoy Welcomhotel Mussoorie"],
    },
    "mumbai": {
        "hospitals": ["Lilavati Hospital (Bandra)", "Kokilaben Dhirubhai Ambani Hospital", "Breach Candy Hospital Trust", "Sir H. N. Reliance Foundation Hospital"],
        "transport": ["Chhatrapati Shivaji Maharaj International Airport (BOM)", "Mumbai Metro (Aqua Line 3 & Yellow/Red Lines) & Western/Central Suburban Rail"],
        "hotels": ["Sofitel Mumbai BKC", "Trident Bandra Kurla", "The Taj Mahal Palace (Colaba)"],
    },
    "tokyo": {
        "hospitals": ["St. Luke's International Hospital (Tsukiji)", "University of Tokyo Hospital", "Keio University Hospital"],
        "transport": ["Tokyo Haneda (HND) & Narita (NRT) Airports", "JR Yamanote Line & Tokyo Metro Subway"],
        "hotels": ["The Capitol Hotel Tokyu", "Park Hyatt Tokyo", "Mandarin Oriental Tokyo"],
    },
    "dubai": {
        "hospitals": ["Mediclinic City Hospital", "American Hospital Dubai", "King's College Hospital London (Dubai Hills)"],
        "transport": ["Dubai International Airport (DXB) & Al Maktoum (DWC)", "Dubai Metro Red & Green Lines", "RTA Public Bus & Tram"],
        "hotels": ["Grosvenor House Dubai", "Address Downtown", "Premier Inn Dubai Ibn Battuta / Al Jaddaf"],
    },
    "abu-dhabi": {
        "hospitals": ["Cleveland Clinic Abu Dhabi", "Sheikh Shakhbout Medical City", "Mediclinic Al Noor Hospital"],
        "transport": ["Zayed International Airport (AUH)", "Abu Dhabi Express Bus & Airport Shuttles"],
        "hotels": ["The St. Regis Saadiyat Island Resort", "Rosewood Abu Dhabi", "Southern Sun Abu Dhabi"],
    },
    "toronto": {
        "hospitals": ["Hospital for Sick Children (SickKids)", "Toronto General Hospital (UHN)", "Sunnybrook Health Sciences Centre"],
        "transport": ["Toronto Pearson International Airport (YYZ)", "Billy Bishop Toronto City Airport (YTZ)", "TTC Subway & GO Transit Rail"],
        "hotels": ["Fairmont Royal York", "Kimpton Saint George Hotel", "Chelsea Hotel Toronto"],
    },
    "sydney": {
        "hospitals": ["Royal Prince Alfred Hospital", "St Vincent's Hospital Sydney", "Sydney Children's Hospital (Randwick)"],
        "transport": ["Sydney Kingsford Smith Airport (SYD)", "Sydney Trains & Sydney Metro (North Shore / City Lines)"],
        "hotels": ["Shangri-La Sydney", "The Langham Sydney", "Novotel Sydney Central"],
    },
    "melbourne": {
        "hospitals": ["The Alfred Hospital", "Royal Melbourne Hospital", "Royal Children's Hospital Melbourne"],
        "transport": ["Melbourne Tullamarine Airport (MEL)", "Metro Trains Melbourne & Yarra Trams"],
        "hotels": ["The Langham Melbourne", "Grand Hyatt Melbourne", "Pullman Melbourne on the Park"],
    },
    "lahore": {
        "hospitals": ["Shaukat Khanum Memorial Cancer Hospital", "Services Hospital Lahore", "Doctors Hospital & Medical Center"],
        "transport": ["Allama Iqbal International Airport (LHE)", "Lahore Metrobus & Orange Line Metro Train"],
        "hotels": ["Pearl Continental Hotel Lahore", "Avari Lahore", "The Nishat Hotel Gulberg"],
    },
    "nairobi": {
        "hospitals": ["The Nairobi Hospital", "Aga Khan University Hospital Nairobi", "MP Shah Hospital"],
        "transport": ["Jomo Kenyatta International Airport (NBO)", "Wilson Airport (WIL)", "Nairobi Expressway Corridor"],
        "hotels": ["Fairmont The Norfolk", "Villa Rosa Kempinski", "Nairobi Serena Hotel"],
    },
    "lagos": {
        "hospitals": ["Reddington Hospital (Victoria Island / Ikeja)", "Lagoon Hospital (Ikoyi / Victoria Island)", "Evercare Hospital Lekki"],
        "transport": ["Murtala Muhammed International Airport (LOS)", "Lagos Blue & Red Rail Lines / Lekki-Ikoyi Link"],
        "hotels": ["Eko Hotels & Suites (Victoria Island)", "The Wheatbaker (Ikoyi)", "Radisson Blu Anchorage Hotel"],
    },
    "cairo": {
        "hospitals": ["As-Salam International Hospital (Maadi)", "Dar Al Fouad Hospital", "Saudi German Hospital Cairo"],
        "transport": ["Cairo International Airport (CAI)", "Cairo Metro (Line 1 Maadi / Line 3)", "Monorail New Cairo Corridor"],
        "hotels": ["Four Seasons Hotel Cairo at Nile Plaza", "Holiday Inn Cairo Maadi", "Dusit Thani LakeView Cairo"],
    },
    "cape-town": {
        "hospitals": ["Red Cross War Memorial Children's Hospital (Rondebosch)", "Life Vincent Pallotti Hospital", "Groote Schuur Hospital"],
        "transport": ["Cape Town International Airport (CPT)", "Southern Suburbs Metrorail & MyCiTi Bus"],
        "hotels": ["Belmond Mount Nelson Hotel", "Southern Sun Newlands", "The Vineyard Hotel (Newlands)"],
    },
    "johannesburg": {
        "hospitals": ["Netcare Milpark Hospital", "Charlotte Maxeke Johannesburg Academic Hospital", "Netcare Sunninghill / Morningside Mediclinic"],
        "transport": ["O. R. Tambo International Airport (JNB)", "Gautrain High-Speed Rail (Sandton / Rosebank)"],
        "hotels": ["Four Seasons Hotel The Westcliff", "The Peech Hotel (Melrose)", "Radisson Blu Gautrain Hotel Sandton"],
    },
    "sao-paulo": {
        "hospitals": ["Hospital Israelita Albert Einstein (Morumbi)", "Hospital Sírio-Libanês", "Hospital do Coração (HCor)"],
        "transport": ["São Paulo/Guarulhos International Airport (GRU)", "Congonhas Airport (CGH)", "São Paulo Metro & CPTM"],
        "hotels": ["Grand Hyatt São Paulo (Brooklin/Morumbi corridor)", "Tivoli Mofarrej São Paulo", "Hotel Unique"],
    },
    "suva": {
        "hospitals": ["Colonial War Memorial (CWM) Hospital (Suva)", "Oceania Hospitals Pte Ltd (Suva)"],
        "transport": ["Nausori International Airport (SUV, ~30 min)", "Nadi International Airport (NAN)", "Kings / Queens Highway Coaches"],
        "hotels": ["Grand Pacific Hotel Suva", "Holiday Inn Suva", "Tanoa Plaza Hotel Suva"],
    },
}


def get_country_profile(country_slug: str, region_slug: str) -> dict[str, Any]:
    return COUNTRY_PROFILES.get(country_slug) or REGION_DEFAULTS.get(region_slug, REGION_DEFAULTS["europe"])


def _type_bucket(school_type: str) -> str:
    tokens = set(re.findall(r"[a-z]+", school_type.lower()))
    if tokens & {"public", "national", "government", "federal"}:
        return "Public"
    if "boarding" in tokens:
        return "Boarding"
    return "Day"


def get_fee_schedule(school: dict[str, Any], country: dict[str, Any], region: dict[str, Any]) -> dict[str, str]:
    prof = get_country_profile(country["slug"], region["slug"])
    bucket = _type_bucket(school["school_type"])
    tuition, app_fee, deposit, extras = prof["fees"].get(bucket, prof["fees"]["Day"])
    aid = (
        "Tuition-free or statutory public rates for eligible citizens/residents; merit scholarships & fee waivers available."
        if bucket == "Public"
        else "Merit, music/sports scholarships and need-based financial aid / bursaries offered by major independent and boarding campuses."
    )
    return {
        "currency": prof["currency"],
        "bucket": bucket,
        "annual_tuition": tuition,
        "application_fee": app_fee,
        "admission_deposit": deposit,
        "additional_costs": extras,
        "financial_aid": aid,
        "disclaimer": f"Estimated 2025/2026 academic benchmark for {bucket} institutions in {country['name']}. Confirm exact grade-level fee schedules and VAT/levies with the school's admissions office.",
    }


def get_admissions_guide(school: dict[str, Any], country: dict[str, Any], region: dict[str, Any]) -> dict[str, Any]:
    prof = get_country_profile(country["slug"], region["slug"])
    bucket = _type_bucket(school["school_type"])
    assessment = prof["assessments"].get(bucket, prof["assessments"]["Day"])
    lead_time = "12–18 months ahead of entry" if bucket == "Boarding" else "6–12 months ahead of term start"
    steps = [
        f"Verify entry age ({school['ages']}) and curriculum match ({', '.join(school['curriculum'][:3])}) at least {lead_time}.",
        f"Complete registration / application form and sit required evaluations: {assessment}",
        f"Submit prior 2–3 years academic transcripts, language proficiency, teacher reference, and Transfer Certificate / passport ID.",
        f"Receive offer, pay enrollment/caution deposit, finalize student visa or guardianship (if international), and join orientation.",
    ]
    docs = [
        "Official academic transcripts / progress reports (past 2–3 years)",
        "Birth certificate & valid passport / national residency ID",
        "Transfer Certificate (TC) / Leaving Certificate from current school",
        "Immunization record & emergency medical consent",
        "Confidential headteacher or counselor recommendation (boarding & selective tracks)",
    ]
    return {
        "calendar": prof["calendar"],
        "regulator": prof["regulator"],
        "visa": prof["visa"],
        "assessment": assessment,
        "lead_time": lead_time,
        "steps": steps,
        "documents": docs,
    }


def get_three_checklists(school: dict[str, Any], country: dict[str, Any], region: dict[str, Any], fees: dict[str, str], admissions: dict[str, Any]) -> dict[str, list[str]]:
    is_boarding = "boarding" in school["school_type"].lower()
    locals_list = [
        f"Confirm academic year alignment ({admissions['calendar']}) and {country['name']} national exam/certificate equivalence.",
        f"Prepare local birth certificate, Transfer Certificate (TC), and immunization records prior to registration deadlines.",
        f"Check catchment / boarding eligibility ({school['school_type']}, ages {school['ages']}) and daily commuter transport options in {school['city']}.",
        f"Review merit scholarships, sibling discounts, or statutory resident rates ({fees['annual_tuition']}).",
        f"Verify language of instruction readiness ({', '.join(school['languages'])}).",
    ]
    intl_list = [
        f"Check student residency / visa rules: {admissions['visa']}",
        f"Plan application {admissions['lead_time']} and book required remote assessments ({admissions['assessment'].split('.')[0]}).",
        "Verify English as an Additional Language (EAL) support or bilingual bridge tracks if transitioning curricula.",
        "Arrange legalized/apostilled transcripts and certified English translations before visa filing.",
        "Confirm airport arrival transfers, student health insurance, and licensed local guardianship." if is_boarding else f"Confirm family housing proximity in {school['city']} and daily school bus coverage.",
    ]
    parents_list = [
        f"Audit full Year-1 budget: tuition ({fees['annual_tuition']}), registration ({fees['application_fee']}), deposit ({fees['admission_deposit']}), plus ~15–25% for {fees['additional_costs'].lower()}",
        f"Inspect accreditation ({', '.join(school.get('accreditation') or ['National/International Board'])}) and {admissions['regulator']} standing.",
        "Review pastoral safeguarding ratio, nurse clinic access, and university/college counseling track record.",
        f"Confirm direct admissions contact details on {school['name']}'s verified profile before paying any fee.",
        "Tour campus classrooms, science labs, or boarding houses and check nearby medical/hotel amenities below.",
    ]
    return {"locals": locals_list, "international": intl_list, "parents": parents_list}


def get_nearby_ecosystem(school: dict[str, Any], all_schools: list[dict[str, Any]], country: dict[str, Any]) -> dict[str, Any]:
    city_key = school["city_slug"]
    city_info = VERIFIED_CITY_AMENITIES.get(city_key)
    hospitals = list(city_info["hospitals"]) if city_info else [
        f"Primary regional referral hospitals and emergency medical clinics serving {school['city']}, {school['state']} ({country['name']}).",
        f"On-campus school infirmary / registered nursing staff coordinates urgent transfers to accredited hospitals in {school['city']}.",
    ]
    transport = list(city_info["transport"]) if city_info else [
        f"Regional rail, metro/bus corridors linking {school['city']} with {country['capital']} international aviation gateways.",
        "School-operated dedicated bus routes and verified parent drop-off zones (confirm exact route maps with admissions).",
    ]
    hotels = list(city_info["hotels"]) if city_info else [
        f"Business & family hotels located near {school['city']} town center and {country['capital']} diplomatic/university districts for parent campus tours and graduation weekends.",
    ]

    same_city = [s for s in all_schools if s["country"] == country["slug"] and s["slug"] != school["slug"] and s["city_slug"] == city_key]
    same_country = [s for s in all_schools if s["country"] == country["slug"] and s["slug"] != school["slug"] and s["city_slug"] != city_key]
    nearby_peers = (same_city + same_country)[:6]

    return {
        "has_verified_landmarks": bool(city_info),
        "hospitals": hospitals,
        "transport": transport,
        "hotels": hotels,
        "nearby_schools": nearby_peers,
    }


def get_comprehensive_faqs(
    school: dict[str, Any],
    country: dict[str, Any],
    region: dict[str, Any],
    admissions: dict[str, Any],
    fees: dict[str, str],
    ecosystem: dict[str, Any],
    alumni_list: list[dict[str, Any]],
) -> list[dict[str, str]]:
    curr_str = ", ".join(school["curriculum"])
    lang_str = ", ".join(school["languages"])
    peer_names = ", ".join(s["name"] for s in ecosystem["nearby_schools"][:3]) or f"other top institutions in {country['name']}"
    hosp_str = "; ".join(ecosystem["hospitals"][:2])
    trans_str = "; ".join(ecosystem["transport"][:2])
    faqs = [
        {
            "q": f"Where is {school['name']} located and what is its Schoolopedia World Rank?",
            "a": f"{school['name']} is located in {school['city']}, {school['state']}, {country['name']} ({region['name']}). It holds Schoolopedia World Rank #{school['world_rank']} (Country Rank #{school['country_rank']} in {country['name']}) with a checklist score of {school['total_score']}/100.",
        },
        {
            "q": f"How much are the tuition fees and admission fees at {school['name']}?",
            "a": f"Estimated {country['name']} {fees['bucket'].lower()} benchmarks for {school['name']} are {fees['annual_tuition']} per year ({fees['currency']}), with an application fee around {fees['application_fee']} and an admission/registration deposit of {fees['admission_deposit']}. Additional costs typically include {fees['additional_costs']}. {fees['financial_aid']}",
        },
        {
            "q": f"How do you apply to {school['name']} and what entrance exams are required?",
            "a": f"Families should begin {admissions['lead_time']} for the {admissions['calendar']} cycle. Typical admission steps require: {admissions['assessment']} Required paperwork includes prior academic transcripts, passport/birth ID, immunization records, and Transfer Certificate.",
        },
        {
            "q": f"Can international students apply to {school['name']} and what visa is needed in {country['name']}?",
            "a": f"Yes, eligible international applicants are evaluated alongside local candidates ({school['gender']}, ages {school['ages']}). International families should review {country['name']} residency requirements: {admissions['visa']}",
        },
        {
            "q": f"What curriculum, languages, and accreditation does {school['name']} offer?",
            "a": f"{school['name']} delivers {curr_str} instruction in {lang_str}. Oversight and accreditation align with {admissions['regulator']}" + (f" ({', '.join(school['accreditation'])})" if school.get("accreditation") else "") + ".",
        },
        {
            "q": f"What hospitals, transport hubs, and nearby schools are close to {school['name']}?",
            "a": f"Healthcare access near {school['city']} includes {hosp_str}. Key transport links include {trans_str}. Nearby ranked schools in {country['name']} include {peer_names}.",
        },
        {
            "q": f"What should parents and local families check before enrolling at {school['name']}?",
            "a": f"Locals should confirm {country['name']} board equivalence and catchment/boarding timelines; international parents should check visa/guardianship rules and EAL language support; all parents should audit hidden costs (uniforms, external {curr_str} exam fees, transport) and contact {school.get('email') or 'the school admissions desk'} directly.",
        },
    ]
    if alumni_list:
        faqs.append(
            {
                "q": f"Which notable personalities attended {school['name']}?",
                "a": f"Documented notable alumni of {school['name']} include " + "; ".join(f"{a['name']} ({a['attended']}, {a['known_for']})" for a in alumni_list) + ".",
            }
        )
    elif school.get("website") or school.get("phone"):
        faqs.append(
            {
                "q": f"How can families contact {school['name']} admissions directly?",
                "a": f"Verified institutional contact records for {school['name']} list website {school.get('website') or 'pending'}, phone {school.get('phone') or 'pending'}, and admissions email {school.get('email') or 'pending'}.",
            }
        )
    return faqs
