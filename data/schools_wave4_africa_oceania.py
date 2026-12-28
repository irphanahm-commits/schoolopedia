"""Wave 4 expansion: +10 real, distinct schools for each of the 10 Africa & Oceania countries (100 schools)."""

from __future__ import annotations

from data.schools_wave4_asia import _make

_ZA = [
    ("Maritzburg College", "Pietermaritzburg", "KwaZulu-Natal", 1863, "Boarding & Day", "Boys", ["NSC", "Matric"], "13–18", 83),
    ("Wynberg Boys' High School", "Cape Town", "Western Cape", 1841, "Boarding & Day", "Boys", ["NSC", "Matric"], "13–18", 83),
    ("SACS (South African College High School)", "Cape Town", "Western Cape", 1829, "Boarding & Day", "Boys", ["NSC", "Matric"], "13–18", 84),
    ("St Anne's Diocesan College", "Hilton", "KwaZulu-Natal", 1877, "Boarding", "Girls", ["IEB"], "13–18", 84),
    ("Durban Girls' College", "Durban", "KwaZulu-Natal", 1877, "Boarding & Day", "Girls", ["IEB"], "5–18", 83),
    ("St David's Marist Inanda", "Johannesburg", "Gauteng", 1941, "Day", "Boys", ["IEB"], "5–18", 83),
    ("St Andrew's College, Makhanda", "Makhanda", "Eastern Cape", 1855, "Boarding", "Boys", ["IEB", "A-Level"], "13–18", 84),
    ("Diocesan School for Girls, Makhanda", "Makhanda", "Eastern Cape", 1874, "Boarding", "Girls", ["IEB"], "8–18", 83),
    ("Reddam House Constantia", "Cape Town", "Western Cape", 2000, "Day", "Co-ed", ["IEB", "IGCSE"], "3–18", 82),
    ("Eunice High School", "Bloemfontein", "Free State", 1875, "Boarding & Day", "Girls", ["NSC", "Matric"], "13–18", 82),
]

_KE = [
    ("Loreto High School Limuru", "Limuru", "Kiambu", 1936, "Boarding", "Girls", ["KCSE"], "14–18", 82),
    ("Maryhill Girls' High School", "Thika", "Kiambu", 1933, "Boarding", "Girls", ["KCSE"], "14–18", 82),
    ("Pangani Girls' High School", "Nairobi", "Nairobi", 1932, "Boarding", "Girls", ["KCSE"], "14–18", 82),
    ("Nairobi School", "Nairobi", "Nairobi", 1929, "Boarding", "Boys", ["KCSE"], "14–18", 82),
    ("Lenana School", "Nairobi", "Nairobi", 1949, "Boarding", "Boys", ["KCSE"], "14–18", 81),
    ("Maseno School", "Maseno", "Kisumu", 1906, "Boarding", "Boys", ["KCSE"], "14–18", 82),
    ("St. Andrew's School, Turi", "Turi", "Nakuru", 1931, "Boarding", "Co-ed", ["IGCSE", "A-Level"], "3–18", 84),
    ("GEMS Cambridge International School Nairobi", "Nairobi", "Nairobi", 2012, "Day", "Co-ed", ["IGCSE", "A-Level"], "3–18", 82),
    ("Aga Khan Academy, Mombasa", "Mombasa", "Mombasa", 2003, "Boarding & Day", "Co-ed", ["IB"], "3–18", 84),
    ("Braeside School Nairobi", "Nairobi", "Nairobi", 1994, "Day", "Co-ed", ["IGCSE", "A-Level"], "3–18", 81),
]

_NG = [
    ("Chrisland High School Ikeja", "Lagos", "Lagos", 1977, "Boarding & Day", "Co-ed", ["IGCSE", "WAEC"], "10–17", 81),
    ("Dowen College Lagos", "Lekki", "Lagos", 1997, "Boarding & Day", "Co-ed", ["IGCSE", "WAEC"], "10–17", 81),
    ("Caleb International College", "Magodo", "Lagos", 1986, "Boarding & Day", "Co-ed", ["WAEC", "IGCSE"], "10–17", 80),
    ("Fountain Heights Secondary School", "Surulere", "Lagos", 1995, "Day", "Co-ed", ["WAEC", "IGCSE"], "10–17", 80),
    ("Jesuit Memorial College Port Harcourt", "Port Harcourt", "Rivers", 2013, "Boarding", "Co-ed", ["WAEC", "IGCSE"], "10–17", 82),
    ("Nigerian Tulip International Colleges (NTIC)", "Abuja", "FCT", 1998, "Boarding & Day", "Co-ed", ["WAEC", "IGCSE"], "10–17", 81),
    ("Regent Secondary School Abuja", "Abuja", "FCT", 2007, "Day", "Co-ed", ["IGCSE", "A-Level"], "11–18", 82),
    ("Capital Science Academy", "Abuja", "FCT", 2003, "Boarding", "Co-ed", ["WAEC", "IGCSE"], "10–17", 80),
    ("Igbobi College, Yaba", "Lagos", "Lagos", 1932, "Boarding & Day", "Boys", ["WAEC"], "10–17", 81),
    ("Methodist Girls' High School Yaba", "Lagos", "Lagos", 1879, "Boarding & Day", "Girls", ["WAEC"], "10–17", 81),
]

_EG = [
    ("Al-Bashaer International School", "New Cairo", "Cairo", 2000, "Day", "Co-ed", ["IB", "IGCSE"], "3–18", 81),
    ("Narmer American College", "New Cairo", "Cairo", 2001, "Day", "Co-ed", ["AP", "US Diploma"], "3–18", 81),
    ("Choueifat International School Cairo", "New Cairo", "Cairo", 1995, "Day", "Co-ed", ["SABIS", "IGCSE", "AP"], "3–18", 82),
    ("Saint Fatima School Nasr City", "Cairo", "Cairo", 1966, "Day", "Co-ed", ["IGCSE", "Egyptian Thanaweya"], "4–18", 80),
    ("Ramses College for Girls", "Cairo", "Cairo", 1906, "Day", "Girls", ["IGCSE", "Egyptian"], "4–18", 81),
    ("Manor House International School", "Cairo", "Cairo", 1947, "Day", "Co-ed", ["IGCSE", "A-Level"], "3–18", 80),
    ("Collège de la Mère de Dieu", "Cairo", "Cairo", 1880, "Day", "Girls", ["French Bac", "Egyptian"], "4–18", 81),
    ("Lycée La Liberté Heliopolis", "Cairo", "Cairo", 1938, "Day", "Co-ed", ["Egyptian", "French"], "4–18", 80),
    ("Alexandria International Academy", "Alexandria", "Alexandria", 2008, "Day", "Co-ed", ["IB"], "3–18", 82),
    ("STEM High School for Boys — 6th of October", "Giza", "Giza", 2011, "Boarding", "Boys", ["Egyptian STEM"], "15–18", 83),
]

_MA = [
    ("Groupe Scolaire La Résidence", "Casablanca", "Casablanca-Settat", 1986, "Day", "Co-ed", ["Moroccan Bac", "French"], "3–18", 81),
    ("Lycée André Malraux Rabat", "Rabat", "Rabat-Salé-Kénitra", 1960, "Day", "Co-ed", ["French Bac"], "3–18", 82),
    ("Collège Anatole France Casablanca", "Casablanca", "Casablanca-Settat", 1956, "Day", "Co-ed", ["French Bac"], "11–18", 81),
    ("École Belge de Casablanca", "Casablanca", "Casablanca-Settat", 2014, "International Day", "Co-ed", ["Belgian CESS"], "3–18", 81),
    ("Lycée Français International Jean-Charcot", "El Jadida", "Casablanca-Settat", 1958, "International Day", "Co-ed", ["French Bac"], "3–18", 81),
    ("Colegio Español Juan Ramón Jiménez", "Casablanca", "Casablanca-Settat", 1957, "International Day", "Co-ed", ["Spanish National"], "3–18", 82),
    ("Instituto Español Lope de Vega", "Nador", "Oriental", 1948, "International Day", "Co-ed", ["Spanish National"], "3–18", 80),
    ("Al Jabr International School", "Casablanca", "Casablanca-Settat", 1980, "Day", "Co-ed", ["IB", "Moroccan Bac"], "3–18", 82),
    ("GEMS World Academy Casablanca", "Casablanca", "Casablanca-Settat", 2017, "International Day", "Co-ed", ["IB"], "3–18", 81),
    ("École Internationale de Rabat (EIR)", "Rabat", "Rabat-Salé-Kénitra", 2011, "International Day", "Co-ed", ["IB", "French"], "3–18", 81),
]

_GH = [
    ("Wesley Grammar School", "Accra", "Greater Accra", 1955, "Boarding & Day", "Co-ed", ["WASSCE"], "14–18", 80),
    ("Accra Academy", "Accra", "Greater Accra", 1931, "Boarding & Day", "Boys", ["WASSCE"], "14–18", 81),
    ("St. Thomas Aquinas Senior High School", "Accra", "Greater Accra", 1952, "Day", "Boys", ["WASSCE"], "14–18", 80),
    ("Pope John Senior High School & Minor Seminary", "Koforidua", "Eastern", 1958, "Boarding", "Boys", ["WASSCE"], "14–18", 81),
    ("St. Peter's Senior High School, Nkwatia", "Nkwatia", "Eastern", 1957, "Boarding", "Boys", ["WASSCE"], "14–18", 81),
    ("Kumasi High School", "Kumasi", "Ashanti", 1962, "Boarding", "Boys", ["WASSCE"], "14–18", 80),
    ("St. Louis Senior High School, Kumasi", "Kumasi", "Ashanti", 1952, "Boarding", "Girls", ["WASSCE"], "14–18", 81),
    ("Yaa Asantewaa Girls' Senior High School", "Kumasi", "Ashanti", 1951, "Boarding", "Girls", ["WASSCE"], "14–18", 81),
    ("SOS-Hermann Gmeiner International College", "Tema", "Greater Accra", 1990, "Boarding", "Co-ed", ["IB", "IGCSE"], "14–18", 84),
    ("Al-Rayan International School", "Accra", "Greater Accra", 2001, "Day", "Co-ed", ["IB"], "3–18", 82),
]

_TZ = [
    ("Haven of Peace Academy", "Dar es Salaam", "Dar es Salaam", 1994, "International Day", "Co-ed", ["IGCSE", "A-Level"], "4–18", 81),
    ("Braeburn School Dar es Salaam", "Dar es Salaam", "Dar es Salaam", 2016, "Day", "Co-ed", ["IGCSE", "A-Level"], "3–18", 81),
    ("Academic International School", "Dar es Salaam", "Dar es Salaam", 2000, "Day", "Co-ed", ["IGCSE", "A-Level"], "3–18", 80),
    ("St. Constantine's International School", "Arusha", "Arusha", 1952, "Boarding & Day", "Co-ed", ["IGCSE", "A-Level"], "3–18", 82),
    ("School of St Jude", "Arusha", "Arusha", 2002, "Boarding & Day", "Co-ed", ["Tanzanian National"], "6–19", 83),
    ("Arusha Meru International School", "Arusha", "Arusha", 1962, "Day", "Co-ed", ["IGCSE", "IB"], "3–18", 81),
    ("Isamilo International School Mwanza", "Mwanza", "Mwanza", 1972, "Day", "Co-ed", ["IGCSE", "A-Level"], "3–18", 80),
    ("Msalato Girls' Secondary School", "Dodoma", "Dodoma", 1959, "Boarding", "Girls", ["Tanzanian National"], "14–19", 81),
    ("Tabora Girls' Secondary School", "Tabora", "Tabora", 1929, "Boarding", "Girls", ["Tanzanian National"], "14–19", 81),
    ("Minaki Secondary School", "Kisarawe", "Pwani", 1925, "Boarding", "Boys", ["Tanzanian National"], "14–19", 80),
]

_AU = [
    ("Shore (Sydney Church of England Grammar)", "Sydney", "New South Wales", 1889, "Boarding & Day", "Boys", ["HSC"], "5–18", 85),
    ("The King's School, Parramatta", "Sydney", "New South Wales", 1831, "Boarding & Day", "Boys", ["HSC"], "3–18", 85),
    ("The Scots College, Sydney", "Sydney", "New South Wales", 1893, "Boarding & Day", "Boys", ["HSC"], "5–18", 85),
    ("Cranbrook School, Sydney", "Sydney", "New South Wales", 1918, "Boarding & Day", "Co-ed", ["HSC", "IB"], "3–18", 85),
    ("Abbotsleigh", "Sydney", "New South Wales", 1885, "Boarding & Day", "Girls", ["HSC"], "4–18", 86),
    ("PLC Sydney (Presbyterian Ladies' College)", "Sydney", "New South Wales", 1888, "Boarding & Day", "Girls", ["HSC"], "4–18", 85),
    ("Wesley College, Melbourne", "Melbourne", "Victoria", 1866, "Day & Boarding", "Co-ed", ["IB", "VCE"], "3–18", 85),
    ("Haileybury", "Melbourne", "Victoria", 1892, "Day & Boarding", "Co-ed", ["VCE"], "3–18", 85),
    ("Brisbane Girls Grammar School", "Brisbane", "Queensland", 1875, "Day", "Girls", ["QCE"], "12–18", 85),
    ("St Peter's College, Adelaide", "Adelaide", "South Australia", 1847, "Boarding & Day", "Boys", ["IB", "SACE"], "3–18", 85),
]

_NZ = [
    ("St. Margaret's College, Christchurch", "Christchurch", "Canterbury", 1910, "Boarding & Day", "Girls", ["IB", "NCEA"], "5–18", 84),
    ("Kristin School", "Auckland", "Auckland", 1973, "Day", "Co-ed", ["IB", "NCEA"], "5–18", 85),
    ("Pinehurst School", "Auckland", "Auckland", 1991, "Day", "Co-ed", ["IGCSE", "A-Level"], "5–18", 83),
    ("Baradene College of the Sacred Heart", "Auckland", "Auckland", 1909, "Day", "Girls", ["NCEA"], "11–18", 83),
    ("Mount Albert Grammar School", "Auckland", "Auckland", 1922, "Boarding & Day", "Co-ed", ["NCEA"], "13–18", 83),
    ("Takapuna Grammar School", "Auckland", "Auckland", 1927, "Day", "Co-ed", ["IB", "NCEA"], "13–18", 83),
    ("Wellington Girls' College", "Wellington", "Wellington", 1883, "Day", "Girls", ["NCEA"], "13–18", 83),
    ("Samuel Marsden Collegiate School", "Wellington", "Wellington", 1878, "Day", "Girls", ["NCEA"], "5–18", 83),
    ("St. Andrew's College, Christchurch", "Christchurch", "Canterbury", 1917, "Boarding & Day", "Co-ed", ["NCEA"], "5–18", 83),
    ("John McGlashan College", "Dunedin", "Otago", 1918, "Boarding & Day", "Boys", ["IB", "NCEA"], "11–18", 83),
]

_FJ = [
    ("Ratu Sukuna Memorial School", "Suva", "Central", 1957, "Boarding & Day", "Co-ed", ["Fiji Year 13"], "13–18", 79),
    ("Ballantine Memorial School", "Suva", "Central", 1945, "Boarding & Day", "Girls", ["Fiji Year 13"], "13–18", 79),
    ("Gospel High School", "Suva", "Central", 1966, "Day", "Co-ed", ["Fiji Year 13"], "13–18", 79),
    ("Latter-Day Saints College Suva", "Suva", "Central", 1966, "Day", "Co-ed", ["Fiji Year 13"], "13–18", 79),
    ("Dudley High School", "Suva", "Central", 1954, "Day", "Co-ed", ["Fiji Year 13"], "13–18", 79),
    ("DAV College Suva", "Suva", "Central", 1952, "Day", "Co-ed", ["Fiji Year 13"], "13–18", 79),
    ("Lautoka Central College", "Lautoka", "Western", 1955, "Day", "Co-ed", ["Fiji Year 13"], "13–18", 78),
    ("Ba Provincial Freebird Institute", "Lautoka", "Western", 1978, "Day", "Co-ed", ["Fiji Year 13"], "13–18", 78),
    ("Labasa College", "Labasa", "Northern", 1954, "Day", "Co-ed", ["Fiji Year 13"], "13–18", 79),
    ("All Saints Secondary School Labasa", "Labasa", "Northern", 1960, "Day", "Co-ed", ["Fiji Year 13"], "13–18", 78),
]

SCHOOLS_WAVE4_AFRICA_OCEANIA: list[dict] = [
    *_make("south-africa", _ZA, ["English"], "South Africa"),
    *_make("kenya", _KE, ["English", "Swahili"], "Kenya"),
    *_make("nigeria", _NG, ["English"], "Nigeria"),
    *_make("egypt", _EG, ["English", "Arabic"], "Egypt"),
    *_make("morocco", _MA, ["French", "Arabic", "English"], "Morocco"),
    *_make("ghana", _GH, ["English"], "Ghana"),
    *_make("tanzania", _TZ, ["English", "Swahili"], "Tanzania"),
    *_make("australia", _AU, ["English"], "Australia"),
    *_make("new-zealand", _NZ, ["English"], "New Zealand"),
    *_make("fiji", _FJ, ["English", "Fijian"], "Fiji"),
]
