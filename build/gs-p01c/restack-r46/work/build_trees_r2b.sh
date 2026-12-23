#!/usr/bin/env bash
# G-P12c r2 trees (root r46): BASE = main e76cf56 + X1 r2 candidate + GS-P01b r3c candidate.
# usage: build_trees.sh <name> <content-overlay: none|r1|r2> [crlf]
set -eu
REPO=/d/project/Recoryn
B=$REPO/build
OUT=$B/gs-p01c/restack-r46/run/$1
OVER=$2
EOL=${3:-lf}
rm -rf "$OUT"; mkdir -p "$OUT"
if [ "$EOL" = crlf ]; then AC=true; else AC=false; fi
git -C "$REPO" -c core.autocrlf=$AC archive e76cf56 | tar -x -C "$OUT"
put() {  # put <source> <tree-relative destination>
  python -X utf8 -I -c "
import pathlib, sys
src, dst, eol = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
data = src.read_bytes()
assert b'\r\n' not in data, src
dst.write_bytes(data.replace(b'\n', b'\r\n') if eol == 'crlf' else data)
" "$1" "$OUT/$2" "$EOL"
}
X1=$B/gs-p01-x1-tick-fix/r2/candidate
put $X1/src/recoryn/ui/main.py src/recoryn/ui/main.py
put $X1/tests/ui/test_x1_tick_isolation_ui.py tests/ui/test_x1_tick_isolation_ui.py
put $X1/docs/testing/gs-p01-x1-tick-cases.md docs/testing/gs-p01-x1-tick-cases.md
GB=$B/gs-p01b/r3/candidate
put $GB/src/recoryn/ui/main.py src/recoryn/ui/main.py
put $GB/tests/ui/test_gsp01b_safe_reads_ui.py tests/ui/test_gsp01b_safe_reads_ui.py
put $GB/tests/ui/test_track_health_ui.py tests/ui/test_track_health_ui.py
put $B/gs-p01b/r3c/candidate/docs/testing/gs-p01b-safe-reads-cases.md docs/testing/gs-p01b-safe-reads-cases.md
case $OVER in
  none) ;;
  r1) C=$B/g-p12c/impl/candidate ;;
  r2) C=$B/g-p12c/r2/candidate ;;
  r2b) C=$B/g-p12c/r2b/candidate ;;
  base-test) C=$B/g-p12c/r2b/candidate ;;
  *) echo "unknown overlay $OVER"; exit 2 ;;
esac
if [ "$OVER" = r2b ]; then
  put $B/g-p12c/r2/candidate/src/recoryn/ui/content.py src/recoryn/ui/content.py
  put $C/tests/ui/test_content_deletion_slots_ui.py tests/ui/test_content_deletion_slots_ui.py
  put $C/docs/testing/g12-basis-a11y-cases.md docs/testing/g12-basis-a11y-cases.md
elif [ "$OVER" = r1 ] || [ "$OVER" = r2 ]; then
  put $C/src/recoryn/ui/content.py src/recoryn/ui/content.py
  put $C/tests/ui/test_content_deletion_slots_ui.py tests/ui/test_content_deletion_slots_ui.py
  put $C/docs/testing/g12-basis-a11y-cases.md docs/testing/g12-basis-a11y-cases.md
elif [ "$OVER" = base-test ]; then
  put $C/tests/ui/test_content_deletion_slots_ui.py tests/ui/test_content_deletion_slots_ui.py
fi
if [ "${GSP01C:-0}" = 1 ]; then
  G=$B/gs-p01c/candidate
  put $G/src/recoryn/ui/main.py src/recoryn/ui/main.py
  put $G/tests/ui/test_gsp01c_warning_slot_ui.py tests/ui/test_gsp01c_warning_slot_ui.py
  put $G/docs/testing/gs-p01c-warning-slot-cases.md docs/testing/gs-p01c-warning-slot-cases.md
elif [ "${GSP01C:-0}" = test ]; then
  put $B/gs-p01c/candidate/tests/ui/test_gsp01c_warning_slot_ui.py tests/ui/test_gsp01c_warning_slot_ui.py
fi
sha256sum "$OUT/src/recoryn/ui/main.py" "$OUT/src/recoryn/ui/content.py" | cut -c1-16
