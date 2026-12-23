"""P3: hand oracle for a codec-free UTF-16LE byte length (candidate product variant a').

For every Unicode scalar value (all code points except surrogates U+D800..U+DFFF, which
_mb_text rejects before _mb_name), len(chr(cp).encode("utf-16-le")) must equal
2 * (1 + (cp > 0xFFFF)). Strings are concatenations, so additivity gives the string rule.
Also checks the 510-byte boundary rows the case-space sketch uses.
"""
import json
import sys

bad = []
count = 0
for cp in range(0x110000):
    if 0xD800 <= cp <= 0xDFFF:
        continue
    count += 1
    if len(chr(cp).encode("utf-16-le")) != 2 * (1 + (cp > 0xFFFF)):
        bad.append(cp)


def arith(v):
    return 2 * (len(v) + sum(ord(c) > 0xFFFF for c in v))


rows = {
    "B255_bmp": "a" * 255,          # 510 bytes -> accept
    "B256_bmp": "a" * 256,          # 512 bytes -> reject
    "A127_astral_plus_a": "\U0001F600" * 127 + "a",  # 127*4+2 = 510 -> accept
    "A128_astral": "\U0001F600" * 128,  # 512 -> reject
    "A127_astral_plus_aa": "\U0001F600" * 127 + "aa",  # 512 -> reject
    "K255_hangul": "가" * 255,  # 510 -> accept (BMP non-ASCII)
}
table = {k: {"len": len(v), "codec": len(v.encode("utf-16-le")), "arith": arith(v),
             "accept_by_codec": len(v.encode("utf-16-le")) <= 510,
             "accept_by_arith": arith(v) <= 510} for k, v in rows.items()}
res = {"scalar_values_checked": count, "mismatches": bad[:10], "mismatch_count": len(bad),
       "boundary_rows": table,
       "all_rows_agree": all(r["codec"] == r["arith"] for r in table.values())}
open(sys.argv[1], "w", encoding="utf8").write(json.dumps(res, indent=2) + "\n")
print(json.dumps({k: res[k] for k in ("scalar_values_checked", "mismatch_count", "all_rows_agree")}))
