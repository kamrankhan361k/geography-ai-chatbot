from pydantic import BaseModel, ConfigDict

from app.schemas.country import SourceRef


class EconomyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    country: str
    year: int
    gdp_usd: float | None = None
    gdp_per_capita_usd: float | None = None
    gdp_ppp_usd: float | None = None
    gdp_ppp_per_capita: float | None = None
    gdp_growth_pct: float | None = None
    inflation_pct: float | None = None
    unemployment_pct: float | None = None
    services_pct: float | None = None
    industry_pct: float | None = None
    agriculture_pct: float | None = None
    main_industries: list[str] | None = None
    natural_resources: list[str] | None = None
    source: SourceRef | None = None
    notes: str | None = None


class CurrencyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    country: str
    name: str | None = None
    code: str | None = None
    symbol: str | None = None
    central_bank: str | None = None
    exchange_rate: float | None = None          # units per 1 USD
    exchange_rate_date: str | None = None       # always shown with the rate
    historical_note: str | None = None
    source: SourceRef | None = None
    notes: str | None = None


class TradeItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str
    category: str | None = None
    value_usd: float | None = None
    share_pct: float | None = None
    year: int | None = None


class TradePartnerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    partner_name: str
    share_pct: float | None = None
    year: int | None = None
    note: str | None = None


class TradeOut(BaseModel):
    country: str
    direction: str
    items: list[TradeItemOut] = []
    partners: list[TradePartnerOut] = []
