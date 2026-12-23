"""Assemble the D28 append fragments (stdlib only, run with python -I -B).

The sealed AM0 bytes are copied verbatim from build/g09a-d28-g1u/r3/am0.md;
only the hand-written parts around it are normalized to the separator shape.
"""

import hashlib
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
UNIT = HERE.parents[1]  # build/g09a-d28-g1u
AM0 = UNIT / "r3" / "am0.md"
AM0_SHA = "571511678825716bd51196ffebf5223d012f14d73a67ca42939c560ee67cadbb"
AM0_BYTES = 7904


def part(name: str) -> bytes:
    raw = (HERE / "parts" / name).read_bytes()
    if b"\r" in raw or raw.startswith(b"\xef\xbb\xbf"):
        sys.exit(f"{name}: CR or BOM present")
    return raw.strip(b"\n")


def main() -> None:
    am0 = AM0.read_bytes()
    if len(am0) != AM0_BYTES or hashlib.sha256(am0).hexdigest() != AM0_SHA:
        sys.exit("am0.md does not match the sealed size/sha256")
    head = b"\n" + part("cases-head.md") + b"\n\n"
    tail = b"\n" + part("cases-tail.md") + b"\n"
    gap = b"\n" + part("gap.md") + b"\n"
    if not tail.startswith(b"\n### "):
        sys.exit("cases tail must start with a ### subsection")
    (HERE / "g09-cases-d28.md").write_bytes(head + am0 + tail)
    (HERE / "v1-gap-plan-d28.md").write_bytes(gap)
    print("built")


if __name__ == "__main__":
    main()
