"""CI-SHARDS (docs/testing/ci-shards-cases.md): split the core suite into K shards by test file,
deterministically, and verify that the shards ran every collected test exactly once.

  plan   --shard I/K --out ARGS [--plan PLAN] [--weights FILE] [--root DIR]
         writes shard I's test files (one per line, for `pytest @ARGS`) and its plan record
  verify --dir DIR --count K --collected FILE [--root DIR]
         checks the shard artifacts (DIR/<name>/shard-plan.json, junit.xml, .coverage) against
         `pytest --collect-only -q` output (FILE) before the coverage data is combined

The plan is a pure function of (the test files, the weights, K): longest weight first, ties by
path, each file to the least loaded shard (ties by fewer files, then shard number). Standard
library only.
Exit codes: 0 ok, 1 a verify finding, 2 bad input.
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import math
import os
import sys
import xml.etree.ElementTree as ElementTree  # the junit files are written by this CI's pytest
from pathlib import Path
from typing import Any

WEIGHTS = Path(__file__).with_name("ci_shard_weights.json")
PATTERNS = ("test_*.py", "*_test.py")  # pytest's default python_files
NORECURSE = ("*.egg", ".*", "_darcs", "build", "CVS", "dist", "node_modules", "venv", "{arch}")
NORECURSE_EXTRA = ("__pycache__",)


class ShardError(Exception):
    """A closed input refusal; args[0] is the code."""


def order_key(path: str) -> tuple[str, ...]:
    """pytest's visiting order: directory entries by name, depth first."""
    return tuple(path.split("/"))


def discover(root: Path) -> list[str]:
    """The candidate test files under ROOT/tests, as posix paths relative to ROOT."""
    found: list[str] = []
    skip = NORECURSE + NORECURSE_EXTRA
    for folder, dirs, files in os.walk(root / "tests"):
        dirs[:] = [d for d in dirs if not any(fnmatch.fnmatch(d, p) for p in skip)]
        for name in files:
            if any(fnmatch.fnmatch(name, p) for p in PATTERNS):
                found.append((Path(folder) / name).relative_to(root).as_posix())
    return sorted(found, key=order_key)


def _weight(value: Any) -> float:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise ShardError("BAD_WEIGHT")
    number = float(value)
    if not math.isfinite(number) or number < 0:
        raise ShardError("BAD_WEIGHT")
    return number


def load_weights(path: Path) -> tuple[dict[str, float], float, str]:
    """(file weights, default, sha256 prefix). The file's weights and default are > 0; the hash
    is of LF bytes, so an autocrlf checkout gives the same value."""
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    data = json.loads(raw)
    default = _weight(data["default_s"])
    weights: dict[str, float] = {}
    for name, value in data["files"].items():
        key = name.replace("\\", "/")
        if key in weights:
            raise ShardError("DUPLICATE_PATH")
        weights[key] = _weight(value)
    if default <= 0 or any(w <= 0 for w in weights.values()):
        raise ShardError("BAD_WEIGHT")
    return weights, default, hashlib.sha256(raw).hexdigest()[:16]


def assign(files: list[str], weights: dict[str, float], default: float, k: int) -> list[list[str]]:
    """LPT: longest first (ties by path), each to the least loaded shard; a load tie goes to the
    shard with fewer files, then the lower number (so zero weights never leave a shard empty
    while files remain). Each shard keeps the global order (a subsequence of the sorted list)."""
    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ShardError("BAD_SHARD")
    paths = [f.replace("\\", "/") for f in files]
    if len(set(paths)) != len(paths):
        raise ShardError("DUPLICATE_PATH")
    default = _weight(default)
    weight = {p: _weight(weights[p]) if p in weights else default for p in paths}
    loads = [0.0] * k
    shards: list[list[str]] = [[] for _ in range(k)]
    for path in sorted(paths, key=lambda p: (-weight[p], order_key(p))):
        target = min(range(k), key=lambda j: (loads[j], len(shards[j]), j))
        shards[target].append(path)
        loads[target] += weight[path]
    return [sorted(shard, key=order_key) for shard in shards]


def parse_shard(text: str) -> tuple[int, int]:
    try:
        left, right = text.split("/")
        index, count = int(left), int(right)
    except ValueError:
        raise ShardError("BAD_SHARD") from None
    if count < 1 or not 1 <= index <= count:
        raise ShardError("BAD_SHARD")
    return index, count


def plan(args: argparse.Namespace) -> int:
    index, count = parse_shard(args.shard)
    root = Path(args.root)
    files = discover(root)
    weights, default, digest = load_weights(Path(args.weights))
    shards = assign(files, weights, default, count)
    mine = shards[index - 1]
    if not mine:  # pytest with no file argument would run the whole testpaths
        raise ShardError("EMPTY_SHARD")
    load = sum(weights.get(f, default) for f in mine)
    total = sum(weights.get(f, default) for f in files)
    stale = len(set(weights) - set(files))
    record = {
        "shard": index,
        "count": count,
        "weights": digest,
        "commit": os.environ.get("GITHUB_SHA", "local"),
        "attempt": os.environ.get("GITHUB_RUN_ATTEMPT", "0"),
        "files": mine,
    }
    Path(args.out).write_text("\n".join(mine) + "\n", encoding="utf-8", newline="\n")
    Path(args.plan).write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(
        f"CI-SHARD {index}/{count} files={len(mine)} weight={load:.1f} total={total:.1f} "
        f"weights={digest} commit={record['commit']} attempt={record['attempt']} stale={stale}"
    )
    return 0


def junit_counts(path: Path) -> tuple[int, int, list[str]]:
    """(testcases, collection skips, collection-error testcase names)."""
    total, skipped, errors = 0, 0, []
    for case in ElementTree.parse(path).getroot().iter("testcase"):
        total += 1
        skip = case.find("skipped")
        if skip is not None and skip.get("message") == "collection skipped":
            skipped += 1
        error = case.find("error")
        if error is not None and error.get("message") == "collection failure":
            errors.append(f"{case.get('classname', '')}.{case.get('name', '')}")
    return total, skipped, errors


def check(directory: Path, count: int, collected: list[str], root: Path) -> list[str]:
    """Findings in a fixed order (artifacts, records, sets, counts); empty means OK."""
    findings: list[str] = []
    records: dict[int, list[tuple[Path, dict[str, Any]]]] = {}
    for artifact in sorted(p for p in directory.iterdir() if p.is_dir()):
        plan_file = artifact / "shard-plan.json"
        if not plan_file.is_file():
            findings.append(f"BAD_ARTIFACT {artifact.name}")
            continue
        record = json.loads(plan_file.read_text(encoding="utf-8"))
        shard = record.get("shard")
        if not isinstance(shard, int) or isinstance(shard, bool) or not 1 <= shard <= count:
            findings.append(f"BAD_SHARD {artifact.name}")
            continue
        records.setdefault(shard, []).append((artifact, record))
    for shard in range(1, count + 1):
        if shard not in records:
            findings.append(f"MISSING_SHARD {shard}")
        elif len(records[shard]) > 1:
            findings.append(f"DUPLICATE_SHARD {shard}")
    single = {shard: items[0] for shard, items in records.items() if len(items) == 1}
    for field, code in (
        ("count", "COUNT_MISMATCH"),
        ("weights", "WEIGHTS_MISMATCH"),
        ("commit", "COMMIT_MISMATCH"),
    ):
        values = {str(record.get(field)) for _, record in single.values()}
        if field == "count":
            values.add(str(count))
        if len(values) > 1:
            findings.append(f"{code} {sorted(values)}")
    for shard, (artifact, _) in sorted(single.items()):
        if not (artifact / ".coverage").is_file():
            findings.append(f"MISSING_COVERAGE {shard}")
        if not (artifact / "junit.xml").is_file():
            findings.append(f"MISSING_JUNIT {shard}")
    owner: dict[str, int] = {}
    for shard, (_, record) in sorted(single.items()):
        for name in record.get("files", []):
            if name in owner:
                findings.append(f"OVERLAP {name}")
            owner.setdefault(name, shard)
    with_items = {node.split("::", 1)[0] for node in collected}
    candidates = set(discover(root))
    if not findings or all(f.startswith(("MISSING_COVERAGE", "MISSING_JUNIT")) for f in findings):
        findings += [
            f"UNASSIGNED {name}" for name in sorted(with_items - set(owner), key=order_key)
        ]
        findings += [f"UNKNOWN {name}" for name in sorted(set(owner) - candidates, key=order_key)]
    total = 0
    for shard, (artifact, _) in sorted(single.items()):
        junit = artifact / "junit.xml"
        if not junit.is_file():
            continue
        cases, skips, errors = junit_counts(junit)
        findings += [f"COLLECTION_ERROR {shard} {name}" for name in errors]
        total += cases - skips
    if not findings and total != len(collected):
        findings.append(f"NODE_COUNT {total}!={len(collected)}")
    return findings


def verify(args: argparse.Namespace) -> int:
    count = int(args.count)
    collected = [
        line.strip()
        for line in Path(args.collected).read_text(encoding="utf-8", errors="replace").splitlines()
        if "::" in line
    ]
    findings = check(Path(args.dir), count, collected, Path(args.root))
    if findings:
        for finding in findings:
            print(finding)
        return 1
    attempts = []
    files = 0
    for artifact in sorted(p for p in Path(args.dir).iterdir() if p.is_dir()):
        record = json.loads((artifact / "shard-plan.json").read_text(encoding="utf-8"))
        attempts.append((record["shard"], str(record.get("attempt"))))
        files += len(record["files"])
    empty = files - len({node.split("::", 1)[0] for node in collected})
    print(
        f"OK shards={count} files={files} nodes={len(collected)} empty={empty} "
        f"attempts={','.join(a for _, a in sorted(attempts))}"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="CI-SHARDS plan and verify")
    sub = parser.add_subparsers(dest="command", required=True)
    p_plan = sub.add_parser("plan")
    p_plan.add_argument("--shard", required=True)
    p_plan.add_argument("--out", required=True)
    p_plan.add_argument("--plan", default="shard-plan.json")
    p_plan.add_argument("--weights", default=str(WEIGHTS))
    p_plan.add_argument("--root", default=".")
    p_verify = sub.add_parser("verify")
    p_verify.add_argument("--dir", required=True)
    p_verify.add_argument("--count", required=True)
    p_verify.add_argument("--collected", required=True)
    p_verify.add_argument("--root", default=".")
    args = parser.parse_args(argv)
    try:
        return plan(args) if args.command == "plan" else verify(args)
    except ShardError as error:
        print(f"CI-SHARD REFUSED {error.args[0]}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
