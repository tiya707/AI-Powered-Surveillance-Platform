# Architecture Diagram

```mermaid
flowchart TD
    A[CCTV Video Upload] --> B[FastAPI Ingestion API]
    B --> C[MinIO Object Storage]
    B --> D[PostgreSQL Videos Table]
    B --> E[Celery Task Queue]
    E --> F[Redis Broker]
    F --> G[AI Processing Worker]
    G --> H[YOLOv8 Detection]
    H --> I[Centroid Tracking]
    I --> J[Embedding Extraction]
    J --> K[Re-Identification Matching]
    K --> L[PostgreSQL + pgvector]
    L --> M[REST APIs]
    M --> N[Detection Search]
    M --> O[Track History]
    M --> P[Entity Summary]
    M --> Q[Entity Path / Map API]