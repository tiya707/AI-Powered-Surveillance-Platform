import uuid
import numpy as np

from services.storage.models.entity import Entity


def cosine_similarity(a, b):
    a = np.array(a, dtype=np.float32)
    b = np.array(b, dtype=np.float32)

    return float(
        np.dot(a, b)
        / ((np.linalg.norm(a) * np.linalg.norm(b)) + 1e-8)
    )


def get_or_create_entity(
        db,
        entity_type,
        embedding,
        threshold=0.95
):
    entities = (
        db.query(Entity)
        .filter(Entity.type == entity_type)
        .all()
    )

    best_entity = None
    best_score = -1

    for entity in entities:
        if entity.representative_embedding is None:
            continue

        score = cosine_similarity(
            embedding,
            entity.representative_embedding
        )

        if score > best_score:
            best_score = score
            best_entity = entity

    if best_entity is not None and best_score >= threshold:
        return best_entity

    entity = Entity(
        id=uuid.uuid4(),
        type=entity_type,
        representative_embedding=embedding
    )

    db.add(entity)
    db.flush()

    return entity