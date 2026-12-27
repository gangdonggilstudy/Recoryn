# UI-STATUS-WORDING 경우의 수(봉인, 기준 사슬 머리 `93ea258b`)

- **입력:**
  - 설계 v3 `build/ui-status-wording/design-v3.md` `f4e701f2` + v4 `design-v4.md` `9549cf7e`
  - 판정 `decisions-r1.json`~`decisions-r4.json`, 재확인 `review-root-r4`(판정 r4 입력 `e856605e`)
  - 배정 r338
- **봉인 때 반영(판정 r4):**
  - R4A-01: 건너뛴 (5)의 W5 후보를 넘긴다.
  - R4A-02: R2A-02 첫 행은 합성 길이 기본이다.
- **§7 결정(권고안 수락):** 재시도형 code 둘, pause 실패 → stop 해결, code는 끝 괄호, 접근성 알림 없음, 닫기 해소 문구, S1-1 예 2, GS-P01c 범위 이 단위
- **기준:** `ui/main.py`·`app/status.py`는 `c71281ec`과 같다(사슬 머리까지 변경 0). `app/desktop.py`는 PAUSE-ACK `9f751236` 뒤다.

## 1. 계약(제품)

### 1.1 꼬리표와 쓰기 번호

- **W0:**
  - warning 쓰기는 `_set_warning(text, kind, action=None, code=None)`로만 한다. `seq += 1`, 꼬리표 `(kind, action, code, text, seq)`
  - `_announce(text, kind, action=None, code=None)`는 결과 칸을 쓰고, alert가 보이면(`:1554-1555`의 기존 문자열 검사) warning·`seq`를 바꾸지 않는다(O-2).
  - 초기 안내는 `seq = 0` 꼬리표 `("initial", None, None, 초기 글, 0)`다.
- **20자리 kind·action:**

| 자리(`93ea258b`) | kind | action |
|---|---|---|
| 생성 `:394-396` | initial | — |
| `_power_event` 절전 `:566` | notice | suspend |
| `_power_event` 복귀 `:568-571` | notice | resume-guidance |
| `operation` 실패 `:619` | failure | 그 작업의 action |
| 장치 목록 `:694` | result | library |
| 시작 안내 `:706-708` | notice | start-hint |
| STARTED `:727` | started | start |
| 일시정지 미상 `:743` | refusal | pause |
| `_show_refusal` `:1167`, 복구 `:1253`, 확정 `:1319`, 내보내기 `:1345` | refusal / result / result / result | library |
| 삭제 실패 `:1382` | failure | library |
| 삭제 완료 `:1398`, 대기 `:1410`, `NOT_FOUND` `:1416`, 대기 표시 `:1585`, 대기 완료 `:1658` | result / result / refusal / notice / result | library |
| `_alert` `:1890-1892` | alert | — |
| 닫기 거절 `:1900` | notice | close |

- **`operation(action_fn, done=None, *, action="library")`:** 시작 때 `start = 꼬리표`
  - 호출자 action: 시작 `start`, `pause_resume`은 `pause`·`resume`, 정지 `stop`, `_drain_power` `suspend`, 그 밖 `library`

### 1.2 성공 콜백 순서와 규칙

1. 결과 칸 `""`(C-O7)
2. **W3·W4a**(아래, `start` 기준)
3. `done(result)`
4. 컨트롤 갱신·`_drain_power`
5. **바쁘지 않으면 W4b·W5.** 바쁘면(drain이 SUSPEND 작업을 염) 이번 W5 후보를 넘긴다(R4A-01).

| 규칙 | 조건 | 결과 |
|---|---|---|
| **W2** | W3·W4a는 `꼬리표.seq == start.seq`일 때만(시작 뒤 쓰기 0) | — |
| **W3 해결** | `start.kind == "failure"` ∧ `start.code ∈ {WRITER_ACK_PENDING, CAPTURE_ACK_PENDING}` ∧ 같은 동작 ∧ W2 ∧ 성공 뒤 `recorder.capture_progress().ack_pending is False`(읽기 예외면 거짓) | 같은 동작: (`pause`·`suspend`) ↔ (`pause`·`suspend`) → PAUSE_RESOLVED, `stop` ↔ `stop` → STOP_RESOLVED, (`pause`·`suspend`) → `stop` → PAUSE_STOP_RESOLVED. kind `result`, action 이번 것 |
| **W4a 절전 알림** | `start` = `(notice, suspend)` ∧ W2 ∧ 이번 action `suspend` | `""`(성공 값 True·False 모두). kind `cleared` |
| **W4a 일시정지 미상** | `start` = `(refusal, pause)` ∧ W2 ∧ 이번 action `pause` | `""` |
| **W4b 닫기(R3A-02 a)** | (5)에서 지금 꼬리표 = `(notice, close)` | CLOSE_RESOLVED, kind `notice`, action `close-resolved` |
| **W5 복귀 안내** | (5)에서 지금 꼬리표 = `(notice, resume-guidance)` ∧ 이번 action ∈ {`resume`, `stop`, `start`} | `""` |
| **W5 넘김(R4A-01)** | (5)를 건너뛸 때 이번 action ∈ {`resume`, `stop`, `start`}이면 그것을 넘긴다. 다음 (5)에서 한 번 쓰고 지운다 | 넘긴 것이 `stop`·`start`이거나, 그 drain 작업(`suspend`)의 결과가 False면 W5 조건의 "이번 action"을 만족한 것으로 본다 |
| **W6** | 실패는 늘 교체(alert 양보만 예외), 결과 칸 규칙(C-O7) 그대로 | — |

### 1.3 문구(`app/status.py` 상수)

| 이름 | 글 |
|---|---|
| ack 상태 줄(`capture_status`) | `종료 확인 대기 · 다시 시도해 확인 필요` |
| `_failure_text("WRITER_ACK_PENDING")` | `종료 확인이 늦어지고 있습니다 · 잠시 뒤 다시 시도하세요. (WRITER_ACK_PENDING)` |
| `_failure_text("CAPTURE_ACK_PENDING")` | `장치 종료를 확인하지 못했습니다 · 잠시 뒤 다시 시도하세요. (CAPTURE_ACK_PENDING)` |
| `_failure_text(그 밖 c)` | `작업 실패: {c} · 보존된 원본과 복구 정보를 확인하세요.` |
| PAUSE_RESOLVED | `앞의 일시정지는 다시 시도해 완료됐습니다.` |
| STOP_RESOLVED | `앞의 정지는 다시 시도해 종료 확인을 마쳤습니다.` |
| PAUSE_STOP_RESOLVED | `앞의 종료 확인은 정지로 마쳤습니다.` |
| CLOSE_RESOLVED | `작업 확인이 끝났습니다 · 이제 닫을 수 있습니다.` |

- `:619`(작업 실패)와 `:1382`(삭제 실패)는 둘 다 `_failure_text`다.

## 2. 입력 분할과 분모

| 축 | 값 | 수 |
|---|---|---|
| A 시작 꼬리표 | initial / alert / failure(pause, 재시도형) / failure(stop, 재시도형) / failure(재시도형 아님) / failure(library, 성공 안) / result / refusal(pause 미상) / refusal(library) / notice 절전 / notice 복귀 / notice 닫기 / notice 시작 안내 / started | 14 |
| B 다음 사건 | pause 성공 / SUSPEND 성공 / stop 성공 / resume 성공 / start 성공 / 같은 동작 실패 / library 성공 / library 성공 안 실패 / 절전·복귀 도착 / 닫기 shutdown 실패 | 10 |
| C alert 출처 살아 있음 | 예 / 아니오 | 2 |
| D 작업 중 쓰기 | 없음 / 닫기 거절 / alert / 같은 글의 새 절전 알림 | 4 |
| E 성공 뒤 사실 | `ack_pending` False / True / 읽기 예외 | 3 |
| 분모 | 3,360 | |

- **불가능 칸:** A = alert는 C = 예일 때만이다. D = 닫기 거절은 B가 작업일 때만이다. E는 W3 후보 칸(A = 재시도형 failure × B = 같은 동작 성공)에서만 갈린다.

## 3. 행

### 3.1 새 모듈 `tests/ui/test_ui_status_wording_ui.py`(33행)

- **rig:**
  - 실제 `MainWindow(Library)`, timer 정지
  - 작업은 `window.operation(fn, done, action=…)`로 직접 연다(제품 API, W 규칙은 `operation` 안)
  - 사실은 `recorder.capture_progress`를 `replace(real(), ack_pending=값)`으로 감싸 고정한다.
  - 붙잡기는 Event다.
  - R3A01·W1·TAG는 실제 `delete_selected`(확인 대화 Yes 대역)를 쓴다.

| ID | 입력 | 기대(손 literal, settle 뒤 첫 관측과 다음 `_tick()` 뒤) |
|---|---|---|
| SW-W3-01 | `pause` 실패(WRITER) → `pause` 성공, 사실 False | 결과 `""`, warning PAUSE_RESOLVED |
| SW-W3-02 | `pause` 실패(WRITER) → `suspend` 성공, 사실 False | PAUSE_RESOLVED |
| SW-W3-03 | `stop` 실패(WRITER) → `stop` 성공, 사실 False | STOP_RESOLVED |
| SW-W3-04 | `pause` 실패(WRITER) → `stop` 성공, 사실 False | PAUSE_STOP_RESOLVED |
| SW-W3-05 | `stop` 실패(WRITER) → `resume` 성공 | warning = WRITER 실패 글 그대로 |
| SW-W3-06 | `stop` 실패(`DEVICE_STOP_FAILED`) → `stop` 성공 | 그 실패 글 그대로 |
| SW-W3-07 | `library` 실패(WRITER) → `library` 성공 | 그대로 |
| SW-W3-08 | `pause` 실패(CAPTURE) → `pause` 성공, 사실 False | PAUSE_RESOLVED |
| SW-F-01(R4A-02 합성 길) | `pause` 실패(WRITER) → `suspend`가 False를 돌려줌, 실제 `ack_pending` True(사실 감쌈 없음, 실제 recorder는 녹음 없음 → 대역 `ack_pending=True`) | 실패 글 그대로 |
| SW-F-03 | `pause` 실패(WRITER) → `pause` 성공, `capture_progress` 예외 | 실패 글 그대로 |
| SW-W1-01 | `delete_selected`, `library.delete_session`이 `StateConflict("DELETE_HISTORY_CONFLICT")` | 결과·warning = 일반 실패 글(그 code) |
| SW-TAG-01 | SW-W1-01 뒤 | `window._warning_tag[:3] == ("failure", "library", "DELETE_HISTORY_CONFLICT")`(UW-12 구조 고정) |
| SW-W2-01 | `pause` 실패(WRITER) → `pause` 작업 붙잡음 → `_alert(…)` → 놓아 성공, 사실 False | 결과 `""`, warning = alert |
| SW-W4-01 | `_power_event("suspend")`, 가짜 `power.suspend` True | 절전 알림 → `""` |
| SW-W4-02 | 같고 False | `""` |
| SW-W4-03 | `pause_resume`의 미상 경로(`library.get_session` ValueError, 모드 미상) → `pause` 성공 | `_PAUSE_UNKNOWN` → `""` |
| SW-W4-04(R2A-01 ①) | `library` 작업 붙잡음 → `close()` 거절 → 성공 | CLOSE_RESOLVED |
| SW-W4-05(②) | 붙잡음 → 거절 → `_alert` → 성공 | alert |
| SW-W4-06(③) | 가짜 `power.suspend` 둘(각 Event) → 첫 작업 중 `_power_event("suspend")` → 첫 성공 | 둘째 작업이 붙잡힌 동안 warning = 절전 알림(지워지지 않음) → 놓으면 `""` |
| SW-W4-07(④) | 붙잡음 → 거절 → 실패(WRITER, library) | 실패 글 |
| SW-W4-08(R3A-02 a) | 붙잡은 `library` 작업 중 `_power_event("suspend")` → `close()` 거절 → 성공 → drain의 `suspend` 붙잡음 | 붙잡힌 동안 warning = 거절(해소 아님) → 놓으면 CLOSE_RESOLVED |
| SW-W5-01 | `_power_event("resume")` → `pause` 성공 | 복귀 안내 그대로 |
| SW-W5-02 | 복귀 안내 → `resume` 성공 | `""` |
| SW-W5-03 | 복귀 안내 → `stop` 성공 | `""` |
| SW-W5-04(R4A-01) | `stop` 작업 붙잡음 → `_power_event("suspend")` → `_power_event("resume")` → 놓아 성공 → drain `suspend`(가짜 False) | 최종 `""`(넘긴 `stop`으로 W5) |
| SW-L-01(S1-1) | `_alert("…유실…")` 보이는 채 `pause` 실패(WRITER) | 결과 = WRITER 글, warning = alert. 두 칸에 "버리지 않았" 0 |
| SW-L-02 | alert 전 실패 → 그 뒤 `_alert` | warning 실패 글 → alert. "버리지 않았" 0 |
| SW-T-01 | `library` 실패(WRITER) | WRITER 글 |
| SW-T-02 | `library` 실패(CAPTURE) | CAPTURE 글 |
| SW-T-03 | `library` 실패(`DEVICE_STOP_FAILED`) | 일반 글 |
| SW-R3A01 | 녹음 중 세션 `delete_selected`, `recorder.close()`가 `RecordingError("WRITER_ACK_PENDING")` | 결과·warning = WRITER 글, 꼬리표 `(failure, library, WRITER_ACK_PENDING)` |
| SW-K-01(R2A-05) | `stop` 실패(WRITER) → `stop` 성공(결과 `finalized` False 모양), 사실 False | STOP_RESOLVED, 글에 "완료"·"확정" 0 |
| SW-S-01 | `capture_status(CaptureProgress(ack_pending=True))` | ack 상태 줄 |

### 3.2 다시 고정하는 기존 행

| 파일(`93ea258b`) | 행 | 새 기대 |
|---|---|---|
| `tests/ui/test_pause_retry_ui.py` | 문구 `:29` PENDING_TEXT, `:31` FAILED | 새 상태 줄, WRITER 글 |
| | DPA-U2 | warning `""`(W4a) |
| | DPA-U3S | warning PAUSE_RESOLVED(W3, `start` = pause 실패) |
| | DPA-U3F | (상태 줄, WRITER 글, WRITER 글) |
| | DPA-U6P | 그대로(복귀 안내, W5 대상 아님) |
| | DPA-U6G | warning PAUSE_RESOLVED |
| | DPA-U7S | warning CLOSE_RESOLVED(W4b) |
| | DPA-U7F | (상태 줄, WRITER 글, WRITER 글) |
| `tests/ui/test_gsp01c_warning_slot_ui.py` | `:104` ACK_STATUS, `:127-128` `fail_text`(code별 손 literal) | F2·K3·K2·LT-07 행이 새 글. 규칙 효과 0(시작 꼬리표가 library 실패라 W3 아님) |
| `tests/ui/test_gsp01b_safe_reads_ui.py` | `:78` ACK_PENDING | 새 상태 줄 |
| `tests/ui/test_capture_start_ui.py` | `:353`·`:472` | 새 상태 줄 |

### 3.3 문서

- `docs/testing/gs-p01c-warning-slot-cases.md`:
  - C-O1(code별 문구), C-O4b(`:18`, 삭제 실패도 `_failure_text`), C-O5(STARTED는 W3 뒤 `done`에서 이김), C-O8(절전 알림·닫기 거절의 해소), C-O10 추가(W 규칙)
  - K3 리터럴 `:148-150`
- `docs/testing/gs-p01b-safe-reads-cases.md` U4 `:49`
- `docs/testing/desktop-pause-ack-cases.md` §3.4 표(U2·U3S·U3F·U6G·U7S·U7F)

## 4. oracle

- 세 칸(indicator는 해당 행만, 결과 칸, warning)을 settle 뒤 첫 관측과 다음 `_tick()` 뒤 둘 다 손 literal로 비교한다(GS-P01c C-O9).
- SW-TAG-01·SW-R3A01만 꼬리표를 white-box로 읽는다.
- 문구 literal은 시험 안에 손으로 적는다. 제품 상수 import는 0이다.

## 5. 변이(정확히 한 번 편집, 지정 행만, LF)

| ID | 변이 | 죽일 행 |
|---|---|---|
| UW-1 | W3의 동작·code 조건 무시 | SW-W3-05, SW-W3-07 |
| UW-2 | W2 무시(alert도 대체) | SW-W2-01 |
| UW-3 | W5가 `pause`에도 | SW-W5-01 |
| UW-4 | W4b 없음 | SW-W4-04, DPA-U7S |
| UW-5 | 해결 문구 대신 `""` | SW-W3-01 |
| UW-6 | 상태 줄 되돌림 | SW-S-01, DPA-U3F |
| UW-7 | 재시도형 아닌 code에도 새 글 | SW-T-03 |
| UW-8 | 결과 칸까지 해결 문구 | SW-W3-01 |
| UW-9 | 다른 동작 성공으로 해결 | SW-W3-05 |
| UW-10 | 재시도형 아닌 code 해결 | SW-W3-06 |
| UW-11 | W3를 `done` 뒤에 | **동치**(설계 v3 §2.3: W3 대상 동작의 `done`은 warning을 동기로 쓰지 않음) |
| UW-12 | `:1382`를 `result`로 태깅 | SW-TAG-01(행동 동치, 구조 고정) |
| UW-13 | 실패 글에 "버리지 않았습니다" | SW-L-01, SW-L-02 |
| UW-14 | W4b를 `start` 꼬리표로 | SW-W4-04 |
| UW-15 | W2를 문자열 비교로 | SW-W4-06 |
| UW-16 | 사실 gate 없음 | SW-F-01 |
| UW-17 | stop 해결 문구를 "완료됐습니다"로 | SW-K-01 |
| UW-18 | `:1382`가 따로 조립 | SW-R3A01 |
| UW-19 | W4b·W5를 (2)에서 | SW-W4-08 |
| UW-20 | W5 넘김 없음 | SW-W5-04 |

## 6. v3·v4 행 대응

- v3 46 + v4 2 + R4A-01 1 = 49 → 새 33 + 다시 고정 PAUSE-ACK 7 + 기존 행 문구 고침(S2-1 상태 줄 네 경로, 문구·K2)
- **빠진 것:**
  - 접근성 2행: 결정 5 "없음"이라 행 0이다.
  - "시작 실패 → STARTED": 기존 `test_s1_started_writes_both_slots_directly`가 덮는다(W3 대상 아님).

## 7. 실행 계획(L34)

- **지금:** 새 모듈, 다시 고정한 네 모듈을 짧은 단일 모듈로 하나씩 돌린다. 시작마다 commit ≥ 3 GB, ruff·mypy
- **HEAVY 차례:** UI 전체 묶음 LF·CRLF, 변이 UW-1~UW-20(UW-11 제외)

## 8. 봉인 추록 r2(판정 r5, 코드 검토 `review-root-impl-r1` `12c6f433`)

- 위 §1~§7의 bytes는 봉인 `bfc098c4` 그대로다. 이 절은 코드보다 먼저 덧붙인다.
- oracle(§4)과 분모(§2)는 바뀌지 않는다.

### 8.1 계약 보충(R5-01)

- **실패 콜백은 넘긴 W5 후보를 지운다:** `operation` 실패 콜백에서 `self._w5_carry = None`이다.
  - 정지 성공 → (5) 건너뜀(넘김 `stop`) → drain한 SUSPEND가 실패하면, 그 넘김이 다음 성공 작업의 (5)에서 관계없이 쓰이지 않게 한다.
- **넘김 = `resume`일 때(§1.2 W5 넘김의 두 가지):**
  - drain한 SUSPEND의 결과가 False면(일시정지하지 않음) 복귀 안내를 지운다.
  - 결과가 True면(절전으로 다시 일시정지) 안내를 남긴다.

### 8.2 §3.1 rig·행 구성 설명 맞춤(R5-02, 기대는 그대로)

| 행 | 봉인 §3.1 설명 | 실제 구성(이 추록이 정본) |
|---|---|---|
| rig 전반 | "사실은 `recorder.capture_progress`를 `replace(real(), ack_pending=값)`으로 감싸 고정" | 사실은 **실제 recorder**에서 온다. 녹음이 없으면 `capture_progress()`는 기본값이라 `ack_pending` False다. 감싸기는 SW-F-03의 예외 주입뿐이고, 그것도 `_ack_settled`에서 부를 때만 예외를 낸다 |
| SW-F-01 | "실제 `ack_pending` True(사실 감쌈 없음, 실제 recorder는 녹음 없음 → 대역 `ack_pending=True`)" | **PAUSE-ACK 녹음 rig**(`tests/ui/test_pause_retry_ui.py`의 `rig`, `give_up=True`)에서 사용자 pause를 붙잡고 절전 사건을 보낸 뒤 놓는다. pause가 실제로 실패해 `ack_pending`이 실제로 True이고, drain한 SUSPEND는 가짜 `power.suspend`가 False를 돌려준다(R4A-02 합성 길). indicator(상태 줄)도 단언한다 |
| SW-W4-03 | "`library.get_session` ValueError" | 실제 `library.get_session("uisw-unknown")`의 **KeyError**다(둘 다 `_SAFE_READ_ERRORS`). 녹음 id는 `DesktopRecorder.session_id` property 대역으로 그 행 안에서만 준다 |
| SW-R3A01 | "`recorder.close()`가 `RecordingError("WRITER_ACK_PENDING")`" | **`controller.close` 대역**: 첫 호출만 `RecordingError("WRITER_ACK_PENDING")`, 다음 호출(창 닫기)은 실제 `close`다. 녹음은 PAUSE-ACK 녹음 rig이고, 선택 세션·확인 대화는 대역이다 |
| SW-W1-01·SW-TAG-01 | "실제 `delete_selected`(확인 대화 Yes 대역)" | 같다. `selected_session`·`QMessageBox.question`·`library.delete_session`(`StateConflict` 대역)이 대역이다 |

### 8.3 새 행(R5-01)

| ID | 입력 | 기대 |
|---|---|---|
| SW-W5-05 | `resume` 작업 붙잡음 → `_power_event("suspend")` → `_power_event("resume")` → 놓아 성공 → drain `suspend`(가짜 False) | 최종 `""`(넘긴 `resume` + 결과 False) |
| SW-W5-06 | 같고 drain `suspend`가 True | 최종 복귀 안내 그대로 |
| SW-W5-07 | `stop` 붙잡음 → 절전·복귀 사건 → 놓아 성공 → drain `suspend` 1이 `RecordingError("WRITER_ACK_PENDING")`(실패) → `_power_event("suspend")` → drain `suspend` 2 붙잡음 → `_power_event("resume")` → 놓음(True) | 최종 결과 칸 `""`, warning 복귀 안내(앞 실패가 넘김을 지웠으므로 W5 없음) |

- 합계: 새 모듈 33 → **36행**

### 8.4 변이(추가)

| ID | 변이 | 죽일 행 |
|---|---|---|
| UW-21 | 넘김 조건의 `result is False`를 `result is not False`로 | SW-W5-05, SW-W5-06 |
| UW-22 | 실패 콜백의 `_w5_carry = None` 없음 | SW-W5-07 |

- 합계: 19 → **21**(판정 r5의 "19 + 1"에 실패 콜백 지움의 변이 하나를 더함)

- **UI-STALE-WARNING(2026-12-27, `docs/testing/ui-stale-warning-cases.md`):** SW-W3-06의 `DEVICE_STOP_FAILED` 실패는 `Win.fail`이 작업 안에서 직접 던지는 합성 경로다. 제품 제어 경로에서는 장치 정지 실패가 `CAPTURE_ACK_PENDING`(R)으로 감싸진다(`app/desktop.py` `_close_sources`, UI-STALE-WARNING r2 §1).
