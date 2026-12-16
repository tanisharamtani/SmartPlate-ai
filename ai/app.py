import hashlib
import math
import os
import sqlite3
import tempfile
from datetime import datetime
from difflib import SequenceMatcher

import cv2
import pandas as pd
import streamlit as st

from plate_reader import read_plate   # loads YOLO + both OCR engines (once)

DB_FILE = "smartplate.db"
RATE_PER_HOUR = 20          # rupees per hour (parking fee)
NEAR_MATCH = 0.80           # similarity needed to suggest a registered plate


def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""CREATE TABLE IF NOT EXISTS registered_vehicles (
        plate TEXT PRIMARY KEY, owner TEXT, vehicle_type TEXT, status TEXT)""")
    conn.execute("""CREATE TABLE IF NOT EXISTS vehicle_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT, plate TEXT, action TEXT,
        time TEXT, decision TEXT, fee REAL, needs_review INTEGER)""")
    count = conn.execute("SELECT COUNT(*) FROM registered_vehicles").fetchone()[0]
    if count == 0:   # demo data so the first run isn't empty
        conn.executemany("INSERT INTO registered_vehicles VALUES (?,?,?,?)", [
            ("MP07CK5752", "Demo Student", "Car", "allowed"),
            ("MP07ZC5144", "Demo Staff", "Car", "allowed"),
            ("MP07MV9581", "Blocked Visitor", "Car", "blocked"),
        ])
    conn.commit()
    return conn


def lookup(conn, plate):
    """Returns (decision, matched_plate, owner)."""
    row = conn.execute("SELECT plate, owner, status FROM registered_vehicles WHERE plate=?",
                       (plate,)).fetchone()
    if row:
        if row[2] == "blocked":
            return "BLOCKED", row[0], row[1]
        return "ALLOWED", row[0], row[1]

    best, best_score = None, 0.0
    for p, owner, status in conn.execute(
            "SELECT plate, owner, status FROM registered_vehicles"):
        score = SequenceMatcher(None, plate, p).ratio()
        if score > best_score:
            best, best_score = (p, owner), score
    if best and best_score >= NEAR_MATCH:
        return "POSSIBLE MATCH", best[0], best[1]
    return "UNKNOWN", None, None


def calc_fee(conn, plate, now):
    """On EXIT: find the last ENTRY and charge per started hour."""
    last = conn.execute("SELECT action, time FROM vehicle_logs WHERE plate=? "
                        "ORDER BY id DESC LIMIT 1", (plate,)).fetchone()
    if not last or last[0] != "ENTRY":
        return 0.0, None
    entered = datetime.fromisoformat(last[1])
    minutes = (now - entered).total_seconds() / 60
    hours = max(1, math.ceil(minutes / 60))
    return float(hours * RATE_PER_HOUR), minutes


# ---- UI ----
st.set_page_config(page_title="SmartPlate-ai", page_icon="🚗", layout="wide")
st.title("🚗 SmartPlate-ai: Smart Gate & Parking System")

conn = get_db()
tab_scan, tab_history, tab_vehicles = st.tabs(
    ["📷 Scan a vehicle", "📊 History & analytics", "📋 Registered vehicles"])

with tab_scan:
    action = st.radio("Gate action", ["ENTRY", "EXIT"], horizontal=True)
    source = st.radio("Input source", ["Upload photo", "Live camera (webcam / phone camera)"],
                      horizontal=True)
    if source == "Upload photo":
        upload = st.file_uploader("Upload a vehicle photo", type=["jpg", "jpeg", "png", "webp"])
    else:
        upload = st.camera_input("Point the camera at the number plate, then press Take Photo")

    if upload is not None:
        file_key = hashlib.md5(upload.getvalue()).hexdigest()
        if st.session_state.get("file_key") != file_key:
            suffix = os.path.splitext(upload.name)[1] or ".jpg"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(upload.getbuffer())
            with st.spinner("AI is reading the plate..."):
                st.session_state["result"] = read_plate(tmp.name)
            st.session_state["file_key"] = file_key

        result = st.session_state["result"]
        left, right = st.columns(2)
        left.image(upload, caption="Input photo")
        if result["crop"] is not None:
            right.image(cv2.cvtColor(result["crop"], cv2.COLOR_BGR2RGB),
                        caption="Detected plate")
        else:
            right.warning(result["note"] or "No plate found")

        needs_review = (not result["valid"]) or result["detection_conf"] < 0.5
        st.write(f"**AI read:** `{result['plate']}`  |  format valid: "
                 f"**{result['valid']}**  |  detection confidence: **{result['detection_conf']}**")
        if needs_review:
            st.warning("⚠️ Needs review: please check the plate number below.")

        plate = st.text_input("Confirm plate number (edit if the AI is wrong)",
                              value=result["plate"] or "").strip().upper()

        if plate:
            decision, matched, owner = lookup(conn, plate)
            if decision == "ALLOWED":
                st.success(f"✅ ALLOWED: registered to {owner}")
            elif decision == "BLOCKED":
                st.error(f"🚨 ALERT: {matched} is BLOCKED ({owner})")
            elif decision == "POSSIBLE MATCH":
                st.warning(f"🤔 Not registered, but very close to {matched} ({owner}). "
                           f"Correct the plate above if that's the vehicle.")
            else:
                st.error("🚨 ALERT: unknown / unregistered vehicle")

            if st.button(f"Log {action}"):
                now = datetime.now()
                fee, minutes = (0.0, None)
                if action == "EXIT":
                    fee, minutes = calc_fee(conn, plate, now)
                conn.execute("INSERT INTO vehicle_logs (plate, action, time, decision, "
                             "fee, needs_review) VALUES (?,?,?,?,?,?)",
                             (plate, action, now.isoformat(timespec="seconds"),
                              decision, fee, int(needs_review)))
                conn.commit()
                if action == "EXIT" and minutes is not None:
                    st.info(f"Stayed {minutes:.0f} min. Parking fee: ₹{fee:.0f}")
                else:
                    st.info(f"{action} logged for {plate}")

with tab_history:
    logs = pd.read_sql_query("SELECT * FROM vehicle_logs ORDER BY id DESC", conn)
    if logs.empty:
        st.info("No logs yet. Scan a vehicle first.")
    else:
        query = st.text_input("Search plate")
        shown = logs[logs["plate"].str.contains(query.upper())] if query else logs
        st.dataframe(shown)
        st.download_button("Download CSV", shown.to_csv(index=False), "vehicle_logs.csv")

        logs["hour"] = pd.to_datetime(logs["time"]).dt.hour
        st.subheader("Traffic by hour of day")
        st.bar_chart(logs.groupby("hour").size())
        c1, c2, c3 = st.columns(3)
        c1.metric("Total scans", len(logs))
        c2.metric("Alerts", int(logs["decision"].isin(["BLOCKED", "UNKNOWN"]).sum()))
        c3.metric("Fees collected (₹)", int(logs["fee"].sum()))

with tab_vehicles:
    st.subheader("Register a vehicle")
    with st.form("register"):
        new_plate = st.text_input("Plate number").strip().upper()
        owner = st.text_input("Owner")
        vtype = st.selectbox("Type", ["Car", "Bike", "Other"])
        status = st.selectbox("Status", ["allowed", "blocked"])
        if st.form_submit_button("Save") and new_plate:
            conn.execute("INSERT OR REPLACE INTO registered_vehicles VALUES (?,?,?,?)",
                         (new_plate, owner, vtype, status))
            conn.commit()
            st.success(f"Saved {new_plate}")
    st.dataframe(pd.read_sql_query("SELECT * FROM registered_vehicles", conn))