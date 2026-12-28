"""Verified notable alumni (popular public personalities) with documented attendance years.

Every entry strictly uses verified historical/public biographical records.
"""

NOTABLE_ALUMNI: dict[tuple[str, str], list[dict[str, str]]] = {
    ("united-kingdom", "eton-college"): [
        {"name": "George Orwell", "attended": "1917–1921", "known_for": "Author of Nineteen Eighty-Four and Animal Farm (King's Scholar)"},
        {"name": "Prince William, Prince of Wales", "attended": "1995–2000", "known_for": "Heir apparent to the British throne"},
        {"name": "Eddie Redmayne", "attended": "1995–2000", "known_for": "Academy Award-winning actor"},
    ],
    ("united-kingdom", "winchester-college"): [
        {"name": "Rishi Sunak", "attended": "1993–1998", "known_for": "Prime Minister of the United Kingdom (2022–2024); Head Boy"},
    ],
    ("united-kingdom", "westminster-school"): [
        {"name": "John Locke", "attended": "1647–1652", "known_for": "Enlightenment philosopher and physician (King's Scholar)"},
        {"name": "A. A. Milne", "attended": "1893–1900", "known_for": "Author and creator of Winnie-the-Pooh (Queen's Scholar)"},
    ],
    ("united-states", "phillips-academy-andover"): [
        {"name": "George H. W. Bush", "attended": "Until 1942 (Class of 1942)", "known_for": "41st President of the United States"},
    ],
    ("united-states", "phillips-exeter-academy"): [
        {"name": "Mark Zuckerberg", "attended": "Until 2002 (Class of 2002)", "known_for": "Co-founder and CEO of Meta Platforms"},
    ],
    ("singapore", "raffles-institution"): [
        {"name": "Lee Kuan Yew", "attended": "1935–1940", "known_for": "Founding Prime Minister of Singapore (1959–1990)"},
    ],
    ("india", "the-doon-school"): [
        {"name": "Rajiv Gandhi", "attended": "1954–1961", "known_for": "Prime Minister of India (1984–1989)"},
        {"name": "Vikram Seth", "attended": "Until 1969 (Class of 1969)", "known_for": "Acclaimed novelist and poet (Author of A Suitable Boy)"},
    ],
    ("india", "delhi-public-school-rk-puram"): [
        {"name": "Raghuram Rajan", "attended": "1974–1981", "known_for": "Economist and 23rd Governor of the Reserve Bank of India"},
        {"name": "Randeep Hooda", "attended": "High school years (until 1995)", "known_for": "Indian film actor"},
    ],
    ("france", "lycee-henri-iv"): [
        {"name": "Emmanuel Macron", "attended": "1994–1997 (Bac 1995 & CPGE)", "known_for": "President of France"},
        {"name": "Jean-Paul Sartre", "attended": "1920–1922", "known_for": "Philosopher, playwright, and 1964 Nobel Prize in Literature laureate"},
    ],
    ("france", "lycee-louis-le-grand"): [
        {"name": "Jacques Chirac", "attended": "Late 1940s (until ~1950)", "known_for": "President of France (1995–2007)"},
        {"name": "Jean-Paul Sartre", "attended": "1922–1924 (Khâgne)", "known_for": "Existentialist philosopher and author"},
    ],
    ("switzerland", "institut-le-rosey"): [
        {"name": "King Albert II of Belgium", "attended": "Youth until July 1950", "known_for": "King of the Belgians (1993–2013)"},
        {"name": "Aga Khan IV", "attended": "9 years (prior to Harvard)", "known_for": "49th Imam of Nizari Ismaili Muslims and philanthropist"},
    ],
    ("pakistan", "aitchison-college"): [
        {"name": "Imran Khan", "attended": "1960s (until 1971)", "known_for": "22nd Prime Minister of Pakistan and 1992 Cricket World Cup-winning captain"},
    ],
    ("ghana", "achimota-school-accra"): [
        {"name": "Kwame Nkrumah", "attended": "1926–1930", "known_for": "First Prime Minister and President of independent Ghana"},
    ],
    ("australia", "sydney-grammar-school"): [
        {"name": "Malcolm Turnbull", "attended": "Until 1972 (Co-captain 1972)", "known_for": "29th Prime Minister of Australia"},
    ],
    ("switzerland", "ecolint-geneva"): [
        {"name": "Indira Gandhi", "attended": "Mid-1920s (entered 1926)", "known_for": "Prime Minister of India (1966–1977, 1980–1984)"},
        {"name": "H. Norman Schwarzkopf Jr.", "attended": "1947–1948", "known_for": "U.S. Army Four-Star General and Coalition Commander"},
        {"name": "Douglas Hofstadter", "attended": "1958–1959", "known_for": "Cognitive scientist and Pulitzer Prize-winning author of Gödel, Escher, Bach"},
        {"name": "Bob Rae", "attended": "Until 1966 (Valedictorian)", "known_for": "Canadian Ambassador to the UN and Premier of Ontario"},
    ],
    ("united-kingdom", "sevenoaks-school"): [
        {"name": "Daniel Day-Lewis", "attended": "1968–1970", "known_for": "Three-time Academy Award-winning actor"},
    ],
    ("united-states", "choate-rosemary-hall"): [
        {"name": "John F. Kennedy", "attended": "1931–1935 (Class of 1935)", "known_for": "35th President of the United States"},
    ],
    ("switzerland", "institut-auf-dem-rosenberg"): [
        {"name": "Mario Molina", "attended": "1954–1956", "known_for": "1995 Nobel Prize in Chemistry laureate for atmospheric ozone research"},
    ],
    ("singapore", "hwa-chong-institution"): [
        {"name": "Ong Teng Cheong", "attended": "Until 1955 (Class of 1955)", "known_for": "Fifth President of Singapore (1993–1999)"},
    ],
    ("united-states", "st-pauls-school-concord"): [
        {"name": "John Kerry", "attended": "1958–1962 (Class of 1962)", "known_for": "68th U.S. Secretary of State and U.S. Senator"},
    ],
    ("united-kingdom", "uwc-atlantic"): [
        {"name": "King Willem-Alexander of the Netherlands", "attended": "1983–1985 (IB Diploma)", "known_for": "King of the Netherlands"},
        {"name": "Princess Leonor of Spain", "attended": "2021–2023 (IB Diploma)", "known_for": "Princess of Asturias and heir presumptive to the Spanish throne"},
    ],
    ("canada", "upper-canada-college"): [
        {"name": "Stephen Leacock", "attended": "1882–1887 (Class of 1887)", "known_for": "Political economist and pioneering Canadian humorist"},
        {"name": "Robertson Davies", "attended": "1926–1932", "known_for": "Acclaimed Canadian novelist and founding Master of Massey College"},
        {"name": "Michael Ignatieff", "attended": "1959–1965 (Class of 1965)", "known_for": "Historian, author, and Rector of Central European University"},
    ],
    ("united-kingdom", "harrow-school"): [
        {"name": "Winston Churchill", "attended": "1888–1893", "known_for": "Prime Minister of the United Kingdom during the Second World War and Nobel laureate"},
        {"name": "Jawaharlal Nehru", "attended": "1905–1907", "known_for": "First Prime Minister of independent India (1947–1964)"},
    ],
    ("united-kingdom", "st-pauls-school-london"): [
        {"name": "John Milton", "attended": "1620–1624", "known_for": "English poet and author of Paradise Lost"},
    ],
    ("united-states", "boston-latin-school"): [
        {"name": "Benjamin Franklin", "attended": "1714–1716", "known_for": "Founding Father of the United States, polymath, and scientist"},
        {"name": "Leonard Bernstein", "attended": "1929–1935 (Class of 1935)", "known_for": "World-renowned American composer and conductor"},
    ],
    ("united-states", "stuyvesant-high-school-nyc"): [
        {"name": "Lucy Liu", "attended": "1982–1986 (Class of 1986)", "known_for": "Acclaimed American actress and director"},
    ],
    ("australia", "geelong-grammar-school"): [
        {"name": "King Charles III", "attended": "1966 (Timbertop)", "known_for": "King of the United Kingdom and the Commonwealth realms"},
        {"name": "Rupert Murdoch", "attended": "Until 1949 (Matriculated 1949)", "known_for": "Global media executive and founder of News Corp"},
    ],
    ("ghana", "mfantsipim-school-cape-coast"): [
        {"name": "Kofi Annan", "attended": "1954–1957", "known_for": "Seventh Secretary-General of the United Nations and 2001 Nobel Peace Prize laureate"},
    ],
    ("kenya", "alliance-high-school-kikuyu"): [
        {"name": "Ngũgĩ wa Thiong'o", "attended": "1955–1958", "known_for": "Kenyan novelist and leading scholar of African literature"},
    ],
    ("turkey", "robert-college-istanbul"): [
        {"name": "Orhan Pamuk", "attended": "Until 1970 (Class of 1970)", "known_for": "Turkish novelist and 2006 Nobel Prize in Literature laureate"},
    ],
    ("pakistan", "karachi-grammar-school"): [
        {"name": "Benazir Bhutto", "attended": "Until 1969 (Class of 1969)", "known_for": "11th Prime Minister of Pakistan"},
    ],
}
