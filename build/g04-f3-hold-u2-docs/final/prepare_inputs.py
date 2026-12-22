"""Freeze only assigned documentary inputs; no product imports or execution."""
from pathlib import Path
import hashlib
import json
import subprocess

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
BASE = "cf1e561f8972f19c72f1417590fca8e69cdb6cde"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    paths = [
        "docs/quality-system.md", "docs/collaboration/push-units.md",
        "build/g04-f3-hold-options/memo.md",
        "build/g04-f3-hold-options/root-decision.json",
        "build/g04-f3-hold-design/design-r1.md",
        "build/g04-f3-hold-design/design-r2.md",
        "build/g04-f3-hold-design/design-r3.md",
        "build/g04-f3-hold-design/adopted.json",
        "build/g04-f3-hold-design-review/report.md",
        "build/g04-f3-hold-design-review/recheck-r3.md",
        "build/g04-f3-hold-design-review/root-verdict-r1.json",
        "build/g04-f3-hold-design-review/root-verdict-r2.json",
        "build/g04-f3-hold-u1/report.md", "build/g04-f3-hold-u1/plan.md",
        "build/g04-f3-hold-u1/root-verdict.json",
        "build/g04-f3-hold-u1/f03-callsite-map-final.json",
        "build/g04-f3-hold-u1-review/report.md",
        "build/g04-f3-hold-u2-scope/proposal-r2.md",
        "build/g04-f3-hold-u2-scope/adopted.json",
        "build/g04-f3-hold-u2-scope-review/report.md",
        "build/g04-f3-hold-u2-scope-review/recheck-r2.md",
        "build/g04-f3-hold-u2-plan-review/report.md",
        "build/g04-f3-hold-u2-plan-review/recheck-r3.md",
        "build/g04-f3-hold-u2-implementation/plan.md",
        "build/g04-f3-hold-u2-implementation/plan-r2.md",
        "build/g04-f3-hold-u2-implementation/plan-r3.md",
        "build/g04-f3-hold-u2-implementation/plan-r4.md",
        "build/g04-f3-hold-u2-implementation/hand-oracle.json",
        "build/g04-f3-hold-u2-implementation/root-verdict-plan-r1.json",
        "build/g04-f3-hold-u2-implementation/stage-1-report.md",
        "build/g04-f3-hold-u2-implementation/stage-2-report-r9.md",
        "build/g04-f3-hold-u2-implementation/stage-3-report-r7.md",
        "build/g04-f3-hold-u2-implementation/fix-r1/r4-submission/report.md",
        "build/g04-f3-hold-u2-implementation/stage-2-am1/inventory-decisions.md",
        "build/g04-f3-hold-u2-implementation/stage-4-r3-cont/BASE-lineage-note.json",
        "build/g04-f3-hold-u2-implementation/stage-4-r4/entry-proof.json",
        "build/g04-f3-hold-u2-implementation/stage-4-r4/entry-boundary-final-audit.json",
        "build/g04-f3-hold-u2-implementation/report.md",
        "build/g04-f3-hold-u2-implementation/final.json",
        "build/g04-f3-hold-u2-implementation/seal.json",
        "build/g04-f3-hold-u2-implementation/fix-r1/plan.md",
        "build/g04-f3-hold-u2-implementation/fix-r1/static-audit.json",
        "build/g04-f3-hold-u2-implementation/fix-r1/masked-guard-addendum.json",
        "build/g04-f3-hold-u2-implementation/fix-r1/embedded-hash-audit.json",
        "build/g04-f3-hold-u2-product-review/report.md",
        "build/g04-f3-hold-u2-product-review/final.json",
        "build/g04-f3-hold-u2-product-review/selection-audit.json",
        "build/g04-f3-hold-u2-product-review/mutation-classification.json",
        "build/g09a-legacy-lcprefix-d27-publish/commit.json",
        "build/g09a-legacy-lcprefix-d27-qa/report-r1.md",
        "build/g09a-legacy-lcprefix-d27-docs-review/report.md",
        "build/g09a-public-inspector-scope/proposal-r2.md",
        "build/g09a-public-inspector-scope/adopted.json",
        "build/g09a-public-inspector-scope-review/report.md",
        "build/g09a-public-inspector-scope-review/recheck-r2.md",
        "build/g09a-public-inspector-u0/report.md",
        "build/g09a-public-inspector-u0-review/report.md",
        "build/g09a-public-inspector-u0-review/root-verdict.json",
        "build/orchestrator-watchdog/fleet-events.log",
    ]
    paths += [
        "build/g04-f3-hold-u2-docs-review/report.md",
        "build/g04-f3-hold-u2-implementation/fix-r3/prior-submission/report.md",
        "build/g04-f3-hold-u2-implementation/fix-r4/prior-submission/report.md",
        "build/g04-f3-hold-u2-implementation/fix-r5/prior-submission/report.md",
        "build/g04-f3-hold-u2-implementation/fix-r2/ambient-exception-audit.json",
        "build/g04-f3-hold-u2-implementation/fix-r3/base-state-proof.json",
        "build/g04-f3-hold-u2-implementation/fix-r3/live-entry-audit.json",
        "build/g04-f3-hold-u2-implementation/fix-r4/explicit-policies.json",
        "build/g04-f3-hold-u2-implementation/fix-r4/source-table.json",
        "build/g04-f3-hold-u2-implementation/fix-r4/sequence.json",
        "build/g04-f3-hold-u2-implementation/fix-r5/plan.md",
        "build/g04-f3-hold-u2-implementation/fix-r5/cleanup-audit.json",
        "build/g04-f3-hold-u2-implementation/fix-r5/native-debt-callsite-audit.json",
        "build/g04-f3-hold-u2-implementation/fix-r5/FIX5-OBS01.json",
        "build/g04-f3-hold-u2-implementation/fix-r5/BASE36-text-audit.json",
        "build/g04-f3-hold-u2-implementation/fix-r5/sequence.json",
        "build/g04-f3-hold-u2-product-review/recheck-r2.md",
        "build/g04-f3-hold-u2-product-review/recheck-r3.md",
        "build/g04-f3-hold-u2-product-review/recheck-r4.md",
        "build/g04-f3-hold-u2-product-review/recheck-r4-plan.md",
        "build/g04-f3-hold-u2-product-review/recheck-r4-evidence/result-audit.json",
        "build/g04-f3-hold-u2-product-review/recheck-r4-evidence/static-review.json",
        "build/g04-f3-hold-u2-product-review/recheck-r4-evidence/final-check.json",
        "build/g04-f3-hold-u2-product-review/recheck-r4-evidence/seal.json",
        "build/g04-f3-hold-u2-docs/final/root-final-intake.json",
    ]
    expected = {
        "build/g04-f3-hold-u2-implementation/report.md": "f706ed4ec4235bd3fa3358f9d0cd31c6daefaadfaf2047f0a544403ffa1bd080",
        "build/g04-f3-hold-u2-implementation/seal.json": "04a2707276a97c25c033eaed96da598ce9af486895fb0646b87e7691afaa20a9",
        "build/g04-f3-hold-u2-scope/adopted.json": "57c9d84e",
        "build/g04-f3-hold-u2-product-review/report.md": "4a59a42eb890ad95bc8f64288bc1f4a483e73be3facd5f51a2e11c2bb0f2c90e",
        "build/g04-f3-hold-u2-product-review/recheck-r4.md": "e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49",
        "build/g09a-legacy-lcprefix-d27-publish/commit.json": "382cf668",
        "build/g09a-public-inspector-scope/adopted.json": "d9da3211",
        "build/g09a-public-inspector-u0-review/root-verdict.json": "2d8bd6c4",
    }
    records = {}
    for path in paths:
        snapshot = HERE / "snapshots" / path
        if not snapshot.exists():
            data = (REPO / path).read_bytes()
            assert sha(data).startswith(expected.get(path, "")), path
            snapshot.parent.mkdir(parents=True, exist_ok=True)
            snapshot.write_bytes(data)
        data = snapshot.read_bytes()
        assert sha(data).startswith(expected.get(path, "")), path
        records[path] = dict(bytes=len(data), raw_sha256=sha(data),
                             snapshot=snapshot.relative_to(HERE).as_posix())
    final = json.loads((HERE / records["build/g04-f3-hold-u2-implementation/final.json"]["snapshot"]).read_bytes())
    assert final["BASE"] == BASE and len(final["candidate15"]) == 15
    runtime = {}
    for path, pin in final["candidate15"].items():
        source = "build/g04-f3-hold-u2-implementation/fix-r5/candidate/" + path
        data = (REPO / source).read_bytes()
        assert len(data) == pin["bytes"] and sha(data) == pin["raw_sha256"]
        assert b"\r" not in data and pin["raw_sha256"] == pin["lf_sha256"]
        runtime[path] = dict(source=source, bytes=len(data), raw_sha256=sha(data))
    assert sum(path.startswith("src/") for path in runtime) == 7
    assert sum(path.startswith("tests/") for path in runtime) == 8
    obj = dict(base=BASE, inputs=records, runtime=runtime,
               recheck="not snapshotted until explicit path and full SHA supplied",
               CI="D27 46933008670 success3: saved receipt only; no remote query")
    (HERE / "inputs.json").write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("PINNED", len(records), "documentary inputs; final candidate15 read only")


if __name__ == "__main__":
    main()
