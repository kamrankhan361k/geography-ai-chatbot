def _seed_pak_people(seeded_session):
    from app.models import Country, Person
    pak = seeded_session.query(Country).filter_by(name="Pakistan").one()
    seeded_session.add_all([
        Person(country_id=pak.id, name="Mahira Khan", category="actors",
               profession="Actress", birth_date="1984-12-21"),
        Person(country_id=pak.id, name="Nusrat Fateh Ali Khan", category="musicians",
               profession="Qawwali singer"),
        Person(country_id=pak.id, name="Wasim Akram", category="cricketers",
               profession="Cricketer"),
    ])
    seeded_session.commit()


def test_people_by_category(client, seeded_session):
    _seed_pak_people(seeded_session)
    response = client.get("/api/v1/countries/Pakistan/people", params={"category": "actors"})
    assert response.status_code == 200
    names = [p["name"] for p in response.json()]
    assert names == ["Mahira Khan"]


def test_people_category_alias(client, seeded_session):
    _seed_pak_people(seeded_session)
    response = client.get("/api/v1/countries/Pakistan/people", params={"category": "singer"})
    assert [p["name"] for p in response.json()] == ["Nusrat Fateh Ali Khan"]


def test_actors_convenience_endpoint(client, seeded_session):
    _seed_pak_people(seeded_session)
    response = client.get("/api/v1/countries/Pakistan/actors")
    assert [p["name"] for p in response.json()] == ["Mahira Khan"]


def test_people_limit(client, seeded_session):
    _seed_pak_people(seeded_session)
    response = client.get("/api/v1/countries/Pakistan/people", params={"limit": 2})
    assert len(response.json()) == 2
