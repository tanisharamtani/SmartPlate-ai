import glob
import os
import cv2
from ultralytics import YOLO

# Find the first image inside test_images
images = [f for f in glob.glob("test_images/*")
          if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))]

if not images:
    print("No image found in test_images!")
    raise SystemExit

path = images[0]
print("Reading:", path)

img = cv2.imread(path)

# Load the plate detector and run it
model = YOLO("models/plate_detector.pt")
results = model(img, conf=0.25)

os.makedirs("outputs", exist_ok=True)

found = 0
for box in results[0].boxes:
    x1, y1, x2, y2 = map(int, box.xyxy[0])
    conf = float(box.conf[0])
    found += 1
    print(f"Plate {found}: confidence {conf:.2f}, position ({x1},{y1}) to ({x2},{y2})")

    # Save the cropped plate
    crop = img[y1:y2, x1:x2]
    cv2.imwrite(f"outputs/plate_crop_{found}.jpg", crop)

    # Draw a green box on the full image
    cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 3)

cv2.imwrite("outputs/detected.jpg", img)
print(f"Done! Found {found} plate(s). Check the 'outputs' folder.")