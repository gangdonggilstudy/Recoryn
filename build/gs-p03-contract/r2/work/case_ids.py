"""GS-P03 r2 case IDs (standard library only): generate, count, check uniqueness, write case-ids.json."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def numbered(prefix: str, family: str, count: int) -> list[str]:
    return [f"{prefix}-{family}-{n:02d}" for n in range(1, count + 1)]


def unit_a() -> list[str]:
    families = {"TF": 14, "TP": 20, "TL": 2, "TA": 9, "TR": 4, "TU": 2, "TD": 1}
    ids: list[str] = []
    for family, count in families.items():
        ids += numbered("GSP03A", family, count)
    assert len(ids) == 14 + 20 + 2 + 9 + 4 + 2 + 1 == 52
    return ids


COMMANDS = ("EXPORT", "SIMULATE", "INSPECT", "LIST", "LISTU", "FINALIZE", "RECOVER", "DELETE")
CAUGHT = ("VALUE", "RUNTIME", "OS", "SQLITE", "KEY")


def unit_b() -> list[str]:
    ids = numbered("GSP03B", "CR", 5)
    ids += [f"GSP03B-CE-{command}-{error}" for command in COMMANDS for error in CAUGHT]
    ids += ["GSP03B-CE-KBI"]
    ids += numbered("GSP03B", "RE", 6)
    assert len(ids) == 5 + 8 * 5 + 1 + 6 == 52
    return ids


def unit_c() -> list[str]:
    ids = [f"GSP03C-CE-{command}-TYPE" for command in COMMANDS]
    assert len(ids) == 8
    return ids


def main() -> None:
    units = {"a": unit_a(), "b": unit_b(), "c": unit_c()}
    every = [case for ids in units.values() for case in ids]
    assert len(every) == len(set(every)) == 112, len(every)
    # Optional extension (deletion commands) stays outside the denominator.
    optional_b = [f"GSP03B-CE-{c}-{e}" for c in ("LISTD", "RETRY") for e in CAUGHT]
    optional_c = [f"GSP03C-CE-{c}-TYPE" for c in ("LISTD", "RETRY")]
    assert not set(optional_b + optional_c) & set(every)
    payload = {
        "counts": {name: len(ids) for name, ids in units.items()} | {"total": len(every)},
        "optional": {"b": len(optional_b), "c": len(optional_c)},
        "ids": units,
    }
    data = (json.dumps(payload, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    (HERE / "case-ids.json").write_bytes(data)
    print(payload["counts"], payload["optional"], hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
