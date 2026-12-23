"""Author check (not a test row): the codec-free formula equals len(str.encode("utf-16-le")).

Standard library only, product not imported. Written for this unit (diagnosis p3 not reused).
1. every Unicode scalar value (U+0000..U+10FFFF minus surrogates), single character;
2. boundary strings around 510 bytes mixing BMP and supplementary characters.
"""
import json
import sys

formula = lambda value: 2 * (len(value) + sum(ord(c) > 0xFFFF for c in value))
mismatch, count = [], 0
for code in range(0x110000):
    if 0xD800 <= code <= 0xDFFF:
        continue
    ch = chr(code)
    count += 1
    if formula(ch) != len(ch.encode("utf-16-le")):
        mismatch.append(code)
mixed = []
for bmp in range(0, 260):
    for astral in range(0, 131):
        value = "a" * bmp + "\U0001f600" * astral
        if formula(value) != len(value.encode("utf-16-le")):
            mixed.append([bmp, astral])
accept_flip = []
for bmp in range(0, 260):
    for astral in range(0, 131):
        value = "\U00010000" * astral + "￿" * bmp
        if (formula(value) > 510) != (len(value.encode("utf-16-le")) > 510):
            accept_flip.append([bmp, astral])
out = {"scalars": count, "scalar_mismatch": len(mismatch), "mixed_pairs": 260 * 131, "mixed_mismatch": len(mixed),
       "decision_flip": len(accept_flip), "python": sys.version.split()[0]}
print(json.dumps(out))
assert count == 1112064 and not mismatch and not mixed and not accept_flip
