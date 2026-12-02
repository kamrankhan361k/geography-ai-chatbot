"""Intent taxonomy (assignment section 23)."""

from enum import StrEnum


class Intent(StrEnum):
    COUNTRY_OVERVIEW = "COUNTRY_OVERVIEW"
    POPULATION = "POPULATION"
    GEOGRAPHY = "GEOGRAPHY"
    BORDERS = "BORDERS"
    AREA = "AREA"
    CAPITAL = "CAPITAL"
    CLIMATE = "CLIMATE"
    HISTORY = "HISTORY"
    INDEPENDENCE = "INDEPENDENCE"
    ECONOMY = "ECONOMY"
    GDP = "GDP"
    CURRENCY = "CURRENCY"
    EXPORTS = "EXPORTS"
    IMPORTS = "IMPORTS"
    FOOD = "FOOD"
    CULTURE = "CULTURE"
    FAMOUS_PEOPLE = "FAMOUS_PEOPLE"
    ACTORS = "ACTORS"
    MOVIES = "MOVIES"
    SPORTS = "SPORTS"
    UNIVERSITIES = "UNIVERSITIES"
    AIRPORTS = "AIRPORTS"
    RAILWAYS = "RAILWAYS"
    INTERNET = "INTERNET"
    CURRENT_EVENTS = "CURRENT_EVENTS"
    COUNTRY_COMPARISON = "COUNTRY_COMPARISON"
    GEOGRAPHIC_RELATIONSHIP = "GEOGRAPHIC_RELATIONSHIP"
    UNKNOWN = "UNKNOWN"


# Ordered by priority - first match wins.
INTENT_PATTERNS: list[tuple[Intent, str]] = [
    (Intent.CURRENT_EVENTS, r"recent|latest|news|developments|what has .* done|happening now|today"),
    (Intent.COUNTRY_COMPARISON, r"compare|which (country|one)\b|vs\b|versus|larger|bigger|smaller|more populous|most populous|longer coastline|higher literacy|highest gdp"),
    (Intent.CAPITAL, r"capital"),
    (Intent.GEOGRAPHIC_RELATIONSHIP, r"landlocked|equator|which countries|list (the )?countries"),
    (Intent.BORDERS, r"border|neighbou?r"),
    (Intent.INDEPENDENCE, r"how many years|years since|how long.*independent"),
    (Intent.POPULATION, r"population|how many people|inhabitants"),
    (Intent.AREA, r"\barea\b|how big|size of"),
    (Intent.GDP, r"\bgdp\b|gross domestic product"),
    (Intent.ECONOMY, r"economy|economic"),
    (Intent.CURRENCY, r"currency|money|exchange rate"),
    (Intent.EXPORTS, r"export"),
    (Intent.IMPORTS, r"import"),
    (Intent.CLIMATE, r"climate|temperature|rainfall|weather|snow|monsoon"),
    (Intent.HISTORY, r"history|independent|independence|founded|became (a )?(country|republic|nation)"),
    (Intent.FOOD, r"food|dish|cuisine|eat"),
    (Intent.CULTURE, r"culture|cultural|tradition|festival|heritage"),
    (Intent.ACTORS, r"actor|actress"),
    (Intent.MOVIES, r"movie|film|cinema|tv show|series"),
    (Intent.UNIVERSITIES, r"universit|college|education|school"),
    (Intent.AIRPORTS, r"airport"),
    (Intent.RAILWAYS, r"railway|train|metro"),
    (Intent.INTERNET, r"internet|broadband|mobile penetration|wifi"),
    (Intent.SPORTS, r"sport|cricket|football|team"),
    (Intent.FAMOUS_PEOPLE, r"famous|celebrit|well-known|who (are|is)|notable people"),
    (Intent.GEOGRAPHY, r"geography|mountain|river|lake|province|state|region|coastline|elevation|highest|lowest|sea|desert"),
    (Intent.COUNTRY_OVERVIEW, r"tell me about|overview|profile|about"),
]

FOLLOW_UP_RE = r"\b(its|it|this country|that country|there|the country|what about|and)\b"
