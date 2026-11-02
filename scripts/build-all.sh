#!/bin/sh
# Builds regular-file artifacts only. Does not communicate with a phone.
set -eu
project=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
python3 "$project/scripts/prepare-environment.py"
python3 "$project/scripts/build-image.py"
python3 "$project/scripts/validate-image.py" --emulated
python3 "$project/scripts/export-artifacts.py"
