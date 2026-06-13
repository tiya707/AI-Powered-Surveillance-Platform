import cv2
from ultralytics import YOLO

VIDEO_PATH = "real_test_video.mp4"

model = YOLO("yolov8n.pt")

cap = cv2.VideoCapture(VIDEO_PATH)

ret, frame = cap.read()
cap.release()

if not ret:
    print("Could not read frame")
else:
    results = model(frame)
    print("YOLO ran successfully")
    for box in results[0].boxes:
        print("Class ID:", int(box.cls[0]))
        print("Confidence:", float(box.conf[0]))
        print("XYXY:", box.xyxy[0].tolist())
        print("-----")