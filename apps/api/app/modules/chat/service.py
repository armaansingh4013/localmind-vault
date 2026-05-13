from sqlalchemy.orm import Session

from app.models.memory import Memory, MemoryChunk
from app.schemas.chat import ChatIngestResponse

from app.modules.ai.classifier import classify_message
from app.modules.ai.embedding_service import create_embedding

from app.modules.wiki.service import (
    extract_entities,
    link_memory_to_entities,
)

from app.modules.vault.service import save_vault_item


def process_chat_message(
    db: Session,
    message: str,
    master_password: str | None = None,
):
    classification = classify_message(message)

    message_type = classification.get("type", "memory")

    # ---------------- VAULT ----------------

    if message_type == "vault":
        if not master_password:
            raise ValueError("Master password required")

        item = save_vault_item(
            db=db,
            text=message,
            master_password=master_password,
        )

        return ChatIngestResponse(
            saved=True,
            type="vault",
            vault_id=item.id,
            message="Vault item saved securely",
            entities=[],
        )

    # ---------------- TASK ----------------

    if message_type == "task":
        return ChatIngestResponse(
            saved=True,
            type="task",
            message="Task detected",
            entities=[],
        )

    # ---------------- MEMORY ----------------

    memory = Memory(
        content=message,
        type="memory",
    )

    db.add(memory)
    db.flush()

    embedding = create_embedding(message)

    chunk = MemoryChunk(
        memory_id=memory.id,
        content=message,
        embedding=embedding,
    )

    db.add(chunk)

    detected_entities = extract_entities(message)

    linked_entities = link_memory_to_entities(
        db=db,
        memory_id=memory.id,
        entities=detected_entities,
    )

    db.commit()
    db.refresh(memory)

    return ChatIngestResponse(
        saved=True,
        type="memory",
        memory_id=memory.id,
        message=memory.content,
        entities=[
            {
                "name": entity.name,
                "type": entity.type,
            }
            for entity in linked_entities
        ],
    )
