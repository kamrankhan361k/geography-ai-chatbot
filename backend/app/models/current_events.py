from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, func

from app.database.session import Base


class CurrentEvent(Base):
    """Recent/current events (assignment section 19).

    Kept SEPARATE from static country data. Every record carries event date,
    publication date, source, source URL and retrieval date. Answers must
    always show dates.
    """

    __tablename__ = "current_events"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    title = Column(String(300), nullable=False)
    event_date = Column(String(20))            # "2024-02-08" (date the event happened)
    published_date = Column(String(20))        # date the source published
    category = Column(String(60), index=True)  # politics / economy / diplomacy / elections /
                                               # natural disasters / science / technology /
                                               # infrastructure / sports / culture / government actions
    description = Column(Text)
    source_name = Column(String(200), nullable=False)
    source_url = Column(String(500))
    retrieved_date = Column(String(20), nullable=False)
    reliability = Column(String(60), default="established news organization")
