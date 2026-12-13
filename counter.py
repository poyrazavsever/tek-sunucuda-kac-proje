"""Shared, server-authoritative counter for the Sunucu Nedir demo."""
import os
import socket
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import qrcode
from flask import Flask, jsonify, render_template, request
from waitress import serve

app = Flask(__name__)
storage = Path(os.getenv("DATA_DIR", "data"))
storage.mkdir(parents=True, exist_ok=True)
database = storage / "counter.db"
with closing(sqlite3.connect(database)) as db:
    db.execute("CREATE TABLE IF NOT EXISTS counter (id INTEGER PRIMARY KEY, value INTEGER NOT NULL)")
    db.execute("INSERT OR IGNORE INTO counter VALUES (1, 0)")
    db.commit()


@app.after_request
def no_cache(response):
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/")
def home():
    return render_template("index.html", label=os.getenv("LABEL", "Yerel ağ"))


@app.route("/api/count", methods=["GET", "POST"])
def count():
    with closing(sqlite3.connect(database, timeout=5)) as db, db:
        if request.method == "POST":
            db.execute("UPDATE counter SET value = value + 1 WHERE id = 1")
        value = db.execute("SELECT value FROM counter WHERE id = 1").fetchone()[0]
    stamp = datetime.now(ZoneInfo("Europe/Istanbul")).strftime("%H:%M:%S")
    action = "ARTIR" if request.method == "POST" else "OKU"
    print(f"{stamp}  {action:5}  →  {value}", flush=True)
    return jsonify(value=value, time=stamp)


def local_url(port):
    address = os.getenv("LAN_IP")
    if not address:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            try:
                sock.connect(("192.0.2.1", 80))
                address = sock.getsockname()[0]
            except OSError:
                address = "127.0.0.1"
    return f"http://{address}:{port}"


if __name__ == "__main__":
    port = int(os.getenv("PORT", "3030"))
    if os.getenv("SHOW_QR", "1") == "1":
        url = local_url(port)
        code = qrcode.QRCode(border=3)
        code.add_data(url)
        code.print_ascii(invert=True)
        print(f"Telefon • {url}     Bilgisayar • http://localhost:{port}", flush=True)
    serve(app, host=os.getenv("HOST", "0.0.0.0"), port=port)
