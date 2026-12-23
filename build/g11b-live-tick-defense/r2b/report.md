REVIEW_READY — G11b-LIVE-TICK-DEFENSE r2b. 재확인 R2(ACCEPTABLE, S3 2)의 G11B-R2-01·02를 문서·주석만으로 고쳤다. 제품 `ai_bridge.py`(`1327f9e2…`)와 시험 동작은 r2 그대로다. 신규 모듈 25행이 X1 없는 tree와 X1 tree LF에서 각 25/25다. root 비작성자 재확인을 요청한다.

# G11b-LIVE-TICK-DEFENSE r2b 작성자 보고

## 0. 배정과 기준

| 항목 | 내용 |
| --- | --- |
| 배정 | root 대기 입력("G-P13b를 이어 가기 전에 G11b r2b로 문서·주석만") |
| 작성자 | rcy-claude-p9(w5:p9). 같은 모델 사이의 작업이다(D06 예외). 자기 최종 승인은 0이다 |
| 입력 | 재확인 `../review-root-r2/report.md`(ACCEPTABLE, S3 2), r2 후보 `../r2/candidate/` |

## 1. 바뀐 것(`r2b/candidate/`, `work/edit_r2b.py`가 r2 hash를 확인한 뒤 고침)

| 항목 | r2 | r2b |
| --- | --- | --- |
| **R2-01** 사례 문서 992행 표 | "RS 재현 행(X1 없음, BASE `main.py`)" | "RS 재현 행(X1 유무와 무관한 불변식)" |
| **R2-01** 시험 278행 `Rig.main_tick` docstring | "on BASE main.py" | "(with or without X1)" |
| **R2-01** RS-03 설명 | "…표시만 단언한다" | X1 무관 판별 단언 셋(ai_bridge frame 0, 안내 0, 저장 오류 표시)에 더해 잔여 행 공통 예외 불변식과 C-L6 녹음 경로 단언(writer 거부 1건, 세션 RECORDING)도 함께 본다. R-S-off의 BASE 동작 자체는 단언하지 않는다 |
| **R2-02** RS 설명 | — | "X1이 있으면 tick 예외가 0이라 frame 단언은 판별하지 못한다. 그때 RS-01·02·06은 안내·provider 단언이 판별하고, '`_live_tick` 밖 예외 0'은 LA·LN·LI가 맡는다." |

- 절 머리에 r2b 한 줄을 더했다.
- 시험 565행 주석 "(no X1, the R-S-off shape)"는 X1이 없는 갈래를 설명하는 문장이라 그대로 두었다.
- 문서는 BASE 951줄 변경이 0이다.

| 파일 | r2 | r2b |
| --- | --- | --- |
| `src/recoryn/ui/ai_bridge.py` | `1327f9e2…` | 같음 |
| `tests/ui/test_g11b_live_tick_defense_ui.py` | `801729eb…` | `9e8efd52…`(docstring 1줄) |
| `docs/testing/g11-resource-policy-cases.md` | `71dc63c2…` | `7efea562…` |

## 2. 재실행(신규 모듈, 1회씩, `runs/`)

| tree | 결과 |
| --- | --- |
| ddbb909, X1 없음(473파일), LF | 25/25(41.3초, `g-ddbb-lf`) |
| 9b7ad0a + X1 후보 main.py `03105b52…`(477파일), LF | 25/25(41.1초, `g-9b-x1-lf`) |

- ruff check·format --check(시험 파일) PASS다.
- r2의 나머지 게이트(CRLF, BASE 20 FAIL / 5 PASS, 검토 변이)와 HEAVY(변이 12/12 KILLED, a11y 1254 LF·CRLF 0 FAIL)는 제품과 시험 동작이 같으므로 그대로 유효하다(`../r2/report.md`).

## 3. 운영

- **메모리:** 실행 전 L34 기준을 확인했다. 최저값은 RAM 10.7 GB, 커밋 여유 7.8 GB였다(root의 GS-P01b a11y HEAVY와 같은 시기였고, 제 쪽 시험 프로세스는 1개였다).
- **하위 에이전트:** 0이다.
- **쓰기 범위:** `build/g11b-live-tick-defense/r2b/`와 C: TEMP(실행 뒤 삭제)뿐이다. Git, 공유 파일, 자동 메모리에는 쓰지 않았다.

## 4. 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
| `candidate/src/recoryn/ui/ai_bridge.py` | 72022 | `1327f9e2d96bfa3b7770cb55c46d7afd86a70abdaf10f1295f5bac835727c279` |
| `candidate/tests/ui/test_g11b_live_tick_defense_ui.py` | 23984 | `9e8efd523ef2c7e82d4d3ceab6ce94b95c6ddd82675577fb348277f10caa25ab` |
| `candidate/docs/testing/g11-resource-policy-cases.md` | 131784 | `7efea562b1ef2d591befacdf60a6b1ca5d823e38fdb772054fa95995c325647e` |
| `work/edit_r2b.py` | 2893 | `01fd25186f9793cabe7a9e690f7a1d26aeaac44014d15aac69f98af8779d0368` |
| `work/run_tests.py` | 5597 | `ca5099cecc30d24318c2c2e39ff603ef1813bd1275a43311b1adea0ffe3cf591` |
