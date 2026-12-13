#!/bin/bash
set -e
cd "$(dirname "$0")"
./hazirla.sh
if curl -fsS --max-time 2 http://127.0.0.1:4040/status >/dev/null 2>&1; then
  echo "4040 zaten açık. Yerel panel veya SSH tünelini kontrol et."
  exit 1
fi
exec .venv/bin/python panel.py
