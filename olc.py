"""Measure only the local demo or its local SSH tunnel."""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

from PIL import Image

base = "http://127.0.0.1:4040"
paths = {1: "", 3: "notes", 4: "image", 5: "image"}


def status():
    with urlopen(base + "/status", timeout=5) as response:
        return json.load(response)


def sample(n):
    path = paths.get(n, "api/count")
    method = "POST" if path == "api/count" else "GET"
    start = time.monotonic()
    try:
        with urlopen(Request(f"{base}/p/{n}/{path}", method=method), timeout=4) as response:
            content = response.read()
        elapsed = time.monotonic() - start
        if n == 1:
            valid = b"POYRAZ AVSEVER" in content
        elif n == 3:
            valid = isinstance(json.loads(content)["notes"], list)
        elif n in (4, 5):
            with Image.open(BytesIO(content)) as picture:
                valid = picture.width == (640 if n == 4 else 300)
                picture.verify()
        else:
            valid = isinstance(json.loads(content)["value"], int)
        return {"ms": round(elapsed * 1000, 2), "bytes": len(content), "ok": valid and elapsed <= 1}
    except Exception as error:
        return {"ok": False, "error": str(error)}


def run(seconds, active):
    jobs = {n: [] for n in active}
    start = time.monotonic()
    metrics = []
    with ThreadPoolExecutor(max_workers=60) as pool:
        for second in range(seconds):
            time.sleep(max(0, start + second - time.monotonic()))
            for n in active:
                if n != 5 or second % 10 == 0:
                    jobs[n].append(pool.submit(sample, n))
            if second % 5 == 0:
                metrics.append(pool.submit(status))
            print(f"\r{second+1}/{seconds} sn", end="", flush=True)
        time.sleep(max(0, start + seconds - time.monotonic()))
    print()
    return {n: [job.result() for job in tasks] for n, tasks in jobs.items()}, [job.result() for job in metrics]


if __name__ == "__main__":
    initial = status()["running"]
    active = sorted(map(int, initial))
    if not active or active != list(range(1, max(active)+1)) or len(active) not in (1,2,3,4,5,6,7,9,13):
        sys.exit("Panelden bir tur seç ve tüm kartların açıldığını kontrol et.")
    print("Aktif uygulama sayısı:", len(active))
    if "--prova" in sys.argv:
        for n in active:
            result = sample(n)
            print(n, result)
            if not result["ok"]:
                sys.exit("Prova başarısız")
        sys.exit()
    print("Isınma")
    run(15, active)
    print("Ölçüm")
    results, metrics = run(60, active)
    stable = all(item["running"] == initial for item in metrics + [status()])
    passed = stable
    for n, samples in results.items():
        count = sum(item["ok"] for item in samples)
        print(f"Proje {n:2}  {count}/{len(samples)}  %{100*count/len(samples):.1f}")
        passed = passed and count >= .95 * len(samples)
    print("GEÇTİ" if passed else "KALDI", "· süreçler sabit" if stable else "· süreç değişti")
    folder = Path("data/results")
    folder.mkdir(parents=True, exist_ok=True)
    output = folder / datetime.now().strftime("%Y%m%d-%H%M%S.json")
    output.write_text(json.dumps(dict(passed=passed, samples=results, metrics=metrics), indent=2))
    print(output)
