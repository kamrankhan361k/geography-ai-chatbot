from app.models import Country, CurrentEvent


def _seed_events(seeded_session):
    pak = seeded_session.query(Country).filter_by(name="Pakistan").one()
    china = seeded_session.query(Country).filter_by(name="China").one()
    seeded_session.add_all([
        CurrentEvent(
            country_id=pak.id, title="General elections held", event_date="2024-02-08",
            published_date="2024-02-08", category="elections",
            description="National and provincial assembly elections held.",
            source_name="Reuters", source_url="https://www.reuters.com/",
            retrieved_date="2026-10-26",
        ),
        CurrentEvent(
            country_id=pak.id, title="New IMF program approved", event_date="2024-07-12",
            published_date="2024-07-12", category="economy",
            source_name="IMF", source_url="https://www.imf.org/",
            retrieved_date="2026-10-26",
        ),
        CurrentEvent(
            country_id=china.id, title="Chang'e-6 far-side sample return", event_date="2024-06-25",
            published_date="2024-06-25", category="science",
            source_name="Xinhua", retrieved_date="2026-10-26",
        ),
    ])
    seeded_session.commit()


def test_current_events_endpoint_sorted_by_date(client, seeded_session):
    _seed_events(seeded_session)
    response = client.get("/api/v1/countries/Pakistan/current-events")
    assert response.status_code == 200
    events = response.json()
    assert [e["event_date"] for e in events] == ["2024-07-12", "2024-02-08"]  # newest first
    assert all(e["source_name"] for e in events)
    assert all(e["retrieved_date"] for e in events)


def test_current_events_category_filter(client, seeded_session):
    _seed_events(seeded_session)
    response = client.get(
        "/api/v1/countries/Pakistan/current-events", params={"category": "economy"}
    )
    assert [e["title"] for e in response.json()] == ["New IMF program approved"]


def test_current_events_invalid_category_rejected(client, seeded_session):
    _seed_events(seeded_session)
    response = client.get(
        "/api/v1/countries/Pakistan/current-events", params={"category": "gossip"}
    )
    assert response.status_code == 422


def test_chat_recent_events_with_dates_and_sources(client, seeded_session):
    _seed_events(seeded_session)
    body = _chat = client.post("/api/chat", json={
        "message": "What has Pakistan done recently?",
        "session_id": "ce-1",
    }).json()
    assert body["intent"] == "CURRENT_EVENTS"
    assert "2024-07-12" in body["answer"]     # dates shown
    assert "IMF" in body["answer"]            # sources shown
    assert body["sources"]


def test_chat_recent_events_none_available(client):
    body = client.post("/api/chat", json={
        "message": "What has Switzerland done recently?",
        "session_id": "ce-2",
    }).json()
    assert "no dated current events" in body["answer"]  # honest, never invented
