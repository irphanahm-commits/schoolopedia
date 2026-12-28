"""Wave 6 expansion: Top 10 real, popular schools for 21 major Indian cities (205 schools).

Brings India from 9 Top-10 cities (100 schools) to 30 Top-10 cities (305 schools):
Jaipur, Lucknow, Chandigarh, Gurugram, Noida, Dehradun, Indore, Bhopal, Nagpur,
Kanpur, Patna, Kochi, Coimbatore, Thiruvananthapuram, Visakhapatnam, Vadodara,
Bhubaneswar, Guwahati, Ranchi, Varanasi, Agra.
"""

from __future__ import annotations

from data.schools_wave4_asia import _make

SCHOOLS_WAVE6_INDIA_CITIES: list[dict] = [
    # JAIPUR (+9 -> 10)
    *_make("india", [
        ("St. Xavier's Senior Secondary School Jaipur", "Jaipur", "Rajasthan", 1941, "Day", "Co-ed", ["CBSE"], "4-18", 84),
        ("Jayshree Periwal International School", "Jaipur", "Rajasthan", 2012, "International Boarding", "Co-ed", ["IB", "IGCSE"], "3-18", 85),
        ("Neerja Modi School Jaipur", "Jaipur", "Rajasthan", 2001, "Day", "Co-ed", ["CBSE", "IB", "IGCSE"], "3-18", 84),
        ("Delhi Public School Jaipur", "Jaipur", "Rajasthan", 2003, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Palace School Jaipur", "Jaipur", "Rajasthan", 2002, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Sanskar School Jaipur", "Jaipur", "Rajasthan", 2002, "Day", "Co-ed", ["CBSE", "IB"], "3-18", 82),
        ("St. Angela Sophia Senior Secondary School", "Jaipur", "Rajasthan", 1922, "Day", "Girls", ["CBSE"], "4-18", 82),
        ("Maharaja Sawai Man Singh Vidyalaya", "Jaipur", "Rajasthan", 1984, "Day", "Co-ed", ["CBSE"], "3-18", 84),
        ("Rukmani Birla Modern High School", "Jaipur", "Rajasthan", 2003, "Day", "Co-ed", ["CBSE"], "3-18", 82),
    ], ["English", "Hindi"], "India"),

    # LUCKNOW (+10 -> 10)
    *_make("india", [
        ("La Martiniere College Lucknow", "Lucknow", "Uttar Pradesh", 1845, "Boarding", "Boys", ["ICSE", "ISC"], "4-18", 86),
        ("La Martiniere Girls' College Lucknow", "Lucknow", "Uttar Pradesh", 1869, "Boarding", "Girls", ["ICSE", "ISC"], "4-18", 85),
        ("City Montessori School Gomti Nagar", "Lucknow", "Uttar Pradesh", 1959, "Day", "Co-ed", ["ICSE", "ISC"], "3-18", 84),
        ("Loreto Convent Intermediate College Lucknow", "Lucknow", "Uttar Pradesh", 1872, "Day", "Girls", ["ICSE", "ISC"], "4-18", 84),
        ("St. Francis' College Lucknow", "Lucknow", "Uttar Pradesh", 1885, "Day", "Boys", ["ICSE", "ISC"], "4-18", 83),
        ("Delhi Public School Eldeco Lucknow", "Lucknow", "Uttar Pradesh", 2000, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("Seth M.R. Jaipuria School Lucknow", "Lucknow", "Uttar Pradesh", 1992, "Day", "Co-ed", ["ICSE", "ISC"], "3-18", 83),
        ("Colvin Taluqdars' College Lucknow", "Lucknow", "Uttar Pradesh", 1889, "Boarding", "Boys", ["ISC", "UP Board"], "6-18", 82),
        ("Study Hall School Lucknow", "Lucknow", "Uttar Pradesh", 1986, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("Cathedral Senior Secondary School Lucknow", "Lucknow", "Uttar Pradesh", 1950, "Day", "Co-ed", ["CBSE"], "4-18", 82),
    ], ["English", "Hindi"], "India"),

    # CHANDIGARH (+10 -> 10)
    *_make("india", [
        ("St. John's High School Chandigarh", "Chandigarh", "Chandigarh", 1959, "Day", "Boys", ["CBSE"], "5-18", 85),
        ("Carmel Convent School Chandigarh", "Chandigarh", "Chandigarh", 1959, "Day", "Girls", ["CBSE"], "4-18", 84),
        ("Sacred Heart Senior Secondary School Chandigarh", "Chandigarh", "Chandigarh", 1968, "Day", "Girls", ["CBSE"], "4-18", 84),
        ("Strawberry Fields High School Chandigarh", "Chandigarh", "Chandigarh", 2004, "Day", "Co-ed", ["ICSE", "ISC", "IB"], "3-18", 85),
        ("Bhavan Vidyalaya Chandigarh", "Chandigarh", "Chandigarh", 1983, "Day", "Co-ed", ["CBSE"], "3-18", 85),
        ("St. Anne's Convent School Chandigarh", "Chandigarh", "Chandigarh", 1977, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Vivek High School Chandigarh", "Chandigarh", "Chandigarh", 1984, "Day", "Co-ed", ["CBSE"], "3-18", 84),
        ("St. Kabir Public School Chandigarh", "Chandigarh", "Chandigarh", 1974, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Delhi Public School Chandigarh", "Chandigarh", "Chandigarh", 2003, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Chitkara International School Chandigarh", "Chandigarh", "Chandigarh", 2005, "Day", "Co-ed", ["CBSE"], "3-18", 82),
    ], ["English", "Hindi", "Punjabi"], "India"),

    # GURUGRAM (+9 -> 10)
    *_make("india", [
        ("The Shri Ram School Aravali", "Gurugram", "Haryana", 2000, "Day", "Co-ed", ["ICSE", "ISC", "IB"], "3-18", 86),
        ("Delhi Public School Sector 45 Gurgaon", "Gurugram", "Haryana", 2002, "Day", "Co-ed", ["CBSE"], "3-18", 84),
        ("Heritage Xperiential Learning School Gurugram", "Gurugram", "Haryana", 2003, "Day", "Co-ed", ["CBSE", "IB", "IGCSE"], "3-18", 86),
        ("Pathways World School Aravali", "Gurugram", "Haryana", 2003, "International Boarding", "Co-ed", ["IB"], "3-18", 85),
        ("Shiv Nadar School Gurugram", "Gurugram", "Haryana", 2012, "Day", "Co-ed", ["CBSE", "IB", "IGCSE"], "3-18", 84),
        ("Amity International School Sector 46 Gurugram", "Gurugram", "Haryana", 2003, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Suncity School Gurugram", "Gurugram", "Haryana", 2006, "Day", "Co-ed", ["CBSE", "IGCSE", "IB"], "3-18", 83),
        ("GD Goenka World School Sohna", "Gurugram", "Haryana", 2003, "International Boarding", "Co-ed", ["IB", "IGCSE"], "3-18", 83),
        ("Scottish High International School Gurugram", "Gurugram", "Haryana", 2004, "International Day", "Co-ed", ["IB", "IGCSE", "ICSE"], "3-18", 83),
    ], ["English", "Hindi"], "India"),

    # NOIDA (+9 -> 10)
    *_make("india", [
        ("Step by Step School Noida", "Noida", "Uttar Pradesh", 2008, "Day", "Co-ed", ["CBSE", "IB", "IGCSE"], "3-18", 85),
        ("Shiv Nadar School Noida", "Noida", "Uttar Pradesh", 2012, "Day", "Co-ed", ["CBSE", "IB"], "3-18", 84),
        ("Lotus Valley International School Noida", "Noida", "Uttar Pradesh", 2002, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Amity International School Sector 44 Noida", "Noida", "Uttar Pradesh", 1994, "Day", "Co-ed", ["CBSE"], "3-18", 84),
        ("Somerville School Noida", "Noida", "Uttar Pradesh", 1987, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Apeejay School Noida", "Noida", "Uttar Pradesh", 1981, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Pathways School Noida", "Noida", "Uttar Pradesh", 2010, "International Day", "Co-ed", ["IB"], "3-18", 84),
        ("Kothari International School Noida", "Noida", "Uttar Pradesh", 2005, "Day", "Co-ed", ["CBSE", "IGCSE"], "3-18", 82),
        ("Gyanshree School Noida", "Noida", "Uttar Pradesh", 2013, "Day", "Co-ed", ["CBSE"], "3-18", 81),
    ], ["English", "Hindi"], "India"),

    # DEHRADUN (+8 -> 10)
    *_make("india", [
        ("Welham Boys' School Dehradun", "Dehradun", "Uttarakhand", 1937, "Boarding", "Boys", ["CBSE"], "9-18", 86),
        ("St. Joseph's Academy Dehradun", "Dehradun", "Uttarakhand", 1934, "Day", "Co-ed", ["ICSE", "ISC"], "4-18", 84),
        ("Convent of Jesus and Mary Dehradun", "Dehradun", "Uttarakhand", 1901, "Day", "Girls", ["ICSE", "ISC"], "4-18", 83),
        ("The Asian School Dehradun", "Dehradun", "Uttarakhand", 2000, "Boarding", "Co-ed", ["CBSE"], "4-18", 83),
        ("Kasiga School Dehradun", "Dehradun", "Uttarakhand", 2007, "Boarding", "Co-ed", ["CBSE", "IGCSE"], "9-18", 82),
        ("Ecole Globale International Girls' School", "Dehradun", "Uttarakhand", 2012, "Boarding", "Girls", ["CBSE", "IGCSE"], "9-18", 83),
        ("Brightlands School Dehradun", "Dehradun", "Uttarakhand", 1958, "Day", "Co-ed", ["ICSE", "ISC"], "4-18", 82),
        ("SelaQui International School Dehradun", "Dehradun", "Uttarakhand", 2000, "Boarding", "Co-ed", ["CBSE"], "10-18", 83),
    ], ["English", "Hindi"], "India"),

    # INDORE (+10 -> 10)
    *_make("india", [
        ("The Daly College Indore", "Indore", "Madhya Pradesh", 1870, "Boarding", "Co-ed", ["CBSE", "IGCSE", "A-Level"], "6-18", 86),
        ("Emerald Heights International School Indore", "Indore", "Madhya Pradesh", 1982, "Boarding", "Co-ed", ["CBSE", "IGCSE"], "3-18", 84),
        ("Shishukunj International School Indore", "Indore", "Madhya Pradesh", 2005, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Delhi Public School Indore", "Indore", "Madhya Pradesh", 2003, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("St. Paul Higher Secondary School Indore", "Indore", "Madhya Pradesh", 1951, "Day", "Boys", ["CBSE"], "4-18", 82),
        ("Choithram School Manik Bagh Indore", "Indore", "Madhya Pradesh", 1972, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("Indore Public School", "Indore", "Madhya Pradesh", 1987, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("St. Raphael's Higher Secondary School Indore", "Indore", "Madhya Pradesh", 1929, "Day", "Girls", ["CBSE"], "4-18", 81),
        ("Laurels School International Indore", "Indore", "Madhya Pradesh", 2001, "Day", "Co-ed", ["ICSE", "ISC"], "3-18", 81),
        ("New Digamber Public School Indore", "Indore", "Madhya Pradesh", 1988, "Day", "Co-ed", ["CBSE"], "3-18", 81),
    ], ["English", "Hindi"], "India"),

    # BHOPAL (+10 -> 10)
    *_make("india", [
        ("Campion School Bhopal", "Bhopal", "Madhya Pradesh", 1965, "Day", "Boys", ["CBSE"], "4-18", 83),
        ("St. Joseph's Co-Ed School Bhopal", "Bhopal", "Madhya Pradesh", 1986, "Day", "Co-ed", ["CBSE"], "4-18", 82),
        ("Delhi Public School Bhopal", "Bhopal", "Madhya Pradesh", 2000, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Sanskaar Valley School Bhopal", "Bhopal", "Madhya Pradesh", 2006, "Day", "Co-ed", ["ICSE", "ISC", "IGCSE"], "3-18", 84),
        ("Carmel Convent Senior Secondary School Bhopal", "Bhopal", "Madhya Pradesh", 1968, "Day", "Girls", ["CBSE"], "4-18", 82),
        ("St. Joseph's Convent School Idgah Hills Bhopal", "Bhopal", "Madhya Pradesh", 1956, "Day", "Girls", ["CBSE"], "4-18", 82),
        ("Billabong High International School Bhopal", "Bhopal", "Madhya Pradesh", 2005, "Day", "Co-ed", ["CBSE", "IGCSE"], "3-18", 81),
        ("Sagar Public School Saket Nagar Bhopal", "Bhopal", "Madhya Pradesh", 2001, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("St. Xavier's Senior Secondary Co-Ed School Bhopal", "Bhopal", "Madhya Pradesh", 1981, "Day", "Co-ed", ["CBSE"], "4-18", 81),
        ("World Way International School Bhopal", "Bhopal", "Madhya Pradesh", 2007, "Day", "Co-ed", ["CBSE"], "3-18", 80),
    ], ["English", "Hindi"], "India"),

    # NAGPUR (+10 -> 10)
    *_make("india", [
        ("Centre Point School Katol Road Nagpur", "Nagpur", "Maharashtra", 1988, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Bhavan's Bhagwandas Purohit Vidya Mandir Nagpur", "Nagpur", "Maharashtra", 1981, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Delhi Public School Kamptee Road Nagpur", "Nagpur", "Maharashtra", 2005, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("Modern School Koradi Road Nagpur", "Nagpur", "Maharashtra", 1980, "Day", "Co-ed", ["CBSE"], "3-18", 81),
        ("St. Francis De Sales High School Nagpur", "Nagpur", "Maharashtra", 1870, "Day", "Boys", ["State Board"], "5-16", 81),
        ("St. Ursula Girls' High School Nagpur", "Nagpur", "Maharashtra", 1922, "Day", "Girls", ["State Board"], "5-16", 80),
        ("Narayana Vidyalayam Nagpur", "Nagpur", "Maharashtra", 1988, "Day", "Co-ed", ["CBSE"], "3-18", 81),
        ("Sandipani School Nagpur", "Nagpur", "Maharashtra", 1989, "Day", "Co-ed", ["CBSE"], "3-18", 81),
        ("Somalwar High School Ramdaspeth Nagpur", "Nagpur", "Maharashtra", 1911, "Day", "Co-ed", ["State Board"], "5-16", 81),
        ("Edify School Nagpur", "Nagpur", "Maharashtra", 2012, "Day", "Co-ed", ["CBSE"], "3-18", 80),
    ], ["English", "Marathi", "Hindi"], "India"),

    # KANPUR (+10 -> 10)
    *_make("india", [
        ("Seth Anandram Jaipuria School Kanpur", "Kanpur", "Uttar Pradesh", 1974, "Day", "Co-ed", ["ICSE", "ISC"], "3-18", 84),
        ("Delhi Public School Azad Nagar Kanpur", "Kanpur", "Uttar Pradesh", 1997, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Sir Padampat Singhania Education Centre Kanpur", "Kanpur", "Uttar Pradesh", 1984, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Sheiling House School Kanpur", "Kanpur", "Uttar Pradesh", 1958, "Day", "Co-ed", ["ICSE", "ISC"], "3-18", 82),
        ("Methodist High School Kanpur", "Kanpur", "Uttar Pradesh", 1877, "Day", "Co-ed", ["ICSE", "ISC"], "4-18", 82),
        ("St. Mary's Convent High School Kanpur", "Kanpur", "Uttar Pradesh", 1899, "Day", "Girls", ["ICSE", "ISC"], "4-18", 82),
        ("Dr. Virendra Swarup Education Centre Kanpur", "Kanpur", "Uttar Pradesh", 1989, "Day", "Co-ed", ["ICSE", "ISC"], "3-18", 82),
        ("Mercy Memorial School Kanpur", "Kanpur", "Uttar Pradesh", 1974, "Day", "Co-ed", ["ICSE", "ISC"], "3-18", 81),
        ("GD Goenka Public School Kanpur", "Kanpur", "Uttar Pradesh", 2010, "Day", "Co-ed", ["CBSE"], "3-18", 81),
        ("Allenhouse Public School Khalasi Line Kanpur", "Kanpur", "Uttar Pradesh", 2006, "Day", "Co-ed", ["CBSE"], "3-18", 81),
    ], ["English", "Hindi"], "India"),

    # PATNA (+10 -> 10)
    *_make("india", [
        ("St. Xavier's High School Patna", "Patna", "Bihar", 1940, "Day", "Co-ed", ["ICSE", "ISC"], "4-18", 83),
        ("St. Michael's High School Patna", "Patna", "Bihar", 1858, "Day", "Co-ed", ["CBSE"], "4-18", 84),
        ("Notre Dame Academy Patna", "Patna", "Bihar", 1960, "Day", "Girls", ["CBSE"], "4-18", 83),
        ("Delhi Public School Patna", "Patna", "Bihar", 1998, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Don Bosco Academy Patna", "Patna", "Bihar", 1972, "Day", "Co-ed", ["ICSE", "ISC"], "4-18", 82),
        ("St. Joseph's Convent High School Patna", "Patna", "Bihar", 1853, "Day", "Girls", ["ICSE", "ISC"], "4-18", 82),
        ("Loyola High School Patna", "Patna", "Bihar", 1969, "Day", "Boys", ["CBSE"], "4-18", 81),
        ("St. Karen's High School Patna", "Patna", "Bihar", 1965, "Day", "Co-ed", ["CBSE"], "3-18", 81),
        ("Gyan Niketan Patna", "Patna", "Bihar", 1986, "Day", "Co-ed", ["CBSE"], "3-18", 81),
        ("Litera Valley School Patna", "Patna", "Bihar", 2007, "Day", "Co-ed", ["CBSE"], "3-18", 81),
    ], ["English", "Hindi"], "India"),

    # KOCHI (+10 -> 10)
    *_make("india", [
        ("The Choice School Kochi", "Kochi", "Kerala", 1991, "Day", "Co-ed", ["CBSE"], "3-18", 84),
        ("Rajagiri Public School Kalamassery", "Kochi", "Kerala", 1996, "Day", "Co-ed", ["CBSE"], "3-18", 84),
        ("Bhavan's Vidya Mandir Girinagar Kochi", "Kochi", "Kerala", 1977, "Day", "Co-ed", ["CBSE"], "3-18", 84),
        ("Global Public School Kochi", "Kochi", "Kerala", 2006, "International Day", "Co-ed", ["CBSE", "IGCSE", "IB"], "3-18", 84),
        ("Navy Children School Kochi", "Kochi", "Kerala", 1986, "Day", "Co-ed", ["CBSE"], "4-18", 82),
        ("Toc H Public School Kochi", "Kochi", "Kerala", 1978, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("Greets Public School Kochi", "Kochi", "Kerala", 1981, "Day", "Co-ed", ["CBSE"], "3-18", 81),
        ("Assisi Vidyaniketan Public School Kochi", "Kochi", "Kerala", 1991, "Day", "Co-ed", ["CBSE"], "3-18", 81),
        ("St. Teresa's Convent Girls' High School Kochi", "Kochi", "Kerala", 1887, "Day", "Girls", ["State Board"], "5-18", 82),
        ("Gregorian Public School Maradu Kochi", "Kochi", "Kerala", 2004, "Day", "Co-ed", ["CBSE"], "3-18", 82),
    ], ["English", "Malayalam"], "India"),

    # COIMBATORE (+10 -> 10)
    *_make("india", [
        ("Stanes Anglo Indian Higher Secondary School", "Coimbatore", "Tamil Nadu", 1862, "Day", "Co-ed", ["ICSE", "ISC"], "3-18", 84),
        ("PSG Public Schools Coimbatore", "Coimbatore", "Tamil Nadu", 2003, "Day", "Co-ed", ["CBSE"], "3-18", 84),
        ("The PSBB Millennium School Coimbatore", "Coimbatore", "Tamil Nadu", 2008, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Chinmaya International Residential School Coimbatore", "Coimbatore", "Tamil Nadu", 1996, "Boarding", "Co-ed", ["CBSE", "IB"], "10-18", 85),
        ("Delhi Public School Coimbatore", "Coimbatore", "Tamil Nadu", 2012, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("SBOA Matriculation and Higher Secondary School Coimbatore", "Coimbatore", "Tamil Nadu", 1985, "Day", "Co-ed", ["State Board"], "3-18", 81),
        ("Yuvabharathi Public School Coimbatore", "Coimbatore", "Tamil Nadu", 2005, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("Coimbatore Public School", "Coimbatore", "Tamil Nadu", 2009, "Day", "Co-ed", ["CBSE"], "3-18", 81),
        ("Carmel Garden Matriculation Higher Secondary School", "Coimbatore", "Tamil Nadu", 1966, "Day", "Boys", ["State Board"], "5-18", 81),
        ("Avila Convent Matriculation Higher Secondary School", "Coimbatore", "Tamil Nadu", 1968, "Day", "Girls", ["State Board"], "5-18", 81),
    ], ["English", "Tamil"], "India"),

    # THIRUVANANTHAPURAM (+10 -> 10)
    *_make("india", [
        ("Loyola School Thiruvananthapuram", "Thiruvananthapuram", "Kerala", 1961, "Day", "Boys", ["ICSE", "ISC", "CBSE"], "5-18", 85),
        ("Trivandrum International School", "Thiruvananthapuram", "Kerala", 2003, "International Boarding", "Co-ed", ["IB", "IGCSE"], "3-18", 85),
        ("Saraswathi Vidyalaya Thiruvananthapuram", "Thiruvananthapuram", "Kerala", 1991, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Sarvodaya Vidyalaya Thiruvananthapuram", "Thiruvananthapuram", "Kerala", 1973, "Day", "Co-ed", ["ICSE", "ISC", "State Board"], "4-18", 83),
        ("St. Thomas Residential School Thiruvananthapuram", "Thiruvananthapuram", "Kerala", 1966, "Boarding", "Co-ed", ["ICSE", "ISC"], "4-18", 83),
        ("Holy Angels' Convent Higher Secondary School", "Thiruvananthapuram", "Kerala", 1880, "Day", "Girls", ["State Board"], "5-18", 82),
        ("Chinmaya Vidyalaya Kunnumpuram", "Thiruvananthapuram", "Kerala", 1979, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("Christ Nagar Senior Secondary School", "Thiruvananthapuram", "Kerala", 1976, "Day", "Co-ed", ["CBSE", "ICSE"], "3-18", 82),
        ("Arya Central School Thiruvananthapuram", "Thiruvananthapuram", "Kerala", 1978, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("Kendriya Vidyalaya Pattom", "Thiruvananthapuram", "Kerala", 1964, "Public", "Co-ed", ["CBSE"], "5-18", 83),
    ], ["English", "Malayalam"], "India"),

    # VISAKHAPATNAM (+10 -> 10)
    *_make("india", [
        ("Timpany School Visakhapatnam", "Visakhapatnam", "Andhra Pradesh", 1931, "Day", "Co-ed", ["ICSE", "ISC", "CBSE"], "4-18", 83),
        ("Delhi Public School Visakhapatnam", "Visakhapatnam", "Andhra Pradesh", 1991, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Bethany School Visakhapatnam", "Visakhapatnam", "Andhra Pradesh", 1967, "Day", "Co-ed", ["ICSE", "ISC"], "3-18", 82),
        ("St. Aloysius Anglo Indian High School Visakhapatnam", "Visakhapatnam", "Andhra Pradesh", 1847, "Day", "Boys", ["State Board"], "5-16", 81),
        ("St. Joseph's Girls' High School Visakhapatnam", "Visakhapatnam", "Andhra Pradesh", 1871, "Day", "Girls", ["State Board"], "5-16", 81),
        ("Oakridge International School Visakhapatnam", "Visakhapatnam", "Andhra Pradesh", 2008, "International Day", "Co-ed", ["IB", "CBSE"], "3-18", 83),
        ("Sri Prakash Vidyaniketan Visakhapatnam", "Visakhapatnam", "Andhra Pradesh", 1977, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("Visakha Valley School", "Visakhapatnam", "Andhra Pradesh", 1968, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("Navy Children School Visakhapatnam", "Visakhapatnam", "Andhra Pradesh", 1965, "Day", "Co-ed", ["CBSE"], "4-18", 82),
        ("Silver Oaks International School Visakhapatnam", "Visakhapatnam", "Andhra Pradesh", 2012, "International Day", "Co-ed", ["IB", "CBSE"], "3-18", 82),
    ], ["English", "Telugu"], "India"),

    # VADODARA (+10 -> 10)
    *_make("india", [
        ("Navrachana School Sama Vadodara", "Vadodara", "Gujarat", 1967, "Day", "Co-ed", ["CBSE"], "3-18", 84),
        ("Navrachana International School Vadodara", "Vadodara", "Gujarat", 2003, "International Boarding", "Co-ed", ["IB", "IGCSE"], "3-18", 84),
        ("Delhi Public School Vadodara", "Vadodara", "Gujarat", 2003, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Baroda High School Alkapuri", "Vadodara", "Gujarat", 1961, "Day", "Co-ed", ["State Board"], "4-18", 82),
        ("Bright Day School Vadodara", "Vadodara", "Gujarat", 1984, "Day", "Co-ed", ["CBSE", "State Board"], "3-18", 81),
        ("Anand Vidya Vihar Vadodara", "Vadodara", "Gujarat", 1995, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("Vibgyor High School Vadodara", "Vadodara", "Gujarat", 2010, "Day", "Co-ed", ["CBSE", "ICSE"], "3-18", 81),
        ("Convent of Jesus and Mary Vadodara", "Vadodara", "Gujarat", 1953, "Day", "Girls", ["State Board"], "4-18", 81),
        ("Rosary High School Vadodara", "Vadodara", "Gujarat", 1957, "Day", "Co-ed", ["State Board"], "4-18", 81),
        ("Tejas Vidyalaya Vadodara", "Vadodara", "Gujarat", 1982, "Day", "Co-ed", ["State Board"], "4-18", 80),
    ], ["English", "Gujarati"], "India"),

    # BHUBANESWAR (+10 -> 10)
    *_make("india", [
        ("SAI International School Bhubaneswar", "Bhubaneswar", "Odisha", 2008, "Boarding", "Co-ed", ["CBSE", "IGCSE"], "3-18", 85),
        ("Mother's Public School Bhubaneswar", "Bhubaneswar", "Odisha", 1991, "Day", "Co-ed", ["CBSE"], "3-18", 84),
        ("DAV Public School Chandrasekharpur", "Bhubaneswar", "Odisha", 1989, "Day", "Co-ed", ["CBSE"], "3-18", 84),
        ("Delhi Public School Kalinga Bhubaneswar", "Bhubaneswar", "Odisha", 2003, "Boarding", "Co-ed", ["CBSE"], "3-18", 83),
        ("St. Xavier's High School Kedargouri Bhubaneswar", "Bhubaneswar", "Odisha", 1988, "Day", "Co-ed", ["ICSE", "ISC"], "4-18", 82),
        ("Loyola School Bhubaneswar", "Bhubaneswar", "Odisha", 2001, "Day", "Co-ed", ["ICSE", "ISC"], "4-18", 83),
        ("ODM Public School Bhubaneswar", "Bhubaneswar", "Odisha", 1989, "Boarding", "Co-ed", ["CBSE"], "3-18", 82),
        ("Stewart School Bhubaneswar", "Bhubaneswar", "Odisha", 1960, "Day", "Co-ed", ["ICSE", "ISC"], "4-18", 82),
        ("KIIT International School Bhubaneswar", "Bhubaneswar", "Odisha", 2007, "International Boarding", "Co-ed", ["IB", "IGCSE", "CBSE"], "3-18", 83),
        ("Buxi Jagabandhu English Medium School", "Bhubaneswar", "Odisha", 1974, "Day", "Co-ed", ["CBSE"], "3-18", 82),
    ], ["English", "Odia"], "India"),

    # GUWAHATI (+10 -> 10)
    *_make("india", [
        ("Delhi Public School Guwahati", "Guwahati", "Assam", 2003, "Boarding", "Co-ed", ["CBSE"], "3-18", 84),
        ("Sanskriti The Gurukul Guwahati", "Guwahati", "Assam", 2002, "Day", "Co-ed", ["ICSE", "ISC", "CBSE"], "3-18", 84),
        ("Don Bosco School Panbazar Guwahati", "Guwahati", "Assam", 1948, "Day", "Co-ed", ["CBSE"], "4-18", 83),
        ("Maria's Public School Guwahati", "Guwahati", "Assam", 1988, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("Sarala Birla Gyan Jyoti Guwahati", "Guwahati", "Assam", 2004, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("Royal Global School Guwahati", "Guwahati", "Assam", 2012, "Boarding", "Co-ed", ["CBSE"], "3-18", 82),
        ("St. Mary's Higher Secondary School Guwahati", "Guwahati", "Assam", 1916, "Day", "Girls", ["State Board", "CBSE"], "4-18", 81),
        ("Faculty Higher Secondary School Guwahati", "Guwahati", "Assam", 1988, "Day", "Co-ed", ["CBSE"], "3-18", 81),
        ("South Point School Guwahati", "Guwahati", "Assam", 1976, "Day", "Co-ed", ["CBSE"], "3-18", 81),
        ("Army Public School Narangi Guwahati", "Guwahati", "Assam", 1982, "Public", "Co-ed", ["CBSE"], "5-18", 82),
    ], ["English", "Assamese"], "India"),

    # RANCHI (+10 -> 10)
    *_make("india", [
        ("Delhi Public School Ranchi", "Ranchi", "Jharkhand", 1989, "Day", "Co-ed", ["CBSE"], "3-18", 85),
        ("Jawahar Vidya Mandir Shyamali Ranchi", "Ranchi", "Jharkhand", 1972, "Day", "Co-ed", ["CBSE"], "4-18", 85),
        ("St. Xavier's School Doranda Ranchi", "Ranchi", "Jharkhand", 1960, "Day", "Co-ed", ["ICSE", "ISC"], "4-18", 83),
        ("Loreto Convent Ranchi", "Ranchi", "Jharkhand", 1943, "Day", "Girls", ["ICSE", "ISC"], "4-18", 83),
        ("Bishop Westcott Boys' School Ranchi", "Ranchi", "Jharkhand", 1927, "Boarding", "Boys", ["ICSE", "ISC"], "4-18", 82),
        ("Surendranath Centenary School Ranchi", "Ranchi", "Jharkhand", 1988, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("DAV Public School Hehal Ranchi", "Ranchi", "Jharkhand", 1989, "Day", "Co-ed", ["CBSE"], "3-18", 82),
        ("Sarala Birla Public School Ranchi", "Ranchi", "Jharkhand", 2010, "Day", "Co-ed", ["CBSE"], "3-18", 81),
        ("Kairali School Ranchi", "Ranchi", "Jharkhand", 1978, "Day", "Co-ed", ["CBSE"], "3-18", 81),
        ("Taurian World School Ranchi", "Ranchi", "Jharkhand", 2008, "Boarding", "Co-ed", ["CBSE"], "6-18", 82),
    ], ["English", "Hindi"], "India"),

    # VARANASI (+10 -> 10)
    *_make("india", [
        ("Sunbeam School Bhagwanpur Varanasi", "Varanasi", "Uttar Pradesh", 1972, "Day", "Co-ed", ["CBSE"], "3-18", 84),
        ("Delhi Public School Varanasi", "Varanasi", "Uttar Pradesh", 2003, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("St. John's School Marhauli Varanasi", "Varanasi", "Uttar Pradesh", 1964, "Day", "Co-ed", ["ICSE", "ISC"], "4-18", 83),
        ("Central Hindu Boys' School BHU Varanasi", "Varanasi", "Uttar Pradesh", 1898, "Public", "Boys", ["CBSE"], "11-18", 84),
        ("Central Hindu Girls' School BHU Varanasi", "Varanasi", "Uttar Pradesh", 1904, "Public", "Girls", ["CBSE"], "11-18", 83),
        ("Rajghat Besant School Varanasi", "Varanasi", "Uttar Pradesh", 1934, "Boarding", "Co-ed", ["CBSE"], "7-18", 84),
        ("Aryan International School Varanasi", "Varanasi", "Uttar Pradesh", 2003, "Day", "Co-ed", ["CBSE"], "3-18", 81),
        ("Sant Atulanand Convent School Varanasi", "Varanasi", "Uttar Pradesh", 1983, "Day", "Co-ed", ["CBSE"], "3-18", 81),
        ("St. Mary's Convent School Varanasi", "Varanasi", "Uttar Pradesh", 1963, "Day", "Girls", ["ICSE", "ISC"], "4-18", 81),
        ("GD Goenka Public School Varanasi", "Varanasi", "Uttar Pradesh", 2012, "Day", "Co-ed", ["CBSE"], "3-18", 81),
    ], ["English", "Hindi"], "India"),

    # AGRA (+10 -> 10)
    *_make("india", [
        ("St. Peter's College Agra", "Agra", "Uttar Pradesh", 1846, "Day", "Boys", ["ICSE", "ISC"], "4-18", 84),
        ("St. Paul's Church College Agra", "Agra", "Uttar Pradesh", 1962, "Day", "Co-ed", ["ICSE", "ISC"], "4-18", 82),
        ("St. Patrick's Junior College Agra", "Agra", "Uttar Pradesh", 1842, "Day", "Girls", ["ICSE", "ISC"], "4-18", 83),
        ("Delhi Public School Agra", "Agra", "Uttar Pradesh", 2002, "Day", "Co-ed", ["CBSE"], "3-18", 83),
        ("St. Clare's Senior Secondary School Agra", "Agra", "Uttar Pradesh", 1965, "Day", "Co-ed", ["CBSE"], "4-18", 81),
        ("St. George's College Agra", "Agra", "Uttar Pradesh", 1928, "Day", "Co-ed", ["ICSE", "ISC"], "4-18", 81),
        ("Army Public School Agra", "Agra", "Uttar Pradesh", 1992, "Public", "Co-ed", ["CBSE"], "5-18", 81),
        ("GD Goenka Public School Agra", "Agra", "Uttar Pradesh", 2009, "Day", "Co-ed", ["CBSE"], "3-18", 81),
        ("John Milton Public School Agra", "Agra", "Uttar Pradesh", 1990, "Day", "Co-ed", ["CBSE"], "3-18", 80),
        ("Prelude Public School Agra", "Agra", "Uttar Pradesh", 1999, "Day", "Co-ed", ["CBSE"], "3-18", 80),
    ], ["English", "Hindi"], "India"),
]
