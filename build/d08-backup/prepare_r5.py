"""D08 backup r3 (root, periodic >3 h): U2 R16 WIP on its task branch + records refresh. No git writes here."""
import json
import subprocess
from pathlib import Path

REPO = Path("D:/project/Recoryn")
OUT = REPO / "build/d08-backup/r5"
OUT.mkdir(parents=True, exist_ok=True)


def remote(branch: str) -> str:
    return subprocess.run(["git", "ls-remote", "https://github.com/gangdonggilstudy/Recoryn.git", f"refs/heads/{branch}"],
                          cwd=REPO, capture_output=True, text=True).stdout.split()[0]


r16 = REPO / "build/g04-f3-hold-u2-implementation/fix-r16/candidate"
changed = {}
for rel in ["src/recoryn/storage/library.py", "tests/unit/test_library_db_lanes.py"]:
    data = (r16 / rel).read_bytes()
    assert b"\r" not in data
    changed[rel] = (r16 / rel).relative_to(REPO).as_posix()
(OUT / "u2-message.txt").write_text(
    "wip: G04-F3-HOLD U2 FIX-R16 work in progress\n"
    "\n"
    "Task-branch backup under D08, not a main publish. Snapshot of the R16\n"
    "candidate files that differ from R15: the storage library fixes for the\n"
    "product recheck r7 findings and the lane tests. The author gate, the\n"
    "mutation batch and the exact-tree QA are still pending.\n",
    "utf8", newline="\n")
(OUT / "u2-spec.json").write_text(json.dumps({
    "branch": "task/g04-f3-hold-u2", "parent": remote("task/g04-f3-hold-u2"),
    "message_file": "build/d08-backup/r5/u2-message.txt", "files": changed}, indent=2) + "\n", "utf8")

prev = json.loads((REPO / "build/d08-backup/r4/records-spec.json").read_text("utf8"))["files"]
OK = {".md", ".json", ".py", ".txt", ".diff", ".log", ".jsonl", ".patch", ".sh"}
TOP = ["build/d06-onboarding", "build/d08-backup/r5", "build/orchestrator-tools", "build/ci-evidence",
       "build/priv-qtimer-s3", "build/priv-qtimer-s3/review-pb-r1", "build/priv-qtimer-s3/publish",
       "build/gs-p01-contract", "build/gs-p01-contract/root-eval", "build/gs-p01-obs1",
       "build/g09a-d28-g1u", "build/g09a-d28-g1u/root-eval", "build/test-ui-receipt-sweep-01",
       "build/g04-f3-hold-u2-implementation/fix-r16", "build/g04-f3-hold-u2-docs-review",
       "build/g04-f3-hold-u2-docs/r4-d06", "build/test-g16s-audit-01/publish", "build/test-g16s-audit-01/review-pa-r2",
       "build/g04-f3-hold-u2-scope", "build", "build/gs-p01-obs1-fix", "build/gs-p01-obs1-fix/review-pa-r1", "build/gs-p01-contract/r2", "build/gs-p01-contract/r2-review-pa", "build/g09a-d28-g1u/r2", "build/g09a-d28-g1u/r3", "build/g09a-d28-g1u/impl", "build/test-ui-receipt-02", "build/test-ui-receipt-02/review-root-r1", "build/test-ui-receipt-02/publish", "build/g04-f3-hold-u2-docs/r4b-d06", "build/g04-f3-hold-u2-product-review", "build/g-p12c", "build/gs-p01a", "build/g04-f3-hold-u2-product-review/recheck-r8-evidence", "build/gs-p01-obs1-fix/r2", "build/gs-p01-contract/r3"]
REC = ["build/priv-qtimer-s3/candidate", "build/priv-qtimer-s3/candidate-r1-docs", "build/priv-qtimer-s3/candidate-r2-docs",
       "build/priv-qtimer-s3/publish/candidate", "build/test-g16s-audit-01/publish/candidate",
       "build/g04-f3-hold-u2-implementation/fix-r16/candidate", "build/g04-f3-hold-u2-docs/r4-d06/candidate", "build/gs-p01-obs1-fix/candidate", "build/test-ui-receipt-02/candidate", "build/test-ui-receipt-02/publish/candidate", "build/g04-f3-hold-u2-docs/r4b-d06/candidate"]
SINGLE = ["build/orchestrator-current.json", "build/orchestrator-watchdog/fleet-events.log",
          "build/orchestrator-watchdog/status.json", "build/orchestrator-watchdog/config.json",
          "build/orchestrator-watchdog/process.json"]
files = dict(prev)


def add(path: Path) -> None:
    rel = path.relative_to(REPO).as_posix()
    if path.is_file() and path.stat().st_size <= 3_000_000 and "-result.json" not in rel:
        files[rel] = rel


for root in TOP:
    base = REPO / root
    if base.is_dir():
        for path in sorted(base.iterdir()):
            if path.suffix in OK and (root != "build" or path.suffix in {".json", ".md"}):
                add(path)
for root in REC:
    base = REPO / root
    if base.is_dir():
        for path in sorted(base.rglob("*")):
            if "__pycache__" not in path.parts:
                add(path)
for rel in SINGLE:
    add(REPO / rel)
files = {k: v for k, v in files.items() if (REPO / v).exists()}
(OUT / "records-message.txt").write_text(
    "backup: Recoryn orchestration records after reboot 2 [skip ci]\n"
    "\n"
    "Adds the PRIV-QTIMER-S3 candidate, reviews and publish package, the\n"
    "GS-P01 contract and decisions, the G1U scope and decisions, the UI\n"
    "receipt sweep, the R16 work in progress and the CI evidence.\n",
    "utf8", newline="\n")
(OUT / "records-spec.json").write_text(json.dumps({
    "branch": "backup/orchestration-records", "parent": remote("backup/orchestration-records"),
    "message_file": "build/d08-backup/r5/records-message.txt", "files": files,
    "max_bytes": 120 * 1024 * 1024}, indent=2) + "\n", "utf8")
print("u2 files", len(changed), "records", len(files), "bytes", sum((REPO / p).stat().st_size for p in files.values()))
