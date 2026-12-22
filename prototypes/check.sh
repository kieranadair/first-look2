#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
for suite in operation-inventory investigation-inventory
do
    python -m unittest discover -s "prototypes/$suite" -p 'test_*.py'
done
