RESEARCH_READMODEL: DONE

# GS-P01 조사 — G-P05b R2-O2(안전한 선택 read model)·G01BR-12 잔여(수락 시간 label)

- 기준: HEAD `cf1e561`(작업 트리 src/tests = HEAD). 작성: 읽기 전용 조사 하위 에이전트. 쓰기는 이 파일 하나뿐이다.
- 방법: 정적 읽기만 했다. pytest와 probe는 실행하지 않았다. 행 번호는 모두 HEAD 기준이다.
- 근거 표기:
  - **[확인]**: 이 조사에서 소스·문서 행을 직접 읽었다.
  - **[재감사 증거]**: `build/gs-p01-reaudit/evidence/`의 비정본 probe 관측값이다(`probe-probe-head.json`, 로그). 이 조사는 JSON 원문만 다시 읽었다.
  - **[추론]**: 코드 흐름에서 끌어낸 판단이다. 실행으로 재현하지 않았다.
- 범위: R2-O2와 G01BR-12 잔여만 다룬다. G02B-01, G05R-07, R2-O1, G01BR-16은 다루지 않는다. 다만 R2-O1의 alert 우선 규칙과 맞닿는 곳은 표시한다.

---

## 1. UI thread에서 Library/Content를 동기로 읽는 지점

### 1.1 예외 동치류(아래 표의 X 코드)

| X | 예외 | 발생 근거(파일:행) | `except (KeyError, ValueError, OSError)`(main.py:777)로 잡히는가 |
|---|---|---|---|
| X1 | `ValidationError('DELETION_HISTORY_UNAVAILABLE')` | `library.py:1124-1139` `_live`가 `_writer_intent`(:1005-1041)의 ValueError·OSError·sqlite3.Error를 이 코드로 바꾼다. `.tmp-` 항목이 있으면 `_writer_names`(:1043-1059)가 "Incomplete deletion intent"를 낸다 [확인]. 재현 trace: `library.py:1286 > :1137` [재감사 증거] | 예(ValidationError ⊂ ValueError, `domain/__init__.py:25`) |
| X2 | `StateConflict('Session has a deletion intent')` | `library.py:1138-1139` [확인] | 예(`domain/__init__.py:29`) |
| X3 | `KeyError(session_id)` | `library.py:1290-1291`, catalog 행 없음 [확인] | 예 |
| X4 | 그 밖의 `ValidationError`: 손상 JSON "Invalid JSON", 손상 descriptor | `_safe.py:73-87` `strict_json`. `library.py:1853`이 `capture_health` 열을 파싱한다. `chunks.py:74-90` descriptor 검증 [확인] | 예 |
| X5 | Content 전용 오류: `StateConflict('CONTENT_SESSION_DELETED'/'CONTENT_SESSION_MISSING'/'CONTENT_STORE_CLOSED')`, `ValidationError('UNSUPPORTED_CONTENT_LIBRARY_SCHEMA')` | `content/store.py:364-382`, `:330-336` [확인] | 예 |
| X6 | raw `OSError`(예: PermissionError) | `library.py:789-793` `_db` → `_safe.check_path`(:114-131)의 `lstat()`. FileNotFoundError 말고는 감싸지 않는다 [확인] | 예 |
| X7 | raw `sqlite3.Error` | `get_session`의 SELECT(library.py:1287-1289), `_chunk_rows`(:1700-1707), `capture_health`의 SELECT(:1838-1849)는 감싸지 않는다 [확인] | **아니오**. 같은 파일 `_observe_pending`(main.py:1066)은 sqlite3.Error를 잡는다. 선례가 엇갈린다 [확인] |
| X8 | `ValueError('Library is closed')` | `library.py:790-791` [확인] | 예. 닫기 뒤에만 나므로 범위 밖으로 제안한다 |

### 1.2 읽기 지점 목록

조건 메모: `recorder.session_id`는 `recorder.recording`이 있는 동안 계속 남는다. stop 뒤에도 그대로다(`app/desktop.py:105-107`). None으로 되돌리는 곳은 확정(main.py:943-944), 삭제(:1017-1021), 재시도(:1259-1261) 경로뿐이다 [확인].

| ID | 위치 | 호출 경로·트리거 | 읽기 API | 가능한 X | 현재 처리 | 실패 시 남는 표시·부수효과 | 등급 |
|---|---|---|---|---|---|---|---|
| R1 | `main.py:486-492` `_update_controls`, `:489` | 호출처 7곳: `:412` `_build`, `:460` operation 시작(busy=True 직후), `:469` success, `:479` failure, `:737` `_render_sessions` 끝, `:755` `_session_selected` 앞, `:1185` `_pending_selected`. recorder.session_id가 있을 때만 읽는다 | `get_session(recorder.session_id)` | X1,X2,X3,X6,X7 | 없음 | 예외가 setEnabled보다 먼저 나므로 모든 버튼이 직전 상태로 굳는다. 호출처별 부수효과는 표 아래 R1-a~e | [확인]. `:755` 경로는 [재감사 증거]. 나머지 부수효과는 [추론] |
| R2 | `main.py:772` | 선택 slot(`:743`). currentItemChanged와 `_render_sessions :736`에서 직접 부른다 | `get_session(selected)` | X1,X2,X3,X6,X7 | 494342a의 try(`:771-782`)가 X7 말고는 잡는다. AI 패널을 끄고 details에 "세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요."를 쓴다 | R1(`:755`)이 먼저 실행된다. 그래서 녹음이 있었던 창에서는 이 try에 닿기 전에 밖으로 샌다 | [확인]·[재감사 증거] |
| R3 | `main.py:773` | 같은 slot | `chunks(selected)` | X1~X4,X6,X7 | 같은 try | 같음 | [확인] |
| R4 | `main.py:774` → `ai_bridge.py:468-474` `selection` → privacy `select_session` → `content.py:288` `load` | 같은 slot | `active_transcript`(content.py:312), `list_revisions`(:315), `selection_state`(:355). 각각 store `_live`(store.py:364-382)를 거쳐 `library.get_session`을 부른다 | X1,X2,X5,X7 | 같은 try(ValueError) | `content.py:311`이 읽기 **전에** `self.session_id = session_id`를 대입한다. 실패하면 패널은 비활성이지만 versions·표·요약에는 **이전 세션 내용**이 남는다. 실패 분기에는 `_delete_result`의 초기화 패턴(`main.py:1056-1060`: `panel.session_id=None; show_transcript(None); _show_summary(None)`)이 없다 | [확인]. 잔류는 [추론]. probe에서 tick load 실패 뒤 `ai_panel_session=="other"`가 관측됐는데 이 순서와 맞는다 [재감사 증거] |
| R5 | `main.py:794` | 같은 slot, try 밖. `:783` setEnabled(True)와 `:774` selection 뒤 | `capture_health(selected)` | X1~X4,X6,X7 | 없음 | AI 패널은 새 세션으로 켜졌는데 details는 이전 세션 그대로다. X4(`sessions.capture_health` 열 손상)는 경쟁 없이 결정적으로 생긴다 | [확인]·[추론] |
| R6 | `main.py:1418` `ai_bridge.tick()` → `ai_bridge.py:1354-1445` | 250 ms timer(`:209`) | JobStore `list_for_session`(jobs/__init__.py:577), `local_reader_active`(:412). key가 바뀌면 `panel.load`(ai_bridge.py:1391) | X1,X2,X5,X7 | 없음 | ① 그 tick의 `_tick` 나머지(`:1419-1454`)를 건너뛴다. 장치 alert, capture 상태, track health, 저장 실패 indicator·alert, captured, 미터, 삭제 대기가 모두 빠진다. ② `ai_bridge.py:1390`이 `_last_snapshot = key`를 load **전에** 대입한다. 그래서 같은 key로는 다시 시도하지 않고(1회만 실패), 패널은 반쯤 바뀐 채 남는다. ③ 녹음 객체가 없는 창에서도 생긴다 | trace `main.py:1418 > ai_bridge.py:1391 > content.py:312 > store.py:612 > :371 > library.py:1286 > :1137` [재감사 증거]. ①② [확인·추론] |
| R6b | `ai_bridge.py:1445` → `_live_tick` `:1513`, `:1544` → `_transcribe :757` | 매 tick. 조건: live_stt 체크, recorder session 있음, busy 아님 | `get_session(recorder)`, `chunks(recorder)` | X1,X2,X6,X7 | 없음 | 매 tick R6①이 일어난다. 녹음 중 저장 실패 indicator와 alert가 계속 표시되지 않는다 | [확인]·[추론] |
| R7 | `main.py:1436` | 매 tick. recorder.recording이 있고 busy가 아닐 때 | `chunks(recording.session_id)` | X1~X4,X6,X7 | 없음 | `:1447` captured, `:1448-1451` 미터, `:1452-1454` 삭제 대기 갱신이 매 tick 멈춘다. 그 앞 `:1424-1435`(상태, 건강, 저장 실패)는 갱신된다 | trace `main.py:1436 > library.py:1696 > :1286 > :1137` [재감사 증거] |
| R8 | `main.py:700` `_render_sessions` | `refresh_sessions :613`, inventory complete `:687` | `list_sessions()` | X1,X6,X7 | `except (ValueError, OSError)`(`:701`)로 빈 목록과 recovery_status 문구를 낸다. X7은 못 잡는다 | GUI가 0.46~0.8초 멈춘다(`docs/reviews/gs02-index-failure-review.md:119·125`, "GS-P01 worker read model로" 인계) | [확인] |
| R9 | `main.py:571` `pause_resume` | 일시정지·재개 버튼 | `get_session(recorder)` | X1,X2,X6,X7 | 없음 | slot 밖으로 새고 일시정지·재개가 실행되지 않는다. operation 전이라 busy가 굳지는 않는다 | [확인] |
| R10 | `main.py:895`, `:967` | 복구·확정 success 콜백 | `get_session(selected).state_version` | X1,X2,X3,X7 | 없음 | 검토 결과 details와 warning을 쓰지 않는다. `_update_controls`·`_drain_power`(`:469-470`)를 건너뛴다. busy는 이미 False다 | [확인]·[추론] |
| (참고) | `main.py:170` | 생성자 1회 | `deletion_history_status()` | — | — | 범위 밖으로 제안한다 | [확인] |

**R1 호출처별 부수효과([추론], 미재현):**

- **R1-a `:460`(operation 시작):** `:459` busy=True 다음 `:460`에서 예외가 나면 Task가 만들어지지 않는다. busy만 영구히 True로 남는다. 그 뒤로는 모든 operation이 `:457`에서 무시된다. closeEvent도 `:1465-1467`(문구 `:1466`)에서 "현재 작업의 확인을 기다린 뒤 닫아주세요."로 닫기를 거부한다.
  - closeEvent 자신의 operation(`:1498`)에서 나면 더 나쁘다. `_closing_requested=True`(`:1469`)와 central 비활성(`:1477-1479`)이 먼저 적용된 뒤 굳는다. 그러면 정지도 닫기도 할 수 없다.
  - 일시적 OSError 한 번(X1로 변환)으로도 일어날 수 있다. **S2 후보**이므로 재현이 필요하다.
- **R1-b `:469`/`:479`:** `_drain_power`를 건너뛴다. 절전 대기가 처리되지 않는다.
- **R1-c `:737`(inventory complete `:687` 경유):** `:689` `_start_inventory()`를 건너뛴다. 합쳐 둔 최신 요청이 시작되지 않고 `_inventory_loading`이 True로 굳을 수 있다. 그러면 `_finalize_allowed`는 계속 False다.
- **R1-d `:1185`(`_render_pending :1157` ← `_apply_pending :1127` ← complete `:1092` 경유):** `_show_pending_deletions`와 `_start_pending()`을 건너뛴다. `_pending_loading`이 굳을 수 있다.
- **R1-e `:755`:** 이전 세션 상세가 남는다. probe 관측값은 `details`가 "세션: s / 녹음 상태: FINALIZED …"였고 선택은 other였다 [재감사 증거].

**ai_bridge 안의 나머지 동기 읽기:** `_transcribe :757`(사용자 클릭)과 `seek`·playback(`:1278`, `:1312-1341`)은 사용자 조작 경로다. G11b 소유 파일이라 이 표에서는 R6b만 따로 적었다. content.py의 `_version_changed`(:674-676), `select_version`(:681), `_refresh_candidates`(:355)는 G-P12c(G12R-11)가 맡을 경로다(`assignments.md:532`, `g12-basis-a11y-review.md:357-365`).

---

## 2. 녹음 중 조회가 실패할 때의 컨트롤 계약

### 2.1 현재 규칙 [확인]

- `main.py:486-501`:
  - `active` = Library 상태 ∈ {RECORDING, PAUSED}
  - 녹음 버튼, 장치 콤보, 장치 버튼 = `not busy and not active`
  - 일시정지, 정지 = `not busy and active`
- 조회가 실패하면 첫 setEnabled 전에 예외가 난다. 그래서 직전 상태가 그대로 남는다. 우연히 정지 가능 상태가 유지될 수도 있지만 계약으로 보장된 것은 아니다.
- `stop_recording`(`:582-598`)은 Library를 읽지 않고 `stop_button.isEnabled()`만 본다. 하지만 operation 안의 `:460`이 다시 R1을 읽는다(R1-a).

### 2.2 Library를 거치지 않는 녹음 상태 정보원 [확인]

| 정보원 | 위치 | 내용 | UI 사용 여부 |
|---|---|---|---|
| `recorder.capture_progress()` | `desktop.py:81-104`, DTO `app/status.py:13-25` | control_mode: IDLE·STARTING·ACTIVE·PAUSED·STOPPING·ENDED·START_FAILED(`desktop.py:65,75,138,265,268,276,286,326,352`). ack_pending, failure, storage_failed, accepting, current_accepted_frames, generation_match | 이미 매 tick `_show_capture_status`(main.py:1380-1409)가 쓴다. callback lock과 recording gate만 쓰고 파일 I/O는 없다 |
| `recording.is_live()`, `capture_control_state()` | `recording.py:120-140` | accepting 또는 worker 생존, sources ACK, 스레드 생존 | UI는 쓰지 않는다 |
| `self._capture_request` | `main.py:145` | STARTING·PAUSING·STOPPING 요청 중인지 | 표시에만 쓴다 |
| `recorder.recording`, `recorder.session_id` | `desktop.py:57`, `:105-107` | 녹음 객체가 있는지 | R1의 조건 |
| `self.power.resume_required` | `main.py:1399` | 절전 뒤 재개가 필요한지 | 표시 |

### 2.3 상태 대응과 대체 규칙 후보

| control_mode(메모리) | 대표 Library 상태 | 현재 버튼(조회 성공 시) | 조회 실패 시 "정지를 막지 않는" 후보 |
|---|---|---|---|
| ACTIVE | RECORDING | 정지·일시정지 활성 | 정지 활성. 일시정지는 C-A면 활성, C-D면 메모리 기준 |
| PAUSED | PAUSED | 정지·재개 활성 | 정지 활성. 재개는 Library 확인이 필요하므로 비활성 후보 |
| STOPPING + ack_pending | RECORDING/PAUSED가 남을 수 있음 | 정지 활성(재시도) | 정지 활성(재시도 허용) |
| STARTING | (start op 중) | busy라 모두 비활성 | 같음 |
| ENDED | FINALIZED | 녹음 활성 | 녹음 비활성(fail closed). `DesktopRecorder.start`(`desktop.py:110-115`)가 어차피 Library를 다시 확인한다 |
| START_FAILED | CREATED 등 | 녹음 활성 | 녹음 비활성 |
| (저장 실패) ACTIVE 유지 | **INTERRUPTED**(`recording.py:248-254,730,766,847`) | 정지·일시정지 **비활성**, 녹음 활성 | 현재도 Library 기준이라 정지가 꺼진다. 장치 source는 열린 채로 남는 것으로 보인다 [추론]. 메모리 기준을 쓰면 결과가 달라지므로 root가 정해야 한다 |

**선택지(root 결정):**

- **C-A(권고 후보):** 조회가 실패하면 메모리 사실로 대체한다.
  - 정지 = `not busy and (control_mode ∈ {ACTIVE, PAUSED, STOPPING} or ack_pending or recording.is_live())`
  - 녹음, 장치, 재개 = 비활성
  - "녹음 상태 확인 불가 · 정지는 가능" 표시. 어느 slot에 쓸지는 R2-O1 alert 우선 규칙과 맞춘다.
- **C-B:** 직전 버튼 상태를 그대로 두고 문구만 띄운다. 직전이 비활성이었으면 정지가 막히므로 불충분하다.
- **C-C:** 전부 비활성으로 fail closed한다. "정지를 막지 않는다"는 불변식에 어긋나므로 **비권고**다.
- **C-D:** 평소에도 메모리 사실을 1차로 쓰고 Library는 보조로 둔다. 의미가 바뀌는 범위가 커서 P10 성격에 가깝다.

**미확인:** `.tmp-` 손상 이력에서 `recorder.stop()`이 storage 쪽에서 끝까지 완료되는지는 확인하지 않았다. 494342a 메시지는 "Keep capture shutdown … available during a failed audit"이고, `gs11-deletion-history-scale-cases.md` §13.4 K8도 같은 방향이다. 그러나 `.tmp-`는 capture도 명시 거부한다(`gs02-index-failure-cases.md:287`). 따라서 UI 계약은 "정지 **요청이 막히지 않음**"까지만 보장하고, 정지 완료는 storage 계약이라고 구분해야 한다.

---

## 3. 비동기 read model에 쓸 수 있는 기존 부품과 경계

### 3.1 부품 [확인]

| 부품 | 위치 | 쓸 수 있는 점 / 주의 |
|---|---|---|
| `Task`(QRunnable, queued signal, SAFE_CODES 정규화) | `ui/tasks.py:14-84` | 작업자 결과를 queued로 전달한다. 실패하면 닫힌 코드만 낸다 |
| 제어 pool(`self.pool`, max 1) | `main.py:141-142`, `operation :454-484` | **선택 read에 쓰면 안 된다.** operation이 busy를 켜고 정지 버튼을 끈다. `show_track_health_details`(`:810-853`)는 읽기인데도 이 lane을 쓰는 선례다 |
| reader pool `_inventory_pool`(max 1) | `:164-165`. inventory(`:655-692`), pending(`:1080-1101`), history 감사(`:623-653`)가 함께 쓴다. 종료 때 `:1491` waitForDone | 선택 read를 둘 자연스러운 자리다. 다만 history 감사(최초 cold 검증은 O(H))와 직렬이라 대기가 길어질 수 있다. 새 pool을 만들면 종료 ACK(`:1489-1496`)에 추가해야 한다 |
| inventory 세대·합치기 | `_inventory_generation/_requested/_loading/_tasks`(`:163-169`), `refresh_sessions :600-616`, `_start_inventory :655-692` | 최신 요청 하나만 남기고 늦은 결과를 버리는 방식 |
| pending 관찰 | `_observe_pending :1062-1070`(작업 스레드가 예외 대신 ("ok", v)/("error", 닫힌 코드)를 돌려준다), `_apply_pending :1111-1127`(세대 검사), `_adopt_pending :1103-1109` | "닫힌 코드 DTO" 패턴. sqlite3.Error도 잡는다 |
| 건강 상세 세대 | `_health_query_generation :283`, `_session_selected :745-748`, `done :826-831`(세대 또는 선택이 다르면 무시) | 선택에 묶인 세대 검사 선례다. 시험: `test_track_health_ui.py:251` |
| `HistoryAuditCoordinator` | `app/history.py:33-122` | Qt 없는 app 계층의 요청 합치기, 세대, 실제 완료 ACK. pool과 parser는 만들지 않는다(`:1-5`) |
| privacy 비동기 view | `privacy.py:237`(단일 worker), `:812`·`:1030` `_selection_generation`, `_request_view :1487-1508`, `_on_work_ready :1517-1544`(세대, nonce, desired/sent 검사, unavailable view) | GS-P05에서 들어왔다. 같은 GS-P01 파일 범위(privacy.py)에 있는 가장 완성된 선례다 |
| content 세대 | `content.py:303` `view_generation`, `ai_bridge.py:332` `_playback_generation` | 패널 쪽 세대 |
| 순수 read model | `app/recovery.py:1-6`("plain data, no Qt and no storage writes"), `app/status.py:28-56` `capture_status`, `:59-116` `track_health_lines` | P10이 재사용하기로 한 기존 app read model(`s3-bundle-plan.md:65` P10 행) |
| 안전 문구 | `main.py:779-781`, `_DELETION_REASONS["DELETION_HISTORY_UNAVAILABLE"]="삭제 이력 확인 불가"`(`:85`), history_status(`:637-640`), recovery_status(`:673`, `:704`) | 문구를 재사용할 후보. 정본 문구는 계약에서 정한다 |

### 3.2 경계 [확인]

| 경계 | 근거 | 의미 |
|---|---|---|
| **GS-P11b가 GS-P01의 공통 read model을 재사용** | `assignments.md:547` 결정 ③ "정확 map/PK·페이지 k≤128·GUI worker는 GS-P01 공통 read model 재사용". 순서는 "G-P09a→GS-P01→GS-P11b"(같은 행, `orchestrator-handoff-h02.md:47`). `gs11-…-cases.md:380` "GS-P01이 공통 worker/read model을 먼저 만들면 그것을 재사용, GS-P11b가 두 번째 목록 pool/parser를 만들지 않는다". GS-P11b의 제안 신규 파일은 `app/library_view.py`(`gs11:324`) | GS-P01이 동기 try/except만 하면 GS-P11b가 따로 worker를 만들어야 한다. 이는 "두 번째 pool 금지"와 부딪힌다 |
| GS02가 인계한 것 | `gs02-index-failure-review.md:119·125` "GUI list_sessions는 GS-P01 worker read model로". `gs02-index-failure-cases.md:142` "실제 UI의 선택/공통 실패 안내와 worker read model은 GS-P01". `assignments.md:539` "화면 전체 비차단은 GS-P01 read model" | R8(list_sessions)을 GS-P01이 가져갈지, GS-P11b에 남길지 정해야 한다 |
| G-P12c(PLANNED, 작성자 미정) | `assignments.md:532`: "poll의 load"와 `_version_changed`의 StateConflict를 ui/content.py slot 경계에서 안내로 바꾼다. GS-P09와 같은 파일이라 순서 조정이 필요하다. H02(`:48`)는 S3 후속 행으로 분류한다 | R4·R6의 `content.load` 실패 처리와 겹친다. G-P12c 문언은 StateConflict(X2·X5)만 말하고 X1(ValidationError)은 말하지 않는다 |
| P01 파일 경계 | `s3-bundle-plan.md:59`: ui/main.py·privacy.py, "필요한 app 읽기 모델", tests/ui. "G11b의 ai_bridge는 원칙적으로 건드리지 않고 필요하면 먼저 범위를 요청" | content.py와 ai_bridge.py는 P01 목록에 없다. R6의 `_last_snapshot` 선대입(ai_bridge.py:1390)과 R6b는 범위 요청 없이는 고칠 수 없다 |
| P10 | `s3-bundle-plan.md:65`·`:83`, R2-O2 행(`:32`) "필요한 app read model 추출은 P10과 경계를 먼저 정한다" | 선택 read DTO와 coordinator를 app에 새로 둘지, P10에 미룰지 |
| main.py 직렬 | 재감사 report §2: PRIV-QTIMER-S3 → GS-P01 → G-P16b → P10 | R2-O1과 R2-O2가 같은 `operation()`(`:454-484`)을 만진다(R1-a) |

### 3.3 구현 방식 선택지(root 결정)

- **O1 동기 guard:**
  - 각 읽기 지점을 닫힌 코드 매핑으로 감싼다.
  - `_update_controls`는 C-A로 대체한다.
  - `_tick`은 `ai_bridge.tick()`과 `:1436`을 각각 격리해 나머지 tick이 계속 돌게 한다.
  - 장점: 작다.
  - 한계: 계획의 "세대 검증 있는 비동기"가 아니다. GUI가 root mutex와 list_sessions 비용을 계속 기다린다. GS-P11b의 재사용 기대를 채우지 못한다.
- **O2 비동기 선택 read model:**
  - 선택이 바뀌면 즉시 이전 상세와 AI 내용을 지우고 "확인 중"을 보인 뒤 패널을 비활성으로 둔다.
  - reader pool에서 `get_session`+`chunks`+`capture_health`를 한 번에 읽어 ("ok", DTO) 또는 ("error", 닫힌 코드)를 돌려준다.
  - `(generation, selected_session)`이 일치할 때만 반영한다.
  - recorder 세션 상태와 이전 epoch chunk 합은 비동기로 캐시한다. `_update_controls`와 `_tick`은 UI 스레드에서 Library를 읽지 않는다.
  - DTO와 coordinator는 `app/`에 Qt 없이 둔다. `HistoryAuditCoordinator` 방식을 따른다.
- **O3:** O2에 R8 list_sessions의 worker 이전까지 더한다. GS-P11b와 경계를 다시 정해야 한다.

---

## 4. G01BR-12 — 수락 시간 label

### 4.1 제품 동작 [확인]

| 항목 | 값 / 식 | 위치 |
|---|---|---|
| 초기 문구 | `"수락된 오디오: 없음"` | `main.py:270` |
| 접근성 이름 | `"트랙별 수락된 오디오 시간; 경과 시간과 다릅니다"` | `main.py:271` |
| 갱신 조건 | `recorder.recording is not None`인 tick마다 갱신. stop 뒤에도 계속된다 | `main.py:1422-1447` |
| 이전 epoch 합 | `previous = Σ chunk.frame_count / chunk.format.sample_rate` (track 일치, `chunk.epoch_id != epochs[track]`) | `:1440-1444` |
| 현재 epoch | `frames = capture_health["tracks"][track]["accepted_frames"]`. `_begin_epoch`가 start·resume마다 0으로 되돌린다(`recording.py:260-268`). submit 때 누적된다(`:608`) | `:1445` |
| 문자열 | `f"{track} {previous + frames / fmt.sample_rate:.2f}초"`를 `" · "`로 잇고, 앞에 `"수락된 오디오 (저장 확정과 별개): "`를 붙인다. 순서는 `recording.formats` 삽입 순서, 곧 선택 순서(mic→system, `main.py:536-539`·`desktop.py:132`) | `:1446-1447` |
| busy 중 | `chunks = []`가 되어 previous=0이다. pause·stop 작업 중에는 값이 현재 epoch만큼으로 **떨어진다**. resume 작업 중에는 "0.00초"가 된다 | `:1436` [확인]. 화면상 감소는 [추론] |
| 저장 실패 tick | `_show_capture_status()`(`:1424`)가 먼저 `capture_status` 문구 `"저장 오류 · 확정된 원본 보존 · 종료 확인 필요"`(`app/status.py:29-30`)를 쓴다. 이어서 `:1430`이 indicator를 `"저장 오류 · 녹음 지속을 확인할 수 없습니다"`로 덮는다. `:1431` `_alert("확정된 원본은 보존됩니다. 정지 후 복구 정보를 확인하세요.")`가 `_alert_text`를 기록한다 | `:1424-1431` |
| track_health(인접) | `"…수락 N frame(저장 확정과 별개)"` | `app/status.py:80-81` |

**의미상 관찰(결정 필요, [추론]):**

- ① previous는 **봉인된** chunk의 frame이고 current는 **수락된** frame이다. label이 "저장 확정과 별개"라고 하면서 이전 epoch는 저장 확정분으로 센다. 손실이 없으면 같고, 이전 epoch에서 수락 뒤 저장되지 않은 frame이 있으면 다르다.
- ② 녹음 세션을 삭제해 `recorder.recording`이 None이 되면 label을 갱신하지도 초기화하지도 않는다. 마지막 값이 남는다.
- ③ 1~239 frame(48 kHz)은 수락이 있어도 "0.00초"로 보인다.
- ④ R7(`:1436`)이 실패하면 label은 마지막 값으로 굳는다.

### 4.2 손계산 fixture 제안

공통 조건:

- `DesktopRecorder`와 `ControlledSource`(`tests/integration/test_desktop_independent.py:26-66`)를 쓴다. `emit(frames=…)`를 지원하고, 실제 MainWindow, `timer.stop()`, `window._tick()`을 쓴다. `test_track_health_ui.py:214-233`과 같은 조립이다.
- 48 kHz에서 480 frame = 0.01초다.
- 트랙마다 sample rate를 다르게 하려면 source가 선택 포맷을 반환해야 한다(`desktop.py:254-255` DEVICE_FORMAT_CHANGED). 기존 ControlledSource는 `_FORMAT`(48 kHz) 하나로 고정돼 있다.

| 행 | 입력 | 기대 `captured.text()`(정확 일치) | 그 밖의 단언 |
|---|---|---|---|
| L1 | 창만 연다 | `수락된 오디오: 없음` | accessibleName 정확 일치 |
| L2 | mic 48k 시작, 수락 0 | `수락된 오디오 (저장 확정과 별개): mic 0.00초` | |
| L3 | mic 480×3 = 1440 | `… mic 0.03초` | `library.chunks` 합(봉인분) 0이고 label이 0.03이다. 큰 chunk_frames로 봉인 전 상태를 만든다. **저장 확정과 별개임을 직접 보여 준다** |
| L4 | mic 48k 1440, system 44.1k 441×2 = 882 | `… mic 0.03초 · system 0.02초` | 트랙별 rate와 순서 |
| L5 | L3 → pause(epoch1 봉인 1440) → resume → 480×2 | `… mic 0.05초` | 이전 epoch와 현재 epoch 분리 |
| L6 | L5 상태에서 busy=True로 tick | 현재 동작은 `… mic 0.02초`. 계약값은 결정 D-5 | 감소를 허용할지 정한다 |
| L7 | L5 뒤 stop | `… mic 0.05초` 유지 | ENDED에서도 갱신 |
| L8 | 480 수락 뒤 봉인 실패 주입(`ChunkWriter.seal`이 OSError, G05-FIX2-0002 방식) | `… mic 0.01초` | indicator == `저장 오류 · 녹음 지속을 확인할 수 없습니다`, warning == `확정된 원본은 보존됩니다. 정지 후 복구 정보를 확인하세요.`, `"REC" not in indicator`, `library.chunks` 합 0 |
| L9 | L8에서 tick 없이 `_show_capture_status()`만 | indicator == `저장 오류 · 확정된 원본 보존 · 종료 확인 필요` | 두 저장 실패 문구를 구별 |
| L10 | 1 frame 수락 | `… mic 0.00초` | REC 여부와 label의 독립성 |
| L11 | R7 실패 중 tick | 계약값(마지막 값 유지 + 확인 불가 표시 등) | R2-O2와 겹친다 |
| L12 | 녹음 세션 삭제 뒤 | 계약값(초기화 / 유지) | 결정 D-5 |

- **반올림 경계:** 기대값은 정수 산술(frames×100/rate)로 독립 계산한다. 소수 셋째 자리가 정확히 5인 값은 제외하거나 따로 문서화한다. 근거: float 표현 때문에 `format(240/48000,'.2f')=='0.01'`, `format(0.055,'.2f')=='0.06'`, `format(0.125,'.2f')=='0.12'`로 구현이 갈린다. 이 산술값은 python 한 줄로 계산했고 시험은 실행하지 않았다.

### 4.3 기존 시험 대응 [확인]

| 시험(ID) | 위치 | 단언하는 것 | 비어 있는 것 |
|---|---|---|---|
| G05-FIX2-0002 `test_a_retry_result_does_not_replace_the_storage_failure_alert` | `tests/ui/test_pending_deletion_ui.py:847-886` | tick 뒤 `warning == STORAGE_ALERT`(`:793`, `:878`), retry 뒤에도 유지(`:881`) | indicator 문구, captured 값. 4 frame PCM이라 label은 "0.00초"라 구별력이 없다 |
| G08 실창 `test_g08_x_actual_live_window_keeps_the_other_track` | `tests/ui/test_track_health_ui.py:214-248` | track_health "수락 96 frame"(`:231`), "REC" 없음(`:232`) | captured. 48 frame 블록이라 값이 0.00초다 |
| G07 실창 `test_real_window_waits_for_an_accepted_frame_after_start_and_resume` | `tests/ui/test_capture_start_ui.py:505-575` | 첫 수락 뒤 REC | captured |
| G07-FIX1-WINDOW-01~04 | `tests/ui/test_capture_start_ui.py:379-466` | "종료 확인 대기 · 일부 원본 보존", 절전 문구 | 저장 실패 문구, captured |
| G07-V-001~288 cube | `tests/ui/test_capture_start_ui.py:42-53` | `capture_status`에 "REC"가 들어 있는지만 | 저장 실패 정확 문구 |
| e2e `test_end_to_end_record_pause_resume_stop_ui` | `tests/ui/test_desktop_ui.py:74-115` | 미터 50(`:107`), chunk 합 96(`:115`) | captured |
| 전체 grep | tests/ | `수락된 오디오`, `녹음 지속을 확인할 수 없습니다`, `저장 오류`, `.captured`가 **0건** | — |

---

## 5. R2-O2 기존 시험 대응 [확인]

| 시험(ID) | 위치 | 다루는 것 | R2-O2와의 관계 |
|---|---|---|---|
| (없음) | 494342a의 tests/ui 변경 | `test_basis_a11y_ui.py`의 `_prepare_fixture_history`(+11)와 `test_local_server_notice_ui.py`(+2)만 바뀌었다(`git show --stat 494342a`) | **`:771-782` try/except를 단언하는 시험이 0건이다.** tests 전체에서 "세션 상태 확인 필요"도 0건이다 |
| G05-UI-0057 `test_u4_failed_query_after_a_success_keeps_an_unconfirmed_list` | `test_pending_deletion_ui.py:437-468` | 열린 창에 `.tmp-g05`를 넣고 새로고침한다. 대기 목록 "확인 전", 재시도 비활성, 제거 뒤 회복 | 손상 fixture 기법을 재사용할 수 있다. 선택과 details는 단언하지 않는다 |
| G05-UIX-0000 `test_uix_deleting_the_selection_reaches_the_privacy_panel_as_none` | `:537-555` | 선택 삭제 뒤 privacy None | 선택 해제 경로 |
| G05-UIX-0001 `test_uix_pending_query_runs_off_gui_and_older_results_never_win` | `:558-610` | worker 스레드에서 실행, 늦은 결과는 패배 | 비동기 read model 시험의 형식 선례 |
| G02-UI-FIX-06~11 `test_unavailable_session_never_leaves_previous_consent_target` | `test_consent_scope_ui.py:574-610`, helper `linked_selection :497-520` | stt/summary × {revoked, journal, incomplete(.tmp-other)}. privacy 대상이 C로 바뀌고 쓰기 0 | privacy 쪽 "이전 대상 잔류 0". MainWindow가 아닌 가짜 연결이다 |
| `test_g08_x_detail_query_is_worker_owned_and_stale_result_is_ignored` | `test_track_health_ui.py:251-300` | 건강 상세가 worker에서 돌고, 선택이 바뀌면 늦은 결과를 무시 | 세대 검증 비동기 읽기의 가장 가까운 선례 |
| G05-UI-0058 `test_u5_…live_recording…` | `test_pending_deletion_ui.py:471-502` | 녹음 중 `stop_button.isEnabled()`(`:498`) | 정상 조회일 때의 정지 가능 |
| `test_worker_exception_is_redacted_and_controls_recover` | `test_desktop_ui.py:58-71` | 작업 실패 뒤 녹음 버튼 회복(recorder 세션 없음) | R1-a의 대조군. recorder 세션이 있을 때는 시험이 없다 |
| G12 Y행(excepthook 수집) | `test_basis_a11y_ui.py:2205-2260` | 후보 영역 slot 예외 0 | content 쪽 excepthook oracle 선례 |
| `test_blocked_reason_ui.py:770-805` | AI job_status "삭제 이력 확인 불가" | Job 경로 | 표시 문구 선례 |
| 정상 선택 상세 | — | tests/ui에서 "녹음 상태"·"확정 청크" 단언 0건 | 정상 전환(X0)의 details도 단언이 없다 |
| 재감사 probe(비정본) | `build/gs-p01-reaudit/evidence/test_gsp01_reaudit_probe.py:205-307` | `test_r2o2_selection_with_corrupt_history_without_recording`, `test_r2o2_selection_and_tick_after_a_recording_with_corrupt_history` | 초안으로만 쓴다. 정본 시험은 계약에서 다시 만든다 |

---

## 6. 계약 초안을 위한 제안

### 6.1 입력 차원

| 차원 | 동치류 |
|---|---|
| D1 읽기 지점 | R1~R10(§1.2). R6b는 범위 결정 D-6에 따라 넣거나 뺀다 |
| D2 예외 | X1~X7(§1.1). X0(정상)은 순서 행과 기존 시험으로 대조한다 |
| D3 녹음 상태 | N 녹음 객체 없음, A 녹음 중(ACTIVE/RECORDING), P 일시정지, E 끝난 뒤 session_id 유지(ENDED/FINALIZED). 선택 후보: F 저장 실패(INTERRUPTED, source 열림), K ack_pending(STOPPING) |
| D4 선택·전환 순서 | A 정상→B 실패 / A→B 실패→손상 제거·새로고침→B 정상 / B 실패 중 tick n회 / 빠른 A→B→C(늦은 결과) / 선택 없음 / 선택 = 녹음 세션 |
| D5(G01BR-12) | 트랙 수 {1,2}, rate {48k, 44.1k}, epoch {1,2}, busy {F,T}, 저장 실패 {F,T}, 경계 {0, 1 frame, 정수 0.01 배수} |

### 6.2 분모 산식 후보(실행 실적 아님, 계약에서 확정)

**T1 단일 읽기 실패 격리.** 메서드 단위로 주입한다. 손상 이력 실물 행은 T2에 둔다. 식은 Σ_r |X(r)| × |D3(r)|이다.

| R | X(r) | D3(r) | 행 |
|---|---|---|---:|
| R1 | X1,X2,X3,X6,X7 | A,P,E | 15 |
| R1 다른 호출처 | X1 × {`:460`, `:469`, `:479`, `:737`, `:1185`} | A | 5 |
| R2 | X1,X2,X3,X6,X7 | N,A,E | 15 |
| R3 | X1,X2,X3,X4,X6,X7 | N | 6 |
| R4 | X1,X2,X5,X7 | N | 4 |
| R5 | X1,X2,X3,X4,X6,X7 | N | 6 |
| R6 | X1,X2,X5,X7 | N,A | 8 |
| R7 | X1,X2,X3,X4,X6,X7 | A,P,E | 18 |
| R8 | X1,X6,X7 | N | 3 |
| R9 | X1,X2,X6,X7 | A,P | 8 |
| R10 | X1,X2,X3 × {복구, 확정} | — | 6 |
| **합** | | | **94** |

조건부 행: R6b를 넣으면 X1,X2,X7 × A,P로 +6행이다.

**T2 상태열.** 실제 `.tmp-` 손상, 실제 MainWindow signal을 쓴다.

| 행 | 내용 | 행 수 |
|---|---|---:|
| Q1 | A 정상 → 손상 → B 선택 {N,A,E} | 3 |
| Q2 | Q1 + tick×3 {N,A,E} | 3 |
| Q3 | 손상 제거 → 새로고침 → B 정상 복귀 {N,E} | 2 |
| Q4 | 빠른 A→B→C에서 늦은 결과 폐기 {늦은 정상, 늦은 실패}. O2에만 해당 | 2 |
| Q5 | 실패 상태에서 정지 클릭 → dispatch, busy 해제, 닫기 가능 {A,P} | 2 |
| Q6 | operation 시작 시 1회 일시 실패 → busy 고착 0 → 다음 조작 정상 {stop, close} | 2 |
| Q7 | 성공 콜백 또는 inventory·pending complete 중 실패 → 합치기 계속 {inventory, pending} | 2 |

합: O1은 14행(Q4 제외), O2는 16행이다.

**T3 G01BR-12:** L1~L12 = 12행.

**후보 합계:** O1은 94+14+12 = **120**, O2는 94+16+12 = **122**(R6b를 넣으면 +6). O2로 가면 R2/R3/R5가 "선택 read 1회"로 합쳐진다. 그래도 X×D3 대표는 유지한다.

### 6.3 제외 사유 후보

| 대상 | 사유 |
|---|---|
| X8 Library closed | closeEvent·PRIV-QTIMER-S3 경계, 닫기 뒤에만 생김 |
| X2·X3 on R1·R7(자연 발생) | 삭제·확정·재시도가 먼저 `recorder.recording=None`을 만든다(`main.py:943-944`, `:1017-1021`, `:1259-1261`). 그래서 자연스럽게는 생기지 않고 **주입 행**으로만 둔다. guard가 예외 타입과 무관하게 동작해야 하므로 남기기를 권한다 |
| STARTING(D3) | busy라 R7을 건너뛴다. R1은 Q6이 덮는다 |
| R3·R4·R5 × D3≠N | R1 guard와 독립이라 N 대표로 충분하다. 쌍별 근거를 계약에 적는다 |
| X5 on R1~R3·R5·R7~R10 | content 전용이라 해당하지 않는다 |
| 소수 셋째 자리 정확히 5 | float 표현 의존(§4.2) |

### 6.4 독립 oracle(구현 상수를 import하지 않고 계약 표의 문자열로 판정)

- **O-a:** `sys.excepthook` 수집(probe와 같은 방식)과 직접 호출 slot의 예외가 **0**이다.
- **O-b:** 실패한 선택에서 details가 이전 세션 식별자 줄 `세션: <이전 id>`를 포함하지 않는다. 계약의 닫힌 안전 문구를 포함한다. 실패한 읽기를 `녹음 상태: <state>`처럼 정상 상세로 보이지 않는다. 즉 **손상 이력을 허용으로 처리하지 않는다**.
- **O-c:** AI 패널이 비활성이다. 표시 중인 전사·요약·후보가 이전 세션 것을 포함하지 않는다. `panel.session_id ∈ {None, 새 id}`다.
- **O-d:** privacy 선택이 새 세션이다. 기존 G02 행과 대조한다.
- **O-e:** fixture가 녹음을 시작하고 멈추지 않았다는 사실을 독립 근거로 둔다. 그 상태에서 `stop_button.isEnabled()`가 참이고, 클릭하면 정지 operation이 dispatch되며, 완료 뒤 `busy == False`이고 창을 닫을 수 있다. 녹음 버튼은 비활성이다(C-A 기준).
- **O-f:** 실패 tick에서도 미터 값이 fixture PCM에서 계산한 기대값이다(예: `b"\x00\x40"` → 50, `test_desktop_ui.py:107` 선례). 저장 실패 indicator와 alert, 삭제 대기 상태도 갱신된다.
- **O-g:** 읽기 실패가 storage를 바꾸지 않는다. DB, journal, 세션 폴더의 해시가 전후 같다(`tests/unit/test_pending_deletions.py` `media()` 선례). 삭제된 세션이 되살아나지 않는다.
- **O-h:** 손상을 없애고 명시적으로 새로고침하면 B가 fixture 상태로 정상 표시된다.
- **O-i(G01BR-12):** §4.2의 정확 문자열과 봉인 합 < 표시값(L3·L8). 저장 실패의 두 문구를 구별한다(L8/L9).

### 6.5 변이 후보

| M | 변이 | 검출 행 |
|---|---|---|
| M1 | `_update_controls`의 guard를 없애 예외를 다시 전파 | T1 R1, Q1(E) |
| M2 | 조회 실패 시 정지까지 비활성(C-C) | Q5, O-e |
| M3 | 실패 분기에서 details setPlainText 생략(이전 상세 유지) | Q1, O-b |
| M4 | 실패 분기에서 AI 패널 내용 초기화 생략 | Q1, O-c |
| M5 | except에서 sqlite3.Error 누락 | T1 X7 행 |
| M6 | `_tick`의 `ai_bridge.tick()` 격리 제거 | R6, O-f |
| M7 | `:1436` 실패 때 tick 나머지를 return으로 건너뜀 | R7, O-f |
| M8 | 비동기 결과의 세대 또는 선택 비교 제거 | Q4 |
| M9 | operation 시작 예외 때 busy 복구 누락 | Q6 |
| M10 | 실패를 빈 chunks와 정상 상세로 대체(허용 처리) | O-b, O-g |
| M11 | captured `!=`를 `==`로(epoch 비교) | L5 |
| M12 | chunk rate 대신 첫 트랙 rate 사용 | L4 |
| M13 | `:.2f`를 `:.1f`로 | L3·L4 |
| M14 | "(저장 확정과 별개)" 삭제 | L2~ |
| M15 | `:1430` 문구 교체 또는 순서 교환 | L8·L9 |
| M16 | `_alert`를 `warning.setText`로(저장 alert 추적 상실) | L8 + R2-O1 연계 |

### 6.6 root 결정이 필요한 사항(선택지)

- **D-1 `content.load` 실패의 소속:**
  - (a) GS-P01이 main.py 호출 지점(`:774`, `:1418`)만 감싸고 패널을 초기화한다. content.py·ai_bridge.py는 바꾸지 않는다. 남는 문제: `content.py:311`의 선대입과 `ai_bridge.py:1390`의 `_last_snapshot` 선대입 때문에 재시도하지 않는다.
  - (b) G-P12c가 `load` 경계에서 X1(ValidationError)까지 포함해 안전 상태로 바꾼다. GS-P01은 그 뒤에 직렬로 이어 받는다.
  - (c) GS-P01 범위를 content.py와 ai_bridge.py까지 넓힌다. G-P12c, GS-P09, G11b와 겹친다.
- **D-2 조회 불가 시 컨트롤:** C-A, C-B, C-C(비권고), C-D 가운데 고른다(§2.3). 저장 실패 → INTERRUPTED 상태에서 정지를 비활성으로 두는 현재 동작을 바꿀지도 함께 정한다.
- **D-3 방식:** O1, O2, O3 가운데 고른다(§3.3). GS-P11b의 재사용 기대(`assignments.md:547` ③, `gs11:380`)를 생각하면 O2 이상이 맞다. pool은 `_inventory_pool` 공유와 새 pool 가운데 고른다. 제어 pool은 정지를 끄므로 금지다.
- **D-4 안전 실패 집합:** sqlite3.Error와 raw OSError를 닫힌 코드로 매핑할지 정한다. `_observe_pending` 선례를 따를지 정한다.
- **D-5 captured 의미:** previous를 봉인분으로 셀지 수락분으로 셀지, busy 중 감소를 허용할지, 녹음 세션 삭제 뒤 초기화할지, R7 실패 때 무엇을 표시할지 정한다.
- **D-6 ai_bridge 내부 동기 읽기(R6b `_live_tick`, `_transcribe :757`):** GS-P01 범위인지 정한다. live STT를 켜면 저장 실패 표시가 가려질 수 있다.
- **D-7 R1-a(busy 고착, 정지·닫기 불가):** 정적 추론이다. 재현해서 S2로 다시 매길지 정한다. 재현은 `library.get_session`을 GUI 스레드에서 1회만 raise하도록 주입하는 방식을 권한다.
- **D-8 안전 문구의 위치:** details, 전용 label, warning slot 가운데 고른다. R2-O1의 alert 우선 규칙과 충돌하지 않게 한다.
- **D-9 R8 list_sessions의 worker 이전:** GS-P01(GS02 인계 문언)과 GS-P11b(페이지 worker) 가운데 어디서 할지 정한다.

---

## 7. 확인 범위와 한계

- **직접 확인:**
  - main.py: `:141-177`, `:268-288`, `:419-501`, `:534-616`, `:655-796`, `:810-853`, `:859-1060`, `:1062-1185`, `:1237-1300`, `:1380-1499`
  - ai_bridge.py: `:320-474`, `:476-537`, `:740-760`, `:1350-1545`
  - content.py: `:283-445`
  - content/store.py: `:330-421`, `:600-615`, `:892-905`
  - library.py: `:785-797`, `:1005-1059`, `:1100-1139`, `:1284-1292`, `:1694-1712`, `:1834-1860`
  - desktop.py: `:40-142`, `:177-380`
  - recording.py: `:115-210`, `:244-345`, `:722-770`, `:840-850`
  - status.py: `:1-116`
  - tasks.py, history.py
  - privacy.py: `:1026-1054`, `:1487-1560`
  - 도메인 예외, `_safe.py`
  - 계획 전문(91행), 배정표 532·539·543·547행, H02 47행, g05 검토 398-412, g01 검토 63-66, g12 검토 350-366, gs02 검토 110-130, gs02·gs11 계약 해당 절
  - 시험 파일 해당 행, 494342a diff, blame(R1·R5·R7·R6·R4 행은 30703fee, 8e09b62, b6da7e0)
- **재감사 증거로만 본 것:** R1(`:755` 경로), R6, R7의 실제 예외 trace와 details 잔류는 `probe-probe-head.json`의 `r2o2_no_recording`·`r2o2_after_recording` 관측값이다. 이 조사는 다시 실행하지 않았다.
- **추론(미재현):**
  - R1-a~d(busy 고착, 합치기 정지, `_drain_power` 생략)
  - R4의 AI 패널 이전 내용 잔류
  - R5의 X4 결정적 경로
  - R6b
  - X7이 try를 빠져나감
  - busy 중 label 감소
  - 저장 실패 → INTERRUPTED에서 정지 비활성 + source 열림
  - `.tmp-`에서 stop의 storage 완료 여부(미확인)
- 시험, probe, 변이는 실행하지 않았다. 분모 수는 모두 후보이며 실행 실적이 아니다.
