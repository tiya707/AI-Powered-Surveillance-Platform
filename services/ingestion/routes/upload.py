import uuid
from datetime import datetime


from fastapi import APIRouter, UploadFile, File, Form
from sqlalchemy.orm import Session

from services.ai_engine.tasks import process_video
from services.ingestion.services.minio_client import client, BUCKET_NAME
from services.storage.database import SessionLocal
from services.storage.models.video import Video
from services.storage.models.detection import Detection
from services.storage.models.entity import Entity

router = APIRouter()


@router.post("/videos/upload")
async def upload_video(
        file: UploadFile = File(...),
        camera_id: str = Form(...)
):
    video_id = uuid.uuid4()
    camera_uuid = uuid.UUID(camera_id)

    object_name = f"{video_id}_{file.filename}"

    client.put_object(
        BUCKET_NAME,
        object_name,
        file.file,
        length=-1,
        part_size=10 * 1024 * 1024
    )

    db: Session = SessionLocal()

    video = Video(
        id=video_id,
        camera_id=camera_uuid,
        file_path=object_name,
        processed=False,
        created_at=datetime.utcnow()
    )

    db.add(video)
    db.commit()
    db.close()
    task = process_video.delay(str(video_id))

    return {
        "message": "video uploaded and saved in database",
        "video_id": str(video_id),
        "task_id": task.id,
        "camera_id": camera_id,
        "file_name": file.filename,
        "object_name": object_name,
        "uploaded_at": datetime.utcnow().isoformat()
    }

@router.get("/videos/{video_id}/status")
def get_video_status(video_id: str):
    db = SessionLocal()

    video = db.query(Video).filter(Video.id == uuid.UUID(video_id)).first()

    db.close()

    if video is None:
        return {"error": "video not found"}

    return {
        "video_id": str(video.id),
        "processed": video.processed,
        "file_path": video.file_path,
        "created_at": video.created_at.isoformat() if video.created_at else None
    }

@router.get("/videos/{video_id}/detections")
def get_video_detections(video_id: str):
    db = SessionLocal()

    detections = db.query(Detection).filter(
        Detection.video_id == uuid.UUID(video_id)
    ).all()

    db.close()

    return {
        "video_id": video_id,
        "count": len(detections),
        "detections": [
            {
                "id": str(d.id),
                "entity_type": d.entity_type,
                "track_id": d.track_id,
                "global_entity_id": str(d.global_entity_id) if d.global_entity_id else None,
                "camera_id": str(d.camera_id) if d.camera_id else None,
                "latitude": d.latitude,
                "longitude": d.longitude,
                "timestamp_in_video": d.timestamp_in_video,
                "confidence": d.confidence,
                "bbox": {
                    "x": d.bbox_x,
                    "y": d.bbox_y,
                    "w": d.bbox_w,
                    "h": d.bbox_h
                },
                "attributes": d.attributes
            }
            for d in detections
        ]
    }
@router.get("/detections")
def search_detections(entity_type: str = None, min_confidence: float = None):
    db = SessionLocal()

    query = db.query(Detection)

    if entity_type:
        query = query.filter(Detection.entity_type == entity_type)

    if min_confidence is not None:
        query = query.filter(Detection.confidence >= min_confidence)

    detections = query.order_by(Detection.confidence.desc()).all()

    db.close()

    return {
        "count": len(detections),
        "detections": [
            {
                "id": str(d.id),
                "video_id": str(d.video_id),
                "entity_type": d.entity_type,
                "track_id": d.track_id,
                "global_entity_id": str(d.global_entity_id) if d.global_entity_id else None,
                "camera_id": str(d.camera_id) if d.camera_id else None,
                "latitude": d.latitude,
                "longitude": d.longitude,
                "timestamp_in_video": d.timestamp_in_video,
                "confidence": d.confidence,
                "bbox": {
                    "x": d.bbox_x,
                    "y": d.bbox_y,
                    "w": d.bbox_w,
                    "h": d.bbox_h
                },
                "attributes": d.attributes
            }
            for d in detections
        ]
    }

@router.get("/tracks")
def get_tracks():
    db = SessionLocal()

    detections = db.query(Detection).filter(
        Detection.track_id.isnot(None)
    ).all()

    tracks = {}

    for d in detections:
        if d.track_id not in tracks:
            tracks[d.track_id] = {
                "track_id": d.track_id,
                "entity_type": d.entity_type,
                "count": 0
            }

        tracks[d.track_id]["count"] += 1

    db.close()

    return {
        "count": len(tracks),
        "tracks": list(tracks.values())
    }

@router.get("/tracks/{track_id}")
def get_track_details(track_id: str):
    db = SessionLocal()

    detections = db.query(Detection).filter(
        Detection.track_id == track_id
    ).order_by(Detection.timestamp_in_video).all()

    db.close()

    return {
        "track_id": track_id,
        "count": len(detections),
        "detections": [
            {
                "id": str(d.id),
                "video_id": str(d.video_id),
                "entity_type": d.entity_type,
                "confidence": d.confidence,
                "timestamp_in_video": d.timestamp_in_video,
                "bbox": {
                    "x": d.bbox_x,
                    "y": d.bbox_y,
                    "w": d.bbox_w,
                    "h": d.bbox_h
                },
                "attributes": d.attributes
            }
            for d in detections
        ]
    }

@router.get("/tracks/{track_id}/summary")
def get_track_summary(track_id: str):
    db = SessionLocal()

    detections = db.query(Detection).filter(
        Detection.track_id == track_id
    ).order_by(Detection.timestamp_in_video).all()

    db.close()

    if not detections:
        return {"error": "track not found"}

    timestamps = [d.timestamp_in_video for d in detections if d.timestamp_in_video is not None]
    confidences = [d.confidence for d in detections if d.confidence is not None]

    first_seen = min(timestamps) if timestamps else None
    last_seen = max(timestamps) if timestamps else None

    duration = None
    if first_seen is not None and last_seen is not None:
        duration = last_seen - first_seen

    average_confidence = None
    if confidences:
        average_confidence = sum(confidences) / len(confidences)

    return {
        "track_id": track_id,
        "entity_type": detections[0].entity_type,
        "count": len(detections),
        "first_seen": first_seen,
        "last_seen": last_seen,
        "duration_seconds": duration,
        "average_confidence": average_confidence
    }

@router.get("/entities")
def get_entities():
    db = SessionLocal()

    entities = db.query(Entity).all()

    db.close()

    return {
        "count": len(entities),
        "entities": [
            {
                "id": str(e.id),
                "type": e.type,
                "first_seen": e.first_seen.isoformat() if e.first_seen else None,
                "last_seen": e.last_seen.isoformat() if e.last_seen else None,
                "has_embedding": e.representative_embedding is not None,
                "metadata": e.entity_metadata
            }
            for e in entities
        ]
    }

@router.get("/entities/{entity_id}")
def get_entity(entity_id: str):
    db = SessionLocal()

    entity = db.query(Entity).filter(
        Entity.id == uuid.UUID(entity_id)
    ).first()

    db.close()

    if entity is None:
        return {"error": "entity not found"}

    return {
        "id": str(entity.id),
        "type": entity.type,
        "first_seen": entity.first_seen.isoformat() if entity.first_seen else None,
        "last_seen": entity.last_seen.isoformat() if entity.last_seen else None,
        "has_embedding": entity.representative_embedding is not None,
        "metadata": entity.entity_metadata
    }

@router.get("/entities/{entity_id}/detections")
def get_entity_detections(entity_id: str):
    db = SessionLocal()

    detections = db.query(Detection).filter(
        Detection.global_entity_id == uuid.UUID(entity_id)
    ).all()

    db.close()

    return {
        "entity_id": entity_id,
        "count": len(detections),
        "detections": [
            {
                "id": str(d.id),
                "video_id": str(d.video_id),
                "track_id": d.track_id,
                "entity_type": d.entity_type,
                "confidence": d.confidence
            }
            for d in detections
        ]
    }

@router.get("/entities/{entity_id}/summary")
def get_entity_summary(entity_id: str):
    db = SessionLocal()

    detections = db.query(Detection).filter(
        Detection.global_entity_id == uuid.UUID(entity_id)
    ).all()

    db.close()

    if not detections:
        return {"error": "entity not found or no detections"}

    confidences = [d.confidence for d in detections if d.confidence is not None]

    video_ids = list(set(str(d.video_id) for d in detections))
    camera_ids = list(set(str(d.camera_id) for d in detections if d.camera_id is not None))
    track_ids = list(set(d.track_id for d in detections if d.track_id is not None))

    return {
        "entity_id": entity_id,
        "entity_type": detections[0].entity_type,
        "detection_count": len(detections),
        "video_count": len(video_ids),
        "camera_count": len(camera_ids),
        "track_count": len(track_ids),
        "video_ids": video_ids,
        "camera_ids": camera_ids,
        "track_ids": track_ids,
        "average_confidence": sum(confidences) / len(confidences) if confidences else None
    }

@router.get("/entities/{entity_id}/path")
def get_entity_path(entity_id: str):
    db = SessionLocal()

    detections = db.query(Detection).filter(
        Detection.global_entity_id == uuid.UUID(entity_id)
    ).order_by(Detection.absolute_timestamp, Detection.timestamp_in_video).all()

    db.close()

    if not detections:
        return {"error": "entity not found or no path data"}

    points = []

    for d in detections:
        points.append({
            "detection_id": str(d.id),
            "video_id": str(d.video_id),
            "camera_id": str(d.camera_id) if d.camera_id else None,
            "track_id": d.track_id,
            "latitude": d.latitude,
            "longitude": d.longitude,
            "absolute_timestamp": d.absolute_timestamp.isoformat() if d.absolute_timestamp else None,
            "timestamp_in_video": d.timestamp_in_video,
            "confidence": d.confidence
        })

    return {
        "entity_id": entity_id,
        "entity_type": detections[0].entity_type,
        "point_count": len(points),
        "points": points
    }