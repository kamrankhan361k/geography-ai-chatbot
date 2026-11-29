from datetime import datetime, timezone

from sqlalchemy import JSON, Column, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from app.database.session import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Economy(Base):
    """Economic statistics, one row per country per year (assignment section 9).

    Every value carries a reference year and a source - never present old
    statistics as current.
    """

    __tablename__ = "economies"
    __table_args__ = (UniqueConstraint("country_id", "year"),)

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    year = Column(Integer, nullable=False)
    gdp_usd = Column(Float)
    gdp_per_capita_usd = Column(Float)
    gdp_ppp_usd = Column(Float)
    gdp_ppp_per_capita = Column(Float)
    gdp_growth_pct = Column(Float)
    inflation_pct = Column(Float)
    unemployment_pct = Column(Float)
    services_pct = Column(Float)
    industry_pct = Column(Float)
    agriculture_pct = Column(Float)
    main_industries = Column(JSON, default=list)
    natural_resources = Column(JSON, default=list)
    # provenance
    source_id = Column(Integer, ForeignKey("sources.id"))
    source_url = Column(String(500))
    retrieved_at = Column(DateTime, default=_utcnow)
    notes = Column(Text)

    source = relationship("Source", lazy="joined")


class Currency(Base):
    """Currency profile (assignment section 10).

    Exchange rates are ALWAYS dated - never a permanent fact.
    """

    __tablename__ = "currencies"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, unique=True)
    name = Column(String(120), nullable=False)
    code = Column(String(10), nullable=False)
    symbol = Column(String(10))
    central_bank = Column(String(200))
    exchange_rate = Column(Float)          # units per 1 USD
    exchange_rate_date = Column(String(20))  # e.g. "2024-06-01" - always required with rate
    historical_note = Column(String(400))
    source_id = Column(Integer, ForeignKey("sources.id"))
    retrieved_at = Column(DateTime, default=_utcnow)
    notes = Column(String(400))

    source = relationship("Source", lazy="joined")


class TradeItem(Base):
    """Major export/import commodities (assignment section 9)."""

    __tablename__ = "trade_items"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    direction = Column(String(10), nullable=False)  # export / import
    name = Column(String(150), nullable=False)
    category = Column(String(100))
    value_usd = Column(Float)
    share_pct = Column(Float)
    year = Column(Integer)


class TradePartner(Base):
    """Major trading partners (assignment section 9)."""

    __tablename__ = "trade_partners"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    direction = Column(String(10), nullable=False)  # export / import
    partner_name = Column(String(150), nullable=False)
    share_pct = Column(Float)
    year = Column(Integer)
    note = Column(String(300))
