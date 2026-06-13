import cv2
import numpy as np


def crop_bbox(frame, x1, y1, x2, y2):
    h, w = frame.shape[:2]

    x1 = max(0, min(int(x1), w - 1))
    y1 = max(0, min(int(y1), h - 1))
    x2 = max(0, min(int(x2), w - 1))
    y2 = max(0, min(int(y2), h - 1))

    if x2 <= x1 or y2 <= y1:
        return None

    return frame[y1:y2, x1:x2]


def extract_embedding(frame, x1, y1, x2, y2):
    crop = crop_bbox(frame, x1, y1, x2, y2)

    if crop is None or crop.size == 0:
        return None

    crop = cv2.resize(crop, (64, 128))

    hist_b = cv2.calcHist([crop], [0], None, [16], [0, 256])
    hist_g = cv2.calcHist([crop], [1], None, [16], [0, 256])
    hist_r = cv2.calcHist([crop], [2], None, [16], [0, 256])

    embedding = np.concatenate([hist_b, hist_g, hist_r]).flatten()

    norm = np.linalg.norm(embedding)
    if norm == 0:
        return None

    embedding = embedding / norm

    final_embedding = np.zeros(512, dtype=np.float32)
    final_embedding[:len(embedding)] = embedding

    return final_embedding.tolist()