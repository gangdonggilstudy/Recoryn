## 6. 변이(필수 11, 선택 실행)

정의는 계약 `r4/cases.md` b.4 표를 따른다. 위치는 후보 코드에서 다시 고정한다(`work/mutants.py`).

| 변이 | 정의(단일 지점) | 검출 행 |
|---|---|---|
| MC-1 | `app/status.py:38` PAUSED 문구에서 " · 중단 구간은 복원되지 않습니다"를 지운다 | C16P-sf0-ack0-fail0, C16W-after-pause, C16W-next-tick |
| MC-2 | `app/status.py`의 PAUSED 분기를 첫 분기(storage_failed 앞)로 올린다 | C16P 플래그 참 7행 |
| M3 | 비동기 선택 읽기 실패 적용 분기에서 SAFE setPlainText를 지운다 | T1-R2·R3·R5(27), Q1(3), Q1S |
| M4 | 동기 `ai_bridge.selection` guard 실패 분기에서 패널 초기화를 지운다 | T1-R4(4), Q1(3) |
| M5 | 안전 실패 상수에서 `sqlite3.Error`를 뺀다(1 span) | T1-R4-X7, R6-X7(N·A), R7-X7(A·P·E), R8-X7, R9-X7(A·P) |
| M6 | `_tick`의 `ai_bridge.tick()` 격리를 지운다 | T1-R6(8) |
| M7 | `_tick`의 `chunks` 실패 때 tick의 나머지를 return으로 건너뛴다 | T1-R7(18), L11 |
| M8 | 비동기 선택 결과 적용의 세대 비교를 지운다 | Q4(2), Q4S(2), Q8-review-details(2) |
| M10 | worker가 읽기 실패 대신 빈 chunks·정상 상세 DTO를 돌려준다 | T1-R2·R3·R5(27) |
| M11 | captured의 epoch 비교 `!=`를 `==`로 뒤집는다 | L05, L06, L11 |
| M15 | 저장 실패 indicator 문구를 다른 리터럴로 바꾼다 | L08, L09 |

- **선택 실행(GD-22a 권고 후보와 계약 선택):** M17(캐시 key 비교 제거 → L13), M18(녹음 소멸 때 초기화 생략 → L12), M19(busy·실패 때 previous 0 → L06·L11), M20(닫기·파괴 guard 제거 → QG), M21(명시 상세 우선 제거 → Q8), M22(세대를 선택 변경 때만 증가 → Q8 복구·확정), M23(선택 읽기를 제어 pool에 제출 → Q9), M24(대기 문구 생략 → Q1·Q4). M6b(ai_bridge.tick 순서 되돌림 → R6-XO)도 실행한다.
- **판정 규칙:** 정상본 PASS, 변이 적용본에서 목표 행의 목표 단언 FAIL이면 KILLED다. 수집·import 오류만 난 경우는 세지 않는다. 변이는 소유 사본에서 하나씩 적용하고, 치환이 정확히 1회인지 단언한다.

## 7. 제외·미검증

- 계약 b.3 "제외와 사유"를 따른다(비동기 C→B 역순, `inspection_error` × Q4S, X8 `Library is closed`, R3·R4·R5 × D≠N, L14, key에서 session_id만 뺀 변이, G01BR-16(b)).
- Q1S는 주입으로 바꿨다(§2). 실제 세션 데이터 손상 형은 확인하지 않았다.
- R9의 "안전 문구"는 만들지 않았다(§2 U3).
- 실제 GUI 클릭, 창 모드 stderr(QG의 C++ 메시지는 stderr capture로 대신 본다), Windows 실장비는 실행하지 않는다.

## 8. 실행 결과(작성자 실행)

코드와 시험을 쓴 뒤 채운다.
