# HEAVY 요청 — GS-P01a 작성자 게이트(rcy-claude-p9)

root 승인을 받으면 1건씩 순차로 실행한다. 시작 직전에 L34 메모리 기준(RAM 6 GB 이상, 커밋 여유 2 GB 이상)을 확인하고, 실행 중에는 다른 시험을 돌리지 않는다.

## H1. 변이 묶음(필수 6 + 선택 3)

- **정의:** `work/make_mutants.py` → `work/mutants/*.py`, `mutants.json`.
  - 후보 privacy.py `cd62970d…`에 대한 단일 span 편집이다.
  - 필수: MG1, MG2, MG3, MG4, MG6, MG7
  - 선택: MG5, MG8, MG9
  - 정의는 계약 r4 a.4 표를 따르고, MG7은 "범위 콤보 handler가 `_changed`"인 변형으로 고정했다(case-space §6).
- **실행:** `work/run_tests.py <label> cand lf --mutant work/mutants/<ID>.py -- tests/ui/test_gsp01a_consent_status_ui.py -q`
  - 순서: 정상 대조 1회 → 변이 9개, 각 1회
  - 한 번 실행은 277 node이고 LF 약 75초다. 합계는 약 13분, 시험 프로세스는 1개다.
- **판정:** 대상 행의 단언 실패만 KILLED로 센다. import·수집 오류·timeout은 INVALID다.

## H2. `tests/ui/test_basis_a11y_ui.py`(수집 1254) LF·CRLF

- **이유:** PrivacyPanel을 쓰는 관련 모듈 가운데 1000개 이상인 유일한 모듈이다.
- **실행:** `work/run_tests.py a11y-lf cand lf -- tests/ui/test_basis_a11y_ui.py -q`, 그리고 `a11y-crlf cand crlf`.
