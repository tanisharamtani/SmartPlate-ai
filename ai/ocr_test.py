import glob
import cv2
import easyocr

# Find the first image inside test_images
images = [f for f in glob.glob("test_images/*")
          if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))]

if not images:
    print("No image found in test_images!")
    raise SystemExit

path = images[0]
print("Reading:", path)

img = cv2.imread(path)

reader = easyocr.Reader(["en"], gpu=False)
results = reader.readtext(img)

print("--- OCR results ---")
for box, text, confidence in results:
    print(f"Text: {text}   |   Confidence: {confidence:.2f}")