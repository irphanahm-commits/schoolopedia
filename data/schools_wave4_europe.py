"""Wave 4 expansion: +10 real, distinct schools for each of the 14 European countries (140 schools)."""

from __future__ import annotations

from data.schools_wave4_asia import _make

_UK = [
    ("Radley College", "Abingdon", "Oxfordshire", 1847, "Boarding", "Boys", ["GCSE", "A-Level"], "13–18", 86),
    ("Oundle School", "Oundle", "Northamptonshire", 1556, "Boarding & Day", "Co-ed", ["IGCSE", "A-Level"], "11–18", 86),
    ("Wellington College", "Crowthorne", "Berkshire", 1859, "Boarding & Day", "Co-ed", ["IGCSE", "A-Level", "IB"], "13–18", 87),
    ("Clifton College", "Bristol", "Bristol", 1862, "Boarding & Day", "Co-ed", ["GCSE", "A-Level"], "3–18", 85),
    ("Magdalen College School, Oxford", "Oxford", "Oxfordshire", 1480, "Day", "Co-ed", ["IGCSE", "A-Level"], "7–18", 87),
    ("Latymer Upper School", "London", "Greater London", 1624, "Day", "Co-ed", ["IGCSE", "A-Level"], "7–18", 86),
    ("Guildford High School", "Guildford", "Surrey", 1888, "Day", "Girls", ["IGCSE", "A-Level"], "4–18", 87),
    ("City of London School", "London", "Greater London", 1442, "Day", "Boys", ["IGCSE", "A-Level"], "10–18", 87),
    ("Haberdashers' Boys' School", "Elstree", "Hertfordshire", 1690, "Day", "Boys", ["IGCSE", "A-Level"], "4–18", 86),
    ("Repton School", "Repton", "Derbyshire", 1557, "Boarding & Day", "Co-ed", ["IGCSE", "A-Level"], "13–18", 85),
]

_CH = [
    ("International School of Zug and Luzern", "Baar", "Zug", 1961, "International Day", "Co-ed", ["IB", "AP"], "3–18", 85),
    ("International School Basel", "Reinach", "Basel-Landschaft", 1979, "International Day", "Co-ed", ["IB"], "3–18", 85),
    ("International School of Lausanne", "Le Mont-sur-Lausanne", "Vaud", 1962, "International Day", "Co-ed", ["IB"], "3–18", 86),
    ("La Garenne International School", "Villars-sur-Ollon", "Vaud", 1947, "Boarding & Day", "Co-ed", ["IB", "IGCSE"], "5–18", 85),
    ("Surval Montreux", "Montreux", "Vaud", 1961, "Boarding", "Girls", ["US High School", "AP", "French"], "12–19", 84),
    ("Préfleuri International Alpine School", "Chesières", "Vaud", 1948, "Boarding & Day", "Co-ed", ["IGCSE", "Swiss Primary"], "3–13", 83),
    ("Haut-Lac International Bilingual School", "St-Légier", "Vaud", 1993, "Day & Boarding", "Co-ed", ["IB", "Bilingual"], "3–18", 84),
    ("Kantonsschule Rämibühl (Literargymnasium)", "Zurich", "Zurich", 1833, "Public Selective", "Co-ed", ["Swiss Matura", "IB"], "12–19", 86),
    ("Collège Calvin", "Geneva", "Geneva", 1559, "Public Selective", "Co-ed", ["Swiss Matura"], "15–19", 86),
    ("Ecole Internationale de Genève — La Châtaigneraie", "Founex", "Vaud", 1974, "International Day", "Co-ed", ["IB", "Swiss Matura"], "3–18", 85),
]

_FR = [
    ("Lycée Condorcet", "Paris", "Île-de-France", 1803, "Public Selective", "Co-ed", ["French Bac"], "15–18", 86),
    ("Lycée Fénelon", "Paris", "Île-de-France", 1883, "Public Selective", "Co-ed", ["French Bac"], "15–18", 85),
    ("Lycée Charlemagne", "Paris", "Île-de-France", 1804, "Public Selective", "Co-ed", ["French Bac"], "11–18", 85),
    ("Lycée Janson-de-Sailly", "Paris", "Île-de-France", 1881, "Public Selective", "Co-ed", ["French Bac"], "11–18", 86),
    ("Lycée Lakanal", "Sceaux", "Île-de-France", 1885, "Public Selective", "Co-ed", ["French Bac"], "11–18", 85),
    ("Lycée Thiers", "Marseille", "Provence-Alpes-Côte d'Azur", 1802, "Public Selective", "Co-ed", ["French Bac"], "11–18", 85),
    ("Lycée Michel-Montaigne", "Bordeaux", "Nouvelle-Aquitaine", 1802, "Public Selective", "Co-ed", ["French Bac"], "15–18", 85),
    ("American School of Paris", "Saint-Cloud", "Île-de-France", 1946, "International Day", "Co-ed", ["IB", "AP"], "3–18", 85),
    ("Marymount International School Paris", "Neuilly-sur-Seine", "Île-de-France", 1923, "International Day", "Co-ed", ["IB", "US Diploma"], "2–14", 84),
    ("École Alsacienne", "Paris", "Île-de-France", 1874, "Day", "Co-ed", ["French Bac"], "3–18", 86),
]

_DE = [
    ("Bonn International School", "Bonn", "North Rhine-Westphalia", 1997, "International Day", "Co-ed", ["IB"], "3–18", 84),
    ("Phorms Campus Berlin Mitte", "Berlin", "Berlin", 2006, "Day", "Co-ed", ["German Abitur", "Bilingual"], "3–18", 83),
    ("Stuttgart International School", "Stuttgart", "Baden-Württemberg", 1985, "International Day", "Co-ed", ["IB"], "3–18", 84),
    ("International School of Hanover Region", "Hanover", "Lower Saxony", 1996, "International Day", "Co-ed", ["IB"], "3–18", 83),
    ("Heidelberg International School", "Heidelberg", "Baden-Württemberg", 2002, "International Day", "Co-ed", ["IB"], "3–18", 83),
    ("Dresden International School", "Dresden", "Saxony", 1996, "International Day", "Co-ed", ["IB"], "3–18", 82),
    ("Leipzig International School", "Leipzig", "Saxony", 1992, "International Day", "Co-ed", ["IB", "IGCSE"], "1–18", 83),
    ("Sächsisches Landesgymnasium Sankt Afra", "Meissen", "Saxony", 1543, "Boarding", "Co-ed", ["German Abitur"], "12–18", 86),
    ("Internat Schloss Hansenberg", "Geisenheim", "Hesse", 2003, "Boarding", "Co-ed", ["German Abitur"], "15–18", 85),
    ("Französisches Gymnasium Berlin", "Berlin", "Berlin", 1689, "Public Selective", "Co-ed", ["AbiBac", "French Bac"], "10–18", 85),
]

_NL = [
    ("Stedelijk Gymnasium Leiden", "Leiden", "South Holland", 1323, "Public Selective", "Co-ed", ["Dutch VWO", "Gymnasium"], "12–18", 84),
    ("Stedelijk Gymnasium Haarlem", "Haarlem", "North Holland", 1389, "Public Selective", "Co-ed", ["Dutch VWO", "Gymnasium"], "12–18", 84),
    ("Johan de Witt Gymnasium Dordrecht", "Dordrecht", "South Holland", 1253, "Public Selective", "Co-ed", ["Dutch VWO", "Gymnasium"], "12–18", 83),
    ("Erasmiaans Gymnasium Rotterdam", "Rotterdam", "South Holland", 1328, "Public Selective", "Co-ed", ["Dutch VWO", "Gymnasium"], "12–18", 84),
    ("Christelijk Gymnasium Sorghvliet", "The Hague", "South Holland", 1908, "Public Selective", "Co-ed", ["Dutch VWO", "Gymnasium"], "12–18", 84),
    ("Stedelijk Gymnasium Nijmegen", "Nijmegen", "Gelderland", 1544, "Public Selective", "Co-ed", ["Dutch VWO", "Gymnasium"], "12–18", 83),
    ("European School Bergen", "Bergen", "North Holland", 1978, "International Day", "Co-ed", ["European Bac"], "4–18", 83),
    ("International School Hilversum", "Hilversum", "North Holland", 1982, "International Day", "Co-ed", ["IB"], "4–18", 83),
    ("International School Groningen", "Haren", "Groningen", 1995, "International Day", "Co-ed", ["IB"], "4–18", 82),
    ("Nord Anglia International School Rotterdam", "Rotterdam", "South Holland", 1959, "International Day", "Co-ed", ["IB", "IGCSE"], "3–18", 83),
]

_ES = [
    ("Colegio San Patricio Madrid", "Madrid", "Madrid", 1958, "Day", "Co-ed", ["IB", "Spanish National"], "1–18", 83),
    ("Colegio Internacional de Aravaca", "Madrid", "Madrid", 1999, "International Day", "Co-ed", ["IB", "Spanish National"], "1–18", 82),
    ("SEK-El Castillo International School", "Madrid", "Madrid", 1972, "Boarding & Day", "Co-ed", ["IB", "Spanish National"], "3–18", 83),
    ("SEK-Catalunya International School", "La Garriga", "Catalonia", 1995, "Boarding & Day", "Co-ed", ["IB", "Spanish National"], "3–18", 83),
    ("St. Peter's School Barcelona", "Barcelona", "Catalonia", 1964, "International Day", "Co-ed", ["IB"], "1–18", 83),
    ("St. Paul's School Barcelona", "Barcelona", "Catalonia", 1968, "International Day", "Co-ed", ["Spanish National", "Bilingual"], "3–18", 83),
    ("Deutsche Schule Madrid", "Madrid", "Madrid", 1896, "International Day", "Co-ed", ["German Abitur", "Spanish"], "3–18", 84),
    ("Deutsche Schule Barcelona", "Barcelona", "Catalonia", 1894, "International Day", "Co-ed", ["German Abitur", "Spanish"], "3–18", 84),
    ("Lycée Français de Barcelone", "Barcelona", "Catalonia", 1924, "International Day", "Co-ed", ["French Bac"], "3–18", 84),
    ("King's College Murcia", "Murcia", "Murcia", 2007, "International Day", "Co-ed", ["IGCSE", "A-Level"], "1–18", 81),
]

_IT = [
    ("International School of Como", "Como", "Lombardy", 2002, "International Day", "Co-ed", ["IB"], "3–18", 82),
    ("International School of Modena", "Modena", "Emilia-Romagna", 2003, "International Day", "Co-ed", ["IB"], "3–18", 82),
    ("International School of Bologna", "Bologna", "Emilia-Romagna", 2007, "International Day", "Co-ed", ["IB"], "3–18", 82),
    ("International School of Naples", "Naples", "Campania", 1979, "International Day", "Co-ed", ["AP", "US Diploma"], "3–18", 82),
    ("Lycée Chateaubriand de Rome", "Rome", "Lazio", 1903, "International Day", "Co-ed", ["French Bac"], "3–18", 84),
    ("Lycée Stendhal de Milan", "Milan", "Lombardy", 1949, "International Day", "Co-ed", ["French Bac"], "3–18", 83),
    ("Scuola Svizzera di Milano", "Milan", "Lombardy", 1919, "International Day", "Co-ed", ["Swiss Matura", "Italian"], "3–19", 84),
    ("Deutsche Schule Mailand", "Milan", "Lombardy", 1886, "International Day", "Co-ed", ["German Abitur", "Italian"], "3–18", 84),
    ("Liceo Classico Alessandro Manzoni", "Milan", "Lombardy", 1861, "Public Selective", "Co-ed", ["Italian Maturità"], "14–19", 84),
    ("Liceo Classico Massimo d'Azeglio", "Turin", "Piedmont", 1831, "Public Selective", "Co-ed", ["Italian Maturità"], "14–19", 84),
]

_SE = [
    ("Stockholm Science & Innovation School", "Stockholm", "Stockholm", 2013, "Public Selective", "Co-ed", ["Swedish National"], "16–19", 83),
    ("Anna Whitlocks Gymnasium", "Stockholm", "Stockholm", 2018, "Public Selective", "Co-ed", ["Swedish National"], "16–19", 82),
    ("Blackebergs Gymnasium", "Stockholm", "Stockholm", 1949, "Public Selective", "Co-ed", ["Swedish National"], "16–19", 82),
    ("Campus Manilla", "Stockholm", "Stockholm", 2013, "Day", "Co-ed", ["Swedish National"], "6–19", 82),
    ("Enskilda Gymnasiet", "Stockholm", "Stockholm", 1913, "Day", "Co-ed", ["Swedish National"], "13–19", 84),
    ("Katedralskolan Uppsala", "Uppsala", "Uppsala", 1246, "Public Selective", "Co-ed", ["Swedish National", "IB"], "16–19", 84),
    ("Sigrid Rudebecks Gymnasium", "Gothenburg", "Västra Götaland", 1869, "Public Selective", "Co-ed", ["Swedish National"], "16–19", 83),
    ("Schillerska Gymnasiet", "Gothenburg", "Västra Götaland", 1864, "Public Selective", "Co-ed", ["Swedish National"], "16–19", 82),
    ("Malmö International School", "Malmö", "Skåne", 2005, "International Day", "Co-ed", ["IB"], "4–16", 82),
    ("GrennaSkolan (Grännaskolan IB)", "Gränna", "Jönköping", 1963, "Boarding & Day", "Co-ed", ["IB", "Swedish National"], "16–19", 82),
]

_DK = [
    ("Øregård Gymnasium", "Hellerup", "Capital Region", 1903, "Public Selective", "Co-ed", ["Danish STX"], "15–19", 83),
    ("Aurehøj Gymnasium", "Gentofte", "Capital Region", 1907, "Public Selective", "Co-ed", ["Danish STX"], "15–19", 83),
    ("Falkonergårdens Gymnasium", "Frederiksberg", "Capital Region", 1875, "Public Selective", "Co-ed", ["Danish STX"], "15–19", 83),
    ("Christianshavns Gymnasium", "Copenhagen", "Capital Region", 1917, "Public Selective", "Co-ed", ["Danish STX"], "15–19", 83),
    ("Zahles Gymnasieskole", "Copenhagen", "Capital Region", 1851, "Day", "Co-ed", ["Danish STX"], "15–19", 83),
    ("Odense Katedralskole", "Odense", "Southern Denmark", 1283, "Public Selective", "Co-ed", ["Danish STX"], "15–19", 83),
    ("Kolding Gymnasium", "Kolding", "Southern Denmark", 1566, "Public Selective", "Co-ed", ["Danish STX", "IB"], "15–19", 82),
    ("Aalborg Katedralskole", "Aalborg", "North Denmark", 1540, "Public Selective", "Co-ed", ["Danish STX"], "15–19", 82),
    ("Esbjerg Gymnasium", "Esbjerg", "Southern Denmark", 1909, "Public Selective", "Co-ed", ["Danish STX", "IB"], "15–19", 81),
    ("Bagsværd Kostskole og Gymnasium", "Bagsværd", "Capital Region", 1908, "Boarding & Day", "Co-ed", ["Danish STX"], "6–19", 82),
]

_NO = [
    ("Foss Videregående Skole", "Oslo", "Oslo", 1900, "Public Selective", "Co-ed", ["Norwegian VG"], "16–19", 82),
    ("Ullern Videregående Skole", "Oslo", "Oslo", 1924, "Public Selective", "Co-ed", ["Norwegian VG"], "16–19", 82),
    ("Fyrstikkalleen Skole", "Oslo", "Oslo", 2010, "Public Selective", "Co-ed", ["Norwegian VG"], "13–19", 81),
    ("Asker International School", "Asker", "Akershus", 2013, "International Day", "Co-ed", ["IB"], "6–16", 81),
    ("International School of Trondheim", "Trondheim", "Trøndelag", 1995, "International Day", "Co-ed", ["IB"], "6–16", 81),
    ("British International School of Stavanger", "Stavanger", "Rogaland", 1977, "International Day", "Co-ed", ["IB"], "3–16", 82),
    ("Amalie Skram Videregående Skole", "Bergen", "Vestland", 2014, "Public Selective", "Co-ed", ["Norwegian VG"], "16–19", 82),
    ("Kristiansand Katedralskole Gimle", "Kristiansand", "Agder", 1686, "Public Selective", "Co-ed", ["Norwegian VG", "IB"], "16–19", 82),
    ("Kongsbakken Videregående Skole", "Tromsø", "Troms", 1833, "Public Selective", "Co-ed", ["Norwegian VG"], "16–19", 81),
    ("Ås Videregående Skole", "Ås", "Akershus", 1957, "Public Selective", "Co-ed", ["Norwegian VG", "IB"], "16–19", 81),
]

_FI = [
    ("Alppilan Lukio", "Helsinki", "Uusimaa", 1959, "Public Selective", "Co-ed", ["Finnish Lukio"], "16–19", 82),
    ("Sibelius-Lukio", "Helsinki", "Uusimaa", 1982, "Public Selective", "Co-ed", ["Finnish Lukio", "Music"], "16–19", 84),
    ("Kielilukio (Helsinki Language High School)", "Helsinki", "Uusimaa", 1994, "Public Selective", "Co-ed", ["Finnish Lukio"], "16–19", 82),
    ("Tammerkosken Lukio", "Tampere", "Pirkanmaa", 1906, "Public Selective", "Co-ed", ["Finnish Lukio"], "16–19", 82),
    ("Turun Suomalaisen Yhteiskoulun Lukio", "Turku", "Southwest Finland", 1903, "Public Selective", "Co-ed", ["Finnish Lukio"], "16–19", 82),
    ("Kuopion Lyseon Lukio", "Kuopio", "North Savo", 1872, "Public Selective", "Co-ed", ["Finnish Lukio", "IB"], "16–19", 82),
    ("Joensuun Lyseon Lukio", "Joensuu", "North Karelia", 1865, "Public Selective", "Co-ed", ["Finnish Lukio"], "16–19", 81),
    ("Lycée Franco-Finlandais d'Helsinki", "Helsinki", "Uusimaa", 1938, "Public Selective", "Co-ed", ["French Bac", "Finnish"], "6–19", 83),
    ("Deutsche Schule Helsinki", "Helsinki", "Uusimaa", 1881, "Day", "Co-ed", ["German Abitur", "Finnish"], "6–19", 83),
    ("Vasa Övningsskola", "Vaasa", "Ostrobothnia", 1974, "Public Selective", "Co-ed", ["IB", "Swedish-Finnish"], "7–19", 82),
]

_IE = [
    ("Sandford Park School", "Dublin", "Leinster", 1922, "Day", "Co-ed", ["Leaving Cert"], "12–18", 82),
    ("Loreto College, St Stephen's Green", "Dublin", "Leinster", 1833, "Day", "Girls", ["Leaving Cert"], "12–18", 84),
    ("Terenure College", "Dublin", "Leinster", 1860, "Day", "Boys", ["Leaving Cert"], "7–18", 83),
    ("Castleknock College", "Dublin", "Leinster", 1835, "Day", "Boys", ["Leaving Cert"], "12–18", 83),
    ("Muckross Park College", "Dublin", "Leinster", 1900, "Day", "Girls", ["Leaving Cert"], "12–18", 83),
    ("Cistercian College, Roscrea", "Roscrea", "Tipperary", 1905, "Boarding", "Boys", ["Leaving Cert"], "12–18", 82),
    ("Villiers School Limerick", "Limerick", "Munster", 1821, "Boarding & Day", "Co-ed", ["IB", "Leaving Cert"], "12–18", 83),
    ("Kilkenny College", "Kilkenny", "Leinster", 1538, "Boarding & Day", "Co-ed", ["Leaving Cert"], "12–18", 83),
    ("Christian Brothers College, Cork", "Cork", "Munster", 1888, "Day", "Boys", ["Leaving Cert"], "12–18", 83),
    ("Sutton Park School", "Dublin", "Leinster", 1957, "Day", "Co-ed", ["Leaving Cert"], "4–18", 82),
]

_AT = [
    ("Lycée Français de Vienne", "Vienna", "Vienna", 1946, "International Day", "Co-ed", ["French Bac", "Austrian Matura"], "3–18", 85),
    ("BG/BRG Wasagasse", "Vienna", "Vienna", 1869, "Public Selective", "Co-ed", ["Austrian Matura"], "10–18", 83),
    ("GRG 3 Kundmanngasse", "Vienna", "Vienna", 1869, "Public Selective", "Co-ed", ["Austrian Matura"], "10–18", 82),
    ("HTL Spengergasse", "Vienna", "Vienna", 1758, "Public Selective", "Co-ed", ["Austrian Matura", "Tech"], "14–19", 83),
    ("BRG 18 Schopenhauerstraße", "Vienna", "Vienna", 1906, "Public Selective", "Co-ed", ["Austrian Matura"], "10–18", 82),
    ("BG/BRG Klagenfurt Mössingerstraße", "Klagenfurt", "Carinthia", 1966, "Public Selective", "Co-ed", ["Austrian Matura"], "10–18", 81),
    ("Akademisches Gymnasium Innsbruck", "Innsbruck", "Tyrol", 1562, "Public Selective", "Co-ed", ["Austrian Matura"], "10–18", 83),
    ("Linz International School Auhof", "Linz", "Upper Austria", 1998, "Public Selective", "Co-ed", ["IB", "Austrian Matura"], "10–18", 83),
    ("International School Carinthia", "Velden", "Carinthia", 2013, "International Day", "Co-ed", ["IB"], "6–18", 81),
    ("BRG Keplerstraße Graz", "Graz", "Styria", 1900, "Public Selective", "Co-ed", ["Austrian Matura"], "10–18", 82),
]

_PL = [
    ("VI LO im. Tadeusza Reytana", "Warsaw", "Masovia", 1905, "Public Selective", "Co-ed", ["Polish Matura"], "15–19", 84),
    ("XXVII LO im. Tadeusza Czackiego", "Warsaw", "Masovia", 1876, "Public Selective", "Co-ed", ["Polish Matura"], "15–19", 84),
    ("XXXIII LO Dwujęzyczne im. Mikołaja Kopernika", "Warsaw", "Masovia", 1960, "Public Selective", "Co-ed", ["IB", "Polish Matura"], "15–19", 85),
    ("V LO im. Księcia Józefa Poniatowskiego", "Warsaw", "Masovia", 1918, "Public Selective", "Co-ed", ["Polish Matura"], "15–19", 83),
    ("I LO im. Karola Marcinkowskiego", "Poznań", "Greater Poland", 1919, "Public Selective", "Co-ed", ["Polish Matura"], "15–19", 84),
    ("VIII LO im. Adama Mickiewicza", "Poznań", "Greater Poland", 1963, "Public Selective", "Co-ed", ["Polish Matura"], "15–19", 83),
    ("II LO im. Króla Jana III Sobieskiego", "Kraków", "Lesser Poland", 1883, "Public Selective", "Co-ed", ["Polish Matura"], "15–19", 84),
    ("III LO im. Jana Kochanowskiego", "Kraków", "Lesser Poland", 1916, "Public Selective", "Co-ed", ["Polish Matura"], "15–19", 83),
    ("I LO im. Mikołaja Kopernika", "Łódź", "Łódź", 1906, "Public Selective", "Co-ed", ["Polish Matura"], "15–19", 83),
    ("III LO im. Unii Lubelskiej", "Lublin", "Lublin", 1921, "Public Selective", "Co-ed", ["IB", "Polish Matura"], "15–19", 83),
]

SCHOOLS_WAVE4_EUROPE: list[dict] = [
    *_make("united-kingdom", _UK, ["English"], "United Kingdom"),
    *_make("switzerland", _CH, ["English", "French", "German"], "Switzerland"),
    *_make("france", _FR, ["French", "English"], "France"),
    *_make("germany", _DE, ["German", "English"], "Germany"),
    *_make("netherlands", _NL, ["Dutch", "English"], "Netherlands"),
    *_make("spain", _ES, ["Spanish", "English"], "Spain"),
    *_make("italy", _IT, ["Italian", "English"], "Italy"),
    *_make("sweden", _SE, ["Swedish", "English"], "Sweden"),
    *_make("denmark", _DK, ["Danish", "English"], "Denmark"),
    *_make("norway", _NO, ["Norwegian", "English"], "Norway"),
    *_make("finland", _FI, ["Finnish", "English"], "Finland"),
    *_make("ireland", _IE, ["English", "Irish"], "Ireland"),
    *_make("austria", _AT, ["German", "English"], "Austria"),
    *_make("poland", _PL, ["Polish", "English"], "Poland"),
]
