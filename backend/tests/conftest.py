import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401  (register metadata)
from app.database.session import Base, get_db
from app.main import app
from app.models import Border, Country, Population, Source


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine)
    session = TestingSession()
    yield session
    session.close()


@pytest.fixture()
def seeded_session(db_session):
    src = Source(name="Test Source", tier="reference dataset")
    db_session.add(src)
    pak = Country(
        name="Pakistan", iso_alpha2="PK", iso_alpha3="PAK", capital="Islamabad",
        region="South Asia", continent="Asia", latitude=30.3753, longitude=69.3451,
        area_km2=881913, landlocked=False, geo_source=src, geo_reference_year=2023,
    )
    china = Country(
        name="China", iso_alpha2="CN", iso_alpha3="CHN", capital="Beijing",
        region="East Asia", continent="Asia", latitude=35.8617, longitude=104.1954,
        area_km2=9596960, landlocked=False, geo_source=src, geo_reference_year=2023,
    )
    switzerland = Country(
        name="Switzerland", iso_alpha2="CH", iso_alpha3="CHE", capital="Bern",
        region="Western Europe", continent="Europe", latitude=46.8182, longitude=8.2275,
        area_km2=41285, landlocked=True, geo_source=src, geo_reference_year=2023,
    )
    db_session.add_all([pak, china, switzerland])
    db_session.flush()
    db_session.add_all([
        Border(country_id=pak.id, neighbor_id=china.id, border_length_km=523, note="approximate"),
        Border(country_id=china.id, neighbor_id=pak.id, border_length_km=523, note="approximate"),
        Population(
            country_id=pak.id, year=2023, total=241499431, density=274,
            life_expectancy=66.4, urban_pct=38.4, literacy_rate=58.0,
            largest_city="Karachi", source=src,
        ),
    ])
    db_session.commit()
    return db_session


@pytest.fixture()
def client(seeded_session):
    def override_get_db():
        yield seeded_session

    app.dependency_overrides[get_db] = override_get_db
    from fastapi.testclient import TestClient

    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
