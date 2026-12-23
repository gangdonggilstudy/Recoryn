## 6. 변이(필수 11, 선택 실행)

정의는 계약 `r4/cases.md` c.4 표(`research/rows.md` §5 대조)를 따른다. 위치는 후보 코드에서 다시 고정한다(`work/mutants_c.py`).

| 변이 | 정의(r4 c.4, 위치는 BASE) | 검출 행 |
|---|---|---:|
| R05b | `_delete_result` 대기·행 없음 분기의 `_announce`를 `warning.setText(text)` 단독으로(1168) | G05-{A0,A1}-PENDING-NOROW 2 |
| R05d | NOT_FOUND 분기를 같은 방식으로(1174) | G05-{A0,A1}-NOTFOUND 2 |
| MO-1 | `operation()` failure의 결과 호출을 직접 `warning.setText`로 되돌림(499) | O1-{K2,K3,K4}-{A1,A2}-* 11 |
| MO-2 | `_announce` 안의 결과 영역 쓰기 제거 | O1 35 + G05 12 + S1(STARTED 제외) 12 = 59 |
| MO-3 | `_announce` guard 반전 | O1-*-{A0,A1}-* 20(G05·S1 A0·A1도 추가 검출) |
| MO-4 | guard를 `_alert_text is not None`만 검사(표시 중 비교 제거) | O1-K4-A3-* 4 + O1-K1-A3-{F1,F3,F4} 3 = 7 |
| MO-5 | 삭제 실패 분기에서 `_adopt_pending`과 `refresh_sessions()` 둘 다 제거 | O1-K1-{A0..A3}-{F1,F3,F4} 12 |
| MO-7 | 두 닫힌 code 정확 일치 매핑 제거 | O1-K1-{A0..A3}-{F3,F4} 8 |
| MO-8 | 매핑을 넓혀 임의 예외 `args[0]`을 code로 통과 | O1-K1-{A0..A3}-F1 4 |
| MG10 | `_announce`가 alert 표시 중이면 결과 영역 쓰기 전에 return | G05-A1-{DONE,PENDING-ROW,PENDING-NOROW,NOTFOUND} 4 + RT 2 = 6 |
| MG11 | EXPORTED lambda를 `warning.setText(...)` 직접 쓰기로 되돌림(1119) | S1-EXPORTED-{A0,A1} 2 |

- **선택:**
  - MG11a: STARTED를 `_announce`로 보냄(U16, I2 예외 판별)
  - MO-12(Task 규칙 상실), MLT-1(success의 결과 영역 비움 제거): 판정 대기라 선택으로 실행
  - MO-6: 원 정의가 "A 또는 B"라 세 지점으로 나눴다. 6a는 삭제 실패 재조회를 `fresh_history=True`로, 6b는 `_closing_requested` guard 제거, 6c는 `operation()` failure 뒤 `refresh_sessions()` 추가다
  - R05x: a는 대기·행 없음 문구의 꼬리 문장 삭제, b는 그 호출 삭제
  - MLT-3: 비움의 alive guard 제거(검출 행은 `tests/ui/test_desktop_ui.py` QT-S3-03/04)
- **실측(§8):** 아래 "검출 행"은 계약 표기다. 실측 실패 행은 `work/mutation-c-summary.json`에 있고, 모든 필수 변이에서 계약 표기 행이 실측 실패 행의 부분집합이다(누락 0).
- **판정 규칙:** 정상본 PASS, 변이 적용본에서 목표 행의 목표 단언 FAIL이면 KILLED다. 수집 오류는 세지 않는다. 변이는 소유 사본에서 하나씩 적용하고, 치환이 정확히 1회인지 단언한다.
- **필수 변이가 걸리지 않는 행:** LT 8행과 S1-STARTED 3행이다(rows.md §5). 이 행들은 수명·I2 예외 회귀 방지 행이다. MG11a(선택)는 STARTED×A1·A2를 검출한다.

## 7. 제외·미검증

- r4 c.3의 제외와 사유를 따른다. K2×A2는 구성이 무거워 빼고, K2 다음 tick에 재주장이 없음을 기대로 둔다.
- C-O8의 절전 알림(449)과 닫기 대기(1615)는 LT-08 밖이다. 결과 영역을 쓰지 않는 코드임을 정적으로 확인한다(§2 U12).
- EXPORTED의 schema 2 조건, 비NTFS `_inspect_media_path` OSError 등 원 명세가 실행 가능성을 확인하지 않은 fixture는 시험 작성 때 확인한다. 구성할 수 없으면 이 절에 사유를 적는다. **결과:** 모두 구성했다. EXPORTED·LT-05는 미리 확정한 세션을 내보내며 schema 2 조건이 필요 없었다. REFUSAL-SYNC·LT-06은 인스턴스 `_inspect_media_path`가 PermissionError를 내게 해 NTFS에서 INSPECTION_UNAVAILABLE을 만들었다. K2-F2는 정의대로 close 때 `CAPTURE_ACK_PENDING`이다(U10 대체 불요).
- 실제 GUI 클릭, 창 모드 stderr, Windows 실장비는 실행하지 않는다.

## 8. 실행 결과(작성자 실행, `build/gs-p01c/runs/`)

- **사본:**
  - `run/base-lf`: 2b8275a LF archive + X1 r2 3파일(main.py `03105b52…`, test_x1 `1871ed6f…`, cases `0273bf25…`) + GS-P01b r3 4파일(main.py `89feac97…`, test_gsp01b `cc50dae2…`, test_track_health `7517453b…`, cases `07117f9c…`)
  - `run/cand-lf`: + GS-P01c main.py `d6e301c6…`와 이 시험·사례 문서
  - `run/cand-crlf`: autocrlf=true archive + 같은 파일 CRLF(src·tests .py 229개 중 LF 전용 0)
  - `run/mut-c`: 변이 전용
- **실행기:** `work/run.sh`. 메모리 L34 기준으로 거부한다.
- **시험:** `tests/ui/test_gsp01c_warning_slot_ui.py` `2b8c4ef3…`(1603줄, 수집 70, 함수 22). 수집 ID 집합은 §5의 70 ID와 같다.
- **후보:** LF는 하위 에이전트 `sa-cand1~3` 각 70/70(14.9~16.3초)이고, 이 세션의 `c-cand-lf`도 70/70이다. CRLF `c-cand-crlf`는 70/70이다.
- **BASE(`c-base-lf`, 하위 에이전트 `sa-base1`과 같음):** 70 FAIL / 0 PASS로 §5 예상과 같다. 전제(setup) 오류는 0이고, 모든 행의 실패 사유에 결과 영역(`operation_status`) 부재가 있다. 그 밖의 사유도 BASE 예상 근거와 맞는다. A1·A2에서는 실패 문구가 alert를 덮고, K1 F1·F3·F4에서는 재조회가 없고 F3·F4 code가 닫힌 code가 아니다.
- **변이(`work/mutants_c.py` `6ab7b5f2…`, 원본 `d6e301c6…` 고정, 20개 모두 1 span):** **필수 11/11 KILLED**이고, 계약 표기 목표 행 누락은 0이다.

  | 변이 | 실측 실패 행 | 계약 표기 | 표기 밖 추가 검출 |
  |---|---:|---:|---|
  | R05b | 2 | 2 | — |
  | R05d | 2 | 2 | — |
  | MO-1 | 26 | 11 | 결과 영역도 쓰지 않으므로 K4-A0·A3 8, K2·K3-A0, LT 5행 |
  | MO-2 | 66 | 59 | LT 7행 |
  | MO-3 | 66 | 20 | guard 반전으로 A2·A3와 LT·G05·S1 행 |
  | MO-4 | 7 | 7 | — |
  | MO-5 | 12 | 12 | — |
  | MO-7 | 8 | 8 | — |
  | MO-8 | 4 | 4 | — |
  | MG10 | 31 | 6 | alert 표시 중 결과 영역을 쓰지 않으므로 O1 A1·A2, S1 A1, LT-05 |
  | MG11 | 3 | 2 | LT-05 |

  선택 변이 결과:

  | 변이 | 결과 | 검출 행 |
  |---|---|---|
  | MO-12 | KILLED 3 | O1-K1-{A0,A1}-F2, LT-03 |
  | MLT-1 | KILLED 3 | LT-01·02·07 |
  | MG11a | KILLED 2 | S1-STARTED-A1·A2 |
  | R05x-a | KILLED 2 | G05-{A0,A1}-PENDING-NOROW |
  | R05x-b | KILLED 2 | G05-{A0,A1}-PENDING-NOROW |
  | MLT-3 | KILLED 2 | QT-S3-03·04, `test_desktop_ui.py`와 함께 실행 |
  | MO-6a | SURVIVED | 실패 재조회의 결과는 같고, 이력 재읽기 여부를 관측하는 행이 없다 |
  | MO-6b | SURVIVED, 동등 | busy 중 `closeEvent`는 `_closing_requested`를 세우지 않고 return한다(main.py `closeEvent`). 삭제 작업 중에는 guard가 늘 참이다 |
  | MO-6c | SURVIVED | K2에서는 동등하다(`_closing_requested`면 `refresh_sessions`가 바로 return). 다른 K에서 추가 재조회를 관측하는 행은 없다 |

  매 실행 뒤 RESTORE hash는 후보와 같다.
- **정적:** ruff check·format PASS(main.py, 새 시험), mypy(`src/recoryn scripts packaging`) 100 files 오류 0.
- **관련 모듈 회귀:** GS-P01b와 같은 tests/ui·integration 28 모듈이다. 새 시험은 따로 실행했다. LF `reg-lf` 3420/3420(316초), CRLF `reg-crlf` 3420/3420(321초). 조기 실행 `early-cand`(r37 전 BASE, 8 모듈)는 411/411이다.
- **HEAVY:** `tests/ui/test_basis_a11y_ui.py`(1254)는 작성자가 실행하지 않았다. root에 요청한다. 결과 영역이 새 QLabel(접근성 이름 `작업 결과`)이라 a11y 기준 시험의 대상이다.
