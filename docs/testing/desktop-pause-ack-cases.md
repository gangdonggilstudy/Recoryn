# DEF-DESKTOP-PAUSE-ACK 경우의 수(봉인)

- **단위:** 사용자가 누른 일시정지(`DesktopRecorder.pause(reason="PAUSE")`)에 정지와 같은 진전 기반 `WRITER_ACK_PENDING` 재시도를 준다.
- **설계:** rcy-claude-p8 제안 r4(`build/def-desktop-pause-ack/proposal-r4.md` `590dacfb9c468df9`)
- **판정:** r1~r5(r5: 설계 수락, 구현은 비작성자 pA, 경우의 수를 코드보다 먼저 봉인)
- **구현:** rcy-claude-pa
- **기준:** main 사슬 `0014f646`(GC-P03) + DEF-DESKTOP-RETRY-SPIN r2 후보(`desktop.py` `03f946a8`, `tests/integration/test_desktop_stop_retry.py` `c9095f56`). RETRY-SPIN 공개 commit이 생기면 그 위로 맞춘다.
- **봉인:** 이 문서는 제품·시험 코드를 고치기 전에 봉인했다(`build/def-desktop-pause-ack/impl/case-space-seal.txt`). 봉인 뒤 바꾸는 것은 추록으로만 한다.

## 1. 계약(설계 r4 §2 요약)

- **`pause(reason)`:**
  - recording이 없으면 `StateConflict("NO_RECORDING")`다.
  - `_close_sources()`는 재시도 밖이다. `CAPTURE_ACK_PENDING`이면 곧바로 끝난다.
  - `reason == "PAUSE"`면 `_retry_writer_ack(lambda: recording.pause(reason="PAUSE"), window=PAUSE_RETRY_WINDOW, cap=PAUSE_RETRY_CAP)`, 아니면(SUSPEND) `recording.pause(reason=reason)` 한 번이다.
  - 성공 뒤 `_persist_backend_health()`를 한 번 한다(재시도 밖).
  - 실패면 `ack_pending = True`로 두고 다시 던진다.
  - 성공이면 `control_mode = "PAUSED"`, `ack_pending = False`다.
  - `note_stop_retry`는 부르지 않는다.
- **공용 helper `_retry_writer_ack(call, *, window, cap)`:** stop 고리를 그대로 옮긴 것이다.
  - 다시 하는 오류는 args가 정확히 `("WRITER_ACK_PENDING",)`인 `RecordingError`뿐이다. 다른 오류는 몇 번째 시도든 곧바로 다시 던진다.
  - 진전은 `storage_backlog.registered`의 증가다.
  - 포기 조건은 셋이다: 취소, `now − last_progress ≥ window`, `now − started ≥ cap`.
  - 시도 간격: 시도가 `STOP_RETRY_MIN_INTERVAL`(0.5 s)보다 짧으면 남은 시간만 취소 Event에서 기다린다. 취소가 깨우면 포기한다.
  - 시계는 `_stop_clock`이다.
  - 창·상한·간격은 호출 때 모듈 전역에서 읽는다.
- **`stop()`:** 같은 helper(`window=STOP_RETRY_WINDOW, cap=STOP_RETRY_CAP`)를 쓰고, `note_stop_retry(started + STOP_RETRY_CAP)`·`note_stop_retry(None)`은 stop 쪽에 남는다. 동작은 바뀌지 않는다.
- **상수:** `PAUSE_RETRY_WINDOW = 65.0`, `PAUSE_RETRY_CAP = 120.0`(stop과 같은 값, 따로 patch). 간격 `STOP_RETRY_MIN_INTERVAL`은 공용이다.
- **단발로 남는 것:**
  - `_open_sources()` except의 정리 `self.recording.pause()`(start·resume 둘 다)
  - `pause(reason="SUSPEND")`
- **바꾸지 않는 파일:** `recording.py`, `status.py`, `power.py`, `ui/main.py`

## 2. 축

| 축 | 값 |
|---|---|
| X1 호출 경로 | 사용자 PAUSE(재시도) / SUSPEND(단발) / `_open_sources` 정리(start·resume, 단발) |
| X2 첫 시도 | 성공 / ACK / 다른 `RecordingError` / 다른 예외 |
| X3 진전 | 없음 / 시도마다 |
| X4 끝 | 창 안 성공 / 창 포기 / 상한 포기 |
| X5 취소 | 없음 / 대기 중 / 시도 경계 |
| X6 시도 길이 | 0.5 s 미만(0, 0.25) / 이상(5) |
| X7 제어 lane | L1~L3, L6, L7(UI 행) |
| X8 이후 시도 | 둘째 시도 `STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED` / `PAUSE_REQUIRES_RECORDING` / `OSError` |
| X9 상수 분리(보강) | pause 창·상한은 pause 상수만, stop 상수는 stop만 |

## 3. 행

### 3.1 V(가상 시간, 실제 `DesktopRecorder.pause()`, 가짜 recording·library)

- **이음새:**
  - `desktop._stop_clock` = 가상 시계
  - `recorder._stop_cancel` = 가상 Event(stop V행과 같은 FakeEvent)
  - 가짜 recording의 `pause(reason)`가 시도 대본을 따른다. 시도 길이만큼 시계를 민다.
- **대본 기호:** `(길이, 종류)`. 종류는 `ack` = `WRITER_ACK_PENDING`, `ok`, `err` = `STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED`, `prr` = `PAUSE_REQUIRES_RECORDING`, `os` = `OSError`, `cancel` = 시도 안에서 취소 후 ack.
- **기본 상수:** PAUSE 창 65, PAUSE 상한 120, 간격 0.5. STOP 상수는 기본값 그대로다.
- **모든 V행 공통 단언:**
  - `note_stop_retry` 호출 0
  - `sources_released` 1
  - 모든 시도의 reason이 `"PAUSE"`
  - 성공이면 `capture_health`·`record_capture_health` 각 1, 실패면 0

| ID | 대본·조건 | 시도 시작 | 대기(timeout) | 끝 시각 | 결과 | 끝 상태 |
|---|---|---|---|---|---|---|
| DPA-V01 | (0,ok) | (0) | () | 0.0 | 성공 | PAUSED, ack False |
| DPA-V02 | (0,ack),(0,ack),(0,ok) | (0, 0.5, 1.0) | (0.5, 0.5) | 1.0 | 성공 | PAUSED, ack False |
| DPA-V03 | ack(0) × 133, 진전 없음 | 0, 0.5, …, 65.0(131개) | 0.5 × 130 | 65.0 | `WRITER_ACK_PENDING` | STOPPING, ack True |
| DPA-V04 | ack(0) × 243, 시도마다 진전 1 | 0, 0.5, …, 120.0(241개) | 0.5 × 240 | 120.0 | `WRITER_ACK_PENDING` | STOPPING, ack True |
| DPA-V05 | (0,err) | (0) | () | 0.0 | `STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED` | STOPPING, ack True |
| DPA-V06 | (0,os) | (0) | () | 0.0 | `OSError` | STOPPING, ack True |
| DPA-V07 | (0,ack),(0,err) | (0, 0.5) | (0.5) | 0.5 | `STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED` | STOPPING, ack True |
| DPA-V08 | (0,ack),(0,prr) | (0, 0.5) | (0.5) | 0.5 | `PAUSE_REQUIRES_RECORDING` | STOPPING, ack True |
| DPA-V09 | (0,ack),(0,os) | (0, 0.5) | (0.5) | 0.5 | `OSError` | STOPPING, ack True |
| DPA-V10 | ack(0) × 5, 셋째 대기에서 0.125 s 뒤 취소 | (0, 0.5, 1.0) | (0.5, 0.5, 0.5) | 1.125 | `WRITER_ACK_PENDING` | STOPPING, ack True |
| DPA-V11 | (0,ack),(0,ack),(0,cancel) | (0, 0.5, 1.0) | (0.5, 0.5) | 1.0 | `WRITER_ACK_PENDING` | STOPPING, ack True |
| DPA-V12 | (0.25,ack),(0.25,ack),(0.25,ok) | (0, 0.5, 1.0) | (0.25, 0.25) | 1.25 | 성공 | PAUSED |
| DPA-V13 | (5,ack),(5,ack),(5,ok) | (0, 5, 10) | () | 15.0 | 성공 | PAUSED |
| DPA-V14(보강, X9) | ack(0) × 5, PAUSE 창 1.0(STOP 창 65 그대로) | (0, 0.5, 1.0) | (0.5, 0.5) | 1.0 | `WRITER_ACK_PENDING` | STOPPING, ack True |
| DPA-V15(보강, X9) | (0,ack) × 3, (0,ok), STOP 창 1.0(PAUSE 창 65 그대로) | (0, 0.5, 1.0, 1.5) | (0.5, 0.5, 0.5) | 1.5 | 성공 | PAUSED |
| DPA-V16(보강, X9) | ack(0) × 7, 시도마다 진전, PAUSE 상한 2.0(STOP 상한 120 그대로) | (0, 0.5, 1.0, 1.5, 2.0) | (0.5, 0.5, 0.5, 0.5) | 2.0 | `WRITER_ACK_PENDING` | STOPPING, ack True |

### 3.2 V-단발(X1)

| ID | 경로·대본 | 기대 |
|---|---|---|
| DPA-S01 | `pause(reason="SUSPEND")`, 대본 (0,ack),(0,ok) | 시도 1(reason `"SUSPEND"`), 대기 0, `WRITER_ACK_PENDING`, ack True |
| DPA-S02 | `start()`에서 둘째 source 시작 실패 → 정리 pause, 대본 (ack, ok) | recording `pause` 호출 1, `CAPTURE_START_FAILED_ACK_PENDING`, ack True |
| DPA-S03 | `start()` → 사용자 `pause()` 성공 → `resume()`에서 source 시작 실패 → 정리 pause, 대본 (ok, ack, ok) | 호출 2(사용자 1 + 정리 1), `resume()`이 `CAPTURE_START_FAILED_ACK_PENDING`, ack True |

### 3.3 V-경계

| ID | 조건 | 기대 |
|---|---|---|
| DPA-B01 | source `stop`이 `CAPTURE_ACK_PENDING` | `pause()`가 `CAPTURE_ACK_PENDING`, recording `pause` 호출 0, ack True |
| DPA-B02 | DPA-V02 대본, library 호출 기록 | `capture_health` 1·`record_capture_health` 1, 둘 다 마지막 시도가 성공한 뒤 |

### 3.4 UI(실제 창 `MainWindow`, 실제 Library·RecordingService, 가짜 source)

- **사용자 pause 대본:**
  - 시도 1은 `entered`를 세우고 `release`를 기다린 뒤 `WRITER_ACK_PENDING`이다.
  - 성공 행은 시도 2가 실제 `pause`다.
  - 포기 행은 `PAUSE_RETRY_WINDOW = 0.0`이라 시도 1 뒤 바로 포기한다.
- **SUSPEND 대본:** 성공 행은 실제 `pause`, 실패 행은 `WRITER_ACK_PENDING`이다.
- **시험 쪽 순서:** `pause_resume()` → `_spin(entered)` → 행의 사건(절전 알림·복귀 알림·닫기) → `release.set()` → `_spin(not busy and not _pending_suspend)` → `_tick()` 세 번 → 단언
- **경고(`_alert_text`)는 없다.** 값은 설계 r4 §3.3 표다.

| ID | 사건 | indicator | 결과 칸 | warning | 상태·그 밖 |
|---|---|---|---|---|---|
| DPA-U1(L1) | 시도 1 대기 중 `stop_recording()` | 대기 중: "일시정지 요청 · 정지 중 · 종료 확인 대기". 끝: "Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다" | `""` | (단언 안 함) | 대기 중 시작·일시정지·정지 버튼 꺼짐, `DesktopRecorder.stop` 호출 0. 끝: PAUSED, 일시정지·정지 버튼 켜짐 |
| DPA-U2(L2) | 절전 알림 → 재시도 PAUSED | "Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다" | `""` | `""`(UI-STATUS-WORDING W4a: drain한 SUSPEND 작업이 알림을 푼다) | PAUSED, ack False, `resume_required` False, SUSPEND pause 0 |
| DPA-U3S(L3 성공) | 절전 알림 → 포기 → SUSPEND 성공 | "Ⅱ 절전 일시정지 · 재개는 사용자 동작이 필요합니다" | `""` | "앞의 일시정지는 다시 시도해 완료됐습니다."(UI-STATUS-WORDING W3) | PAUSED, ack False, `resume_required` True, SUSPEND pause 1 |
| DPA-U3F(L3 실패) | 절전 알림 → 포기 → SUSPEND 실패 | "종료 확인 대기 · 다시 시도해 확인 필요" | "종료 확인이 늦어지고 있습니다 · 잠시 뒤 다시 시도하세요. (WRITER_ACK_PENDING)" | 결과 칸과 같음 | RECORDING, ack True, `resume_required` True, SUSPEND pause 1 |
| DPA-U6P(L6-P) | 절전 알림 → 복귀 알림 → 재시도 PAUSED | "Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다" | `""` | "절전 복귀 · 자동 녹음 재개 없음. 종료 확인 후 재개를 직접 선택하세요. 중단 구간은 복원되지 않습니다." | PAUSED, `resume_required` False, SUSPEND pause 0 |
| DPA-U6G(L6-G 성공) | 절전 알림 → 복귀 알림 → 포기 → SUSPEND 성공 | "Ⅱ 절전 일시정지 · 재개는 사용자 동작이 필요합니다" | `""` | "앞의 일시정지는 다시 시도해 완료됐습니다."(UI-STATUS-WORDING W3) | PAUSED, ack False, `resume_required` True, SUSPEND pause 1 |
| DPA-U7S(L7-S) | `close()` → 거절 → 재시도 PAUSED | "Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다" | `""` | "작업 확인이 끝났습니다 · 이제 닫을 수 있습니다."(UI-STATUS-WORDING W4b) | PAUSED, 창 열림(`_closing` False). 다시 `close()`하면 `_closing` True |
| DPA-U7F(L7-F) | `close()` → 거절 → 포기 | "종료 확인 대기 · 다시 시도해 확인 필요" | "종료 확인이 늦어지고 있습니다 · 잠시 뒤 다시 시도하세요. (WRITER_ACK_PENDING)" | 결과 칸과 같음 | RECORDING, ack True, 창 열림 |

### 3.5 L(실제 Library·RecordingService·DesktopRecorder)

| ID | 조건 | 기대 |
|---|---|---|
| DPA-L1 | 두 트랙, 10 ms 블록 BLOCKS개씩 받은 뒤 `pause()`. 그 drain의 첫 `register_chunk`가 7 s 늦음(recording `pause`의 join 5 s보다 김) | `pause()`가 예외 없이 돌아온다. recording `pause` 시도 정확히 2(첫째 5 s join 뒤 ACK, 둘째 성공). 세션 PAUSED, ack False. 저장 bytes = 트랙마다 받은 블록의 이어 붙임(트랙 분리). pause 뒤 `emit`은 거절(받은 수 0). `resume()` 뒤 트랙마다 새 epoch(이전과 다름) |

### 3.6 기존 고정

| 행 | 변경 | 기대 |
|---|---|---|
| `tests/ui/test_capture_start_ui.py::…[G07-FIX1-ACK-02]` | `if action == "pause":` 갈래 2줄(주석 1 + `PAUSE_RETRY_WINDOW = 0.0`) | 그대로 통과(곧바로 `WRITER_ACK_PENDING`) |
| `…[G07-FIX1-WINDOW-02]` | 같은 모양 2줄 | 그대로 통과(15 s `_spin` 안) |
| `…[G07-FIX1-WINDOW-04]` | 없음 | 그대로 통과 |
| `tests/integration/test_desktop_stop_retry.py` 40 node | 없음 | 40 passed(stop 동작 불변) |

## 4. 변이(KILLED = 정상본 통과 뒤 지정 node의 목표 단언 실패, error·수집 오류·timeout은 INVALID)

| ID | 결함 | 잡을 행 |
|---|---|---|
| DPA-M01 | pause의 재시도 제거(단발, BASE 모양) | DPA-V02·V12·V13, U2, L1 |
| DPA-M02 | SUSPEND도 재시도 | DPA-S01 |
| DPA-M03 | `_open_sources` 정리 pause도 재시도 | DPA-S02·S03 |
| DPA-M04 | ACK 아닌 `RecordingError`도 재시도 | DPA-V05·V07·V08 |
| DPA-M05 | 진전 검사 없음(`last_progress` 갱신 안 함) | DPA-V04 |
| DPA-M06 | 상한 무시 | DPA-V04 |
| DPA-M07 | 간격 제거(곧바로 다시 시도) | DPA-V02·V12 |
| DPA-M08 | `_close_sources`를 helper 안으로(시도마다 닫기) | DPA-V02(`sources_released` 1) |
| DPA-M09 | pause에서 `note_stop_retry` 호출 | DPA-V02(`note_stop_retry` 0) |
| DPA-M10 | 취소 무시 | DPA-V10·V11 |
| DPA-M11 | 창·상한을 helper·pause의 기본 인자로 묶음(import 때 값) | DPA-V14·V16 |
| DPA-M12 | pause가 STOP 상수를 씀 | DPA-V14·V15·V16 |
| DPA-M13 | `_persist_backend_health`를 시도마다(고리 안) | DPA-B02 |
| DPA-M14 | stop의 `note_stop_retry(None)` 누락(고리 이동 때) | stop 40 node(note 단언) |
| DPA-M15 | helper가 첫 시도 뒤에만 다른 오류를 다시 던짐(둘째부터 삼킴) | DPA-V07·V08·V09 |
| DPA-MUI(시험 민감도, 제품 변경 아님) | 사본 `ui/main.py`에서 복귀 알림이 `_pending_suspend`를 지움 | DPA-U6G |

## 5. BASE 열(RETRY-SPIN 후보 제품 위, 새 시험 그대로)

- **PASS:** DPA-V01·V05·V06, S01~S03, B01, U3S, U3F, U6G, U7F
  - U3S·U3F·U6G·U7F는 단발 실패가 창 0 포기와 같은 끝을 낸다.
- **FAIL:** DPA-V02~V04·V07~V16, B02, U1, U2, U6P, U7S, L1
- **기존 고정 둘(ACK-02·WINDOW-02):** BASE에는 `PAUSE_RETRY_WINDOW`가 없어 `monkeypatch.setattr`이 AttributeError(ERROR)를 낸다. 새 시험의 V·U행은 `raising=False`로 patch하므로 BASE에서도 돈다.
- WINDOW-04와 stop 40 node는 BASE에서 PASS다.

## 6. 실행 계획

- **정확 tree:** `0014f646` archive + RETRY-SPIN r2 후보 2파일 + 이 단위 후보
- **LF·CRLF:** 새 시험 둘(`tests/integration/test_desktop_pause_retry.py`, `tests/ui/test_pause_retry_ui.py`), `tests/ui/test_capture_start_ui.py` 전체, `tests/integration/test_desktop_stop_retry.py` 40 node. `-W error::ResourceWarning`
- BASE 열 1회, 변이 15 + MUI(L34 기준, 묶음 실행)
- ruff check·format, mypy
- **규모:** 새 행 30(V 16, S 3, B 2, U 8, L 1), 기존 고정 4묶음(2 + 1 + 40)

## 7. 결과(봉인 뒤 덧붙임. 위 §1~§6의 바이트는 봉인과 같다)

- **정확 tree:** `0014f646` + RETRY-SPIN r2 후보 2파일 + 이 단위 후보, `-W error::ResourceWarning`
- **LF:** 새 시험 30 passed. 기존 `tests/ui/test_capture_start_ui.py` 493과 `tests/integration/test_desktop_stop_retry.py` 40 passed(ACK-02·WINDOW-02·WINDOW-04 포함)
- **CRLF:** 같은 네 파일 563 passed
- **BASE 열:** 새 시험 PASS 11 / FAIL 19로 §5와 같다. 기존 ACK-02·WINDOW-02는 BASE에서 `AttributeError`로 FAILED(시험 본문 안 예외라 ERROR가 아니라 FAILED)이고, WINDOW-04는 passed다.
- **변이:** 16/16 KILLED
  - DPA-M15는 V07·V08에서 죽었다. V09는 `OSError`라 변이와 무관하게 통과한다(추록 AD-2).
- **정적:** ruff check, format(286), mypy(103) 모두 통과(LF·CRLF)

## 8. r2(비작성자 코드 검토 r1, 판정 r6. 위 §1~§7 바이트는 그대로)

- **DPA-C01(새, S3-1):** 손 literal `(PAUSE_RETRY_WINDOW, PAUSE_RETRY_CAP, STOP_RETRY_MIN_INTERVAL, STOP_RETRY_WINDOW, STOP_RETRY_CAP) == (65.0, 120.0, 0.5, 65.0, 120.0)`. patch 없이 모듈 기본값을 읽는다. 검토 변이 RR-M1(65/120 → 15/30)을 잡고, R3 이래 stop 창·상한 값의 공백도 닫는다.
- **DPA-V17(새, 보강, 검토 기록 N-1·RR-M4):** 앞선 재시도가 남긴 취소가 이미 서 있어도 helper가 시작 때 지운다. 대본 (0,ack),(0,ok), 시작 (0, 0.5), 대기 (0.5), 끝 0.5, 성공
- **추록(기대 변경 0, S3-2):**
  - **L4**(알림 없이 OS가 재시도 중 잠듦): 실제 절전이라 자동 검증 대상이 아니다. 창 판단은 `_stop_clock` 차이로만 하고(V행), 끝 상태는 포기면 L3 실패, 성공이면 PAUSED와 같다. 실장비 확인 대상이다.
  - **L5**(재시도 전에 이미 미뤄진 절전): `ui/main.py` 경로가 바뀌지 않는다. `busy`가 아니면 `_drain_power()`가 먼저 돌고, 사용자 일시정지는 `busy`로 막힌다(지금 동작). 새 행은 없다.
  - **L6-G 실패**: 끝 화면 값은 L3 실패(DPA-U3F)와 같다. 복귀 알림의 warning을 실패 문구가 덮기 때문이다. DPA-U3F와 DPA-U6G(복귀 알림 뒤 미뤄진 절전 유지)가 함께 덮는다.
  - **X3 "진전 뒤 정체"**: 공용 helper라 stop V24(`increments=(0, 0, 1)`, 창 2.0, 3.0에서 포기)와 stop M01이 덮는다. pause V03(정체)·V04(진전 계속)와 같은 코드 경로다.
