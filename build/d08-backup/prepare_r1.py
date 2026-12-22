"""D08 backup r1 (root): write specs + messages for three branches. No git writes here."""
import hashlib
import json
from pathlib import Path

REPO = Path("D:/project/Recoryn")
OUT = REPO / "build/d08-backup/r1"
OUT.mkdir(parents=True, exist_ok=True)
sha = lambda b: hashlib.sha256(b).hexdigest()

# 1. TEST-G16S-AUDIT-01 task branch
audit = {
    "tests/ui/test_device_policy_ui.py": "build/test-g16s-audit-01/candidate/tests/ui/test_device_policy_ui.py",
    "docs/testing/g16-device-policy-cases.md": "build/test-g16s-audit-01/candidate/docs/testing/g16-device-policy-cases.md",
}
for rel, src in audit.items():
    assert b"\r" not in (REPO / src).read_bytes()
(OUT / "audit-message.txt").write_text(
    "wip: drive the G16-S fixture's deletion-history audit (TEST-G16S-AUDIT-01)\n"
    "\n"
    "Task-branch backup under D08, not a main publish. The module fixture\n"
    "stops the window timer, so the periodic deletion-history audit never\n"
    "ran and the 30 s receipt expired mid-module. Each S case now asks the\n"
    "window's own audit coordinator, waits for a started audit and checks\n"
    "READY. The G16 case document records the fixture interpretation.\n"
    "\n"
    "Author gate: exact code tree CRLF suite 31239 passed, coverage budgets\n"
    "and wheel pass. Non-author review is pending.\n",
    "utf8", newline="\n")
(OUT / "audit-spec.json").write_text(json.dumps({
    "branch": "task/test-g16s-audit-01", "parent": "cf1e561f8972f19c72f1417590fca8e69cdb6cde",
    "message_file": "build/d08-backup/r1/audit-message.txt", "files": audit}, indent=2) + "\n", "utf8")

# 2. U2 task branch (parent filled after the audit commit exists)
spec23 = json.loads((REPO / "build/g04-f3-hold-u2-implementation/fix-r15/spec-exact23-r15.json").read_text("utf8"))
u2 = {}
for rel, meta in spec23["files"].items():
    data = (REPO / meta["source"]).read_bytes()
    assert b"\r" not in data and sha(data) == meta["lf_sha256"], rel
    u2[rel] = meta["source"]
assert len(u2) == 23
(OUT / "u2-message.txt").write_text(
    "wip: G04-F3-HOLD U2 FIX-R15 candidate on the audit fixture\n"
    "\n"
    "Task-branch backup under D08, not a main publish. The exact 23 files of\n"
    "unit G04-F3-HOLD-U2 (runtime 7, tests 12, docs 4) at FIX-R15, on top of\n"
    "TEST-G16S-AUDIT-01. The four documents are the earlier final drafts and\n"
    "will be replaced. The product recheck and exact-tree QA are pending.\n",
    "utf8", newline="\n")
(OUT / "u2-spec.json").write_text(json.dumps({
    "branch": "task/g04-f3-hold-u2", "parent": None,
    "message_file": "build/d08-backup/r1/u2-message.txt", "files": u2}, indent=2) + "\n", "utf8")

# 3. orchestration records (orphan, no tests -> skip ci)
SKIP_DIRS = {"runs", "clone", "pytest-temp", "__pycache__", "dist", "prof", "tree", "qa-exact23-r1",
             "qa-exact25-r1", "qa-exact1-r1", "snapshots"}
TOP_ONLY = [
    "build/orchestrator-tools", "build/d06-onboarding", "build/d08-backup", "build/d08-backup/r1",
    "build/g04-f3-hold-u2-scope", "build/test-g16s-audit-01",
    "build/g04-f3-hold-u2-implementation/fix-r12", "build/g04-f3-hold-u2-implementation/fix-r13",
    "build/g04-f3-hold-u2-implementation/fix-r14", "build/g04-f3-hold-u2-implementation/fix-r15",
    "build/g04-f3-hold-u2-docs/final",
]
RECURSIVE = [
    "build/g04-f3-hold-u2-implementation/fix-r14/candidate", "build/g04-f3-hold-u2-implementation/fix-r15/candidate",
    "build/g04-f3-hold-u2-docs/final/candidate",
    "build/test-g16s-audit-01/candidate", "build/test-g16s-audit-01/base",
]
singles = [
    "build/orchestrator-current.json",
    "build/orchestrator-watchdog/config.json", "build/orchestrator-watchdog/config.before-d06.json",
    "build/orchestrator-watchdog/fleet-events.log", "build/orchestrator-watchdog/process.json",
    "build/orchestrator-watchdog/status.json",
    "build/g04-f3-hold-u2-implementation/fix-r14/qa-exact23-r1/qa.json",
    "build/g04-f3-hold-u2-implementation/fix-r15/qa-exact23-r1/qa.json",
    "build/test-g16s-audit-01/qa-exact1-r1/qa.json",
    "build/g04-f3-hold-u2-product-review/report.md",
] + [f"build/g04-f3-hold-u2-product-review/recheck-r{n}.md" for n in range(1, 7)]
OK_SUFFIX = {".md", ".json", ".py", ".txt", ".diff", ".log", ".jsonl", ".patch"}
records = {}
def add(path):
    rel = path.relative_to(REPO).as_posix()
    if path.is_file() and path.stat().st_size <= 3_000_000 and "-result.json" not in rel:
        records[rel] = rel
for root in TOP_ONLY:
    for path in sorted((REPO / root).iterdir()):
        if path.is_file() and path.suffix in OK_SUFFIX:
            add(path)
for root in RECURSIVE:
    for path in sorted((REPO / root).rglob("*")):
        if "__pycache__" not in path.parts:
            add(path)
for rel in singles:
    if (REPO / rel).exists():
        add(REPO / rel)
for summary in sorted((REPO / "build/test-g16s-audit-01/runs").glob("*/*.json")):
    add(summary)
(OUT / "records-message.txt").write_text(
    "backup: Recoryn orchestration records [skip ci]\n"
    "\n"
    "Orphan backup branch under D08. It holds root records, unit reports,\n"
    "decisions, candidates, scripts and small evidence from build/, which is\n"
    "ignored on main. It holds no runnable project tree.\n",
    "utf8", newline="\n")
(OUT / "records-spec.json").write_text(json.dumps({
    "branch": "backup/orchestration-records", "parent": None,
    "message_file": "build/d08-backup/r1/records-message.txt", "files": records,
    "max_bytes": 60 * 1024 * 1024}, indent=2) + "\n", "utf8")
total = sum((REPO / p).stat().st_size for p in records)
print("audit", len(audit), "u2", len(u2), "records", len(records), "bytes", total)
