from sqlalchemy import Column, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database.session import Base


class Food(Base):
    """Famous / traditional foods (assignment section 12)."""

    __tablename__ = "foods"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    description = Column(Text)
    category = Column(String(60), default="traditional")  # national dish / traditional / street food / dessert / drink
    region = Column(String(120))
    popularity = Column(Integer)                  # 1-5 scale, optional
    source_id = Column(Integer, ForeignKey("sources.id"))
    source_url = Column(String(500))


class Festival(Base):
    __tablename__ = "festivals"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    festival_type = Column(String(60), default="cultural")  # cultural / religious / national
    date_or_season = Column(String(80))
    description = Column(Text)
    source_id = Column(Integer, ForeignKey("sources.id"))


class Tradition(Base):
    __tablename__ = "traditions"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    category = Column(String(60), default="custom")  # custom / clothing / music / dance / symbol
    description = Column(Text)
    source_id = Column(Integer, ForeignKey("sources.id"))


class Landmark(Base):
    __tablename__ = "landmarks"

    id = Column(Integer, primary_key=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    landmark_type = Column(String(60), default="historical")  # historical / cultural / natural
    location = Column(String(150))
    description = Column(Text)
    unesco = Column(Integer, default=0)           # 1 = UNESCO World Heritage Site
    year_built = Column(String(40))
    source_id = Column(Integer, ForeignKey("sources.id"))
