"""Natural-language query understanding (assignment section 23).

Rule-based and fully offline/provider-independent. Produces:
    country, intent, time requirement, requested fields, relation info.

An LLM-based analyzer can replace this behind the same interface later.
"""

import re
from dataclasses import dataclass, field

from app.ai.intents import FOLLOW_UP_RE, INTENT_PATTERNS, Intent


@dataclass
class Analysis:
    country: str | None = None
    intent: Intent = Intent.UNKNOWN
    time: str = "latest_available"
    field: str | None = None
    relation_type: str | None = None     # borders / landlocked / equator / region
    relation_target: str | None = None   # e.g. "China" for "which countries border China?"
    comparison_countries: list | None = None  # two countries for COUNTRY_COMPARISON
    comparison_field: str | None = None  # e.g. "area" for "which one is larger?"
    raw_message: str = ""
    used_context: bool = False


class QueryAnalyzer:
    def __init__(self, country_names: list[str]):
        # longest names first so "Saudi Arabia" wins over "Arabia"
        self.country_names = sorted(country_names, key=len, reverse=True)

    # --- entity extraction (assignment section 23) ---
    def extract_country(self, message: str) -> str | None:
        lowered = message.lower()
        for name in self.country_names:
            if re.search(rf"\b{re.escape(name.lower())}\b", lowered):
                return name
        return None

    def _resolve_with_context(self, message: str, context_country: str | None) -> tuple[str | None, bool]:
        country = self.extract_country(message)
        if country:
            return country, False
        if context_country and re.search(FOLLOW_UP_RE, message.lower()):
            return context_country, True
        return None, False

    # --- intent detection ---
    def detect_intent(self, message: str) -> Intent:
        lowered = message.lower()
        for intent, pattern in INTENT_PATTERNS:
            if re.search(pattern, lowered):
                return intent
        return Intent.UNKNOWN

    def _detect_relation(self, message: str, analysis: Analysis) -> None:
        lowered = message.lower()
        if "landlocked" in lowered:
            analysis.relation_type = "landlocked"
        elif "equator" in lowered:
            analysis.relation_type = "equator"
        else:
            m = re.search(r"(?:border|neighbou?r(?:s|ing)?(?: countries)?(?: of)?|share a border with)\s+([a-z .'-]+?)(?:\?|$|,| and)", lowered)
            if m:
                candidate = m.group(1).strip()
                for name in self.country_names:
                    if name.lower() in candidate:
                        analysis.relation_type = "borders"
                        analysis.relation_target = name
                        return
            m2 = re.search(r"which countries are in ([a-z &]+?)(?:\?|$)", lowered)
            if m2:
                analysis.relation_type = "region"
                analysis.relation_target = m2.group(1).strip()

    COMPARISON_FIELD_PATTERNS = [
        ("gdp_per_capita", r"gdp per capita"),
        ("population", r"population|people|populous"),
        ("area", r"larger|bigger|smaller|size|area"),
        ("gdp", r"gdp|economy"),
        ("coastline", r"coastline"),
        ("literacy", r"literacy"),
        ("life_expectancy", r"life expectancy"),
        ("railway_length", r"railway|train"),
        ("internet_penetration", r"internet"),
    ]

    def _extract_countries_in_order(self, message: str) -> list:
        lowered = message.lower()
        found = []
        for name in self.country_names:
            if re.search(rf"\b{re.escape(name.lower())}\b", lowered):
                found.append(name)
        # restore message order
        return sorted(found, key=lambda n: lowered.find(n.lower()))

    def _detect_comparison_field(self, message: str) -> str | None:
        lowered = message.lower()
        for field, pattern in self.COMPARISON_FIELD_PATTERNS:
            if re.search(pattern, lowered):
                return field
        return None

    def analyze(self, message: str, context_country: str | None = None) -> Analysis:
        analysis = Analysis(raw_message=message)
        analysis.intent = self.detect_intent(message)
        country, used_ctx = self._resolve_with_context(message, context_country)
        analysis.country = country
        analysis.used_context = used_ctx

        if analysis.intent == Intent.COUNTRY_COMPARISON:
            mentioned = self._extract_countries_in_order(message)
            if len(mentioned) >= 2:
                analysis.comparison_countries = mentioned[:2]
                analysis.country = None  # comparison owns the countries
            analysis.comparison_field = self._detect_comparison_field(message)
            # strip the field keyword so "compare X and Y" stays a full comparison
            if analysis.comparison_field == "area" and "area" not in message.lower() \
                    and not re.search(r"larger|bigger|smaller|size", message.lower()):
                analysis.comparison_field = None

        if analysis.intent == Intent.GEOGRAPHIC_RELATIONSHIP:
            self._detect_relation(message, analysis)
            # "which countries border China?" also matches BORDERS-like phrasing
            if analysis.relation_type is None:
                lowered = message.lower()
                for name in self.country_names:
                    if re.search(rf"\b{re.escape(name.lower())}\b", lowered):
                        analysis.relation_type = "borders"
                        analysis.relation_target = name
                        analysis.intent = Intent.GEOGRAPHIC_RELATIONSHIP
                        break
        if analysis.intent in (Intent.BORDERS,) and analysis.country is None and analysis.relation_target is None:
            self._detect_relation(message, analysis)
        return analysis
