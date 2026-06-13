import os
import uuid
from datetime import timedelta

import cv2
from ultralytics import YOLO

from services.ai_engine.celery_app import celery_app
from services.storage.database import SessionLocal
from services.storage.models.video import Video
from services.storage.models.detection import Detection
from services.ingestion.services.minio_client import client, BUCKET_NAME
from services.ai_engine.reid_service import extract_embedding
from services.ai_engine.entity_service import get_or_create_entity

CLASS_MAP = {
    0: "person",
    2: "vehicle",
    3: "vehicle",
    5: "vehicle",
    7: "vehicle",
    28: "object"
}

model = YOLO("yolov8n.pt")

def get_center(x1, y1, x2, y2):
    return ((x1 + x2) / 2, (y1 + y2) / 2)


def assign_track_id(entity_type, center, active_tracks, next_track_id, max_distance=80):
    best_track_id = None
    best_distance = None

    for track_id, track_data in active_tracks.items():
        if track_data["entity_type"] != entity_type:
            continue

        old_x, old_y = track_data["center"]
        new_x, new_y = center

        distance = ((new_x - old_x) ** 2 + (new_y - old_y) ** 2) ** 0.5

        if best_distance is None or distance < best_distance:
            best_distance = distance
            best_track_id = track_id

    if best_track_id is not None and best_distance <= max_distance:
        active_tracks[best_track_id]["center"] = center
        return best_track_id, next_track_id

    new_track_id = f"{entity_type}_{next_track_id}"
    active_tracks[new_track_id] = {
        "entity_type": entity_type,
        "center": center
    }

    return new_track_id, next_track_id + 1

from services.storage.models.camera import Camera

@celery_app.task
def process_video(video_id: str):
    db = SessionLocal()

    video = db.query(Video).filter(Video.id == uuid.UUID(video_id)).first()

    camera = db.query(Camera).filter(
        Camera.id == video.camera_id
    ).first()

    if video is None:
        db.close()
        return {
            "status": "failed",
            "reason": "video not found",
            "video_id": video_id
        }

    os.makedirs("services/ai_engine/tmp", exist_ok=True)

    local_path = f"services/ai_engine/tmp/{video.file_path}"

    client.fget_object(
        BUCKET_NAME,
        video.file_path,
        local_path
    )

    cap = cv2.VideoCapture(local_path)

    fps = cap.get(cv2.CAP_PROP_FPS)

    if fps == 0:
        fps = 1

    frame_count = 0
    detections_count = 0

    active_tracks = {}
    next_track_id = 1

    while True:
        ret, frame = cap.read()

        if not ret:
            break

        # For MVP: process only first frame
        if frame_count >= 10:
            break

        results = model(frame)

        for box in results[0].boxes:
            class_id = int(box.cls[0])

            if class_id not in CLASS_MAP:
                continue

            x1, y1, x2, y2 = box.xyxy[0].tolist()
            entity_type = CLASS_MAP[class_id]

            center = get_center(x1, y1, x2, y2)

            track_id, next_track_id = assign_track_id(
                entity_type,
                center,
                active_tracks,
                next_track_id
            )

            timestamp_in_video = frame_count / fps

            absolute_timestamp = None
            if video.recorded_at:
                absolute_timestamp = video.recorded_at + timedelta(seconds=timestamp_in_video)

            embedding = extract_embedding(frame, x1, y1, x2, y2)

            entity = None

            if track_id in active_tracks and "global_entity_id" in active_tracks[track_id]:
                global_entity_id = active_tracks[track_id]["global_entity_id"]

            else:
                if embedding is not None:
                    entity = get_or_create_entity(
                        db=db,
                        entity_type=entity_type,
                        embedding=embedding
                    )

                    global_entity_id = entity.id

                    active_tracks[track_id]["global_entity_id"] = global_entity_id
                else:
                    global_entity_id = None

            detection = Detection(
                id=uuid.uuid4(),
                video_id=video.id,
                camera_id=video.camera_id,
                entity_type=entity_type,
                track_id=track_id,
                global_entity_id=global_entity_id,
                bbox_x=x1,
                bbox_y=y1,
                bbox_w=x2 - x1,
                bbox_h=y2 - y1,
                confidence=float(box.conf[0]),
                timestamp_in_video=timestamp_in_video,
                absolute_timestamp=absolute_timestamp,
                latitude=camera.latitude if camera else None,
                longitude=camera.longitude if camera else None,
                embedding=embedding,
                attributes={
                    "yolo_class_id": class_id,
                    "yolo_class_name": model.names[class_id]
                }
            )

            db.add(detection)
            detections_count += 1

        frame_count += 1

    cap.release()

    video.processed = True
    db.commit()


    result = {
        "status": "processed_with_yolo",
        "video_id": video_id,
        "frames_processed": frame_count,
        "detections_stored": detections_count,
        "minio_object": video.file_path,
        "local_path": local_path
    }

    db.close()
    return result