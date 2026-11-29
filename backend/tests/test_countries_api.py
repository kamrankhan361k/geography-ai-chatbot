def test_list_countries(client):
    response = client.get("/api/v1/countries")
    assert response.status_code == 200
    names = [c["name"] for c in response.json()]
    assert "Pakistan" in names and "China" in names


def test_search_countries(client):
    response = client.get("/api/v1/countries/search", params={"q": "islamabad"})
    assert response.status_code == 200
    assert response.json()[0]["name"] == "Pakistan"


def test_get_country_by_iso_code(client):
    response = client.get("/api/v1/countries/PAK")
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Pakistan"
    assert body["capital"] == "Islamabad"
    assert body["area_km2"] == 881913
    assert body["source"]["name"] == "Test Source"


def test_geography_includes_neighbors(client):
    response = client.get("/api/v1/countries/Pakistan/geography")
    assert response.status_code == 200
    body = response.json()
    neighbors = [n["name"] for n in body["neighbors"]]
    assert "China" in neighbors


def test_neighbors_endpoint(client):
    response = client.get("/api/v1/countries/PAK/neighbors")
    assert response.status_code == 200
    assert response.json()[0]["name"] == "China"


def test_population_latest_with_year(client):
    response = client.get("/api/v1/countries/Pakistan/population")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 241499431
    assert body["year"] == 2023  # statistics always carry their year
    assert body["source"]["name"] == "Test Source"


def test_unknown_country_returns_suggestions(client):
    response = client.get("/api/v1/countries/Pakistanx")
    assert response.status_code == 404
    body = response.json()
    assert body["error"] == "unknown_country"
    assert "Pakistan" in body["suggestions"]


def test_region_filter(client):
    response = client.get("/api/v1/countries", params={"region": "South Asia"})
    assert response.status_code == 200
    assert [c["name"] for c in response.json()] == ["Pakistan"]
