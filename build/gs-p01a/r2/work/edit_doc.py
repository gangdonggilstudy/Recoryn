"""GS-P01a r2: apply the root review R1 fixes (GPA-R1-01..04, RM-5) to the case document.

Each edit replaces text that occurs exactly once. Run once on the r1 copy in r2/candidate.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

DOC = Path("D:/project/Recoryn/build/gs-p01a/r2/candidate/docs/testing/gs-p01a-consent-status-cases.md")
R1_SHA = "d147db49b30de1a117219e22a22da634dd3869788233547a6bf5c9130937909d"

NEW_NODE = "`test_settle_privacy_checking_other_kind_cannot_mask_refreshed_stale_view`"

EDITS: list[tuple[str, str]] = [
    # GPA-R1-03 (1): header status and E
    (
        "상태: **초안(DRAFT), 작성자 게이트 전**. 2026-12-23, 작성 rcy-claude-p9(w5:p9, root 배정 r18 (2)). "
        "같은 세션의 하위 에이전트가 아래 입력을 옮겨 정리했다. 새 판정은 넣지 않았고, 입력끼리 다른 곳은 §10.1에 판단 보류로 모았다. "
        "자기 결과를 최종 승인하지 않는다. 같은 모델 사이의 검토는 인간 전문가나 실장비 검증을 대체하지 않는다(D06). "
        "행은 모두 **계획**이고 실행 집합 E는 아직 0이다. 실행 결과는 게이트 뒤 §9에 채운다.",
        "상태: **r2, 작성자 게이트 통과·root 비작성자 검토 R1 반영**. 2026-12-23, 작성 rcy-claude-p9"
        "(w5:p9, root 배정 r18 (2)·r30). 초안은 같은 세션의 하위 에이전트가 입력을 옮겨 정리했다. 입력끼리 다른 곳과 그 처리는 §10.1에 있다. "
        "자기 결과를 최종 승인하지 않는다. 같은 모델 사이의 검토는 인간 전문가나 실장비 검증을 대체하지 않는다(D06). "
        "276행은 모두 실행했다(실행 집합 E = Ω = 276, 결과는 §9).",
    ),
    # GPA-R1-03 (4): changed-file list
    (
        "- **변경 파일(계약 r4 §3):** `src/recoryn/ui/privacy.py`, 새 `tests/ui/test_gsp01a_consent_status_ui.py`, 이 문서.\n",
        "- **변경 파일(계약 r4 §3 + root 판정):** `src/recoryn/ui/privacy.py`, 새 `tests/ui/test_gsp01a_consent_status_ui.py`, "
        "`tests/ui/test_secret_lifetime_ui.py`(869행 한 줄 + node 하나, §1 범위), 이 문서.\n",
    ),
    # GPA-R1-03 (2): input hashes
    ("| 계약 r4 | `build/gs-p01-contract/r4/contract.md` | `2162becd…` |",
     "| 계약 r4 | `build/gs-p01-contract/r4/contract.md` | `cc36dc48…` |"),
    ("| 경우의 수 r4 | `build/gs-p01-contract/r4/cases.md` | `c52187c7…` |",
     "| 경우의 수 r4 | `build/gs-p01-contract/r4/cases.md` | `4df90e70…` |"),
    ("| 후보 diff | `build/gs-p01a/work/privacy.diff` | `2e61d9c9…` | §3.2 |\n"
     "| 이어받기 메모 | `build/gs-p01a/p9/takeover-notes.md` | `8f768abd…` | §3.1 정적 확인 (a)~(d) |\n",
     "| 후보 diff | `build/gs-p01a/work/privacy.diff` | `60da3d3f…` | §3.2 |\n"
     "| 이어받기 메모 | `build/gs-p01a/p9/takeover-notes.md` | `dda65c1f…` | §3.1 정적 확인 (a)~(d) |\n"
     "| root 비작성자 검토 R1 | `build/gs-p01a/review-root-r1/report.md` | `38cc4cee…` | §1 범위, §2 C-G2, §6.2, §7, §9, §10.1 (3) |\n"
     "| root 판정(GS-P01a R2) | `build/gs-p01a/decisions-r2.json` | (판정 원문) | GPA-R1-01~04, RM-5 |\n"),
    # GPA-R1-01: scope bullet and purpose sentence
    (
        "- 시험은 새 파일 하나와 기존 시험 한 줄이다. 기존 시험은 `tests/ui/test_secret_lifetime_ui.py` 869행 단언 한 줄만 바꾼다(root 판정 ①, 2026-12-23).\n",
        "- 시험은 새 파일 하나와 기존 시험 파일 `tests/ui/test_secret_lifetime_ui.py`의 두 곳이다. "
        "869행 단언 한 줄을 바꾸고(root 판정 ①, 2026-12-23), node 하나를 더한다(root 판정 GPA-R1-01 (a)).\n",
    ),
    (
        "  - 그 시험의 목적(다른 kind의 checking이 거부된 새 범위 view를 settle에서 가리지 못함)은 이 줄과 무관하며, 나머지 단언은 그대로다.\n",
        "  - **판별력 손실과 보완(GPA-R1-01).**\n"
        "    - 그 시험의 목적은 다음과 같다. 다른 kind가 CHECKING인 동안 다시 요청이 거부된 view를 settle helper가 완료로 세지 못하게 하는 것이다.\n"
        "    - 이 목적은 낡은 캐시 view가 남아 있는 모양에서만 판별된다. PRIVR-01 계열 helper는 \"캐시 있음 + 보낸 intent = 원하는 intent\"를 완료로 센다.\n"
        "    - GD-04 A는 범위 변경 때 캐시를 지운다. 그래서 바뀐 줄 아래에서는 이 모양이 사라진다. 후보판의 그 node는 attempt1b를 놓친다(root 검토 R1 §1 표, §9).\n"
        "    - 869 node는 범위 변경 뒤 캐시 무효화(C-G4)의 회귀로 그대로 둔다.\n"
        f"    - 판별은 새 node {NEW_NODE}가 맡는다. 같은 준비에서 구동만 같은 intent 재요청(`_action(\"stt\", \"refresh\")`)으로 바꿔 낡은 캐시 모양을 남긴다(검토 변형 `test_rv869_refresh.py` `121c1c2c…`와 같은 구동).\n"
        "    - 새 node는 BASE판·후보판 모두에서 attempt1·attempt1b를 고정 단언 `CHECKING_OTHER_KIND_MUST_NOT_MASK_REFRESHED_STALE_VIEW`로 잡는다(§9).\n",
    ),
    # GPA-R1-02: explicit C-G2 exception
    (
        "| C-G2 | selection_pending 중 status는 PENDING이다 | 정확히 \"선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다\"(`:1076` 기존 문구). 같은 선택(origin)으로 돌아오면 status를 다시 렌더 |",
        "| C-G2 | selection_pending 중 status는 PENDING이다 | 정확히 \"선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다\"(`:1076` 기존 문구). 같은 선택(origin)으로 돌아오면 status를 다시 렌더. "
        "**명시 예외(root 판정 GPA-R1-02):** pending 중 같은 문맥 오류(`_status_errors[kind]`)가 남아 있을 때 view 응답이 도착하면, status는 PENDING이 아니라 그 오류 code다. "
        "이는 `_on_work_ready` view 분기의 오류 우선(후보 `:1570`, BASE와 같음)이고, C-G3의 같은 문맥 오류 유지와 같은 규칙이다. "
        "pending 중 allow·revoke는 비활성이라 권한 영향은 0이다. 제품 변경은 없고, 계약 문구는 다음 계약 판에서 고친다 |",
    ),
    # GPA-R1-04: reset_clock side effects
    (
        "key 상태가 다음 view의 provider 사실로 보이는지는 확인하지 않았다 [미검증].\n",
        "key 상태가 다음 view의 provider 사실로 보이는지는 확인하지 않았다 [미검증].\n"
        "- **reset_clock(root 판정 GPA-R1-04).** T·D 뒤 도착한 이전 문맥의 `reset_clock` commit 결과도 버려진다. "
        "그러면 `_on_work_ready`의 두 후속 처리(후보 `:1631-1635`)가 생략된다.\n"
        "  - 모든 kind의 balance에 \"시계 기준 재설정 완료\"를 표시하는 것\n"
        "  - 모든 kind의 view를 다시 요청하는 것\n"
        "  - 그래서 T·D가 없었던 다른 kind에는 다음 재조회까지 이전 표시가 남을 수 있다.\n"
        "  - 저장된 재설정 사실은 실행 준비 때 다시 읽으므로 권한·전송 영향은 없다(정적 추론, 행 추가 없음).\n",
    ),
    # GPA-R1-03 (3): helper list; §6.5 and §7 references
    (
        "이 node들은 회귀로 본다. 기존 시험 수정은 §2의 한 줄뿐이다.\n",
        "이 node들은 회귀로 본다. 기존 시험 파일 수정은 §1 범위의 두 곳(869행 한 줄, 새 node 하나)뿐이다.\n",
    ),
    (
        "- **helper.** `tests/ui/test_secret_lifetime_ui.py`의 `settle_privacy`·`privacy_action`·`close_privacy`를 import한다. "
        "이 helper들은 바꾸지 않는다(그 파일에서 바꾸는 것은 §2의 869행 단언 한 줄뿐이다).\n",
        "- **helper.** `tests/ui/test_secret_lifetime_ui.py`의 `settle_privacy`·`spin_privacy`를 import한다"
        "(신규 모듈 27행, 실제 import와 같음). `privacy_action`·`close_privacy`는 쓰지 않는다. "
        "이 helper들은 바꾸지 않는다. 그 파일에서 바꾸는 것은 §1 범위의 두 곳(869행 단언 한 줄, 새 node 하나)뿐이다.\n",
    ),
    # §4.1 E column
    (
        "| G2A 사건열 | kind{stt, summary} × fact 표{F1 SESSION(A) active만, F2 LIBRARY active만} × 시작{N0, A1} × "
        "L=2 사건열 21개(Σ={sA, sB, sN, P, T, R}, 제외 X1~X4) | **168 / 0** |",
        "| G2A 사건열 | kind{stt, summary} × fact 표{F1 SESSION(A) active만, F2 LIBRARY active만} × 시작{N0, A1} × "
        "L=2 사건열 21개(Σ={sA, sB, sN, P, T, R}, 제외 X1~X4) | **168 / 168** |",
    ),
    ("× 문맥 사건(stt 7 + summary 8) | **90 / 0** |", "× 문맥 사건(stt 7 + summary 8) | **90 / 90** |"),
    ("× kind 2 | **10 / 0** |", "× kind 2 | **10 / 10** |"),
    ("시작과 fact 표는 seed로 고정 | **8 / 0** |", "시작과 fact 표는 seed로 고정 | **8 / 8** |"),
    ("| 합계 | | **276 / 0** |", "| 합계 | | **276 / 276** |"),
    ("Ω=F다. 실행 집합 E는 게이트 뒤 §9에 적는다.\n", "Ω=F이고, 실행 집합 E = Ω다(§9).\n"),
    # §9 fixed hashes
    (
        "| `tests/ui/test_secret_lifetime_ui.py`(869행 한 줄, root 판정 ①) | LF 40293 B, 934줄, sha256 `29e3282cc04647e9…` |",
        "| `tests/ui/test_secret_lifetime_ui.py`(869행 한 줄 + 새 node 하나, root 판정 ①·GPA-R1-01) | LF 42803 B, 993줄, sha256 `89007a6931c1b2ce…`"
        "(r1 `29e3282c…`에 새 node만 더함) |",
    ),
    # §9 purpose sentence
    (
        "- root 판정 ①로 그 줄을 `assert \"stt\" not in panel._views`로 바꾸었다. 시험 목적(다른 kind의 checking이 거부된 새 범위 view를 settle에서 가리지 못함)과 나머지 단언은 그대로다.\n",
        "- root 판정 ①로 그 줄을 `assert \"stt\" not in panel._views`로 바꾸었다. 나머지 단언은 그대로다.\n"
        "- **바뀐 줄 아래에서 그 node는 PRIVR-01 계열 helper를 판별하지 못한다**(GPA-R1-01). 범위 변경이 낡은 캐시를 지우기 때문이다. "
        "보완으로 새 node를 더했다(§1 범위, 아래 표).\n",
    ),
    # RM-5 note
    (
        "MG7(범위 콤보 handler가 `_changed`)은 T 직후 status(\"설정",
        "RM-5(root 검토 R1 변이: T·D에 `invalidate_kind` 추가)는 신규 모듈에서는 살아남는다. "
        "그러나 기존 관련 모듈 6개(정상본 1335 PASS)에서 55건 KILLED다. 즉 C-G5의 \"`invalidate_kind`를 부르지 않음\"은 suite 수준에서 검출된다(신규 모듈만으로는 아님). "
        "MG7(범위 콤보 handler가 `_changed`)은 T 직후 status(\"설정",
    ),
]


def main() -> None:
    data = DOC.read_bytes()
    assert hashlib.sha256(data).hexdigest() == R1_SHA, "run once, on the r1 copy"
    text = data.decode("utf-8")
    for old, new in EDITS:
        assert text.count(old) == 1, (old[:80], text.count(old))
        text = text.replace(old, new)
    out = text.encode("utf-8")
    assert b"\r" not in out
    DOC.write_bytes(out)
    print(len(EDITS), hashlib.sha256(out).hexdigest())


if __name__ == "__main__":
    main()
