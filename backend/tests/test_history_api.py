from datetime import datetime
from zoneinfo import ZoneInfo

from app.models import Festival, Food, HistoricalEvent, Independence
from app.services.history_service import years_since


def test_years_since_is_dynamic():
    current_year = datetime.now(ZoneInfo("UTC")).year
    assert years_since(1947) == current_year - 1947
    assert years_since(1923) == current_year - 1923
    assert years_since(None) is None


def test_independence_endpoint(client, seeded_session):
    from app.models import Country
    pak = seeded_session.query(Country).filter_by(name="Pakistan").one()
    seeded_session.add(Independence(
        country_id=pak.id, independence_year=1947, independence_date="1947-08-14",
        independence_from="British India / United Kingdom", national_day="Pakistan Day",
        national_day_date="23 March",
    ))
    seeded_session.commit()

    response = client.get("/api/v1/countries/Pakistan/independence")
    assert response.status_code == 200
    body = response.json()
    assert body["independence_year"] == 1947
    assert body["independence_date"] == "1947-08-14"
    current_year = datetime.now(ZoneInfo("UTC")).year
    assert body["years_since_independence"] == current_year - 1947


def test_history_timeline_ordered(client, seeded_session):
    from app.models import Country
    pak = seeded_session.query(Country).filter_by(name="Pakistan").one()
    seeded_session.add_all([
        Independence(country_id=pak.id, independence_year=1947),
        HistoricalEvent(country_id=pak.id, sort_year=-2500, year_label="c. 2500 BCE",
                        title="Indus Valley Civilization", category="cultural"),
        HistoricalEvent(country_id=pak.id, sort_year=1947, year_label="14 August 1947",
                        event_date="1947-08-14", title="Independence", category="political"),
    ])
    seeded_session.commit()

    response = client.get("/api/v1/countries/Pakistan/history")
    assert response.status_code == 200
    events = response.json()["events"]
    labels = [e["year_label"] for e in events]
    assert labels[0] == "c. 2500 BCE"  # BCE events sort first
    assert labels[-1] == "14 August 1947"


def test_food_endpoint_with_category_and_limit(client, seeded_session):
    from app.models import Country
    pak = seeded_session.query(Country).filter_by(name="Pakistan").one()
    seeded_session.add_all([
        Food(country_id=pak.id, name="Biryani", category="national dish", popularity=5),
        Food(country_id=pak.id, name="Haleem", category="traditional", popularity=3),
        Food(country_id=pak.id, name="Kheer", category="dessert", popularity=4),
    ])
    seeded_session.commit()

    response = client.get("/api/v1/countries/Pakistan/food")
    assert response.status_code == 200
    names = [f["name"] for f in response.json()]
    assert "Biryani" in names

    limited = client.get("/api/v1/countries/Pakistan/food", params={"limit": 1})
    assert len(limited.json()) == 1

    desserts = client.get("/api/v1/countries/Pakistan/food", params={"category": "dessert"})
    assert [f["name"] for f in desserts.json()] == ["Kheer"]
