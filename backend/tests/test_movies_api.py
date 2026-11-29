def _seed_pak_movies(seeded_session):
    from app.models import Country, FilmIndustry, Movie, TvShow
    pak = seeded_session.query(Country).filter_by(name="Pakistan").one()
    seeded_session.add_all([
        Movie(country_id=pak.id, title="Bol", release_year=2011, genre="Drama",
              director="Shoaib Mansoor", awards=["Lux Style Award for Best Film"]),
        Movie(country_id=pak.id, title="Joyland", release_year=2022, genre="Drama",
              director="Saim Sadiq", awards=["Un Certain Regard Jury Prize, Cannes 2022"]),
        TvShow(country_id=pak.id, title="Humsafar", years="2011-2012", genre="Romance drama"),
        FilmIndustry(country_id=pak.id, name="Lollywood", hub_city="Lahore"),
    ])
    seeded_session.commit()


def test_movies_chronological(client, seeded_session):
    _seed_pak_movies(seeded_session)
    response = client.get("/api/v1/countries/Pakistan/movies")
    assert response.status_code == 200
    years = [m["release_year"] for m in response.json()]
    assert years == sorted(years)
    assert any(m["title"] == "Joyland" for m in response.json())


def test_tv_shows(client, seeded_session):
    _seed_pak_movies(seeded_session)
    response = client.get("/api/v1/countries/Pakistan/tv-shows")
    assert response.json()[0]["title"] == "Humsafar"


def test_film_industry(client, seeded_session):
    _seed_pak_movies(seeded_session)
    response = client.get("/api/v1/countries/Pakistan/film-industry")
    body = response.json()
    assert body["name"] == "Lollywood"
    assert body["hub_city"] == "Lahore"


def test_movie_awards_included(client, seeded_session):
    _seed_pak_movies(seeded_session)
    response = client.get("/api/v1/countries/Pakistan/movies")
    joyland = next(m for m in response.json() if m["title"] == "Joyland")
    assert "Cannes" in joyland["awards"][0]
