"""Read a hand only when the camera mode is explicitly selected."""

from pathlib import Path
from math import dist


class Camera:
    def __init__(self, device, side="qualquer"):
        import cv2
        import mediapipe as mp

        self.cv2 = cv2
        self.mp = mp
        self.side = side
        path = Path("modelos/mao.task")
        if not path.is_file():
            raise ValueError("Instale modelos/mao.task, conforme o README.")
        self.reader = mp.tasks.vision.HandLandmarker.create_from_options(
            mp.tasks.vision.HandLandmarkerOptions(
                base_options=mp.tasks.BaseOptions(model_asset_buffer=path.read_bytes()),
                num_hands=2,
                min_hand_detection_confidence=0.60,
            )
        )
        self.capture = cv2.VideoCapture(device)
        if not self.capture.isOpened():
            self.close()
            raise ValueError("Câmera indisponível. Confira o índice e as permissões.")

    def close(self):
        self.capture.release()
        self.reader.close()

    def read(self):
        ok, frame = self.capture.read()
        if not ok:
            raise RuntimeError("A câmera deixou de responder.")
        rgb = self.cv2.cvtColor(self.cv2.flip(frame, 1), self.cv2.COLOR_BGR2RGB)
        result = self.reader.detect(
            self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=rgb)
        )
        for points, label in zip(result.hand_landmarks, result.handedness):
            side = "direita" if label[0].category_name == "Right" else "esquerda"
            if self.side not in ("qualquer", side):
                continue
            if self.side == "qualquer":
                self.side = side
            data = classify(points, rgb.shape[1], rgb.shape[0])
            if data:
                return data, rgb
        return {"pose": "ausente", "presente": False, "confianca": 0.0}, rgb


def classify(points, width, height):
    coords = [(p.x * width, p.y * height) for p in points]
    base = dist(coords[5], coords[17])
    if base < 5:
        return None
    pinch = dist(coords[4], coords[8]) / base
    fingers = [points[k].y < points[k - 2].y for k in (8, 12, 16, 20)]
    if not any(fingers):
        delta = points[4].y - points[5].y
        if points[4].y > points[0].y + 0.03:
            pose = "polegar_baixo"
        elif delta < -0.05:
            pose = "polegar_cima"
        else:
            pose = "punho"
    elif pinch <= 0.25:
        pose = "pinca"
    elif all(fingers):
        pose = "palma"
    elif fingers == [True, True, False, False]:
        pose = "dois"
    elif fingers == [True, False, False, False]:
        pose = "indicador"
    else:
        pose = "neutra"
    point = points[9] if pose == "palma" else points[8]
    return {
        "pose": pose,
        "presente": True,
        "x": point.x,
        "y": point.y,
        "pinca": pinch,
        "confianca": 1.0,
    }
