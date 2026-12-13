"""Local-only control panel and path-based reverse proxy."""
import atexit
import os
import signal
import subprocess
import sys
import time
from http.client import HTTPConnection
from pathlib import Path
from threading import Lock

import psutil
from flask import Flask, abort, render_template, request
from waitress import serve

app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = 4096
children = {}
lock = Lock()
stages = (0, 1, 2, 3, 4, 5, 6, 7, 9, 13)
names = ["Portföy", "Sayaç", "Notlar", "Galeri", "Küçültücü"]
names += [f"Ek sayaç {n}" for n in range(1, 9)]
Path("data").mkdir(exist_ok=True)


@app.before_request
def local_only():
    if request.host not in ("localhost:4040", "127.0.0.1:4040"):
        abort(403)
    if request.method == "POST" and request.headers.get("Origin", "http://" + request.host) != "http://" + request.host:
        abort(403)


@app.after_request
def no_cache(response):
    response.headers["Cache-Control"] = "no-store"
    return response


def stop(n):
    child = children.pop(n)
    child.terminate()
    child.wait(timeout=5)


def cleanup():
    for n in list(children):
        stop(n)


def launch(n):
    script = "counter.py" if n == 2 or n > 5 else "site_app.py"
    env = dict(os.environ, HOST="127.0.0.1", PORT=str(18400+n), PROJECT=str(n),
               DATA_DIR=f"data/{n}", SHOW_QR="0", LABEL=names[n-1])
    children[n] = subprocess.Popen([sys.executable, script], env=env, stdout=subprocess.DEVNULL)


@app.get("/")
def index():
    return render_template("panel.html", stages=stages, names=names)


@app.get("/status")
def status():
    with lock:
        running = {n: p.pid for n, p in children.items() if p.poll() is None}
    return {"running": running, "cpu": psutil.cpu_percent(), "ram": psutil.virtual_memory().percent,
            "disk": psutil.disk_usage(".").percent}


@app.post("/stage/<int:target>")
def stage(target):
    if target not in stages or request.headers.get("X-Demo") != "1":
        abort(400)
    with lock:
        for n in list(children):
            if n > target or children[n].poll() is not None:
                stop(n)
        for n in range(1, target+1):
            if n not in children:
                launch(n)
        for n in range(1, target+1):
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                if children[n].poll() is not None:
                    return {"error": f"{names[n-1]} başlatılamadı"}, 503
                try:
                    forward(n, "")
                    break
                except OSError:
                    time.sleep(.1)
            else:
                return {"error": "Başlatma süresi aşıldı"}, 503
    return {"count": target}


def forward(n, path, method="GET", data=b"", content_type=""):
    conn = HTTPConnection("127.0.0.1", 18400+n, timeout=5)
    try:
        conn.request(method, "/"+path, data, {"Content-Type": content_type})
        result = conn.getresponse()
        return result.read(), result.status, {"Content-Type": result.getheader("Content-Type")}
    finally:
        conn.close()


@app.route("/p/<int:n>/", defaults={"path": ""})
@app.route("/p/<int:n>/<path:path>", methods=["GET", "POST"])
def proxy(n, path):
    if path not in ("", "image", "notes", "api/count"):
        abort(404)
    with lock:
        if n not in children or children[n].poll() is not None:
            abort(404)
    return forward(n, path, request.method, request.get_data(), request.content_type or "")


if __name__ == "__main__":
    atexit.register(cleanup)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    print("Panel → http://127.0.0.1:4040", flush=True)
    serve(app, host="127.0.0.1", port=4040, threads=20)
