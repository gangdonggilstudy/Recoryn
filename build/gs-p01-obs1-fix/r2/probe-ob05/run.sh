#!/usr/bin/env bash
# usage: run.sh <label> [pytest args...]
# One foreground pytest; cwd = r1-lf tree (4d7b297 + r1 main.py a738307c...), PYTHONPATH = tree\src.
# The probe file stays in this folder; -c/--rootdir pin the tree's pytest config.
# Output: out-<label>/ (pytest.log, junit.xml, JSONL). Scratch TEMP/basetemp removed at the end.
set -u
LABEL=$1; shift
TREE=/d/project/Recoryn/build/gs-p01-obs1-fix/r2/run/r1-lf
HERE=/d/project/Recoryn/build/gs-p01-obs1-fix/r2/probe-ob05
SCRU='/c/Users/gangd/AppData/Local/Temp/claude/e47d15555ed7cfa9/b3f2e477-f602-4413-b005-00849a9b3b36/scratchpad/r2-ob05'
SCR='C:\Users\gangd\AppData\Local\Temp\claude\e47d15555ed7cfa9\b3f2e477-f602-4413-b005-00849a9b3b36\scratchpad\r2-ob05'
OUT="$HERE/out-$LABEL"
if [ -e "$OUT" ]; then echo "refuse: $OUT exists"; exit 98; fi
mkdir -p "$OUT" "$SCRU/tmp-$LABEL"
WTREE=$(cygpath -w "$TREE")
WHERE=$(cygpath -w "$HERE")
WOUT=$(cygpath -w "$OUT")
export PYTHONPATH="$WTREE\\src" QT_QPA_PLATFORM=offscreen PROBE_OUT="$WOUT"
export TEMP="$SCR\\tmp-$LABEL" TMP="$SCR\\tmp-$LABEL"
cd "$TREE" || exit 97
{
  echo "label=$LABEL tree=$WTREE args=$*"
  echo "PROBE_RUNS=${PROBE_RUNS:-} PROBE_BRANCHES=${PROBE_BRANCHES:-}"
  sha256sum "$TREE/src/recoryn/ui/main.py" "$HERE/r1_busy_ui.py" "$HERE/test_probe_ob05.py"
} > "$OUT/pytest.log"
start=$(date +%s)
D:/project/Recoryn/.venv/Scripts/python.exe -B -X utf8 -m pytest -p no:cacheprovider \
  -W error::ResourceWarning -q -rfE -c "$WTREE\\pyproject.toml" --rootdir "$WTREE" \
  --basetemp "$SCR\\bt-$LABEL" --junitxml "$WOUT\\junit.xml" \
  "$WHERE\\test_probe_ob05.py" "$@" >> "$OUT/pytest.log" 2>&1
rc=$?
end=$(date +%s)
echo "exit=$rc wall=$((end-start))s" >> "$OUT/pytest.log"
rm -rf "$SCRU/bt-$LABEL" "$SCRU/tmp-$LABEL"
tail -8 "$OUT/pytest.log"
