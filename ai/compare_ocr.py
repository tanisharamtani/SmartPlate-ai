import glob
import os
import re

import cv2
from fast_plate_ocr import LicensePlateRecognizer

from plate_reader import detector   # reuse your YOLO plate detector
from plate_rules import clean_plate

ocr = LicensePlateRecognizer("cct-s-v2-global-model")
os.makedirs("outputs", exist_ok=True)

files = sorted(f for f in glob.glob("test_images/*")
               if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")))

exact = 0
print(f"\nTesting fast-plate-ocr on {len(files)} images...\n")

for path in files:
    name = os.path.splitext(os.path.basename(path))[0]
    truth = re.sub(r"_\d+$", "", name).upper()

    img = cv2.imread(path)
    boxes = detector(img, conf=0.25, verbose=False)[0].boxes
    if len(boxes) == 0:
        print(f"FAIL | real: {truth:<12} | no plate found")
        continue

    top = max(boxes, key=lambda b: float(b.conf[0]))
    x1, y1, x2, y2 = map(int, top.xyxy[0])
    pad_x = int((x2 - x1) * 0.08)
    pad_y = int((y2 - y1) * 0.15)
    H, W = img.shape[:2]
    cx1, cy1 = max(0, x1 - pad_x), max(0, y1 - pad_y)
    cx2, cy2 = min(W, x2 + pad_x), min(H, y2 + pad_y)
    cv2.imwrite("outputs/tmp_crop.jpg", img[cy1:cy2, cx1:cx2])

    pred = ocr.run("outputs/tmp_crop.jpg")[0]
    pred = getattr(pred, "plate", str(pred))   # get the text out of the result object
    pred = re.sub(r"[^A-Z0-9]", "", pred.upper())   # remove padding characters
    pred = clean_plate(pred)["plate"]               # fix O/0 style mix-ups

    ok = pred == truth
    exact += ok
    print(f"{'OK  ' if ok else 'FAIL'} | real: {truth:<12} | read: {pred}")

print("\n" + "=" * 50)
print(f"fast-plate-ocr exact matches: {exact}/{len(files)}")
print("EasyOCR pipeline (for comparison): 4/9")
print("=" * 50)