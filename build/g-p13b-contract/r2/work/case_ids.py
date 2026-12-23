"""G-P13b r2 ID arithmetic, counted from the cases.md tables (R1-13: no hand layer constants).

Reads every table row whose first cell is a G13B-<F>-NN id (with the table's own "층" column)
and every mutant table row, then checks: unique and contiguous ids, the E product order, the
section 0 totals, the a.4 boundary literals, and that every detecting row exists and names the
mutant. Standard library only; writes case-ids.json next to this file.
"""

from __future__ import annotations

import itertools
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = HERE.parent / "cases.md"
UNIT = {"A": "a", "G": "b", "E": "c-e", "F": "c-f", "I": "c-i"}
ROW = re.compile(r"G13B-([A-Z])-(\d\d)$")
SHORT = re.compile(r"\b([AGEFI])-(\d\d)\b")
GIB, MIB = 2**30, 2**20


def cells(line: str) -> list[str]:
    guarded = line.strip().strip("|").replace("\\|", "\0")  # an escaped pipe inside a cell
    return [cell.strip().replace("\0", "|") for cell in guarded.split("|")]


def parse(text: str) -> tuple[list[dict], list[dict], list[list[str]]]:
    rows, mutants, overview = [], [], []
    header: list[str] = []
    section = ""
    for line in text.splitlines():
        if line.startswith("#"):
            section = line
            header = []
            continue
        if not line.startswith("|"):
            header = []
            continue
        parts = cells(line)
        if set("".join(parts)) <= set("-: "):
            continue
        if not header:
            header = parts
            continue
        if section.startswith("## 0.") and header[0] == "단위":
            overview.append(parts)
        match = ROW.match(parts[0])
        if match:
            layer = parts[header.index("층")]
            judge = parts[header.index("판별 변이")] if "판별 변이" in header else ""
            rows.append({"id": parts[0], "family": match[1], "n": int(match[2]),
                         "unit": UNIT[match[1]], "layer": layer, "judge": judge,
                         "cells": dict(zip(header, parts, strict=True))})
        elif "검출 행" in header and re.match(r"M[A-Za-z0-9-]+$", parts[0]):
            detect = parts[header.index("검출 행")]
            mutants.append({"id": parts[0], "section": section.strip("# "),
                            "rows": [f"G13B-{f}-{n}" for f, n in SHORT.findall(detect)],
                            "regression_only": detect.startswith("—")})
    return rows, mutants, overview


def main() -> None:
    text = CASES.read_text(encoding="utf-8")
    rows, mutants, overview = parse(text)
    ids = [row["id"] for row in rows]
    assert len(ids) == len(set(ids)), [i for i, c in Counter(ids).items() if c > 1]
    for family in UNIT:
        numbers = sorted(row["n"] for row in rows if row["family"] == family)
        assert numbers == list(range(1, len(numbers) + 1)), (family, numbers)

    # E is the explicit product role x answer x during, in that order (c-e table).
    expected = list(itertools.product(["Whisper", "화자"], ["Yes", "No", "Esc"], ["없음", "세션 변경", "tick"]))
    seen = [(r["cells"]["role"], r["cells"]["답"], r["cells"]["모달 중"]) for r in rows if r["family"] == "E"]
    assert seen == expected, seen

    by_unit = Counter(row["unit"] for row in rows)
    by_layer = Counter((row["unit"], row["layer"]) for row in rows)
    layers = Counter(row["layer"] for row in rows)

    # Section 0 totals must equal the counted values (the table is a claim, not an input).
    claimed = {}
    for parts in overview:
        name = parts[0].replace("G-P13b-", "")
        total = re.search(r"\*\*(\d+)\*\*", parts[-1])
        layer_text = parts[2]
        claimed[name] = (int(total[1]) if total else None,
                         {k: int(v) for k, v in re.findall(r"(unit|ui|integration) (\d+)", layer_text)})
    for unit in ("a", "b", "c-e", "c-f", "c-i"):
        total, split = claimed[unit]
        assert total == by_unit[unit], (unit, total, by_unit[unit])
        assert split == {k: v for (u, k), v in by_layer.items() if u == unit}, (unit, split)
    assert claimed["d"][0] == 0
    total, split = claimed["합계"]
    assert total == len(rows) and split == dict(layers), (total, split, layers)

    # a.4 boundary literals, recomputed by hand-rule.
    bounds = {}
    for name, total_bytes in (("최소값 지배", 4 * GIB), ("비율 지배", 100 * GIB)):
        reserve = max(GIB, total_bytes * 10 // 100)
        threshold = reserve - 256 * MIB
        bounds[name] = [total_bytes, reserve, threshold, threshold, threshold - 1]
        line = next(each for each in text.splitlines() if each.startswith(f"| {name} |"))
        assert [int(c) for c in cells(line)[1:]] == bounds[name], (name, cells(line))
    for rid, value in (("G13B-A-10", 805306368), ("G13B-A-11", 805306367),
                       ("G13B-A-12", 10468982784), ("G13B-A-13", 10468982783)):
        assert str(value) in next(r for r in rows if r["id"] == rid)["cells"]["시나리오"], rid

    # Mutants: every detecting row exists and names the mutant in its own judge cell.
    known = set(ids)
    required = [m for m in mutants if not m["regression_only"]]
    for mutant in required:
        assert mutant["rows"], mutant["id"]
        for rid in mutant["rows"]:
            assert rid in known, (mutant["id"], rid)
            judge = next(r for r in rows if r["id"] == rid)["judge"]
            assert re.search(rf"(?<![\w-]){re.escape(mutant['id'])}(?![\w-])", judge), (mutant["id"], rid, judge)
    # Reverse: rows naming a required mutant that its table row does not list (documented ones).
    extra = {}
    for mutant in required:
        naming = [r["id"] for r in rows
                  if re.search(rf"(?<![\w-]){re.escape(mutant['id'])}(?![\w-])(?!\(선택\))", r["judge"])]
        missing = sorted(set(naming) - set(mutant["rows"]))
        if missing:
            extra[mutant["id"]] = missing
    per_unit = Counter(UNIT[m["rows"][0].split("-")[1]] if m["rows"] else "?" for m in required)
    per_group = {"a": per_unit["a"], "b": per_unit["b"],
                 "c": per_unit["c-e"] + per_unit["c-f"] + per_unit["c-i"]}

    result = {
        "rows": len(rows),
        "by_unit": dict(sorted(by_unit.items())),
        "by_unit_layer": {f"{u}/{k}": v for (u, k), v in sorted(by_layer.items())},
        "by_layer": dict(sorted(layers.items())),
        "required_mutants": len(required),
        "required_by_unit": per_group,
        "mutant_ids": [m["id"] for m in required],
        "rows_naming_mutant_beyond_its_table": extra,
        "boundaries": bounds,
        "ids": ids,
    }
    (HERE / "case-ids.json").write_bytes((json.dumps(result, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    print(json.dumps({k: v for k, v in result.items() if k not in ("ids", "boundaries")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
