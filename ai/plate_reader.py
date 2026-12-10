import cv2
import easyocr
from ultralytics import YOLO

from plate_rules import clean_plate

# Load the models ONCE (loading is slow, so we don't repeat it per image)
detector = YOLO("models/plate_detector.pt")
reader = easyocr.Reader(["en"], gpu=False)

ALLOWED = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"


def read_plate(image_path):
    """Takes an image path, returns a dict with the plate result."""
    img = cv2.imread(image_path)
    if img is None:
        return {"plate": None, "valid": False, "confidence": 0.0,
                "raw_text": "", "crop": None, "note": "could not open image"}

    # Step 1: find the plate with YOLO (take the most confident one)
    detections = detector(img, conf=0.25, verbose=False)[0].boxes
    if len(detections) == 0:
        return {"plate": None, "valid": False, "confidence": 0.0,
                "raw_text": "", "crop": None, "note": "no plate found"}

    best = max(detections, key=lambda b: float(b.conf[0]))
    x1, y1, x2, y2 = map(int, best.xyxy[0])
    crop = img[y1:y2, x1:x2]

    # Step 2: clean the crop (cut the IND strip, enlarge, boost contrast)
    h, w = crop.shape[:2]
    cleaned = crop[:, int(w * 0.10):]
    cleaned = cv2.resize(cleaned, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    gray = cv2.cvtColor(cleaned, cv2.COLOR_BGR2GRAY)
    gray = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gray)

    # Step 3: read the text with OCR
    results = reader.readtext(gray, allowlist=ALLOWED)
    if not results:
        return {"plate": None, "valid": False, "confidence": 0.0,
                "raw_text": "", "crop": crop, "note": "OCR found no text"}

    raw_text = "".join(text for _, text, _ in results)
    confidence = sum(c for _, _, c in results) / len(results)

    # Step 4: apply the Indian plate rules
    checked = clean_plate(raw_text)

    return {
        "plate": checked["plate"],
        "valid": checked["valid"],
        "confidence": round(float(confidence), 2),
        "raw_text": raw_text,
        "crop": crop,
        "note": checked["note"],
    }


if __name__ == "__main__":
    result = read_plate("test_images/HSRP_36b2d5fb5d.jpeg")
    print("Plate:      ", result["plate"])
    print("Valid:      ", result["valid"])
    print("Confidence: ", result["confidence"])
    print("Raw OCR:    ", result["raw_text"])