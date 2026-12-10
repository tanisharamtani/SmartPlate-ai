import cv2
import easyocr

img = cv2.imread("outputs/plate_crop_1.jpg")
h, w = img.shape[:2]

# 1. Cut off the blue "IND" strip on the left (about 10% of the width)
img = img[:, int(w * 0.10):]

# 2. Enlarge 3x so the characters are bigger
img = cv2.resize(img, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)

# 3. Grayscale + boost contrast
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
clean = clahe.apply(gray)

cv2.imwrite("outputs/plate_clean.jpg", clean)

reader = easyocr.Reader(["en"], gpu=False)
results = reader.readtext(clean, allowlist="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")

print("--- OCR on cleaned plate ---")
for box, text, confidence in results:
    print(f"Text: {text}   |   Confidence: {confidence:.2f}")