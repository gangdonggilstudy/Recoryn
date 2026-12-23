"""Summarize ob05-forced.jsonl: one row per run, then counts per branch.

usage: python -I -X utf8 summarize.py <out-dir>
"""

from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

out = Path(sys.argv[1])
rows = [json.loads(line) for line in (out / "ob05-forced.jsonl").read_text("utf8").splitlines()]
print("| 분기 | 회 | 첫 append 대기 ms | emit | 정지 뒤 mode | storage_failed | health | 치유 뒤 DB | "
      "닫기1 closing | 닫기1 DB | 닫기2 closing | 닫기 횟수 | 닫기 뒤 DB | slot 밖 예외 | 불일치 |")
print("|---|---:|---:|---|---|---|---|---|---|---|---|---:|---|---:|---:|")
counts: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
for row in rows:
    stop = row.get("after_stop", {})
    closes = row.get("closes", [])
    c1 = closes[0] if closes else {}
    c2 = closes[1] if len(closes) > 1 else {}
    print(
        f"| {row['branch']} | {row['run']} | {row.get('first_append_wait_ms')} | {row.get('emit', '—')} "
        f"| {stop.get('mode')} | {stop.get('storage_failed')} | {stop.get('health_status')} "
        f"| {row.get('db_after_heal')} | {c1.get('closing')} | {c1.get('db')} "
        f"| {c2.get('closing', '—')} | {row.get('closes_needed')} | {closes[-1].get('db') if closes else None} "
        f"| {row.get('reported_count')} | {len(row.get('mismatches', []))} |"
    )
    counts[row["branch"]]["runs"] += 1
    counts[row["branch"]]["as_expected"] += not row.get("mismatches")
    counts[row["branch"]][f"closes_needed={row.get('closes_needed')}"] += 1
    counts[row["branch"]][f"storage_failed={stop.get('storage_failed')}"] += 1
    counts[row["branch"]][f"db_after_close={closes[-1].get('db') if closes else None}"] += 1
    counts[row["branch"]][f"reported={row.get('reported_count')}"] += 1
    if row.get("probe_error"):
        counts[row["branch"]]["probe_error"] += 1
print()
for branch, counter in counts.items():
    print(branch, dict(sorted(counter.items())))
for row in rows:
    if row.get("mismatches"):
        print("MISMATCH", row["branch"], row["run"], row["mismatches"])
