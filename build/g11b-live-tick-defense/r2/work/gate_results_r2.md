실행 tree는 `git archive`를 blob id로 대조한 사본이다. ddbb909는 **473파일**, 9b7ad0a는 477파일이다(r1 절의 "472파일"은 틀렸다, R1-06). 실행기는 `build/g11b-live-tick-defense/r2/work/run_tests.py`(r1 실행기 + `G11B_BASE`·`G11B_X1_MAIN` 덮어쓰기)다. 각 실행은 1회이고 자동 retry는 0이다. 기록은 `build/g11b-live-tick-defense/r2/runs/<label>/`다.

| 게이트(r2, 신규 25행) | tree | 결과 |
| --- | --- | --- |
| 후보 LF | ddbb909, X1 없음 | 25/25(38.9초, `g-ddbb-lf`) |
| 후보 CRLF | ddbb909, X1 없음 | 25/25(39.0초, `g-ddbb-crlf`) |
| 후보 LF | 9b7ad0a, X1 없음(main.py `91d9ee8f…`) | 25/25(37.9초, `g-9b-lf`) |
| 후보 LF | 9b7ad0a + X1 후보 main.py `03105b52…` | 25/25(38.5초, `g-9b-x1-lf`) |
| 후보 CRLF | 9b7ad0a + X1 후보 main.py | 25/25(38.5초, `g-9b-x1-crlf`) |
| BASE(ai_bridge `23fc136f…`) LF | ddbb909 | 20 FAIL / 5 PASS(`g-base-ddbb-lf`) |
| 검토 변이 R1-M1(live 먼저) | ddbb909 | KILLED 1(LI-04, `m-R1-M1`) |
| 검토 변이 R1-M2(code만 key) | ddbb909 | KILLED 1(LN-05, `m-R1-M2`) |

- **BASE FAIL 20:** LA-01~09, LN-01~05, LI-01~03, RS-01·02·06이다. LN-05는 BASE에서 예외가 `_live_tick` 밖으로 나가 FAIL한다.
- **BASE PASS 5:**
  - LA-10(안전 집합 밖은 BASE에서도 그대로 나감)
  - LI-04(정상 경로의 순서는 BASE와 같음, 회귀 방지)
  - RS-03·04·05(대조)
- **r1 게이트(23행, `build/g11b-live-tick-defense/runs/`)는 그대로다.**
  - 신규 LF 3회·CRLF 23/23
  - BASE 19 FAIL
  - 관련 22모듈 LF·CRLF 4541/4541
  - 정적 3종 PASS
- **9b7ad0a 재확인(r1 뒤, `build/g11b-live-tick-defense/runs/m9-*`, 부록 `recheck-9b7ad0a.md`):**
  - 신규 LF·CRLF 23/23
  - BASE 같은 19 FAIL
  - 관련 23모듈 LF·CRLF 4564/4564
- **r2에서 관련 모듈을 다시 돌리지 않은 이유:** 제품 `ai_bridge.py`는 r1과 bytes가 같고, 바뀐 것은 신규 시험 모듈뿐이다.
- **HEAVY(r2 후보로 재요청, `build/g11b-live-tick-defense/r2/heavy-request.md`):**
  - 변이 12개(ML-01~10 + 검토 R1-M1·M2를 ML-11·12로)
  - `test_basis_a11y_ui` 1254 LF·CRLF(`-s`)
  - 실행 전이므로 ML 변이 검출은 아직 미검증이다.
