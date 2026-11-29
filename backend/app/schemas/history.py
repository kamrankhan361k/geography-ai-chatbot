from pydantic import BaseModel, ConfigDict

from app.schemas.country import SourceRef


class IndependenceOut(BaseModel):
    country: str
    independence_year: int | None = None
    independence_date: str | None = None
    independence_from: str | None = None
    national_day: str | None = None
    national_day_date: str | None = None
    colonial_history: str | None = None
    years_since_independence: int | None = None   # computed: current_year - independence_year
    source: SourceRef | None = None
    notes: str | None = None


class HistoricalPeriodOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str
    start_year: int | None = None
    end_year: int | None = None
    description: str | None = None


class HistoricalEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    year_label: str
    event_date: str | None = None
    title: str
    description: str | None = None
    category: str | None = None


class HistoryOut(BaseModel):
    country: str
    independence: IndependenceOut | None = None
    periods: list[HistoricalPeriodOut] = []
    events: list[HistoricalEventOut] = []
