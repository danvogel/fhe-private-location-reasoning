#!/bin/bash
# Run from the laptop with the existing Docker SDK image and local Fog login.
set -euo pipefail
cd "$(dirname "$0")/.."
bash indirect/build.sh
if [ "$#" -eq 0 ]; then set -- aligned staggered withheld alternate; fi
for scenario in "$@"; do
  python3 indirect/run.py --witnesses 80 --case "$scenario"
done
