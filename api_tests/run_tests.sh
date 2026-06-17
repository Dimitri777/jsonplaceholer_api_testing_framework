#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "=========================================="
echo " JSONPlaceholder API Test Framework"
echo "=========================================="

MARKER=""
EXTRA_ARGS=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --smoke)      MARKER="-m smoke" ;;
    --crud)       MARKER="-m crud" ;;
    --schema)     MARKER="-m schema" ;;
    --filter)     MARKER="-m filter" ;;
    --nested)     MARKER="-m nested" ;;
    --html)       EXTRA_ARGS="$EXTRA_ARGS --html=report.html --self-contained-html" ;;
    --parallel)   EXTRA_ARGS="$EXTRA_ARGS -n auto" ;;
    --failfast)   EXTRA_ARGS="$EXTRA_ARGS -x" ;;
    *)            EXTRA_ARGS="$EXTRA_ARGS $1" ;;
  esac
  shift
done

echo "Running: pytest $MARKER $EXTRA_ARGS"
echo ""
python -m pytest $MARKER $EXTRA_ARGS
