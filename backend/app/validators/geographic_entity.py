import re
import unicodedata
from enum import Enum


class GeographicEntityType(str, Enum):
    COUNTRY = "country"
    TERRITORY = "territory"
    CONTINENT = "continent"
    REGION = "region"
    ADMINISTRATIVE_DIVISION = "administrative_division"
    CITY = "city"
    TOWN = "town"
    VILLAGE = "village"
    MOUNTAIN = "mountain"
    MOUNTAIN_RANGE = "mountain_range"
    RIVER = "river"
    LAKE = "lake"
    OCEAN = "ocean"
    SEA = "sea"
    ISLAND = "island"
    DESERT = "desert"
    FOREST = "forest"
    VALLEY = "valley"
    PLATEAU = "plateau"
    VOLCANO = "volcano"
    PHYSICAL_FEATURE = "physical_feature"


class GeographicNameType(str, Enum):
    OFFICIAL = "official"
    LOCAL = "local"
    HISTORICAL = "historical"
    ALTERNATE = "alternate"
    ABBREVIATION = "abbreviation"
    TRANSLITERATION = "transliteration"
    ENDONYM = "endonym"
    EXONYM = "exonym"


class GeographicRelationshipType(str, Enum):
    PART_OF = "part_of"
    LOCATED_IN = "located_in"
    CONTAINS = "contains"
    FLOWS_THROUGH = "flows_through"
    CROSSES = "crosses"
    BORDERS = "borders"
    ADJACENT_TO = "adjacent_to"
    ORIGINATES_IN = "originates_in"
    EMPTIES_INTO = "empties_into"
    DRAINS_INTO = "drains_into"
    IN_CONTINENT = "in_continent"
    NEAR = "near"
    CONNECTED_TO = "connected_to"
    OTHER = "other"


def normalize_geographic_name(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def normalize_language_code(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip()
    if not re.fullmatch(r"[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*", normalized):
        raise ValueError("language_code must be a valid BCP-47-style language tag")
    return normalized.lower()


def normalize_authority(value: str) -> str:
    return value.strip().casefold().replace("-", "_").replace(".", "_")


def validate_external_identifier(authority: str, identifier: str) -> str:
    value = identifier.strip()
    normalized_authority = normalize_authority(authority)
    if not value:
        raise ValueError("identifier must not be empty")

    patterns = {
        "geonames": r"[1-9]\d*",
        "geonames_org": r"[1-9]\d*",
        "wikidata": r"Q[1-9]\d*",
        "iso_3166_1_alpha2": r"[A-Z]{2}",
        "iso_3166_1_alpha3": r"[A-Z]{3}",
        "iso_3166_1_numeric": r"\d{3}",
    }
    pattern = patterns.get(normalized_authority)
    if pattern is not None and not re.fullmatch(pattern, value, flags=re.IGNORECASE):
        raise ValueError(f"identifier is not valid for authority '{authority}'")

    if normalized_authority.startswith("iso_3166_1_"):
        value = value.upper()
    elif normalized_authority in {"wikidata"}:
        value = value.upper()
    return value
