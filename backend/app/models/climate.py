from sqlalchemy import Float, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


class Climate(Base):
    __tablename__ = "climates"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    country_id: Mapped[int] = mapped_column(ForeignKey("countries.id"), nullable=False, unique=True)
    classification: Mapped[str | None] = mapped_column(String(100))
    avg_annual_temp_c: Mapped[float | None] = mapped_column(Float)
    avg_summer_temp_c: Mapped[float | None] = mapped_column(Float)
    avg_winter_temp_c: Mapped[float | None] = mapped_column(Float)
    avg_annual_rainfall_mm: Mapped[float | None] = mapped_column(Float)
    rainy_season: Mapped[str | None] = mapped_column(String(150))
    dry_season: Mapped[str | None] = mapped_column(String(150))
    hottest_region: Mapped[str | None] = mapped_column(String(150))
    coldest_region: Mapped[str | None] = mapped_column(String(150))
    wettest_region: Mapped[str | None] = mapped_column(String(150))
    driest_region: Mapped[str | None] = mapped_column(String(150))
    snowfall: Mapped[str | None] = mapped_column(String(300))
    natural_hazards: Mapped[list | None] = mapped_column(JSON)
    source_id: Mapped[int | None] = mapped_column(ForeignKey("sources.id"))
    reference_year: Mapped[int | None] = mapped_column(Integer)
    notes: Mapped[str | None] = mapped_column(String(300))
    country = relationship("Country", back_populates="climates")
    source = relationship("Source")
