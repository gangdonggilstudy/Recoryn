REVIEW_READY — G11b-LIVE-TICK-DEFENSE r2. root 검토 R1(S2 1 / S3 5)과 판정 R1을 반영했다. 제품 `ai_bridge.py`(`1327f9e2…`)는 r1과 같다. RS 행을 X1 유무와 무관한 불변식으로 바꿨고 LI-04·LN-05를 더했다(25행). X1 없는 tree와 X1 후보 `main.py`를 얹은 tree 양쪽에서 LF·CRLF 25/25, BASE 20 FAIL / 5 PASS, 검토 변이 R1-M1·M2 KILLED다. HEAVY(root 승인, 2026-12-23T04:36:20Z~04:47:09Z)는 변이 12/12 KILLED, a11y 1254 LF·CRLF 0 FAIL·`Internal C++ object` 0이다. root 비작성자 재확인을 요청한다.

# G11b-LIVE-TICK-DEFENSE r2 작성자 보고

## 0. 배정과 기준

| 항목 | 내용 |
| --- | --- |
| 배정 | root 대기 입력("GS-P03 r4 다음, G-P13b 재개 전") |
| 작성자 | rcy-claude-p9(w5:p9). 같은 모델 사이의 작업이다(D06 예외). 자기 최종 승인은 0이다 |
| 입력 | 검토 `../review-root-r1/report.md`(`2063e3a0…`), 판정 `../decisions-r1.json` |
| BASE | main `ddbb909`(배정 그대로). 현재 main `9b7ad0a`와 `ai_bridge.py` bytes가 같다(`23fc136f…`) |
| X1 결합 tree | `9b7ad0a` + X1-TICK-FIX 후보 `main.py`(`03105b52…`, `build/gs-p01-x1-tick-fix/candidate/`). `9b7ad0a`의 main.py(`91d9ee8f…`)가 X1 후보의 BASE(OBS1 `6a69f8c`)와 같아 그대로 얹을 수 있다(검토 §1) |

## 1. 후보(3파일, `r2/candidate/`)

| 파일 | sha256(LF) | r1 대비 |
| --- | --- | --- |
| `src/recoryn/ui/ai_bridge.py` | `1327f9e2…`(72022 B) | 같음 |
| `tests/ui/test_g11b_live_tick_defense_ui.py` | `801729eb…` | RS 불변식, LI-04, LN-05(25행) |
| `docs/testing/g11-resource-policy-cases.md` | `71dc63c2…` | 절만 고침(BASE 951줄 변경 0) |

발견별 대응은 `response.md`에 있다.

## 2. 게이트 결과

| 게이트(신규 25행) | tree | 결과 |
| --- | --- | --- |
| 후보 LF·CRLF | ddbb909(473파일), X1 없음 | 25/25 · 25/25 |
| 후보 LF | 9b7ad0a(477파일), X1 없음 | 25/25 |
| 후보 LF·CRLF | 9b7ad0a + X1 후보 main.py | 25/25 · 25/25 |
| BASE LF | ddbb909 | 20 FAIL / 5 PASS |
| 검토 변이 R1-M1 / R1-M2 | ddbb909 | KILLED 1(LI-04) / KILLED 1(LN-05) |

- **BASE FAIL 20:** LA-01~09, LN-01~05, LI-01~03, RS-01·02·06이다.
- **BASE PASS 5:** LA-10, LI-04, RS-03·04·05다.
- **r1 게이트(23행, `../runs/`):** 신규 LF 3회·CRLF 23/23, BASE 19 FAIL, 관련 22모듈 LF·CRLF 4541/4541, 정적 3종 PASS.
- **9b7ad0a 재확인(`../runs/m9-*`, 부록 `../recheck-9b7ad0a.md`):** 신규 LF·CRLF 23/23, BASE 같은 19 FAIL, 관련 23모듈 LF·CRLF 4564/4564.
- **r1 보고의 "472파일"은 틀렸다.** ddbb909는 473파일이다(R1-06).
- **r2에서 관련 모듈·mypy를 다시 돌리지 않은 이유:** 제품 bytes가 같고, 바뀐 것은 신규 시험 모듈뿐이다. 그 모듈은 ruff check·format을 통과했다.
- **HEAVY:** 아래 §2.1에 있다.

### 2.1 HEAVY 결과(root 승인, r2 후보)

- **승인과 실행 시각.** root 승인 시점 RAM 14.9 GB·커밋 11.5 GB, 시작 직전 RAM 14.8 GB·커밋 11.0 GB였다. 실행은 2026-12-23T04:36:20Z~04:47:09Z다.
- **실행 방식.** 시험 프로세스는 한 번에 1개였고, 실행 중 다른 시험은 0이었다. tree는 ddbb909, X1 없음이다. 기록은 `runs/heavy-summary.json`과 `runs/h-*`다.

| 변이 | 구분 | 정의 | 결과(실패 행) |
| --- | --- | --- | --- |
| 대조 | — | 후보 그대로 | 25/25 PASS |
| ML-01 | 필수 | `_live_tick` 방어 제거 | KILLED 18(LA-01~09, LI-03, LN-01~05, RS-01·02·06) |
| ML-02 | 필수 | ValidationError만 잡음 | KILLED 13(LA-02~08, LI-03, LN-01~05) |
| ML-03 | 필수 | Exception으로 넓힘 | KILLED 1(LA-10) |
| ML-04 | 필수 | 안내를 tick마다 씀 | KILLED 6(LN-01·02·04, RS-01·02·06) |
| ML-05 | 필수 | 성공 tick에 상태를 지우지 않음 | KILLED 1(LN-03) |
| ML-06 | 필수 | 보류 대신 `_live_blocked`에 넣음 | KILLED 11(LA-01~09, LN-02·03) |
| ML-07 | 필수 | `tick`의 finally 제거 | KILLED 2(LI-01·02) |
| ML-08 | 필수 | 앞 구간 예외까지 삼킴 | KILLED 2(LI-01·02) |
| ML-09 | 선택 | 모든 거부를 H 문구로 | KILLED 7(LA-03~08, LN-02) |
| ML-10 | 선택 | 안내에 `str(error)` 포함 | KILLED 18(H·G 문구를 쓰는 모든 행) |
| ML-11 | 필수 | 검토 R1-M1(live 먼저) | KILLED 1(LI-04) |
| ML-12 | 필수 | 검토 R1-M2(code만 key) | KILLED 1(LN-05) |

| `tests/ui/test_basis_a11y_ui.py`(`-q -s`) | LF | CRLF |
| --- | --- | --- |
| 수집 / FAIL | 1254 / 0 | 1254 / 0 |
| `Internal C++ object`(stdout+stderr) | 0 | 0 |
| 실행 시간 | 60.1초 | 60.0초 |

- **얇은 검출.** ML-03(LA-10), ML-05(LN-03), ML-11(LI-04), ML-12(LN-05)는 각 1행이 잡는다. 각 행이 그 규칙의 유일한 판별 행이다(case-space §5와 같음).

## 3. 남은 것

- **알려진 S3 잔여**(사례 문서 "남은 위험"):
  - R1-04: 보류 안내가 가려짐
  - R1-05: 안전 집합의 범위
- **X1 결합 확인:** X1 후보는 아직 리뷰 중이다. X1이 바뀌면 결합 tree를 다시 확인한다.

## 4. 운영

- **메모리:** 매 실행 전 L34 기준을 실행기 안에서 확인했다. 최저값은 RAM 12.5 GB, 커밋 여유 8.9 GB였다. 동시 시험 프로세스는 1개였다.
- **하위 에이전트:** 이 r2에서는 0이다. G-P13b 사실 대조 하위 에이전트 1개가 백그라운드에서 따로 돌았고, 쓰기는 `build/g-p13b-contract/work/factcheck.md`뿐이다.
- **쓰기 범위:** `build/g11b-live-tick-defense/r2/`와 C: TEMP(실행 뒤 삭제)뿐이다. r1 산출, Git, 공유 src·tests·docs, 배정표, 자동 메모리에는 쓰지 않았다.

## 5. 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
| `candidate/src/recoryn/ui/ai_bridge.py` | 72022 | `1327f9e2d96bfa3b7770cb55c46d7afd86a70abdaf10f1295f5bac835727c279` |
| `candidate/tests/ui/test_g11b_live_tick_defense_ui.py` | 23979 | `801729ebe2d62b6fb97382396152fbf7dd5157fe9ebd852b59804a09c85a707e` |
| `candidate/docs/testing/g11-resource-policy-cases.md` | 131147 | `71dc63c27057aa5fefe25f595f0a3a5464bef9cacab471a02234f8a8e85b2327` |
| `response.md` | 3324 | `a8a9b0e5f733e5cc1e7dfdc4e667da69cdad39238c2b78d073d8114a6b0fe615` |
| `heavy-request.md` | 1129 | `77a21a33518c66a78b525bfc13ccbbf07b7ddcb83eb66957f534e65cecee393b` |
| `work/edit_test.py` | 8224 | `74e6a76d68fc077623af4cae5310550084e42e8fc6bfeeb8ac1b10c10c9fb445` |
| `work/edit_doc.py` | 5424 | `7b16ab54573b72b1bb0d412e683fe60451300b64ed013a1e24bcd7cebfbc7389` |
| `work/gate_results_r2.md` | 2218 | `d2de957d9022e1d5a9e001969ef4500e54d3202abb97b45704bdbfa662046d38` |
| `work/run_tests.py` | 5562 | `5d6145b02fae01eb33c89173dc43dd45fc956154b048d427210660430339d4b2` |
| `work/make_mutants.py` | 4891 | `7d37437f77d33fc6b10c740445dc847c91df3a726f3812d0303254e940d39b11` |
| `work/mutants/mutants.json` | 2221 | `1173d51d46c184a074c55dc2c8a2b742e4d79cf792fbe0124daf03187e472254` |
| `work/run_heavy.py` | 2887 | `c1408ee844695f1095d632f5fd89fa77aca95ce0c17087e7d569dad15981262e` |
| `runs/heavy-summary.json` | 12017 | `9d4c8fb3ec53699e4900f91bdcad9141c0a771392e2242073f69a418ea063521` |
| `work/make_report.py` | 6727 | `e9b54dbb081bc4228a4a5979dbfcd8cfe417336db2b002f746146a5629a3d53b` |
