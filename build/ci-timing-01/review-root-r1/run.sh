#!/usr/bin/env bash
# CI-TIMING-01 root review r1 runner: run.sh <label> <tree-dir-name> <pytest args...>
# One test process at a time; refuses when free RAM < 6 GB or free commit < 2 GB.
set -u
LABEL=$1; TREE=$2; shift 2
RU=/d/project/Recoryn/build/ci-timing-01/review-root-r1
RW='D:\project\Recoryn\build\ci-timing-01\review-root-r1'
OUTD=$RU/runs
mkdir -p "$OUTD" "$RU/tmp"
MEM=$(powershell -NoProfile -Command '$o=Get-CimInstance Win32_OperatingSystem; "{0:N2} {1:N2}" -f ($o.FreePhysicalMemory/1MB),($o.FreeVirtualMemory/1MB)')
RAM=${MEM%% *}; COMMIT=${MEM##* }
RAM=${RAM//,/}; COMMIT=${COMMIT//,/}
echo "ram_gb=$RAM commit_gb=$COMMIT label=$LABEL tree=$TREE start=$(date -u +%FT%TZ) args=$*" > "$OUTD/$LABEL.log"
if awk "BEGIN{exit !($RAM < 6 || $COMMIT < 2)}"; then echo "RESOURCE" | tee -a "$OUTD/$LABEL.log"; exit 99; fi
cd "$RU/$TREE" || exit 98
start=$(date +%s)
PYTHONPATH="$RW\\$TREE\\src" TEMP="$RW\\tmp" TMP="$RW\\tmp" QT_QPA_PLATFORM=offscreen \
  /d/project/Recoryn/.venv/Scripts/python.exe -B -X utf8 -m pytest -p no:cacheprovider -q -rfE -s \
  -W error::ResourceWarning --basetemp "$RW\\bt-$LABEL" \
  --junitxml "$RW\\runs\\$LABEL.xml" "$@" >> "$OUTD/$LABEL.log" 2>&1
rc=$?
echo "exit=$rc wall=$(( $(date +%s) - start ))s end=$(date -u +%FT%TZ)" >> "$OUTD/$LABEL.log"
rm -rf "$RU/bt-$LABEL"
grep -E '[0-9]+ (passed|failed)' "$OUTD/$LABEL.log" | tail -1
echo "exit=$rc"
