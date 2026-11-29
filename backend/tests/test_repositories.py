import pytest

from app.core.exceptions import CountryNotFoundError
from app.repositories.country import CountryRepository


def test_lookup_by_name(seeded_session):
    repo = CountryRepository(seeded_session)
    assert repo.get_by_identifier("pakistan").name == "Pakistan"


def test_lookup_by_iso3(seeded_session):
    repo = CountryRepository(seeded_session)
    assert repo.get_by_identifier("chn").name == "China"


def test_lookup_by_capital(seeded_session):
    repo = CountryRepository(seeded_session)
    assert repo.get_by_identifier("Islamabad").name == "Pakistan"


def test_unknown_raises_with_suggestions(seeded_session):
    repo = CountryRepository(seeded_session)
    with pytest.raises(CountryNotFoundError) as exc_info:
        repo.get_by_identifier("Pakistanx")
    assert "Pakistan" in exc_info.value.suggestions


def test_neighbors(seeded_session):
    repo = CountryRepository(seeded_session)
    pak = repo.get_by_identifier("Pakistan")
    neighbors = repo.neighbors(pak)
    assert any(b.neighbor.name == "China" for b in neighbors)
