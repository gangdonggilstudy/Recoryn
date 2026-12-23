"""Print the report tables from the decomp JSON files (reads only; writes nothing).

usage: python -I summarize.py DECOMP_DIR
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

root = Path(sys.argv[1])


def load(name: str) -> dict:
    return json.loads((root / name).read_text(encoding="utf-8"))


print("## per-trace wall (s): mean / median / p90 / max")
for name in (
    "base-plain.json", "base-plain-2.json", "r16-plain.json", "r16-plain-2.json",
    "base.json", "r16.json", "base-cov-plain.json", "r16-cov-plain.json",
    "base-cov.json", "r16-cov.json",
):
    w = load(name)["per_trace_wall_seconds"]
    print(f"{name:22s} {w['mean']:.3f} {w['median']:.3f} {w['p90']:.3f} {w['max']:.3f}")

print("\n## per-trace R16/BASE ratio over the same 61 trace ids")
for b, r in (("base-plain.json", "r16-plain.json"), ("base-plain-2.json", "r16-plain-2.json"),
             ("base.json", "r16.json"), ("base-cov-plain.json", "r16-cov-plain.json"),
             ("base-cov.json", "r16-cov.json")):
    bb = {i["id"]: i["seconds"] for i in load(b)["per_trace"]}
    rr = {i["id"]: i["seconds"] for i in load(r)["per_trace"]}
    assert bb.keys() == rr.keys()
    ratios = sorted(rr[k] / bb[k] for k in bb)
    print(f"{r:22s} sum-ratio {sum(rr.values()) / sum(bb.values()):.2f}  median-ratio "
          f"{statistics.median(ratios):.2f}  min {ratios[0]:.2f}  max {ratios[-1]:.2f}")


def table(name: str) -> None:
    d = load(name)
    s = d["stats"]
    trace_ms = d["per_trace_wall_seconds"]["mean"] * 1000

    def g(key: str, field: str = "per_trace_incl_ms") -> float:
        return s.get(key, {}).get(field, 0.0)

    def c(key: str) -> float:
        return s.get(key, {}).get("per_trace_count", 0.0)

    b = d["decomposition_per_trace_ms"]
    cp_out = b["check_path.outside_identity"]
    rows = [
        ("sqlite3.connect (ro)", c("sqlite3.connect:ro"), g("sqlite3.connect:ro")),
        ("sqlite3.connect (rw)", c("sqlite3.connect:rw"), g("sqlite3.connect:rw")),
        ("_configure (ro)", c("owner._configure:ro"), g("owner._configure:ro")),
        ("_configure (rw)", c("owner._configure:rw"), g("owner._configure:rw")),
        ("Connection.close (ro)", c("conn.close:ro"), g("conn.close:ro")),
        ("Connection.close (rw)", c("conn.close:rw"), g("conn.close:rw")),
        ("_DatabaseIdentity.check", c("identity.check"), g("identity.check")),
        ("check_path outside identity", d["decomposition_counts_per_trace"]["check_path outside identity"], cp_out),
    ]
    total = sum(r[2] for r in rows)
    r_only = g("sqlite3.connect:ro") + g("owner._configure:ro") + g("conn.close:ro") + g("identity.check") + cp_out
    print(f"\n## {name}: trace mean {trace_ms:.1f} ms  (coverage={d['meta']['coverage'].get('active')})")
    print("| item | calls/trace | ms/trace | % of trace |")
    for label, count, ms in rows:
        print(f"| {label} | {count:.1f} | {ms:.1f} | {ms / trace_ms * 100:.1f}% |")
    print(f"| sum (all rows) | | {total:.1f} | {total / trace_ms * 100:.1f}% |")
    print(f"| sum (R conn only + identity + check_path) | | {r_only:.1f} | {r_only / trace_ms * 100:.1f}% |")
    print("buckets:", json.dumps(b, ensure_ascii=False))
    micro = d.get("micro_us", {})
    pooled_reval = micro.get("pooled.journal_mode+user_version", {}).get("median", 0.0) / 1000
    opens = c("owner._open:R")
    kept_reval = opens * pooled_reval
    removable_conn = (
        b["R.open.connect"]
        + b["R.open.configure.set_pragmas(foreign_keys,busy_timeout,query_only)"]
        + b["R.open.configure.journal_mode"]
        + b["R.open.configure.user_version"]
        - kept_reval
        + b["R.open.other"]
        + b["R.release.close"]
    )
    identity_open = b["R.open.identity_check(x2)"]
    remaining_identity = b["identity_check.outside_open"]
    print(
        f"pool estimate: removable connection part {removable_conn:.1f} ms "
        f"(kept re-validation {kept_reval:.2f} ms = {opens:.1f} x {pooled_reval * 1000:.1f} us), "
        f"+ identity in _open {identity_open:.1f} ms (if pooled reuse skips _open) "
        f"=> {removable_conn + identity_open:.1f} ms ({(removable_conn + identity_open) / trace_ms * 100:.1f}%); "
        f"half of identity-in-_open kept => {removable_conn + identity_open / 2:.1f} ms"
    )
    print(
        f"remaining: identity outside _open {remaining_identity:.1f} ms, check_path outside identity "
        f"{cp_out:.1f} ms => {remaining_identity + cp_out:.1f} ms ({(remaining_identity + cp_out) / trace_ms * 100:.1f}%); "
        f"business execute ro {b['execute.business.ro(first stmt on fresh R incl. schema load)']:.1f} "
        f"rw {b['execute.business.rw(L/M/W lanes)']:.1f}; rest {b['rest(python logic, files, clone, etc.)']:.1f}"
    )
    callers = [x for x in d["callers"] if x["name"] == "identity.check"]
    print("identity.check callers:", ", ".join(f"{x['caller']} {x['per_trace_count']:.1f}/{x['per_trace_incl_ms']:.1f}ms" for x in callers))
    cps = [x for x in d["callers"] if x["name"].startswith("check_path@") and x["caller"] != "_library_db:read"]
    print("check_path callers (outside identity, top 6):", ", ".join(
        f"{x['caller']} {x['per_trace_count']:.1f}/{x['per_trace_incl_ms']:.1f}ms" for x in cps[:6]))
    if micro:
        print("micro median us:", json.dumps({k: v["median"] for k, v in micro.items()}))
    inst = d["instrumentation"]
    print("instrumentation: wrapped calls/trace", inst["wrapped_calls_per_trace"], "overhead ns/call",
          inst["wrapper_overhead_with_caller_ns_per_call"], "est ms/trace", inst["estimated_wrapper_overhead_ms_per_trace"])


for name in ("base.json", "r16.json", "base-cov.json", "r16-cov.json"):
    table(name)
