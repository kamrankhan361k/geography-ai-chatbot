from pydantic import BaseModel, ConfigDict


class SourceRef(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    url: str | None = None
