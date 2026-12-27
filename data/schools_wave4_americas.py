"""Wave 4 expansion: +10 real, distinct schools for each of the 10 Americas countries (100 schools)."""

from __future__ import annotations

from data.schools_wave4_asia import _make

_US = [
    ("Groton School", "Groton", "Massachusetts", 1884, "Boarding", "Co-ed", ["AP", "US Diploma"], "13–18", 87),
    ("Milton Academy", "Milton", "Massachusetts", 1798, "Boarding & Day", "Co-ed", ["AP", "US Diploma"], "5–18", 87),
    ("Middlesex School", "Concord", "Massachusetts", 1901, "Boarding & Day", "Co-ed", ["AP", "US Diploma"], "14–18", 86),
    ("The Taft School", "Watertown", "Connecticut", 1890, "Boarding & Day", "Co-ed", ["AP", "US Diploma"], "14–18", 86),
    ("Loomis Chaffee School", "Windsor", "Connecticut", 1874, "Boarding & Day", "Co-ed", ["AP", "US Diploma"], "14–18", 86),
    ("Sidwell Friends School", "Washington, D.C.", "District of Columbia", 1883, "Day", "Co-ed", ["AP", "US Diploma"], "4–18", 87),
    ("Bronx High School of Science", "New York City", "New York", 1938, "Public Selective", "Co-ed", ["AP", "US Diploma"], "14–18", 87),
    ("Collegiate School", "New York City", "New York", 1628, "Day", "Boys", ["AP", "US Diploma"], "5–18", 87),
    ("Brearley School", "New York City", "New York", 1884, "Day", "Girls", ["AP", "US Diploma"], "5–18", 87),
    ("Dalton School", "New York City", "New York", 1919, "Day", "Co-ed", ["AP", "US Diploma"], "5–18", 87),
]

_CA = [
    ("Lakefield College School", "Lakefield", "Ontario", 1879, "Boarding & Day", "Co-ed", ["AP", "OSSD"], "14–18", 85),
    ("St. George's School, Vancouver", "Vancouver", "British Columbia", 1930, "Boarding & Day", "Boys", ["AP", "BC Dogwood"], "6–18", 86),
    ("Collingwood School", "West Vancouver", "British Columbia", 1984, "Day", "Co-ed", ["AP", "BC Dogwood"], "4–18", 85),
    ("Mulgrave School", "West Vancouver", "British Columbia", 1993, "Day", "Co-ed", ["IB"], "3–18", 85),
    ("St. Clements School", "Toronto", "Ontario", 1901, "Day", "Girls", ["AP", "OSSD"], "6–18", 85),
    ("Crescent School", "Toronto", "Ontario", 1913, "Day", "Boys", ["AP", "OSSD"], "8–18", 85),
    ("Royal St. George's College", "Toronto", "Ontario", 1964, "Day", "Boys", ["AP", "OSSD"], "8–18", 84),
    ("Selwyn House School", "Montreal", "Quebec", 1908, "Day", "Boys", ["AP", "Quebec DES"], "5–17", 85),
    ("Miss Edgar's and Miss Cramp's School", "Montreal", "Quebec", 1909, "Day", "Girls", ["Quebec DES", "AP"], "5–17", 84),
    ("Rothesay Netherwood School", "Rothesay", "New Brunswick", 1877, "Boarding & Day", "Co-ed", ["IB"], "11–18", 84),
]

_MX = [
    ("Colegio Miraflores", "Mexico City", "CDMX", 1948, "Day", "Co-ed", ["IB", "Mexican SEP"], "3–18", 82),
    ("Colegio Internacional de México (CIM)", "Mexico City", "CDMX", 1982, "Day", "Co-ed", ["IB", "Mexican SEP"], "3–18", 81),
    ("Instituto Thomas Jefferson", "Naucalpan", "State of Mexico", 1978, "Day", "Co-ed", ["IB", "AP"], "3–18", 83),
    ("Peterson Lomas Campus", "Mexico City", "CDMX", 1965, "Day", "Co-ed", ["IB", "AP"], "3–18", 82),
    ("Eton School Mexico City", "Mexico City", "CDMX", 1990, "Day", "Co-ed", ["IB", "Mexican SEP"], "2–18", 83),
    ("Colegio Maddox", "Naucalpan", "State of Mexico", 1916, "Day", "Girls", ["IB", "Mexican SEP"], "3–18", 82),
    ("Instituto Irlandés México", "Huixquilucan", "State of Mexico", 1966, "Day", "Co-ed", ["IB", "Mexican SEP"], "3–18", 83),
    ("Colegio Suizo de México", "Mexico City", "CDMX", 1965, "International Day", "Co-ed", ["IB", "Swiss Matura"], "3–18", 84),
    ("American School of Puebla", "Puebla", "Puebla", 1943, "International Day", "Co-ed", ["IB", "AP"], "3–18", 82),
    ("Colegio Inglés Monterrey", "San Pedro Garza García", "Nuevo León", 1971, "Day", "Co-ed", ["IB", "AP"], "3–18", 83),
]

_CR = [
    ("Saint Margaret School", "Belén", "Heredia", 1988, "Day", "Co-ed", ["Costa Rican", "English"], "3–18", 80),
    ("Mount View School", "Guachipelín", "San José", 1997, "Day", "Co-ed", ["IB", "Costa Rican"], "3–18", 81),
    ("Lighthouse International School", "Escazú", "San José", 1997, "International Day", "Co-ed", ["US Diploma", "Costa Rican"], "3–18", 80),
    ("West College Costa Rica", "Escazú", "San José", 2002, "Day", "Co-ed", ["Costa Rican", "Bilingual"], "3–18", 80),
    ("La Paz Community School", "Flamingo", "Guanacaste", 2007, "International Day", "Co-ed", ["IB"], "3–18", 82),
    ("Journey School of Costa Rica", "Santa Ana", "San José", 2010, "Day", "Co-ed", ["IB", "Costa Rican"], "3–18", 80),
    ("Costa Rica International Academy (CRIA)", "Brasilito", "Guanacaste", 2001, "International Day", "Co-ed", ["AP", "US Diploma"], "3–18", 81),
    ("Colegio Metodista", "San José", "San José", 1922, "Day", "Co-ed", ["Costa Rican"], "3–18", 81),
    ("Colegio Calasanz San José", "San José", "San José", 1951, "Day", "Co-ed", ["Costa Rican"], "3–18", 81),
    ("Colegio La Salle Costa Rica", "San José", "San José", 1951, "Day", "Co-ed", ["Costa Rican"], "3–18", 81),
]

_JM = [
    ("Wolmer's Girls' School", "Kingston", "Kingston", 1729, "Public Selective", "Girls", ["CSEC", "CAPE"], "11–18", 82),
    ("Calabar High School", "Kingston", "Kingston", 1912, "Public Selective", "Boys", ["CSEC", "CAPE"], "11–18", 82),
    ("Jamaica College", "Kingston", "Kingston", 1789, "Public Selective", "Boys", ["CSEC", "CAPE"], "11–18", 82),
    ("St. Hugh's High School", "Kingston", "Kingston", 1899, "Public Selective", "Girls", ["CSEC", "CAPE"], "11–18", 81),
    ("The Queen's School, Kingston", "Kingston", "Kingston", 1954, "Public Selective", "Girls", ["CSEC", "CAPE"], "11–18", 81),
    ("Alpha Academy (Convent of Mercy)", "Kingston", "Kingston", 1880, "Public Selective", "Girls", ["CSEC", "CAPE"], "11–18", 81),
    ("Manchester High School", "Mandeville", "Manchester", 1856, "Public Selective", "Co-ed", ["CSEC", "CAPE"], "11–18", 81),
    ("deCarteret College", "Mandeville", "Manchester", 1919, "Boarding & Day", "Co-ed", ["CSEC", "CAPE"], "11–18", 80),
    ("Westwood High School", "Stewart Town", "Trelawny", 1882, "Boarding", "Girls", ["CSEC", "CAPE"], "11–18", 80),
    ("York Castle High School", "Brown's Town", "St. Ann", 1876, "Public Selective", "Co-ed", ["CSEC", "CAPE"], "11–18", 80),
]

_BR = [
    ("Colégio Dante Alighieri", "São Paulo", "São Paulo", 1911, "Day", "Co-ed", ["Brazilian ENEM", "Italian"], "3–18", 83),
    ("Colégio Miguel de Cervantes", "São Paulo", "São Paulo", 1978, "Day", "Co-ed", ["Brazilian ENEM", "Spanish"], "3–18", 83),
    ("Colégio Vera Cruz", "São Paulo", "São Paulo", 1963, "Day", "Co-ed", ["Brazilian ENEM"], "3–18", 83),
    ("Colégio Humboldt São Paulo", "São Paulo", "São Paulo", 1916, "Day", "Co-ed", ["German Abitur", "Brazilian"], "3–18", 84),
    ("Escola Suíço-Brasileira de São Paulo", "São Paulo", "São Paulo", 1964, "International Day", "Co-ed", ["IB", "Swiss Matura"], "3–18", 84),
    ("St. Nicholas School São Paulo", "São Paulo", "São Paulo", 1980, "International Day", "Co-ed", ["IB"], "1–18", 83),
    ("Escola Concept São Paulo", "São Paulo", "São Paulo", 2017, "International Day", "Co-ed", ["IB", "Brazilian"], "1–18", 82),
    ("Escola Eleva Botafogo", "Rio de Janeiro", "Rio de Janeiro", 2017, "International Day", "Co-ed", ["IB", "Brazilian"], "2–18", 83),
    ("Colégio Pedro II", "Rio de Janeiro", "Rio de Janeiro", 1837, "Public Selective", "Co-ed", ["Brazilian ENEM"], "6–18", 84),
    ("Colégio Militar do Rio de Janeiro", "Rio de Janeiro", "Rio de Janeiro", 1889, "Public Selective", "Co-ed", ["Brazilian ENEM"], "11–18", 83),
]

_AR = [
    ("Colegio San Martín de Tours", "Buenos Aires", "Buenos Aires", 1960, "Day", "Co-ed", ["IB", "Argentine"], "3–18", 82),
    ("St. Brendan's College", "Buenos Aires", "Buenos Aires", 1966, "Day", "Co-ed", ["IB", "IGCSE"], "3–18", 82),
    ("St. Hilda's College", "Hurlingham", "Buenos Aires", 1912, "Day", "Co-ed", ["IB", "IGCSE"], "3–18", 82),
    ("St. Matthew's College", "Buenos Aires", "Buenos Aires", 1957, "Day", "Co-ed", ["IB", "IGCSE"], "3–18", 81),
    ("Colegio Tarbut", "Olivos", "Buenos Aires", 1961, "Day", "Co-ed", ["IB", "Argentine"], "2–18", 82),
    ("St. John's School Buenos Aires", "Buenos Aires", "Buenos Aires", 1950, "Day", "Co-ed", ["IB", "IGCSE"], "3–18", 82),
    ("Colegio Ward", "Villa Sarmiento", "Buenos Aires", 1913, "Day", "Co-ed", ["Argentine", "Bilingual"], "3–18", 82),
    ("Colegio Bayard", "Buenos Aires", "Buenos Aires", 1968, "Day", "Co-ed", ["IGCSE", "Argentine"], "2–18", 81),
    ("Buenos Aires English High School", "Buenos Aires", "Buenos Aires", 1884, "Day", "Co-ed", ["IGCSE", "Argentine"], "3–18", 82),
    ("Colegio Monserrat Córdoba", "Córdoba", "Córdoba", 1687, "Public Selective", "Co-ed", ["Argentine"], "12–18", 84),
]

_CL = [
    ("Dunalastair School Las Condes", "Santiago", "Santiago Metropolitan", 1937, "Day", "Co-ed", ["IB", "Chilean PAES"], "3–18", 82),
    ("Bradford School Santiago", "Santiago", "Santiago Metropolitan", 1940, "Day", "Co-ed", ["IB", "IGCSE"], "3–18", 82),
    ("Lincoln International Academy", "Santiago", "Santiago Metropolitan", 1976, "Day", "Co-ed", ["IB", "Chilean PAES"], "3–18", 82),
    ("Colegio Verbo Divino", "Santiago", "Santiago Metropolitan", 1950, "Day", "Boys", ["Chilean PAES"], "4–18", 83),
    ("Colegio Villa María Academy", "Santiago", "Santiago Metropolitan", 1940, "Day", "Girls", ["Chilean PAES"], "4–18", 83),
    ("Colegio Cumbres", "Santiago", "Santiago Metropolitan", 1986, "Day", "Co-ed", ["Chilean PAES"], "3–18", 82),
    ("Colegio La Girouette", "Santiago", "Santiago Metropolitan", 1961, "Day", "Co-ed", ["Chilean PAES"], "4–18", 82),
    ("The Mayflower School", "Santiago", "Santiago Metropolitan", 1989, "Day", "Co-ed", ["IGCSE", "Chilean PAES"], "3–18", 81),
    ("St. Margaret's British School for Girls", "Concón", "Valparaíso", 1941, "Day", "Girls", ["IB", "IGCSE"], "3–18", 82),
    ("Colegio Alemán de Valparaíso", "Viña del Mar", "Valparaíso", 1857, "Day", "Co-ed", ["German Abitur", "Chilean"], "3–18", 82),
]

_CO = [
    ("Colegio Rochester", "Chía", "Cundinamarca", 1959, "Day", "Co-ed", ["IB", "Colombian"], "3–18", 82),
    ("Colegio San Bartolomé La Merced", "Bogotá", "Bogotá", 1941, "Day", "Co-ed", ["Colombian ICFES"], "4–18", 82),
    ("Colegio Hacienda Los Alcaparros", "La Calera", "Cundinamarca", 1985, "Day", "Co-ed", ["IB", "Colombian"], "3–18", 82),
    ("Colegio Buckingham Bogotá", "Bogotá", "Bogotá", 1986, "Day", "Co-ed", ["IB", "Colombian"], "3–18", 81),
    ("Colegio Los Nogales", "Bogotá", "Bogotá", 1982, "Day", "Co-ed", ["AP", "Colombian"], "4–18", 84),
    ("Colegio Italiano Leonardo da Vinci", "Bogotá", "Bogotá", 1955, "Day", "Co-ed", ["Italian Maturità", "Colombian"], "3–18", 82),
    ("Colegio Andino (Deutsche Schule Bogotá)", "Bogotá", "Bogotá", 1922, "Day", "Co-ed", ["German Abitur", "Colombian"], "3–18", 83),
    ("Colegio San José Barranquilla", "Barranquilla", "Atlántico", 1918, "Day", "Co-ed", ["Colombian ICFES"], "3–18", 81),
    ("The Victoria School", "Chía", "Cundinamarca", 1995, "Day", "Co-ed", ["IB", "IGCSE"], "3–18", 81),
    ("Colegio Montessori Medellín", "Medellín", "Antioquia", 1978, "Day", "Co-ed", ["IB", "Colombian"], "3–18", 82),
]

_PE = [
    ("Colegio La Inmaculada", "Lima", "Lima", 1878, "Day", "Co-ed", ["Peruvian", "IB"], "4–18", 82),
    ("Colegio Salcantay", "Lima", "Lima", 1986, "Day", "Girls", ["IB", "Peruvian"], "3–18", 81),
    ("Colegio Alpamayo", "Lima", "Lima", 1985, "Day", "Boys", ["IB", "Peruvian"], "3–18", 81),
    ("Colegio Antonio Raimondi", "Lima", "Lima", 1930, "Day", "Co-ed", ["IB", "Italian"], "3–18", 82),
    ("Colegio Sagrado Corazón Sophianum", "Lima", "Lima", 1928, "Day", "Girls", ["IB", "Peruvian"], "3–18", 81),
    ("Colegio San Pedro", "Lima", "Lima", 1996, "Day", "Boys", ["IB", "Peruvian"], "3–18", 81),
    ("Colegio Weberbauer", "Lima", "Lima", 1966, "Day", "Co-ed", ["IB", "Peruvian"], "3–18", 81),
    ("Colegio Franco-Peruano (Annex Arequipa)", "Arequipa", "Arequipa", 1960, "Day", "Co-ed", ["French Bac", "Peruvian"], "3–18", 80),
    ("Colegio Prescott Arequipa", "Arequipa", "Arequipa", 1964, "Day", "Co-ed", ["IB", "Peruvian"], "3–18", 81),
    ("Colegio Lord Byron Lima", "Lima", "Lima", 1988, "Day", "Co-ed", ["IB", "IGCSE"], "3–18", 81),
]

SCHOOLS_WAVE4_AMERICAS: list[dict] = [
    *_make("united-states", _US, ["English"], "United States"),
    *_make("canada", _CA, ["English", "French"], "Canada"),
    *_make("mexico", _MX, ["Spanish", "English"], "Mexico"),
    *_make("costa-rica", _CR, ["Spanish", "English"], "Costa Rica"),
    *_make("jamaica", _JM, ["English"], "Jamaica"),
    *_make("brazil", _BR, ["Portuguese", "English"], "Brazil"),
    *_make("argentina", _AR, ["Spanish", "English"], "Argentina"),
    *_make("chile", _CL, ["Spanish", "English"], "Chile"),
    *_make("colombia", _CO, ["Spanish", "English"], "Colombia"),
    *_make("peru", _PE, ["Spanish", "English"], "Peru"),
]
