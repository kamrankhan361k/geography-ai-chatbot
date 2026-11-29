from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database.session import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Independence(Base):
    """Independence / national founding record (assignment section 8).

    One row per country. 'Years since independence' is always computed
    dynamically: current_year - independence_year.
    """

    __tablename__ = "independence"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, unique=True)
    independence_year = Column(Integer)
    independence_date = Column(String(30))        # e.g. "1947-08-14"
    independence_from = Column(String(200))       # e.g. "British India / United Kingdom"
    national_day = Column(String(120))            # e.g. "Pakistan Day"
    national_day_date = Column(String(30))        # e.g. "23 March"
    colonial_history = Column(Text)
    notes = Column(String(400))
    source_id = Column(Integer, ForeignKey("sources.id"))
    reference_year = Column(Integer)
    retrieved_at = Column(DateTime, default=_utcnow)

    source = relationship("Source", lazy="joined")


class HistoricalPeriod(Base):
    __tablename__ = "historical_periods"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    start_year = Column(Integer)                  # negative = BCE
    end_year = Column(Integer)                    # negative = BCE; None = ongoing
    description = Column(Text)
    source_id = Column(Integer, ForeignKey("sources.id"))


class HistoricalEvent(Base):
    """Timeline events. sort_year supports BCE via negative values."""

    __tablename__ = "historical_events"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    sort_year = Column(Integer, index=True)       # negative = BCE
    year_label = Column(String(40), nullable=False)  # e.g. "c. 2500 BCE", "14 August 1947"
    event_date = Column(String(40))               # precise date when known
    title = Column(String(250), nullable=False)
    description = Column(Text)
    category = Column(String(60), default="political")
    # categories: war / treaty / revolution / political / cultural / economic / natural
    source_id = Column(Integer, ForeignKey("sources.id"))
