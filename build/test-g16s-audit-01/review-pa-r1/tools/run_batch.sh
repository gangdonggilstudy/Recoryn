#!/bin/sh
# review-pa-r1 (w5:pA): sequential runs, one pytest process at a time.
cd /d/project/Recoryn/build/test-g16s-audit-01/review-pa-r1 || exit 1
P=/d/project/Recoryn/.venv/Scripts/python.exe
S=tests/ui/test_device_policy_ui.py::test_a_saved_choice_reaches_only_new_snapshots
M=tests/ui/test_device_policy_ui.py
L6=6000000000
run() { $P -I tools/pa_run.py "$@"; }
# (2a) shortened receipt lifetime 6 s via within.__defaults__
run L6-base-orig base-orig --lifetime $L6 $S
run L6-base-fix  base-fix  --lifetime $L6 $S
run L6-u2-orig   u2-orig   --lifetime $L6 $S
run L6-u2-fix    u2-fix    --lifetime $L6 $S
# (2b) real 30 s receipt, no product patch: 0.25 s sleep before each S row setup
run RT-base-orig base-orig --delay 0.25 $S
run RT-base-fix  base-fix  --delay 0.25 $S
run RT-u2-orig   u2-orig   --delay 0.25 $S
run RT-u2-fix    u2-fix    --delay 0.25 $S
# (1) masking checks: product audit failure / lost cadence must surface, not pass
run MUT-audit-unavailable-L6 base-fix --lifetime $L6 --mutant audit_unavailable $S
run MUT-never-due-L6         base-fix --lifetime $L6 --mutant coordinator_never_due $S
# whole module, no harness, normal lifetime
run MOD-base-fix base-fix --no-harness $M
run MOD-u2-fix   u2-fix   --no-harness $M
echo BATCH_DONE
