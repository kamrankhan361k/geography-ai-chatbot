from pydantic import BaseModel, ConfigDict


class CurrentEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    title: str
    event_date: str | None = None
    published_date: str | None = None
    category: str | None = None
    description: str | None = None
    source_name: str
    source_url: str | None = None
    retrieved_date: str
    reliability: str | None = None
