import uuid

from sqlalchemy import Column, String, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.dialects.postgresql import JSONB

from pgvector.sqlalchemy import Vector

from services.storage.database import Base


class Entity(Base):
    __tablename__ = "entities"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    type = Column(String)

    first_seen = Column(DateTime)
    last_seen = Column(DateTime)

    representative_embedding = Column(Vector(512))

    entity_metadata = Column("metadata", JSONB)