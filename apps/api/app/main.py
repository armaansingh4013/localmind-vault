from fastapi import FastAPI
from app.models.memory import *
from app.models.entity import *
from app.models.vault import *
from app.modules.chat.routes import router as chat_router
from app.modules.search.routes import router as ask_router
from app.core.init_db import init_db
from app.modules.vault.routes import router as vault_router


app = FastAPI(title="LocalMind Vault")
init_db()

app.include_router(chat_router)
app.include_router(ask_router)
app.include_router(vault_router)

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "app": "LocalMind Vault"
    }