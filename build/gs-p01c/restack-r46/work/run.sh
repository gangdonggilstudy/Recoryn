#!/usr/bin/env bash
# usage: run.sh <label> <tree-dir> <pytest args...>  (cwd = tree, PYTHONPATH = tree/src)
# One pytest process per call. Refuses when RAM < 6 GB or commit headroom < 2 GB (L34).
set -u
LABEL=$1; shift
TREE=$1; shift
HERE=/d/project/Recoryn/build/gs-p01c/restack-r46/runs
mkdir -p "$HERE"
SCRU='/c/Users/gangd/AppData/Local/Temp/claude/e47d15555ed7cfa9/b3f2e477-f602-4413-b005-00849a9b3b36/scratchpad/gsp01c-rs'
SCR='C:\Users\gangd\AppData\Local\Temp\claude\e47d15555ed7cfa9\b3f2e477-f602-4413-b005-00849a9b3b36\scratchpad\gsp01c-rs'
MEM=$(powershell -NoProfile -Command '$o=Get-CimInstance Win32_OperatingSystem; "{0:N2} {1:N2}" -f ($o.FreePhysicalMemory/1MB),($o.FreeVirtualMemory/1MB)')
RAM=${MEM%% *}; COMMIT=${MEM##* }
echo "ram_gb=$RAM commit_gb=$COMMIT label=$LABEL tree=$TREE args=$*" > "$HERE/$LABEL.log"
if awk "BEGIN{exit !($RAM < 6 || $COMMIT < 2)}"; then echo "RESOURCE ram=$RAM commit=$COMMIT" | tee -a "$HERE/$LABEL.log"; exit 99; fi
mkdir -p "$SCRU/tmp"
WTREE=$(cygpath -w "$TREE")
export PYTHONPATH="$WTREE\src" QT_QPA_PLATFORM=offscreen TEMP="$SCR\tmp" TMP="$SCR\tmp"
cd "$TREE"
start=$(date +%s)
D:/project/Recoryn/.venv/Scripts/python.exe -B -X utf8 -m pytest -p no:cacheprovider -W error::ResourceWarning \
  --basetemp "$SCR\bt-$LABEL" -q -rfE --junitxml "D:/project/Recoryn/build/gs-p01c/restack-r46/runs/$LABEL.xml" "$@" >> "$HERE/$LABEL.log" 2>&1
rc=$?
end=$(date +%s)
echo "exit=$rc wall=$((end-start))s" >> "$HERE/$LABEL.log"
rm -rf "$SCRU/bt-$LABEL"
tail -8 "$HERE/$LABEL.log"
