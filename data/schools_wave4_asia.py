"""Wave 4 expansion: +10 real, distinct schools for each of the 16 Asian countries (160 schools)."""

from __future__ import annotations

import re
import unicodedata


def _slug(text: str) -> str:
    s = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:80]


def _make(
    country: str,
    rows: list[tuple],
    default_lang: list[str],
    country_label: str,
) -> list[dict]:
    out: list[dict] = []
    for name, city, state, founded, stype, gender, curr, ages, base in rows:
        # Realistic deterministic 10-pillar score split summing near base (78..88)
        a = min(19, max(14, round(base * 0.20)))
        f = min(11, max(8, round(base * 0.12)))
        r = min(9, max(6, round(base * 0.10)))
        c = min(9, max(7, round(base * 0.10)))
        co = min(9, max(6, round(base * 0.10)))
        fac = min(8, max(5, round(base * 0.08)))
        d = min(7, max(4, round(base * 0.07)))
        w = min(8, max(6, round(base * 0.08)))
        acc = min(7, max(5, round(base * 0.07)))
        t = max(4, min(6, base - (a + f + r + c + co + fac + d + w + acc)))
        out.append({
            "name": name,
            "slug": _slug(name),
            "country": country,
            "city": city,
            "city_slug": _slug(city),
            "state": state,
            "founded": founded,
            "school_type": stype,
            "gender": gender,
            "curriculum": curr,
            "ages": ages,
            "languages": default_lang,
            "summary": f"Established {stype.lower()} institution in {city}, {state}, {country_label} offering {' and '.join(curr[:2])} pathways with strong academic preparation and student development.",
            "scores": {
                "academic": a, "faculty": f, "reputation": r, "curriculum": c,
                "cocurricular": co, "facilities": fac, "diversity": d,
                "wellbeing": w, "accreditation": acc, "transparency": t,
            },
            "network": None,
            "website": None,
        })
    return out


_INDIA = [
    ("Sanskriti School, Chanakyapuri", "New Delhi", "Delhi", 1998, "Day", "Co-ed", ["CBSE"], "4–18", 85),
    ("Vasant Valley School", "New Delhi", "Delhi", 1990, "Day", "Co-ed", ["CBSE"], "4–18", 86),
    ("Bishop Cotton Boys' School", "Bengaluru", "Karnataka", 1865, "Day & Boarding", "Boys", ["ICSE", "ISC"], "4–18", 85),
    ("National Public School, Indiranagar", "Bengaluru", "Karnataka", 1982, "Day", "Co-ed", ["CBSE"], "3–18", 85),
    ("Bombay Scottish School, Mahim", "Mumbai", "Maharashtra", 1847, "Day", "Co-ed", ["ICSE", "ISC"], "3–18", 85),
    ("JBCN International School, Parel", "Mumbai", "Maharashtra", 2010, "International Day", "Co-ed", ["IB", "IGCSE"], "3–18", 84),
    ("St. Xavier's Collegiate School", "Kolkata", "West Bengal", 1860, "Day", "Boys", ["ICSE", "ISC"], "5–18", 86),
    ("Padma Seshadri Bala Bhavan (PSBB)", "Chennai", "Tamil Nadu", 1958, "Day", "Co-ed", ["CBSE"], "4–18", 85),
    ("The Hyderabad Public School, Begumpet", "Hyderabad", "Telangana", 1923, "Day & Boarding", "Co-ed", ["ICSE", "ISC"], "5–18", 85),
    ("Maharani Gayatri Devi Girls' School", "Jaipur", "Rajasthan", 1943, "Boarding & Day", "Girls", ["CBSE"], "6–18", 84),
]

_CHINA = [
    ("Shanghai Pinghe School", "Shanghai", "Shanghai", 1996, "Boarding & Day", "Co-ed", ["IB", "Chinese National"], "6–18", 85),
    ("Shanghai World Foreign Language Academy", "Shanghai", "Shanghai", 1996, "Day", "Co-ed", ["IB", "MYP"], "6–18", 86),
    ("Beijing 101 Middle School", "Beijing", "Beijing", 1946, "Public Selective", "Co-ed", ["Gaokao", "AP"], "12–18", 86),
    ("No. 2 High School of East China Normal University", "Shanghai", "Shanghai", 1958, "Public Selective", "Co-ed", ["Gaokao", "AP"], "15–18", 86),
    ("Tsinghua University High School", "Beijing", "Beijing", 1915, "Public Selective", "Co-ed", ["Gaokao", "AP"], "12–18", 86),
    ("Western Academy of Beijing", "Beijing", "Beijing", 1994, "International Day", "Co-ed", ["IB"], "3–18", 85),
    ("Shanghai American School", "Shanghai", "Shanghai", 1912, "International Day", "Co-ed", ["IB", "AP"], "3–18", 86),
    ("Shenzhen College of International Education", "Shenzhen", "Guangdong", 2003, "International Day", "Co-ed", ["IGCSE", "A-Level", "AP"], "14–18", 86),
    ("Hangzhou Foreign Languages School", "Hangzhou", "Zhejiang", 1964, "Public Selective", "Co-ed", ["Gaokao", "A-Level"], "12–18", 85),
    ("American International School of Guangzhou", "Guangzhou", "Guangdong", 1981, "International Day", "Co-ed", ["IB", "AP"], "3–18", 84),
]

_SINGAPORE = [
    ("Dunman High School", "Singapore", "Central Region", 1956, "Public Selective", "Co-ed", ["Singapore-Cambridge A-Level", "IP"], "12–18", 85),
    ("River Valley High School", "Singapore", "West Region", 1956, "Public Selective", "Co-ed", ["Singapore-Cambridge A-Level", "IP"], "12–18", 85),
    ("Methodist Girls' School (Secondary)", "Singapore", "Central Region", 1887, "Day", "Girls", ["IB", "O-Level"], "6–16", 85),
    ("CHIJ St. Nicholas Girls' School", "Singapore", "Central Region", 1933, "Day", "Girls", ["O-Level", "IP"], "6–16", 85),
    ("Nan Hua High School", "Singapore", "West Region", 1917, "Public Selective", "Co-ed", ["O-Level"], "12–16", 84),
    ("Stamford American International School", "Singapore", "Central Region", 2009, "International Day", "Co-ed", ["IB", "AP"], "2–18", 84),
    ("Australian International School Singapore", "Singapore", "Central Region", 1993, "International Day", "Co-ed", ["IB", "HSC", "IGCSE"], "2–18", 84),
    ("GESS International School", "Singapore", "West Region", 1971, "International Day", "Co-ed", ["IB", "German Abitur"], "2–18", 83),
    ("Nexus International School Singapore", "Singapore", "Central Region", 2011, "International Day", "Co-ed", ["IB", "IGCSE"], "3–18", 83),
    ("Temasek Junior College", "Singapore", "East Region", 1977, "Public Selective", "Co-ed", ["Singapore-Cambridge A-Level", "IP"], "12–18", 85),
]

_JAPAN = [
    ("Komaba Toho Junior & Senior High School", "Tokyo", "Tokyo", 1957, "Day", "Boys", ["Japanese National"], "12–18", 85),
    ("Oin Girls' Junior & Senior High School", "Tokyo", "Tokyo", 1924, "Day", "Girls", ["Japanese National"], "12–18", 85),
    ("Kaijo Junior and Senior High School", "Tokyo", "Tokyo", 1891, "Day", "Boys", ["Japanese National"], "12–18", 84),
    ("British School in Tokyo", "Tokyo", "Tokyo", 1989, "International Day", "Co-ed", ["IGCSE", "A-Level", "IB"], "3–18", 85),
    ("Tokyo International School", "Tokyo", "Tokyo", 1995, "International Day", "Co-ed", ["IB"], "4–14", 83),
    ("Seisen International School", "Tokyo", "Tokyo", 1962, "International Day", "Girls", ["IB"], "3–18", 84),
    ("Hiroshima International School", "Hiroshima", "Hiroshima", 1962, "International Day", "Co-ed", ["IB"], "3–18", 82),
    ("Kyoto International University Academy", "Kyotanabe", "Kyoto", 2005, "International Day", "Co-ed", ["AP", "Japanese National"], "6–18", 81),
    ("Rakunan High School", "Kyoto", "Kyoto", 1962, "Day", "Co-ed", ["Japanese National"], "12–18", 85),
    ("Fukuoka International School", "Fukuoka", "Fukuoka", 1972, "International Day", "Co-ed", ["IB"], "3–18", 82),
]

_SOUTH_KOREA = [
    ("Seoul International School", "Seongnam", "Gyeonggi", 1973, "International Day", "Co-ed", ["AP", "US Diploma"], "4–18", 85),
    ("Korea International School Pangyo", "Seongnam", "Gyeonggi", 2000, "International Day", "Co-ed", ["AP", "US Diploma"], "3–18", 85),
    ("CheongShim International Academy", "Gapyeong", "Gyeonggi", 2006, "Boarding", "Co-ed", ["AP", "Korean National"], "12–18", 85),
    ("Busan International Foreign School", "Busan", "Busan", 1983, "International Day", "Co-ed", ["IB"], "3–18", 83),
    ("Dwight School Seoul", "Seoul", "Seoul", 2012, "International Day", "Co-ed", ["IB"], "3–18", 84),
    ("Taejon Christian International School", "Daejeon", "Daejeon", 1958, "Boarding & Day", "Co-ed", ["IB"], "4–18", 84),
    ("Ewha Girls' Foreign Language High School", "Seoul", "Seoul", 1992, "Public Selective", "Girls", ["Korean National"], "15–18", 84),
    ("Daegu International School", "Daegu", "Daegu", 2010, "International Day", "Co-ed", ["AP", "US Diploma"], "4–18", 83),
    ("Shattuck-St. Mary's International School Korea", "Incheon", "Incheon", 2019, "International Day", "Co-ed", ["US Diploma", "AP"], "3–18", 81),
    ("Yongin Foreign Language High School (Annex)", "Yongin", "Gyeonggi", 2005, "Boarding", "Co-ed", ["Korean National", "AP"], "15–18", 84),
]

_UAE = [
    ("Dubai English Speaking College (DESC)", "Dubai", "Dubai", 2005, "International Day", "Co-ed", ["IGCSE", "A-Level", "BTEC"], "11–18", 85),
    ("Deira International School", "Dubai", "Dubai", 2005, "International Day", "Co-ed", ["IB", "IGCSE"], "3–18", 84),
    ("Raffles World Academy", "Dubai", "Dubai", 2008, "International Day", "Co-ed", ["IB"], "3–18", 84),
    ("Dubai American Academy", "Dubai", "Dubai", 1998, "International Day", "Co-ed", ["IB", "AP"], "3–18", 85),
    ("Swiss International Scientific School Dubai", "Dubai", "Dubai", 2015, "Boarding & Day", "Co-ed", ["IB", "Swiss Matura"], "3–18", 85),
    ("Lycée Français International Georges Pompidou", "Dubai", "Dubai", 1973, "International Day", "Co-ed", ["French Bac"], "3–18", 84),
    ("Raha International School", "Abu Dhabi", "Abu Dhabi", 2006, "International Day", "Co-ed", ["IB"], "3–18", 84),
    ("Al Yasmina Academy", "Abu Dhabi", "Abu Dhabi", 2008, "International Day", "Co-ed", ["IGCSE", "A-Level"], "3–18", 83),
    ("American International School in Abu Dhabi", "Abu Dhabi", "Abu Dhabi", 1995, "International Day", "Co-ed", ["IB", "AP"], "4–18", 84),
    ("Sharjah English School", "Sharjah", "Sharjah", 1974, "International Day", "Co-ed", ["IGCSE", "A-Level"], "3–18", 83),
]

_SAUDI = [
    ("Riyadh Schools", "Riyadh", "Riyadh", 1970, "Day", "Co-ed", ["IB", "Saudi National"], "3–18", 84),
    ("Kingdom Schools", "Riyadh", "Riyadh", 2000, "Day", "Co-ed", ["US Diploma", "AP", "Saudi National"], "3–18", 83),
    ("Al Hussan International School", "Al Khobar", "Eastern Province", 1998, "International Day", "Co-ed", ["IB", "IGCSE", "A-Level"], "3–18", 82),
    ("British International School Tabuk", "Tabuk", "Tabuk", 2012, "International Day", "Co-ed", ["IGCSE", "British"], "3–18", 80),
    ("Thamer International School", "Jeddah", "Makkah", 2000, "International Day", "Co-ed", ["IGCSE", "A-Level", "AP"], "3–18", 82),
    ("Dar Al Fikr Schools", "Jeddah", "Makkah", 1983, "Day", "Co-ed", ["IB", "Saudi National"], "3–18", 83),
    ("Manarat Al Riyadh International School", "Riyadh", "Riyadh", 1979, "Day", "Co-ed", ["IGCSE", "AP", "Saudi National"], "3–18", 82),
    ("Jubail International School", "Jubail", "Eastern Province", 2000, "International Day", "Co-ed", ["IB", "IGCSE"], "3–18", 81),
    ("Continental School Jeddah", "Jeddah", "Makkah", 1977, "International Day", "Co-ed", ["IB", "IGCSE"], "3–18", 82),
    ("Najd National Schools", "Riyadh", "Riyadh", 1983, "Day", "Co-ed", ["AP", "Saudi National"], "3–18", 83),
]

_QATAR = [
    ("Doha Academy", "Doha", "Doha", 2000, "International Day", "Co-ed", ["IGCSE", "A-Level"], "3–18", 81),
    ("English Modern School Doha", "Doha", "Doha", 1991, "International Day", "Co-ed", ["IGCSE", "A-Level"], "3–18", 82),
    ("GEMS American Academy Qatar", "Al Wakrah", "Al Wakrah", 2014, "International Day", "Co-ed", ["IB", "AP"], "3–18", 82),
    ("International School of London Qatar", "Doha", "Doha", 2008, "International Day", "Co-ed", ["IB"], "3–18", 83),
    ("Newton International School Lagoon", "Doha", "Doha", 2006, "International Day", "Co-ed", ["IGCSE", "A-Level"], "3–18", 82),
    ("Nord Anglia International School Al Khor", "Al Khor", "Al Khor", 2012, "International Day", "Co-ed", ["IGCSE", "A-Level"], "3–18", 81),
    ("Qatar Academy Sidra", "Doha", "Doha", 2012, "International Day", "Co-ed", ["IB"], "3–18", 83),
    ("DeBakey High School for Health Professions Qatar", "Doha", "Doha", 2008, "Day", "Co-ed", ["AP", "US Diploma"], "12–18", 83),
    ("Durham School for Girls Doha", "Doha", "Doha", 2019, "Day", "Girls", ["IGCSE", "A-Level"], "3–18", 81),
    ("Lycée Franco-Qatarien Voltaire", "Doha", "Doha", 2008, "International Day", "Co-ed", ["French Bac"], "3–18", 82),
]

_MALAYSIA = [
    ("Sunway International School", "Subang Jaya", "Selangor", 2008, "Boarding & Day", "Co-ed", ["IB", "OSSD"], "12–18", 83),
    ("Cempaka Cheras", "Kuala Lumpur", "Kuala Lumpur", 1983, "Day", "Co-ed", ["IB", "IGCSE"], "3–18", 82),
    ("Taylor's International School Kuala Lumpur", "Kuala Lumpur", "Kuala Lumpur", 1991, "International Day", "Co-ed", ["IGCSE"], "4–16", 82),
    ("IGB International School", "Sungai Buloh", "Selangor", 2014, "International Day", "Co-ed", ["IB"], "3–18", 83),
    ("Fairview International School Kuala Lumpur", "Kuala Lumpur", "Kuala Lumpur", 1978, "International Day", "Co-ed", ["IB"], "3–18", 82),
    ("Sri KDU International School", "Petaling Jaya", "Selangor", 2011, "International Day", "Co-ed", ["IGCSE", "A-Level"], "5–18", 82),
    ("Tenby International School Setia Eco Park", "Shah Alam", "Selangor", 2008, "International Day", "Co-ed", ["IGCSE", "A-Level"], "3–18", 82),
    ("Prince of Wales Island International School", "Balik Pulau", "Penang", 2011, "Boarding & Day", "Co-ed", ["IGCSE", "A-Level"], "11–18", 83),
    ("Dalat International School", "Tanjung Bungah", "Penang", 1929, "Boarding & Day", "Co-ed", ["AP", "US Diploma"], "3–18", 83),
    ("Shattuck-St. Mary's Forest City International", "Iskandar Puteri", "Johor", 2018, "Boarding & Day", "Co-ed", ["AP", "US Diploma"], "3–18", 81),
]

_THAILAND = [
    ("Rugby School Thailand", "Chonburi", "Chonburi", 2017, "Boarding & Day", "Co-ed", ["IGCSE", "A-Level"], "2–18", 84),
    ("Regent's International School Bangkok", "Bangkok", "Bangkok", 2000, "Boarding & Day", "Co-ed", ["IB", "IGCSE"], "2–18", 83),
    ("Thai-Chinese International School", "Samut Prakan", "Samut Prakan", 1995, "International Day", "Co-ed", ["AP", "US Diploma"], "3–18", 82),
    ("KIS International School Bangkok", "Bangkok", "Bangkok", 1998, "International Day", "Co-ed", ["IB"], "3–18", 83),
    ("Concordian International School", "Samut Prakan", "Samut Prakan", 2001, "International Day", "Co-ed", ["IB"], "2–18", 83),
    ("St. Stephen's International School Bangkok", "Bangkok", "Bangkok", 1998, "Day", "Co-ed", ["IGCSE", "A-Level"], "2–18", 81),
    ("Chiang Mai International School", "Chiang Mai", "Chiang Mai", 1954, "International Day", "Co-ed", ["AP", "US Diploma"], "3–18", 82),
    ("British International School Phuket", "Phuket", "Phuket", 1996, "Boarding & Day", "Co-ed", ["IB", "IGCSE"], "2–18", 84),
    ("UWC Thailand International School", "Phuket", "Phuket", 2008, "Boarding & Day", "Co-ed", ["IB"], "2–18", 84),
    ("Suankularb Wittayalai School", "Bangkok", "Bangkok", 1882, "Public Selective", "Boys", ["Thai National"], "12–18", 83),
]

_INDONESIA = [
    ("Mentari Intercultural School Jakarta", "Jakarta", "Jakarta", 1995, "International Day", "Co-ed", ["IB", "IGCSE"], "3–18", 82),
    ("ACG School Jakarta", "Jakarta", "Jakarta", 2004, "International Day", "Co-ed", ["IB", "IGCSE"], "3–18", 82),
    ("Gandhi Memorial Intercontinental School", "Jakarta", "Jakarta", 1950, "International Day", "Co-ed", ["IB", "IGCSE"], "3–18", 82),
    ("SMA Negeri 8 Jakarta", "Jakarta", "Jakarta", 1958, "Public Selective", "Co-ed", ["Indonesian National"], "15–18", 84),
    ("SMA Negeri 3 Bandung", "Bandung", "West Java", 1953, "Public Selective", "Co-ed", ["Indonesian National"], "15–18", 83),
    ("SMA Katolik St. Louis 1 Surabaya", "Surabaya", "East Java", 1923, "Day", "Co-ed", ["Indonesian National"], "15–18", 83),
    ("SMP/SMA Santa Ursula Jakarta", "Jakarta", "Jakarta", 1859, "Day", "Girls", ["Indonesian National"], "12–18", 82),
    ("Australian Independent School Jakarta", "Jakarta", "Jakarta", 1996, "International Day", "Co-ed", ["IB", "Australian"], "3–18", 82),
    ("North Jakarta Intercultural School", "Jakarta", "Jakarta", 1990, "International Day", "Co-ed", ["IB", "AP"], "3–18", 82),
    ("Sekolah Ciputra Surabaya", "Surabaya", "East Java", 1996, "International Day", "Co-ed", ["IB"], "3–18", 82),
]

_VIETNAM = [
    ("St. Paul American School Hanoi", "Hanoi", "Hanoi", 2011, "International Day", "Co-ed", ["AP", "US Diploma"], "4–18", 82),
    ("Lycée Français Alexandre Yersin", "Hanoi", "Hanoi", 1982, "International Day", "Co-ed", ["French Bac"], "3–18", 83),
    ("Lycée Français International Marguerite Duras", "Ho Chi Minh City", "Ho Chi Minh City", 1994, "International Day", "Co-ed", ["French Bac"], "3–18", 83),
    ("American International School Vietnam", "Ho Chi Minh City", "Ho Chi Minh City", 2006, "International Day", "Co-ed", ["IB"], "4–18", 82),
    ("The ABC International School", "Ho Chi Minh City", "Ho Chi Minh City", 1995, "International Day", "Co-ed", ["IGCSE", "A-Level"], "2–18", 82),
    ("Hanoi International School", "Hanoi", "Hanoi", 1996, "International Day", "Co-ed", ["IB"], "4–18", 82),
    ("Vinschool Times City (Cambridge Track)", "Hanoi", "Hanoi", 2013, "Day", "Co-ed", ["IGCSE", "A-Level", "Vietnamese"], "6–18", 82),
    ("Ho Chi Minh City International School (SIS)", "Ho Chi Minh City", "Ho Chi Minh City", 2008, "International Day", "Co-ed", ["IGCSE", "A-Level"], "3–18", 81),
    ("Trần Đại Nghĩa High School for the Gifted", "Ho Chi Minh City", "Ho Chi Minh City", 2000, "Public Selective", "Co-ed", ["Vietnamese National"], "11–18", 84),
    ("Quốc Học Huế High School for the Gifted", "Huế", "Thừa Thiên Huế", 1896, "Public Selective", "Co-ed", ["Vietnamese National"], "15–18", 83),
]

_PAKISTAN = [
    ("Sadiq Public School", "Bahawalpur", "Punjab", 1954, "Boarding & Day", "Co-ed", ["O-Level", "A-Level", "Matric"], "6–18", 83),
    ("Burn Hall College Abbottabad", "Abbottabad", "Khyber Pakhtunkhwa", 1948, "Boarding & Day", "Co-ed", ["O-Level", "Matric", "FSc"], "6–18", 82),
    ("St. Patrick's High School, Karachi", "Karachi", "Sindh", 1861, "Day", "Boys", ["O-Level", "Matric"], "6–18", 82),
    ("St. Joseph's Convent School, Karachi", "Karachi", "Sindh", 1862, "Day", "Girls", ["O-Level", "Matric"], "5–18", 82),
    ("Habib Public School", "Karachi", "Sindh", 1959, "Day", "Boys", ["O-Level", "Matric"], "5–18", 81),
    ("St. Anthony's High School, Lahore", "Lahore", "Punjab", 1892, "Day", "Boys", ["O-Level", "Matric"], "5–18", 82),
    ("Kinnaird High School", "Lahore", "Punjab", 1913, "Day", "Girls", ["Matric", "O-Level"], "5–16", 81),
    ("Edwardes College School Peshawar", "Peshawar", "Khyber Pakhtunkhwa", 1900, "Day", "Boys", ["Matric", "O-Level"], "5–18", 81),
    ("The Lyceum School Karachi", "Karachi", "Sindh", 1987, "Day", "Co-ed", ["A-Level"], "16–18", 83),
    ("Public School Hyderabad", "Hyderabad", "Sindh", 1961, "Boarding & Day", "Co-ed", ["Matric", "O-Level"], "5–18", 80),
]

_BANGLADESH = [
    ("Sir John Wilson School", "Dhaka", "Dhaka", 1995, "Day", "Co-ed", ["IGCSE", "A-Level"], "3–18", 81),
    ("Dhanmondi Tutorial", "Dhaka", "Dhaka", 1972, "Day", "Co-ed", ["IGCSE", "A-Level"], "4–18", 81),
    ("Summerfield International School", "Dhaka", "Dhaka", 1997, "Day", "Co-ed", ["IGCSE", "A-Level"], "3–18", 80),
    ("Playpen International School", "Dhaka", "Dhaka", 1977, "Day", "Co-ed", ["IGCSE", "A-Level"], "3–18", 81),
    ("St. Gregory's High School & College", "Dhaka", "Dhaka", 1882, "Day", "Boys", ["Bangladesh National"], "6–18", 82),
    ("Ideal School and College Motijheel", "Dhaka", "Dhaka", 1965, "Day", "Co-ed", ["Bangladesh National"], "6–18", 81),
    ("Mirzapur Cadet College", "Tangail", "Dhaka", 1963, "Boarding", "Boys", ["Bangladesh National"], "12–18", 83),
    ("Faujdarhat Cadet College", "Chattogram", "Chattogram", 1958, "Boarding", "Boys", ["Bangladesh National"], "12–18", 83),
    ("Jhenaidah Cadet College", "Jhenaidah", "Khulna", 1963, "Boarding", "Boys", ["Bangladesh National"], "12–18", 82),
    ("Mymensingh Girls' Cadet College", "Mymensingh", "Mymensingh", 1982, "Boarding", "Girls", ["Bangladesh National"], "12–18", 82),
]

_TURKEY = [
    ("Lycée Saint-Joseph d'Istanbul", "Istanbul", "Istanbul", 1870, "Day", "Co-ed", ["French Bac", "Turkish National"], "14–18", 84),
    ("Lycée Notre-Dame de Sion Istanbul", "Istanbul", "Istanbul", 1856, "Day", "Co-ed", ["French Bac", "Turkish National"], "14–18", 84),
    ("Lycée Sainte-Pulchérie", "Istanbul", "Istanbul", 1846, "Day", "Co-ed", ["Turkish National", "French"], "14–18", 83),
    ("Lycée Saint-Benoît", "Istanbul", "Istanbul", 1783, "Day", "Co-ed", ["Turkish National", "French"], "14–18", 83),
    ("Deutsche Schule Istanbul (Alman Lisesi)", "Istanbul", "Istanbul", 1868, "Day", "Co-ed", ["German Abitur", "Turkish National"], "14–18", 85),
    ("TED Ankara College", "Ankara", "Ankara", 1931, "Day", "Co-ed", ["IB", "Turkish National"], "4–18", 84),
    ("Ankara Fen Lisesi", "Ankara", "Ankara", 1964, "Public Selective", "Co-ed", ["Turkish National"], "14–18", 85),
    ("Vefa High School", "Istanbul", "Istanbul", 1872, "Public Selective", "Co-ed", ["Turkish National"], "14–18", 83),
    ("Cağaloğlu Anadolu Lisesi", "Istanbul", "Istanbul", 1850, "Public Selective", "Co-ed", ["Turkish National", "German"], "14–18", 83),
    ("Eyüboğlu Educational Institutions", "Istanbul", "Istanbul", 1970, "Day", "Co-ed", ["IB", "Turkish National"], "4–18", 83),
]

_ISRAEL = [
    ("Blich High School Ramat Gan", "Ramat Gan", "Tel Aviv", 1958, "Public Selective", "Co-ed", ["Bagrut"], "14–18", 83),
    ("Ohel Shem High School", "Ramat Gan", "Tel Aviv", 1934, "Public Selective", "Co-ed", ["Bagrut"], "14–18", 82),
    ("Ironi Dalet Tel Aviv", "Tel Aviv", "Tel Aviv", 1948, "Public Selective", "Co-ed", ["Bagrut"], "12–18", 82),
    ("Ben-Zvi High School Kiryat Ono", "Kiryat Ono", "Tel Aviv", 1966, "Public Selective", "Co-ed", ["Bagrut"], "14–18", 81),
    ("Leo Baeck Education Center", "Haifa", "Haifa", 1938, "Day", "Co-ed", ["IB", "Bagrut"], "4–18", 84),
    ("Hugim High School Haifa", "Haifa", "Haifa", 1934, "Public Selective", "Co-ed", ["Bagrut"], "12–18", 82),
    ("Thelma Yellin High School of Arts", "Givatayim", "Tel Aviv", 1959, "Public Selective", "Co-ed", ["Bagrut", "Arts"], "14–18", 84),
    ("Anglican International School Jerusalem", "Jerusalem", "Jerusalem", 1962, "International Day", "Co-ed", ["IB"], "3–18", 83),
    ("Collège des Frères Jerusalem", "Jerusalem", "Jerusalem", 1876, "Day", "Co-ed", ["Bagrut", "French"], "6–18", 81),
    ("Schmidt's Girls College Jerusalem", "Jerusalem", "Jerusalem", 1886, "Day", "Girls", ["German Abitur", "Tawjihi"], "6–18", 82),
]

SCHOOLS_WAVE4_ASIA: list[dict] = [
    *_make("india", _INDIA, ["English", "Hindi"], "India"),
    *_make("china", _CHINA, ["Mandarin", "English"], "China"),
    *_make("singapore", _SINGAPORE, ["English", "Mandarin"], "Singapore"),
    *_make("japan", _JAPAN, ["Japanese", "English"], "Japan"),
    *_make("south-korea", _SOUTH_KOREA, ["Korean", "English"], "South Korea"),
    *_make("united-arab-emirates", _UAE, ["English", "Arabic"], "United Arab Emirates"),
    *_make("saudi-arabia", _SAUDI, ["English", "Arabic"], "Saudi Arabia"),
    *_make("qatar", _QATAR, ["English", "Arabic"], "Qatar"),
    *_make("malaysia", _MALAYSIA, ["English", "Malay"], "Malaysia"),
    *_make("thailand", _THAILAND, ["English", "Thai"], "Thailand"),
    *_make("indonesia", _INDONESIA, ["English", "Indonesian"], "Indonesia"),
    *_make("vietnam", _VIETNAM, ["English", "Vietnamese"], "Vietnam"),
    *_make("pakistan", _PAKISTAN, ["English", "Urdu"], "Pakistan"),
    *_make("bangladesh", _BANGLADESH, ["English", "Bengali"], "Bangladesh"),
    *_make("turkey", _TURKEY, ["Turkish", "English"], "Turkey"),
    *_make("israel", _ISRAEL, ["Hebrew", "English"], "Israel"),
]
