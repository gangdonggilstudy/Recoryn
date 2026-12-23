실행 tree는 `git archive ddbb909` 472파일을 blob id로 대조한 사본이다(`build/g11b-live-tick-defense/work/run_tests.py`). 각 실행은 1회이고 자동 retry는 0이다. 기록은 `build/g11b-live-tick-defense/runs/<label>/`다.

| 게이트 | LF | CRLF |
| --- | --- | --- |
| 신규 23행, 후보 `1327f9e2…` | 23/23 × 3회(38.1~38.5초, `g-new-lf-1~3`) | 23/23(39.8초, `g-new-crlf`) |
| 신규 23행, BASE | 19 FAIL / 4 PASS(`dev-base-lf`) | 같은 19 FAIL / 4 PASS(`g-base-crlf`) |
| 관련 22모듈(ai_bridge·MainWindow를 쓰는 tests/ui·integration·unit, a11y 제외) | 4541/4541(292.7초) | 4541/4541(272.5초) |
| 정적 3종(LF, 2 files) | ruff check, ruff format --check, mypy 100 files 모두 PASS | — |

- **BASE FAIL 19:** LA-01~09, LN 4, LI 3, RS-01·02·06. 각 행이 의도한 이유로 FAIL했다.
  - LA·LN: 예외가 `_live_tick` 밖으로 나간다.
  - LI-01·02: 앞 구간 예외 때 live가 건너뛰어진다.
  - LI-03: tick이 DHU를 낸다.
  - RS: `ai_bridge.py tick` frame이 있다.
- **BASE PASS 4:** LA-10(안전 집합 밖은 BASE에서도 그대로 나감)과 RS-03·04·05(대조)다.
- **관련 22모듈:** `build/g11b-live-tick-defense/work/related-modules.txt`에 목록이 있다. `test_basis_a11y_ui.py`(1254)는 HEAVY 요청에 넣었다.
- **HEAVY(root 승인 대기, `build/g11b-live-tick-defense/heavy-request.md`):**
  - 변이 ML-01~10: 필수 8, 선택 2
  - `test_basis_a11y_ui` 1254 LF·CRLF(`-s`)
  - 실행 전이므로 변이 검출은 아직 미검증이다.
