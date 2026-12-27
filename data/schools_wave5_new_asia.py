"""Wave 5 expansion: 60 real popular schools across 6 new Asian countries (Manila, Hong Kong, Taipei, Tehran, Baghdad, Yangon)."""

from __future__ import annotations

from data.schools_wave4_asia import _make

SCHOOLS_WAVE5_NEW_ASIA: list[dict] = [
    # PHILIPPINES — Manila (10)
    *_make("philippines", [
        ("International School Manila", "Manila", "Metro Manila", 1920, "International Day", "Co-ed", ["IB"], "3-18", 88),
        ("British School Manila", "Manila", "Metro Manila", 1976, "International Day", "Co-ed", ["IGCSE", "IB"], "3-18", 87),
        ("Philippine Science High School Main Campus", "Manila", "Metro Manila", 1964, "Public", "Co-ed", ["STEM National"], "12-18", 87),
        ("Ateneo de Manila High School", "Manila", "Metro Manila", 1859, "Private", "Co-ed", ["Philippine National"], "12-18", 86),
        ("De La Salle Santiago Zobel School", "Manila", "Metro Manila", 1978, "Private", "Co-ed", ["IB", "Philippine National"], "4-18", 85),
        ("Xavier School San Juan", "Manila", "Metro Manila", 1956, "Private", "Boys", ["IB", "Philippine National"], "4-18", 85),
        ("Brent International School Manila", "Manila", "Metro Manila", 1984, "International Day", "Co-ed", ["IB"], "3-18", 85),
        ("Manila Science High School", "Manila", "Metro Manila", 1963, "Public", "Co-ed", ["STEM National"], "12-18", 84),
        ("Miriam College High School", "Manila", "Metro Manila", 1926, "Private", "Girls", ["Philippine National"], "12-18", 84),
        ("Immaculate Conception Academy Greenhills", "Manila", "Metro Manila", 1936, "Private", "Girls", ["Philippine National"], "4-18", 84),
    ], ["English", "Filipino"], "Philippines"),

    # HONG KONG — Hong Kong (10)
    *_make("hong-kong", [
        ("Diocesan Boys' School", "Hong Kong", "Kowloon", 1869, "Day", "Boys", ["IB", "HKDSE"], "6-18", 89),
        ("Diocesan Girls' School", "Hong Kong", "Kowloon", 1860, "Day", "Girls", ["HKDSE"], "6-18", 88),
        ("St. Paul's Co-educational College", "Hong Kong", "Hong Kong Island", 1915, "Day", "Co-ed", ["IB", "HKDSE"], "12-18", 89),
        ("Chinese International School", "Hong Kong", "Hong Kong Island", 1983, "International Day", "Co-ed", ["IB"], "4-18", 89),
        ("Hong Kong International School", "Hong Kong", "Hong Kong Island", 1966, "International Day", "Co-ed", ["AP"], "4-18", 88),
        ("German Swiss International School Hong Kong", "Hong Kong", "Hong Kong Island", 1969, "International Day", "Co-ed", ["IB", "Abitur"], "3-18", 88),
        ("King George V School Hong Kong", "Hong Kong", "Kowloon", 1894, "International Day", "Co-ed", ["IB", "IGCSE"], "11-18", 87),
        ("Island School Hong Kong", "Hong Kong", "Hong Kong Island", 1967, "International Day", "Co-ed", ["IB", "IGCSE"], "11-18", 87),
        ("La Salle College Hong Kong", "Hong Kong", "Kowloon", 1932, "Day", "Boys", ["HKDSE"], "12-18", 87),
        ("Harrow International School Hong Kong", "Hong Kong", "New Territories", 2012, "International Boarding", "Co-ed", ["IGCSE", "A-Level"], "3-18", 87),
    ], ["English", "Cantonese"], "Hong Kong"),

    # TAIWAN — Taipei (10)
    *_make("taiwan", [
        ("Taipei American School", "Taipei", "Taipei", 1949, "International Day", "Co-ed", ["IB", "AP"], "3-18", 88),
        ("Taipei European School", "Taipei", "Taipei", 1992, "International Day", "Co-ed", ["IB", "IGCSE", "French Bac"], "3-18", 87),
        ("Taipei Municipal Jianguo High School", "Taipei", "Taipei", 1898, "Public", "Boys", ["Taiwan National"], "15-18", 88),
        ("Taipei First Girls' High School", "Taipei", "Taipei", 1904, "Public", "Girls", ["Taiwan National"], "15-18", 88),
        ("Affiliated Senior High School of NTNU", "Taipei", "Taipei", 1947, "Public", "Co-ed", ["Taiwan National"], "12-18", 86),
        ("Taipei Municipal Chenggong High School", "Taipei", "Taipei", 1922, "Public", "Boys", ["Taiwan National"], "15-18", 85),
        ("Taipei Municipal Zhongshan Girls' High School", "Taipei", "Taipei", 1897, "Public", "Girls", ["Taiwan National"], "15-18", 85),
        ("Kang Chiao International School Taipei", "Taipei", "New Taipei", 2002, "International Day", "Co-ed", ["IB", "AP"], "3-18", 84),
        ("Taipei Fuhsing Private School", "Taipei", "Taipei", 1945, "Private", "Co-ed", ["IB", "AP"], "3-18", 85),
        ("Morrison Academy Taipei", "Taipei", "New Taipei", 1968, "International Day", "Co-ed", ["AP"], "5-18", 83),
    ], ["Mandarin", "English"], "Taiwan"),

    # IRAN — Tehran (10)
    *_make("iran", [
        ("Allameh Helli High School Tehran", "Tehran", "Tehran", 1976, "Public", "Boys", ["NODET National"], "12-18", 86),
        ("Farzanegan 1 High School Tehran", "Tehran", "Tehran", 1976, "Public", "Girls", ["NODET National"], "12-18", 86),
        ("Alborz High School Tehran", "Tehran", "Tehran", 1873, "Public", "Boys", ["Iran National"], "15-18", 86),
        ("Energy Atomi High School Tehran", "Tehran", "Tehran", 1995, "Private", "Co-ed", ["Iran National"], "12-18", 84),
        ("Salam High School Tehran", "Tehran", "Tehran", 1995, "Private", "Boys", ["Iran National"], "12-18", 83),
        ("Allameh Tabatabaei High School Tehran", "Tehran", "Tehran", 1986, "Private", "Boys", ["Iran National"], "12-18", 83),
        ("Mofid High School Tehran", "Tehran", "Tehran", 1987, "Private", "Boys", ["Iran National"], "12-18", 82),
        ("Razi High School Tehran", "Tehran", "Tehran", 1960, "Public", "Co-ed", ["Iran National"], "12-18", 82),
        ("Tehran International School", "Tehran", "Tehran", 1985, "International Day", "Co-ed", ["IB"], "5-18", 84),
        ("Mahdavi International School Tehran", "Tehran", "Tehran", 1990, "International Day", "Girls", ["IB"], "4-18", 82),
    ], ["Persian", "English"], "Iran"),

    # IRAQ — Baghdad (10)
    *_make("iraq", [
        ("Baghdad College", "Baghdad", "Baghdad", 1932, "Public", "Boys", ["Iraqi National"], "12-18", 84),
        ("Al-Mutamayizat High School Baghdad", "Baghdad", "Baghdad", 1991, "Public", "Girls", ["Iraqi National"], "12-18", 83),
        ("Al-Karkh Distinguished High School", "Baghdad", "Baghdad", 1990, "Public", "Boys", ["Iraqi National"], "12-18", 82),
        ("Al-Noor International School Baghdad", "Baghdad", "Baghdad", 2008, "International Day", "Co-ed", ["IGCSE", "A-Level"], "4-18", 82),
        ("International School of Choueifat Baghdad", "Baghdad", "Baghdad", 2012, "International Day", "Co-ed", ["SABIS", "AP"], "3-18", 83),
        ("British International School in Baghdad", "Baghdad", "Baghdad", 2013, "International Day", "Co-ed", ["IGCSE"], "3-18", 82),
        ("Baghdad Ishik College", "Baghdad", "Baghdad", 2008, "Private", "Co-ed", ["Iraqi National"], "6-18", 81),
        ("Al-Mansour Secondary School Baghdad", "Baghdad", "Baghdad", 1960, "Public", "Boys", ["Iraqi National"], "12-18", 80),
        ("Al-Adhamiyah Secondary School Baghdad", "Baghdad", "Baghdad", 1925, "Public", "Boys", ["Iraqi National"], "12-18", 80),
        ("American International School of Baghdad", "Baghdad", "Baghdad", 2021, "International Day", "Co-ed", ["AP"], "3-18", 82),
    ], ["Arabic", "English"], "Iraq"),

    # MYANMAR — Yangon (10)
    *_make("myanmar", [
        ("International School Yangon", "Yangon", "Yangon", 1955, "International Day", "Co-ed", ["IB", "AP"], "4-18", 85),
        ("Yangon International School", "Yangon", "Yangon", 2004, "International Day", "Co-ed", ["AP"], "3-18", 84),
        ("British School Yangon", "Yangon", "Yangon", 2014, "International Day", "Co-ed", ["IGCSE", "A-Level"], "2-18", 84),
        ("Network International School Yangon", "Yangon", "Yangon", 1996, "International Day", "Co-ed", ["IGCSE", "A-Level"], "2-18", 83),
        ("Dulwich College Yangon", "Yangon", "Yangon", 2016, "International Day", "Co-ed", ["IGCSE", "IB"], "2-18", 84),
        ("Thalun International School Yangon", "Yangon", "Yangon", 2010, "International Day", "Co-ed", ["AP"], "3-18", 82),
        ("Lycée Français International de Rangoun", "Yangon", "Yangon", 1962, "International Day", "Co-ed", ["French Bac"], "3-18", 82),
        ("BEHS 1 Dagon Yangon", "Yangon", "Yangon", 1874, "Public", "Co-ed", ["Myanmar National"], "5-18", 82),
        ("BEHS 2 Kamayut Yangon", "Yangon", "Yangon", 1954, "Public", "Co-ed", ["Myanmar National"], "5-18", 81),
        ("Brainworks-TOTAL International School", "Yangon", "Yangon", 2004, "International Day", "Co-ed", ["IGCSE"], "3-18", 81),
    ], ["Burmese", "English"], "Myanmar"),
]
