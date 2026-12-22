#!/usr/bin/env bash
# usage: run.sh <label> <tree-dir> <pytest node args...>
# 한 번에 pytest 프로세스 1개, 노드 단위만. 메모리 3 GB 미만이면 실행하지 않는다.
set -u
LABEL=$1; shift
TREE=$1; shift
HERE=/d/project/Recoryn/build/gs-p01-obs1
SCR='C:\Users\gangd\AppData\Local\Temp\claude\e47d15555ed7cfa9\f22df8c0-e8c7-4912-85b0-0b1a919f47c1\scratchpad\obs1'
FREE=$(powershell -NoProfile -Command "[math]::Floor((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB*100)/100")
echo "free_gb=$FREE label=$LABEL tree=$TREE" > "$HERE/run-$LABEL.log"
if awk "BEGIN{exit !($FREE < 3)}"; then echo "RESOURCE free_gb=$FREE" | tee -a "$HERE/run-$LABEL.log"; exit 99; fi
mkdir -p "/c/Users/gangd/AppData/Local/Temp/claude/e47d15555ed7cfa9/f22df8c0-e8c7-4912-85b0-0b1a919f47c1/scratchpad/obs1/tmp"
WTREE=$(cygpath -w "$TREE")
export PYTHONPATH="$WTREE\\src"
export QT_QPA_PLATFORM=offscreen
export TEMP="$SCR\\tmp" TMP="$SCR\\tmp"
export OBS1_OUT="D:\\project\\Recoryn\\build\\gs-p01-obs1\\probe-$LABEL.json"
rm -f "$HERE/probe-$LABEL.json"
cd "$TREE"
start=$(date +%s)
D:/project/Recoryn/.venv/Scripts/python.exe -B -X utf8 -m pytest -c "$TREE/pyproject.toml" --rootdir "$TREE" \
  -p no:cacheprovider --basetemp "$SCR\\bt-$LABEL" -q -rA --junitxml "$HERE/junit-$LABEL.xml" "$@" >> "$HERE/run-$LABEL.log" 2>&1
rc=$?
end=$(date +%s)
echo "exit=$rc wall=$((end-start))s cmd: pytest $*" >> "$HERE/run-$LABEL.log"
tail -8 "$HERE/run-$LABEL.log"
