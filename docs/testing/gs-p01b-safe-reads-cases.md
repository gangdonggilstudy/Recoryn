# GS-P01b 경우의 수 — 안전 읽기(R2-O2, G01BR-12, G01BR-16(c))

- **상태:** 작성자 경우의 수 r3(root r37, 판정 `build/gs-p01b/decisions-r4.json` raw `174d14fa1629cd11…`). root 비작성자 검토 r1(`review-root-r1/report.md` `470eaa78…`, CHANGES_REQUESTED S2 1 / S3 7)을 반영했다. 바뀐 것은 Q10 M22 행 추가(94행), Q1S 실제 손상, 판정 r3·r4 반영, 알려진 잔여 DEF-GS01-15a·DEF-GS01-R9S·C-R1d 부작용, C-R6의 OBS1 예외, 변이 열 분리다. 제품 main.py는 r2와 같다. 아래는 r2 상태 문장이다. 작성자 경우의 수 r2(root r31). BASE를 X1-TICK-FIX 후보 tree로 옮겼다. C-R4 행 27개는 X1 대응표(§3.1)로 옮겼고, L11·L13은 root GD-26 결정에 맞춰 다시 정의했다. r1은 코드보다 먼저 썼고, r2 변경은 후보 r2 코드를 쓰기 전에 이 문서에 먼저 반영했다. 비작성자 검토 전이다.
- **작성:** rcy-claude-p8(w5:p8). 배정은 root r23(r1), r31(r2)이다.
- **계약:** `build/gs-p01-contract/r4/contract.md`(`cc36dc48…`) 단위 b, `r4/cases.md`(`4df90e70…`) b.3·b.4. root 판정은 `decisions-r1.json`(`512c4d51…`), `decisions-r2.json`(`cc12dc1f…`), `build/gs-p01-contract/decisions-r3.json`(`13c77de61553f96b…`, GD-24·25·27 채택, GD-15a 보류, GD-22a 선택 유지), `build/gs-p01b/decisions-r4.json`(`174d14fa1629cd11…`, 검토 r1 처리)이다.
- **BASE(r2):** OBS1 r2 공개 후보 `2b8275a`(parent `ddbb909`, main.py `91d9ee8f…`) archive 위에 X1-TICK-FIX 후보 3파일을 얹은 tree다. 3파일은 main.py `03105b52…`, `tests/ui/test_x1_tick_isolation_ui.py` `1fe436cd…`, `docs/testing/gs-p01-x1-tick-cases.md` `a033e791…`이다(`build/gs-p01-x1-tick-fix/`, REVIEW_READY). 행 번호는 이 BASE의 main.py 기준이다. r1 BASE는 `6a69f8c`였다. 계약 행(fb6c500)과의 대응은 `build/gs-p01b/research/code-map.md`에 있다.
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
| C-R4 | **X1-TICK-FIX가 구현했다(root GD-26 결정, X1-SEVERITY-R1).** 순서 변경과 `ai_bridge.tick()`·`chunks` 격리, chunks 실패 때 '확인 불가'다. GS-P01b는 이 부분을 바꾸지 않는다. 행은 §3.1 대응표로 추적한다 | 없음(BASE에 있음) |
| C-R5 | `pause_resume`(600)과 복구·확정 done(924·996)의 읽기 실패가 slot 밖으로 나가지 않는다 | 해당 함수 |
| C-R6 | 안전 실패 집합 `(KeyError, ValueError, OSError, sqlite3.Error)`는 모듈 상수 하나(`_SAFE_READ_ERRORS`, X1과 공유)이고, 동기 guard 지점이 모두 이 상수를 쓴다. **예외(GPB-R1-08, r4 판정):** OBS1-FIX 소유 `_recording_live`의 except(main.py 530 근처)는 원소가 같은 문자열 tuple로 남는다. M5는 이 지점에 닿지 않는다. 상수로 바꾸는 일은 이후 main.py 단위가 한다 | 모듈 상수 |
| C-R7 | 읽기 실패는 저장소를 바꾸지 않는다 | — |
| C-R8 | 범위 밖: content.load 내부, ai_bridge `_last_snapshot`, `_live_tick`, list_sessions worker 이전 | — |
| C-R9 | `_render_sessions`의 동기 except에 `sqlite3.Error`를 더한다(안전 상수 사용) | 730 |
| C-L | 수락 시간 label의 previous를 `(recording.session_id, tuple(sorted(epochs.items())))` 캐시에 묶는다. **busy** 때 key가 같으면 캐시, 다르면 0이다. **읽기 실패**는 root GD-26 결정(X1)에 따라 '확인 불가'이며 캐시를 쓰지 않는다. 계약 C-L의 '읽기 실패면 캐시'는 이 결정으로 대체됐다. `recording is None`이면 `수락된 오디오: 없음`이다 | X1 `_tick`의 chunks 구간 |
| C-16c | PAUSED 안내. BASE `app/status.py:38`에 이미 있다. 회귀 방지만 한다 | 없음 |

## 2. 판정 대기 항목과 작성자 결정

**root 판정 대기 항목(계약 §5, 권고안으로 구현).** 판정이 다르면 해당 부분과 행을 다시 맞춘다.

| GD | 이 단위의 처리 |
|---|---|
| GD-24 | **판정 r3: AP-1 채택.** `ai_bridge.selection`은 slot에서 동기로 부르고 호출 지점을 guard한다. details만 비동기다 |
| GD-25 | **판정 r3: P-b 채택.** 선택 실패 때 패널을 비활성으로 두고 초기화한다(`session_id=None`, 전사·요약·versions·요약 후보 콤보 비움). 같은 선택을 다시 읽다 실패하면 비활성으로 두되 내용은 유지한다 |
| GD-26 | **root가 결정했다(X1-SEVERITY-R1).** X1-TICK-FIX가 구현했고, chunks 실패는 '확인 불가'다. GS-P01b의 C-R4 행은 §3.1 대응표로 옮겼다 |
| GD-27 | **판정 r3: 포함.** `tests/ui/test_track_health_ui.py:292-300`에 선택 결과 대기와 그 성공 단언(r3, GPB-R1-07)을 더한다. 기대의 의미는 바꾸지 않는다 |
| GD-15a | **판정 r3: b에서 뺀다. 알려진 S3 잔여 `DEF-GS01-15a`.** busy 중 재개로 epoch가 바뀌면 key가 달라져 수락 오디오가 0.00부터 다시 센다. BASE와 같은 결과이고 L14는 없다. 이후 main.py 단위에서 다시 본다 |
| GD-22a 나머지 | **판정 r3: M17~M24는 선택이다.** M22는 r4 판정으로 Q10 행이 KILLED 증거를 낸다(GPB-R1-01) |

**작성자 결정(원 문서 미정 U1~U10, `research/rows.md` §6.1).**

| U | 결정 | 근거 |
|---|---|---|
| U1 R4 실패 때 details | 동기 load가 실패하면 그 세대의 비동기 읽기를 제출하지 않는다. details는 안전 문구로 정확히 일치하고, 패널은 비활성이며, 선택이 바뀌었으면 초기화한다 | BASE도 같은 try 안에서 안전 문구를 쓴다(800~811). 이렇게 하면 M4 검출이 비동기 초기화에 가려지지 않는다 |
| U2 R2·R3·R5 실패 때 패널 | 비활성으로 둔다. 선택이 바뀐 경우(마지막으로 적용된 선택과 다름)에는 초기화하고, 같은 선택이면 유지한다 | C-R2와 GD-25 P-b의 같은 선택 규칙 |
| U3 R9 | 읽기가 실패하면 recorder 메모리 `control_mode`로 판단한다. PAUSED면 재개, ACTIVE·STARTING이면 일시정지, 그 밖이면 아무것도 하지 않는다. 새 문구는 만들지 않는다 | OBS1-FIX의 메모리 우선 원칙. 기존 `_capture_request` 표시가 진행을 알린다. 원 문서의 "안전 문구"는 리터럴이 정해지지 않았다. root가 문구를 원하면 추가한다 |
| U3 R10 | done 안의 `get_session` 읽기가 실패하면 review를 고정하지 않는다(`_review_details=None`). 결과 문구와 warning은 그대로 쓰고, operation success의 나머지(`_update_controls`, `_drain_power`)도 그대로 진행한다 | "나머지 처리 수행"(C-R5) |
| U4 C16P 플래그 문구 | BASE `app/status.py` 32·34의 리터럴을 손으로 옮긴다: `종료 확인 대기 · 다시 시도해 확인 필요`(UI-STATUS-WORDING 개정), `장치 오류 · 일부 원본 보존 · 상태 확인 필요`. storage_failed는 30행이다 | 회귀 방지 행이다. 제품 함수를 호출해 기대를 만들지 않는다 |
| U5 Q4S 문구 | C 선택 직후(동기 표시) details를 시험이 저장해 두고, B를 해제한 뒤 그 값과 같은지 본다. `directory_only_lines`는 호출하지 않는다 | 독립 oracle(관측 대 관측) |
| U6·U7 Q7·Q2 | Q7: 실제 잔여 상태에서 inventory·pending 요청이 진행 중일 때 새 요청을 더한다. settle 뒤 `_inventory_loading`·`_pending_loading` 고착이 0이고, 합친 최신 요청이 실행되며, excepthook은 0이다. Q2: Q1 뒤 `_tick()`을 3회 부른다. 매 tick excepthook이 0이고 details는 안전 문구를 유지한다 | 원문 한 줄 기대를 관측 가능한 단언으로 바꿨다 |
| U8 Q4·Q4S late-fail | B의 worker 선택 읽기(`get_session`, 선택 worker thread에서만)에 X1을 1회 주입한다 | 실제 손상은 다른 세션 읽기까지 막는다 |
| U9·U10 D | Q4·Q4S·Q8·QG는 D=N, Q9는 D=A다. D=E의 선택 대상은 끝난 녹음 세션이 아닌 다른 세션 B다. **r3:** Q1S는 실제 정지 뒤 그 세션을 손상시키므로 녹음기가 끝난 세션 자신을 든다. D=E 변형(선택 대상 = 끝난 녹음 세션 자신)으로 적는다. ID는 바꾸지 않는다 | 원문 [추론]을 확정했다 |
| Q1S 손상 방식 | **r3: 실제 손상 형(GPB-R1-04).** 실제 정지로 FINALIZED가 된 세션의 `chunks.descriptor` 행을 SQLite에서 `{`로 손상시킨다. 그러면 `chunks`가 `ValidationError('Invalid JSON')`을 내고(X4와 같은 리터럴), inventory 표시는 0(FINALIZED 제외)이며, 영수증은 READY를 유지한다. 계약 b.3 예시 "chunk descriptor 손상"과 같다 | r2의 X4 주입은 r3에서 바꿨다. 근거는 검토 probe `test_probe_q1s_real_descriptor_damage`다 |

**C-R1d 구현 결정.** "명시 상세 우선"을 "선택 읽기를 제출한 뒤 다른 경로가 details를 쓰면 그 선택 결과를 적용하지 않는다"로 구현한다. 다른 경로란 건강 상세, 복구·확정 결과, ai_bridge의 안내 덧붙이기 등이다. details 쓰기 계수는 선택 결과 자신의 쓰기를 빼고 센다. 이렇게 하면 계약의 명시 상세 두 종류를 덮고, 기존 `test_blocked_reason_ui.py:799`(ai_bridge가 details에 덧붙인 안내)가 늦은 선택 결과에 지워지는 위험(`research/code-map.md`)도 구조로 막는다.

## 3. 인자, 분모, 제약

- **가족(r3):** T1 단일 읽기 실패 48, T2 상태열 22(r3 Q10 추가), L 수락 시간 13, C16P 8, C16W 3. **합계 94**다. r2 93에 GPB-R1-01의 `GSP01B-Q10-superseded-same-selection-failure` 1행을 더했다(같은 선택 재렌더의 세대 증가, C-R1). 이 ID는 r4 `ids.b` 밖의 새 ID다.
  - 계약 r4의 120에서 C-R4 행 27개(T1-R6 8, T1-R6-XO 1, T1-R7 18)를 §3.1 대응표로 옮겼다.
  - 남은 93 ID는 `r4/work/case-ids-r4.json`의 `ids.b`에 모두 들어 있다.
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
  - X5 Content 전용 오류 `ValidationError("CONTENT_REVISION_INTEGRITY")`. R4는 호출 지점(`ai_bridge.selection` wrapper, r3b)에서 낸다. R6은 X1 대응 행(`ai_bridge.tick`)이다
  - X6 `OSError`
  - X7 `sqlite3.Error`
- **녹음 상태 D:** N 녹음 객체 없음 / A 녹음 중 / P 일시정지 / E 정상 정지 뒤 session_id 유지(DB FINALIZED)
- **주입 한정(OBS1-FIX 위, 계약 b.3 주의 1·2):**
  - T1 주입은 대상 호출 지점에서만 발화한다. R2·R3·R5는 선택 worker 메서드가 실행되는 thread의 호출만 대상이다.
  - GUI thread의 `_recording_live` 읽기(G1)는 주입 대상에서 뺀다.
  - 주입 지점이 1회 이상 호출됐는지를 보조 단언으로 둔다.
- **제외와 사유:** 계약 b.3 "제외와 사유"와 같다.

### 3.1 C-R4 행의 X1 대응(RV-01 방식, root r31)

GS-P01b r4의 C-R4 행 27개와 변이 3개는 X1-TICK-FIX의 행과 변이로 추적한다. 근거는 `build/gs-p01-x1-tick-fix/case-space.md`(`a033e791…`) §3·§5·§7이다.

| GS-P01b r4 | 의미 | X1 대응 | 판정 |
|---|---|---|---|
| T1-R6 × {X1, X2, X5, X7} × {N, A}(8) | `ai_bridge.tick` 실패 격리 | X1-TICK-StateConflict(ValueError 계열: X1 DHU·X2·X5의 대표), X1-TICK-sqlite3(X7). 실제 DHU는 X1-R-S·X1-R-D(`_live_tick`)다. 추가로 X1-TICK-KeyError·OSError가 있다 | 부분. X1 행은 D=A뿐이다. D=N(녹음 객체 없음)은 같은 격리 코드(`_tick` 끝 try)라 행이 없다 |
| T1-R6-XO-A(1) | 안전 집합 밖 예외라도 녹음 표시가 먼저 | X1-XO-tick | 완전 |
| T1-R7 × {X1, X2, X3, X4, X6, X7} × {A, P, E}(18) | `_tick` chunks 실패 격리 | X1-CHUNKS-{KeyError(X3), StateConflict(X1·X2·X4 ValueError 계열), OSError(X6), sqlite3(X7)}, 실제 DHU는 X1-R-*다 | 부분. X1 행은 D=A뿐이다. P·E는 녹음 객체가 남아 같은 chunks 구간을 지난다. 기대 label은 r4의 "캐시로 계속"이 아니라 root 결정의 '확인 불가'다 |
| 변이 M6(ai tick 격리 제거) | | X1 XT2 | 완전 |
| 변이 M7(chunks 실패 때 나머지 건너뜀) | | X1 XT5(그리고 XT3 격리 제거) | 완전 |
| 변이 M6b(ai tick 순서 되돌림, 선택) | | X1 XT1 | 완전 |
| 변이 M5의 R6·R7 X7 검출 | | X1 XT9(sqlite3 제거) | 완전. GS-P01b 안에서는 M5가 R4·R8·R9의 X7 행으로 남는다 |

- **덮지 않는 부분:** R6의 D=N, R7의 D=P·E, 예외 X4가 따로 고정되지 않는 점이다. 같은 코드 경로라는 추론에 기댄다. 행을 추가할지는 root가 정한다.
- **L 행 재정의(root GD-26 결정에 따름):**
  - L11은 원래 "chunks 실패 중 480 추가 수락 → 0.06"이었다. 이제는 **busy 중** 480 추가 수락 뒤 busy tick이다. 기대는 `mic 0.06초`(캐시 0.03 + 메모리 0.03)이고, M19(busy 때 previous 0)면 0.03이다.
  - L13은 원래 "새 녹음 + chunks 실패 주입"이었다. 이제는 새 녹음(새 key) + 이전 캐시가 남은 상태의 **busy tick** + 480 수락이다. 기대는 `mic 0.01초`이고, M17(key 비교 제거)이면 0.04다. BASE는 busy일 때 0을 써서 같은 0.01이므로 **BASE PASS(회귀 방지)**다.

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

## 5. 사례 표(94행, 유일 ID)

열 설명: D 녹음 상태, 주입·준비, 조작, 손 기대, BASE 예상, 변이(계약 표기 / 실측). 계약 표기는 r4 b.4의 검출 행 표이고, 실측은 그 행을 실패시킨 변이다. 필수 9와 M22는 r3 재실행(`r3/work/measured-r3.json`), 선택 M17~M21·M23·M24는 r2 실행(`runs/mutation2-summary.json`) 값이다. 출처별 원문 행은 `research/rows.json`의 `expect_src`·`base_basis`다.

| ID | D | 주입·준비 | 조작 | 손 기대 | BASE 예상 | 변이: 계약 표기 / 실측 |
|---|---|---|---|---|---|---|
| GSP01B-T1-R2-X1-N | N | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=N(녹음 객체 없음). A를 선택해 정상 표시한 뒤 B의 R2 읽기에 X1 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R2-X1-A | A | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=A(녹음 중(ACTIVE)). A를 선택해 정상 표시한 뒤 B의 R2 읽기에 X1 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 LIVE(메모리 ACTIVE, 읽기 0) [추론: OBS1-FIX RM-01 규칙]; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R2-X1-E | E | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=E(끝난 뒤 session_id 유지(ENDED, DB FINALIZED)). A를 선택해 정상 표시한 뒤 B의 R2 읽기에 X1 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE(r4 cases.md:177); P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R2-X2-N | N | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=N(녹음 객체 없음). A를 선택해 정상 표시한 뒤 B의 R2 읽기에 X2 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R2-X2-A | A | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=A(녹음 중(ACTIVE)). A를 선택해 정상 표시한 뒤 B의 R2 읽기에 X2 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 LIVE(메모리 ACTIVE, 읽기 0) [추론: OBS1-FIX RM-01 규칙]; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R2-X2-E | E | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=E(끝난 뒤 session_id 유지(ENDED, DB FINALIZED)). A를 선택해 정상 표시한 뒤 B의 R2 읽기에 X2 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE(r4 cases.md:177); P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R2-X3-N | N | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=N(녹음 객체 없음). A를 선택해 정상 표시한 뒤 B의 R2 읽기에 X3 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R2-X3-A | A | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=A(녹음 중(ACTIVE)). A를 선택해 정상 표시한 뒤 B의 R2 읽기에 X3 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 LIVE(메모리 ACTIVE, 읽기 0) [추론: OBS1-FIX RM-01 규칙]; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R2-X3-E | E | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=E(끝난 뒤 session_id 유지(ENDED, DB FINALIZED)). A를 선택해 정상 표시한 뒤 B의 R2 읽기에 X3 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE(r4 cases.md:177); P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R2-X6-N | N | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=N(녹음 객체 없음). A를 선택해 정상 표시한 뒤 B의 R2 읽기에 X6 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R2-X6-A | A | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=A(녹음 중(ACTIVE)). A를 선택해 정상 표시한 뒤 B의 R2 읽기에 X6 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 LIVE(메모리 ACTIVE, 읽기 0) [추론: OBS1-FIX RM-01 규칙]; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R2-X6-E | E | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=E(끝난 뒤 session_id 유지(ENDED, DB FINALIZED)). A를 선택해 정상 표시한 뒤 B의 R2 읽기에 X6 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE(r4 cases.md:177); P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R2-X7-N | N | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=N(녹음 객체 없음). A를 선택해 정상 표시한 뒤 B의 R2 읽기에 X7 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R2-X7-A | A | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=A(녹음 중(ACTIVE)). A를 선택해 정상 표시한 뒤 B의 R2 읽기에 X7 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 LIVE(메모리 ACTIVE, 읽기 0) [추론: OBS1-FIX RM-01 규칙]; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R2-X7-E | E | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=E(끝난 뒤 session_id 유지(ENDED, DB FINALIZED)). A를 선택해 정상 표시한 뒤 B의 R2 읽기에 X7 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE(r4 cases.md:177); P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R3-X1-N | N | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=N(녹음 객체 없음). A를 선택해 정상 표시한 뒤 B의 R3 읽기에 X1 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R3-X2-N | N | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=N(녹음 객체 없음). A를 선택해 정상 표시한 뒤 B의 R3 읽기에 X2 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R3-X3-N | N | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=N(녹음 객체 없음). A를 선택해 정상 표시한 뒤 B의 R3 읽기에 X3 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R3-X4-N | N | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=N(녹음 객체 없음). A를 선택해 정상 표시한 뒤 B의 R3 읽기에 X4 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R3-X6-N | N | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=N(녹음 객체 없음). A를 선택해 정상 표시한 뒤 B의 R3 읽기에 X6 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R3-X7-N | N | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=N(녹음 객체 없음). A를 선택해 정상 표시한 뒤 B의 R3 읽기에 X7 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R4-X1-N | N | 세션 A(정상, AI 내용 있음)·B + D=N. A 정상 표시 뒤 main.py 호출 지점 `window.ai_bridge.selection`을 감싸 호출자 `_session_selected`·세션 B일 때 원 함수 호출 전에 X1 1회(r3b, `build/g-p12c/decisions-r2.json` P8: content.load 내부와 무관) | 선택 A→B(slot 동기 ai_bridge.selection 호출 지점 guard가 실패를 잡음, AP-1) | AI 패널 초기화(GD-25 P-b): 비활성, panel.session_id is None, 전사 표·요약·versions 콤보에 A 내용 없음(r4 contract.md:259, :324; M4 r4 cases.md:235); sys.excepthook 0, 예외 문자열 노출 0; details == SAFE(§2 U1 확정: 동기 호출 지점이 실패하면 그 세대의 비동기 선택 읽기를 제출하지 않는다. B의 worker 선택 읽기 0도 단언); 저장소 hash 불변(C-R7); 컨트롤 IDLE; 이 세대의 비동기 선택 읽기 제출 0(U1); P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M4 / M4 |
| GSP01B-T1-R4-X2-N | N | 세션 A(정상, AI 내용 있음)·B + D=N. A 정상 표시 뒤 main.py 호출 지점 `window.ai_bridge.selection`을 감싸 호출자 `_session_selected`·세션 B일 때 원 함수 호출 전에 X2 1회(r3b, `build/g-p12c/decisions-r2.json` P8: content.load 내부와 무관) | 선택 A→B(slot 동기 ai_bridge.selection 호출 지점 guard가 실패를 잡음, AP-1) | AI 패널 초기화(GD-25 P-b): 비활성, panel.session_id is None, 전사 표·요약·versions 콤보에 A 내용 없음(r4 contract.md:259, :324; M4 r4 cases.md:235); sys.excepthook 0, 예외 문자열 노출 0; details == SAFE(§2 U1 확정: 동기 호출 지점이 실패하면 그 세대의 비동기 선택 읽기를 제출하지 않는다. B의 worker 선택 읽기 0도 단언); 저장소 hash 불변(C-R7); 컨트롤 IDLE; 이 세대의 비동기 선택 읽기 제출 0(U1); P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M4 / M4 |
| GSP01B-T1-R4-X5-N | N | 세션 A(정상, AI 내용 있음)·B + D=N. A 정상 표시 뒤 main.py 호출 지점 `window.ai_bridge.selection`을 감싸 호출자 `_session_selected`·세션 B일 때 원 함수 호출 전에 X5 1회(r3b, `build/g-p12c/decisions-r2.json` P8: content.load 내부와 무관) | 선택 A→B(slot 동기 ai_bridge.selection 호출 지점 guard가 실패를 잡음, AP-1) | AI 패널 초기화(GD-25 P-b): 비활성, panel.session_id is None, 전사 표·요약·versions 콤보에 A 내용 없음(r4 contract.md:259, :324; M4 r4 cases.md:235); sys.excepthook 0, 예외 문자열 노출 0; details == SAFE(§2 U1 확정: 동기 호출 지점이 실패하면 그 세대의 비동기 선택 읽기를 제출하지 않는다. B의 worker 선택 읽기 0도 단언); 저장소 hash 불변(C-R7); 컨트롤 IDLE; 이 세대의 비동기 선택 읽기 제출 0(U1); P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M4 / M4 |
| GSP01B-T1-R4-X7-N | N | 세션 A(정상, AI 내용 있음)·B + D=N. A 정상 표시 뒤 main.py 호출 지점 `window.ai_bridge.selection`을 감싸 호출자 `_session_selected`·세션 B일 때 원 함수 호출 전에 X7 1회(r3b, `build/g-p12c/decisions-r2.json` P8: content.load 내부와 무관) | 선택 A→B(slot 동기 ai_bridge.selection 호출 지점 guard가 실패를 잡음, AP-1) | AI 패널 초기화(GD-25 P-b): 비활성, panel.session_id is None, 전사 표·요약·versions 콤보에 A 내용 없음(r4 contract.md:259, :324; M4 r4 cases.md:235); sys.excepthook 0, 예외 문자열 노출 0; details == SAFE(§2 U1 확정: 동기 호출 지점이 실패하면 그 세대의 비동기 선택 읽기를 제출하지 않는다. B의 worker 선택 읽기 0도 단언); 저장소 hash 불변(C-R7); 컨트롤 IDLE; 이 세대의 비동기 선택 읽기 제출 0(U1); P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M4, M5 / M4, M5 |
| GSP01B-T1-R5-X1-N | N | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=N(녹음 객체 없음). A를 선택해 정상 표시한 뒤 B의 R5 읽기에 X1 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R5-X2-N | N | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=N(녹음 객체 없음). A를 선택해 정상 표시한 뒤 B의 R5 읽기에 X2 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R5-X3-N | N | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=N(녹음 객체 없음). A를 선택해 정상 표시한 뒤 B의 R5 읽기에 X3 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R5-X4-N | N | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=N(녹음 객체 없음). A를 선택해 정상 표시한 뒤 B의 R5 읽기에 X4 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R5-X6-N | N | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=N(녹음 객체 없음). A를 선택해 정상 표시한 뒤 B의 R5 읽기에 X6 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R5-X7-N | N | 세션 A(정상, AI 내용 있음 [추론])·B(대상) + D=N(녹음 객체 없음). A를 선택해 정상 표시한 뒤 B의 R5 읽기에 X7 1회 주입 | 선택을 A→B로 바꾼다(선택 slot). 새 구현은 worker 결과 적용까지 settle | 선택 직후(이벤트 루프 전) details == WAIT(선택 변경, C-R1b r4 contract.md:256), 금지 부분문자열 없음; settle 뒤 details == SAFE 정확 일치(C-R2 r4 contract.md:259; M3 정확 일치 r4 cases.md:184); details에 '녹음 상태:' 없음(O-b cases-draft.md:150); AI 패널 비활성, A의 전사·요약·versions 내용 없음, panel.session_id ∈ {None, B}(cases-draft.md:151; r4 C-R2는 None, rows.md §6 U2); sys.excepthook 0, 예외 문자열 노출 0(C-R6); DB·journal·세션 폴더 hash 전후 같음, 부활 0(C-R7 r4 contract.md:263; M10 O-g); 컨트롤 IDLE; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M10 / M3, M10, M24 |
| GSP01B-T1-R8-X1-N | N | D=N, 세션 1개 이상. _render_sessions의 list_sessions에 X1 1회 주입 | 새로고침(refresh_sessions) → _render_sessions | recovery_status == R8 실패 문구 정확 일치(C-R9 r4 contract.md:265; 리터럴 r2 research/unit-b.md:215); 세션 목록 비어 있음; sys.excepthook 0; details는 단언하지 않음(OBS-8 범위 밖, r4 contract.md:341); 컨트롤 IDLE | PASS | — / — |
| GSP01B-T1-R8-X6-N | N | D=N, 세션 1개 이상. _render_sessions의 list_sessions에 X6 1회 주입 | 새로고침(refresh_sessions) → _render_sessions | recovery_status == R8 실패 문구 정확 일치(C-R9 r4 contract.md:265; 리터럴 r2 research/unit-b.md:215); 세션 목록 비어 있음; sys.excepthook 0; details는 단언하지 않음(OBS-8 범위 밖, r4 contract.md:341); 컨트롤 IDLE | PASS | — / — |
| GSP01B-T1-R8-X7-N | N | D=N, 세션 1개 이상. _render_sessions의 list_sessions에 X7 1회 주입 | 새로고침(refresh_sessions) → _render_sessions | recovery_status == R8 실패 문구 정확 일치(C-R9 r4 contract.md:265; 리터럴 r2 research/unit-b.md:215); 세션 목록 비어 있음; sys.excepthook 0; details는 단언하지 않음(OBS-8 범위 밖, r4 contract.md:341); 컨트롤 IDLE | FAIL-D | M5 / M5 |
| GSP01B-T1-R9-X1-A | A | D=A(녹음 중(ACTIVE)). pause_resume의 get_session에 X1 1회 주입 | 일시정지·재개 버튼 클릭(pause_resume) | slot 밖 예외 0; 주입 지점(pause_resume의 GUI get_session) 호출 1; 메모리 판단으로 진행: D=A → 일시정지 완료(control_mode PAUSED), D=P → 재개 완료(control_mode ACTIVE); 새 안내 문구 없음(U3); busy False; 컨트롤 LIVE_OR_UNKNOWN | FAIL-D | — / — |
| GSP01B-T1-R9-X1-P | P | D=P(일시정지(PAUSED)). pause_resume의 get_session에 X1 1회 주입 | 일시정지·재개 버튼 클릭(pause_resume) | slot 밖 예외 0; 주입 지점(pause_resume의 GUI get_session) 호출 1; 메모리 판단으로 진행: D=A → 일시정지 완료(control_mode PAUSED), D=P → 재개 완료(control_mode ACTIVE); 새 안내 문구 없음(U3); busy False; 컨트롤 LIVE_OR_UNKNOWN | FAIL-D | — / — |
| GSP01B-T1-R9-X2-A | A | D=A(녹음 중(ACTIVE)). pause_resume의 get_session에 X2 1회 주입 | 일시정지·재개 버튼 클릭(pause_resume) | slot 밖 예외 0; 주입 지점(pause_resume의 GUI get_session) 호출 1; 메모리 판단으로 진행: D=A → 일시정지 완료(control_mode PAUSED), D=P → 재개 완료(control_mode ACTIVE); 새 안내 문구 없음(U3); busy False; 컨트롤 LIVE_OR_UNKNOWN | FAIL-D | — / — |
| GSP01B-T1-R9-X2-P | P | D=P(일시정지(PAUSED)). pause_resume의 get_session에 X2 1회 주입 | 일시정지·재개 버튼 클릭(pause_resume) | slot 밖 예외 0; 주입 지점(pause_resume의 GUI get_session) 호출 1; 메모리 판단으로 진행: D=A → 일시정지 완료(control_mode PAUSED), D=P → 재개 완료(control_mode ACTIVE); 새 안내 문구 없음(U3); busy False; 컨트롤 LIVE_OR_UNKNOWN | FAIL-D | — / — |
| GSP01B-T1-R9-X6-A | A | D=A(녹음 중(ACTIVE)). pause_resume의 get_session에 X6 1회 주입 | 일시정지·재개 버튼 클릭(pause_resume) | slot 밖 예외 0; 주입 지점(pause_resume의 GUI get_session) 호출 1; 메모리 판단으로 진행: D=A → 일시정지 완료(control_mode PAUSED), D=P → 재개 완료(control_mode ACTIVE); 새 안내 문구 없음(U3); busy False; 컨트롤 LIVE_OR_UNKNOWN | FAIL-D | — / — |
| GSP01B-T1-R9-X6-P | P | D=P(일시정지(PAUSED)). pause_resume의 get_session에 X6 1회 주입 | 일시정지·재개 버튼 클릭(pause_resume) | slot 밖 예외 0; 주입 지점(pause_resume의 GUI get_session) 호출 1; 메모리 판단으로 진행: D=A → 일시정지 완료(control_mode PAUSED), D=P → 재개 완료(control_mode ACTIVE); 새 안내 문구 없음(U3); busy False; 컨트롤 LIVE_OR_UNKNOWN | FAIL-D | — / — |
| GSP01B-T1-R9-X7-A | A | D=A(녹음 중(ACTIVE)). pause_resume의 get_session에 X7 1회 주입 | 일시정지·재개 버튼 클릭(pause_resume) | slot 밖 예외 0; 주입 지점(pause_resume의 GUI get_session) 호출 1; 메모리 판단으로 진행: D=A → 일시정지 완료(control_mode PAUSED), D=P → 재개 완료(control_mode ACTIVE); 새 안내 문구 없음(U3); busy False; 컨트롤 LIVE_OR_UNKNOWN | FAIL-D | M5 / M5 |
| GSP01B-T1-R9-X7-P | P | D=P(일시정지(PAUSED)). pause_resume의 get_session에 X7 1회 주입 | 일시정지·재개 버튼 클릭(pause_resume) | slot 밖 예외 0; 주입 지점(pause_resume의 GUI get_session) 호출 1; 메모리 판단으로 진행: D=A → 일시정지 완료(control_mode PAUSED), D=P → 재개 완료(control_mode ACTIVE); 새 안내 문구 없음(U3); busy False; 컨트롤 LIVE_OR_UNKNOWN | FAIL-D | M5 / M5 |
| GSP01B-T1-R10-X1-recover | None | 세션 B(복구·확정 가능 상태), 행마다 새 창. recover_selected done 안의 get_session(state_version)에 X1 1회 주입 | recover_selected() → done callback | slot 밖 예외 0; details = 복구(또는 확정) 결과 문구(결과 문구는 그대로 씀); warning = 기존 결과 문구; _review_details is None(읽기 실패라 고정 안 함, U3); busy False, operation success의 나머지 수행 | FAIL-D | — / — |
| GSP01B-T1-R10-X1-finalize | None | 세션 B(복구·확정 가능 상태), 행마다 새 창. finalize_selected(확인 대화 승인 주입) done 안의 get_session(state_version)에 X1 1회 주입 | finalize_selected() → done callback | slot 밖 예외 0; details = 복구(또는 확정) 결과 문구(결과 문구는 그대로 씀); warning = 기존 결과 문구; _review_details is None(읽기 실패라 고정 안 함, U3); busy False, operation success의 나머지 수행 | FAIL-D | — / — |
| GSP01B-T1-R10-X2-recover | None | 세션 B(복구·확정 가능 상태), 행마다 새 창. recover_selected done 안의 get_session(state_version)에 X2 1회 주입 | recover_selected() → done callback | slot 밖 예외 0; details = 복구(또는 확정) 결과 문구(결과 문구는 그대로 씀); warning = 기존 결과 문구; _review_details is None(읽기 실패라 고정 안 함, U3); busy False, operation success의 나머지 수행 | FAIL-D | — / — |
| GSP01B-T1-R10-X2-finalize | None | 세션 B(복구·확정 가능 상태), 행마다 새 창. finalize_selected(확인 대화 승인 주입) done 안의 get_session(state_version)에 X2 1회 주입 | finalize_selected() → done callback | slot 밖 예외 0; details = 복구(또는 확정) 결과 문구(결과 문구는 그대로 씀); warning = 기존 결과 문구; _review_details is None(읽기 실패라 고정 안 함, U3); busy False, operation success의 나머지 수행 | FAIL-D | — / — |
| GSP01B-T1-R10-X3-recover | None | 세션 B(복구·확정 가능 상태), 행마다 새 창. recover_selected done 안의 get_session(state_version)에 X3 1회 주입 | recover_selected() → done callback | slot 밖 예외 0; details = 복구(또는 확정) 결과 문구(결과 문구는 그대로 씀); warning = 기존 결과 문구; _review_details is None(읽기 실패라 고정 안 함, U3); busy False, operation success의 나머지 수행 | FAIL-D | — / — |
| GSP01B-T1-R10-X3-finalize | None | 세션 B(복구·확정 가능 상태), 행마다 새 창. finalize_selected(확인 대화 승인 주입) done 안의 get_session(state_version)에 X3 1회 주입 | finalize_selected() → done callback | slot 밖 예외 0; details = 복구(또는 확정) 결과 문구(결과 문구는 그대로 씀); warning = 기존 결과 문구; _review_details is None(읽기 실패라 고정 안 함, U3); busy False, operation success의 나머지 수행 | FAIL-D | — / — |
| GSP01B-Q1-N | N | 세션 A(정상, AI 내용)·B, D=N(녹음 객체 없음). A 선택 정상 표시 → READY 단언 → 실제 deletion-journal .tmp- 잔여 생성(G05-UI-0057 기법, test_pending_deletion_ui.py:437-468) | B 선택 | 선택 직후 details에 금지 부분문자열 없음(WAIT, M24); settle 뒤 details == SAFE 정확 일치, "녹음 상태:" 없음; AI 패널 P-b 초기화: 비활성, panel.session_id None, 표·요약·versions에 A 내용 없음(M4); excepthook 0; 저장소 hash 불변; 컨트롤 IDLE; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M4 / M4 |
| GSP01B-Q1-A | A | 세션 A(정상, AI 내용)·B, D=A(녹음 중(ACTIVE)). A 선택 정상 표시 → READY 단언 → 실제 deletion-journal .tmp- 잔여 생성(G05-UI-0057 기법, test_pending_deletion_ui.py:437-468) | B 선택 | 선택 직후 details에 금지 부분문자열 없음(WAIT, M24); settle 뒤 details == SAFE 정확 일치, "녹음 상태:" 없음; AI 패널 P-b 초기화: 비활성, panel.session_id None, 표·요약·versions에 A 내용 없음(M4); excepthook 0; 저장소 hash 불변; 컨트롤 LIVE(메모리 ACTIVE, 읽기 0) [추론: OBS1-FIX RM-01 규칙]; P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M4 / M4 |
| GSP01B-Q1-E | E | 세션 A(정상, AI 내용)·B, D=E(끝난 뒤 session_id 유지(ENDED, DB FINALIZED)). A 선택 정상 표시 → READY 단언 → 실제 deletion-journal .tmp- 잔여 생성(G05-UI-0057 기법, test_pending_deletion_ui.py:437-468) | B 선택 | 선택 직후 details에 금지 부분문자열 없음(WAIT, M24); settle 뒤 details == SAFE 정확 일치, "녹음 상태:" 없음; AI 패널 P-b 초기화: 비활성, panel.session_id None, 표·요약·versions에 A 내용 없음(M4); excepthook 0; 저장소 hash 불변; 컨트롤 LIVE_OR_UNKNOWN(r4 cases.md:178); P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | M3, M4 / M4 |
| GSP01B-Q2-N | N | 세션 A(정상, AI 내용)·B, D=N(녹음 객체 없음). A 선택 정상 표시 → READY 단언 → 실제 deletion-journal .tmp- 잔여 생성(G05-UI-0057 기법, test_pending_deletion_ui.py:437-468) | B 선택 → timer.stop() 뒤 _tick() 3회 | 선택 직후 details에 금지 부분문자열 없음(WAIT, M24); settle 뒤 details == SAFE 정확 일치, "녹음 상태:" 없음; AI 패널 P-b 초기화: 비활성, panel.session_id None, 표·요약·versions에 A 내용 없음(M4); excepthook 0; 저장소 hash 불변; 컨트롤 IDLE; 매 tick excepthook 0(ai_bridge.tick의 panel.load(B) 실패와 D=A·E의 chunks 실패 격리) [추론]; 매 tick 장치·저장 alert·indicator·미터·삭제 대기 갱신(O-f) [추론]; _tick() 3회 동안 details == SAFE 유지(U7); P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | — / M4 |
| GSP01B-Q2-A | A | 세션 A(정상, AI 내용)·B, D=A(녹음 중(ACTIVE)). A 선택 정상 표시 → READY 단언 → 실제 deletion-journal .tmp- 잔여 생성(G05-UI-0057 기법, test_pending_deletion_ui.py:437-468) | B 선택 → timer.stop() 뒤 _tick() 3회 | 선택 직후 details에 금지 부분문자열 없음(WAIT, M24); settle 뒤 details == SAFE 정확 일치, "녹음 상태:" 없음; AI 패널 P-b 초기화: 비활성, panel.session_id None, 표·요약·versions에 A 내용 없음(M4); excepthook 0; 저장소 hash 불변; 컨트롤 LIVE(메모리 ACTIVE, 읽기 0) [추론: OBS1-FIX RM-01 규칙]; 매 tick excepthook 0(ai_bridge.tick의 panel.load(B) 실패와 D=A·E의 chunks 실패 격리) [추론]; 매 tick 장치·저장 alert·indicator·미터·삭제 대기 갱신(O-f) [추론]; _tick() 3회 동안 details == SAFE 유지(U7); P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | — / M4 |
| GSP01B-Q2-E | E | 세션 A(정상, AI 내용)·B, D=E(끝난 뒤 session_id 유지(ENDED, DB FINALIZED)). A 선택 정상 표시 → READY 단언 → 실제 deletion-journal .tmp- 잔여 생성(G05-UI-0057 기법, test_pending_deletion_ui.py:437-468) | B 선택 → timer.stop() 뒤 _tick() 3회 | 선택 직후 details에 금지 부분문자열 없음(WAIT, M24); settle 뒤 details == SAFE 정확 일치, "녹음 상태:" 없음; AI 패널 P-b 초기화: 비활성, panel.session_id None, 표·요약·versions에 A 내용 없음(M4); excepthook 0; 저장소 hash 불변; 컨트롤 LIVE_OR_UNKNOWN(r4 cases.md:178); 매 tick excepthook 0(ai_bridge.tick의 panel.load(B) 실패와 D=A·E의 chunks 실패 격리) [추론]; 매 tick 장치·저장 alert·indicator·미터·삭제 대기 갱신(O-f) [추론]; _tick() 3회 동안 details == SAFE 유지(U7); P-b 초기화 행이면 요약 후보 콤보 비움(r2) | FAIL-D | — / M4 |
| GSP01B-Q3-N | N | Q1-N 상태(B 실패 표시) | 손상 제거 → 명시 새로고침 → 감사 끝 → READY 재단언 → B 정상 표시까지 settle | details는 B 정상 상세(O-h, research/readmodel.md:309): "세션: B", "녹음 상태:" 포함; AI 패널 B로 활성; C-R1 부가 권고: 선택 slot이 직접 부르는 GUI thread get_session·chunks·capture_health 0(r2 research/unit-b.md:230-236); 컨트롤 IDLE; excepthook 0 | COND | — / — |
| GSP01B-Q3-E | E | Q1-E 상태(B 실패 표시) | 손상 제거 → 명시 새로고침 → 감사 끝 → READY 재단언 → B 정상 표시까지 settle | details는 B 정상 상세(O-h, research/readmodel.md:309): "세션: B", "녹음 상태:" 포함; AI 패널 B로 활성; C-R1 부가 권고: 선택 slot이 직접 부르는 GUI thread get_session·chunks·capture_health 0(r2 research/unit-b.md:230-236); 컨트롤 IDLE(r4 cases.md:179); excepthook 0 | COND | — / — |
| GSP01B-Q4-resB-resC-late-ok | N | D=N [추론], 세션 A·B·C 정상(late-fail은 B worker 읽기 실패: 주입 권고, rows.md §6 U8). 감사·settle 끝, _history_needs_refresh is False | A 정상 → B 선택(선택 worker 함수 안 barrier로 보류) → C 선택(비동기) → B 해제 → C 결과 전 관측 → C 결과 적용 | B 해제·적용 직후 details == WAIT(C의 대기 문구), B 내용·B 실패 문구(SAFE) 없음; 최종 details = C 정상 상세; 선택 읽기 task 사이의 실행 순서 기록 == 제출 순서(감사·inventory·pending 제외); C 선택 직후 금지 부분문자열 없음(M24); C-R1 부가 권고(r2 research/unit-b.md:236); excepthook 0 | FAIL-D | M8 / M8, M24 |
| GSP01B-Q4-resB-resC-late-fail | N | D=N. A·B·C 정상. B의 worker get_session에 X1 1회 주입(U8). 감사·settle 끝, _history_needs_refresh False | A 정상 → B 선택(선택 worker 함수 안 barrier로 보류) → C 선택(비동기) → B 해제 → C 결과 전 관측 → C 결과 적용 | B 해제·적용 직후 details == WAIT(C의 대기 문구), B 내용·B 실패 문구(SAFE) 없음; 최종 details = C 정상 상세; 선택 읽기 task 사이의 실행 순서 기록 == 제출 순서(감사·inventory·pending 제외); C 선택 직후 금지 부분문자열 없음(M24); C-R1 부가 권고(r2 research/unit-b.md:236); excepthook 0 | FAIL-D | M8 / M8, M24 |
| GSP01B-Q4S-directory-only-late-ok | N | D=N [추론], A·B 정상, C는 inventory DIRECTORY_ONLY 항목. 감사·settle 끝 | A → B(보류) → C 선택(DIRECTORY_ONLY 동기 표시) → B 해제·적용(B 성공) | B 해제·적용 뒤 details == C 선택 직후 관측값(U5); AI 패널 비활성 유지; B 결과 적용 0; excepthook 0 | FAIL-S | M8 / M8 |
| GSP01B-Q4S-directory-only-late-fail | N | D=N. A·B 정상, C는 DIRECTORY_ONLY. B의 worker get_session에 X1 1회 주입(U8). 감사·settle 끝 | A → B(보류) → C 선택(DIRECTORY_ONLY 동기 표시) → B 해제·적용(B 실패) | B 해제·적용 뒤 details == C 선택 직후 관측값(U5); AI 패널 비활성 유지; B 결과 적용 0; excepthook 0 | FAIL-S | M8 / M8 |
| GSP01B-Q7-inventory | None | 실제 .tmp- 손상(예외 행). inventory 요청 합치기 대기 1개 이상 | inventory complete 처리 중 실패 → 다음 합친 요청 | 실제 잔여 중 요청 진행 + 새 요청 추가 → settle 뒤 로딩 고착 0, 합친 최신 요청 실행(U6); excepthook 0 | PASS | — / — |
| GSP01B-Q7-pending | None | 실제 .tmp- 손상(예외 행). pending 요청 합치기 대기 1개 이상 | pending complete 처리 중 실패 → 다음 합친 요청 | 실제 잔여 중 요청 진행 + 새 요청 추가 → settle 뒤 로딩 고착 0, 합친 최신 요청 실행(U6); excepthook 0 | PASS | — / — |
| GSP01B-Q8-track-health-detail | N | D=N [추론], A·B 정상(B에 건강 이력). 감사·settle 끝 | A 정착 → B 선택(선택 읽기 B 보류) → show_track_health_details() → 건강 done 적용 → B 해제·적용 | 최종 details = 건강 결과(꼬리 문구 중 fixture에 맞는 것 포함); "녹음 상태:"·"확정 청크:" 없음; AI 패널 B; excepthook 0 | FAIL-S | — / M21, M23 |
| GSP01B-Q8-review-details-recover | N | D=N [추론], B는 복구 가능(INTERRUPTED 등). 감사·settle 끝 | B 선택(읽기 v0 보류) → recover_selected() → done(내부 refresh_sessions가 v1 요청 뒤 review 설정) → v0 해제 → v1 적용 | 최종 details = 복구 결과 문구; v0 결과 버림, "녹음 상태:" 없음; excepthook 0 | FAIL-S | M8 / M23 |
| GSP01B-Q8-review-details-finalize | N | D=N [추론], B는 확정 가능. 감사·settle 끝 | B 선택(읽기 v0 보류) → finalize_selected()(확인 승인 주입) → done(내부 refresh_sessions가 v1 요청 뒤 review 설정) → v0 해제 → v1 적용 | 최종 details = 확정 결과 문구; v0 결과 버림, "녹음 상태:" 없음; excepthook 0 | FAIL-S | M8 / M23 |
| GSP01B-QG-closing-requested | N | D=N [추론], A·B. 감사·settle 끝 | B 선택(선택 읽기 보류) → 닫기 요청(_closing_requested) → 결과 도착(해제는 파괴 전 또는 다른 thread timer, r2 research/unit-b.md:98-101) | 결과 적용 0; excepthook 0; stderr의 "Internal C++ object already deleted" 0 | FAIL-S | — / — |
| GSP01B-QG-destroyed | N | D=N [추론], A·B. 감사·settle 끝 | B 선택(선택 읽기 보류) → 창 파괴 → 결과 도착(해제는 파괴 전 또는 다른 thread timer, r2 research/unit-b.md:98-101) | 결과 적용 0; excepthook 0; stderr의 "Internal C++ object already deleted" 0 | FAIL-S | — / M20 |
| GSP01B-Q1S-same-selection-failure | E(변형: 선택 대상 = 끝난 녹음 세션 자신, r3) | D=E 변형. 실제 녹음·정지로 FINALIZED가 된 세션 A를 정상 표시 → SQLite에서 A의 `chunks.descriptor` 행을 `{`로 손상(r3, GPB-R1-04; `chunks`가 `ValidationError('Invalid JSON')`, inventory 표시 0, 영수증 READY 유지) | 새로고침(선택 불변) | 대기 문구 없이 details == SAFE; "녹음 상태:" 없음; AI 패널 비활성 + 내용 유지(GD-25 같은 선택); excepthook 0 | PASS | M3 / M3, M10 |
| GSP01B-Q9-stop-while-selection-read-pending | A | D=A 녹음 중. 감사·settle 끝 | 선택 읽기 보류(선택 worker 함수 안 barrier, Library.get_session 전체에 걸지 않음) → 정지 클릭 | 정지 dispatch·완료; busy False; 선택 읽기가 제어 pool을 막지 않음(M23); excepthook 0 | FAIL-S | — / M23 |
| GSP01B-L01 | N | 48 kHz(L04는 system 44.1 kHz 추가), DesktopRecorder + ControlledSource, 실제 MainWindow, timer.stop() 뒤 _tick() 직접 호출(research/readmodel.md:182-186) | 창만 연다 | captured.text() == 기대 리터럴(정확 일치); captured.accessibleName() == 접근성 이름 | PASS | — / — |
| GSP01B-L02 | A | 48 kHz(L04는 system 44.1 kHz 추가), DesktopRecorder + ControlledSource, 실제 MainWindow, timer.stop() 뒤 _tick() 직접 호출(research/readmodel.md:182-186) | mic 48k 시작, 수락 0 → 비busy tick | captured.text() == 기대 리터럴(정확 일치) | PASS | — / — |
| GSP01B-L03 | A | 48 kHz(L04는 system 44.1 kHz 추가), DesktopRecorder + ControlledSource, 실제 MainWindow, timer.stop() 뒤 _tick() 직접 호출(research/readmodel.md:182-186) | mic 480×3 수락, 큰 chunk_frames로 봉인 전 → tick | captured.text() == 기대 리터럴(정확 일치); 시험이 읽은 library.chunks frame 합 0(저장 확정과 별개) | PASS | — / — |
| GSP01B-L04 | A | 48 kHz(L04는 system 44.1 kHz 추가), DesktopRecorder + ControlledSource, 실제 MainWindow, timer.stop() 뒤 _tick() 직접 호출(research/readmodel.md:182-186) | mic 48k 1440 + system 44.1k 882(441×2) → tick. 44.1 kHz source는 새 모듈 지역(eval R8) | captured.text() == 기대 리터럴(정확 일치) | PASS | — / — |
| GSP01B-L05 | A | 48 kHz(L04는 system 44.1 kHz 추가), DesktopRecorder + ControlledSource, 실제 MainWindow, timer.stop() 뒤 _tick() 직접 호출(research/readmodel.md:182-186) | L03 → pause(E1 1440 봉인) → resume → 480×2 → 비busy tick | captured.text() == 기대 리터럴(정확 일치) | PASS | M11 / M11 |
| GSP01B-L06 | A | 48 kHz(L04는 system 44.1 kHz 추가), DesktopRecorder + ControlledSource, 실제 MainWindow, timer.stop() 뒤 _tick() 직접 호출(research/readmodel.md:182-186) | L05 → busy=True → tick | captured.text() == 기대 리터럴(정확 일치) | FAIL-D | M11 / M11, M19 |
| GSP01B-L07 | E | 48 kHz(L04는 system 44.1 kHz 추가), DesktopRecorder + ControlledSource, 실제 MainWindow, timer.stop() 뒤 _tick() 직접 호출(research/readmodel.md:182-186) | L05 → stop → tick | captured.text() == 기대 리터럴(정확 일치) | PASS | — / M11 |
| GSP01B-L08 | A | 48 kHz(L04는 system 44.1 kHz 추가), DesktopRecorder + ControlledSource, 실제 MainWindow, timer.stop() 뒤 _tick() 직접 호출(research/readmodel.md:182-186) | 480 수락 → 봉인 실패 주입(ChunkWriter.seal OSError, G05-FIX2-0002 방식) → tick | captured.text() == 기대 리터럴(정확 일치); indicator == 저장 실패 tick 문구; warning == 저장 실패 alert 문구; "REC" not in indicator; 봉인 합 0 | PASS | M15 / M15 |
| GSP01B-L09 | A | 48 kHz(L04는 system 44.1 kHz 추가), DesktopRecorder + ControlledSource, 실제 MainWindow, timer.stop() 뒤 _tick() 직접 호출(research/readmodel.md:182-186) | L08에서 tick 없이 _show_capture_status()만 | indicator == 저장 실패 capture_status 문구 | PASS | M15 / — |
| GSP01B-L10 | A | 48 kHz(L04는 system 44.1 kHz 추가), DesktopRecorder + ControlledSource, 실제 MainWindow, timer.stop() 뒤 _tick() 직접 호출(research/readmodel.md:182-186) | 1 frame 수락 → tick | captured.text() == 기대 리터럴(정확 일치) | PASS | — / — |
| GSP01B-L11 | A | L05·L06과 같은 준비(봉인 0.03 + 현재 epoch 0.02). busy 동안 480 frame 추가 수락 | busy tick | captured == `수락된 오디오 (저장 확정과 별개): mic 0.06초`(캐시 0.03 + 메모리 0.03); M19(busy 때 previous 0)면 0.03, M11이면 다른 값 | FAIL-D | M11 / M11, M19 |
| GSP01B-L12 | N | 48 kHz(L04는 system 44.1 kHz 추가), DesktopRecorder + ControlledSource, 실제 MainWindow, timer.stop() 뒤 _tick() 직접 호출(research/readmodel.md:182-186) | L05 → 현재 녹음 세션 삭제(recorder.recording=None) → tick | captured.text() == 기대 리터럴(정확 일치) | FAIL-D | — / M18 |
| GSP01B-L13 | A | 정지 뒤 새 녹음(새 key), 이전 녹음의 캐시가 남은 상태. busy 동안 480 수락 | busy tick | captured == `수락된 오디오 (저장 확정과 별개): mic 0.01초`; M17(key 비교 제거)이면 0.04 | PASS | — / M17 |
| GSP01B-C16P-sf0-ack0-fail0 | P | CaptureProgress(control_mode="PAUSED", storage_failed=False, ack_pending=False, failure=False) | capture_status(facts) 호출(창 없음) | 반환값 == 손 우선순위 표 리터럴(storage_failed > ack_pending > failure > PAUSED) | PASS | MC-1, MC-2 / MC-1 |
| GSP01B-C16P-sf0-ack0-fail1 | P | CaptureProgress(control_mode="PAUSED", storage_failed=False, ack_pending=False, failure=True) | capture_status(facts) 호출(창 없음) | 반환값 == 손 우선순위 표 리터럴(storage_failed > ack_pending > failure > PAUSED) | PASS | MC-2 / MC-2 |
| GSP01B-C16P-sf0-ack1-fail0 | P | CaptureProgress(control_mode="PAUSED", storage_failed=False, ack_pending=True, failure=False) | capture_status(facts) 호출(창 없음) | 반환값 == 손 우선순위 표 리터럴(storage_failed > ack_pending > failure > PAUSED) | PASS | MC-2 / MC-2 |
| GSP01B-C16P-sf0-ack1-fail1 | P | CaptureProgress(control_mode="PAUSED", storage_failed=False, ack_pending=True, failure=True) | capture_status(facts) 호출(창 없음) | 반환값 == 손 우선순위 표 리터럴(storage_failed > ack_pending > failure > PAUSED) | PASS | MC-2 / MC-2 |
| GSP01B-C16P-sf1-ack0-fail0 | P | CaptureProgress(control_mode="PAUSED", storage_failed=True, ack_pending=False, failure=False) | capture_status(facts) 호출(창 없음) | 반환값 == 손 우선순위 표 리터럴(storage_failed > ack_pending > failure > PAUSED) | PASS | MC-2 / MC-2 |
| GSP01B-C16P-sf1-ack0-fail1 | P | CaptureProgress(control_mode="PAUSED", storage_failed=True, ack_pending=False, failure=True) | capture_status(facts) 호출(창 없음) | 반환값 == 손 우선순위 표 리터럴(storage_failed > ack_pending > failure > PAUSED) | PASS | MC-2 / MC-2 |
| GSP01B-C16P-sf1-ack1-fail0 | P | CaptureProgress(control_mode="PAUSED", storage_failed=True, ack_pending=True, failure=False) | capture_status(facts) 호출(창 없음) | 반환값 == 손 우선순위 표 리터럴(storage_failed > ack_pending > failure > PAUSED) | PASS | MC-2 / MC-2 |
| GSP01B-C16P-sf1-ack1-fail1 | P | CaptureProgress(control_mode="PAUSED", storage_failed=True, ack_pending=True, failure=True) | capture_status(facts) 호출(창 없음) | 반환값 == 손 우선순위 표 리터럴(storage_failed > ack_pending > failure > PAUSED) | PASS | MC-2 / MC-2 |
| GSP01B-C16W-after-pause | P | 실제 MainWindow + DesktopRecorder(fake source), 사용자 일시정지(절전 아님) | 실제 창 D=A → 일시정지 클릭 → pause_resume done 직후 관측 | indicator == PAUSED 문구; excepthook 0 | PASS | MC-1 / MC-1 |
| GSP01B-C16W-next-tick | P | 실제 MainWindow + DesktopRecorder(fake source), 사용자 일시정지(절전 아님) | 일시정지 완료 → timer.stop() 뒤 _tick() 1회 → 관측 | indicator == PAUSED 문구; excepthook 0 | PASS | MC-1 / MC-1 |
| GSP01B-C16W-after-resume | A | 실제 MainWindow + DesktopRecorder(fake source), 사용자 일시정지(절전 아님) | 일시정지 완료 → 재개 클릭 → done 뒤 관측 | indicator에 PAUSED 문구 없음; excepthook 0 | PASS | — / — |
| GSP01B-Q10-superseded-same-selection-failure | N | D=N, 세션 A 정상 표시·감사 settle 뒤(`_history_needs_refresh is False`). A의 첫 worker 선택 읽기를 Hold로 보류하고, 그 읽기의 `chunks`(호출자 `_read_selection`, 세션 A, worker)에 X4를 1회 주입한다 | 같은 선택 재렌더 `_session_selected()` 1회(읽기 1, 보류) → 다시 1회(읽기 2, 최신, 읽기 1 뒤에 대기) → 보류 해제(읽기 1 실패, 읽기 2 성공) → settle | 최종 details가 `세션: A\n녹음 상태: CREATED\n`로 시작; AI 패널 활성, panel.session_id == A, A 내용 유지; details 기록에 SAFE 0, WAIT 0(밀려난 실패는 적용되지 않음); A 읽기 순서 [A, A], 주입 지점 도달 1회 이상; C-R1 GUI 직접 선택 읽기 0; excepthook 0 | FAIL-S | M22 / M8, M22 |

- **BASE 예상 집계:** COND 2, FAIL-D 57, FAIL-S 9, PASS 26.

## 6. 변이(필수 9 + X1 대응 2, 선택 실행)

정의는 계약 `r4/cases.md` b.4 표를 따른다. 위치는 후보 코드에서 다시 고정한다(r1 `work/mutants_b.py`, r2 `work/mutants_b2.py`).

| 변이 | 정의(단일 지점) | 검출 행 |
|---|---|---|
| MC-1 | `app/status.py:38` PAUSED 문구에서 " · 중단 구간은 복원되지 않습니다"를 지운다 | C16P-sf0-ack0-fail0, C16W-after-pause, C16W-next-tick |
| MC-2 | `app/status.py`의 PAUSED 분기를 첫 분기(storage_failed 앞)로 올린다 | C16P 플래그 참 7행 |
| M3 | 비동기 선택 읽기 실패 적용 분기에서 SAFE setPlainText를 지운다 | T1-R2·R3·R5(27), Q1S(r3 실제 손상에서도 검출). **Q1(3)은 검출하지 않는다**: 후보의 Q1은 동기 load 실패 경로라 비동기 분기를 지나지 않는다(r2 실측) |
| M4 | 동기 `ai_bridge.selection` guard 실패 분기에서 패널 초기화를 지운다(`reset=False`) | T1-R4(4), Q1(3), 추가로 Q2(3). r3b: R4 주입을 main.py 호출 지점(`ai_bridge.selection`)으로 옮긴 뒤에도 같은 10행이다 |
| M5 | 안전 실패 상수(X1과 공유하는 `_SAFE_READ_ERRORS`)에서 `sqlite3.Error`를 뺀다(1 span) | T1-R4-X7, R8-X7, R9-X7(A·P) |
| M6 | X1으로 대응(XT2). GS-P01b 하네스에서는 실행하지 않는다 | — |
| M7 | X1으로 대응(XT5·XT3). 같다 | — |
| M8 | 비동기 선택 결과 적용의 세대·선택 비교 줄을 지운다 | Q4(2), Q4S(2), r3 Q10. **Q8-review-details(2)는 검출하지 않는다**: 늦은 v0 결과는 C-R1d의 쓰기 계수 검사가 먼저 버린다(r2 실측, 이중 방어) |
| M10 | worker가 읽기 실패 대신 빈 chunks·정상 상세 DTO를 돌려준다 | T1-R2·R3·R5(27), 추가로 Q1S |
| M11 | captured의 epoch 비교 `!=`를 `==`로 뒤집는다 | L05, L06, L11(busy 판), 추가로 L07 |
| M15 | 저장 실패 indicator 문구를 다른 리터럴로 바꾼다 | L08. L09는 다른 indicator 문구(종료 확인 필요)를 단언하므로 검출하지 않는다 |

- **선택 실행(GD-22a 권고 후보와 계약 선택):** M17(캐시 key 비교 제거 → L13), M18(녹음 소멸 때 초기화 생략 → L12), M19(busy·실패 때 previous 0 → L06·L11), M20(닫기·파괴 guard 제거 → QG), M21(명시 상세 우선 제거 → Q8), M22(세대를 선택 변경 때만 증가 → Q8 복구·확정), M23(선택 읽기를 제어 pool에 제출 → Q9), M24(대기 문구 생략 → Q1·Q4). M6b는 X1 XT1로 대응한다.
- **선택 실행 결과(r2 실측):** M17 → L13, M18 → L12, M19 → L06·L11, M20 → QG-destroyed(QG-closing은 closeEvent의 세대 증가로 동치), M21 → Q8-track-health, M23 → Q9(그리고 Q8 3행), M24 → Q4(2)(그리고 R2·R3·R5). **M22(r2 실측 SURVIVED)는 동치가 아니었다(GPB-R1-01).** 같은 선택의 읽기 2개(진행 중 1개는 1회 실패, 최신 1개는 성공)에서 M22는 밀려난 실패를 적용해 SAFE와 비활성 패널을 남긴다. 뒤이은 성공은 details만 쓰고 패널을 켜지 않으므로 최종 상태가 "정상 상세 + 비활성 패널"이 된다. r3의 Q10 행이 이를 잡는다(§8).
- **판정 규칙:** 정상본 PASS, 변이 적용본에서 목표 행의 목표 단언 FAIL이면 KILLED다. 수집·import 오류만 난 경우는 세지 않는다. 변이는 소유 사본에서 하나씩 적용하고, 치환이 정확히 1회인지 단언한다.

## 7. 제외·미검증

**알려진 잔여(r3, decisions-r4):**
- **DEF-GS01-15a(S3):** busy 중 재개로 epoch가 바뀌면 수락 오디오가 0.00부터 다시 센다. BASE와 같고 L14는 없다. 이후 main.py 단위에서 다시 본다.
- **DEF-GS01-R9S(S3, GPB-R1-05):** `pause_resume`의 읽기가 실패하고 메모리 mode가 {PAUSED, ACTIVE, STARTING} 밖(ENDED·STOPPING)이면 안내 없이 return한다. OBS1 fail-open이 그 상태에서 일시정지 버튼을 열기 때문에 사용자가 누를 수 있다. 제품은 바꾸지 않고, GS-P01c 결과 영역 작업이나 그 뒤에 다시 본다.
- **C-R1d 부작용(GPB-R1-06):** 바뀐 선택의 읽기가 대기 중일 때 다른 경로(예: ai_bridge `:653-654`의 안내 덧붙이기)가 details에 쓰면, 다음 재렌더까지 `WAIT + 안내`가 남는다. 대기 중 선택이 None이 되면 WAIT가 남을 수 있다(추론). BASE는 그때 삭제된 세션 상세를 남기므로 회귀는 아니다. 제품은 바꾸지 않는다.


- 계약 b.3 "제외와 사유"를 따른다(비동기 C→B 역순, `inspection_error` × Q4S, X8 `Library is closed`, R3·R4·R5 × D≠N, L14, key에서 session_id만 뺀 변이, G01BR-16(b)).
- Q1S는 r3에서 실제 손상 형(FINALIZED 세션의 `chunks.descriptor` = `{`)으로 바꿨다(§2).
- R9의 "안전 문구"는 만들지 않았다(§2 U3).
- 실제 GUI 클릭, 창 모드 stderr(QG의 C++ 메시지는 stderr capture로 대신 본다), Windows 실장비는 실행하지 않는다.

## 8. 실행 결과(작성자 실행)

### r3(root r37, decisions-r4)

- **사본(작성자 검증):** `r3/run/cand-lf` = 2b8275a + X1 후보 3파일 + main.py `89feac97…`(r2와 같음) + r3 시험 2개. `r3/run/mut` = 같은 구성의 변이 전용 사본.
- **시험:** `test_gsp01b_safe_reads_ui.py` `cc50dae2…`(1673줄, 수집 94), `test_track_health_ui.py` `7517453b…`(314줄, GD-27 성공 단언 1줄).
- **후보:** 하위 에이전트 LF `sa3-cand-lf-1·2` 각 94/94, CRLF `sa3-cand-crlf-1` 94/94, track_health LF·CRLF 각 43/43, 표본 5 모듈 207/207(`sa3-cand-sample`). 이 세션이 다시 돌린 `r3-cand-lf`(새 모듈 + track_health)는 137/137이다.
- **BASE(`sa3-base-1`):** 68 FAIL / 26 PASS. 기존 93행은 r2 `sa2-base-1`과 행별 결과가 같다. Q10은 FAIL-S(BASE에 비동기 선택 읽기 worker가 없음), Q1S 실제 손상은 PASS(예상과 같음), R4 4행은 새 주입 위치에서도 FAIL이다.
- **변이(`r3/work/mutants_b3.py`, b2와 정의 같음, status.py 원본만 `git show 2b8275a`로 고정; 실측 `r3/work/measured-r3.json`):** 필수 9 모두 KILLED. MC-1 3, MC-2 7, M3 28, M4 10, M5 4, M8 5(r2 4 + Q10), M10 28, M11 4, M15 1행. **M22 KILLED(Q10 1행).** 복원 hash는 후보와 같다. 선택 M17~M21·M23·M24는 r3에서 다시 돌리지 않았다(§5 실측 열은 r2 값).
- **정적:** 두 시험 ruff check·format PASS. main.py는 r2와 bytes가 같다.

### r2

r1(BASE `6a69f8c`, 120행) 실행 기록은 `build/gs-p01b/runs/sa-*`와 `checkpoint.md` 갱신 7에 있다. 아래는 r2다.

- **사본:**
  - `run/base2-lf`: 2b8275a + X1 3파일
  - `run/cand2-lf`: + r2 main.py `89feac97…`, GD-27 `test_track_health_ui.py` `9c09cf42…`, 시험 `9218aefc…`
  - `run/cand2-crlf`: autocrlf=true archive + 같은 파일 CRLF, .py 242/242
  - `run/mut2`: 변이 전용
- **실행기:** `work/run.sh`. 메모리 L34 기준으로 거부한다.
- **후보:** LF `sa2-cand-1~3` 각 93/93(25.7~29.2초), CRLF `sa2-crlf-1` 93/93. 하위 에이전트가 실행했고, 이 세션이 junit을 다시 집계했다. 수집 ID 집합은 §5의 93 ID와 같다.
- **새 BASE(`sa2-base-1`):** 67 FAIL / 26 PASS다. §5 BASE 예상과 모두 일치하며, COND 2행(Q3)은 C-R1 단언으로 FAIL이다.
  - X1 때문에 Q2의 tick 관련 단언은 BASE에서도 통과한다. P-b와 C-R1 단언으로 여전히 FAIL이다.
  - L13은 새 정의로 BASE PASS(회귀 방지)다. L11은 BASE에서 0.03(busy 때 previous 0)이라 FAIL이다.
- **변이(`work/mutants_b2.py` `ae845553…`, `runs/mutation2-summary.json`):** 필수 **9/9 KILLED**, 선택 8 중 7 KILLED(M22 SURVIVED, §6). 수집 오류는 0이고, 복원 hash는 후보와 같다.
  - M6·M7·M6b는 X1 XT2·XT5·XT1로 대응한다(§3.1, X1 실측 KILLED).
- **정적:** ruff check·format PASS(main.py, 새 시험, GD-27 시험), mypy(`src/recoryn scripts packaging`) 100 files 오류 0.
- **관련 tests/ui·integration 모듈 LF·CRLF(`runs/reg2-*`, 하위 에이전트 실행):** 28 모듈 LF 3419/3419, CRLF 3419/3419.
- **HEAVY:** `test_basis_a11y_ui`(1254)는 작성자가 실행하지 않았다. root 큐에 들어갔다(decisions-r3). 결과는 이 문서 작성 시점에 받지 않았다.
