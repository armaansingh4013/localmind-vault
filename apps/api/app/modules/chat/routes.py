from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.schemas.chat import (
    ChatIngestRequest,
    ChatIngestResponse,
)

from app.modules.chat.service import process_chat_message


router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/ingest", response_model=ChatIngestResponse)
def ingest_chat(
    payload: ChatIngestRequest,
    db: Session = Depends(get_db),
):
    try:
        return process_chat_message(
            db=db,
            message=payload.message,
            master_password=payload.master_password,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )