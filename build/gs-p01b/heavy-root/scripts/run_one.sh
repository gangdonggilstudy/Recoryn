#!/usr/bin/env bash
# Usage: run_one.sh <label> <tree: lf|crlf> <test path>...
# One pytest process; memory gate before start; writes logs/junit/runs.jsonl under heavy-root.
set -u
HR=/d/project/Recoryn/build/gs-p01b/heavy-root
PY=/d/project/Recoryn/.venv/Scripts/python.exe
label=$1; tree=$2; shift 2
T=$HR/trees/$tree
[ -d "$T" ] || { echo "no tree $T"; exit 90; }

mem=$(powershell -NoProfile -Command '$o=Get-CimInstance Win32_OperatingSystem; "{0:F3} {1:F3}" -f ($o.FreePhysicalMemory/1MB), ($o.FreeVirtualMemory/1MB)' | tr -d '\r')
ram=${mem% *}; com=${mem#* }
now=$(date -u +%FT%TZ)
echo "[$now] $label mem-before free_ram_gb=$ram commit_free_gb=$com"
gate=$(awk -v r="$ram" -v c="$com" 'BEGIN{ if (r+0 < 6 || c+0 < 2) print "STOP"; else print "GO" }')
if [ "$gate" != GO ]; then
  printf '{"label":"%s","tree":"%s","utc":"%s","free_ram_gb":%s,"commit_free_gb":%s,"gate":"STOP"}\n' \
    "$label" "$tree" "$now" "$ram" "$com" >> "$HR/runs.jsonl"
  echo "MEMORY GATE STOP"; exit 91
fi

mkdir -p "$HR/tmp/$label"
export TEMP="$(cygpath -w "$HR/tmp/$label")" TMP="$(cygpath -w "$HR/tmp/$label")"
export PYTHONPATH="$(cygpath -w "$T/src")"
export QT_QPA_PLATFORM=offscreen
export PYTHONDONTWRITEBYTECODE=1
unset PYTEST_ADDOPTS

log=$HR/logs/$label.log
xml=$(cygpath -w "$HR/junit/$label.xml")
cd "$T" || exit 92
origin=$("$PY" -c "import recoryn.ui.main as m; print(m.__file__)" 2>&1 | tr -d ""); echo "origin=$origin" | tee "$HR/logs/$label.origin"
s=$(date +%s.%N)
"$PY" -m pytest "$@" -q -s -p no:cacheprovider --junitxml="$xml" > "$log" 2>&1
rc=$?
e=$(date +%s.%N)
wall=$(awk -v a="$s" -v b="$e" 'BEGIN{printf "%.1f", b-a}')
icpp=$(grep -o 'Internal C++ object' "$log" | wc -l)
summ=$(grep -E '^[0-9]+ (passed|failed)|^=+ .*(passed|failed|error)' "$log" | tail -1 | tr -d '\r')
end=$(date -u +%FT%TZ)
printf '{"label":"%s","tree":"%s","utc_start":"%s","utc_end":"%s","free_ram_gb":%s,"commit_free_gb":%s,"gate":"GO","exit":%d,"wall_s":%s,"internal_cpp_object":%d,"summary":"%s","tests":"%s"}\n' \
  "$label" "$tree" "$now" "$end" "$ram" "$com" "$rc" "$wall" "$icpp" "$summ" "$*" >> "$HR/runs.jsonl"
echo "exit=$rc wall=${wall}s internal_cpp=$icpp summary=$summ"
exit $rc
