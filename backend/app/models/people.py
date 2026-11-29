from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship

from app.database.session import Base


class Person(Base):
    """Famous people (assignment section 13)."""

    __tablename__ = "people"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    profession = Column(String(150))               # e.g. "Actor", "Physicist"
    category = Column(String(60), nullable=False, index=True)  # actors / musicians / athletes / scientists / politicians / writers / poets / entrepreneurs ...
    birth_date = Column(String(30))                # "1940-07-07" or partial "c. 563 BCE"
    death_date = Column(String(30))
    short_bio = Column(Text)
    achievements = Column(Text)
    known_for = Column(String(300))
    photo_url = Column(String(500))
    source_id = Column(Integer, ForeignKey("sources.id"))
    retrieved_at = Column(DateTime, server_default=func.now())

    source = relationship("Source", lazy="joined")
