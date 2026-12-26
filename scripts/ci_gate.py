"""CI-SHARDS aggregate status (docs/testing/ci-shards-cases.md §5): exit 0 only when every needed
job succeeded. `failure`, `cancelled` and `skipped` all fail; so do a missing, unreadable or
different set of needs.

  NEEDS='${{ toJSON(needs) }}' python scripts/ci_gate.py --expect static-311 shard-311 coverage-311
"""

from __future__ import annotations

import argparse
import json
import os
import sys


def gate(needs_json: str | None, expected: list[str]) -> tuple[int, list[str]]:
    if not needs_json:
        return 1, ["NEEDS_MISSING"]
    try:
        needs = json.loads(needs_json)
    except ValueError:
        return 1, ["NEEDS_INVALID"]
    if not isinstance(needs, dict) or sorted(needs) != sorted(expected):
        names = sorted(needs) if isinstance(needs, dict) else []
        return 1, [f"NEEDS_MISMATCH {names} != {sorted(expected)}"]
    lines, ok = [], True
    for name in expected:
        entry = needs[name]
        result = entry.get("result") if isinstance(entry, dict) else None
        lines.append(f"{name}: {result}")
        ok = ok and result == "success"
    return (0 if ok else 1), lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="CI-SHARDS aggregate status")
    parser.add_argument("--expect", nargs="+", required=True)
    args = parser.parse_args(argv)
    code, lines = gate(os.environ.get("NEEDS"), args.expect)
    for line in lines:
        print(line)
    print("CI-GATE " + ("success" if code == 0 else "failure"))
    return code


if __name__ == "__main__":
    sys.exit(main())
