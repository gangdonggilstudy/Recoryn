import hashlib
from pathlib import Path
R = Path(__file__).resolve().parent.parent
files = ["contract.md", "cases.md", "response.md", "factcheck.md", "research/unit-b.md", "research/unit-c.md",
         "work/unit-a.md", "work/unit-b.md", "work/unit-c.md", "work/contract-head.md", "work/contract-tail.md",
         "work/cases-head.md", "work/assemble_r2.py", "work/case_ids_r2.py", "work/case-ids-r2.json",
         "work/apply_factcheck_r2.py", "work/factcheck-fixes-r2.json", "work/report-body.md", "work/finalize_report.py"]
rows = ["| 파일 | bytes | sha256 |", "| --- | ---: | --- |"]
for f in files:
    b = (R / f).read_bytes()
    assert b"\r" not in b, f
    rows.append(f"| `{f}` | {len(b)} | `{hashlib.sha256(b).hexdigest()}` |")
body = (R / "work/report-body.md").read_bytes().decode("utf-8")
text = "DRAFT_READY\n" + body + "\n" + "\n".join(rows) + "\n"
(R / "report.md").write_bytes(text.encode("utf-8"))
print("\n".join(rows))
