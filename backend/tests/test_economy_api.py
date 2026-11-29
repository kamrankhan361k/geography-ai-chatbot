def _seed_pak_economy(seeded_session):
    from app.models import Country, Currency, Economy, TradeItem, TradePartner, Source
    pak = seeded_session.query(Country).filter_by(name="Pakistan").one()
    src = seeded_session.query(Source).first()
    seeded_session.add_all([
        Economy(
            country_id=pak.id, year=2023, gdp_usd=338.2e9, gdp_per_capita_usd=1461,
            gdp_growth_pct=-0.2, inflation_pct=29.2, source=src,
        ),
        Currency(
            country_id=pak.id, name="Pakistani Rupee", code="PKR", symbol="Rs",
            central_bank="State Bank of Pakistan", exchange_rate=278.0,
            exchange_rate_date="2024-06-01", source=src,
        ),
        TradeItem(country_id=pak.id, direction="export", name="Textiles", share_pct=55.0, year=2023),
        TradeItem(country_id=pak.id, direction="import", name="Petroleum", share_pct=25.0, year=2023),
        TradePartner(country_id=pak.id, direction="export", partner_name="United States", share_pct=18.0, year=2023),
    ])
    seeded_session.commit()


def test_economy_latest_with_year_and_source(client, seeded_session):
    _seed_pak_economy(seeded_session)
    response = client.get("/api/v1/countries/Pakistan/economy")
    assert response.status_code == 200
    body = response.json()
    assert body["year"] == 2023
    assert body["gdp_usd"] == 338.2e9
    assert body["source"]["name"] == "Test Source"


def test_currency_exchange_rate_always_dated(client, seeded_session):
    _seed_pak_economy(seeded_session)
    response = client.get("/api/v1/countries/Pakistan/currency")
    body = response.json()
    assert body["code"] == "PKR"
    assert body["exchange_rate"] == 278.0
    assert body["exchange_rate_date"] == "2024-06-01"  # rate never shown without date


def test_trade_direction_filter(client, seeded_session):
    _seed_pak_economy(seeded_session)
    exports = client.get("/api/v1/countries/Pakistan/trade", params={"direction": "export"})
    assert [i["name"] for i in exports.json()["items"]] == ["Textiles"]
    imports = client.get("/api/v1/countries/Pakistan/trade", params={"direction": "import"})
    assert [i["name"] for i in imports.json()["items"]] == ["Petroleum"]


def test_trade_invalid_direction_rejected(client, seeded_session):
    _seed_pak_economy(seeded_session)
    response = client.get("/api/v1/countries/Pakistan/trade", params={"direction": "sideways"})
    assert response.status_code == 422
