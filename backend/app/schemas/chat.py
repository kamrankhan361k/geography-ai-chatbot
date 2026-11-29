from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    session_id: str = "default"


class ChatResponse(BaseModel):
    answer: str
    country: str | None = None
    intent: str
    sources: list[dict] = []
    data_year: int | None = None
    suggestions: list[str] = []
