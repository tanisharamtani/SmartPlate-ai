import os
import sqlite3
import uuid
from datetime import datetime

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

import ai_adapter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
DB_PATH = os.path.join(BASE_DIR, "smartplate.db")
ALLOWED = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

os.makedirs(UPLOAD_DIR, exist_ok=True)
app = Flask(__name__)
CORS(app)


def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                plate TEXT NOT NULL,
                confidence REAL NOT NULL,
                image TEXT NOT NULL,
                created_at TEXT NOT NULL
            )"""
        )


def to_json(row):
    return {
        "id": row["id"],
        "plate": row["plate"],
        "conf": round(row["confidence"] * 100),
        "time": row["created_at"],
        "img": f"{request.host_url}uploads/{row['image']}",
    }


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "mock_ai": ai_adapter.USE_MOCK_AI})


@app.post("/api/detect")
def detect():
    file = request.files.get("file")
    if file is None or file.filename == "":
        return jsonify({"error": "No file uploaded"}), 400

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED:
        return jsonify({"error": "Only image files are supported (jpg, png, webp, bmp)"}), 400

    name = f"{uuid.uuid4().hex}{ext}"
    path = os.path.join(UPLOAD_DIR, name)
    file.save(path)

    try:
        result = ai_adapter.detect(path)
    except Exception as exc:  # AI module failed
        os.remove(path)
        return jsonify({"error": f"AI model error: {exc}"}), 500

    plate = result.get("plate")
    if not plate:
        os.remove(path)
        note = result.get("note") or "No valid number plate found"
        return jsonify({"detected": False, "error": f"{note}. Try a clearer photo of the vehicle."}), 200

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    with db() as conn:
        cur = conn.execute(
            "INSERT INTO detections (plate, confidence, image, created_at) VALUES (?, ?, ?, ?)",
            (plate, float(result.get("confidence", 0)), name, now),
        )
        row = conn.execute("SELECT * FROM detections WHERE id = ?", (cur.lastrowid,)).fetchone()
    return jsonify({"detected": True, **to_json(row)})


@app.get("/api/history")
def history():
    with db() as conn:
        rows = conn.execute("SELECT * FROM detections ORDER BY id DESC").fetchall()
    return jsonify([to_json(r) for r in rows])


@app.delete("/api/history/<int:item_id>")
def delete_one(item_id):
    with db() as conn:
        row = conn.execute("SELECT image FROM detections WHERE id = ?", (item_id,)).fetchone()
        conn.execute("DELETE FROM detections WHERE id = ?", (item_id,))
    if row:
        try:
            os.remove(os.path.join(UPLOAD_DIR, row["image"]))
        except OSError:
            pass
    return jsonify({"deleted": item_id})


@app.delete("/api/history")
def delete_all():
    with db() as conn:
        rows = conn.execute("SELECT image FROM detections").fetchall()
        conn.execute("DELETE FROM detections")
    for r in rows:
        try:
            os.remove(os.path.join(UPLOAD_DIR, r["image"]))
        except OSError:
            pass
    return jsonify({"deleted": "all"})


@app.get("/uploads/<path:name>")
def uploads(name):
    return send_from_directory(UPLOAD_DIR, name)


init_db()

if __name__ == "__main__":
    ai_adapter.load()  # load the AI models before accepting requests
    app.run(host="0.0.0.0", port=8000, debug=False, threaded=True)
