"""G-P13b r1: apply work/factcheck.md (WRONG 4, LINE 7, observations) to contract.md and cases.md."""

from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CONTRACT: list[tuple[str, str]] = [
    ("| `docs/collaboration/assignments.md:534` G13b 행(PLANNED) | G13R1-01~04, G13R-09 (e)(f)(g)(i). 제외: G13R-08(G-P09 인계), crash 뒤 TEMP 고아 정리(G-P14와 조율) |",
     "| `docs/collaboration/assignments.md:534` G13b 행(PLANNED) | G13R1-01~04, G13R-09 (e)(f)(g)(i), crash 뒤 TEMP 고아 사본 자동 정리(G-P14와 조율)를 목록에 둔다. G13R-08은 G-P09 인계다 |\n"
     "| root 배정 r39, `build/d06-onboarding/next-wave-survey.md:170` | 제외: G13R-08(G-P09 인계), crash 뒤 TEMP 고아 정리(G-P14와 조율). 배정표 행과 달리 고아 정리는 이 계약에서 뺀다 |"),
    ("| `build/d06-onboarding/next-wave-survey.md:162-180` §6 |", "| `build/d06-onboarding/next-wave-survey.md:162-183` §6 |"),
    ("- crash 뒤 TEMP 고아 사본 자동 정리: G-P14와 조율한다.\n",
     "- crash 뒤 TEMP 고아 사본 자동 정리: G-P14와 조율한다. 배정표 행(`assignments.md:534`)에는 있지만, root 배정 r39와 survey `:170`이 이 계약에서 뺐다.\n"),
    ("child는 load 오류 code만 보낸다(`app/inference.py:123`). 부모는 `MODEL_CHECKSUM_MISMATCH` 하나로 받아서 `BUNDLE_CHANGED`와 digest 불일치를 구별하지 못한다(`:273-278`). 그 사본은 폐기하지 않고 `release`만 한다(`:298-304`)",
     "child는 load 오류 code만 보낸다(`app/inference.py:123`, detail 없음). 부모는 그 code를 `:272-277`에서 그대로 올리므로 `BUNDLE_CHANGED`와 `BUNDLE_DESCRIPTION`을 구별하지 못한다. T22 digest 불일치는 child가 보내는 code가 아니라 부모 `load()`의 별도 대조 분기다(`:229-232`). 상위 호출자에게는 셋 모두 `MODEL_CHECKSUM_MISMATCH`다. 그 사본은 폐기하지 않고 `release`만 한다(`:298-304`)"),
    ("- **child 응답 때 폐기하는 대안은 쓰지 않는다.** 부모가 받는 code가 `BUNDLE_CHANGED`·`BUNDLE_DESCRIPTION`·T22 불일치를 구별하지 못한다.",
     "- **child 응답 때 폐기하는 대안은 쓰지 않는다**(검토 원문 `:340` \"child의 `BUNDLE_CHANGED` 응답 때 폐기\"). 부모가 받는 child code로는 `BUNDLE_CHANGED`와 `BUNDLE_DESCRIPTION`을 구별하지 못한다(`inference.py:272-277`). T22 불일치는 부모 자신의 별도 분기(`:229-232`)라 이 응답 처리 지점에 오지 않는다."),
    ("| guard의 identity·reparse·link 대조(`_artifact_io.py:194-205`)를 지워도 통과한다.",
     "| guard의 identity·reparse·link 대조(`_artifact_io.py:196` `lstat`, 대조 조건 `:200-205`, 네 항 `:201-204`, 거부 `:206`)를 지워도 통과한다."),
    ("응답 계약은 `providers/contracts.py`가 아니라 `diarization/contracts.py:104-140` `DiarizationResult`다",
     "응답 계약은 `providers/contracts.py`가 아니라 `diarization/contracts.py:104-138` `DiarizationResult`다"),
    ("- **파일(6).**\n  - `src/recoryn/diarization/contracts.py`", "- **파일(7).**\n  - `src/recoryn/diarization/contracts.py`"),
    ("`tests/integration/test_diarization_independent.py`(decode 표 `:390-437` 적응)", "`tests/integration/test_diarization_independent.py`(decode 표 `:396-437` 적응)"),
    ("(모델 확인은 세션 입력이 아님, `test_manual_model_ui.py:272`)", "(모델 확인은 세션 입력이 아님, `test_manual_model_ui.py:273`)"),
]

CASES: list[tuple[str, str]] = [
    ("| G-P13b-b | G 응답 결속 5 | unit 5 | **5** |", "| G-P13b-b | G 응답 결속 5 | unit 4 / integration 1 | **5** |"),
    ("| `RESOURCE_EXHAUSTED/DISK_RESERVE`, 새 사본 0(재복제 반복 없음) | MLA-7 |",
     "| `RESOURCE_EXHAUSTED/DISK_RESERVE`, 새 사본 0(재복제 반복 없음) | —(`_reserve` 회귀 행. 경계는 X-14가 본다. MLA-7은 A-06이 잡는다) |"),
    ("| G13B-G-04 | decode: 새 키 누락 / 초과 키 | unit(`process._decode` 직접, `tests/integration/test_diarization_independent.py:390-437` 표 확장) |",
     "| G13B-G-04 | decode: 새 키 누락 / 초과 키 | integration(`process._decode` 직접, `tests/integration/test_diarization_independent.py:396-437` 표 확장) |"),
    ("선택: MY7·MY9는 이미 KILLED(검토 문서 `:233-235`)다.", "선택: MY7·MY9는 이미 KILLED(검토 문서 `:234-235`)다."),
    ("- **b:** unit 5행이고, child를 실제로 띄우는 행은 fake worker로 둔다.",
     "- **b:** unit 4행, integration 1행(G-04)이다. child를 실제로 띄우는 행은 fake worker로 둔다."),
]


def apply(path: Path, edits: list[tuple[str, str]]) -> str:
    text = path.read_bytes().decode("utf-8")
    for old, new in edits:
        assert text.count(old) == 1, (path.name, old[:80], text.count(old))
        text = text.replace(old, new)
    data = text.encode("utf-8")
    assert b"\r" not in data
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    for name, edits in (("contract.md", CONTRACT), ("cases.md", CASES)):
        print(name, len(edits), apply(ROOT / name, edits))


if __name__ == "__main__":
    main()
