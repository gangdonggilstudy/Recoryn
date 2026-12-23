# GS-P01c 경우의 수 — 경고 slot과 결과 영역(R2-O1, G05R-07, GD-08~GD-12)

- **상태:** 작성자 경우의 수(코드보다 먼저). 비작성자 검토 전이다.
- **작성:** rcy-claude-p8(w5:p8). 배정은 root r35다.
- **계약:** `build/gs-p01-contract/r4/contract.md`(`cc36dc48…`) 단위 c(C-O1~C-O9), §2(I1~I8), §2.1(RV-02), `r4/cases.md`(`4df90e70…`) c.3·c.4.
- **판정:** `decisions-r1.json`(`512c4d51…`), `decisions-r2.json`(`cc12dc1f…`), `decisions-r3.json`(`13c77de6…`)의 unit_c. 내용은 GD-08a LT-B, GD-09a α-M, GD-10a 재시도 결과 포함, GD-11a (b) + I2 명시 예외다.
- **BASE:** `2b8275a`(OBS1 r2 공개 후보) archive 위에 X1-TICK-FIX 후보 3파일과 GS-P01b 후보 4파일을 얹은 tree다. main.py는 `89feac97…`이고 행 번호는 이 기준이다. 대응은 `build/gs-p01c/research/code-map.md`에 있다. GS-P01b가 검토에서 바뀌면 다시 맞춘다.
- **행 명세 출처:** `build/gs-p01c/research/rows.json`(70 ID, 출처 포함)에 §2의 작성자 결정을 덧씌워 §5 표를 만들었다(`work/make_cases.py`).

## 1. 요구사항(계약 c.2 요약, BASE 행)

| ID | 요구 | 바꾸는 곳 |
|---|---|---|
| C-O1 | 전용 결과 영역 `operation_status`(QLabel, 접근성 이름 `작업 결과`)를 둔다. 모든 `operation()` 실패의 `작업 실패: {code} · 보존된 원본과 복구 정보를 확인하세요.`를 결과 영역에 쓰고, 다음 tick 뒤에도 남긴다. QTIMER alive guard 뒤에 쓴다 | `_build`(warning 306 뒤), `operation()` failure 499 |
| C-O2 | alert가 표시 중이면 warning을 바꾸지 않는다. alert가 없으면 warning에도 쓴다(`_announce` 의미) | failure 499 → `_announce` |
| C-O3 | 삭제가 실패하면 `_adopt_pending`과 `refresh_sessions()`로 재조회한다. `fresh_history=True`가 아니고 닫기 요청 중도 아니다 | `_delete_result` |
| C-O4 | 삭제 worker가 예외를 잡아 결과로 돌려준다(GD-09a α-M). 정확 일치 2 code만 매핑하고, 그 밖은 `Task.SAFE_CODES` 규칙 ①~③을 그대로 쓴다 | 삭제 worker 1137~1145 |
| C-O4b | 삭제 실패 표시는 C-O1과 같은 문구 형식이다. 결과 영역에는 항상 쓰고 warning에는 `_announce` 규칙으로 쓴 뒤 C-O3 재조회를 한다 | `_delete_result` |
| C-O5 | 결과 경로 DEVICES·REFUSAL(비동기·동기)·RECOVERED·FINALIZED·EXPORTED를 결과 영역에 쓰고 warning은 `_announce` 규칙을 따른다. **STARTED는 결과 영역과 warning에 직접 쓴다(GD-11a (b), I2 명시 예외)** | 574, 941, 1027, 1093~1100, 1119 → `_announce`. 605는 직접 쓴다 |
| C-O6 | 삭제·대기·재시도 결과도 결과 영역에 쓴다(GD-10, GD-10a 포함). `_announce`가 guard 앞에서 결과 영역을 먼저 쓴다(단일 helper) | `_announce` 1309~1313 |
| C-O7 | 수명 LT-B: 결과 영역은 "마지막으로 완료된 operation의 결과(없으면 빈 문자열)"다. success는 `done` 앞의 두 번째 alive guard 안에서 비운다. failure와 동기 거부는 결과를 교체한다 | `operation()` success 484~485 사이 |
| C-O8 | 범위 밖 경로(전원 알림 449·451~454, 즉시 안내 586~588·1615)는 바꾸지 않고 결과 영역도 건드리지 않는다 | 없음 |
| C-O9 | 장치 alert의 현재 수명(다음 start까지 tick마다 다시 쓰임)은 바꾸지 않는다. 시험은 완료 직후와 다음 `_tick()` 뒤를 모두 관측한다 | 없음 |

- **불변:** 녹음·저장 경로(`app/`, `storage/`), `ui/tasks.py`(GD-09), `content.py`, `ai_bridge.py`, X1의 `_tick`, GS-P01b의 선택 읽기는 바꾸지 않는다.
- **삭제 worker:** `self.library.delete_session(session_id)` 호출 형태와 `_retry_one` 서명은 유지한다(기존 시험의 monkeypatch 대상).

## 2. 작성자 결정(원 문서 미정 U1~U22, `research/rows.md` §6)

| U | 결정 |
|---|---|
| U1 위젯 이름 | `self.operation_status`, 초기값 `""`, `setWordWrap(True)`, 접근성 이름 `작업 결과`. warning의 이름 `경고 및 처리 결과`는 바꾸지 않는다. 뜻이 겹치는 문제는 관찰로 넘긴다 |
| U2·U3 판 잔여 | r4 §5와 C-O6의 "판정 대기" 문장은 decisions-r3(GD-08a·09a·10a 확정)으로 대체됐다 |
| U4 LT-B 위치 | success에서 bookkeeping 뒤, `done(result)` 앞에 `if a11y.alive(self): self.operation_status.setText("")`를 둔다 |
| U5 α-M "형 정확" | `type(error) is ValidationError`(또는 `StateConflict`)이고 `error.args == (code,)`일 때만 매핑한다. 하위 클래스·교차형(예: `StateConflict("DELETION_HISTORY_UNAVAILABLE")`)·args 2개는 일반 규칙을 탄다 |
| U6·U7 A2·STARTED×A2 | A2는 실제 DesktopRecorder health callback으로 만든다. fixture source의 `on_health`에 `{"event": "warning", "code": "GSP01_X"}`를 넣고 다음 tick이 alert를 다시 쓰게 한다. STARTED×A2는 그 녹음을 정지한 뒤 새 녹음을 시작해 만든다(`start()`가 `_health`를 비운다) |
| U8 A3 | `_alert`로 alert를 세운 뒤 범위 밖 즉시 안내(586~588)가 warning을 다른 문구로 바꾼 상태다. `_alert_text`는 남아 있지만 표시 중은 아니다 |
| U9 K3 | 녹음 정지(`stop_recording`)의 operation 실패다. indicator는 BASE 규칙(`_show_capture_status`)을 그대로 단언한다 |
| U10 K2 F2 | 정의대로 `RecordingError("CAPTURE_ACK_PENDING")`이다. 구성할 수 없으면 시험 작성 때 근거와 함께 `MODEL_DOWNLOAD_ACK_PENDING` 선례로 바꾸고 이 표에 기록한다 |
| U11 canary | 예외 메시지에 `GSP01C-CANARY-7f3a`를 넣는다. 검사 위젯은 warning, operation_status, deletion_status, details, recovery_status, indicator다 |
| U12 LT 범위 | LT-08은 C-O8 네 경로 중 전원 복귀 알림과 즉시 안내 둘을 덮는다. 나머지 둘(절전 알림 449, 닫기 대기 1615)은 같은 "결과 영역을 건드리지 않음" 성질이고 정적으로 확인한다(§6) |
| U13·U14 PENDING-NOROW·RT-FAIL | G05 시험의 Blocker(세션 폴더 잠금)·journal fixture를 재사용해 시험 작성 때 정한다. 행 기대는 §5 그대로다 |
| U16 STARTED 판별 | 선택 변이 **MG11a**(STARTED를 `_announce`로 보냄)를 더한다. STARTED×A1·A2 행이 검출한다. 필수 여부는 root가 정한다 |
| U17 MO-12·MLT-1 | 판정 대기라 선택으로 실행한다 |
| U18 행 번호 | 계약 H·Q 행은 `research/code-map.md` §1 대응표로만 옮긴다 |
| U20 K1 재조회 뒤 deletion_status | 문구 리터럴은 단언하지 않는다. 화면의 대기 목록 행 수·재시도 버튼 활성·세션 목록 id 집합이 시험이 직접 부른 `library.pending_deletions()`·`list_sessions()`와 일치하는지 단언한다 |
| U22 실제 timer | 대표 1행만 실제 250 ms timer로 둔다(O1의 A2 대표). 나머지는 `timer.stop()` 뒤 `_tick()`을 직접 호출한다 |

## 3. 인자와 분모

- **가족:** O1 공통 실패 표시 35, LT 결과 영역 수명 8, G05 삭제·재시도 결과 12(기본 8 + 재시도 4, GD-10a), S1 작업 결과 경로 15(14 + STARTED×A2 1). **합계 70**이다(`r4/work/case-ids-r4.json`의 `ids.c`와 같다). GD-10a의 "+4행"은 이 70에 이미 들어 있다(`r2/cases.md:143`, `case_ids_r4.py:110`).
- **O1 차원(r1 §3.5):**
  - A 완료 시 alert: A0 없음 / A1 표시 중·일회성 / A2 표시 중·tick 재주장 / A3 stale
  - F 실패 class: F1 임의 예외 + canary / F2 SAFE code / F3 `ValidationError("DELETION_HISTORY_UNAVAILABLE")` / F4 `StateConflict("DELETE_HISTORY_CONFLICT")`
  - K 작업 class: K1 삭제 / K2 종료 / K3 캡처 제어 / K4 직접 operation
- **축소 근거:** 표시 규칙은 K와 독립이므로 K4가 A×F 전체를 덮는다. K별로는 고유 효과만 본다. K1은 재조회와 code, K3은 요청 해제와 indicator, K2는 tick과 재조회 억제다.
- **영수증 전제(RV-02, 계약 §2.1):**
  - c는 행마다 새 Library와 새 창을 쓰고, 동작 전에 `deletion_history_status() == {"status": "READY", "code": ""}`를 단언한다. 창은 공유하지 않는다.
  - 예외 행은 LT-07·LT-08이다. 절전 사건 전에는 READY를 단언한다.
  - 주입(F3)은 예외 행이 아니다. 주입 지점이 1회 이상 호출됐는지 보조 단언한다.

## 4. 공통 oracle

- **문구:** 손 리터럴(`research/rows.md` §2, BASE main.py와 문자 단위 대조). 실패 문구는 `작업 실패: {code} · 보존된 원본과 복구 정보를 확인하세요.`다.
- **관측 시점:** 완료 직후(이벤트 루프 전)와 다음 `_tick()` 뒤를 모두 본다(C-O9).
- **warning:** A1·A2이면 warning == alert(I2), A0·A3이면 warning == 결과 문구다. STARTED는 A와 무관하게 warning == 결과 문구다(I2 명시 예외).
- **slot 밖 예외:** `sys.excepthook` 수집 0이다.
- **canary 노출 0:** §2 U11의 위젯 목록에서 확인한다.
- **저장 진실:** 시험이 직접 부른 `library.pending_deletions()`·`list_sessions()`로 본다(C-O3, U20).
- **settle:** GS-P01b 시험의 `idle()`(선택 읽기 task·요청 포함)과 inventory·pending 대기를 쓴다.
