#!/usr/bin/env bash
# Sequential LAT-only mutant runs on tree-lf (one test process at a time), then restore.
set -u
H=/d/project/Recoryn/build/ci-timing-01/r2-recheck-root
PY=/d/project/Recoryn/.venv/Scripts/python.exe
cd "$H"
for M in "$@"; do
  "$PY" -I tools/mutants.py "$M" tree-lf > "runs/mut-$M.apply" 2>&1 || { echo "$M APPLY_FAIL"; cat "runs/mut-$M.apply"; continue; }
  echo "$M $(cat runs/mut-$M.apply)"
  "$PY" -I tools/run.py "mut-$M" tree-lf tests/integration/test_seal_mutex.py -k test_injected_latency_keeps_the_root_mutex_short | head -1
done
"$PY" -I tools/mutants.py RESTORE tree-lf
echo MUTRUN_DONE
