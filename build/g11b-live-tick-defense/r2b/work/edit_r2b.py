"""G11b r2b: wording-only fixes (recheck G11B-R2-01/02). Product bytes and test behaviour unchanged."""

from __future__ import annotations

import hashlib
from pathlib import Path

R2B = Path(__file__).resolve().parent.parent
DOC = R2B / "candidate/docs/testing/g11-resource-policy-cases.md"
TEST = R2B / "candidate/tests/ui/test_g11b_live_tick_defense_ui.py"
SHA = {DOC: "71dc63c27057aa5f", TEST: "801729ebe2d62b6f"}

DOC_EDITS: list[tuple[str, str]] = [
    ("r2는 root 비작성자 검토 R1(`build/g11b-live-tick-defense/review-root-r1/report.md`)과 판정 `decisions-r1.json`을 반영했다. 제품 `ai_bridge.py`는 r1과 같다. 바뀐 것은 시험 2행 추가, RS 기대, 이 절이다.\n",
     "r2는 root 비작성자 검토 R1(`build/g11b-live-tick-defense/review-root-r1/report.md`)과 판정 `decisions-r1.json`을 반영했다. 제품 `ai_bridge.py`는 r1과 같다. 바뀐 것은 시험 2행 추가, RS 기대, 이 절이다. r2b는 재확인 R2(`review-root-r2/report.md`)의 G11B-R2-01·02에 따라 문구만 고쳤다(시험 동작과 제품은 그대로).\n"),
    ("| RS 재현 행(X1 없음, BASE `main.py`) | R-S, R-D, R-S-off, C-S, C-D, 회복 |",
     "| RS 재현 행(X1 유무와 무관한 불변식) | R-S, R-D, R-S-off, C-S, C-D, 회복 |"),
    ("    - RS-03(live 끔)은 ai_bridge frame 0, 안내 0, 저장 오류 표시만 단언한다.\n",
     "    - RS-03(live 끔)에서 X1 유무와 무관하게 판별하는 단언은 ai_bridge frame 0, 안내 0, 저장 오류 표시다. 그 밖에 잔여 행 공통의 예외 불변식과 C-L6 녹음 경로 단언(writer 거부 1건, 세션 RECORDING)도 함께 본다. R-S-off의 BASE 동작(`chunks` 예외) 자체는 단언하지 않는다.\n"
     "    - **X1이 있을 때의 판별력(R2-02).** X1이 있으면 tick 예외가 0이라 frame 단언은 판별하지 못한다. 그때 RS-01·02·06은 안내·provider 단언이 판별하고, \"`_live_tick` 밖 예외 0\"은 LA·LN·LI가 맡는다.\n"),
]

TEST_EDITS: list[tuple[str, str]] = [
    ('        """One MainWindow._tick() on BASE main.py; the escaped error and its recoryn frames."""\n',
     '        """One MainWindow._tick() (with or without X1); the escaped error and its recoryn frames."""\n'),
]


def apply(path: Path, edits: list[tuple[str, str]]) -> str:
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest().startswith(SHA[path]), ("run once, on the r2 copy", path.name)
    text = data.decode("utf-8")
    for old, new in edits:
        assert text.count(old) == 1, (path.name, old[:80], text.count(old))
        text = text.replace(old, new)
    out = text.encode("utf-8")
    assert b"\r" not in out
    path.write_bytes(out)
    return hashlib.sha256(out).hexdigest()


def main() -> None:
    print("doc", apply(DOC, DOC_EDITS))
    print("test", apply(TEST, TEST_EDITS))


if __name__ == "__main__":
    main()
