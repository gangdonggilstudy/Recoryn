#!/usr/bin/env bash
# usage: run.sh <label> <tree name under t/> <pytest args...>
set -u
LABEL=$1; TREE=$2; shift 2
RR=/d/project/Recoryn/build/gs-p01c/r2-recheck-root
RW='D:/project/Recoryn/build/gs-p01c/r2-recheck-root'
OUT=$RR/runs/$LABEL.log
MEM=$(powershell -NoProfile -Command '$o=Get-CimInstance Win32_OperatingSystem; "{0:N2} {1:N2}" -f ($o.FreePhysicalMemory/1MB),($o.FreeVirtualMemory/1MB)')
RAM=${MEM%% *}; COMMIT=${MEM##* }
echo "ram_gb=$RAM commit_gb=$COMMIT label=$LABEL tree=$TREE args=$*" > "$OUT"
if awk "BEGIN{exit !($RAM < 6 || $COMMIT < 2)}"; then echo "RESOURCE_STOP" | tee -a "$OUT"; exit 99; fi
mkdir -p "$RR/tmp"
find "$RR/t/$TREE" -name __pycache__ -type d -prune -exec rm -rf {} + 2>/dev/null
cd "$RR/t/$TREE"
start=$(date +%s)
TEMP="$RW/tmp" TMP="$RW/tmp" QT_QPA_PLATFORM=offscreen \
  /d/project/Recoryn/.venv/Scripts/python.exe -I -B -X utf8 -m pytest -p no:cacheprovider -q -rfE \
  -W error::ResourceWarning --basetemp "$RW/bt-$LABEL" \
  --junitxml "$RW/runs/$LABEL.xml" "$@" >> "$OUT" 2>&1
rc=$?
echo "exit=$rc wall=$(( $(date +%s) - start ))s" >> "$OUT"
rm -rf "$RR/bt-$LABEL"
grep -E '[0-9]+ (passed|failed|error)' "$OUT" | tail -1; tail -1 "$OUT"
