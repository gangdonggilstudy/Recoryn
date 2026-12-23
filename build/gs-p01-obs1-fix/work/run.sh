#!/usr/bin/env bash
# usage: run.sh <label> <tree-dir> <pytest args...>   (cwd = tree, PYTHONPATH = tree/src)
# One pytest process at a time from this script; refuses below 3 GB free (RESOURCE).
set -u
LABEL=$1; shift
TREE=$1; shift
HERE=/d/project/Recoryn/build/gs-p01-obs1-fix/runs
mkdir -p "$HERE"
SCRU='/c/Users/gangd/AppData/Local/Temp/claude/e47d15555ed7cfa9/b3f2e477-f602-4413-b005-00849a9b3b36/scratchpad/obs1fix'
SCR='C:\Users\gangd\AppData\Local\Temp\claude\e47d15555ed7cfa9\b3f2e477-f602-4413-b005-00849a9b3b36\scratchpad\obs1fix'
FREE=$(powershell -NoProfile -Command "[math]::Floor((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB*100)/100")
echo "free_gb=$FREE label=$LABEL tree=$TREE args=$*" > "$HERE/$LABEL.log"
if awk "BEGIN{exit !($FREE < 3)}"; then echo "RESOURCE free_gb=$FREE" | tee -a "$HERE/$LABEL.log"; exit 99; fi
mkdir -p "$SCRU/tmp"
WTREE=$(cygpath -w "$TREE")
export PYTHONPATH="$WTREE\src" QT_QPA_PLATFORM=offscreen TEMP="$SCR\tmp" TMP="$SCR\tmp"
cd "$TREE"
start=$(date +%s)
D:/project/Recoryn/.venv/Scripts/python.exe -B -X utf8 -m pytest -p no:cacheprovider -W error::ResourceWarning \
  --basetemp "$SCR\bt-$LABEL" -q -rfE --junitxml "D:/project/Recoryn/build/gs-p01-obs1-fix/runs/$LABEL.xml" "$@" >> "$HERE/$LABEL.log" 2>&1
rc=$?
end=$(date +%s)
echo "exit=$rc wall=$((end-start))s" >> "$HERE/$LABEL.log"
rm -rf "$SCRU/bt-$LABEL"
tail -15 "$HERE/$LABEL.log"
