from app.validators.rules import (
    validate_country_record,
    validate_latitude,
    validate_longitude,
    validate_non_negative,
    validate_percentage,
    validate_positive,
)


def test_latitude_range():
    assert validate_latitude(30.0) == []
    assert validate_latitude(91.0) != []
    assert validate_latitude(-91.0) != []
    assert validate_latitude(None) == []


def test_longitude_range():
    assert validate_longitude(69.0) == []
    assert validate_longitude(181.0) != []


def test_percentage_range():
    assert validate_percentage(58.0, "literacy") == []
    assert validate_percentage(101.0, "literacy") != []
    assert validate_percentage(-1.0, "urban_pct") != []


def test_non_negative_and_positive():
    assert validate_non_negative(241499431, "population") == []
    assert validate_non_negative(-5, "population") != []
    assert validate_positive(881913, "area") == []
    assert validate_positive(0, "area") != []
    assert validate_positive(None, "area") == []  # unknown values are not errors


def test_country_record_validation():
    ok = {
        "latitude": 30.0, "longitude": 69.0, "area_km2": 881913,
        "population_total": 241499431, "literacy_rate": 58.0,
        "urban_pct": 38.4, "iso_alpha2": "PK", "iso_alpha3": "PAK",
    }
    assert validate_country_record(ok) == []
    bad = dict(ok, latitude=95.0, iso_alpha2="PKK")
    errors = validate_country_record(bad)
    assert any("latitude" in e for e in errors)
    assert any("iso_alpha2" in e for e in errors)
