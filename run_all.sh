#!/usr/bin/env bash
# Merges the records, checks the numbers and the propositions, and redraws the figures.
# Usage: bash run_all.sh   (set PYTHON to use another interpreter)
set -euo pipefail
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
$PY code/make_records.py
$PY code/check_numbers.py
$PY code/check_propositions.py
if $PY -c "import matplotlib, numpy" 2>/dev/null; then
  $PY code/make_figures.py; echo "figures written to figures/"
else
  echo "matplotlib or numpy not found: the figures were not redrawn"
fi
