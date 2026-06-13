-- Cameras / CCTV sources
CREATE TABLE cameras (
    id UUID PRIMARY KEY,
    name TEXT,
    latitude FLOAT,
    longitude FLOAT,
    location_name TEXT,
    created_at TIMESTAMP
);

-- Uploaded videos
CREATE TABLE videos (
    id UUID PRIMARY KEY,
    camera_id UUID REFERENCES cameras(id),
    file_path TEXT,           -- MinIO path
    duration_seconds INT,
    recorded_at TIMESTAMP,    -- from metadata
    processed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP
);

-- Detected entities (one row per detection per frame)
CREATE TABLE detections (
    id UUID PRIMARY KEY,
    video_id UUID REFERENCES videos(id),
    entity_type TEXT,         -- 'person', 'vehicle', 'object'
    track_id TEXT,            -- local track ID within video
    global_entity_id UUID,    -- cross-camera identity
    bbox_x FLOAT, bbox_y FLOAT, bbox_w FLOAT, bbox_h FLOAT,
    confidence FLOAT,
    timestamp_in_video FLOAT, -- seconds offset
    absolute_timestamp TIMESTAMP,
    latitude FLOAT,
    longitude FLOAT,
    embedding VECTOR(512),    -- pgvector for re-ID
    attributes JSONB          -- color, plate number, etc.
);

-- Global entity identities (cross-camera merged)
CREATE TABLE entities (
    id UUID PRIMARY KEY,
    type TEXT,
    first_seen TIMESTAMP,
    last_seen TIMESTAMP,
    representative_embedding VECTOR(512),
    metadata JSONB
);