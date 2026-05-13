from uuid import uuid4

from sqlalchemy import String, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Entity(Base):
    __tablename__ = "entities"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    name: Mapped[str] = mapped_column(String)
    type: Mapped[str] = mapped_column(String)

    memories = relationship("MemoryEntity", back_populates="entity")

    __table_args__ = (
        UniqueConstraint("name", "type", name="uq_entity_name_type"),
    )


class MemoryEntity(Base):
    __tablename__ = "memory_entities"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))

    memory_id: Mapped[str] = mapped_column(ForeignKey("memories.id"))
    entity_id: Mapped[str] = mapped_column(ForeignKey("entities.id"))

    relation_type: Mapped[str] = mapped_column(String, default="related_to")

    memory = relationship("Memory", back_populates="entities")
    entity = relationship("Entity", back_populates="memories")