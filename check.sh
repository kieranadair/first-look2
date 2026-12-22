#!/bin/sh
set -eu
cd "$(dirname "$0")"
python -m mypy --ignore-missing-imports --follow-imports=skip investigation.py metadata_review.py interpretation.py app.py
python -m pytest -q tests
