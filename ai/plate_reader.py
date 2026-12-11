import os
import re

import cv2
import easyocr
import numpy as np
from fast_plate_ocr import LicensePlateRecognizer
from ultralytics import YOLO

from plate_rules import clean_plate

# Load the models ONCE (loading is slow, so we don't repeat it per image)
detector = YOLO("models/plate_detector.pt")
reader = easyocr.Reader(["en"], gpu=False)
plate_ocr = LicensePlateRecognizer("cct-s-v2-global-model")

ALLOWED = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
CUTS = [0.0, 0.10]                 # without / with the left "IND" strip removed
ANGLES = [0, -8, 8, -16, 16]       # tilt corrections to try
TARGET_HEIGHT = 300                # resize every plate to this height

os.makedirs("outputs", exist_ok=True)


def rotate(img, angle):
    if angle == 0:
        return img
    h, w = img.shape[:2]
    m = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
    cos, sin = abs(m[0, 0]), abs(m[0, 1])
    new_w = int(h * sin + w * cos)
    new_h = int(h * cos + w * sin)
    m[0, 2] += new_w / 2 - w / 2
    m[1, 2] += new_h / 2 - h / 2
    return cv2.warpAffine(img, m, (new_w, new_h), flags=cv2.INTER_CUBIC,
                          borderMode=cv2.BORDER_REPLICATE)


def prepare(crop, cut, angle):
    """Make one cleaned-up version of the plate image for EasyOCR."""
    img = crop
    if cut > 0:
        img = img[:, int(img.shape[1] * cut):]

    scale = TARGET_HEIGHT / img.shape[0]
    interp = cv2.INTER_CUBIC if scale > 1 else cv2.INTER_AREA
    img = cv2.resize(img, None, fx=scale, fy=scale, interpolation=interp)
    img = rotate(img, angle)

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    if np.median(gray) < 100:          # dark plate with light letters -> flip it
        gray = cv2.bitwise_not(gray)
    return cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gray)


def best_candidate(raw):
    """Search the OCR text for the part that looks most like a real plate."""
    text = re.sub(r"[^A-Z0-9]", "", raw.upper())
    options = []
    for size in (10, 9):
        for i in range(len(text) - size + 1):
            window = text[i:i + size]
            result = clean_plate(window)
            if result["valid"]:
                changes = sum(a != b for a, b in zip(window, result["plate"]))
                options.append((changes, -size, i, result["plate"]))
    if options:
        changes, _, _, plate = min(options)
        return {"plate": plate, "valid": True, "changes": changes}
    return {"plate": text, "valid": False, "changes": 0}


def read_with_easyocr(crop):
    """Engine 1: EasyOCR, trying several cleaned-up versions of the plate."""
    best = None
    for cut in CUTS:
        for angle in ANGLES:
            gray = prepare(crop, cut, angle)
            results = reader.readtext(gray, allowlist=ALLOWED)
            if not results:
                continue

            results = sorted(results, key=lambda r: np.mean([p[0] for p in r[0]]))
            raw_text = "".join(text for _, text, _ in results)
            confidence = sum(c for _, _, c in results) / len(results)
            cand = best_candidate(raw_text)

            score = (2 if cand["valid"] else 0) + confidence - 0.15 * cand["changes"]
            if best is None or score > best["score"]:
                best = {"score": score, "plate": cand["plate"], "valid": cand["valid"],
                        "confidence": round(float(confidence), 2), "raw_text": raw_text}
    return best


def read_with_plate_ocr(img, box):
    """Engine 2: fast-plate-ocr, on a slightly padded crop."""
    x1, y1, x2, y2 = box
    pad_x = int((x2 - x1) * 0.08)
    pad_y = int((y2 - y1) * 0.15)
    H, W = img.shape[:2]
    padded = img[max(0, y1 - pad_y):min(H, y2 + pad_y),
                 max(0, x1 - pad_x):min(W, x2 + pad_x)]

    cv2.imwrite("outputs/tmp_crop.jpg", padded)
    pred = plate_ocr.run("outputs/tmp_crop.jpg")[0]
    raw = getattr(pred, "plate", str(pred))
    raw = re.sub(r"[^A-Z0-9]", "", raw.upper())

    cleaned = clean_plate(raw)
    return {"plate": cleaned["plate"], "valid": cleaned["valid"], "raw_text": raw}


def read_plate(image_path):
    """Takes an image path, returns a dict with the plate result."""
    empty = {"plate": None, "valid": False, "confidence": 0.0, "raw_text": "",
             "crop": None, "source": "", "detection_conf": 0.0, "note": ""}

    img = cv2.imread(image_path)
    if img is None:
        return {**empty, "note": "could not open image"}

    # Step 1: find the plate with YOLO (take the most confident one)
    detections = detector(img, conf=0.25, verbose=False)[0].boxes
    if len(detections) == 0:
        return {**empty, "note": "no plate found"}

    top = max(detections, key=lambda b: float(b.conf[0]))
    x1, y1, x2, y2 = map(int, top.xyxy[0])
    crop = img[y1:y2, x1:x2]
    det_conf = round(float(top.conf[0]), 2)

    # Step 2: read the plate with BOTH engines
    easy = read_with_easyocr(crop)
    fast = read_with_plate_ocr(img, (x1, y1, x2, y2))

    # Step 3: keep only valid reads; prefer the longer plate, tie -> fast-plate-ocr
    candidates = []
    if fast["valid"]:
        candidates.append(("fast-plate-ocr", fast["plate"]))
    if easy and easy["valid"]:
        candidates.append(("easyocr", easy["plate"]))

    easy_conf = easy["confidence"] if easy else 0.0

    if candidates:
        source, plate = max(candidates, key=lambda c: len(c[1]))
        raw = fast["raw_text"] if source == "fast-plate-ocr" else easy["raw_text"]
        return {"plate": plate, "valid": True, "confidence": easy_conf,
                "raw_text": raw, "crop": crop, "source": source,
                "detection_conf": det_conf, "note": ""}

    # Neither engine produced a valid plate: return the best guess, flagged invalid
    guess = easy["plate"] if easy else fast["plate"]
    raw = easy["raw_text"] if easy else fast["raw_text"]
    return {"plate": guess, "valid": False, "confidence": easy_conf,
            "raw_text": raw, "crop": crop, "source": "none",
            "detection_conf": det_conf, "note": "no valid plate format"}


if __name__ == "__main__":
    result = read_plate("test_images/MH47BP8265.jpeg")
    print("Plate:      ", result["plate"])
    print("Valid:      ", result["valid"])
    print("Source:     ", result["source"])
    print("Detection:  ", result["detection_conf"])
    print("Raw OCR:    ", result["raw_text"])