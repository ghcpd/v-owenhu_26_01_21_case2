#!/usr/bin/env bash
set -euo pipefail
TARGET=${1:-input.py}
python test_runner.py "$TARGET"
