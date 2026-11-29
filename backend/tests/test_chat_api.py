def _chat(client, message, session="s1"):
    response = client.post("/api/chat", json={"message": message, "session_id": session})
    assert response.status_code == 200
    return response.json()


def test_chat_population_with_year_and_source(client):
    body = _chat(client, "What is the population of Pakistan?")
    assert body["intent"] == "POPULATION"
    assert body["country"] == "Pakistan"
    assert "241,499,431" in body["answer"]
    assert body["data_year"] == 2023
    assert body["sources"] and body["sources"][0]["name"] == "Test Source"


def test_chat_capital(client):
    body = _chat(client, "What is the capital of Pakistan?")
    assert body["answer"] == "The capital of Pakistan is Islamabad."


def test_chat_area(client):
    body = _chat(client, "What is the area of Pakistan?")
    assert "881,913" in body["answer"]
    assert body["data_year"] == 2023


def test_chat_borders(client):
    body = _chat(client, "What countries border Pakistan?")
    assert "China" in body["answer"]
    assert body["country"] == "Pakistan"


def test_chat_geo_relationship_landlocked(client):
    body = _chat(client, "Which countries are landlocked?")
    assert "Switzerland" in body["answer"]


def test_chat_geo_relationship_borders_of(client):
    body = _chat(client, "Which countries border China?")
    assert "Pakistan" in body["answer"]
    assert body["country"] == "China"


def test_chat_region_query(client):
    body = _chat(client, "Which countries are in South Asia?")
    assert "Pakistan" in body["answer"]


def test_chat_unknown_country_with_suggestions(client):
    body = _chat(client, "What is the capital of Pakstan?")
    assert "couldn't identify" in body["answer"]
    assert "Pakistan" in body["suggestions"]


def test_chat_current_events_asks_which_country(client):
    body = _chat(client, "What has happened recently?")
    assert body["intent"] == "CURRENT_EVENTS"
    assert "Which country" in body["answer"]


def test_chat_comparison_in_message(client):
    body = _chat(client, "Compare Pakistan and Switzerland.")
    assert body["intent"] == "COUNTRY_COMPARISON"
    assert "Comparison:" in body["answer"]


def test_conversational_context(client):
    # turn 1 establishes the country
    body = _chat(client, "Tell me about Pakistan.", session="ctx-test")
    assert body["country"] == "Pakistan"
    # turn 2 uses "its" with no country named
    body = _chat(client, "What is its population?", session="ctx-test")
    assert body["country"] == "Pakistan"
    assert "241,499,431" in body["answer"]
    # turn 3 continues context
    body = _chat(client, "What about its area?", session="ctx-test")
    assert body["country"] == "Pakistan"
    assert "881,913" in body["answer"]


def test_chat_empty_message_rejected(client):
    response = client.post("/api/chat", json={"message": ""})
    assert response.status_code == 422


def test_chat_overview(client):
    body = _chat(client, "Tell me about Pakistan.")
    assert body["intent"] == "COUNTRY_OVERVIEW"
    assert "Islamabad" in body["answer"]
    assert "241,499,431" in body["answer"]


def test_chat_no_hallucinated_numbers(client):
    # Switzerland has no population seeded in this fixture -> must say so, never invent
    body = _chat(client, "What is the population of Switzerland?")
    assert "not currently available" in body["answer"]
