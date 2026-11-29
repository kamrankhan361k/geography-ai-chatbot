from sqlalchemy import JSON, Column, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from app.database.session import Base


class Airport(Base):
    __tablename__ = "airports"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    iata = Column(String(3))
    icao = Column(String(4))
    city = Column(String(120))
    region = Column(String(120))
    is_international = Column(Integer, default=1)
    note = Column(String(300))


class Railway(Base):
    __tablename__ = "railways"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, unique=True)
    total_length_km = Column(Float)
    high_speed_km = Column(Float)
    main_systems = Column(JSON, default=list)
    metro_systems = Column(JSON, default=list)
    note = Column(Text)
    source_id = Column(Integer, ForeignKey("sources.id"))
    reference_year = Column(Integer)

    source = relationship("Source", lazy="joined")


class Road(Base):
    __tablename__ = "roads"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, unique=True)
    total_length_km = Column(Float)
    highways_note = Column(String(400))
    expressways_km = Column(Float)
    note = Column(Text)
    source_id = Column(Integer, ForeignKey("sources.id"))
    reference_year = Column(Integer)

    source = relationship("Source", lazy="joined")


class Port(Base):
    __tablename__ = "ports"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    city = Column(String(120))
    port_type = Column(String(60), default="seaport")  # seaport / container / river port
    importance = Column(String(300))
    note = Column(String(300))


class University(Base):
    __tablename__ = "universities"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    city = Column(String(120))
    public_private = Column(String(20), default="public")
    founded = Column(Integer)
    is_major = Column(Integer, default=1)
    note = Column(String(300))


class InternetStat(Base):
    """Digital/technology statistics (assignment section 17)."""

    __tablename__ = "internet_stats"
    __table_args__ = (UniqueConstraint("country_id", "year"),)

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    year = Column(Integer, nullable=False)
    internet_penetration_pct = Column(Float)
    mobile_penetration_pct = Column(Float)
    internet_users = Column(Float)
    mobile_subscriptions = Column(Float)
    avg_download_speed_mbps = Column(Float)
    note = Column(String(400))
    source_id = Column(Integer, ForeignKey("sources.id"))

    source = relationship("Source", lazy="joined")
