"""D08 backup r2 (root): AUDIT r2 doc on its task branch + records branch refresh. No git writes here."""
import json
import subprocess
from pathlib import Path

REPO = Path("D:/project/Recoryn")
OUT = REPO / "build/d08-backup/r2"
OUT.mkdir(parents=True, exist_ok=True)


def remote(branch: str) -> str:
    line = subprocess.run(["git", "ls-remote", "https://github.com/gangdonggilstudy/Recoryn.git", f"refs/heads/{branch}"],
                          cwd=REPO, capture_output=True, text=True).stdout.split()
    return line[0]


# AUDIT r2: same 2 paths, doc updated
(OUT / "audit-message.txt").write_text(
    "wip: correct the G16-S audit fixture note after review R1\n"
    "\n"
    "Task-branch backup under D08, not a main publish. Review R1 asked for\n"
    "wording fixes only: fail is an acknowledgement path and is not refused,\n"
    "expiry happens only when the S run outlives the 30 s receipt, and the\n"
    "FAIL count of the mechanism run depends on speed. Test code unchanged.\n",
    "utf8", newline="\n")
(OUT / "audit-spec.json").write_text(json.dumps({
    "branch": "task/test-g16s-audit-01", "parent": remote("task/test-g16s-audit-01"),
    "message_file": "build/d08-backup/r2/audit-message.txt",
    "files": {
        "tests/ui/test_device_policy_ui.py": "build/test-g16s-audit-01/candidate/tests/ui/test_device_policy_ui.py",
        "docs/testing/g16-device-policy-cases.md": "build/test-g16s-audit-01/candidate/docs/testing/g16-device-policy-cases.md",
    }}, indent=2) + "\n", "utf8")

# records refresh: previous selection + new top-level records
prev = json.loads((REPO / "build/d08-backup/r1/records-spec.json").read_text("utf8"))["files"]
OK = {".md", ".json", ".py", ".txt", ".diff", ".log", ".jsonl", ".patch", ".sh"}
TOP = ["build/d06-onboarding", "build/d08-backup/r2", "build/g04-f3-hold-u2-scope", "build/test-g16s-audit-01",
       "build/test-g16s-audit-01/review-pa-r1", "build/test-g16s-audit-01/review-pa-r1/tools",
       "build/test-g16s-audit-01/review-pa-r1/runs", "build/gs-p01-reaudit", "build/g09a-legacy-remainder-survey",
       "build/g04-f3-hold-u2-docs/r3-d06", "build/priv-qtimer-s3", "build/orchestrator-tools",
       "build/g04-f3-hold-u2-product-review/recheck-r7-evidence"]
REC = ["build/g04-f3-hold-u2-docs/r3-d06/candidate", "build/test-g16s-audit-01/candidate"]
SINGLE = ["build/orchestrator-current.json", "build/orchestrator-watchdog/fleet-events.log",
          "build/orchestrator-watchdog/status.json", "build/orchestrator-watchdog/config.json",
          "build/g04-f3-hold-u2-product-review/recheck-r7.md"]
files = dict(prev)
def add(path: Path) -> None:
    rel = path.relative_to(REPO).as_posix()
    if path.is_file() and path.stat().st_size <= 3_000_000 and "-result.json" not in rel:
        files[rel] = rel
for root in TOP:
    base = REPO / root
    if base.is_dir():
        for path in sorted(base.iterdir()):
            if path.suffix in OK:
                add(path)
for root in REC:
    for path in sorted((REPO / root).rglob("*")):
        add(path)
for rel in SINGLE:
    add(REPO / rel)
files = {k: v for k, v in files.items() if (REPO / v).exists()}
(OUT / "records-message.txt").write_text(
    "backup: Recoryn orchestration records after the r1 worker units [skip ci]\n"
    "\n"
    "Adds the product recheck r7, the audit review R1, the watchdog checks,\n"
    "the GS-P01 re-audit, the legacy remainder survey, the U2 docs r3 draft,\n"
    "the PRIV-QTIMER-S3 diagnosis and the root decision R16-RECHECK-R7.\n",
    "utf8", newline="\n")
(OUT / "records-spec.json").write_text(json.dumps({
    "branch": "backup/orchestration-records", "parent": remote("backup/orchestration-records"),
    "message_file": "build/d08-backup/r2/records-message.txt", "files": files,
    "max_bytes": 80 * 1024 * 1024}, indent=2) + "\n", "utf8")
print("records", len(files), "bytes", sum((REPO / p).stat().st_size for p in files.values()))
