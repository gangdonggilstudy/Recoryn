"""G-P13b-a r2: update the case document section §G-P13b-a in the r2 candidate (exact-once)."""

from __future__ import annotations

import hashlib
from pathlib import Path

R2 = Path(__file__).resolve().parent.parent
DOC = R2 / "candidate/docs/testing/g13-manual-model-cases.md"
R1_DOC_SHA = "2b70010403e65326"  # r1 candidate doc (compose 483be12a + section)

EDITS = [
    ("상태: **구현(기능·오류 수정), 작성자 게이트 통과, 비작성자 검토 대기**. 작성 rcy-claude-p9(root 배정 r60).",
     "상태: **구현(기능·오류 수정), r2: pB 비작성자 검토 R1 ACCEPTABLE(S3 1, GPA-PB-01) 반영, 작성자 게이트 통과**. 작성 rcy-claude-p9(root 배정 r60·r71)."),
    ("### 2. 행(A 21, 계약 cases r2 a.3과 같은 ID)",
     "### 2. 행(A 22: 계약 cases r2 a.3의 21행 + r2의 A-22)"),
    ("- ui 2(`tests/ui/test_manual_model_ui.py`, G13B-A-20·21, `world.bridge.tick()` 구동)",
     "- ui 3(`tests/ui/test_manual_model_ui.py`, G13B-A-20~22, `world.bridge.tick()` 구동)\n"
     "- **A-22(r2, GPA-PB-01).** 판정 O-1(해제 → 정리 대기 집계)을 고정한다. 남의 파일(`stray.tmp`)이 든 대기 사본을 낮은 free에서 tick 1회로 닫으면 `CLEANUP_PENDING`이 되고, 그 같은 tick의 `cleanup_status`가 \"임시 모델 사본 정리 대기 1개 — 다음 정리 때 다시 시도합니다\"다. stray를 지운 뒤 `release_idle() == 0`이고 다음 tick의 문구는 빈 문자열이다. r1의 A-20은 사본이 깨끗이 지워져 집계가 순서와 무관하게 0이었으므로 이 순서를 가르지 못했다.\n"
     "- **재사용 경로의 \"불일치이고 다른 객체\" 갈래.** 다른 획득이 그 record를 retire한 직후 이름 목록을 읽는 좁은 경쟁에서만 생긴다. 판정 R2-01대로 이번 Job을 `MODEL_CHECKSUM_MISMATCH/BUNDLE_CHANGED`로 거부한다(안전 측, 재시도로 풀림). 결정적 트리거가 없어 행은 없다."),
    ("- **실행 tree.** `git archive 8e4e533` 488파일을 blob id로 대조하고 후보 코드·시험 4파일을 덮었다. 실행기는 `build/g-p13b-a/work/run_tests.py`이고, 기록은 `build/g-p13b-a/runs/<label>/`다. 각 실행은 1회이고 자동 retry는 0이다.",
     "- **실행 tree.** r1은 `git archive 8e4e533` 488파일, r2는 main `8a11ecf` 496파일을 blob id로 대조하고 후보 코드·시험 4파일을 덮었다(`8a11ecf`까지 단위 a 대상 중 바뀐 파일은 `ui/ai_bridge.py`뿐이고 tick → `refresh_cleanup` 결선은 그대로). 실행기는 `build/g-p13b-a/work/run_tests.py`(r1)와 `build/g-p13b-a/r2/work/run_tests.py`(r2)이고, 기록은 각 `runs/<label>/`다. 각 실행은 1회이고 자동 retry는 0이다."),
    ("| 두 모듈 전체(`tests/unit/test_manual_models.py`, `tests/ui/test_manual_model_ui.py`) | 1171/1171(22.1초) | 1171/1171(23.4초) |",
     "| 두 모듈 전체(`tests/unit/test_manual_models.py`, `tests/ui/test_manual_model_ui.py`), r1 | 1171/1171(22.1초) | 1171/1171(23.4초) |\n"
     "| 같은 두 모듈, r2(`8a11ecf`, A-22 포함) | 1172/1172(19.0초) | 1172/1172(17.9초) |"),
    ("| 수집 ID | G13B-A-01~21(계약 cases r2 a.3과 같음), skip 0 | 같다 |",
     "| 수집 ID | r1 G13B-A-01~21, r2 G13B-A-01~22(계약 21행 + A-22), skip 0 | 같다 |"),
    ("| CI core job 전체(CRLF checkout, coverage 예산) | root 원격 CI(gate commit `167ceb5`, branch `task/g-p13b-a-gate`). 결과는 root가 기록한다 | |",
     "| CI core job 전체(CRLF checkout, coverage 예산) | root 원격 CI gate `167ceb5`(r1 후보, branch `task/g-p13b-a-gate`): core3.11·3.13·optional 모두 success(root 통지). r2는 시험 1행만 더했다 | |"),
    ("| 선택 MLA-18 미생성 |",
     "| r2 PB-O1 KILLED(A-22에서만) | 검토자 변이: `refresh_cleanup`의 `release_low_space()`와 `cleanup_pending()` 순서를 뒤집음. r2 두 모듈 1172행 중 A-22만 FAIL(같은 tick 문구가 빈 문자열). r1에서는 1171행이 모두 통과했다(GPA-PB-01) |\n"
     "| 선택 MLA-18 미생성 |"),
]


def main() -> None:
    data = DOC.read_bytes()
    assert hashlib.sha256(data).hexdigest().startswith(R1_DOC_SHA), "r2 doc must start as the r1 doc"
    text = data.decode("utf-8")
    for old, new in EDITS:
        assert text.count(old) == 1, (old[:60], text.count(old))
        text = text.replace(old, new)
    out = text.encode("utf-8")
    assert b"\r" not in out and out.endswith(b"\n")
    base = (R2.parents[1] / "g-p13b-ci/publish/compose/g13-manual-model-cases.md").read_bytes()
    assert hashlib.sha256(base).hexdigest().startswith("483be12a") and out.startswith(base)
    DOC.write_bytes(out)
    print(hashlib.sha256(out).hexdigest())


if __name__ == "__main__":
    main()
