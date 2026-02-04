from ultralytics import YOLO

class YOLOFaceDetector:
    def __init__(self, model_path):
        self.model = YOLO(model_path)

    def detect(self, frame, conf=0.4):
        faces = []
        results = self.model(frame, conf=conf, verbose=False)

        for r in results:
            if r.boxes is None:
                continue

            for box in r.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                faces.append({
                    "bbox": (x1, y1, x2, y2)
                })

        return faces
