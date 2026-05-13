from pydantic import BaseModel, Field


class ChatIngestRequest(BaseModel):
    message: str = Field(min_length=1)
    master_password: str | None = None


class ChatEntityResponse(BaseModel):
    name: str
    type: str


class ChatIngestResponse(BaseModel):
    saved: bool
    type: str
    memory_id: str | None = None
    vault_id: str | None = None
    message: str
    entities: list[ChatEntityResponse]