from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.memory import Memory, MemoryChunk
from app.modules.ai.embedding_service import create_embedding
from app.modules.ai.ollama_client import ask_ollama_text
from app.modules.wiki.service import extract_entities, find_memories_by_entities
from app.schemas.ask import AskRequest, AskResponse


router = APIRouter(prefix="/ask", tags=["Ask"])


def find_memories_by_vector(db: Session, question: str, limit: int = 5):
    query_embedding = create_embedding(question)

    chunks = (
        db.query(MemoryChunk)
        .filter(MemoryChunk.embedding.isnot(None))
        .order_by(MemoryChunk.embedding.cosine_distance(query_embedding))
        .limit(limit)
        .all()
    )

    return [chunk.memory for chunk in chunks if chunk.memory]


def unique_memories(memories: list[Memory]) -> list[Memory]:
    seen = set()
    result = []

    for memory in memories:
        if memory.id not in seen:
            seen.add(memory.id)
            result.append(memory)

    return result


@router.post("", response_model=AskResponse)
def ask_memory(payload: AskRequest, db: Session = Depends(get_db)):
    query_entities = extract_entities(payload.question)

    wiki_memories = find_memories_by_entities(
        db=db,
        entities=query_entities,
        limit=5,
    )

    vector_memories = find_memories_by_vector(
        db=db,
        question=payload.question,
        limit=5,
    )

    memories = unique_memories(wiki_memories + vector_memories)

    if not memories:
        memories = (
            db.query(Memory)
            .order_by(Memory.created_at.desc())
            .limit(5)
            .all()
        )

    context = "\n".join(
        [f"- {memory.content}" for memory in memories]
    )

    prompt = f"""
You are LocalMind Vault.

Answer using only the relevant memories below.

Relevant memories:
{context}

Question:
{payload.question}

Rules:
- If the answer exists in memories, answer clearly.
- If not found, say you don't have this information yet.
- Keep answer short.

Answer:
"""

    answer = ask_ollama_text(prompt)

    return AskResponse(
        answer=answer.strip(),
        memories_used=[memory.id for memory in memories],
    )