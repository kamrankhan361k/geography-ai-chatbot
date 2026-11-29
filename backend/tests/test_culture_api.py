from app.models import Festival, Landmark, Tradition


def test_culture_overview(client, seeded_session):
    from app.models import Country
    pak = seeded_session.query(Country).filter_by(name="Pakistan").one()
    seeded_session.add_all([
        Festival(country_id=pak.id, name="Eid al-Fitr", festival_type="religious"),
        Tradition(country_id=pak.id, name="Truck art", category="symbol"),
        Landmark(country_id=pak.id, name="Mohenjo-daro", landmark_type="historical", unesco=1),
    ])
    seeded_session.commit()

    response = client.get("/api/v1/countries/Pakistan/culture")
    assert response.status_code == 200
    body = response.json()
    assert body["festivals"][0]["name"] == "Eid al-Fitr"
    assert body["traditions"][0]["name"] == "Truck art"
    assert body["landmarks"][0]["unesco"] is True


def test_unesco_filter(client, seeded_session):
    from app.models import Country
    pak = seeded_session.query(Country).filter_by(name="Pakistan").one()
    seeded_session.add_all([
        Landmark(country_id=pak.id, name="Mohenjo-daro", unesco=1),
        Landmark(country_id=pak.id, name="Badshahi Mosque", unesco=0),
    ])
    seeded_session.commit()

    response = client.get("/api/v1/countries/Pakistan/landmarks", params={"unesco_only": True})
    assert [l["name"] for l in response.json()] == ["Mohenjo-daro"]


def test_popularity_validation():
    from pydantic import ValidationError
    from app.schemas.culture import FoodOut

    FoodOut(name="Biryani", popularity=5)  # ok
    try:
        FoodOut(name="X", popularity=9)
        raised = False
    except ValidationError:
        raised = True
    assert raised, "popularity outside 1-5 must be rejected"
