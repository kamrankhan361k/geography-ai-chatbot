"""Chat orchestration: analyze -> plan -> structured retrieval -> generate.

Architecture follows assignment sections 3, 25 and 45:
structured answers come from the DATABASE (never from the LLM), the LLM layer
only renders already-validated facts.
"""

from dataclasses import dataclass, field

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.intents import Intent
from app.ai.llm.mock import MockLLMProvider
from app.ai.query_analyzer import Analysis, QueryAnalyzer
from app.core.exceptions import CountryNotFoundError
from app.models import Country
from app.repositories.country import CountryRepository
from app.services.climate_service import ClimateService
from app.services.country_service import CountryService
from app.services.culture_service import CultureService
from app.services.economy_service import EconomyService
from app.services.history_service import HistoryService
from app.services.infrastructure_service import InfrastructureService
from app.services.movie_service import MovieService
from app.services.people_service import PeopleService
from app.services.comparison_service import ComparisonService
from app.services.current_events_service import CurrentEventsService
from app.services.population_service import PopulationService
from app.rag.pipeline import RAGPipeline


@dataclass
class ChatResult:
    answer: str
    country: str | None = None
    intent: str = Intent.UNKNOWN
    sources: list[dict] = field(default_factory=list)
    data_year: int | None = None
    suggestions: list[str] = field(default_factory=list)
    countries: list | None = None  # all countries involved (e.g. comparisons)


def _fmt_int(n: float | None) -> str:
    return f"{n:,.0f}" if n is not None else "n/a"


def _fmt_usd(n: float | None) -> str:
    if n is None:
        return "n/a"
    if abs(n) >= 1e12:
        return f"${n / 1e12:.2f} trillion"
    if abs(n) >= 1e9:
        return f"${n / 1e9:.1f} billion"
    if abs(n) >= 1e6:
        return f"${n / 1e6:.1f} million"
    return f"${n:,.0f}"


def _src(source, year: int | None = None) -> dict | None:
    if source is None:
        return None
    out = {"name": source.name}
    if getattr(source, "url", None):
        out["url"] = source.url
    if year:
        out["year"] = year
    return out


class ChatService:
    def __init__(self, db: Session):
        self.db = db
        self.llm = MockLLMProvider()
        self._analyzer: QueryAnalyzer | None = None

    # ---------- pipeline ----------
    def _get_analyzer(self) -> QueryAnalyzer:
        if self._analyzer is None:
            self._analyzer = QueryAnalyzer(CountryRepository(self.db).all_names())
        return self._analyzer

    def handle(self, message: str, context_country: str | None = None,
               context_pair: tuple | None = None) -> ChatResult:
        analyzer = self._get_analyzer()
        analysis = analyzer.analyze(message, context_country)

        if analysis.intent == Intent.CURRENT_EVENTS:
            if analysis.country is None:
                return ChatResult(
                    answer="Which country do you want recent events for?",
                    intent=Intent.CURRENT_EVENTS,
                )
            return self._current_events(analysis)
        if analysis.intent == Intent.COUNTRY_COMPARISON:
            return self._comparison(analysis, context_pair)
        if analysis.intent == Intent.GEOGRAPHIC_RELATIONSHIP and analysis.relation_type:
            return self._answer_relation(analysis)
        if analysis.intent == Intent.UNKNOWN:
            rag_result = self._try_rag(analysis)
            if rag_result is not None:
                return rag_result
        if analysis.country is None:
            return ChatResult(
                answer=("I couldn't identify a country in your question. "
                        "Try naming one of the countries in my knowledge base, e.g. "
                        "'What is the population of Pakistan?'"),
                intent=str(analysis.intent),
                suggestions=CountryRepository(self.db).all_names(),
            )
        try:
            return self._route(analysis)
        except CountryNotFoundError as exc:
            return ChatResult(
                answer=(f"I couldn't identify '{exc.identifier}' as a recognized country. "
                        f"Did you mean: {', '.join(exc.suggestions)}?" if exc.suggestions else
                        f"I couldn't identify '{exc.identifier}' as a recognized country."),
                intent=str(analysis.intent),
                suggestions=exc.suggestions,
            )

    # ---------- intent handlers (structured retrieval + rendering) ----------
    def _route(self, a: Analysis) -> ChatResult:
        handlers = {
            Intent.COUNTRY_OVERVIEW: self._overview,
            Intent.POPULATION: self._population,
            Intent.CAPITAL: self._capital,
            Intent.AREA: self._area,
            Intent.BORDERS: self._borders,
            Intent.GEOGRAPHY: self._geography,
            Intent.CLIMATE: self._climate,
            Intent.HISTORY: self._history,
            Intent.INDEPENDENCE: self._independence,
            Intent.ECONOMY: self._economy,
            Intent.GDP: self._economy,
            Intent.CURRENCY: self._currency,
            Intent.EXPORTS: lambda a: self._trade(a, "export"),
            Intent.IMPORTS: lambda a: self._trade(a, "import"),
            Intent.FOOD: self._food,
            Intent.CULTURE: self._culture,
            Intent.FAMOUS_PEOPLE: self._people,
            Intent.ACTORS: lambda a: self._people(a, "actors"),
            Intent.SPORTS: lambda a: self._people(a, "athletes"),
            Intent.MOVIES: self._movies,
            Intent.UNIVERSITIES: self._universities,
            Intent.AIRPORTS: self._airports,
            Intent.RAILWAYS: self._railways,
            Intent.INTERNET: self._internet,
        }
        handler = handlers.get(a.intent)
        if handler is None:
            rag_result = self._try_rag(a)
            if rag_result is not None:
                return rag_result
            return ChatResult(
                answer="I don't have a reliable source for that specific question yet.",
                country=a.country,
                intent=str(a.intent),
            )
        return handler(a)

    def _comparison(self, a: Analysis, context_pair: tuple | None) -> ChatResult:
        """Comparison engine (assignment section 21)."""
        pair = None
        if a.comparison_countries and len(a.comparison_countries) == 2:
            pair = tuple(a.comparison_countries)
        elif a.comparison_field and context_pair:
            pair = context_pair

        if pair is None:
            return ChatResult(
                answer=("Name two countries to compare, e.g. 'Compare Pakistan and Turkey.' "
                        "You can then ask 'Which one is larger?'"),
                intent=Intent.COUNTRY_COMPARISON,
            )
        involved = list(pair)
        try:
            result = ComparisonService(self.db).compare(pair[0], pair[1])
        except CountryNotFoundError as exc:
            return ChatResult(
                answer=(f"I couldn't identify '{exc.identifier}' as a recognized country. "
                        f"Did you mean: {', '.join(exc.suggestions)}?"),
                intent=Intent.COUNTRY_COMPARISON,
                suggestions=exc.suggestions,
            )

        # superlative follow-up: answer only the asked field
        if a.comparison_field:
            KEY_TO_LABEL = {
                "area": "Area", "population": "Population", "density": "Population density",
                "gdp": "GDP (nominal)", "gdp_per_capita": "GDP per capita",
                "gdp_growth": "GDP growth", "literacy": "Literacy rate",
                "life_expectancy": "Life expectancy", "urban_pct": "Urban population",
                "internet_penetration": "Internet penetration", "coastline": "Coastline",
                "highest_elevation": "Highest elevation", "railway_length": "Railway length",
                "independence_year": "Independence/founding year", "currency": "Currency",
                "main_exports": "Major exports",
            }
            label = KEY_TO_LABEL.get(a.comparison_field)
            row = next((r for r in result.rows if r.field == label), None) if label else None
            if row and row.value_a is not None and row.value_b is not None and row.winner in ("A", "B"):
                winner_name = result.country_a if row.winner == "A" else result.country_b
                loser = result.country_b if row.winner == "A" else result.country_a
                return ChatResult(
                    answer=(f"{winner_name} has the higher {row.field.lower()}: "
                            f"{row.value_a} vs {row.value_b} {row.unit or ''} "
                            f"({result.country_a} vs {result.country_b})."),
                    intent=Intent.COUNTRY_COMPARISON,
                    countries=involved,
                )
            if row:
                return ChatResult(
                    answer=(f"I don't have comparable data for {row.field.lower()} "
                            f"between {result.country_a} and {result.country_b}."),
                    intent=Intent.COUNTRY_COMPARISON,
                    countries=involved,
                )

        lines = [f"Comparison: {result.country_a} vs {result.country_b}",
                 f"{'Field':<28} {result.country_a:<24} {result.country_b}"]
        for r in result.rows:
            va = r.value_a or "n/a"
            vb = r.value_b or "n/a"
            if r.year_a:
                va += f" [{r.year_a}]"
            if r.year_b:
                vb += f" [{r.year_b}]"
            mark = ""
            if r.winner == "A":
                mark = f"  -> {result.country_a}"
            elif r.winner == "B":
                mark = f"  -> {result.country_b}"
            lines.append(f"{r.field:<28} {va:<24} {vb}{mark}")
        return ChatResult(
            answer="\n".join(lines),
            intent=Intent.COUNTRY_COMPARISON,
            countries=involved,
        )

    def _current_events(self, a: Analysis) -> ChatResult:
        """Recent actions with dates and sources (assignment section 19)."""
        events = CurrentEventsService(self.db).latest(a.country or "", limit=6)
        if not events:
            return ChatResult(
                answer=(f"I have no dated current events for {a.country} in the knowledge base. "
                        "Event collection runs through the current-events pipeline."),
                country=a.country,
                intent=str(a.intent),
            )
        lines = [f"Recent events for {a.country} (with dates and sources):"]
        sources = []
        for e in events:
            date = e.event_date or e.published_date or "date unknown"
            lines.append(f"- [{date}] {e.title} — {e.source_name}")
            if e.description:
                lines.append(f"  {e.description}")
            src = {"name": e.source_name}
            if e.source_url:
                src["url"] = e.source_url
            if e.event_date:
                src["date"] = e.event_date
            if src not in sources:
                sources.append(src)
        return ChatResult(
            answer="\n".join(lines),
            country=a.country,
            intent=str(a.intent),
            sources=sources,
        )

    def _try_rag(self, a: Analysis) -> "ChatResult | None":
        """RAG fallback for descriptive questions (assignment section 25).
        Returns None when the knowledge base has nothing relevant."""
        result = RAGPipeline(self.db).query(a.raw_message)
        if not result.chunks_used:
            return None
        return ChatResult(
            answer=result.answer,
            country=a.country,
            intent="RAG",
            sources=result.sources,
        )

    def _population(self, a: Analysis) -> ChatResult:
        p = PopulationService(self.db).latest(a.country or "")
        if p.year == 0:
            return ChatResult(answer=p.note or "No data.", country=a.country, intent=str(a.intent))
        parts = [f"{p.country}'s population is {_fmt_int(p.total)} ({p.year})."]
        extra = []
        if p.density is not None:
            extra.append(f"density {p.density:,.0f} people/km²")
        if p.life_expectancy is not None:
            extra.append(f"life expectancy {p.life_expectancy:.1f} years")
        if p.literacy_rate is not None:
            extra.append(f"literacy rate {p.literacy_rate:.1f}%")
        if extra:
            parts.append("Other " + str(p.year) + " figures: " + "; ".join(extra) + ".")
        src = _src(p.source, p.year)
        return ChatResult(
            answer=self.llm.generate(" ".join(parts)),
            country=p.country,
            intent=str(a.intent),
            sources=[src] if src else [],
            data_year=p.year,
        )

    def _capital(self, a: Analysis) -> ChatResult:
        d = CountryService(self.db).detail(a.country or "")
        return ChatResult(
            answer=f"The capital of {d.name} is {d.capital}.",
            country=d.name, intent=str(a.intent),
        )

    def _area(self, a: Analysis) -> ChatResult:
        g = CountryService(self.db).geography(a.country or "")
        src = _src(g.source, g.geo_reference_year)
        return ChatResult(
            answer=(f"{g.country} covers {g.area_km2:,.0f} km²"
                    + (f" (land {g.land_area_km2:,.0f} km²)" if g.land_area_km2 else "")
                    + f" [{g.geo_reference_year}]."),
            country=g.country, intent=str(a.intent),
            sources=[src] if src else [],
            data_year=g.geo_reference_year,
        )

    def _borders(self, a: Analysis) -> ChatResult:
        g = CountryService(self.db).geography(a.country or "")
        if not g.neighbors:
            return ChatResult(
                answer=f"{g.country} shares no land borders (island or no recorded neighbors in the knowledge base).",
                country=g.country, intent=str(a.intent),
            )
        names = [n.name for n in g.neighbors]
        answer = f"{g.country} borders {len(names)} countr{'y' if len(names)==1 else 'ies'}: {', '.join(names)}."
        lengths = [n for n in g.neighbors if n.border_length_km]
        if lengths:
            longest = max(lengths, key=lambda n: n.border_length_km or 0)
            answer += f" The longest border is with {longest.name} (~{longest.border_length_km:,.0f} km)."
        return ChatResult(answer=answer, country=g.country, intent=str(a.intent))

    def _geography(self, a: Analysis) -> ChatResult:
        g = CountryService(self.db).geography(a.country or "")
        lines = [f"Geography of {g.country} [{g.geo_reference_year}]:"]
        lines.append(f"- Area: {g.area_km2:,.0f} km²; coastline {g.coastline_km:,.0f} km" if g.coastline_km else f"- Area: {g.area_km2:,.0f} km²; landlocked")
        if g.mountains:
            lines.append("- Mountains: " + "; ".join(f"{m.name} ({m.elevation_m:,.0f} m)" for m in g.mountains[:3]))
        if g.rivers:
            lines.append("- Rivers: " + "; ".join(f"{r.name} ({r.length_km:,.0f} km)" for r in g.rivers[:3]))
        if g.regions:
            lines.append("- Administrative regions: " + ", ".join(r.name for r in g.regions[:8]))
        if g.neighbors:
            lines.append("- Neighbors: " + ", ".join(n.name for n in g.neighbors))
        src = _src(g.source, g.geo_reference_year)
        return ChatResult(answer="\n".join(lines), country=g.country, intent=str(a.intent),
                          sources=[src] if src else [], data_year=g.geo_reference_year)

    def _climate(self, a: Analysis) -> ChatResult:
        c = ClimateService(self.db).climate(a.country or "")
        if c.classification is None:
            return ChatResult(answer=c.notes or "No data.", country=a.country, intent=str(a.intent))
        lines = [f"Climate of {c.country}: {c.classification}."]
        if c.avg_annual_temp_c is not None:
            lines.append(f"Average annual temperature {c.avg_annual_temp_c:.1f}°C"
                         + (f", rainfall ~{c.avg_annual_rainfall_mm:,.0f} mm." if c.avg_annual_rainfall_mm else "."))
        if c.rainy_season:
            lines.append(f"Rainy season: {c.rainy_season}; dry season: {c.dry_season or 'varies'}.")
        if c.natural_hazards:
            lines.append("Natural hazards: " + ", ".join(c.natural_hazards) + ".")
        src = _src(c.source, c.reference_year)
        return ChatResult(answer=" ".join(lines), country=c.country, intent=str(a.intent),
                          sources=[src] if src else [], data_year=c.reference_year)

    def _history(self, a: Analysis) -> ChatResult:
        h = HistoryService(self.db).history(a.country or "")
        lines = [f"History of {h.country}:"]
        if h.independence and h.independence.independence_year:
            i = h.independence
            since = f" - {i.years_since_independence} years ago" if i.years_since_independence else ""
            lines.append(f"- Independence: {i.independence_date or i.independence_year} from {i.independence_from or 'n/a'}{since}.")
        for e in h.events[:6]:
            lines.append(f"- {e.year_label}: {e.title}.")
        return ChatResult(answer="\n".join(lines), country=h.country, intent=str(a.intent))

    def _independence(self, a: Analysis) -> ChatResult:
        i = HistoryService(self.db).independence(a.country or "")
        if i.independence_year is None:
            return ChatResult(answer=i.notes or "No data.", country=a.country, intent=str(a.intent))
        since = f" That was {i.years_since_independence} years ago." if i.years_since_independence else ""
        return ChatResult(
            answer=(f"{i.country} became independent on {i.independence_date or i.independence_year} "
                    f"from {i.independence_from or 'n/a'}.{since}"),
            country=i.country, intent=str(a.intent),
        )

    def _economy(self, a: Analysis) -> ChatResult:
        e = EconomyService(self.db).economy(a.country or "")
        if e.year == 0:
            return ChatResult(answer=e.notes or "No data.", country=a.country, intent=str(a.intent))
        parts = [f"{e.country}'s GDP is {_fmt_usd(e.gdp_usd)} (nominal, {e.year}), "
                 f"about {_fmt_usd(e.gdp_per_capita_usd)} per capita."]
        extra = []
        if e.gdp_growth_pct is not None:
            extra.append(f"growth {e.gdp_growth_pct:+.1f}%")
        if e.inflation_pct is not None:
            extra.append(f"inflation {e.inflation_pct:.1f}%")
        if e.unemployment_pct is not None:
            extra.append(f"unemployment {e.unemployment_pct:.1f}%")
        if extra:
            parts.append(" / ".join(extra) + ".")
        src = _src(e.source, e.year)
        return ChatResult(answer=" ".join(parts), country=e.country, intent=str(a.intent),
                          sources=[src] if src else [], data_year=e.year)

    def _currency(self, a: Analysis) -> ChatResult:
        c = EconomyService(self.db).currency(a.country or "")
        if c.code is None:
            return ChatResult(answer=c.notes or "No data.", country=a.country, intent=str(a.intent))
        rate = ""
        if c.exchange_rate is not None and c.exchange_rate_date:
            rate = f" ({c.exchange_rate:,.2f} per USD, {c.exchange_rate_date})"
        return ChatResult(
            answer=f"{c.country}'s currency is the {c.name} ({c.code}){rate}. Central bank: {c.central_bank or 'n/a'}.",
            country=c.country, intent=str(a.intent),
        )

    def _trade(self, a: Analysis, direction: str) -> ChatResult:
        t = EconomyService(self.db).trade(a.country or "", direction)
        if not t.items:
            return ChatResult(answer=f"No {direction} data for {t.country} in the knowledge base.",
                              country=t.country, intent=str(a.intent))
        items = ", ".join(i.name for i in t.items[:6])
        answer = f"Major {direction}s of {t.country}: {items}."
        if t.partners:
            answer += " Key partners: " + ", ".join(p.partner_name for p in t.partners[:4]) + "."
        return ChatResult(answer=answer, country=t.country, intent=str(a.intent))

    def _food(self, a: Analysis) -> ChatResult:
        foods = CultureService(self.db).food(a.country or "", limit=5)
        if not foods:
            return ChatResult(answer=f"No food data for {a.country} in the knowledge base.",
                              country=a.country, intent=str(a.intent))
        listing = ", ".join(f.name for f in foods)
        return ChatResult(
            answer=f"{a.country} is famous for foods such as: {listing}.",
            country=a.country, intent=str(a.intent),
        )

    def _culture(self, a: Analysis) -> ChatResult:
        c = CultureService(self.db).culture(a.country or "")
        lines = [f"Culture of {c.country}:"]
        if c.festivals:
            lines.append("- Festivals: " + ", ".join(f.name for f in c.festivals[:5]))
        if c.traditions:
            lines.append("- Traditions: " + ", ".join(t.name for t in c.traditions[:5]))
        if c.landmarks:
            unesco = [l.name for l in c.landmarks if l.unesco]
            lines.append("- Landmarks: " + ", ".join(l.name for l in c.landmarks[:5])
                         + (" (UNESCO sites)" if unesco else ""))
        return ChatResult(answer="\n".join(lines), country=c.country, intent=str(a.intent))

    def _people(self, a: Analysis, category: str | None = None) -> ChatResult:
        people = PeopleService(self.db).list(a.country or "", category, limit=6)
        if not people:
            return ChatResult(answer=f"No people records for {a.country} in the knowledge base.",
                              country=a.country, intent=str(a.intent))
        listing = ", ".join(p.name for p in people)
        label = f" famous {category}" if category else " famous people"
        return ChatResult(
            answer=f"Some{label} from {a.country}: {listing}.",
            country=a.country, intent=str(a.intent),
        )

    def _movies(self, a: Analysis) -> ChatResult:
        movies = MovieService(self.db).movies(a.country or "")
        if not movies:
            return ChatResult(answer=f"No movie records for {a.country} in the knowledge base.",
                              country=a.country, intent=str(a.intent))
        listing = ", ".join(f"'{m.title}' ({m.release_year})" for m in movies[:6])
        return ChatResult(
            answer=f"Famous movies from {a.country}: {listing}.",
            country=a.country, intent=str(a.intent),
        )

    def _universities(self, a: Analysis) -> ChatResult:
        unis = InfrastructureService(self.db).universities(a.country or "")
        if not unis:
            return ChatResult(answer=f"No university records for {a.country} in the knowledge base.",
                              country=a.country, intent=str(a.intent))
        listing = ", ".join(u.name for u in unis[:6])
        return ChatResult(
            answer=f"Major universities in {a.country}: {listing}.",
            country=a.country, intent=str(a.intent),
        )

    def _airports(self, a: Analysis) -> ChatResult:
        airports = InfrastructureService(self.db).airports(a.country or "")
        if not airports:
            return ChatResult(answer=f"No airport records for {a.country} in the knowledge base.",
                              country=a.country, intent=str(a.intent))
        listing = ", ".join(f"{ap.name} ({ap.iata})" for ap in airports[:6])
        return ChatResult(answer=f"Major airports in {a.country}: {listing}.",
                          country=a.country, intent=str(a.intent))

    def _railways(self, a: Analysis) -> ChatResult:
        infra = InfrastructureService(self.db).infrastructure(a.country or "")
        r = infra.railways
        if r is None or r.total_length_km is None:
            return ChatResult(answer=f"No railway data for {a.country} in the knowledge base.",
                              country=a.country, intent=str(a.intent))
        hs = f", including ~{r.high_speed_km:,.0f} km of high-speed lines" if r.high_speed_km else ""
        return ChatResult(
            answer=(f"{a.country} has ~{r.total_length_km:,.0f} km of railways{hs} "
                    f"[{r.reference_year}]."),
            country=a.country, intent=str(a.intent), data_year=r.reference_year,
        )

    def _internet(self, a: Analysis) -> ChatResult:
        net = InfrastructureService(self.db).internet(a.country or "")
        if net.year is None:
            return ChatResult(answer=net.note or "No data.", country=a.country, intent=str(a.intent))
        parts = [f"Internet penetration in {net.country} is {net.internet_penetration_pct:.1f}% ({net.year})."]
        if net.internet_users is not None:
            parts.append(f"That is about {_fmt_int(net.internet_users)} users.")
        src = _src(net.source, net.year)
        return ChatResult(answer=" ".join(parts), country=net.country, intent=str(a.intent),
                          sources=[src] if src else [], data_year=net.year)

    def _overview(self, a: Analysis) -> ChatResult:
        cs = CountryService(self.db)
        d = cs.detail(a.country or "")
        lines = [f"{d.name} ({d.official_name}) — {d.region}, {d.continent}",
                 f"- Capital: {d.capital}",
                 f"- Area: {d.area_km2:,.0f} km² [{d.geo_reference_year}]"]
        pop = PopulationService(self.db).latest(d.name)
        if pop.year:
            lines.append(f"- Population: {_fmt_int(pop.total)} ({pop.year})")
        econ = EconomyService(self.db).economy(d.name)
        if econ.year:
            lines.append(f"- GDP: {_fmt_usd(econ.gdp_usd)} ({econ.year})")
        cur = EconomyService(self.db).currency(d.name)
        if cur.code:
            lines.append(f"- Currency: {cur.name} ({cur.code})")
        indep = HistoryService(self.db).independence(d.name)
        if indep.independence_year:
            lines.append(f"- Independence: {indep.independence_date or indep.independence_year}"
                         + (f" ({indep.years_since_independence} years ago)" if indep.years_since_independence else ""))
        foods = CultureService(self.db).food(d.name, limit=3)
        if foods:
            lines.append("- Famous food: " + ", ".join(f.name for f in foods))
        people = PeopleService(self.db).list(d.name, limit=3)
        if people:
            lines.append("- Famous people: " + ", ".join(p.name for p in people))
        movies = MovieService(self.db).movies(d.name)
        if movies:
            lines.append("- Famous movies: " + ", ".join(f"'{m.title}'" for m in movies[:3]))
        geo = cs.geography(d.name)
        if geo.neighbors:
            lines.append("- Borders: " + ", ".join(n.name for n in geo.neighbors))
        src = _src(d.source, d.geo_reference_year)
        return ChatResult(answer="\n".join(lines), country=d.name, intent=str(a.intent),
                          sources=[src] if src else [], data_year=pop.year or None)

    # ---------- geographic relationship queries (assignment section 22) ----------
    def _answer_relation(self, a: Analysis) -> ChatResult:
        repo = CountryRepository(self.db)
        rt = a.relation_type
        if rt == "landlocked":
            rows = [c for c in repo.list() if c.landlocked]
            names = ", ".join(sorted(c.name for c in rows)) or "none recorded"
            return ChatResult(answer=f"Landlocked countries in the knowledge base: {names}.",
                              intent=str(a.intent))
        if rt == "equator":
            rows = [c for c in repo.list() if c.equator_crossed]
            names = ", ".join(sorted(c.name for c in rows)) or "none recorded"
            return ChatResult(answer=f"Countries crossed by the Equator: {names}.",
                              intent=str(a.intent))
        if rt == "region":
            region = (a.relation_target or "").replace("the ", "").strip()
            rows = repo.list(region=region)
            names = ", ".join(c.name for c in rows) or f"none recorded for '{region}'"
            return ChatResult(answer=f"Countries in {region}: {names}.", intent=str(a.intent))
        if rt == "borders" and a.relation_target:
            target = repo.get_by_identifier(a.relation_target)
            neighbors = [b.neighbor.name for b in repo.neighbors(target)]
            names = ", ".join(sorted(neighbors)) or "none recorded"
            return ChatResult(
                answer=f"Countries bordering {target.name}: {names}.",
                country=target.name, intent=str(a.intent),
            )
        return ChatResult(answer="I couldn't parse the geographic relationship.",
                          intent=str(a.intent))
