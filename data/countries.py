"""Global regions and 50 countries dataset for schoolopedia.com."""

REGIONS = [
    {
        "slug": "asia",
        "name": "Asia",
        "description": "Home to the world's largest school networks, rigorous national examination systems, and rapidly growing international IB, British, and American campuses across East, South, Southeast, and West Asia.",
    },
    {
        "slug": "europe",
        "name": "Europe",
        "description": "Featuring centuries-old collegiate boarding schools, Swiss alpine international academies, selective public lycées and gymnasiums, and leading Nordic and IB institutions.",
    },
    {
        "slug": "north-america",
        "name": "North America",
        "description": "Known for historic New England academies, public magnet STEM schools, Canadian independent colleges, and bilingual international schools across Mexico, Costa Rica, and the Caribbean.",
    },
    {
        "slug": "south-america",
        "name": "South America",
        "description": "Leading bilingual IB, British, American, and national university-affiliated schools anchoring education across major South American capitals.",
    },
    {
        "slug": "africa",
        "name": "Africa",
        "description": "Prestigious heritage boarding colleges, national centers of academic excellence, and internationally accredited day and residential schools spanning North, West, East, and Southern Africa.",
    },
    {
        "slug": "oceania",
        "name": "Oceania",
        "description": "Historic Australian grammar schools, selective state high schools, New Zealand collegiate institutions, and regional international schools serving the South Pacific.",
    },
]

COUNTRIES = [
    # ASIA (16)
    {"slug": "india", "name": "India", "iso": "IN", "region": "asia", "capital": "New Delhi", "education_focus": "CBSE, CISCE (ICSE/ISC), IB, Cambridge IGCSE, and heritage residential schools."},
    {"slug": "china", "name": "China", "iso": "CN", "region": "asia", "capital": "Beijing", "education_focus": "Selective public high schools affiliated with top universities alongside international IB/AP academies."},
    {"slug": "singapore", "name": "Singapore", "iso": "SG", "region": "asia", "capital": "Singapore", "education_focus": "World-leading Integrated Programme (IP), GCE A-Level, and global IB Diploma campuses."},
    {"slug": "japan", "name": "Japan", "iso": "JP", "region": "asia", "capital": "Tokyo", "education_focus": "Selective private and national secondary schools paired with international IB residential colleges."},
    {"slug": "south-korea", "name": "South Korea", "iso": "KR", "region": "asia", "capital": "Seoul", "education_focus": "Autonomous private and science high schools alongside Jeju and Seoul international schools."},
    {"slug": "united-arab-emirates", "name": "United Arab Emirates", "iso": "AE", "region": "asia", "capital": "Abu Dhabi", "education_focus": "Global hub for IB, British A-Level, American AP, and CBSE international schools in Dubai and Abu Dhabi."},
    {"slug": "saudi-arabia", "name": "Saudi Arabia", "iso": "SA", "region": "asia", "capital": "Riyadh", "education_focus": "International American, British, and IB academies serving diplomatic and global communities."},
    {"slug": "qatar", "name": "Qatar", "iso": "QA", "region": "asia", "capital": "Doha", "education_focus": "Qatar Foundation and international IB, British, and CBSE campuses centered in Doha."},
    {"slug": "malaysia", "name": "Malaysia", "iso": "MY", "region": "asia", "capital": "Kuala Lumpur", "education_focus": "British, IB, and international boarding colleges alongside historic national institutions."},
    {"slug": "thailand", "name": "Thailand", "iso": "TH", "region": "asia", "capital": "Bangkok", "education_focus": "Established British, American, and IB international schools across Bangkok and Chiang Mai."},
    {"slug": "indonesia", "name": "Indonesia", "iso": "ID", "region": "asia", "capital": "Jakarta", "education_focus": "Leading IB, American, British, and sustainability-focused international schools in Jakarta and Bali."},
    {"slug": "vietnam", "name": "Vietnam", "iso": "VN", "region": "asia", "capital": "Hanoi", "education_focus": "International IB and British schools alongside selective gifted public high schools."},
    {"slug": "pakistan", "name": "Pakistan", "iso": "PK", "region": "asia", "capital": "Islamabad", "education_focus": "Historic boarding colleges and top Cambridge O/A-Level institutions in Lahore, Karachi, and Islamabad."},
    {"slug": "bangladesh", "name": "Bangladesh", "iso": "BD", "region": "asia", "capital": "Dhaka", "education_focus": "Top Cambridge/Edexcel English-medium schools and historic national colleges in Dhaka."},
    {"slug": "turkey", "name": "Turkey", "iso": "TR", "region": "asia", "capital": "Ankara", "education_focus": "Historic Istanbul colleges blending Turkish national, American AP, French, and IB tracks."},
    {"slug": "israel", "name": "Israel", "iso": "IL", "region": "asia", "capital": "Jerusalem", "education_focus": "Bagrut STEM secondary leaders, historic Tel Aviv/Jerusalem gyms, and international IB schools."},
    {"slug": "philippines", "name": "Philippines", "iso": "PH", "region": "asia", "capital": "Manila", "education_focus": "Premier Metro Manila international IB/AP academies and top Philippine science and university-affiliated schools."},
    {"slug": "hong-kong", "name": "Hong Kong", "iso": "HK", "region": "asia", "capital": "Hong Kong", "education_focus": "Leading IB Continuum, ESF, British A-Level, and historic HKDSE secondary colleges across Hong Kong Island and Kowloon."},
    {"slug": "taiwan", "name": "Taiwan", "iso": "TW", "region": "asia", "capital": "Taipei", "education_focus": "Top Taipei national senior high schools paired with acclaimed American AP and IB international academies."},
    {"slug": "iran", "name": "Iran", "iso": "IR", "region": "asia", "capital": "Tehran", "education_focus": "NODET (SAMPAD) science and mathematics high schools and historic Tehran university-affiliated secondary colleges."},
    {"slug": "iraq", "name": "Iraq", "iso": "IQ", "region": "asia", "capital": "Baghdad", "education_focus": "Leading Baghdad distinguished secondary schools and accredited international IB/American/British academies."},
    {"slug": "myanmar", "name": "Myanmar", "iso": "MM", "region": "asia", "capital": "Naypyidaw", "education_focus": "Established Yangon IB, American AP, and Cambridge IGCSE/A-Level international schools alongside heritage national colleges."},

    # EUROPE (14)
    {"slug": "united-kingdom", "name": "United Kingdom", "iso": "GB", "region": "europe", "capital": "London", "education_focus": "Historic public boarding colleges, leading London day schools, and IB/A-Level institutions."},
    {"slug": "switzerland", "name": "Switzerland", "iso": "CH", "region": "europe", "capital": "Bern", "education_focus": "Alpine international boarding schools offering IB, bilingual Swiss Matura, and global diplomacy tracks."},
    {"slug": "france", "name": "France", "iso": "FR", "region": "europe", "capital": "Paris", "education_focus": "Prestigious Parisian lycées offering the French Baccalauréat, OIB, and international programs."},
    {"slug": "germany", "name": "Germany", "iso": "DE", "region": "europe", "capital": "Berlin", "education_focus": "Historic boarding gymnasiums, Abitur institutions, and leading IB international schools."},
    {"slug": "netherlands", "name": "Netherlands", "iso": "NL", "region": "europe", "capital": "Amsterdam", "education_focus": "International IB schools in Amsterdam and The Hague alongside historic Dutch gymnasia."},
    {"slug": "spain", "name": "Spain", "iso": "ES", "region": "europe", "capital": "Madrid", "education_focus": "British, American, IB, and bilingual Spanish Bachillerato schools in Madrid and Barcelona."},
    {"slug": "italy", "name": "Italy", "iso": "IT", "region": "europe", "capital": "Rome", "education_focus": "Global UWC and international IB academies plus historic Italian liceo classico institutions."},
    {"slug": "sweden", "name": "Sweden", "iso": "SE", "region": "europe", "capital": "Stockholm", "education_focus": "Nordic independent gymnasia and English-language IB Diploma institutions."},
    {"slug": "denmark", "name": "Denmark", "iso": "DK", "region": "europe", "capital": "Copenhagen", "education_focus": "Historic boarding schools and sustainability-led international IB schools in Greater Copenhagen."},
    {"slug": "norway", "name": "Norway", "iso": "NO", "region": "europe", "capital": "Oslo", "education_focus": "Nordic values-driven UWC residential education and top Oslo international and public schools."},
    {"slug": "finland", "name": "Finland", "iso": "FI", "region": "europe", "capital": "Helsinki", "education_focus": "Internationally acclaimed Finnish upper secondary schools and IB tracks in Helsinki."},
    {"slug": "ireland", "name": "Ireland", "iso": "IE", "region": "europe", "capital": "Dublin", "education_focus": "Leading Irish Leaving Certificate and IB boarding and day colleges centered around Dublin."},
    {"slug": "austria", "name": "Austria", "iso": "AT", "region": "europe", "capital": "Vienna", "education_focus": "Diplomatic international schools in Vienna and centuries-old Austrian collegiate gymnasia."},
    {"slug": "poland", "name": "Poland", "iso": "PL", "region": "europe", "capital": "Warsaw", "education_focus": "Top Polish Matura high schools and international IB/British academies in Warsaw and Kraków."},
    {"slug": "russia", "name": "Russia", "iso": "RU", "region": "europe", "capital": "Moscow", "education_focus": "Renowned Moscow and Saint Petersburg physics-mathematics lyceums, university-affiliated schools, and international IB campuses."},

    # NORTH AMERICA (5)
    {"slug": "united-states", "name": "United States", "iso": "US", "region": "north-america", "capital": "Washington, D.C.", "education_focus": "Historic New England boarding academies, elite urban independent schools, and selective public STEM high schools."},
    {"slug": "canada", "name": "Canada", "iso": "CA", "region": "north-america", "capital": "Ottawa", "education_focus": "Independent IB/AP boarding colleges and UWC global campuses across Ontario, Quebec, and British Columbia."},
    {"slug": "mexico", "name": "Mexico", "iso": "MX", "region": "north-america", "capital": "Mexico City", "education_focus": "Bilingual IB, American, and international institutions concentrated in Mexico City and Monterrey."},
    {"slug": "costa-rica", "name": "Costa Rica", "iso": "CR", "region": "north-america", "capital": "San José", "education_focus": "Conservation-minded international IB, American, and bilingual schools in Central America."},
    {"slug": "jamaica", "name": "Jamaica", "iso": "JM", "region": "north-america", "capital": "Kingston", "education_focus": "Historic Caribbean grammar schools delivering strong CSEC/CAPE and international outcomes."},

    # SOUTH AMERICA (5)
    {"slug": "brazil", "name": "Brazil", "iso": "BR", "region": "south-america", "capital": "Brasília", "education_focus": "British, American, IB, and Brazilian bilingual schools centered in São Paulo and Rio de Janeiro."},
    {"slug": "argentina", "name": "Argentina", "iso": "AR", "region": "south-america", "capital": "Buenos Aires", "education_focus": "University-affiliated national colegios and historic Scottish/British bilingual colleges in Buenos Aires."},
    {"slug": "chile", "name": "Chile", "iso": "CL", "region": "south-america", "capital": "Santiago", "education_focus": "Top Santiago IB, American, and British bilingual schools alongside leading national institutions."},
    {"slug": "colombia", "name": "Colombia", "iso": "CO", "region": "south-america", "capital": "Bogotá", "education_focus": "Bilingual American, British, Swiss, and IB academies concentrated in Bogotá and Medellín."},
    {"slug": "peru", "name": "Peru", "iso": "PE", "region": "south-america", "capital": "Lima", "education_focus": "Long-standing American, British, and IB schools shaping secondary education in Lima."},

    # AFRICA (7)
    {"slug": "south-africa", "name": "South Africa", "iso": "ZA", "region": "africa", "capital": "Pretoria", "education_focus": "Historic boarding colleges and top IEB/NSC schools in Johannesburg, Pretoria, Cape Town, and KwaZulu-Natal."},
    {"slug": "kenya", "name": "Kenya", "iso": "KE", "region": "africa", "capital": "Nairobi", "education_focus": "Renowned national schools and top IB/British international campuses serving East Africa."},
    {"slug": "nigeria", "name": "Nigeria", "iso": "NG", "region": "africa", "capital": "Abuja", "education_focus": "Selective Jesuit, heritage federal colleges, and leading British/IB day schools in Abuja and Lagos."},
    {"slug": "egypt", "name": "Egypt", "iso": "EG", "region": "africa", "capital": "Cairo", "education_focus": "Historic Alexandria and Cairo colleges alongside accredited American, British, and IB schools."},
    {"slug": "morocco", "name": "Morocco", "iso": "MA", "region": "africa", "capital": "Rabat", "education_focus": "AEFE French lycées, American/IB international schools, and heritage Moroccan colleges."},
    {"slug": "ghana", "name": "Ghana", "iso": "GH", "region": "africa", "capital": "Accra", "education_focus": "Prestigious WASSCE heritage boarding schools and international IB academies in Accra."},
    {"slug": "tanzania", "name": "Tanzania", "iso": "TZ", "region": "africa", "capital": "Dodoma", "education_focus": "East African UWC and IB international schools alongside leading national secondary institutions."},
    {"slug": "dr-congo", "name": "DR Congo", "iso": "CD", "region": "africa", "capital": "Kinshasa", "education_focus": "Leading Kinshasa French AEFE, Belgian, American/IB international schools, and historic Jesuit colleges."},
    {"slug": "angola", "name": "Angola", "iso": "AO", "region": "africa", "capital": "Luanda", "education_focus": "Top Luanda international IB, British, Portuguese, and French bilingual academies serving Lusophone Africa."},
    {"slug": "sudan", "name": "Sudan", "iso": "SD", "region": "africa", "capital": "Khartoum", "education_focus": "Established Khartoum international British IGCSE, IB, American, and heritage national colleges."},
    {"slug": "ivory-coast", "name": "Ivory Coast", "iso": "CI", "region": "africa", "capital": "Yamoussoukro", "education_focus": "Leading Abidjan AEFE French lycées, American/IB international schools, and top West African secondary colleges."},
    {"slug": "ethiopia", "name": "Ethiopia", "iso": "ET", "region": "africa", "capital": "Addis Ababa", "education_focus": "Diplomatic IB, British, French, and German international schools centered in Addis Ababa."},

    # OCEANIA (3)
    {"slug": "australia", "name": "Australia", "iso": "AU", "region": "oceania", "capital": "Canberra", "education_focus": "Historic independent grammar schools and selective public high schools across Sydney and Melbourne."},
    {"slug": "new-zealand", "name": "New Zealand", "iso": "NZ", "region": "oceania", "capital": "Wellington", "education_focus": "Established grammar schools and collegiate institutions delivering NCEA, Cambridge, and IB tracks."},
    {"slug": "fiji", "name": "Fiji", "iso": "FJ", "region": "oceania", "capital": "Suva", "education_focus": "Regional Pacific international IB school and storied Fijian secondary colleges centered in Suva."},
]
