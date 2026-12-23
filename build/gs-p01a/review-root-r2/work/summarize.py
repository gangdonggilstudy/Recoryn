"""Collect review-root-r2 run summaries into evidence/runs-summary.json (reviewer R2)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

RV = Path("D:/project/Recoryn/build/gs-p01a/review-root-r2")
rows = []
mins = {"ram_gb": 1e9, "commit_free_gb": 1e9}
for summary in sorted((RV / "runs").glob("*/summary.json")):
    d = json.loads(summary.read_text(encoding="utf-8"))
    for r in d["runs"]:
        for k in mins:
            mins[k] = min(mins[k], r["memory"][k])
        cases = r.get("cases", [])
        rows.append(
            {
                "label": d["label"],
                "n": r["n"],
                "eol": d["eol"],
                "product": d["product"],
                "helper": d["helper"],
                "privacy_sha256_lf": d["tree"]["sha256_lf"]["src/recoryn/ui/privacy.py"][:16],
                "test_sha256_lf": d["tree"]["sha256_lf"]["tests/ui/test_secret_lifetime_ui.py"][:16],
                "returncode": r["returncode"],
                "wall_s": r["wall_s"],
                "memory": r["memory"],
                "cases": (
                    [
                        {
                            "node": c["name"],
                            "outcome": c["outcome"],
                            "time_s": round(c["time"], 2),
                            "message": (c["message"] or "").splitlines()[0][:100] if c["message"] else "",
                        }
                        for c in cases
                    ]
                    if len(cases) <= 2
                    else {"collected": len(cases), "passed": sum(c["outcome"] == "passed" for c in cases)}
                ),
            }
        )
record = {"processes": len(rows), "min_memory": mins, "rows": rows}
data = (json.dumps(record, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
(RV / "evidence/runs-summary.json").write_bytes(data)
print(len(rows), mins, hashlib.sha256(data).hexdigest())
print(hashlib.sha256((RV / "evidence/static-check.json").read_bytes()).hexdigest())
