"""D08 backup r6 (root, usage-limit warning 89%): refresh orchestration records with all active units since r5. No git writes here."""
import json
import subprocess
from pathlib import Path

REPO = Path("D:/project/Recoryn")
OUT = REPO / "build/d08-backup/r6"
OUT.mkdir(parents=True, exist_ok=True)


def remote(branch: str) -> str:
    return subprocess.run(["git", "ls-remote", "https://github.com/gangdonggilstudy/Recoryn.git", f"refs/heads/{branch}"],
                          cwd=REPO, capture_output=True, text=True).stdout.split()[0]


prev = json.loads((REPO / "build/d08-backup/r5/records-spec.json").read_text("utf8"))["files"]
OK = {".md", ".json", ".py", ".txt", ".diff", ".log", ".jsonl", ".patch", ".sh"}
UNITS = ["build/d06-onboarding", "build/orchestrator-tools", "build/d08-backup", "build/ci-observations",
         "build/gs-p01a", "build/gs-p01b", "build/gs-p01c", "build/gs-p01-contract", "build/gs-p03-contract",
         "build/gs-p03b", "build/gs-p03a", "build/g-p12c", "build/g11b-live-tick-defense",
         "build/g-p13b-contract", "build/g-p13b-a", "build/g-p13b-ce", "build/g-p13b-cf", "build/g-p13b-ci",
         "build/g-p13b-d", "build/g-p13b-cef", "build/g-p13b-cef-head-recheck", "build/g-p16b-contract",
         "build/g-p16b-1", "build/ci-timing-01", "build/test-codec-order-s3", "build/g04-f3-hold-u2-scope",
         "build/g04-f3-hold-u2-docs", "build/g04-f3-hold-u2-docs-review", "build/g04-f3-hold-u2-product-review",
         "build/g04-f3-hold-u2-ci-r22", "build/gs-p01-x1-tick-fix", "build/g09a-d28-g1u", "build/gs-p01-obs1-fix"]
UNITS += [f"build/g04-f3-hold-u2-implementation/fix-r{n}" for n in range(17, 24)]
SKIP_PARTS = {"runs", "__pycache__", "clone", "pytest-temp", "tmp", "temp", "basetemp", "dist", "prof", "snapshots",
              "work-trees", "site-packages", "node_modules", ".pytest_cache"}
SINGLE = ["build/orchestrator-current.json", "build/orchestrator-checkpoint.md", "build/orchestrator-watchdog/fleet-events.log",
          "build/orchestrator-watchdog/status.json", "build/orchestrator-watchdog/config.json",
          "build/orchestrator-watchdog/process.json"]
files = dict(prev)
skipped = 0


def ok(path: Path, root: str = "") -> bool:
    parts = path.relative_to(REPO).parts
    sub = path.relative_to(REPO / root).parts if root else parts
    if any("evidence" in q or "observations" in q or q.startswith("repro") for q in sub[:-1]):
        return False
    if len(sub) > 3 and "candidate" not in sub and "tools" not in sub and "compose" not in sub:
        return False
    if any(p in SKIP_PARTS or p.startswith(("tree", "qa-exact", "pytest-of")) for p in parts):
        return False
    # extracted archive trees (src/tests outside a candidate folder) are regenerable and large
    if ("src" in parts or "tests" in parts) and "candidate" not in parts and "base" not in parts:
        return False
    return path.is_file() and path.suffix in OK and path.stat().st_size <= 1_000_000 and not path.name.endswith("-result.json")


for root in UNITS:
    base = REPO / root
    if base.is_dir():
        for path in sorted(base.rglob("*")):
            if ok(path, root):
                rel = path.relative_to(REPO).as_posix()
                files[rel] = rel
            elif path.is_file():
                skipped += 1
for rel in SINGLE:
    if (REPO / rel).is_file():
        files[rel] = rel
files = {k: v for k, v in files.items() if (REPO / v).exists()}
(OUT / "records-message.txt").write_text(
    "backup: Recoryn orchestration records at the usage warning [skip ci]\n"
    "\n"
    "Refreshes the orchestration records with every unit active since the\n"
    "last backup: the published G-P12c, GS-P03b and G11b packages, the\n"
    "pending G-P13b and CI-TIMING-01 publish packages, the U2 R22 diagnosis\n"
    "and fix-r23 work in progress, GS-P03a, G-P16b-1, the decisions and the\n"
    "orchestrator checkpoint for resuming after a usage stop.\n",
    "utf8", newline="\n")
(OUT / "records-spec.json").write_text(json.dumps({
    "branch": "backup/orchestration-records", "parent": remote("backup/orchestration-records"),
    "message_file": "build/d08-backup/r6/records-message.txt", "files": files,
    "max_bytes": 150 * 1024 * 1024}, indent=2) + "\n", "utf8")
print("records", len(files), "new vs r5", len(set(files) - set(prev)), "skipped", skipped,
      "bytes", sum((REPO / p).stat().st_size for p in files.values()))
