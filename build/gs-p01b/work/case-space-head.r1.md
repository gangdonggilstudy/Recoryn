# GS-P01b 경우의 수 — 안전 읽기(R2-O2, G01BR-12, G01BR-16(c))

- **상태:** 작성자 경우의 수(코드보다 먼저 작성). 비작성자 검토 전이다.
- **작성:** rcy-claude-p8(w5:p8). 배정은 root r23이다.
- **계약:** `build/gs-p01-contract/r4/contract.md`(`cc36dc48…`) 단위 b, `r4/cases.md`(`4df90e70…`) b.3·b.4. root 판정은 `decisions-r1.json`(`512c4d51…`)과 `decisions-r2.json`(`cc12dc1f…`)이다.
- **BASE:** OBS1-FIX 공개 후보 `6a69f8ce3e5cd9e3fc6aebc05a53a2e024432549`(parent `ddbb909`). `src/recoryn/ui/main.py`는 1542줄, `91d9ee8f…`다. 행 번호는 이 BASE 기준이다. 계약 행(fb6c500)과의 대응은 `build/gs-p01b/research/code-map.md`에 있다.
- **행 명세 출처:** `build/gs-p01b/research/rows.json`(120 ID, 원 문서별 출처 포함)에 §2의 작성자 결정을 덧씌워 §4 표를 만들었다(`work/make_cases.py`).

## 1. 요구사항(계약 b.2 요약, BASE 행)

| ID | 요구 | 바꾸는 곳 |
|---|---|---|
| C-R1 | 선택 상세 읽기(`get_session`·`chunks`·`capture_health`)를 `_inventory_pool`에서 세대 검증 비동기로 한다. "진행 1개 + 최신 1개"로 합친다. 세대는 `_session_selected` 호출마다 올린다. 선택 slot이 직접 부르는 GUI thread 읽기는 0이다 | `_session_selected` 772~825, 새 worker 메서드 |
| C-R1a | 남는 GUI thread 읽기(G1~G8)를 명시한다. 새 GUI 열거는 0이다 | — |
| C-R1b | 선택이 바뀐 경우에만 details를 `세션 상태 확인 중 · 원본과 상태를 변경하지 않습니다`로 바꾼다. 같은 선택 재렌더는 details를 바꾸지 않는다 | 선택 slot |
| C-R1c | 닫기 요청 뒤나 창 파괴 뒤에는 결과를 적용하지 않는다 | 적용 callback |
| C-R1d | 명시 상세(건강 상세, 복구·확정 결과)가 그보다 먼저 요청된 선택 결과보다 우선한다. review 일치는 적용 시점에 판정한다 | 적용 callback |
| C-R2 | 선택 읽기 실패(X1~X7)는 안전 상태로 바꾼다. details는 정확히 `세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요.`이고 "녹음 상태:"가 없다. AI 패널은 GD-24 AP-1과 GD-25 P-b를 따른다 | 선택 slot, 적용 callback |
| C-R4 | `_tick`은 녹음·alert·indicator·미터·삭제 대기를 `ai_bridge.tick()`보다 먼저 갱신한다. `ai_bridge.tick()`과 `chunks` 실패는 안전 집합으로 격리한다(GD-26) | `_tick` 1440~1483 |
| C-R5 | `pause_resume`(600)과 복구·확정 done(924·996)의 읽기 실패가 slot 밖으로 나가지 않는다 | 해당 함수 |
| C-R6 | 안전 실패 집합 `(KeyError, ValueError, OSError, sqlite3.Error)`는 모듈 상수 하나이고, 동기 guard 지점이 모두 이 상수를 쓴다 | 모듈 상수 |
| C-R7 | 읽기 실패는 저장소를 바꾸지 않는다 | — |
| C-R8 | 범위 밖: content.load 내부, ai_bridge `_last_snapshot`, `_live_tick`, list_sessions worker 이전 | — |
| C-R9 | `_render_sessions`의 동기 except에 `sqlite3.Error`를 더한다(안전 상수 사용) | 730 |
| C-L | 수락 시간 label의 previous를 `(recording.session_id, tuple(sorted(epochs.items())))` 캐시에 묶는다. busy·읽기 실패 때 key가 같으면 캐시, 다르면 0이다. `recording is None`이면 `수락된 오디오: 없음`이다 | `_tick` 1465~1476 |
| C-16c | PAUSED 안내. BASE `app/status.py:38`에 이미 있다. 회귀 방지만 한다 | 없음 |

## 2. 판정 대기 항목과 작성자 결정

**root 판정 대기 항목(계약 §5, 권고안으로 구현).** 판정이 다르면 해당 부분과 행을 다시 맞춘다.

| GD | 이 단위의 처리 |
|---|---|
| GD-24 | **AP-1.** `ai_bridge.selection`은 slot에서 동기로 부르고 호출 지점을 guard한다. details만 비동기다 |
| GD-25 | **P-b.** 선택 실패 때 패널을 비활성으로 두고 초기화한다(`session_id=None`, 전사·요약·versions 비움). 같은 선택을 다시 읽다 실패하면 비활성으로 두되 내용은 유지한다 |
| GD-26 | **순서 변경 + 안전 집합 격리.** R6-XO 1행으로 순서를 고정한다 |
| GD-27 | **범위에 넣는다.** `tests/ui/test_track_health_ui.py:292-300`에 선택 결과 대기만 더한다. 기대의 의미는 바꾸지 않는다 |
| GD-15a | 미판정이라 L14를 추가하지 않는다. busy 중 재개로 epoch가 바뀌면 key가 달라져 0을 쓴다. 이는 BASE와 같은 결과다 |
| GD-22a 나머지 | M17~M24는 선택 변이로 실행한다. 필수 판정이 나면 필수로 옮긴다 |

**작성자 결정(원 문서 미정 U1~U10, `research/rows.md` §6.1).**

| U | 결정 | 근거 |
|---|---|---|
| U1 R4 실패 때 details | 동기 load가 실패하면 그 세대의 비동기 읽기를 제출하지 않는다. details는 안전 문구로 정확히 일치하고, 패널은 비활성이며, 선택이 바뀌었으면 초기화한다 | BASE도 같은 try 안에서 안전 문구를 쓴다(800~811). 이렇게 하면 M4 검출이 비동기 초기화에 가려지지 않는다 |
| U2 R2·R3·R5 실패 때 패널 | 비활성으로 둔다. 선택이 바뀐 경우(마지막으로 적용된 선택과 다름)에는 초기화하고, 같은 선택이면 유지한다 | C-R2와 GD-25 P-b의 같은 선택 규칙 |
| U3 R9 | 읽기가 실패하면 recorder 메모리 `control_mode`로 판단한다. PAUSED면 재개, ACTIVE·STARTING이면 일시정지, 그 밖이면 아무것도 하지 않는다. 새 문구는 만들지 않는다 | OBS1-FIX의 메모리 우선 원칙. 기존 `_capture_request` 표시가 진행을 알린다. 원 문서의 "안전 문구"는 리터럴이 정해지지 않았다. root가 문구를 원하면 추가한다 |
| U3 R10 | done 안의 `get_session` 읽기가 실패하면 review를 고정하지 않는다(`_review_details=None`). 결과 문구와 warning은 그대로 쓰고, operation success의 나머지(`_update_controls`, `_drain_power`)도 그대로 진행한다 | "나머지 처리 수행"(C-R5) |
| U4 C16P 플래그 문구 | BASE `app/status.py` 32·34의 리터럴을 손으로 옮긴다: `종료 확인 대기 · 일부 원본 보존`, `장치 오류 · 일부 원본 보존 · 상태 확인 필요`. storage_failed는 30행이다 | 회귀 방지 행이다. 제품 함수를 호출해 기대를 만들지 않는다 |
| U5 Q4S 문구 | C 선택 직후(동기 표시) details를 시험이 저장해 두고, B를 해제한 뒤 그 값과 같은지 본다. `directory_only_lines`는 호출하지 않는다 | 독립 oracle(관측 대 관측) |
| U6·U7 Q7·Q2 | Q7: 실제 잔여 상태에서 inventory·pending 요청이 진행 중일 때 새 요청을 더한다. settle 뒤 `_inventory_loading`·`_pending_loading` 고착이 0이고, 합친 최신 요청이 실행되며, excepthook은 0이다. Q2: Q1 뒤 `_tick()`을 3회 부른다. 매 tick excepthook이 0이고 details는 안전 문구를 유지한다 | 원문 한 줄 기대를 관측 가능한 단언으로 바꿨다 |
| U8 Q4·Q4S late-fail | B의 worker 선택 읽기(`get_session`, 선택 worker thread에서만)에 X1을 1회 주입한다 | 실제 손상은 다른 세션 읽기까지 막는다 |
| U9·U10 D | Q4·Q4S·Q8·QG·Q1S는 D=N, Q9는 D=A다. D=E의 선택 대상은 끝난 녹음 세션이 아닌 다른 세션 B다 | 원문 [추론]을 확정했다 |
| Q1S 손상 방식 | **주입으로 바꿨다(계약 r3의 "세션 데이터 손상"과 다름).** 같은 선택을 다시 읽는 worker `chunks`에 X4 `ValidationError`를 1회 주입한다 | inventory `inspection_error`를 만들지 않으면서 결정적으로 생기는 실제 손상 형을 이번에 확정하지 못했다. 검출 대상(M3, 같은 선택 경로)은 같다. root 확인 대상이다 |

**C-R1d 구현 결정.** "명시 상세 우선"을 "선택 읽기를 제출한 뒤 다른 경로가 details를 쓰면 그 선택 결과를 적용하지 않는다"로 구현한다. 다른 경로란 건강 상세, 복구·확정 결과, ai_bridge의 안내 덧붙이기 등이다. details 쓰기 계수는 선택 결과 자신의 쓰기를 빼고 센다. 이렇게 하면 계약의 명시 상세 두 종류를 덮고, 기존 `test_blocked_reason_ui.py:799`(ai_bridge가 details에 덧붙인 안내)가 늦은 선택 결과에 지워지는 위험(`research/code-map.md`)도 구조로 막는다.

## 3. 인자, 분모, 제약

- **가족:** T1 단일 읽기 실패 75, T2 상태열 21, L 수락 시간 13, C16P 8, C16W 3. **합계 120**이다(계약 r4와 같고, ID는 `r4/work/case-ids-r4.json`의 `ids.b`와 같다).
- **T1 읽기 지점(BASE 행):**
  - R2 선택 `get_session`(801 → 후보에서는 worker)
  - R3 선택 `chunks`(802 → worker)
  - R4 `ai_bridge.selection`→`content.load`(803)
  - R5 `capture_health`(823 → worker)
  - R6 `_tick`의 `ai_bridge.tick`(1447)
  - R6-XO 안전 집합 밖 예외
  - R7 `_tick`의 `chunks`(1465)
  - R8 `_render_sessions`의 `list_sessions`(729)
  - R9 `pause_resume`의 `get_session`(600)
  - R10 복구·확정 done의 `get_session`(924·996)
- **예외 X:**
  - X1 `ValidationError("DELETION_HISTORY_UNAVAILABLE")`
  - X2 `StateConflict("Session has a deletion intent")`
  - X3 `KeyError`
  - X4 다른 `ValidationError`
  - X5 Content 전용 오류(R4·R6 주입 지점의 `ContentStore` 읽기에서 `ValidationError("CONTENT_REVISION_INTEGRITY")`)
  - X6 `OSError`
  - X7 `sqlite3.Error`
- **녹음 상태 D:** N 녹음 객체 없음 / A 녹음 중 / P 일시정지 / E 정상 정지 뒤 session_id 유지(DB FINALIZED)
- **주입 한정(OBS1-FIX 위, 계약 b.3 주의 1·2):**
  - T1 주입은 대상 호출 지점에서만 발화한다. R2·R3·R5는 선택 worker 메서드가 실행되는 thread의 호출만 대상이다.
  - GUI thread의 `_recording_live` 읽기(G1)는 주입 대상에서 뺀다.
  - 주입 지점이 1회 이상 호출됐는지를 보조 단언으로 둔다.
- **제외와 사유:** 계약 b.3 "제외와 사유"와 같다.

## 4. 공통 oracle(손 리터럴)

- **SAFE**: `세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요.`
- **WAIT**: `세션 상태 확인 중 · 원본과 상태를 변경하지 않습니다`
- **금지 부분문자열(대기 중):** `세션: <이전 id>`, `녹음 상태:`, `확정 청크:`, `건강 정보:`
- **컨트롤:**
  - IDLE: 시작·마이크·시스템·장치 활성, 정지·일시정지 비활성
  - LIVE_OR_UNKNOWN: 그 반대
  - D=A·P는 LIVE_OR_UNKNOWN(메모리, 읽기 0)
  - D=E 주입 행은 IDLE이다. GUI 읽기는 주입 대상이 아니라 FINALIZED를 읽는다.
  - Q1-E·Q2-E는 LIVE_OR_UNKNOWN이다. 실제 잔여라 GUI 읽기도 실패해 알 수 없음이 된다.
  - Q3-E는 IDLE이다.
- **slot 밖 예외:** `sys.excepthook` 수집 0(R6-XO만 예외 1을 기대)
- **저장소 불변(C-R7):** DB(`sqlite3` 원본 파일)·deletion-journal·sessions 폴더의 파일 hash 집합이 전후로 같다. 복구·확정 행은 결과 외 변경이 없는지 본다.
- **C-R1 GUI 읽기 0:** `Library.get_session`·`chunks`·`capture_health` spy가 호출 thread와 바로 위 호출자 frame을 기록한다. 바로 위 frame이 `_session_selected`인 GUI thread 호출이 0이다. `_recording_live` frame은 뺀다.
- **영수증 전제(RV-02, 계약 §2.1):**
  - 창 행은 동작 전에 `library.deletion_history_status() == {"status": "READY", "code": ""}`를 단언한다.
  - 기본은 행마다 새 Library와 새 창이다.
  - 예외 행은 Q1·Q2·Q3·Q7이다. 손상 전에는 READY를 단언한다.
  - 순서 행(Q4·Q4S·Q8·QG·Q9)은 보류 전에 감사와 settle을 끝내고 `_history_needs_refresh is False`를 단언한다.
  - 보류 중에는 `audit()`을 부르지 않는다.
- **경쟁 순서:**
  - 선택 worker 메서드 안의 barrier(`threading.Event`)로 강제한다. `Library.get_session` 전체에는 걸지 않는다.
  - QG-destroyed는 다른 thread의 timer가 barrier를 풀어 소멸자 대기가 끝나게 한다.
- **L 기대:** 48 kHz, frames×100/rate 정수 산술(소수 셋째 자리가 5인 값 없음, `research/rows.md` §7)이다.
