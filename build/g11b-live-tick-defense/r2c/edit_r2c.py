"""G11b r2c: two case-document sentences (recheck G11B-R3-01). Product and test bytes unchanged."""

from __future__ import annotations

import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOC = HERE / "g11-resource-policy-cases.md"
R2B_SHA = "7efea562b1ef2d591befacdf60a6b1ca5d823e38fdb772054fa95995c325647e"

EDITS = [
    (
        "    - RS-03(live 끔)에서 X1 유무와 무관하게 판별하는 단언은 ai_bridge frame 0, 안내 0, 저장 오류 표시다.",
        "    - RS-03(live 끔)에서 X1 유무와 무관하게 무조건 성립을 요구하는 단언은 ai_bridge frame 0, 안내 0, 저장 오류 표시다(X1이 있으면 이 중 판별은 안내 0이 맡는다).",
    ),
    (
        "X1이 있으면 tick 예외가 0이라 frame 단언은 판별하지 못한다.",
        "X1이 있으면 안전 집합 예외를 X1이 삼키므로 frame 단언은 판별하지 못한다.",
    ),
]


def main() -> None:
    data = DOC.read_bytes()
    assert hashlib.sha256(data).hexdigest() == R2B_SHA, "run once, on the r2b copy"
    text = data.decode("utf-8")
    for old, new in EDITS:
        assert text.count(old) == 1, (old[:60], text.count(old))
        text = text.replace(old, new)
    out = text.encode("utf-8")
    assert b"\r" not in out
    DOC.write_bytes(out)
    print(hashlib.sha256(out).hexdigest())


if __name__ == "__main__":
    main()
