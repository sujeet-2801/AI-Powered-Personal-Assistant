from __future__ import annotations

from datetime import datetime
from pathlib import Path

try:
    import cv2
except ImportError:  # pragma: no cover
    cv2 = None


class CameraCapture:
    def __init__(self, save_dir: str | Path | None = None):
        self.save_dir = Path(save_dir) if save_dir else Path(__file__).resolve().parents[1] / "data" / "camera"
        self.save_dir.mkdir(parents=True, exist_ok=True)
        self.enabled = cv2 is not None

    def capture(self, label: str = "capture"):
        if cv2 is None:
            return "Camera capture is unavailable because OpenCV is not installed."

        camera = cv2.VideoCapture(0)
        if not camera.isOpened():
            return "No webcam was detected or camera access was denied."

        try:
            result, frame = camera.read()
            if not result or frame is None:
                return "The camera did not return an image."

            filename = self.save_dir / f"{label}_{datetime.now():%Y%m%d_%H%M%S}.png"
            success = cv2.imwrite(str(filename), frame)
            if not success:
                return "The image could not be saved to disk."
            return f"Camera captured successfully and saved to {filename}."
        finally:
            camera.release()
