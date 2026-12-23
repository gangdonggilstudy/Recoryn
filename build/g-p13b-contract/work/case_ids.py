"""G-P13b r1 case IDs (standard library only): generate, count, check uniqueness, write case-ids.json."""

import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def numbered(family: str, count: int) -> list[str]:
    return [f"G13B-{family}-{n:02d}" for n in range(1, count + 1)]


def main() -> None:
    unit_a = numbered("A", 12)
    unit_b = numbered("G", 5)
    # E: role 2 x answer 3 x during 2, in that product order.
    e_rows = list(itertools.product(("whisper", "diarization"), ("Yes", "No", "Esc"), ("none", "session")))
    assert len(e_rows) == 12
    e_ids = numbered("E", 12)
    unit_c = e_ids + numbered("F", 2) + numbered("I", 2)
    units = {"a": unit_a, "b": unit_b, "c": unit_c}
    every = [case for ids in units.values() for case in ids]
    assert (len(unit_a), len(unit_b), len(unit_c)) == (12, 5, 16)
    assert len(every) == len(set(every)) == 33
    layers = {"a": {"unit": 10, "ui": 2}, "b": {"unit": 4, "integration": 1}, "c": {"ui": 14, "unit": 2}}
    assert all(sum(v.values()) == len(units[k]) for k, v in layers.items())
    payload = {
        "counts": {k: len(v) for k, v in units.items()} | {"total": len(every)},
        "layers": layers,
        "e_rows": {case: list(row) for case, row in zip(e_ids, e_rows, strict=True)},
        "ids": units,
    }
    data = (json.dumps(payload, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    (HERE / "case-ids.json").write_bytes(data)
    print(payload["counts"], hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
