import uuid

from sqlalchemy import Column, String, Integer, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID

from services.storage.database import Base


class Video(Base):
    __tablename__ = "videos"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    camera_id = Column(
        UUID(as_uuid=True),
        ForeignKey("cameras.id")
    )

    file_path = Column(String)
    duration_seconds = Column(Integer)
    recorded_at = Column(DateTime)

    processed = Column(Boolean, default=False)

    created_at = Column(DateTime)