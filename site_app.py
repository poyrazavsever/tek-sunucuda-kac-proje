"""Each instance of this module runs one project."""
import os
import sqlite3
from contextlib import closing
from io import BytesIO
from pathlib import Path

from flask import Flask, render_template, request, send_file
from PIL import Image
from waitress import serve

project = int(os.environ["PROJECT"])
photo = Path("static/roket.jpg")
app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = 4096


@app.get("/")
def page():
    return render_template("site.html", project=project)


@app.get("/image")
def image():
    if project in (1, 4):
        return send_file(photo, conditional=False)
    if project != 5:
        return "", 404
    result = BytesIO()
    with Image.open(photo) as source:
        height = round(source.height * 300 / source.width)
        source.resize((300, height), Image.Resampling.LANCZOS).save(result, "JPEG", quality=88)
    return result.getvalue(), 200, {"Content-Type": "image/jpeg"}


@app.route("/notes", methods=["GET", "POST"])
def notes():
    if project != 3:
        return "", 404
    with closing(sqlite3.connect("data/notes.sqlite")) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, body TEXT)")
        if request.method == "POST":
            body = request.form.get("body", "").strip()
            if not body or len(body) > 250:
                return "", 400
            db.execute("INSERT INTO notes(body) VALUES (?)", (body,))
        rows = db.execute("SELECT body FROM notes ORDER BY id DESC LIMIT 10")
        return {"notes": [row[0] for row in rows]}


if __name__ == "__main__":
    serve(app, host="127.0.0.1", port=int(os.environ["PORT"]))
