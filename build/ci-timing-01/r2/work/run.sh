#!/usr/bin/env bash
# CI-TIMING-01 runner: run.sh <label> <tree-dir-name under scratchpad/cit> <pytest args...>
set -u
LABEL=$1; TREE=$2; shift 2
OUTD=/d/project/Recoryn/build/ci-timing-01/r2/runs
SU=/c/Users/gangd/AppData/Local/Temp/claude/e47d15555ed7cfa9/b3f2e477-f602-4413-b005-00849a9b3b36/scratchpad/cit2
SW='C:\Users\gangd\AppData\Local\Temp\claude\e47d15555ed7cfa9\b3f2e477-f602-4413-b005-00849a9b3b36\scratchpad\cit2'
mkdir -p "$OUTD" "$SU/tmp"
MEM=$(powershell -NoProfile -Command '$o=Get-CimInstance Win32_OperatingSystem; "{0:N2} {1:N2}" -f ($o.FreePhysicalMemory/1MB),($o.FreeVirtualMemory/1MB)')
RAM=${MEM%% *}; COMMIT=${MEM##* }
echo "ram_gb=$RAM commit_gb=$COMMIT label=$LABEL tree=$TREE args=$*" > "$OUTD/$LABEL.log"
if awk "BEGIN{exit !($RAM < 6 || $COMMIT < 2)}"; then echo "RESOURCE" | tee -a "$OUTD/$LABEL.log"; exit 99; fi
cd "$SU/$TREE"
start=$(date +%s)
PYTHONPATH="$SW\\$TREE\\src" TEMP="$SW\\tmp" TMP="$SW\\tmp" QT_QPA_PLATFORM=offscreen \
  /d/project/Recoryn/.venv/Scripts/python.exe -B -X utf8 -m pytest -p no:cacheprovider -q -rfE -s \
  -W error::ResourceWarning --basetemp "$SW\\bt-$LABEL" \
  --junitxml "$(cygpath -w "$OUTD/$LABEL.xml")" "$@" >> "$OUTD/$LABEL.log" 2>&1
rc=$?
echo "exit=$rc wall=$(( $(date +%s) - start ))s" >> "$OUTD/$LABEL.log"
rm -rf "$SU/bt-$LABEL"
grep -E '[0-9]+ (passed|failed)' "$OUTD/$LABEL.log" | tail -1
