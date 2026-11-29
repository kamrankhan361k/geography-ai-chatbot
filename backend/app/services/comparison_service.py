"""Country comparison engine (assignment section 21).

Compares two countries across area, population, economy, demographics,
geography and infrastructure. Only facts present in the database are shown -
missing data is marked, never invented. Output is structured for table
rendering.
"""

from sqlalchemy.orm import Session

from app.core.exceptions import CountryNotFoundError
from app.repositories.country import CountryRepository
from app.schemas.comparison import ComparisonOut, ComparisonRow
from app.services.country_service import CountryService
from app.services.economy_service import EconomyService
from app.services.history_service import HistoryService
from app.services.infrastructure_service import InfrastructureService
from app.services.population_service import PopulationService


def _bundle(db: Session, identifier: str) -> dict:
    try:
        detail = CountryService(db).detail(identifier)
    except CountryNotFoundError:
        raise
    bundle: dict = {"_name": detail.name}

    bundle["area"] = (detail.area_km2, detail.geo_reference_year)
    bundle["coastline"] = (detail.coastline_km, detail.geo_reference_year)
    bundle["highest_elevation"] = (detail.highest_elevation_m, detail.geo_reference_year)
    bundle["landlocked"] = (detail.landlocked, None)

    pop = PopulationService(db).latest(detail.name)
    if pop.year:
        bundle["population"] = (pop.total, pop.year)
        bundle["density"] = (pop.density, pop.year)
        bundle["literacy"] = (pop.literacy_rate, pop.year)
        bundle["life_expectancy"] = (pop.life_expectancy, pop.year)
        bundle["urban_pct"] = (pop.urban_pct, pop.year)

    econ = EconomyService(db).economy(detail.name)
    if econ.year:
        bundle["gdp"] = (econ.gdp_usd, econ.year)
        bundle["gdp_per_capita"] = (econ.gdp_per_capita_usd, econ.year)
        bundle["gdp_growth"] = (econ.gdp_growth_pct, econ.year)

    cur = EconomyService(db).currency(detail.name)
    if cur.code:
        bundle["currency"] = (cur.code, None)

    indep = HistoryService(db).independence(detail.name)
    if indep.independence_year:
        bundle["independence_year"] = (indep.independence_year, None)

    net = InfrastructureService(db).internet(detail.name)
    if net.year:
        bundle["internet_penetration"] = (net.internet_penetration_pct, net.year)

    infra = InfrastructureService(db).infrastructure(detail.name)
    if infra.railways and infra.railways.total_length_km is not None:
        bundle["railway_length"] = (infra.railways.total_length_km, infra.railways.reference_year)

    trade = EconomyService(db).trade(detail.name, "export")
    if trade.items:
        bundle["main_exports"] = (", ".join(i.name for i in trade.items[:3]), None)

    return bundle


# (field key, label, unit, formatter)
def _fmt_plain(v):
    if v is None:
        return None
    if isinstance(v, float) and v == int(v) and abs(v) < 1e7:
        return f"{v:,.0f}"
    if isinstance(v, (int, float)):
        return f"{v:,.0f}"
    return str(v)


FIELDS = [
    ("area", "Area", "km²", _fmt_plain),
    ("population", "Population", "people", _fmt_plain),
    ("density", "Population density", "people/km²", _fmt_plain),
    ("gdp", "GDP (nominal)", "USD", _fmt_plain),
    ("gdp_per_capita", "GDP per capita", "USD", _fmt_plain),
    ("gdp_growth", "GDP growth", "%", lambda v: f"{v:+.1f}" if v is not None else None),
    ("literacy", "Literacy rate", "%", _fmt_plain),
    ("life_expectancy", "Life expectancy", "years", lambda v: f"{v:.1f}" if v is not None else None),
    ("urban_pct", "Urban population", "%", _fmt_plain),
    ("internet_penetration", "Internet penetration", "%", _fmt_plain),
    ("coastline", "Coastline", "km", _fmt_plain),
    ("highest_elevation", "Highest elevation", "m", _fmt_plain),
    ("railway_length", "Railway length", "km", _fmt_plain),
    ("independence_year", "Independence/founding year", None, _fmt_plain),
    ("currency", "Currency", None, _fmt_plain),
    ("main_exports", "Major exports", None, _fmt_plain),
]


class ComparisonService:
    def __init__(self, db: Session):
        self.db = db

    def compare(self, country_a: str, country_b: str) -> ComparisonOut:
        repo = CountryRepository(self.db)
        # validate identifiers up front (raises CountryNotFoundError with suggestions)
        repo.get_by_identifier(country_a)
        repo.get_by_identifier(country_b)

        a = _bundle(self.db, country_a)
        b = _bundle(self.db, country_b)
        name_a, name_b = a["_name"], b["_name"]

        rows: list[ComparisonRow] = []
        for key, label, unit, fmt in FIELDS:
            va, ya = a.get(key, (None, None))
            vb, yb = b.get(key, (None, None))
            row = ComparisonRow(
                field=label,
                value_a=fmt(va) if va is not None else None,
                value_b=fmt(vb) if vb is not None else None,
                unit=unit,
                year_a=ya,
                year_b=yb,
            )
            if va is not None and vb is not None and key not in ("currency", "main_exports"):
                if isinstance(va, bool) or isinstance(vb, bool):
                    row.winner = None
                elif va == vb:
                    row.winner = "tie"
                else:
                    row.winner = "A" if va > vb else "B"
            rows.append(row)
        return ComparisonOut(country_a=name_a, country_b=name_b, rows=rows)
