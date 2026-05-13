from pydantic import BaseModel


class VaultAskRequest(BaseModel):
    question: str
    master_password: str


class VaultAskResponse(BaseModel):
    service: str
    username: str | None = None
    email: str | None = None
    password: str