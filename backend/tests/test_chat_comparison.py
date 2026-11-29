def test_chat_compare_two_countries(client):
    body = client.post("/api/chat", json={
        "message": "Compare Pakistan and Switzerland.",
        "session_id": "cmp-1",
    }).json()
    assert body["intent"] == "COUNTRY_COMPARISON"
    assert "Comparison: Pakistan vs Switzerland" in body["answer"]
    assert "Area" in body["answer"]


def test_chat_superlative_followup_with_context_pair(client):
    # turn 1: comparison registers the pair in session context
    client.post("/api/chat", json={
        "message": "Compare Pakistan and Switzerland.",
        "session_id": "cmp-2",
    })
    # turn 2: "which one" resolves to the stored pair
    body = client.post("/api/chat", json={
        "message": "Which one is larger?",
        "session_id": "cmp-2",
    }).json()
    assert body["intent"] == "COUNTRY_COMPARISON"
    assert "Pakistan has the higher area" in body["answer"]


def test_chat_superlative_inline_pair(client):
    body = client.post("/api/chat", json={
        "message": "Which country is larger, Pakistan or Switzerland?",
        "session_id": "cmp-3",
    }).json()
    assert "Pakistan has the higher area" in body["answer"]


def test_chat_superlative_missing_data_honest(client):
    client.post("/api/chat", json={
        "message": "Compare Pakistan and Switzerland.",
        "session_id": "cmp-4",
    })
    body = client.post("/api/chat", json={
        "message": "Which one has a higher population?",
        "session_id": "cmp-4",
    }).json()
    assert "don't have comparable data" in body["answer"]


def test_chat_comparison_needs_two_countries(client):
    body = client.post("/api/chat", json={
        "message": "Compare them.",
        "session_id": "cmp-5",
    }).json()
    assert "Name two countries" in body["answer"]
