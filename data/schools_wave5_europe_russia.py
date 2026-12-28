"""Wave 5 expansion: Russia (Moscow, Saint Petersburg) + European Top-100 city top-ups."""

from __future__ import annotations

from data.schools_wave4_asia import _make

SCHOOLS_WAVE5_EUROPE_RUSSIA: list[dict] = [
    # RUSSIA — Moscow (10)
    *_make("russia", [
        ("Lyceum Second School Moscow", "Moscow", "Moscow", 1956, "Public", "Co-ed", ["Russian National"], "12-18", 87),
        ("Moscow State School 57", "Moscow", "Moscow", 1877, "Public", "Co-ed", ["Russian National"], "7-18", 87),
        ("HSE Lyceum Moscow", "Moscow", "Moscow", 2013, "Public", "Co-ed", ["Russian National"], "14-18", 86),
        ("Letovo School Moscow", "Moscow", "Moscow", 2018, "Boarding", "Co-ed", ["IB", "Russian National"], "13-18", 87),
        ("AESC MSU Kolmogorov Boarding School", "Moscow", "Moscow", 1963, "Boarding", "Co-ed", ["Russian National"], "15-18", 87),
        ("Moscow School 179", "Moscow", "Moscow", 1970, "Public", "Co-ed", ["Russian National"], "12-18", 86),
        ("Moscow School 1543", "Moscow", "Moscow", 1975, "Public", "Co-ed", ["Russian National"], "11-18", 85),
        ("Anglo-American School of Moscow", "Moscow", "Moscow", 1949, "International Day", "Co-ed", ["IB"], "4-18", 85),
        ("International School of Moscow", "Moscow", "Moscow", 2007, "International Day", "Co-ed", ["IGCSE", "A-Level"], "2-18", 84),
        ("Moscow Economic School", "Moscow", "Moscow", 1993, "International Day", "Co-ed", ["IB"], "3-18", 84),
    ], ["Russian", "English"], "Russia"),

    # RUSSIA — Saint Petersburg (10)
    *_make("russia", [
        ("Presidential Physics and Mathematics Lyceum 239", "Saint Petersburg", "Saint Petersburg", 1918, "Public", "Co-ed", ["Russian National"], "11-18", 88),
        ("Saint Petersburg Lyceum 30", "Saint Petersburg", "Saint Petersburg", 1897, "Public", "Co-ed", ["Russian National"], "11-18", 87),
        ("Saint Petersburg Lyceum 366", "Saint Petersburg", "Saint Petersburg", 1964, "Public", "Co-ed", ["Russian National"], "7-18", 85),
        ("Academic Gymnasium of SPbSU", "Saint Petersburg", "Saint Petersburg", 1963, "Boarding", "Co-ed", ["Russian National"], "14-18", 86),
        ("Classical Gymnasium 610 Saint Petersburg", "Saint Petersburg", "Saint Petersburg", 1989, "Public", "Co-ed", ["Russian National"], "11-18", 86),
        ("Anichkov Lyceum Saint Petersburg", "Saint Petersburg", "Saint Petersburg", 1989, "Public", "Co-ed", ["Russian National"], "14-18", 85),
        ("Second Saint Petersburg Gymnasium", "Saint Petersburg", "Saint Petersburg", 1805, "Public", "Co-ed", ["Russian National"], "7-18", 85),
        ("Petrischule Saint Petersburg", "Saint Petersburg", "Saint Petersburg", 1709, "Public", "Co-ed", ["Russian National"], "7-18", 84),
        ("Lyceum FTSh Saint Petersburg", "Saint Petersburg", "Saint Petersburg", 1987, "Public", "Co-ed", ["Russian National"], "14-18", 86),
        ("Brookes Saint Petersburg", "Saint Petersburg", "Saint Petersburg", 2018, "International Day", "Co-ed", ["IB"], "2-18", 83),
    ], ["Russian", "English"], "Russia"),

    # UNITED KINGDOM — London (+3 -> 10)
    *_make("united-kingdom", [
        ("Highgate School London", "London", "Greater London", 1565, "Day", "Co-ed", ["A-Level"], "3-18", 87),
        ("Alleyn's School London", "London", "Greater London", 1619, "Day", "Co-ed", ["A-Level"], "4-18", 86),
        ("South Hampstead High School", "London", "Greater London", 1876, "Day", "Girls", ["A-Level"], "4-18", 86),
    ], ["English"], "United Kingdom"),

    # GERMANY — Berlin (+6 -> 10)
    *_make("germany", [
        ("Gymnasium zum Grauen Kloster Berlin", "Berlin", "Berlin", 1574, "Public", "Co-ed", ["Abitur"], "10-18", 86),
        ("Heinrich-Hertz-Gymnasium Berlin", "Berlin", "Berlin", 1966, "Public", "Co-ed", ["Abitur"], "10-18", 85),
        ("Canisius-Kolleg Berlin", "Berlin", "Berlin", 1925, "Private", "Co-ed", ["Abitur"], "10-18", 85),
        ("Herder-Gymnasium Berlin", "Berlin", "Berlin", 1909, "Public", "Co-ed", ["Abitur"], "10-18", 83),
        ("Nelson Mandela School Berlin", "Berlin", "Berlin", 2000, "Public", "Co-ed", ["IB", "Abitur"], "6-18", 84),
        ("Berlin Cosmopolitan School", "Berlin", "Berlin", 2004, "International Day", "Co-ed", ["IB"], "3-18", 83),
    ], ["German", "English"], "Germany"),

    # SPAIN — Barcelona (+3 -> 10)
    *_make("spain", [
        ("Schweizerschule Barcelona", "Barcelona", "Catalonia", 1919, "International Day", "Co-ed", ["Swiss Matura", "Spanish Bachillerato"], "3-18", 84),
        ("Benjamin Franklin International School Barcelona", "Barcelona", "Catalonia", 1986, "International Day", "Co-ed", ["IB", "AP"], "3-18", 85),
        ("Colegio Montserrat Barcelona", "Barcelona", "Catalonia", 1926, "Private", "Co-ed", ["IB", "Spanish Bachillerato"], "0-18", 84),
    ], ["Spanish", "Catalan", "English"], "Spain"),

    # ITALY — Rome (+3 -> 10) & Milan (+2 -> 10)
    *_make("italy", [
        ("Ambrit International School Rome", "Rome", "Lazio", 1996, "International Day", "Co-ed", ["IB"], "3-14", 84),
        ("Liceo Classico Ennio Quirino Visconti Rome", "Rome", "Lazio", 1871, "Public", "Co-ed", ["Italian Maturità"], "14-19", 85),
        ("Rome International School", "Rome", "Lazio", 1988, "International Day", "Co-ed", ["IB"], "2-18", 84),
    ], ["Italian", "English"], "Italy"),
    *_make("italy", [
        ("American School of Milan", "Milan", "Lombardy", 1962, "International Day", "Co-ed", ["IB"], "3-18", 86),
        ("Liceo Classico Giuseppe Parini Milan", "Milan", "Lombardy", 1774, "Public", "Co-ed", ["Italian Maturità"], "14-19", 85),
    ], ["Italian", "English"], "Italy"),
]
