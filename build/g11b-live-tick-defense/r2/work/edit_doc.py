"""G11b r2: update the case-document section (review R1-01..06) in r2/candidate; gate results from a file."""

from __future__ import annotations

import hashlib
from pathlib import Path

R2 = Path(__file__).resolve().parent.parent
DOC = R2 / "candidate/docs/testing/g11-resource-policy-cases.md"
R1_SHA = "e274e804618ecc4fa0db63e17e7524e6a3a97699a8306eea9eb1fc001c9b59c9"
RESULTS = R2 / "work/gate_results_r2.md"

EDITS: list[tuple[str, str]] = [
    ("## §G11b-LIVE-TICK-DEFENSE(X-1 보조 방어, ddbb909 기준)\n",
     "## §G11b-LIVE-TICK-DEFENSE(X-1 보조 방어, ddbb909 기준, r2)\n\n"
     "r2는 root 비작성자 검토 R1(`build/g11b-live-tick-defense/review-root-r1/report.md`)과 판정 `decisions-r1.json`을 반영했다. 제품 `ai_bridge.py`는 r1과 같다. 바뀐 것은 시험 2행 추가, RS 기대, 이 절이다.\n"),
    ("### 경우의 수(23행)\n", "### 경우의 수(25행)\n"),
    ("| LN 안내 상태 | 사건열 4 | `_live_tick()` 반복 | 4 / 4 |", "| LN 안내 상태 | 사건열 5 | `_live_tick()` 반복(LN-05는 녹음 정지·새 녹음 포함) | 5 / 5 |"),
    ("| LI tick 구간 독립 | 3 | `tick()` | 3 / 3 |", "| LI tick 구간 독립 | 4 | `tick()` | 4 / 4 |"),
    ("| 합계 | | | **23 / 23** |", "| 합계 | | | **25 / 25** |"),
    ("  - H·live 끔·live 켬·H는 1회다.\n",
     "  - H·live 끔·live 켬·H는 1회다.\n"
     "  - LN-05(r2, R1-03): 세션 A에서 H → 녹음 정지 → 새 녹음 B에서 같은 H는 2회다. 상태는 (녹음 세션, code)다. 정지 중에는 live tick을 부르지 않으므로 보류 상태가 지워지지 않는다. 그래서 두 번째 안내는 세션 성분에만 달려 있다.\n"),
    ("  - 앞 구간 정상 + 보류: 예외 0, 앞 구간 실행, 안내 H다.\n",
     "  - 앞 구간 정상 + 보류: 예외 0, 앞 구간 실행, 안내 H다.\n"
     "  - LI-04(r2, R1-02): 정상 경로에서 호출 순서가 \"선택 구간(`request_attestation_check`) → live(`_transcribe`)\"다. BASE와 같은 순서이고, live를 먼저 부르는 변이 R1-M1을 잡는다.\n"),
    ("  - 잔여 행에서는 ai_bridge frame을 가진 예외가 0이다. `_tick` 예외는 `library.chunks`에서 난다(R-S-off 모양).\n"
     "  - 저장 오류·장치 indicator와 alert는 X1 없이도 보인다.\n",
     "  - **X1과 무관한 불변식(r2, R1-01 (a)).** RS 행은 X1(`MainWindow._tick` 격리)이 있든 없든 같은 단언이 성립한다.\n"
     "    - 모든 tick에서 ai_bridge frame은 0이다.\n"
     "    - 잔여 행의 tick 예외는 None이거나(X1이 있음), `ValidationError(DHU)`이면서 frame이 `main.py _tick` → `library.py chunks` 순서다(X1 없음, R-S-off 모양).\n"
     "    - timer 1회의 excepthook 보고는 0개 또는 1개이고, ai_bridge frame은 0이다.\n"
     "    - RS-03(live 끔)은 ai_bridge frame 0, 안내 0, 저장 오류 표시만 단언한다.\n"
     "  - 저장 오류·장치 indicator와 alert는 X1 유무와 무관하게 보인다.\n"),
    ("- **안내 방식.** `job_status` 문구만 쓰고 announcer는 쓰지 않는다. 기존 `_live_tick` 보류 문구와 같은 방식이다.\n",
     "- **안내 방식.** `job_status` 문구만 쓰고 announcer는 쓰지 않는다. 기존 `_live_tick` 보류 문구와 같은 방식이다.\n"
     "- **안내가 가려짐(알려진 S3 잔여, R1-04, root 수용).** 같은 tick에서 `_selected_tick`이 `_live_tick`보다 먼저 `job_status`를 덮어쓸 수 있다(`panel.load` → `show_ai_status`(`content.py:282-283`), 후보 `ai_bridge.py:1437` `show_ai_status`·`:1447` `job_status.setText`. 검토 R1은 1429행으로 적었으나 실제 행은 이 둘이다). 보류 상태가 그대로면 보류 문구를 다시 쓰지 않는다. 그래서 녹음 중 다른 세션을 누르거나 job 상태가 바뀌면, 보류가 계속되는 동안에도 다른 문구가 남을 수 있다. 기존 `_live_tick` 안내(\"미완료 임시 전사 이력 …\", \"임시 전사 중단 …\")와 같은 한 번 쓰기 방식이다. 제품은 바꾸지 않는다.\n"
     "- **안전 집합의 범위(알려진 S3 잔여, R1-05, root 수용).** 안전 집합 {`ValueError`, `KeyError`, `OSError`, `sqlite3.Error`}이 `_live_step` 전체를 덮는다(C-L1 ④, GD-26). 그래서 읽기가 아닌 거부(예: `ResourceRequest`·`plan_static`의 `ValidationError(\"INVALID_RESOURCE_REQUEST\")`, `models/resources.py:178`·`:368`)와 프로그래밍 수준의 ValueError·KeyError도 \"세션 상태 확인 불가 · 임시 전사 보류\"로 보이고 traceback을 남기지 않는다. TypeError·AttributeError·NameError는 그대로 나간다(LA-10). P10에서 다시 본다.\n"),
]


def main() -> None:
    data = DOC.read_bytes()
    assert hashlib.sha256(data).hexdigest() == R1_SHA, "run once, on the r1 copy"
    text = data.decode("utf-8")
    for old, new in EDITS:
        assert text.count(old) == 1, (old[:80], text.count(old))
        text = text.replace(old, new)
    start = text.index("### 작성자 게이트 결과\n")
    end = text.index("### 남은 위험\n")
    results = RESULTS.read_text(encoding="utf-8").rstrip("\n")
    text = text[:start] + "### 작성자 게이트 결과\n\n" + results + "\n\n" + text[end:]
    out = text.encode("utf-8")
    assert b"\r" not in out
    DOC.write_bytes(out)
    print(len(EDITS), hashlib.sha256(out).hexdigest())


if __name__ == "__main__":
    main()
