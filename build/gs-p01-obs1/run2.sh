#!/usr/bin/env bash
# p8 재실행용(run.sh와 같은 구조, scratchpad만 이 세션 것). usage: run2.sh <label> <tree-dir> <pytest node args...>
# 한 번에 pytest 프로세스 1개, 노드 단위만. 여유 메모리 3 GB 미만이면 실행하지 않는다(RESOURCE).
set -u
LABEL=$1; shift
TREE=$1; shift
HERE=/d/project/Recoryn/build/gs-p01-obs1
SCR='C:\Users\gangd\AppData\Local\Temp\claude\e47d15555ed7cfa9\b3f2e477-f602-4413-b005-00849a9b3b36\scratchpad\obs1'
FREE=$(powershell -NoProfile -Command "[math]::Floor((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB*100)/100")
echo "free_gb=$FREE label=$LABEL tree=$TREE" > "$HERE/run-$LABEL.log"
if awk "BEGIN{exit !($FREE < 3)}"; then echo "RESOURCE free_gb=$FREE" | tee -a "$HERE/run-$LABEL.log"; exit 99; fi
mkdir -p "/c/Users/gangd/AppData/Local/Temp/claude/e47d15555ed7cfa9/b3f2e477-f602-4413-b005-00849a9b3b36/scratchpad/obs1/tmp"
WTREE=$(cygpath -w "$TREE")
export PYTHONPATH="$WTREE\src"
export QT_QPA_PLATFORM=offscreen
export TEMP="$SCR\tmp" TMP="$SCR\tmp"
export OBS1_OUT="D:\project\Recoryn\build\gs-p01-obs1\probe-$LABEL.json"
rm -f "$HERE/probe-$LABEL.json"
cd "$TREE"
start=$(date +%s)
D:/project/Recoryn/.venv/Scripts/python.exe -B -X utf8 -m pytest -c "$TREE/pyproject.toml" --rootdir "$TREE" \
  -p no:cacheprovider --basetemp "$SCR\bt-$LABEL" -q -rA --junitxml "$HERE/junit-$LABEL.xml" "$@" >> "$HERE/run-$LABEL.log" 2>&1
rc=$?
end=$(date +%s)
echo "exit=$rc wall=$((end-start))s cmd: pytest $*" >> "$HERE/run-$LABEL.log"
tail -4 "$HERE/run-$LABEL.log"
