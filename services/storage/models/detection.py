import uuid

from sqlalchemy import Column, String, Float, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.dialects.postgresql import JSONB

from pgvector.sqlalchemy import Vector

from services.storage.database import Base


class Detection(Base):
    __tablename__ = "detections"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    video_id = Column(
        UUID(as_uuid=True),
        ForeignKey("videos.id")
    )
    camera_id = Column(
        UUID(as_uuid=True),
        ForeignKey("cameras.id")
    )
    global_entity_id = Column(UUID(as_uuid=True))

    entity_type = Column(String)
    track_id = Column(String)

    bbox_x = Column(Float)
    bbox_y = Column(Float)
    bbox_w = Column(Float)
    bbox_h = Column(Float)

    confidence = Column(Float)

    timestamp_in_video = Column(Float)
    absolute_timestamp = Column(DateTime)

    latitude = Column(Float)
    longitude = Column(Float)

    embedding = Column(Vector(512))

    attributes = Column(JSONB)
