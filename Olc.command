#!/bin/bash
set -e
cd "$(dirname "$0")"
./hazirla.sh
exec .venv/bin/python olc.py
