"""
Map a LinkedIn location string to a country, for the per-country sheets.

LinkedIn location strings vary a lot:
    "Chennai, Tamil Nadu, India"      -> India
    "Greater Hyderabad Area"          -> India   (city lookup)
    "Munich, Bavaria, Germany"        -> Germany
    "Pune/Pimpri-Chinchwad Area"      -> India   (city lookup)
"""

import re

COUNTRIES = [
    "India", "United States", "United Kingdom", "Germany", "France", "Italy",
    "Spain", "Netherlands", "Sweden", "Switzerland", "Austria", "Belgium",
    "Denmark", "Poland", "Czechia", "Czech Republic", "Romania", "Hungary",
    "Portugal", "Ireland", "Finland", "Norway", "Turkey", "Canada", "Mexico",
    "Brazil", "Singapore", "Malaysia", "Japan", "South Korea", "China",
    "Taiwan", "Thailand", "Vietnam", "Indonesia", "Philippines", "Australia",
    "New Zealand", "United Arab Emirates", "Saudi Arabia", "Qatar", "Israel",
    "Egypt", "South Africa", "Morocco", "Russia", "Ukraine", "Greece",
    "Bulgaria", "Slovakia", "Slovenia", "Croatia", "Serbia", "Lithuania",
    "Latvia", "Estonia", "Luxembourg", "Argentina", "Chile", "Colombia",
    "Peru", "Hong Kong", "Pakistan", "Bangladesh", "Sri Lanka", "Nigeria",
    "Kenya", "Tunisia", "Jordan", "Kuwait", "Bahrain", "Oman",
]

ALIASES = {
    "usa": "United States", "u.s.": "United States", "us": "United States",
    "uk": "United Kingdom", "u.k.": "United Kingdom",
    "uae": "United Arab Emirates", "czech republic": "Czechia",
    "korea": "South Korea", "republic of korea": "South Korea",
    "russian federation": "Russia", "viet nam": "Vietnam",
}

# cities / regions that appear without a country suffix
CITY_COUNTRY = {
    "India": [
        "bengaluru", "bangalore", "hyderabad", "chennai", "pune", "mumbai",
        "noida", "gurugram", "gurgaon", "delhi", "kolkata", "ahmedabad",
        "coimbatore", "kochi", "cochin", "trivandrum", "mysuru", "mysore",
        "nagpur", "indore", "jaipur", "chandigarh", "vadodara", "surat",
        "bhubaneswar", "visakhapatnam", "thane", "navi mumbai", "pimpri",
        "karnataka", "maharashtra", "telangana", "tamil nadu", "gujarat",
        "haryana", "kerala", "andhra pradesh", "uttar pradesh", "west bengal",
        "punjab", "rajasthan", "madhya pradesh", "odisha",
    ],
    "United States": [
        "detroit", "michigan", "texas", "california", "ohio", "illinois",
        "seattle", "atlanta", "boston", "chicago", "houston", "dallas",
        "phoenix", "denver", "charlotte", "raleigh", "austin", "san jose",
        "new york", "new jersey", "pennsylvania", "florida", "georgia",
        "indiana", "wisconsin", "minnesota", "missouri", "tennessee",
        "arizona", "colorado", "oregon", "virginia", "maryland", "alabama",
        "kentucky", "iowa", "kansas", "oklahoma", "connecticut", "hawaii",
        "north carolina", "south carolina", "utah", "nevada", "nebraska",
    ],
    "Germany": ["munich", "münchen", "berlin", "hamburg", "stuttgart",
                "frankfurt", "cologne", "köln", "düsseldorf", "nuremberg",
                "nürnberg", "bavaria", "bayern", "erlangen", "karlsruhe"],
    "United Kingdom": ["london", "manchester", "birmingham", "bristol",
                       "leeds", "glasgow", "edinburgh", "cambridge", "england",
                       "scotland", "wales"],
    "Canada": ["toronto", "ontario", "vancouver", "montreal", "quebec",
               "calgary", "alberta", "ottawa"],
    "Poland": ["warsaw", "krakow", "kraków", "wroclaw", "wrocław", "gdansk"],
    "Romania": ["bucharest", "cluj", "timisoara", "brasov", "iasi"],
    "Czechia": ["prague", "praha", "brno", "ostrava"],
    "France": ["paris", "lyon", "toulouse", "grenoble", "nantes", "lille"],
    "Netherlands": ["amsterdam", "eindhoven", "rotterdam", "utrecht", "hague"],
    "Sweden": ["stockholm", "gothenburg", "göteborg", "malmö", "lund"],
    "Spain": ["madrid", "barcelona", "valencia", "bilbao", "sevilla"],
    "Italy": ["milan", "milano", "rome", "roma", "turin", "torino", "bologna"],
    "Switzerland": ["zurich", "zürich", "geneva", "basel", "bern", "lausanne"],
    "Japan": ["tokyo", "osaka", "nagoya", "yokohama", "kyoto"],
    "China": ["shanghai", "beijing", "shenzhen", "guangzhou", "suzhou"],
    "Australia": ["sydney", "melbourne", "brisbane", "perth", "adelaide"],
    "Mexico": ["monterrey", "guadalajara", "queretaro", "querétaro"],
    "Brazil": ["sao paulo", "são paulo", "campinas", "curitiba"],
    "Singapore": ["singapore"],
    "United Arab Emirates": ["dubai", "abu dhabi", "sharjah"],
    "Turkey": ["istanbul", "ankara", "izmir", "bursa"],
    "Hungary": ["budapest", "debrecen"],
    "Ireland": ["dublin", "cork", "galway"],
    "Portugal": ["lisbon", "lisboa", "porto"],
    "Belgium": ["brussels", "antwerp", "leuven", "ghent"],
    "Austria": ["vienna", "wien", "graz", "linz"],
    "Denmark": ["copenhagen", "aarhus"],
    "Finland": ["helsinki", "tampere", "espoo"],
    "Norway": ["oslo", "bergen", "trondheim"],
    "Malaysia": ["kuala lumpur", "penang", "johor"],
    "South Korea": ["seoul", "busan", "incheon"],
    "Israel": ["tel aviv", "haifa", "jerusalem"],
    "South Africa": ["johannesburg", "cape town", "durban", "pretoria"],
}

_CITY_LOOKUP = {c: country for country, cities in CITY_COUNTRY.items() for c in cities}
_COUNTRY_LOWER = {c.lower(): c for c in COUNTRIES}


def country_of(location, search_region="", company=""):
    """Best-effort country for a job. Falls back to the region we searched."""
    loc = (location or "").strip()
    low = loc.lower()

    # 1. explicit country as the last comma-separated part
    parts = [p.strip() for p in loc.split(",") if p.strip()]
    if parts:
        tail = parts[-1].lower()
        if tail in _COUNTRY_LOWER:
            return _COUNTRY_LOWER[tail]
        if tail in ALIASES:
            return ALIASES[tail]

    # 2. any country name anywhere in the string
    for c in COUNTRIES:
        if re.search(rf"\b{re.escape(c.lower())}\b", low):
            return ALIASES.get(c.lower(), c if c != "Czech Republic" else "Czechia")

    # 3. city / state lookup
    for city, country in _CITY_LOOKUP.items():
        if re.search(rf"\b{re.escape(city)}\b", low):
            return country

    # 4. fall back to whatever location we searched under
    sr = (search_region or "").strip()
    if sr:
        if sr.lower() in _COUNTRY_LOWER:
            return _COUNTRY_LOWER[sr.lower()]
        if sr.lower() in _CITY_LOOKUP:
            return _CITY_LOOKUP[sr.lower()]

    return "Other / Unknown"


def safe_sheet_name(name, used):
    """Excel sheet names: <=31 chars, no []:*?/\\, and unique."""
    n = re.sub(r"[\[\]:*?/\\]", "-", name)[:31].strip() or "Other"
    base, i = n, 2
    while n.lower() in used:
        suffix = f" ({i})"
        n = base[: 31 - len(suffix)] + suffix
        i += 1
    used.add(n.lower())
    return n
