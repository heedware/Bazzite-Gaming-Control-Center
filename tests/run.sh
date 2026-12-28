#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1
python3 tests/smoke.py
python3 tests/releases.py
COUCH_SENSORS_LANG=en python3 tests/ui.py
COUCH_SENSORS_LANG=de python3 tests/ui.py
python3 tests/controller.py
python3 tests/overlay.py
