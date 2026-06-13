import numpy as np

from services.ai_engine.reid_service import extract_embedding


def test_extract_embedding_returns_512_vector():
    frame = np.zeros((200, 200, 3), dtype=np.uint8)

    embedding = extract_embedding(
        frame,
        10, 10, 100, 150
    )

    assert embedding is not None
    assert len(embedding) == 512