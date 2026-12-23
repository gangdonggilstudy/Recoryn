#!/usr/bin/env bash
# G-P13b-c-i non-author review (p8): HEAD e76cf56 trees + the new test; p8's own mutants.
# usage: run_p8.sh build | run <label> <lf|crlf|mut> <pytest args...> | mutate <MX1p8|MXlink|MXreparse|RESTORE>
set -eu
REPO=/d/project/Recoryn
OUTD=$REPO/build/g-p13b-ci/review-p8-work
SU=/c/Users/gangd/AppData/Local/Temp/claude/e47d15555ed7cfa9/b3f2e477-f602-4413-b005-00849a9b3b36/scratchpad/p13ci
SW='C:\Users\gangd\AppData\Local\Temp\claude\e47d15555ed7cfa9\b3f2e477-f602-4413-b005-00849a9b3b36\scratchpad\p13ci'
TEST=$REPO/build/g-p13b-ci/candidate/tests/unit/test_g13b_guard_identity.py
case $1 in
  build)
    rm -rf "$SU"; mkdir -p "$SU/lf" "$SU/crlf" "$OUTD/runs"
    git -C "$REPO" -c core.autocrlf=false archive e76cf56 | tar -x -C "$SU/lf"
    git -C "$REPO" -c core.autocrlf=true archive e76cf56 | tar -x -C "$SU/crlf"
    cp "$TEST" "$SU/lf/tests/unit/"
    python -X utf8 -I -c "
import pathlib,sys
b=pathlib.Path(sys.argv[1]).read_bytes(); assert b'\r\n' not in b
pathlib.Path(sys.argv[2]).write_bytes(b.replace(b'\n',b'\r\n'))" "$TEST" "$SU/crlf/tests/unit/test_g13b_guard_identity.py"
    cp -r "$SU/lf" "$SU/mut"
    ;;
  run)
    LABEL=$2; TREE=$3; shift 3
    MEM=$(powershell -NoProfile -Command '$o=Get-CimInstance Win32_OperatingSystem; "{0:N2} {1:N2}" -f ($o.FreePhysicalMemory/1MB),($o.FreeVirtualMemory/1MB)')
    echo "mem=$MEM label=$LABEL tree=$TREE args=$*" > "$OUTD/runs/$LABEL.log"
    cd "$SU/$TREE"
    PYTHONPATH="$SW\\$TREE\\src" TEMP="$SW\\tmp" TMP="$SW\\tmp" \
      /d/project/Recoryn/.venv/Scripts/python.exe -B -X utf8 -m pytest -p no:cacheprovider -q -rfE \
      --basetemp "$SW\\bt-$LABEL" --junitxml "$(cygpath -w "$OUTD/runs/$LABEL.xml")" "$@" >> "$OUTD/runs/$LABEL.log" 2>&1 || true
    rm -rf "$SU/bt-$LABEL"
    tail -1 "$OUTD/runs/$LABEL.log"
    ;;
  mutate)
    python -X utf8 -I -B "$OUTD/mutate_p8.py" "$2" "$SU/mut/src/recoryn/models/_artifact_io.py"
    ;;
esac
