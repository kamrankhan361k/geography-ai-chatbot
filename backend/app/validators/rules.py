def validate_latitude(value):
    if value is None:
        return []
    return [] if -90 <= value <= 90 else ["latitude must be between -90 and 90"]


def validate_longitude(value):
    if value is None:
        return []
    return [] if -180 <= value <= 180 else ["longitude must be between -180 and 180"]


def validate_percentage(value, name="percentage"):
    if value is None:
        return []
    return [] if 0 <= value <= 100 else [f"{name} must be between 0 and 100"]


def validate_non_negative(value, name="value"):
    if value is None:
        return []
    return [] if value >= 0 else [f"{name} must be non-negative"]


def validate_positive(value, name="value"):
    if value is None:
        return []
    return [] if value > 0 else [f"{name} must be positive"]


def validate_country_record(record):
    errors = []
    errors.extend(validate_latitude(record.get("latitude")))
    errors.extend(validate_longitude(record.get("longitude")))
    errors.extend(validate_percentage(record.get("literacy_rate"), "literacy_rate"))
    errors.extend(validate_percentage(record.get("urban_pct"), "urban_pct"))
    errors.extend(validate_positive(record.get("area_km2"), "area_km2"))
    errors.extend(validate_non_negative(record.get("population_total"), "population_total"))
    iso2 = record.get("iso_alpha2")
    iso3 = record.get("iso_alpha3")
    if iso2 is not None and (not isinstance(iso2, str) or len(iso2) != 2):
        errors.append("iso_alpha2 must contain exactly 2 characters")
    if iso3 is not None and (not isinstance(iso3, str) or len(iso3) != 3):
        errors.append("iso_alpha3 must contain exactly 3 characters")
    return errors
