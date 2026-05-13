from sqlalchemy.orm import Session

from app.models.entity import Entity, MemoryEntity
from app.modules.ai.ollama_client import ask_ollama_json
from app.models.memory import Memory



def extract_entities(text: str) -> list[dict]:
    prompt = f"""
You are a strict JSON entity extraction engine.

Extract ALL important entities from the text.

Return ONLY valid JSON.

JSON format:
{{
  "entities": [
    {{
      "name": "ChitChat",
      "type": "project",
      "relation": "related_to"
    }}
  ]
}}

Allowed types:
project, app, tool, technology, topic, database, framework, issue, event, person, company, other

Extraction rules:
- Extract project names.
- Extract app names.
- Extract technologies.
- Extract databases.
- Extract tools.
- Extract technical topics.
- Extract issues/problems.
- Normalize names.
- "local DB sync" should become "Local DB Sync" with type "topic".
- "Realm" should be type "database".
- "Redis Streams" should be type "technology".
- "mobile app" should be type "app" only if it refers to a specific app.
- Do not extract normal filler words.
- Do not extract passwords, tokens, or secrets.

Text:
{text}
"""

    result = ask_ollama_json(prompt)

    return result.get("entities", [])


def get_or_create_entity(db: Session, name: str, entity_type: str) -> Entity:
    entity = (
        db.query(Entity)
        .filter(Entity.name == name, Entity.type == entity_type)
        .first()
    )

    if entity:
        return entity

    entity = Entity(name=name, type=entity_type)
    db.add(entity)
    db.flush()

    return entity


def link_memory_to_entities(
    db: Session,
    memory_id: str,
    entities: list[dict],
) -> list[Entity]:
    linked_entities = []

    for item in entities:
        name = item.get("name")
        entity_type = item.get("type", "other")
        relation = item.get("relation", "related_to")

        if not name:
            continue

        entity = get_or_create_entity(
            db=db,
            name=name,
            entity_type=entity_type,
        )

        existing_link = (
            db.query(MemoryEntity)
            .filter(
                MemoryEntity.memory_id == memory_id,
                MemoryEntity.entity_id == entity.id,
            )
            .first()
        )

        if not existing_link:
            link = MemoryEntity(
                memory_id=memory_id,
                entity_id=entity.id,
                relation_type=relation,
            )
            db.add(link)

        linked_entities.append(entity)

    return linked_entities




def find_memories_by_entities(db: Session, entities: list[dict], limit: int = 5):
    entity_names = [item.get("name") for item in entities if item.get("name")]

    if not entity_names:
        return []

    memories = (
        db.query(Memory)
        .join(MemoryEntity, Memory.id == MemoryEntity.memory_id)
        .join(Entity, Entity.id == MemoryEntity.entity_id)
        .filter(Entity.name.in_(entity_names))
        .order_by(Memory.created_at.desc())
        .limit(limit)
        .all()
    )

    return memories