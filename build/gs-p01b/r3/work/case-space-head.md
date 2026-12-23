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
| U4 C16P 플래그 문구 | BASE `app/status.py` 32·34의 리터럴을 손으로 옮긴다: `종료 확인 대기 · 일부 원본 보존`, `장치 오류 · 일부 원본 보존 · 상태 확인 필요`. storage_failed는 30행이다 | 회귀 방지 행이다. 제품 함수를 호출해 기대를 만들지 않는다 |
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
  - X5 Content 전용 오류(R4·R6 주입 지점의 `ContentStore` 읽기에서 `ValidationError("CONTENT_REVISION_INTEGRITY")`)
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
