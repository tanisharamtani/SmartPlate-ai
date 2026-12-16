"""
Bridge between the backend and the AI module (ai/plate_reader.py).

The backend calls detect(image_path) and gets back a dict:
    {"plate": "MH47BP8265", "confidence": 0.91}
or  {"plate": None, "confidence": 0.0, "note": "..."}   when no valid plate is found.

Set the environment variable USE_MOCK_AI=1 to skip the AI and return a fake
plate (only for testing the website without the models).
"""
import os
import sys
import threading
from contextlib import contextmanager

USE_MOCK_AI = os.environ.get("USE_MOCK_AI", "0") == "1"

AI_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "ai"))

_lock = threading.Lock()  # the AI code uses relative paths, so run one image at a time
_read_plate = None


@contextmanager
def _in_ai_dir():
    """plate_reader.py loads 'models/plate_detector.pt' and writes to 'outputs/',
    so it must run with the ai/ folder as the working directory."""
    old = os.getcwd()
    os.chdir(AI_DIR)
    try:
        yield
    finally:
        os.chdir(old)


def load():
    """Load the AI models once (slow, so we do it at server start)."""
    global _read_plate
    if USE_MOCK_AI or _read_plate is not None:
        return
    if AI_DIR not in sys.path:
        sys.path.insert(0, AI_DIR)
    print("Loading AI models... the first start can take a few minutes.")
    with _lock, _in_ai_dir():
        from plate_reader import read_plate
    _read_plate = read_plate
    print("AI models ready.")


def detect(image_path):
    if USE_MOCK_AI:
        return {"plate": "DL 8C AX 7321", "confidence": 0.94}

    load()
    image_path = os.path.abspath(image_path)
    with _lock, _in_ai_dir():
        result = _read_plate(image_path)

    if not result.get("valid") or not result.get("plate"):
        return {
            "plate": None,
            "confidence": 0.0,
            "note": result.get("note") or "No valid number plate found",
        }

    # Confidence = average of the plate-detection score and the OCR score
    parts = [float(result.get("detection_conf") or 0.0)]
    if (result.get("confidence") or 0) > 0:
        parts.append(float(result["confidence"]))
    return {
        "plate": result["plate"],
        "confidence": sum(parts) / len(parts),
        "source": result.get("source"),
    }
