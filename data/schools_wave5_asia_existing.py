"""Wave 5 expansion: Popular real schools topping up existing Asian Top-100 populous cities."""

from __future__ import annotations

from data.schools_wave4_asia import _make

SCHOOLS_WAVE5_ASIA_EXISTING: list[dict] = [
    # INDIA — New Delhi (+4 -> 10)
    *_make("india", [
        ("Sanskriti School New Delhi", "New Delhi", "Delhi", 1998, "Day", "Co-ed", ["CBSE"], "3-18", 85),
        ("Springdales School Pusa Road", "New Delhi", "Delhi", 1955, "Day", "Co-ed", ["CBSE"], "3-18", 84),
        ("Sardar Patel Vidyalaya", "New Delhi", "Delhi", 1958, "Day", "Co-ed", ["CBSE"], "4-18", 85),
        ("The Mother's International School", "New Delhi", "Delhi", 1956, "Day", "Co-ed", ["CBSE"], "3-18", 85),
    ], ["English", "Hindi"], "India"),
    # INDIA — Mumbai (+5 -> 10)
    *_make("india", [
        ("St. Mary's School Mazagaon", "Mumbai", "Maharashtra", 1864, "Day", "Boys", ["ICSE", "IGCSE"], "4-16", 85),
        ("G.D. Somani Memorial School", "Mumbai", "Maharashtra", 1975, "Day", "Co-ed", ["ICSE", "ISC"], "3-18", 84),
        ("J.B. Petit High School for Girls", "Mumbai", "Maharashtra", 1860, "Day", "Girls", ["ICSE"], "3-16", 85),
        ("Ecole Mondiale World School", "Mumbai", "Maharashtra", 2004, "International Day", "Co-ed", ["IB"], "3-18", 86),
        ("Aditya Birla World Academy", "Mumbai", "Maharashtra", 2008, "International Day", "Co-ed", ["IB", "IGCSE"], "3-18", 85),
    ], ["English"], "India"),
    # INDIA — Kolkata (+8 -> 10)
    *_make("india", [
        ("La Martiniere for Boys Kolkata", "Kolkata", "West Bengal", 1836, "Day", "Boys", ["ICSE", "ISC"], "4-18", 86),
        ("La Martiniere for Girls Kolkata", "Kolkata", "West Bengal", 1836, "Day", "Girls", ["ICSE", "ISC"], "4-18", 85),
        ("Don Bosco School Park Circus", "Kolkata", "West Bengal", 1958, "Day", "Boys", ["ICSE", "ISC"], "4-18", 84),
        ("Loreto House Kolkata", "Kolkata", "West Bengal", 1842, "Day", "Girls", ["ICSE", "ISC"], "4-18", 85),
        ("Modern High School for Girls Kolkata", "Kolkata", "West Bengal", 1952, "Day", "Girls", ["ICSE", "ISC", "IB"], "3-18", 85),
        ("South Point High School Kolkata", "Kolkata", "West Bengal", 1954, "Day", "Co-ed", ["CBSE"], "3-18", 84),
        ("Calcutta International School", "Kolkata", "West Bengal", 1953, "International Day", "Co-ed", ["IB", "IGCSE"], "3-18", 84),
        ("Heritage School Kolkata", "Kolkata", "West Bengal", 2001, "Day", "Co-ed", ["ICSE", "ISC", "IB"], "3-18", 83),
    ], ["English"], "India"),
    # INDIA — Bengaluru (+7 -> 10)
    *_make("india", [
        ("Greenwood High International School", "Bengaluru", "Karnataka", 2004, "International Boarding", "Co-ed", ["IB", "IGCSE", "ICSE"], "3-18", 85),
        ("Bishop Cotton Boys' School Bengaluru", "Bengaluru", "Karnataka", 1865, "Day", "Boys", ["ICSE", "ISC"], "4-18", 85),
        ("Bishop Cotton Girls' School Bengaluru", "Bengaluru", "Karnataka", 1865, "Day", "Girls", ["ICSE", "ISC"], "4-18", 84),
        ("The International School Bangalore", "Bengaluru", "Karnataka", 2000, "International Boarding", "Co-ed", ["IB", "IGCSE"], "3-18", 87),
        ("Mallya Aditi International School", "Bengaluru", "Karnataka", 1984, "International Day", "Co-ed", ["ICSE", "IGCSE", "A-Level"], "4-18", 86),
        ("Inventure Academy Bengaluru", "Bengaluru", "Karnataka", 2005, "International Day", "Co-ed", ["IGCSE", "A-Level", "ICSE"], "3-18", 84),
        ("Baldwin Boys' High School Bengaluru", "Bengaluru", "Karnataka", 1880, "Day", "Boys", ["ICSE"], "4-16", 83),
    ], ["English"], "India"),
    # INDIA — Chennai (+9 -> 10)
    *_make("india", [
        ("Padma Seshadri Bala Bhavan KK Nagar", "Chennai", "Tamil Nadu", 1971, "Day", "Co-ed", ["CBSE"], "3-18", 86),
        ("Chettinad Vidyashram Chennai", "Chennai", "Tamil Nadu", 1986, "Day", "Co-ed", ["CBSE"], "3-18", 84),
        ("Sishya School Adyar", "Chennai", "Tamil Nadu", 1972, "Day", "Co-ed", ["ICSE", "ISC"], "3-18", 85),
        ("DAV Boys Senior Secondary School Gopalapuram", "Chennai", "Tamil Nadu", 1970, "Day", "Boys", ["CBSE"], "5-18", 85),
        ("Vidya Mandir Senior Secondary School Mylapore", "Chennai", "Tamil Nadu", 1956, "Day", "Co-ed", ["CBSE"], "3-18", 84),
        ("American International School Chennai", "Chennai", "Tamil Nadu", 1995, "International Day", "Co-ed", ["IB", "AP"], "3-18", 86),
        ("Don Bosco Matriculation Higher Secondary School Egmore", "Chennai", "Tamil Nadu", 1958, "Day", "Boys", ["State Board"], "5-18", 83),
        ("KFI The School Chennai", "Chennai", "Tamil Nadu", 1973, "Day", "Co-ed", ["ICSE", "ISC"], "4-18", 84),
        ("APL Global School Chennai", "Chennai", "Tamil Nadu", 2008, "International Day", "Co-ed", ["IGCSE", "A-Level"], "3-18", 83),
    ], ["English"], "India"),
    # INDIA — Hyderabad (+8 -> 10)
    *_make("india", [
        ("Hyderabad Public School Begumpet", "Hyderabad", "Telangana", 1923, "Day", "Co-ed", ["ICSE", "ISC"], "4-18", 87),
        ("Chirec International School Hyderabad", "Hyderabad", "Telangana", 1989, "International Day", "Co-ed", ["IB", "IGCSE", "CBSE"], "3-18", 85),
        ("Oakridge International School Gachibowli", "Hyderabad", "Telangana", 2001, "International Day", "Co-ed", ["IB", "CBSE"], "3-18", 85),
        ("International School of Hyderabad", "Hyderabad", "Telangana", 1981, "International Day", "Co-ed", ["IB", "IGCSE"], "3-18", 84),
        ("Indus International School Hyderabad", "Hyderabad", "Telangana", 2008, "International Boarding", "Co-ed", ["IB"], "3-18", 84),
        ("Gitanjali School Begumpet", "Hyderabad", "Telangana", 1985, "Day", "Co-ed", ["ICSE", "ISC"], "4-18", 83),
        ("Bharatiya Vidya Bhavan's Public School Jubilee Hills", "Hyderabad", "Telangana", 1979, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Glendale Academy International Hyderabad", "Hyderabad", "Telangana", 2003, "International Day", "Co-ed", ["IGCSE", "CBSE"], "3-18", 82),
    ], ["English"], "India"),
    # INDIA — Ahmedabad (+10 -> 10)
    *_make("india", [
        ("St. Xavier's High School Loyola Hall", "Ahmedabad", "Gujarat", 1956, "Day", "Boys", ["State Board", "CBSE"], "5-18", 83),
        ("Delhi Public School Bopal Ahmedabad", "Ahmedabad", "Gujarat", 1996, "Day", "Co-ed", ["CBSE"], "3-18", 84),
        ("Udgam School for Children", "Ahmedabad", "Gujarat", 1965, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Zydus School for Excellence Vejalpur", "Ahmedabad", "Gujarat", 2001, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("Maharaja Agrasen Vidyalaya Ahmedabad", "Ahmedabad", "Gujarat", 1988, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("Ahmedabad International School", "Ahmedabad", "Gujarat", 2000, "International Day", "Co-ed", ["IB", "IGCSE"], "3-18", 84),
        ("Eklavya School Ahmedabad", "Ahmedabad", "Gujarat", 1997, "Day", "Co-ed", ["ICSE", "ISC"], "3-18", 83),
        ("Anand Niketan Satellite Campus", "Ahmedabad", "Gujarat", 1996, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("Riverside School Ahmedabad", "Ahmedabad", "Gujarat", 2001, "International Day", "Co-ed", ["IGCSE", "A-Level"], "3-18", 85),
        ("Adani Vidya Mandir Ahmedabad", "Ahmedabad", "Gujarat", 2008, "Day", "Co-ed", ["CBSE"], "5-18", 82),
    ], ["English"], "India"),
    # INDIA — Surat (+10 -> 10)
    *_make("india", [
        ("Delhi Public School Surat", "Surat", "Gujarat", 2003, "Day", "Co-ed", ["CBSE"], "3-18", 84),
        ("Fountainhead School Surat", "Surat", "Gujarat", 2007, "International Day", "Co-ed", ["IB"], "3-18", 85),
        ("GD Goenka International School Surat", "Surat", "Gujarat", 2009, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("L.P. Savani International School", "Surat", "Gujarat", 2006, "Day", "Co-ed", ["CBSE", "IGCSE"], "3-18", 82),
        ("S.D. Jain Modern School Surat", "Surat", "Gujarat", 2001, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("St. Xavier's High School Ghod Dod Road", "Surat", "Gujarat", 1972, "Day", "Co-ed", ["State Board"], "5-18", 81),
        ("Essar International School Surat", "Surat", "Gujarat", 2006, "International Day", "Co-ed", ["ICSE", "IGCSE"], "3-18", 82),
        ("Hills' High School Surat", "Surat", "Gujarat", 1995, "Day", "Co-ed", ["CBSE"], "3-18", 81),
        ("Bhulka Vihar Public School", "Surat", "Gujarat", 1999, "Day", "Co-ed", ["CBSE"], "3-18", 80),
        ("T & TV Sarvajanik High School", "Surat", "Gujarat", 1919, "Day", "Co-ed", ["State Board"], "11-18", 80),
    ], ["English", "Gujarati"], "India"),
    # INDIA — Pune (+10 -> 10)
    *_make("india", [
        ("The Bishop's School Camp Pune", "Pune", "Maharashtra", 1864, "Day", "Boys", ["ICSE", "ISC"], "4-18", 86),
        ("St. Mary's School Pune", "Pune", "Maharashtra", 1866, "Day", "Girls", ["ICSE", "ISC"], "4-18", 85),
        ("St. Vincent's High School Pune", "Pune", "Maharashtra", 1867, "Day", "Boys", ["State Board"], "5-18", 83),
        ("Hutchings High School and Junior College", "Pune", "Maharashtra", 1879, "Day", "Co-ed", ["ICSE", "ISC"], "3-18", 84),
        ("Mercedes-Benz International School Pune", "Pune", "Maharashtra", 1998, "International Day", "Co-ed", ["IB"], "3-18", 86),
        ("Indus International School Pune", "Pune", "Maharashtra", 2008, "International Boarding", "Co-ed", ["IB"], "3-18", 85),
        ("Symbiosis International School Pune", "Pune", "Maharashtra", 2005, "International Day", "Co-ed", ["IB", "IGCSE"], "3-18", 84),
        ("The Lexicon International School Wagholi", "Pune", "Maharashtra", 2006, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("Delhi Public School Pune", "Pune", "Maharashtra", 2003, "Day", "Co-ed", ["CBSE"], "3-18", 84),
        ("Fergusson Junior College Pune", "Pune", "Maharashtra", 1885, "Day", "Co-ed", ["State Board"], "15-18", 85),
    ], ["English"], "India"),

    # CHINA — Shanghai (+1 -> 10)
    *_make("china", [
        ("Yew Chung International School Puxi", "Shanghai", "Shanghai", 1993, "International Day", "Co-ed", ["IB", "IGCSE"], "2-18", 86),
    ], ["English", "Mandarin"], "China"),
    # CHINA — Chongqing (+10 -> 10)
    *_make("china", [
        ("Chongqing Nankai Middle School", "Chongqing", "Chongqing", 1936, "Public", "Co-ed", ["Gaokao", "AP"], "12-18", 87),
        ("Chongqing Bashu Middle School", "Chongqing", "Chongqing", 1933, "Public", "Co-ed", ["Gaokao", "IB"], "12-18", 87),
        ("Chongqing No. 1 Middle School", "Chongqing", "Chongqing", 1931, "Public", "Co-ed", ["Gaokao", "AP"], "12-18", 86),
        ("Chongqing No. 8 Middle School", "Chongqing", "Chongqing", 1938, "Public", "Co-ed", ["Gaokao"], "12-18", 86),
        ("High School Affiliated to Southwest University", "Chongqing", "Chongqing", 1914, "Public", "Co-ed", ["Gaokao"], "12-18", 85),
        ("Chongqing Foreign Language School", "Chongqing", "Chongqing", 1963, "Public", "Co-ed", ["Gaokao", "AP"], "12-18", 85),
        ("Chongqing Yaohui High School", "Chongqing", "Chongqing", 1943, "Public", "Co-ed", ["Gaokao"], "12-18", 83),
        ("Chongqing Yucai Secondary School", "Chongqing", "Chongqing", 1939, "Public", "Co-ed", ["Gaokao"], "12-18", 84),
        ("Chongqing Yew Chung International School", "Chongqing", "Chongqing", 2001, "International Day", "Co-ed", ["IB", "IGCSE"], "2-18", 84),
        ("Chongqing BI Academy", "Chongqing", "Chongqing", 2015, "International Day", "Co-ed", ["A-Level", "AP"], "14-18", 82),
    ], ["Mandarin", "English"], "China"),
    # CHINA — Guangzhou (+9 -> 10)
    *_make("china", [
        ("High School Affiliated to South China Normal University", "Guangzhou", "Guangdong", 1888, "Public", "Co-ed", ["Gaokao", "AP"], "12-18", 88),
        ("Guangdong Experimental High School", "Guangzhou", "Guangdong", 1872, "Public", "Co-ed", ["Gaokao", "AP"], "12-18", 87),
        ("Guangzhou Zhixin High School", "Guangzhou", "Guangdong", 1921, "Public", "Co-ed", ["Gaokao"], "12-18", 86),
        ("Guangzhou No. 2 High School", "Guangzhou", "Guangdong", 1930, "Public", "Co-ed", ["Gaokao"], "12-18", 85),
        ("Guangzhou No. 6 High School", "Guangzhou", "Guangdong", 1937, "Public", "Co-ed", ["Gaokao"], "12-18", 84),
        ("Guangya Middle School Guangzhou", "Guangzhou", "Guangdong", 1888, "Public", "Co-ed", ["Gaokao"], "12-18", 85),
        ("Clifford School Guangzhou", "Guangzhou", "Guangdong", 1996, "International Day", "Co-ed", ["IB", "AP"], "3-18", 84),
        ("British School of Guangzhou", "Guangzhou", "Guangdong", 2005, "International Day", "Co-ed", ["IGCSE", "A-Level"], "1-18", 85),
        ("Utahloy International School Guangzhou", "Guangzhou", "Guangdong", 1998, "International Day", "Co-ed", ["IB"], "2-18", 84),
    ], ["Mandarin", "English"], "China"),
    # CHINA — Tianjin (+10 -> 10)
    *_make("china", [
        ("Tianjin Nankai High School", "Tianjin", "Tianjin", 1904, "Public", "Co-ed", ["Gaokao"], "12-18", 88),
        ("Tianjin No. 1 High School", "Tianjin", "Tianjin", 1947, "Public", "Co-ed", ["Gaokao", "AP"], "12-18", 87),
        ("Tianjin Yaohua High School", "Tianjin", "Tianjin", 1927, "Public", "Co-ed", ["Gaokao"], "12-18", 86),
        ("Tianjin Experimental High School", "Tianjin", "Tianjin", 1923, "Public", "Co-ed", ["Gaokao"], "12-18", 85),
        ("Tianjin Xinhua High School", "Tianjin", "Tianjin", 1914, "Public", "Co-ed", ["Gaokao"], "12-18", 85),
        ("Tianjin Foreign Languages School", "Tianjin", "Tianjin", 1964, "Public", "Co-ed", ["Gaokao", "AP"], "12-18", 84),
        ("Tianjin No. 20 High School", "Tianjin", "Tianjin", 1952, "Public", "Co-ed", ["Gaokao"], "12-18", 83),
        ("Tianjin Yinghua International School", "Tianjin", "Tianjin", 2003, "Boarding", "Co-ed", ["A-Level", "Gaokao"], "6-18", 83),
        ("International School of Tianjin", "Tianjin", "Tianjin", 1994, "International Day", "Co-ed", ["IB"], "3-18", 85),
        ("Wellington College International Tianjin", "Tianjin", "Tianjin", 2011, "International Day", "Co-ed", ["IB", "IGCSE", "A-Level"], "2-18", 86),
    ], ["Mandarin", "English"], "China"),
    # CHINA — Shenzhen (+8 -> 10)
    *_make("china", [
        ("Shenzhen Nanshan Chinese International College", "Shenzhen", "Guangdong", 2016, "International Day", "Co-ed", ["AP"], "5-18", 84),
        ("Shenzhen Experimental School", "Shenzhen", "Guangdong", 1985, "Public", "Co-ed", ["Gaokao"], "6-18", 86),
        ("Shenzhen Foreign Languages School", "Shenzhen", "Guangdong", 1990, "Public", "Co-ed", ["Gaokao", "AP"], "12-18", 86),
        ("Shenzhen Senior High School", "Shenzhen", "Guangdong", 1997, "Public", "Co-ed", ["Gaokao"], "12-18", 85),
        ("Hongling Middle School Shenzhen", "Shenzhen", "Guangdong", 1981, "Public", "Co-ed", ["Gaokao"], "12-18", 84),
        ("Shekou International School", "Shenzhen", "Guangdong", 1988, "International Day", "Co-ed", ["IB"], "2-18", 85),
        ("International School of Nanshan Shenzhen", "Shenzhen", "Guangdong", 2002, "International Day", "Co-ed", ["IB"], "3-18", 84),
        ("QSI International School of Shenzhen", "Shenzhen", "Guangdong", 2001, "International Day", "Co-ed", ["AP", "IB"], "2-18", 83),
    ], ["Mandarin", "English"], "China"),
    # CHINA — Chengdu (+10 -> 10)
    *_make("china", [
        ("Chengdu No. 7 High School", "Chengdu", "Sichuan", 1905, "Public", "Co-ed", ["Gaokao", "AP"], "15-18", 88),
        ("Chengdu Shude High School", "Chengdu", "Sichuan", 1929, "Public", "Co-ed", ["Gaokao", "IB"], "12-18", 87),
        ("Chengdu Shishi High School", "Chengdu", "Sichuan", 194, "Public", "Co-ed", ["Gaokao", "AP"], "15-18", 87),
        ("Chengdu Foreign Languages School", "Chengdu", "Sichuan", 1989, "Public", "Co-ed", ["Gaokao", "AP"], "12-18", 86),
        ("Experimental Foreign Languages School Chengdu", "Chengdu", "Sichuan", 1963, "Public", "Co-ed", ["Gaokao"], "12-18", 85),
        ("High School Affiliated to Sichuan Normal University", "Chengdu", "Sichuan", 1953, "Public", "Co-ed", ["Gaokao"], "12-18", 84),
        ("Chengdu International School", "Chengdu", "Sichuan", 1997, "International Day", "Co-ed", ["AP"], "3-18", 84),
        ("Léman International School Chengdu", "Chengdu", "Sichuan", 2009, "International Day", "Co-ed", ["IB", "IGCSE"], "2-18", 84),
        ("BASIS International School Chengdu", "Chengdu", "Sichuan", 2022, "International Day", "Co-ed", ["AP"], "3-18", 83),
        ("Chengdu Jiaxiang Foreign Languages School", "Chengdu", "Sichuan", 2000, "Private", "Co-ed", ["Gaokao"], "6-18", 84),
    ], ["Mandarin", "English"], "China"),
    # CHINA — Xi'an (+10 -> 10)
    *_make("china", [
        ("High School Affiliated to Northwestern Polytechnical University", "Xi'an", "Shaanxi", 1971, "Public", "Co-ed", ["Gaokao"], "12-18", 88),
        ("Xi'an Gaoxin No. 1 High School", "Xi'an", "Shaanxi", 1995, "Public", "Co-ed", ["Gaokao", "AP"], "12-18", 87),
        ("High School Affiliated to Xi'an Jiaotong University", "Xi'an", "Shaanxi", 1896, "Public", "Co-ed", ["Gaokao"], "12-18", 87),
        ("High School Affiliated to Shaanxi Normal University", "Xi'an", "Shaanxi", 1910, "Public", "Co-ed", ["Gaokao"], "12-18", 86),
        ("Xi'an Tieyi High School", "Xi'an", "Shaanxi", 1929, "Public", "Co-ed", ["Gaokao"], "12-18", 86),
        ("Xi'an Middle School of Shaanxi Province", "Xi'an", "Shaanxi", 1905, "Public", "Co-ed", ["Gaokao"], "15-18", 84),
        ("Xi'an No. 1 Middle School", "Xi'an", "Shaanxi", 1947, "Public", "Co-ed", ["Gaokao"], "12-18", 83),
        ("Xi'an No. 83 Middle School", "Xi'an", "Shaanxi", 1957, "Public", "Co-ed", ["Gaokao"], "12-18", 82),
        ("Xi'an International School", "Xi'an", "Shaanxi", 1999, "International Day", "Co-ed", ["IB"], "3-18", 84),
        ("Xi'an Liangjiatan International School", "Xi'an", "Shaanxi", 2003, "International Day", "Co-ed", ["IB"], "3-18", 83),
    ], ["Mandarin", "English"], "China"),
    # CHINA — Wuhan (+10 -> 10)
    *_make("china", [
        ("No. 1 High School Affiliated to Central China Normal University", "Wuhan", "Hubei", 1950, "Public", "Co-ed", ["Gaokao"], "15-18", 88),
        ("Wuhan Foreign Languages School", "Wuhan", "Hubei", 1964, "Public", "Co-ed", ["Gaokao", "AP"], "12-18", 87),
        ("Wuhan No. 2 High School", "Wuhan", "Hubei", 1939, "Public", "Co-ed", ["Gaokao"], "12-18", 86),
        ("Wuhan No. 6 High School", "Wuhan", "Hubei", 1903, "Public", "Co-ed", ["Gaokao"], "12-18", 85),
        ("High School Affiliated to Wuhan University", "Wuhan", "Hubei", 1916, "Public", "Co-ed", ["Gaokao"], "12-18", 84),
        ("Wuhan No. 11 High School", "Wuhan", "Hubei", 1953, "Public", "Co-ed", ["Gaokao"], "15-18", 83),
        ("Wuhan No. 3 High School", "Wuhan", "Hubei", 1705, "Public", "Co-ed", ["Gaokao"], "15-18", 84),
        ("Hubei Wuchang Experimental High School", "Wuhan", "Hubei", 1920, "Public", "Co-ed", ["Gaokao"], "15-18", 85),
        ("Wuhan Yangtze International School", "Wuhan", "Hubei", 2003, "International Day", "Co-ed", ["AP"], "3-18", 84),
        ("Wuhan Britain-China School", "Wuhan", "Hubei", 2000, "International Day", "Co-ed", ["A-Level", "IB"], "14-18", 84),
    ], ["Mandarin", "English"], "China"),
    # CHINA — Hangzhou (+9 -> 10)
    *_make("china", [
        ("Hangzhou No. 2 High School", "Hangzhou", "Zhejiang", 1899, "Public", "Co-ed", ["Gaokao", "AP"], "15-18", 88),
        ("Hangzhou Xuejun High School", "Hangzhou", "Zhejiang", 1956, "Public", "Co-ed", ["Gaokao"], "15-18", 87),
        ("Hangzhou Entel Foreign Language School", "Hangzhou", "Zhejiang", 2011, "Boarding", "Co-ed", ["Gaokao", "IGCSE"], "12-18", 83),
        ("Hangzhou High School", "Hangzhou", "Zhejiang", 1899, "Public", "Co-ed", ["Gaokao"], "15-18", 86),
        ("Hangzhou No. 14 High School", "Hangzhou", "Zhejiang", 1904, "Public", "Co-ed", ["Gaokao", "AP"], "15-18", 85),
        ("Hangzhou No. 4 High School", "Hangzhou", "Zhejiang", 1899, "Public", "Co-ed", ["Gaokao", "A-Level"], "15-18", 85),
        ("Hangzhou International School", "Hangzhou", "Zhejiang", 2002, "International Day", "Co-ed", ["IB"], "2-18", 85),
        ("Wellington College International Hangzhou", "Hangzhou", "Zhejiang", 2018, "International Day", "Co-ed", ["IGCSE", "A-Level"], "2-18", 84),
        ("BASIS International School Hangzhou", "Hangzhou", "Zhejiang", 2018, "International Day", "Co-ed", ["AP"], "3-18", 85),
    ], ["Mandarin", "English"], "China"),
    # CHINA — Nanjing (+9 -> 10)
    *_make("china", [
        ("High School Affiliated to Nanjing Normal University", "Nanjing", "Jiangsu", 1902, "Public", "Co-ed", ["Gaokao", "IB"], "15-18", 88),
        ("Jinling High School Nanjing", "Nanjing", "Jiangsu", 1888, "Public", "Co-ed", ["Gaokao", "AP"], "15-18", 87),
        ("Nanjing No. 1 Middle School", "Nanjing", "Jiangsu", 1907, "Public", "Co-ed", ["Gaokao"], "15-18", 86),
        ("Nanjing Zhonghua High School", "Nanjing", "Jiangsu", 1899, "Public", "Co-ed", ["Gaokao"], "15-18", 85),
        ("Nanjing No. 29 High School", "Nanjing", "Jiangsu", 1945, "Public", "Co-ed", ["Gaokao"], "15-18", 85),
        ("Nanjing No. 13 High School", "Nanjing", "Jiangsu", 1955, "Public", "Co-ed", ["Gaokao"], "15-18", 84),
        ("Nanjing No. 9 High School", "Nanjing", "Jiangsu", 1925, "Public", "Co-ed", ["Gaokao"], "15-18", 83),
        ("Nanjing International School", "Nanjing", "Jiangsu", 1992, "International Day", "Co-ed", ["IB"], "3-18", 86),
        ("British School of Nanjing", "Nanjing", "Jiangsu", 2007, "International Day", "Co-ed", ["IGCSE", "A-Level"], "2-18", 84),
    ], ["Mandarin", "English"], "China"),

    # JAPAN — Osaka (+10 -> 10) & Nagoya (+10 -> 10)
    *_make("japan", [
        ("Kitano High School Osaka", "Osaka", "Osaka", 1873, "Public", "Co-ed", ["Japanese National"], "15-18", 87),
        ("Osaka Seiko Gakuin High School", "Osaka", "Osaka", 1962, "Private", "Boys", ["Japanese National"], "12-18", 86),
        ("Tennoji High School Osaka", "Osaka", "Osaka", 1896, "Public", "Co-ed", ["Japanese National"], "15-18", 85),
        ("Otemae High School Osaka", "Osaka", "Osaka", 1886, "Public", "Co-ed", ["Japanese National"], "15-18", 85),
        ("Osaka International School", "Osaka", "Osaka", 1991, "International Day", "Co-ed", ["IB"], "4-18", 86),
        ("Osaka YMCA International School", "Osaka", "Osaka", 2001, "International Day", "Co-ed", ["IB"], "3-18", 83),
        ("Kansai International Academy Osaka", "Osaka", "Osaka", 2001, "International Day", "Co-ed", ["IB"], "3-18", 83),
        ("Ibaraki High School Osaka", "Osaka", "Osaka", 1895, "Public", "Co-ed", ["Japanese National"], "15-18", 84),
        ("Meisei High School Osaka", "Osaka", "Osaka", 1898, "Private", "Boys", ["Japanese National"], "12-18", 83),
        ("Shitennoji High School Osaka", "Osaka", "Osaka", 1922, "Private", "Girls", ["Japanese National"], "12-18", 85),
    ], ["Japanese", "English"], "Japan"),
    *_make("japan", [
        ("Tokai Junior & Senior High School", "Nagoya", "Aichi", 1888, "Private", "Boys", ["Japanese National"], "12-18", 87),
        ("Asahigaoka High School Nagoya", "Nagoya", "Aichi", 1877, "Public", "Co-ed", ["Japanese National"], "15-18", 86),
        ("Nanzan Junior & Senior High School Boys", "Nagoya", "Aichi", 1932, "Private", "Boys", ["Japanese National"], "12-18", 85),
        ("Nanzan Junior & Senior High School Girls", "Nagoya", "Aichi", 1948, "Private", "Girls", ["Japanese National"], "12-18", 85),
        ("Meiwa High School Nagoya", "Nagoya", "Aichi", 1783, "Public", "Co-ed", ["Japanese National"], "15-18", 85),
        ("Takinomizu High School Nagoya", "Nagoya", "Aichi", 1984, "Public", "Co-ed", ["Japanese National"], "15-18", 83),
        ("Nagoya International School", "Nagoya", "Aichi", 1964, "International Day", "Co-ed", ["IB"], "3-18", 86),
        ("Aichi International School", "Nagoya", "Aichi", 2005, "International Day", "Co-ed", ["British"], "3-12", 82),
        ("Chukyo University Senior High School", "Nagoya", "Aichi", 1923, "Private", "Co-ed", ["Japanese National"], "15-18", 83),
        ("Shukutoku High School Nagoya", "Nagoya", "Aichi", 1905, "Private", "Girls", ["Japanese National"], "12-18", 83),
    ], ["Japanese", "English"], "Japan"),

    # PAKISTAN — Karachi (+2 -> 10) & Lahore (+4 -> 10)
    *_make("pakistan", [
        ("Bay View Academy Karachi", "Karachi", "Sindh", 1990, "Day", "Co-ed", ["O-Level", "A-Level"], "3-18", 83),
        ("Convent of Jesus and Mary Karachi", "Karachi", "Sindh", 1956, "Day", "Girls", ["O-Level", "A-Level"], "4-18", 83),
    ], ["English", "Urdu"], "Pakistan"),
    *_make("pakistan", [
        ("Lahore Grammar School Johar Town", "Lahore", "Punjab", 1999, "Day", "Co-ed", ["O-Level", "A-Level"], "3-18", 83),
        ("Cathedral School Lahore", "Lahore", "Punjab", 1854, "Day", "Co-ed", ["O-Level", "Matric"], "4-16", 82),
        ("Sacred Heart High School Lahore", "Lahore", "Punjab", 1907, "Day", "Girls", ["O-Level", "A-Level"], "4-18", 83),
        ("Beaconhouse Newlands Lahore", "Lahore", "Punjab", 2010, "Boarding", "Co-ed", ["IB", "O-Level", "A-Level"], "6-18", 84),
    ], ["English", "Urdu"], "Pakistan"),

    # SOUTH KOREA — Seoul (+1 -> 10) & Busan (+9 -> 10)
    *_make("south-korea", [
        ("Myungduk Foreign Language High School", "Seoul", "Seoul", 1992, "Private", "Co-ed", ["Korean National"], "15-18", 85),
    ], ["Korean", "English"], "South Korea"),
    *_make("south-korea", [
        ("Korea Science Academy of KAIST", "Busan", "Busan", 1991, "Boarding", "Co-ed", ["Korean National"], "15-18", 88),
        ("Busan International High School", "Busan", "Busan", 1998, "Public", "Co-ed", ["Korean National"], "15-18", 85),
        ("Busan Foreign Language High School", "Busan", "Busan", 1985, "Private", "Co-ed", ["Korean National"], "15-18", 84),
        ("Haeundae High School Busan", "Busan", "Busan", 1972, "Private", "Boys", ["Korean National"], "15-18", 84),
        ("Pukyong High School Busan", "Busan", "Busan", 1969, "Public", "Co-ed", ["Korean National"], "15-18", 83),
        ("International School of Busan", "Busan", "Busan", 1983, "International Day", "Co-ed", ["IB"], "3-18", 85),
        ("Busan Foreign School", "Busan", "Busan", 1996, "International Day", "Co-ed", ["AP"], "3-18", 84),
        ("Dongrae High School Busan", "Busan", "Busan", 1898, "Public", "Boys", ["Korean National"], "15-18", 83),
        ("Busan High School", "Busan", "Busan", 1913, "Public", "Boys", ["Korean National"], "15-18", 84),
    ], ["Korean", "English"], "South Korea"),

    # MALAYSIA — Kuala Lumpur (+2 -> 10), SAUDI ARABIA — Jeddah (+4 -> 10), UAE — Abu Dhabi (+3 -> 10)
    *_make("malaysia", [
        ("Mont'Kiara International School", "Kuala Lumpur", "Kuala Lumpur", 1994, "International Day", "Co-ed", ["IB", "AP"], "3-18", 85),
        ("Methodist Boys' School Kuala Lumpur", "Kuala Lumpur", "Kuala Lumpur", 1897, "Public", "Boys", ["SPM"], "13-18", 83),
    ], ["English", "Malay"], "Malaysia"),
    *_make("saudi-arabia", [
        ("Jeddah Prep and Grammar School", "Jeddah", "Makkah", 1967, "International Day", "Co-ed", ["IGCSE", "A-Level", "IB"], "3-18", 85),
        ("British International School of Jeddah", "Jeddah", "Makkah", 1977, "International Day", "Co-ed", ["IGCSE", "IB"], "3-18", 86),
        ("Jeddah Knowledge International School", "Jeddah", "Makkah", 1995, "International Day", "Co-ed", ["IB", "AP"], "3-18", 84),
        ("Al Kon International School Jeddah", "Jeddah", "Makkah", 2005, "International Day", "Co-ed", ["AP", "IGCSE"], "3-18", 83),
    ], ["English", "Arabic"], "Saudi Arabia"),
    *_make("united-arab-emirates", [
        ("Raha International School Abu Dhabi", "Abu Dhabi", "Abu Dhabi", 2006, "International Day", "Co-ed", ["IB"], "3-18", 86),
        ("Repton Abu Dhabi", "Abu Dhabi", "Abu Dhabi", 2013, "International Day", "Co-ed", ["IGCSE", "A-Level", "IB"], "3-18", 85),
        ("Abu Dhabi Indian School", "Abu Dhabi", "Abu Dhabi", 1975, "Day", "Co-ed", ["CBSE"], "3-18", 84),
    ], ["English", "Arabic"], "United Arab Emirates"),

    # TURKEY — Ankara (+7 -> 10), BANGLADESH — Chattogram (+9 -> 10), INDONESIA — Surabaya (+7) & Bandung (+8)
    *_make("turkey", [
        ("Ankara Atatürk Lisesi", "Ankara", "Ankara", 1886, "Public", "Co-ed", ["Turkish National"], "14-18", 85),
        ("Gazi Anadolu Lisesi Ankara", "Ankara", "Ankara", 1984, "Public", "Co-ed", ["Turkish National"], "14-18", 85),
        ("ODTÜ Development Foundation High School", "Ankara", "Ankara", 1989, "Private", "Co-ed", ["IB", "Turkish National"], "6-18", 85),
        ("Ankara Science High School", "Ankara", "Ankara", 1964, "Public", "Co-ed", ["Turkish National"], "14-18", 87),
        ("Lycée Français Charles de Gaulle Ankara", "Ankara", "Ankara", 1942, "International Day", "Co-ed", ["French Bac"], "3-18", 84),
        ("British Embassy School Ankara", "Ankara", "Ankara", 1959, "International Day", "Co-ed", ["British"], "3-11", 83),
        ("İhsan Doğramacı Foundation Bilkent High School", "Ankara", "Ankara", 1993, "Private", "Co-ed", ["IB", "IGCSE"], "14-18", 86),
    ], ["Turkish", "English"], "Turkey"),
    *_make("bangladesh", [
        ("Chittagong Collegiate School", "Chattogram", "Chattogram", 1836, "Public", "Boys", ["NCTB"], "10-16", 84),
        ("Dr. Khastagir Government Girls' High School", "Chattogram", "Chattogram", 1878, "Public", "Girls", ["NCTB"], "10-16", 83),
        ("Chittagong Grammar School", "Chattogram", "Chattogram", 1992, "Day", "Co-ed", ["O-Level", "A-Level"], "3-18", 84),
        ("William Carey Academy Chattogram", "Chattogram", "Chattogram", 1997, "International Day", "Co-ed", ["AP"], "3-18", 83),
        ("St. Placid's School & College Chattogram", "Chattogram", "Chattogram", 1853, "Day", "Boys", ["NCTB"], "5-18", 83),
        ("Cider International School Chattogram", "Chattogram", "Chattogram", 1997, "Day", "Co-ed", ["O-Level", "A-Level"], "3-18", 82),
        ("Ispahani Public School & College Chattogram", "Chattogram", "Chattogram", 1979, "Day", "Co-ed", ["NCTB"], "5-18", 82),
        ("Chittagong Cantonment Public College", "Chattogram", "Chattogram", 1961, "Day", "Co-ed", ["NCTB"], "5-18", 83),
        ("Sunshine Grammar School Chattogram", "Chattogram", "Chattogram", 1985, "Day", "Co-ed", ["O-Level", "A-Level"], "3-18", 82),
    ], ["Bengali", "English"], "Bangladesh"),
    *_make("indonesia", [
        ("SMA Negeri 1 Surabaya", "Surabaya", "East Java", 1950, "Public", "Co-ed", ["Indonesian National"], "15-18", 84),
        ("SMA Negeri 5 Surabaya", "Surabaya", "East Java", 1957, "Public", "Co-ed", ["Indonesian National"], "15-18", 85),
        ("SMA Kristen Petra 1 Surabaya", "Surabaya", "East Java", 1984, "Private", "Co-ed", ["Indonesian National"], "15-18", 84),
        ("Surabaya European School", "Surabaya", "East Java", 1997, "International Day", "Co-ed", ["IB", "IGCSE"], "3-18", 84),
        ("Ciputra School Surabaya", "Surabaya", "East Java", 1996, "International Day", "Co-ed", ["IB"], "3-18", 84),
        ("SMA Negeri 2 Surabaya", "Surabaya", "East Java", 1950, "Public", "Co-ed", ["Indonesian National"], "15-18", 83),
        ("Margie School Surabaya", "Surabaya", "East Java", 1992, "Private", "Co-ed", ["Indonesian National"], "6-18", 82),
        ("SMA Negeri 2 Bandung", "Bandung", "West Java", 1950, "Public", "Co-ed", ["Indonesian National"], "15-18", 84),
        ("SMA Negeri 5 Bandung", "Bandung", "West Java", 1953, "Public", "Co-ed", ["Indonesian National"], "15-18", 84),
        ("SMA BPK Penabur 1 Bandung", "Bandung", "West Java", 1950, "Private", "Co-ed", ["Indonesian National"], "15-18", 84),
        ("Stamford School Bandung", "Bandung", "West Java", 2005, "International Day", "Co-ed", ["IGCSE"], "3-18", 82),
        ("SMA Santa Angela Bandung", "Bandung", "West Java", 1905, "Private", "Co-ed", ["Indonesian National"], "15-18", 83),
        ("Cahaya Bangsa Classical School Bandung", "Bandung", "West Java", 2006, "International Day", "Co-ed", ["AP"], "3-18", 83),
        ("SMA Katolik St. Aloysius 1 Bandung", "Bandung", "West Java", 1952, "Private", "Co-ed", ["Indonesian National"], "15-18", 83),
        ("Taruna Bakti High School Bandung", "Bandung", "West Java", 1956, "Private", "Co-ed", ["Indonesian National"], "15-18", 82),
    ], ["Indonesian", "English"], "Indonesia"),
]
