from pydantic import BaseModel, Field


class ComparisonRow(BaseModel):
    field: str
    value_a: str | None = None
    value_b: str | None = None
    unit: str | None = None
    year_a: int | None = None
    year_b: int | None = None
    winner: str | None = None  # "A" | "B" | "tie" | None (not comparable)


class ComparisonOut(BaseModel):
    country_a: str
    country_b: str
    rows: list[ComparisonRow] = []


class CompareRequest(BaseModel):
    country_a: str = Field(min_length=1)
    country_b: str = Field(min_length=1)
