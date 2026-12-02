from app.ai.intents import Intent
from app.ai.query_analyzer import QueryAnalyzer

NAMES = ["Pakistan", "China", "Switzerland", "Turkey", "Germany", "India",
         "Japan", "Brazil"]

analyzer = QueryAnalyzer(NAMES)


def test_population_intent_and_country():
    a = analyzer.analyze("What is the population of Pakistan?")
    assert a.intent == Intent.POPULATION
    assert a.country == "Pakistan"


def test_capital():
    a = analyzer.analyze("What is the capital of Turkey?")
    assert a.intent == Intent.CAPITAL
    assert a.country == "Turkey"


def test_overview():
    a = analyzer.analyze("Tell me about Japan.")
    assert a.intent == Intent.COUNTRY_OVERVIEW
    assert a.country == "Japan"


def test_gdp_and_economy():
    assert analyzer.analyze("What is Pakistan's GDP?").intent == Intent.GDP
    assert analyzer.analyze("How is the economy of Brazil?").intent == Intent.ECONOMY


def test_food():
    a = analyzer.analyze("What food is Pakistan famous for?")
    assert a.intent == Intent.FOOD
    assert a.country == "Pakistan"


def test_culture():
    a = analyzer.analyze("Tell me about the culture of Pakistan.")
    assert a.intent == Intent.CULTURE
    assert a.country == "Pakistan"


def test_actors_and_people():
    assert analyzer.analyze("Who are famous Pakistani actors?").intent == Intent.ACTORS
    assert analyzer.analyze("famous people of India").intent == Intent.FAMOUS_PEOPLE


def test_movies():
    a = analyzer.analyze("What are famous Turkish movies?")
    assert a.intent == Intent.MOVIES
    assert a.country == "Turkey"


def test_history_and_independence():
    assert analyzer.analyze("When did Pakistan become independent?").intent == Intent.HISTORY
    a = analyzer.analyze("How many years has Pakistan been independent?")
    assert a.intent == Intent.INDEPENDENCE


def test_borders():
    a = analyzer.analyze("What countries border Pakistan?")
    assert a.intent in (Intent.BORDERS, Intent.GEOGRAPHIC_RELATIONSHIP)
    assert a.country == "Pakistan"


def test_geo_relationship_queries():
    a = analyzer.analyze("Which countries are landlocked?")
    assert a.intent == Intent.GEOGRAPHIC_RELATIONSHIP
    assert a.relation_type == "landlocked"

    a = analyzer.analyze("Which countries are crossed by the Equator?")
    assert a.relation_type == "equator"

    a = analyzer.analyze("Which countries border China?")
    assert a.relation_type == "borders"
    assert a.relation_target == "China"

    a = analyzer.analyze("Which countries are in South Asia?")
    assert a.relation_type == "region"
    assert "south asia" in (a.relation_target or "")


def test_current_events():
    a = analyzer.analyze("What has Pakistan done recently?")
    assert a.intent == Intent.CURRENT_EVENTS


def test_comparison():
    a = analyzer.analyze("Compare Pakistan and Turkey.")
    assert a.intent == Intent.COUNTRY_COMPARISON


def test_context_followup():
    a = analyzer.analyze("What is its population?", context_country="Pakistan")
    assert a.country == "Pakistan"
    assert a.used_context is True
    a = analyzer.analyze("What about its GDP?", context_country="Pakistan")
    assert a.country == "Pakistan"
    # without pronouns, no context resolution
    a = analyzer.analyze("GDP?", context_country="Pakistan")
    assert a.country is None


def test_unknown_intent():
    a = analyzer.analyze("asdkjh qwerty")
    assert a.intent == Intent.UNKNOWN
