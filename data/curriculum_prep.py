"""Structured curriculum architectures and learning preparation playbooks by board, country, and school type."""

from __future__ import annotations

from typing import Any

CURRICULUM_PROFILES: dict[str, dict[str, Any]] = {
    "ib": {
        "code": "IB",
        "title": "International Baccalaureate (IB Continuum / Diploma)",
        "grading": "45 points max (6 subject groups × 7 pts + 3 core pts for TOK & Extended Essay)",
        "stages": "PYP (ages 3–12) → MYP (ages 11–16) → Diploma Programme / CP (ages 16–19)",
        "assessment": "Combination of moderated Internal Assessments (20–30%), Extended Essay (4,000 words), Theory of Knowledge exhibition/essay, and May/November external exams.",
        "entrance_prep": "Practice English/language analytical writing, conceptual math problem-solving (algebra & data reasoning), and reading comprehension; many IB schools also use CAT4 or MAP Growth diagnostics.",
        "study_habits": [
            "Reserve 6–8 structured weeks per term for Internal Assessments (IA) and Extended Essay drafting rather than cramming before final exams.",
            "Maintain a weekly CAS (Creativity, Activity, Service) reflection log tied to genuine long-term student initiatives.",
            "Pair Higher Level (HL) note synthesis with official IB command-term flashcards ('evaluate', 'discuss', 'compare').",
        ],
        "official_url": "https://www.ibo.org/programmes/",
        "official_label": "IBO Official Programme Guide",
    },
    "a-level": {
        "code": "A-Level",
        "title": "Cambridge International / UK GCE A-Level",
        "grading": "A* to E across 3–4 focused specialist subjects (+ optional EPQ research project)",
        "stages": "Sixth Form / Years 12–13 (ages 16–18); typically follows IGCSE or GCSE foundations",
        "assessment": "Linear or staged modular written papers, science practical endorsements, and essay-based source analysis moderated by Cambridge International, Edexcel, AQA, or OCR.",
        "entrance_prep": "Target grade 7–9 / A–A* mastery in chosen A-Level prerequisite subjects, timed quantitative reasoning, and structured 45-minute academic essays for competitive Sixth Form entry.",
        "study_habits": [
            "Match 3–4 A-Level subject choices directly to intended university degree prerequisites (e.g., Further Maths for Engineering, Chemistry for Medicine).",
            "Start timed past-paper cycles and examiner mark-scheme reviews at least 16 weeks before May/June or October/November series.",
            "Read one foundational university-level book per subject annually to strengthen Oxbridge/Russell Group seminar readiness.",
        ],
        "official_url": "https://www.cambridgeinternational.org/programmes-and-qualifications/cambridge-advanced/cambridge-international-as-and-a-levels/",
        "official_label": "Cambridge A-Level Syllabus",
    },
    "igcse": {
        "code": "IGCSE / GCSE",
        "title": "Cambridge IGCSE / UK GCSE",
        "grading": "9–1 (UK) or A*–G (Cambridge International) across 8–10 core and elective subjects",
        "stages": "Years 10–11 (ages 14–16), bridging lower secondary foundations to A-Level or IB DP",
        "assessment": "Written external examinations across Languages, Mathematics, Sciences, Humanities, and Electives, with oral/practical components where applicable.",
        "entrance_prep": "Strengthen core numeracy (fractions, algebra, geometry), grammar/inference reading, and concise structured paragraph writing across English and first/second languages.",
        "study_habits": [
            "Build a balanced revision timetable mixing active recall across 8–10 subjects 3 months before mock exams.",
            "Keep a lab-skills and command-word error log after every Physics, Chemistry, and Biology practical paper.",
            "Use official examiner reports to eliminate recurring mark-loss mistakes on extended response questions.",
        ],
        "official_url": "https://www.cambridgeinternational.org/programmes-and-qualifications/cambridge-upper-secondary/cambridge-igcse/",
        "official_label": "Cambridge IGCSE Guide",
    },
    "ap": {
        "code": "AP",
        "title": "College Board Advanced Placement (AP)",
        "grading": "1–5 AP Exam scale (3+ qualifying; 4–5 competitive for university credit & placement)",
        "stages": "Grades 9–12 / High School (ages 14–18), often combined with Honors & AP Capstone",
        "assessment": "Annual May external exams combining timed multiple-choice sections with Free-Response Questions (FRQs), Document-Based Questions (DBQs), or studio/research portfolios.",
        "entrance_prep": "Build reading stamina on primary historical/scientific sources, algebra-to-calculus readiness, and standardized diagnostic readiness (SSAT, ISEE, PSAT, or SAT Foundations).",
        "study_habits": [
            "Limit concurrent AP loads strategically (typically 2–4 strong APs per year in Grades 11–12) so depth beats burnout.",
            "Practice timed AP Free-Response Questions weekly against official College Board scoring rubrics.",
            "Combine AP Classroom unit progress checks with Khan Academy concept mastery before spring mock exams.",
        ],
        "official_url": "https://apstudents.collegeboard.org/",
        "official_label": "College Board AP Central",
    },
    "cbse": {
        "code": "CBSE",
        "title": "Central Board of Secondary Education (CBSE)",
        "grading": "Percentage & positional grade scale (A1–E); Class 10 & Class 12 national board exams",
        "stages": "Primary (I–V) → Middle (VI–VIII) → Secondary (IX–X) → Senior Secondary (XI–XII: Science, Commerce, Humanities)",
        "assessment": "NCERT-aligned external theory papers (70–80%) plus internal school practicals, lab records, and competency-based assessments (20–30%).",
        "entrance_prep": "Focus on thorough NCERT textbook fundamentals, Olympiad/mental-math accuracy, language comprehension, and school-specific diagnostic interviews (plus parallel JEE/NEET/CUET basics from Class 11 if targeting Indian national universities).",
        "study_habits": [
            "Master every NCERT example, diagram, and back-exercise before moving to supplemental reference banks.",
            "Dedicate weekends in Class 12 to full 3-hour timed sample-paper simulations following CBSE marking schemes.",
            "Keep practical files, project viva prep, and global university portfolio essays synchronized by October.",
        ],
        "official_url": "https://cbseacademic.nic.in/",
        "official_label": "CBSE Academic Portal",
    },
    "icse": {
        "code": "ICSE / ISC",
        "title": "CISCE Curriculum (ICSE Class 10 / ISC Class 12)",
        "grading": "Percentage score across English, Mathematics, Sciences, Humanities, and Electives",
        "stages": "Primary/Middle → ICSE (Classes IX–X) → ISC Senior Secondary (Classes XI–XII)",
        "assessment": "Comprehensive external written papers paired with substantial internal project work, laboratory practicals, and English literature analysis.",
        "entrance_prep": "Prioritize strong English composition and literature fluency alongside foundational Mathematics, Science reasoning, and analytical comprehension.",
        "study_habits": [
            "Treat English Language & Literature as a daily pillar since strong writing elevates scores across every CISCE subject.",
            "Complete internal project research and lab viva notebooks early to protect December–February board revision.",
            "Practice structured step-wise proofs and neat labeled diagrams for Science and Mathematics papers.",
        ],
        "official_url": "https://cisce.org/",
        "official_label": "CISCE Official Curriculum",
    },
    "french-bac": {
        "code": "French Bac",
        "title": "French Baccalauréat / BFI (International Option)",
        "grading": "20-point scale (10/20 pass; 16+ Mention Très Bien; 14+ Bien; 12+ Assez Bien)",
        "stages": "Collège (Brevet, ages 11–15) → Lycée (Seconde, Première, Terminale, ages 15–18)",
        "assessment": "Contrôle continu (40% continuous assessment) + Épreuves finales (60%, including Philosophy, 2 Specialties, French exams, and the Grand Oral defense).",
        "entrance_prep": "Build fluent structured French essay methodology (dissertation & commentaire), bilingual readiness for BFI tracks, and oral presentation confidence.",
        "study_habits": [
            "Keep continuous assessment grades strong from Première onward since 40% of the final diploma locks in during school terms.",
            "Rehearse 5-minute Grand Oral presentations aloud starting in early spring of Terminale.",
            "Balance two core specialty tracks early with Parcoursup or international university requirements.",
        ],
        "official_url": "https://www.education.gouv.fr/",
        "official_label": "French Ministry of Education",
    },
    "swiss-matura": {
        "code": "Swiss Matura",
        "title": "Swiss Federal / Cantonal Matura (Maturité)",
        "grading": "6-point scale (6 highest, 4.0 pass), often bilingual German/French/English",
        "stages": "Gymnasium / Collège / Liceo (4–6 years leading to direct Swiss university access)",
        "assessment": "Written and oral federal/cantonal final examinations plus the independent Matura research paper (Travaille de Maturité / Maturaarbeit).",
        "entrance_prep": "Verify cantonal language-stream fluency (French, German, or Italian), algebra/geometry precision, and essay clarity before placement exams.",
        "study_habits": [
            "Treat the Maturaarbeit research paper as a multi-term university prep project with structured faculty milestones.",
            "Maintain consistent dual-language academic vocabulary across sciences and humanities.",
            "Review oral exam defense strategies alongside written past-paper sets.",
        ],
        "official_url": "https://www.sbfi.admin.ch/sbfi/en/home/education/matura.html",
        "official_label": "Swiss SERI Matura Guide",
    },
    "abitur": {
        "code": "Abitur",
        "title": "German Abitur (Allgemeine Hochschulreife)",
        "grading": "15-point upper secondary scale converted to 1.0 (best) – 4.0 (pass) final GPA",
        "stages": "Sekundarstufe I → Qualifikationsphase (Q1–Q4 / Grades 11–13)",
        "assessment": "Weighted semester course grades combined with 4–5 final written and oral Abitur examinations (Leistungskurse & Grundkurse).",
        "entrance_prep": "Build academic German proficiency (or bilingual bridge readiness), analytical text commentary, and rigorous math/science reasoning.",
        "study_habits": [
            "Track Qualification Phase semester points carefully since they contribute roughly two-thirds of the final Abitur score.",
            "Prepare concise spoken arguments for oral exams (Kolloquium / mündliche Prüfung).",
            "Align advanced Leistungskurse early with desired TU9, medical, or international university tracks.",
        ],
        "official_url": "https://www.kmk.org/",
        "official_label": "KMK German Education Portal",
    },
    "ieb": {
        "code": "IEB / NSC",
        "title": "South African IEB National Senior Certificate (NSC)",
        "grading": "7 achievement levels (80–100% = Level 7 distinction) across 7+ subjects",
        "stages": "GET Phase → FET Phase (Grades 10–12 Matric)",
        "assessment": "Continuous portfolio assessment (SBA) plus national/IEB external Matric papers and optional Advanced Programme (AP) Maths/English.",
        "entrance_prep": "Strengthen reading comprehension, core Mathematics, bilingual/additional language readiness (e.g., Afrikaans/isiZulu/French), and problem-solving portfolios.",
        "study_habits": [
            "Complete School-Based Assessment (SBA) tasks early with rigorous citations and source evaluation.",
            "Use IEB past papers from Grade 11 onward to master higher-order analytical questions.",
            "Consider Further Studies Mathematics/English if applying to global STEM or humanities degrees.",
        ],
        "official_url": "https://www.ieb.co.za/",
        "official_label": "IEB Official Assessment Body",
    },
    "atar": {
        "code": "ATAR / HSC / VCE",
        "title": "Australian Senior Secondary Certificate (ATAR Track)",
        "grading": "ATAR percentile rank up to 99.95 (derived from state HSC, VCE, QCE, SACE, or WACE)",
        "stages": "Years 7–10 Foundation → Years 11–12 Senior Certificate (ages 16–18)",
        "assessment": "State-moderated internal coursework/SACs paired with final external Year 12 state examinations.",
        "entrance_prep": "Build strong literacy, persuasive essay structure, quantitative problem-solving, and selective scholarship test readiness (ACER/EduTest where applicable).",
        "study_habits": [
            "Balance high-scaling strengths with subjects you genuinely enjoy performing consistently in.",
            "Keep term-by-term SAC/assessment notes indexed for fast October–November revision.",
            "Pair timed exam drills with official state examiner commentary.",
        ],
        "official_url": "https://www.australiancurriculum.edu.au/",
        "official_label": "Australian Curriculum Authority",
    },
    "default": {
        "code": "College-Prep",
        "title": "Accredited Secondary & University-Preparatory Curriculum",
        "grading": "Institutional GPA / National Certificate / External Standardized Assessment",
        "stages": "Lower Secondary Foundation → Upper Secondary Specialization & University Placement",
        "assessment": "Combination of seminar essays, laboratory coursework, continuous term assessments, and external national/international graduation exams.",
        "entrance_prep": "Prepare foundational reading comprehension, structured academic writing, core mathematics (algebra & geometry), and school interview/portfolio storytelling.",
        "study_habits": [
            "Build a weekly deep-work study schedule combining active recall, spaced review, and faculty office hours.",
            "Read primary texts and research articles beyond textbook summaries to build independent seminar confidence.",
            "Start university counseling checklists, standardized tests, and project portfolios 12–18 months before graduation.",
        ],
        "official_url": "https://www.khanacademy.org/",
        "official_label": "Khan Academy Free Prep Library",
    },
}


def _match_profile_key(curr_list: list[str], country_slug: str) -> str:
    joined = " ".join(c.lower() for c in curr_list)
    if "ib" in joined or "baccalaureate" in joined:
        return "ib"
    if "a-level" in joined or "a level" in joined or "gce" in joined or "pre-u" in joined:
        return "a-level"
    if "igcse" in joined or "gcse" in joined:
        return "igcse"
    if "ap" in joined or "advanced placement" in joined or "harkness" in joined:
        return "ap"
    if "cbse" in joined:
        return "cbse"
    if "icse" in joined or "isc" in joined:
        return "icse"
    if "french bac" in joined or "bfi" in joined or "aefe" in joined:
        return "french-bac"
    if "matura" in joined or "maturit" in joined:
        return "swiss-matura"
    if "abitur" in joined:
        return "abitur"
    if "ieb" in joined or "nsc" in joined:
        return "ieb"
    if any(tok in joined for tok in ("atar", "hsc", "vce", "qce", "wace", "sace")):
        return "atar"
    if country_slug == "india":
        return "cbse"
    if country_slug == "united-kingdom":
        return "a-level"
    if country_slug == "united-states":
        return "ap"
    if country_slug == "france":
        return "french-bac"
    if country_slug == "switzerland":
        return "swiss-matura"
    if country_slug == "germany":
        return "abitur"
    if country_slug == "australia":
        return "atar"
    if country_slug == "south-africa":
        return "ieb"
    return "default"


def get_curriculum_and_prep(school: dict[str, Any], country_slug: str) -> dict[str, Any]:
    """Return structured curriculum architecture and tailored learning prep playbook for a school."""
    currs = list(school.get("curriculum") or [])
    primary_key = _match_profile_key(currs, country_slug)
    matched_keys = [primary_key]
    for c in currs:
        k = _match_profile_key([c], "")
        if k != "default" and k not in matched_keys:
            matched_keys.append(k)

    primary = CURRICULUM_PROFILES[primary_key]
    secondary_notes = [
        {
            "code": CURRICULUM_PROFILES[k]["code"],
            "title": CURRICULUM_PROFILES[k]["title"],
            "grading": CURRICULUM_PROFILES[k]["grading"],
            "official_url": CURRICULUM_PROFILES[k]["official_url"],
            "official_label": CURRICULUM_PROFILES[k]["official_label"],
        }
        for k in matched_keys[1:3]
    ]

    school_type = str(school.get("school_type") or "").lower()
    if "boarding" in school_type:
        boarding_tip = "Practice independent evening study routines, time blocking without parent reminders, and dorm community collaboration before arrival."
    elif "international" in school_type:
        boarding_tip = "If transitioning curricula or languages, begin subject-specific English/host-language glossary practice 8–12 weeks ahead of Term 1."
    else:
        boarding_tip = "Establish a quiet post-commute review habit (45–60 focused minutes daily) plus regular check-ins with subject advisors."

    study_habits = [*primary["study_habits"], boarding_tip]

    prep_resources = [
        {"label": primary["official_label"], "url": primary["official_url"]},
        {"label": "Khan Academy Free Practice (Math, Science, Humanities)", "url": "https://www.khanacademy.org/"},
    ]
    for sec in secondary_notes:
        prep_resources.append({"label": sec["official_label"], "url": sec["official_url"]})

    # Add country-specific entrance exam note
    exam_note = primary["entrance_prep"]
    if country_slug == "united-kingdom":
        exam_note = "Common entry pathways include ISEB Common Pre-Tests (11+), 13+ Common Entrance / school scholarship papers, and 16+ Sixth Form subject papers with interviews. " + exam_note
    elif country_slug == "united-states":
        exam_note = "Selective US day and boarding academies typically evaluate SSAT or ISEE scores (where required), graded writing samples, math placement, and applicant interviews. " + exam_note
    elif country_slug == "india":
        exam_note = "Leading Indian schools evaluate grade-level English/Math readiness, school transcripts, and parent/student interaction; Class 11–12 cohorts often layer JEE/NEET/CUET or global SAT/IELTS prep. " + exam_note
    elif country_slug == "singapore":
        exam_note = "Singapore institutions review PSLE/DSA/IB readiness, bilingual proficiency, and analytical problem-solving alongside co-curricular character portfolios. " + exam_note

    return {
        "primary_title": primary["title"],
        "code": primary["code"],
        "grading": primary["grading"],
        "stages": primary["stages"],
        "assessment": primary["assessment"],
        "entrance_prep": exam_note,
        "study_habits": study_habits,
        "secondary_boards": secondary_notes,
        "resources": prep_resources[:4],
    }
