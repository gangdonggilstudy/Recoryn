"""GS-P01a r2: fill the r2 gate results into case document section 9 (run after edit_doc.py)."""

from __future__ import annotations

import hashlib
from pathlib import Path

DOC = Path("D:/project/Recoryn/build/gs-p01a/r2/candidate/docs/testing/gs-p01a-consent-status-cases.md")

EDITS: list[tuple[str, str]] = [
    (
        "- **실행:** 실행기는 `build/gs-p01a/work/run_tests.py`다. 각 실행은 1회이고 자동 retry는 0이다. "
        "기록은 `build/gs-p01a/runs/<label>/`에 있다.\n",
        "- **실행:** 각 실행은 1회이고 자동 retry는 0이다.\n"
        "  - r1 실행기는 `build/gs-p01a/work/run_tests.py`이고, 기록은 `build/gs-p01a/runs/<label>/`다.\n"
        "  - r2 실행기는 `build/gs-p01a/r2/work/run_tests.py`다. r1과 같고, 후보 위치와 helper 변형 덮어쓰기(`--edit`)만 다르다. 기록은 `build/gs-p01a/r2/runs/<label>/`다.\n"
        "- **tree 기준:** 두 실행기 모두 `4d7b297`로 tree를 만든다. 현재 main `ddbb909`와 다른 파일은 3개뿐이고, 모두 이 절에서 돌린 모듈 밖이다.\n"
        "  - `docs/reviews/test-ui-receipt-02-review.md`\n"
        "  - `docs/testing/g11-resource-policy-cases.md`\n"
        "  - `tests/ui/test_resource_policy_ui.py`(PrivacyPanel을 쓰지 않음)\n",
    ),
    (
        "| 후보 | 277 PASS(`v2-cand-lf`, HEAVY 대조 `h-control`) | 277 PASS(`v2-cand-crlf`) |\n"
        "| 실행 시간 | 74.0초 | 72.9초 |\n",
        "| 후보 | 277 PASS(`v2-cand-lf`, HEAVY 대조 `h-control`, r2 `g-new-lf`) | 277 PASS(`v2-cand-crlf`, r2 `g-new-crlf`) |\n"
        "| 실행 시간 | 74.0초(r2 76.6초) | 72.9초(r2 78.5초) |\n",
    ),
    (
        "보완으로 새 node를 더했다(§1 범위, 아래 표).\n",
        "보완으로 새 node를 더했다(§1 범위, 아래 표).\n"
        "\n"
        "**새 node와 PRIVR-01 계열 helper 검출(r2, LF, 각 1회, `r2/runs/h-*`)**\n"
        "\n"
        "helper 변형은 `r2/work/make_helper_variants.py`가 r2 시험 파일에서 만든다.\n"
        "- attempt1: `build/priv-flaky-01/candidate-attempt1.py`(`70601593…`)의 helper\n"
        "- attempt1b: attempt1 + 첫 대기 전 명시 retry. helper 부분은 root 검토 변형과 bytes가 같다.\n"
        "\n"
        "| 제품 | helper | 869 node | 새 node |\n"
        "| --- | --- | --- | --- |\n"
        "| BASE판(`186e3cf7…`) | 정상 | FAIL(채택 줄, C-G4 단언) | PASS |\n"
        "| BASE판 | attempt1 | FAIL(채택 줄) | FAIL `CHECKING_OTHER_KIND_MUST_NOT_MASK_REFRESHED_STALE_VIEW` |\n"
        "| BASE판 | attempt1b | FAIL(채택 줄) | FAIL 같은 단언 |\n"
        "| 후보판(`ba778379…`) | 정상 | PASS | PASS |\n"
        "| 후보판 | attempt1 | FAIL(bounded fixture gate) | FAIL 같은 단언 |\n"
        "| 후보판 | attempt1b | **PASS(놓침, root 검토 R1 재현)** | FAIL 같은 단언 |\n"
        "\n"
        "- **결정성:** 후보판에서 새 node를 정상 helper로 5회(5 PASS), attempt1b로 5회(5 FAIL, 모두 같은 단언) 돌렸다(`r2/runs/rep-*`).\n",
    ),
    (
        "| 채택 전(`v2-related-*`, 참고) | 2516 PASS / 1 FAIL(위 시험) | 같음 |\n",
        "| 채택 전(`v2-related-*`, 참고) | 2516 PASS / 1 FAIL(위 시험) | 같음 |\n"
        "| r2, 새 node 포함(`r2/runs/g-related-*`) | 2518 PASS(243.3초) | 2518 PASS(226.3초) |\n"
        "| r2, 빠졌던 13번째 모듈 `tests/ui/test_local_server_notice_ui.py`(`r2/runs/g-notice-*`) | 72 PASS | 72 PASS |\n",
    ),
    (
        "`tests/property/test_secret_lifetime_case_space`, `tests/unit/test_secret_lifetime`.\n",
        "`tests/property/test_secret_lifetime_case_space`, `tests/unit/test_secret_lifetime`.\n"
        "- **목록 정정(r2):** PrivacyPanel을 쓰는 시험 모듈을 다시 세니 14개였다(`grep PrivacyPanel|recoryn.ui.privacy|settle_privacy`).\n"
        "  - `tests/ui/test_basis_a11y_ui.py`는 HEAVY에서 따로 돌렸다.\n"
        "  - `tests/ui/test_local_server_notice_ui.py`는 r1 목록에서 빠져 있었다. r2에서 LF·CRLF로 돌렸다(위 표).\n",
    ),
]


def main() -> None:
    text = DOC.read_bytes().decode("utf-8")
    for old, new in EDITS:
        assert text.count(old) == 1, (old[:80], text.count(old))
        text = text.replace(old, new)
    out = text.encode("utf-8")
    assert b"\r" not in out
    DOC.write_bytes(out)
    print(len(EDITS), hashlib.sha256(out).hexdigest())


if __name__ == "__main__":
    main()
