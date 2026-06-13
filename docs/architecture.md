# Architecture and Design Decisions

## Overview

The AI-Powered Surveillance Platform is designed as an asynchronous video analytics system for processing CCTV footage from multiple cameras.

The platform supports:

* Video ingestion
* Object detection
* Entity tracking
* Re-identification
* Metadata storage
* Historical search
* Movement path retrieval through REST APIs

## High-Level Architecture

```text
CCTV Video Upload
        |
        v
FastAPI Ingestion Service
        |
        v
MinIO Object Storage
        |
        v
Celery Task Queue + Redis
        |
        v
AI Processing Worker
        |
        v
YOLOv8 Detection + Tracking + Re-ID
        |
        v
PostgreSQL + pgvector
        |
        v
REST APIs
```

## Design Decisions

### Asynchronous Processing

Celery is used to process CCTV videos in the background. This prevents large uploads from blocking API requests and improves scalability.

### Object Storage

MinIO is used for storing raw CCTV footage separately from metadata. This allows efficient handling of large video files.

### PostgreSQL and pgvector

PostgreSQL stores structured metadata such as videos, detections, tracks, and entities.

pgvector is used to store embedding vectors for future similarity search and re-identification operations.

### YOLOv8 Detection

YOLOv8 is used as the primary object detector for identifying:

* People
* Vehicles
* Objects

### Tracking MVP

A centroid-based tracking algorithm is implemented for assigning track IDs across frames.

### Re-Identification MVP

Each detected entity is associated with a global entity identifier using appearance embeddings generated during processing.

## Scalability Considerations

The architecture is designed to support:

* Multiple concurrent uploads
* Background video processing
* Independent storage and compute layers
* Future horizontal scaling of Celery workers

## Current Limitations

* Tracking is centroid-based rather than DeepSORT or ByteTrack.
* Re-identification is MVP-level and can be further improved.
* Interactive frontend map visualization is not implemented.
* Large-scale benchmarking with 500 videos has not yet been performed.

## Future Improvements

* DeepSORT or ByteTrack integration
* Improved cross-camera re-identification
* FAISS or optimized vector search
* Interactive dashboard with map visualization
* RTSP live stream ingestion
* Kubernetes deployment
* Geospatial analytics and heatmaps

```
```
