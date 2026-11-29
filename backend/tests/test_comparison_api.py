def test_compare_endpoint(client):
    response = client.post("/api/compare", json={"country_a": "Pakistan", "country_b": "Switzerland"})
    assert response.status_code == 200
    body = response.json()
    assert body["country_a"] == "Pakistan"
    assert body["country_b"] == "Switzerland"
    area = next(r for r in body["rows"] if r["field"] == "Area")
    assert area["value_a"] == "881,913"
    assert area["value_b"] == "41,285"
    assert area["winner"] == "A"               # Pakistan is larger


def test_compare_missing_data_marked_not_invented(client):
    body = client.post("/api/compare", json={"country_a": "Pakistan", "country_b": "Switzerland"}).json()
    pop = next(r for r in body["rows"] if r["field"] == "Population")
    assert pop["value_a"] is not None          # Pakistan seeded
    assert pop["value_b"] is None              # Switzerland population not seeded -> n/a
    assert pop["winner"] is None               # never a winner without data


def test_compare_lookup_by_iso_code(client):
    body = client.post("/api/compare", json={"country_a": "PAK", "country_b": "CHE"}).json()
    assert body["country_a"] == "Pakistan"
    assert body["country_b"] == "Switzerland"


def test_compare_unknown_country_404_with_suggestions(client):
    response = client.post("/api/compare", json={"country_a": "Pakstan", "country_b": "China"})
    assert response.status_code == 404
    assert "suggestions" in response.json()["detail"]
