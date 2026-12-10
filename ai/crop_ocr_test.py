import cv2
import easyocr

img = cv2.imread("outputs/plate_crop_1.jpg")

reader = easyocr.Reader(["en"], gpu=False)

# Only allow capital letters and digits (plates never have anything else)
results = reader.readtext(img, allowlist="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")

print("--- OCR on cropped plate ---")
for box, text, confidence in results:
    print(f"Text: {text}   |   Confidence: {confidence:.2f}")