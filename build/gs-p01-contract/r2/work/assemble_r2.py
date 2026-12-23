"""Assemble r2 contract.md and cases.md from fragments. Splits each unit fragment at its x.3 heading."""
from pathlib import Path

W = Path(__file__).resolve().parent
OUT = W.parent


def lf(name):
    data = (W / name).read_bytes()
    assert b"\r" not in data and data.endswith(b"\n"), name
    return data.decode("utf-8")


contract_units, cases_units = [], []
for unit, marker in (("unit-a.md", "### a.3"), ("unit-b.md", "### b.3"), ("unit-c.md", "### c.3")):
    text = lf(unit)
    assert text.count(marker) == 1, unit
    head, tail = text.split(marker, 1)
    title = text.splitlines()[0]
    contract_units.append(head.rstrip("\n") + "\n\n경우의 수는 cases.md의 같은 단위 절에 있다.\n")
    cases_units.append(title + "\n\n" + marker + tail)

contract = lf("contract-head.md") + "\n## 4. 단위별 현재 사실과 계약\n\n" + "\n".join(
    u.replace("## 단위", "### 단위", 1).replace("\n### ", "\n#### ") for u in contract_units
) + "\n" + lf("contract-tail.md")
cases = lf("cases-head.md") + "\n" + "\n".join(cases_units)
for name, text in (("contract.md", contract), ("cases.md", cases)):
    data = text.encode("utf-8")
    assert b"\r" not in data
    (OUT / name).write_bytes(data)
    print(name, len(data))
