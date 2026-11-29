from pydantic import BaseModel, ConfigDict, field_validator


class FoodOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str
    description: str | None = None
    category: str | None = None
    region: str | None = None
    popularity: int | None = None

    @field_validator("popularity")
    @classmethod
    def popularity_range(cls, v: int | None) -> int | None:
        if v is not None and not 1 <= v <= 5:
            raise ValueError("popularity must be between 1 and 5")
        return v


class FestivalOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str
    festival_type: str | None = None
    date_or_season: str | None = None
    description: str | None = None


class TraditionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str
    category: str | None = None
    description: str | None = None


class LandmarkOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str
    landmark_type: str | None = None
    location: str | None = None
    description: str | None = None
    unesco: bool = False
    year_built: str | None = None


class CultureOut(BaseModel):
    country: str
    festivals: list[FestivalOut] = []
    traditions: list[TraditionOut] = []
    landmarks: list[LandmarkOut] = []
