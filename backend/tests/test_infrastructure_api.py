def _seed_pak_infra(seeded_session):
    from app.models import (
        Airport, Country, InternetStat, Port, Railway, Road, University,
    )
    pak = seeded_session.query(Country).filter_by(name="Pakistan").one()
    seeded_session.add_all([
        Airport(country_id=pak.id, name="Jinnah International Airport", iata="KHI",
                city="Karachi", is_international=1),
        Airport(country_id=pak.id, name="Skardu Airport", iata="KDU",
                city="Skardu", is_international=0),
        Railway(country_id=pak.id, total_length_km=7791, high_speed_km=0, reference_year=2023),
        Road(country_id=pak.id, total_length_km=264401, expressways_km=280, reference_year=2022),
        Port(country_id=pak.id, name="Port of Karachi", city="Karachi", port_type="seaport"),
        University(country_id=pak.id, name="Quaid-i-Azam University", city="Islamabad",
                   public_private="public", founded=1967, is_major=1),
        University(country_id=pak.id, name="LUMS", city="Lahore",
                   public_private="private", founded=1984, is_major=1),
        InternetStat(country_id=pak.id, year=2023, internet_penetration_pct=36.7,
                     internet_users=87.0e6),
    ])
    seeded_session.commit()


def test_infrastructure_overview(client, seeded_session):
    _seed_pak_infra(seeded_session)
    response = client.get("/api/v1/countries/Pakistan/infrastructure")
    assert response.status_code == 200
    body = response.json()
    assert body["railways"]["total_length_km"] == 7791
    assert body["roads"]["expressways_km"] == 280
    assert any(p["name"] == "Port of Karachi" for p in body["ports"])
    assert len(body["airports"]) == 2


def test_airports_international_filter(client, seeded_session):
    _seed_pak_infra(seeded_session)
    response = client.get("/api/v1/countries/Pakistan/airports", params={"international_only": True})
    names = [a["name"] for a in response.json()]
    assert names == ["Jinnah International Airport"]


def test_university_filters(client, seeded_session):
    _seed_pak_infra(seeded_session)
    public = client.get("/api/v1/countries/Pakistan/universities", params={"public_only": True})
    assert [u["name"] for u in public.json()] == ["Quaid-i-Azam University"]
    private = client.get("/api/v1/countries/Pakistan/universities", params={"major_only": True})
    assert len(private.json()) == 2


def test_internet_stats_with_year(client, seeded_session):
    _seed_pak_infra(seeded_session)
    response = client.get("/api/v1/countries/Pakistan/internet")
    body = response.json()
    assert body["year"] == 2023
    assert body["internet_penetration_pct"] == 36.7


def test_missing_data_message(client):
    response = client.get("/api/v1/countries/China/internet")
    body = response.json()
    assert "not currently available" in body["note"]
