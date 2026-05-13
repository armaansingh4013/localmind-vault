from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.vault.service import (
    find_vault_item,
    decrypt_vault_item,
)
from app.schemas.vault import (
    VaultAskRequest,
    VaultAskResponse,
)


router = APIRouter(prefix="/vault", tags=["Vault"])


@router.post("/ask", response_model=VaultAskResponse)
def ask_vault(
    payload: VaultAskRequest,
    db: Session = Depends(get_db),
):
    item = find_vault_item(
        db=db,
        question=payload.question,
    )

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Vault item not found",
        )

    try:
        data = decrypt_vault_item(
            item=item,
            master_password=payload.master_password,
        )

        return VaultAskResponse(**data)

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid master password",
        )