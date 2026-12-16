import csv
import glob
import os
import re
import sys
from difflib import SequenceMatcher

from plate_reader import read_plate

os.makedirs("outputs", exist_ok=True)

folder = sys.argv[1] if len(sys.argv) > 1 else "test_images"
files = sorted(f for f in glob.glob(f"{folder}/*")
               if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")))

rows = []
exact = 0
char_total = 0.0

print(f"\nTesting {len(files)} images...\n")

for path in files:
    name = os.path.splitext(os.path.basename(path))[0]
    truth = re.sub(r"_\d+$", "", name).upper()   # MH12DE1433_2 -> MH12DE1433

    result = read_plate(path)
    pred = result["plate"] or ""

    is_exact = pred == truth
    char_score = SequenceMatcher(None, truth, pred).ratio()

    exact += is_exact
    char_total += char_score

    rows.append([truth, pred, result["raw_text"], result["confidence"],
                 result["valid"], is_exact, round(char_score, 2), result["note"]])

    mark = "OK  " if is_exact else "FAIL"
    print(f"{mark} | real: {truth:<12} | read: {pred:<12} | conf: {result['confidence']}")

n = len(files)
print("\n" + "=" * 50)
print(f"Exact matches:      {exact}/{n}  ({100 * exact / n:.0f}%)")
print(f"Character accuracy: {100 * char_total / n:.0f}%")
print("=" * 50)

with open(f"outputs/results_{folder}.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["truth", "predicted", "raw_ocr", "confidence",
                     "valid", "exact_match", "char_score", "note"])
    writer.writerows(rows)
print(f"Details saved to outputs/results_{folder}.csv")