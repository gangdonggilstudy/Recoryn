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
  - MO-12, MLT-1: 판정 대기
  - MO-6, R05x, MLT-3: r4 선택
- **판정 규칙:** 정상본 PASS, 변이 적용본에서 목표 행의 목표 단언 FAIL이면 KILLED다. 수집 오류는 세지 않는다. 변이는 소유 사본에서 하나씩 적용하고, 치환이 정확히 1회인지 단언한다.
- **필수 변이가 걸리지 않는 행:** LT 8행과 S1-STARTED 3행이다(rows.md §5). 이 행들은 수명·I2 예외 회귀 방지 행이다. MG11a(선택)는 STARTED×A1·A2를 검출한다.

## 7. 제외·미검증

- r4 c.3의 제외와 사유를 따른다. K2×A2는 구성이 무거워 빼고, K2 다음 tick에 재주장이 없음을 기대로 둔다.
- C-O8의 절전 알림(449)과 닫기 대기(1615)는 LT-08 밖이다. 결과 영역을 쓰지 않는 코드임을 정적으로 확인한다(§2 U12).
- EXPORTED의 schema 2 조건, 비NTFS `_inspect_media_path` OSError 등 원 명세가 실행 가능성을 확인하지 않은 fixture는 시험 작성 때 확인한다. 구성할 수 없으면 이 절에 사유를 적는다.
- 실제 GUI 클릭, 창 모드 stderr, Windows 실장비는 실행하지 않는다.

## 8. 실행 결과(작성자 실행)

코드와 시험을 쓴 뒤 채운다.
