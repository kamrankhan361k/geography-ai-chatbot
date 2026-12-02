from pydantic import BaseModel


class SourceRef(BaseModel):
    name: str
    url: str | None = None
