"""
Weed/crop detector abstraction.

The rest of the app depends on the `Detector` interface, NOT on a specific model.
That lets the whole pipeline run end-to-end today with `MockDetector`, and swap
in the real `YoloDetector` once you have trained weights — no other code changes.
"""
from __future__ import annotations

import os
import random
from typing import Protocol

from app.core.spray_map import Detection


class Detector(Protocol):
    def predict(self, image_bytes: bytes, width: int, height: int) -> list[Detection]:
        ...


class MockDetector:
    """Deterministic fake detector so the app is demoable without a trained model.

    Scatters a few 'weed' boxes (and labels the rest of the field 'crop') based on
    a seed derived from the image bytes, so the same image always yields the same
    result.
    """

    def __init__(self, n_weeds: int = 6, box_frac: float = 0.06):
        self.n_weeds = n_weeds
        self.box_frac = box_frac

    def predict(self, image_bytes: bytes, width: int, height: int) -> list[Detection]:
        rng = random.Random(len(image_bytes) ^ (sum(image_bytes[:512]) << 1))
        bw, bh = width * self.box_frac, height * self.box_frac
        dets: list[Detection] = []
        for _ in range(self.n_weeds):
            x1 = rng.uniform(0, width - bw)
            y1 = rng.uniform(0, height - bh)
            dets.append(Detection("weed", x1, y1, x1 + bw, y1 + bh,
                                   confidence=rng.uniform(0.5, 0.95)))
        return dets


class YoloDetector:
    """Real detector backed by Ultralytics YOLOv8.

    `ultralytics` is imported lazily so the backend can boot (and the mock path can
    run) on machines where torch/ultralytics are not installed.
    """

    def __init__(self, weights_path: str, conf: float = 0.25):
        self.weights_path = weights_path
        self.conf = conf
        self._model = None

    def _load(self):
        if self._model is None:
            from ultralytics import YOLO  # lazy, heavy import
            self._model = YOLO(self.weights_path)
        return self._model

    def predict(self, image_bytes: bytes, width: int, height: int) -> list[Detection]:
        import io

        from PIL import Image  # lazy

        model = self._load()
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        results = model.predict(img, conf=self.conf, verbose=False)
        dets: list[Detection] = []
        for r in results:
            names = r.names
            for box in r.boxes:
                cls_id = int(box.cls[0])
                label = names.get(cls_id, str(cls_id))
                x1, y1, x2, y2 = (float(v) for v in box.xyxy[0])
                dets.append(Detection(label, x1, y1, x2, y2, float(box.conf[0])))
        return dets


def get_detector() -> Detector:
    """Factory selected by env vars.

    DETECTOR=mock (default) | yolo
    YOLO_WEIGHTS=/path/to/best.pt   (required when DETECTOR=yolo)
    """
    kind = os.getenv("DETECTOR", "mock").lower()
    if kind == "yolo":
        weights = os.getenv("YOLO_WEIGHTS", "ml/weights/best.pt")
        return YoloDetector(weights, conf=float(os.getenv("YOLO_CONF", "0.25")))
    return MockDetector()
