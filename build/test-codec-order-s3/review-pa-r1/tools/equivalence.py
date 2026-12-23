"""Reviewer check (pA): the 933 formula equals the UTF-16LE byte length for every input that
reaches line 933 (str without U+D800..U+DFFF, which _mb_text rejects first). No product import.

usage: python -I equivalence.py -> review-pa-r1/equivalence.json
"""

import json
import random
from pathlib import Path


def formula(value: str) -> int:
    return 2 * (len(value) + sum(ord(c) > 0xFFFF for c in value))


def main() -> None:
    scalars = [chr(c) for c in range(0x110000) if not 0xD800 <= c <= 0xDFFF]
    single = sum(len(ch.encode("utf-16-le")) != formula(ch) for ch in scalars)
    rng = random.Random(20261223)
    pools = (
        [chr(c) for c in range(0x20, 0x7F)],
        [chr(c) for c in range(0xAC00, 0xD7A4)],
        [chr(c) for c in range(0x10000, 0x10400)] + [chr(0x10FFFF), chr(0x1F600)],
    )
    mixed = mismatch = flips = 0
    for _ in range(40000):
        length = rng.choice((rng.randint(0, 300), rng.randint(120, 260)))
        value = "".join(rng.choice(rng.choice(pools)) for _ in range(length))
        mixed += 1
        exact = len(value.encode("utf-16-le"))
        mismatch += exact != formula(value)
        flips += (exact > 510) != (formula(value) > 510)
    boundary = {}
    for astral in range(0, 129):
        for bmp in range(0, 256):
            value = "\U0001F600" * astral + "a" * bmp
            exact = len(value.encode("utf-16-le"))
            if abs(exact - 510) <= 4:
                boundary[f"{astral}+{bmp}"] = (exact, formula(value))
    boundary_bad = {k: v for k, v in boundary.items() if v[0] != v[1]}
    result = {
        "scalars": len(scalars),
        "single_mismatch": single,
        "mixed": mixed,
        "mixed_mismatch": mismatch,
        "accept_flips_at_510": flips,
        "boundary_pairs_near_510": len(boundary),
        "boundary_mismatch": len(boundary_bad),
    }
    out = Path("D:/project/Recoryn/build/test-codec-order-s3/review-pa-r1/equivalence.json")
    out.write_text(json.dumps(result, indent=1) + "\n", "utf8")
    print(result)


if __name__ == "__main__":
    main()
