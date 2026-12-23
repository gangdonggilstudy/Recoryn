DONE

# RV-02 조사 — 삭제 이력 영수증 전제와 b·c fixture 범위

- 작성: rcy-claude-p9 세션이 띄운 정적 조사 하위 에이전트. 자기 결과를 최종 승인하지 않는다.
- 기준: main `fb6c500`(작업 트리 src 변경 0, `git status`는 docs 4개 untracked만). 행 번호는 **fb6c500 HEAD** 기준이다. main.py 475행 이후는 QTIMER 후보 `4d7b297`에서 +3(475~1481)·+7(1488~) 이동한다(r2 contract.md:17).
- 입력: r2-review-pa/report.md:84(RV-02), decisions-r2.json:13, r2 contract.md·cases.md, r2 work/case-ids-r2.json, r1 cases-draft.md §3.4~3.9, research/readmodel.md §6.2, r2/research/unit-b.md §1.
- 표기: [확인] 원문 행을 읽음, [추론] 코드 흐름으로 판단했고 실행하지 않음.

## §1 영수증을 요구하는 공개 메서드

### 1.1 영수증 기제 요약

| 항목 | 동작 | 근거 |
| --- | --- | --- |
| 수명 | 영수증은 전체 감사 scan 시작 시각부터 30 s(`LIFETIME_NS`). 창 coordinator의 요청 간격은 5 s(`REQUEST_INTERVAL_NS`) | `storage/deletion_history.py:34-35`, `:69-75`(`within`), `:275-288`(`valid`) [확인] |
| 처음 영수증 | `Library.__init__`이 `defer_history=False`(기본)이면 `verify_deletion_history(fresh=True)`를 한 번 돈다 | `library.py:231`, `:384-386` [확인] |
| `deletion_history_status()` | 연결이 열려 있고 `_authority.valid()`이면 `READY`, 아니면 `{"status":"UNAVAILABLE","code":"DELETION_HISTORY_UNAVAILABLE"}`. 읽기만 하고 감사·연장을 하지 않는다 | `library.py:398-404` [확인] |
| `invalidate_deletion_history()` | `_authority.invalidate()`: epoch+1, receipt=None | `library.py:406-408`, `deletion_history.py:290-292` [확인] |
| `verify_deletion_history(fresh, can_publish)` | root mutex를 쥔 채 부르면 `StateConflict`. 닫힘·`can_publish` 거부·`needs_fresh`이면서 fresh 아님이면 UNAVAILABLE 반환. journal 이름·본문·DB를 읽기 전용 연결로 감사하고, 성공하면 새 영수증을 발행하고 `_authority_stamp`를 갱신한 뒤 READY 반환. 예외는 UNAVAILABLE 반환(예외를 올리지 않음) | `library.py:410-436`, `:595-627`, `:628-661` [확인] |
| `_require_history()` | journal 디렉터리 stamp(dev, ino, mtime_ns)를 다시 읽어 바뀌었으면 무효화하고, stamp 불일치·영수증 무효·visibility 미준비면 `ValidationError("DELETION_HISTORY_UNAVAILABLE")` | `library.py:1331-1344`, `:923-925`, `:1319-1329` [확인] |
| 자기 쓰기 | Library 자신의 삭제 intent 쓰기는 trusted delta로 반영하고 `_authority_stamp`를 다시 맞춘다. 영수증 시작 시각은 늘지 않는다 | `library.py:3652-3656`, `deletion_history.py:264-273` [확인] |
| 녹음 경로 예외 | `capture_control` 문맥이 있으면 `_require_management_or_capture`가 영수증 대신 캡처 제어 검증을 쓴다. 정지·일시정지의 봉인·복구가 이 경로다 | `library.py:1245-1251`, `app/recording.py:869-870`, `:877-919` [확인] |

### 1.2 메서드 표(UI 호출 경로 기준, capture 문맥 밖)

| 메서드 | 영수증 요구 | 만료 시 결과 | 근거 |
| --- | --- | --- | --- |
| `sessions_page` | **예** | `ValidationError("DELETION_HISTORY_UNAVAILABLE")` | `library.py:1369-1370`, `:1403`, `:1344` [확인] |
| `list_sessions` | **예**(`sessions_page` 반복) | 같음 | `library.py:1418-1427` [확인] |
| `unfinished_inventory`·`unfinished_sessions`·`inventory_warnings` | **예**(`_inventory`→`_deletion_intents`→`_require_history`) | 같음 | `library.py:3219-3235`, `:3175-3177`, `:1113-1122` [확인] |
| `pending_deletions` | **예** | 같음. 이력 충돌이면 `StateConflict("DELETE_HISTORY_CONFLICT")` | `library.py:3382-3398` [확인] |
| `delete_session`·`retry_deletion` | **예**(`_progress_deletion`). NOT_FOUND·NOT_PENDING 판정보다 먼저 검사 | `ValidationError(...UNAVAILABLE)` | `library.py:3328-3351`, `:3808-3840`(`:3831`) [확인] |
| `deletion_generation` | **예** | 같음 | `library.py:3353-3359` [확인] |
| `check_management_history` | **예** | 같음 | `library.py:1299-1306` [확인] |
| `recover_session`(UI 호출, capture 문맥 없음) | **예**(`_session_operation(admission="recover")`→`_admit_session`→`_require_management_or_capture`) | `ValidationError(...UNAVAILABLE)` | `library.py:2965-2975`, `:1498-1523`, `:1445-1455`, `:1245-1251` [확인] |
| `finalize_unfinished` | **예**(admission="finalize") | 같음 | `library.py:3237-3253` [확인] |
| `finalize_session`(capture 문맥 없음) | **예**(admission="seal") + `_health_input` | 같음. 수행 중 만료는 `_refresh_finalization_history`가 한 번 재감사 | `library.py:2743-2754`, `:2763-2792`, `:2795-2814` [확인] |
| `capture_health_details` | **예**(`_health_input`→`_health_authority`→`job_authority`) | `StateConflict("DELETION_HISTORY_UNAVAILABLE")` | `library.py:2525-2539`, `:1858-1870`, `:1922-1931` [확인] |
| `capture_health(for_capture=True)` | 캡처 문맥 전용 | — | `library.py:1835-1836` [확인] |
| `job_authority`(정적) | **예**. 만료면 값으로 `"HISTORY_UNAVAILABLE"`을 yield(예외 아님) | — | `library.py:669-713`(`:701`) [확인] |
| `assert_job_authority_current` | **예** | `StateConflict("DELETION_HISTORY_UNAVAILABLE")` | `library.py:716-729` [확인] |
| `authority_view` | **예**(`job_authority` 값 반환) | 상태 값 `HISTORY_UNAVAILABLE` | `library.py:1308-1317` [확인] |
| `get_session` | **아니오**. `_live`→`_writer_intent`만 본다 | 영수증 무관. journal에 `.tmp-`·읽기 실패·이력 누락이면 `_authority.invalidate()` 후 `ValidationError(...UNAVAILABLE)`. intent가 있으면 `StateConflict("Session has a deletion intent")` | `library.py:1284-1292`, `:1124-1139`, `:1005-1041`, `:1043-1059` [확인] |
| `chunks` | **아니오**(`get_session` 경유) | 위와 같음 | `library.py:1694-1698` [확인] |
| `capture_health`(기본) | **아니오**(`get_session` 경유) | 위와 같음 | `library.py:1834-1856` [확인] |
| `transition`·`create_session` | **아니오**(`_check_claim`·`get_session`/`_live`) | 위와 같음 | `library.py:1554-1568`, `:1269-1282` [확인] |
| `write_manifest` | **아니오**(admission 없는 `_session_operation`) | — | `library.py:2712-2741`, `:1521` [확인] |
| 내보내기 `cli._export` | **조건부**. `get_session`·`write_manifest`·`chunks`·`capture_health`는 아님. health schema 2이면 `capture_health_details`를 불러 **예**. 새 녹음은 schema 2 | `cli.py:212-271`(`:247-256`), `library.py:2167` [확인] |

### 1.3 Job 전이(`src/recoryn/jobs/__init__.py`)

| 메서드 | 영수증 | 만료 시 | 근거 |
| --- | --- | --- | --- |
| `claim`, `reader_started`, `block_pending`, `resume`, `complete`, `complete_with`(`_publish_with`) | **예**. `_session_transaction`이 `Library.job_authority`를 쥐고, 커밋 직전 `assert_job_authority_current` | `StateConflict("DELETION_HISTORY_UNAVAILABLE")`(세션 없음 `JOB_SESSION_MISSING`, 삭제 `JOB_SESSION_DELETED`) | `jobs/__init__.py:202-244`, 사용처 `:321`·`:392`·`:478`·`:525`·`:627`·`:730` [확인] |
| `fail` | 아니오(acknowledgement=True: 거부하지 않고 valid=False로 진행) | — | `jobs/__init__.py:793-812` [확인] |
| `cancel`, `bind_session`, `create`, `list_for_session`, `local_reader_active` | 아니오(`_transaction`/`_lock`만) | — | `:440-464`, `:561-575`, `:577-586`, `:412-421` [확인] |
| 세션 바인딩이 없거나 Library schema가 아닌 Job DB | 아니오(DB-only 계약) | — | `:222-226` [확인] |

UI에서 Job 전이를 부르는 곳은 재생 경로(`ai_bridge.py:1294-1303` claim·reader_started·complete·fail)와 AI 서비스(`app/ai.py:162` resume, `jobs/runner.py:307` claim)다. GS-P01 b·c 행이 만지는 `ai_bridge.tick`은 `list_for_session`·`local_reader_active`만 읽고(`ai_bridge.py:1364-1370`), 삭제 worker의 `before_delete`는 `cancel_session`(취소, 영수증 무관)만 부른다(`ai_bridge.py:1240-1249`). **b·c 분모 안에 Job 전이 행은 0이다** [확인·행 의미는 r2 cases 기준].

## §2 main.py UI 경로와 영수증

### 2.1 창 생성자가 처음 영수증을 얻는 방식

1. 창은 영수증을 만들지 않는다. `Library(...)` 생성이 fresh 감사를 이미 끝냈다(`library.py:384-386`).
2. 생성자는 `deletion_history_status()`만 읽어 `_history_needs_refresh`를 정한다(`main.py:170`).
3. `HistoryAuditCoordinator(initially_verified=not _history_needs_refresh)`(`main.py:171-173`). `initially_verified`는 `_last_requested = clock()`만 정하며 영수증을 만들거나 늘리지 않는다(`app/history.py:51-52`).
4. `refresh_sessions()`(`main.py:206`)가 곧바로 `list_sessions`·inventory·pending을 부른다.
5. timer 시작(`:207-209`) 뒤 `_request_history()`(`:211`). READY로 시작했으면 5 s 안이라 due가 아니어서 감사를 만들지 않는다(`history.py:57-64`).
6. READY가 아니었으면(예: module 공유 Library가 30 s를 넘긴 뒤 새 창) 4의 목록 조회가 실패하고 5가 감사를 시작한다. 감사가 READY로 끝나면 `_history_needs_refresh`이므로 `refresh_sessions()`를 다시 부른다(`main.py:643-646`). 즉 **"새 창"만으로는 부족하고 Library도 새로 열거나, 생성 뒤 감사 완료와 READY를 기다려야 한다** [확인·흐름은 추론].
7. 시험이 `timer.stop()`을 하면 감사 주기는 `_tick()`(`main.py:1415`)이나 직접 `_request_history()` 호출로만 돈다.

### 2.2 경로 표

| UI 경로 | Library 호출 | 영수증 | 만료 시 화면 | 근거 | 관련 b·c 행 |
| --- | --- | --- | --- | --- | --- |
| `refresh_sessions()` → `_render_sessions` | `list_sessions` (GUI thread 동기) | 예 | `(ValueError, OSError)`를 잡아 빈 목록, recovery_status "미확정 세션을 확인하지 못했습니다. ‘새로고침’으로 다시 확인하세요." 선택이 사라지면 `currentItemChanged(None)` | `main.py:603-619`, `:697-708`, `:733-740` | 모든 창 행(생성자 `:206`), R8, Q1S, Q3, Q9, C-O3 재조회 |
| `refresh_sessions(fresh_history=True)`(‘새로고침’ 버튼) | `invalidate_deletion_history` + fresh 감사 → READY면 `refresh_sessions()` | 새로 얻음 | 감사 실패면 history_status "삭제 이력 확인 불가 · ‘새로고침’으로 명시 재검사하세요" | `main.py:314`, `:607-612`, `:633-650` | Q3 |
| `_start_inventory` | `unfinished_inventory` (`_inventory_pool`) | 예 | Task 실패 → `_inventory={}`, 같은 실패 문구, `_render_sessions([])` | `main.py:658-695`(`:664`, `:670-678`) | 모든 창 행, Q4S(DIRECTORY_ONLY 항목), Q7, LT-06·S1 REFUSAL-SYNC(inspection_error 항목), `_finalize_allowed`(`:507-518`) |
| `_refresh_pending`→`_start_pending`→`_observe_pending` | `pending_deletions` (`_inventory_pool`) | 예 | `("error","DELETION_HISTORY_UNAVAILABLE")` → `_pending_unconfirmed=True`, deletion_status "삭제 이력 확인 불가 · …", 재시도 버튼 비활성 | `main.py:1065-1104`, `:1114-1130`, `:1196-1206`, `:501-503` | 모든 창 행, Q7, O1-K1, G05 |
| 삭제 `delete_selected`→`operation(delete)` | `delete_session`(`:1025`), `_observe_pending`(`:1026`) | 예 | `ValidationError`는 SAFE_CODES 밖이라 "작업 실패: OPERATION_FAILED_MEDIA_PRESERVED · …"(HEAD) | `main.py:1003-1028`, `tasks.py:72-84` | O1-K1, G05, L12 |
| `_delete_result` | `_adopt_pending`(위 관찰 결과), `refresh_sessions()` | 예 | 위 두 줄의 결합 | `main.py:1030-1063`(`:1040`, `:1058`) | G05, O1-K1(C-O3), L12 |
| 재시도 `_retry_pending`→`_retry_one`→`_retry_done` | `retry_deletion`(`:1265`), `_observe_pending`, `refresh_sessions()`(`:1301`) | 예. 시작 조건 `not _pending_unconfirmed`도 pending 관찰 성공을 요구 | `_retry_one`이 예외를 잡아 error "DELETION_HISTORY_UNAVAILABLE"(`_DELETION_REASONS` "삭제 이력 확인 불가") | `main.py:1240-1302`, `:85` | G05 RT 4행 |
| `recover_selected` | worker `recover_session`(`:873`), `chunks`·`capture_health`(`:883-884`); done `refresh_sessions()`(`:894`), `get_session`(`:898`) | 예(`recover_session`) | `ValidationError`는 `_refusal`(StateConflict·KeyError만, `:801-807`)을 지나 "작업 실패: OPERATION_FAILED_MEDIA_PRESERVED" | `main.py:862-906` | R10-recover, Q8-recover, S1 REFUSAL·RECOVERED |
| 동기 거부 `recover_selected`(inspection_error) → `_show_refusal` | `refresh_sessions()`(`:811`) | 예(재조회·inventory 항목) | 목록 실패 문구 | `main.py:864-867`, `:809-811` | LT-06, S1 REFUSAL-SYNC |
| `finalize_selected` | `_finalize_allowed`(inventory), worker `finalize_unfinished`(`:949`), `chunks`·`capture_health`; done `refresh_sessions()`(`:966`), `get_session`(`:970`) | 예 | 버튼 비활성 또는 "작업 실패" | `main.py:933-983` | R10-finalize, Q8-finalize, S1 FINALIZED |
| `show_track_health_details` | worker `capture_health`, `capture_health_details`(`:824-826`), 제어 pool | 예(`capture_health_details`) | `StateConflict(...UNAVAILABLE)` → "작업 실패" | `main.py:813-856` | Q8-track-health-detail |
| `export_selected` | `_export`(`:997`) | 조건부(schema 2 → 예) | "작업 실패" | `main.py:985-1001`, `cli.py:247-256` | S1 EXPORTED |
| 선택 slot `_session_selected` | `get_session`(`:775`), `chunks`(`:776`), `ai_bridge.selection`(`:777`), `capture_health`(`:797`), 앞의 `_update_controls`(`:758`→`:492`) | 아니오 | 영수증 만료와 무관. 손상 journal이면 `ValidationError(...UNAVAILABLE)`로 안전 문구(`:778-784`) | `main.py:746-799` | T1 R2~R5, Q1·Q4·Q4S·Q1S·QG·Q9 |
| `_tick` | `_request_history()`(`:1415`), `ai_bridge.tick()`(`:1421`), `chunks`(`:1439`) | `chunks`는 아니오. `_request_history`는 due면 감사 task를 `_inventory_pool`에 넣는다 | — | `main.py:1414-1457` | R6·R7·Q2·L·C16W·O1 관측·LT-05 |
| `pause_resume` | `get_session`(`:574`), done `refresh_sessions()`(`:579`) | `get_session` 아니오, 재조회 예 | — | `main.py:571-583` | R9, C16W, L05 |
| `start_recording` done / `stop_recording` done | `refresh_sessions()`(`:565`, `:597`) | 예(재조회) | — | `main.py:537-601` | 녹음이 있는 모든 행(D∈{A,P,E}, L, C16W, Q9, S1 STARTED) |
| `_power_event` | suspend·resume 모두 `history.set_suspended(True)` + `invalidate_deletion_history()`, resume이면 `set_suspended(False)` + `_request_history(force=True)` | 제품이 **무효화** | suspend 뒤에는 coordinator가 suspended라 `_request_history()`가 None(`history.py:55-56`). `_drain_power`→`paused`→`refresh_sessions()`(`main.py:447-452`)의 목록이 실패 | `main.py:419-440`, `history.py:118-121` | LT-07, LT-08(`:434`·`:436` 경로) |
| `closeEvent` | `history.close()`(`:1473`), shutdown이 `_inventory_pool.waitForDone()`(`:1498`) | — | 닫힌 뒤 `_request_history()`는 None | `main.py:1463-1505`, `history.py:113-116` | O1-K2, QG |

## §3 b·c 행별 표

### 3.0 범주

- **핵심(C):** 행의 동작이나 oracle 경로가 §1.2 "예" 메서드를 직접 부른다. 만료되면 관측 결과가 바뀐다.
- **전제(P):** 창 생성 목록, 목록에서 세션 선택, inventory 항목, 작업 뒤 재조회가 영수증을 쓴다. 주 oracle 자체는 영수증과 무관하다. 그래도 만료되면 선택이 사라지거나(`main.py:733-737`) 실패 문구가 바뀌므로 READY를 전제로 둔다.
- **예외(E):** 의도적으로 손상 이력(`.tmp-`)을 만들거나 제품 동작이 영수증을 무효화한다. 그 뒤 HISTORY_UNAVAILABLE 계열 관측을 기대한다. 손상 **전에는** READY가 필요하다.
- **주입 X1·F3는 예외가 아니다.** `ValidationError("DELETION_HISTORY_UNAVAILABLE")`를 한 호출 지점에 monkeypatch로 넣는 것일 뿐이고, 나머지 호출은 실제 READY를 전제로 한다. 오히려 실제 만료가 같은 code를 내면 행이 공허하게 통과할 수 있다(R8-X1, G05-RT-FAIL, O1-K1-F3) [추론].

### 3.1 단위 b(120)

| 가족(행 수) | 목록 조회 | 삭제 관리 | Job 전이 | 영수증 | 예외 | 권장 fixture | 근거·메모 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T1-R2 선택 `get_session` (15: X1,X2,X3,X6,X7 × N,A,E) | 예(선택 대상 목록, A·E는 시작·정지 재조회) | 아니오 | 아니오 | P | 아니오(X1 주입) | 행마다 새 창. D=N 5행만 공유 창+audit() 허용 가능 | `main.py:775`, `:565`, `:597` |
| T1-R3 `chunks` (6: N) | 예(선택) | 아니오 | 아니오 | P | 아니오 | 새 창(공유+audit() 허용 가능) | `:776` |
| T1-R4 `ai_bridge.selection`→`content.load` (4: N) | 예(선택) | 아니오 | 아니오 | P | 아니오 | 새 창(공유+audit() 허용 가능, 패널 상태 누수 주의) | `:777`, `ai_bridge.py:468-474` |
| T1-R5 `capture_health` (6: N) | 예(선택) | 아니오 | 아니오 | P | 아니오 | 새 창(공유+audit() 허용 가능) | `:797` |
| T1-R6 `_tick` `ai_bridge.tick` (8: X1,X2,X5,X7 × N,A) + R6-XO 1 | 예(선택, A는 재조회) | 아니오 | 아니오(`list_for_session`만) | P | 아니오 | 새 창. N 4행만 공유 허용 가능 | `:1421`, `ai_bridge.py:1364-1370` |
| T1-R7 `_tick` `chunks` (18: A,P,E) | 예(시작·일시정지·정지 재조회) | 아니오 | 아니오 | P | 아니오 | 행마다 새 창(녹음 상태) | `:1439`, `:565`·`:579`·`:597` |
| T1-R8 `list_sessions` (3: X1,X6,X7 × N) | **예(주입 대상 자체)** | 아니오 | 아니오 | **C** | 아니오. X1은 실제 만료와 같은 code라 공허 통과 위험이 가장 큼 | 새 창(공유+audit() 허용 가능) | `:703-708`. 주입 밖 inventory 실패도 같은 문구(`:672-678`)를 쓴다 |
| T1-R9 `pause_resume` `get_session` (8: X1,X2,X6,X7 × A,P) | 예(done 재조회) | 아니오 | 아니오 | P | 아니오 | 행마다 새 창 | `:574`, `:579` |
| T1-R10 복구·확정 callback (6: X1,X2,X3 × recover, finalize) | 예(done 재조회) | **예(복구·확정은 관리 작업)** | 아니오 | **C**(`recover_session`·`finalize_unfinished`가 영수증을 요구. 만료면 done에 도달하지 않음) | 아니오 | 행마다 새 창 | `:873`, `:949`, `library.py:1455` |
| T2-Q1 (3: N,A,E) | 예 | 아니오 | 아니오 | 손상 전 READY | **예(실제 `.tmp-` → `get_session`이 `ValidationError(...UNAVAILABLE)`, 영수증 무효화)** | 행마다 새 창(손상이 창·Library를 오염) | `library.py:1043-1059`, `:1134-1137`, `test_pending_deletion_ui.py:454-456` 기법 |
| T2-Q2 Q1+tick×3 (3) | 예 | 아니오 | 아니오 | 손상 전 READY | **예** | 행마다 새 창 | `_tick()`마다 `_request_history()`가 due면 감사 task 추가(`main.py:1415`) |
| T2-Q3 손상 제거→‘새로고침’→B 정상 (2: N,E) | 예 | 아니오 | 아니오 | 손상 전 READY, 끝에 fresh 감사 뒤 다시 READY | **예**(손상 구간) | 행마다 새 창 | `main.py:314`, `:607-612`, `:643-646` |
| T2-Q4 늦은 정상·늦은 실패 (2) | 예(A·B·C 목록) | 아니오 | 아니오 | P | 아니오([추론] 늦은 실패는 주입. 실제 손상으로 만들면 예외로 옮김) | 행마다 새 창 권장. 순서 단언은 §6 | `_inventory_pool` FIFO |
| T2-Q4S (2) | 예 | 아니오 | 아니오 | **C**(C의 DIRECTORY_ONLY 표시는 `unfinished_inventory` 결과에 의존) | 아니오 | 행마다 새 창 | `main.py:768-773`, `:664` |
| T2-Q7 inventory·pending complete 중 실패 (2) | **예(관찰 대상 자체)** | 예(pending 관찰) | 아니오 | 손상 전 READY | **예**([추론] T2는 "실제 `.tmp-` 손상"이다. readmodel.md §6.2. 주입으로 구현하면 C로 옮김) | 행마다 새 창 | `main.py:658-695`, `:1083-1104` |
| T2-Q8 명시 상세 경쟁 (3: health, recover, finalize) | 예(done 재조회) | 예(복구·확정) | 아니오 | **C**(`capture_health_details`·`recover_session`·`finalize_unfinished`) | 아니오 | 행마다 새 창 | `main.py:824-826`, `:873`, `:949`. 만료면 최종 details가 "작업 실패"가 되어 oracle과 어긋남 |
| T2-QG 닫기 요청·파괴 (2) | 예(선택) | 아니오 | 아니오 | P | 아니오 | **행마다 새 창 필수**(창을 닫거나 파괴) | `main.py:1463-1505` |
| T2-Q1S 같은 선택 실패 (1) | 예(새로고침 재조회) | 아니오 | 아니오 | **설계 확인 필요** | r2 표기상 예외(T2 "실제 손상 이력"). [추론] 아래 주의 | 행마다 새 창 | 아래 |
| T2-Q9 선택 읽기 보류 중 정지 (1: A) | 예(정지 done 재조회) | 아니오 | 아니오 | P | 아니오 | 행마다 새 창(녹음+보류) | `main.py:597`, §6 |
| L01 창만 | 예(생성자만) | 아니오 | 아니오 | P(oracle 무관) | 아니오 | 행마다 새 창 | `main.py:206` |
| L02~L11 (10) | 예(시작·일시정지·정지 재조회) | 아니오 | 아니오 | P(captured oracle은 `chunks`·메모리 값이라 영수증 무관) | 아니오 | 행마다 새 창 | `main.py:1439-1451` |
| L12 녹음 세션 삭제 뒤 (1) | 예 | **예(`delete_session`)** | 아니오 | **C** | 아니오 | 행마다 새 창 | `main.py:1025` |
| L13 (1) | 예(재조회) | 아니오 | 아니오 | P | 아니오 | 행마다 새 창 | — |
| C16P 순수 함수 (8) | 아니오 | 아니오 | 아니오 | 해당 없음 | 아니오 | 창 없음 | `capture_status` 행 |
| C16W 실제 창 (3) | 예(일시정지·재개 done 재조회) | 아니오 | 아니오 | P | 아니오 | 행마다 새 창 | `main.py:571-583` |

**Q1S 주의 [추론].** r2 기대는 "A 정상 표시 → A 손상 → 새로고침(선택 불변) → details가 안전 문구와 정확히 일치"다(cases.md:101). 손상을 `.tmp-` 이력 손상으로 만들면 `refresh_sessions()`의 동기 `list_sessions`가 `ValidationError`를 낸다. 그러면 목록이 비고(`main.py:703-708`), 선택이 사라져 `currentItemChanged(None)`가 나간다(`:734-737`). `_session_selected`는 None에서 return하므로(`:759-760`) details는 바뀌지 않는다. 따라서 "선택 불변"과 "안전 문구"가 함께 성립할 수 없다. 권고는 둘 중 하나다.

- (a) 손상을 세션 데이터 손상으로 바꾼다. 예: A의 chunk descriptor JSON 손상(X4 자연형)이나 capture_health 원문 손상. 이력은 READY로 두어 목록이 유지되게 한다. 이 경우 Q1S는 예외가 아니라 **C**(재조회 목록에 영수증 필요)다.
- (b) `.tmp-`를 유지하려면 기대를 "목록 실패 문구 + 선택 해제"로 바꾸고, M3 검출은 다른 행에 맡긴다.

### 3.2 단위 c(69)

| 가족(행 수) | 목록 조회 | 삭제 관리 | Job 전이 | 영수증 | 예외 | 권장 fixture | 근거·메모 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O1-K4 기타 `operation(fail)` (16: A0~A3 × F1~F4) | 예(생성자, A2는 녹음 시작 재조회) | 아니오 | 아니오 | P | 아니오(F3·F4는 주입 code) | 행마다 새 창 | `main.py:454-487` |
| O1-K1 삭제 (14: A0~A3 × F1,F3,F4 12 + A0,A1 × F2 2) | **예(C-O3 재조회·oracle의 직접 `list_sessions`)** | **예(`delete_session`·`pending_deletions`)** | 아니오 | **C** | 아니오(F3 주입). MO-5 검출은 재조회가 실제 목록을 돌려줄 때만 가능 | 행마다 새 창 + 삭제 전 READY 단언(r2 c.3 유지) | `main.py:1018-1028`, `library.py:3831`, `:3398` |
| O1-K3 캡처 제어 실패 (3: A0~A2 × F2) | 예(시작 재조회) | 아니오 | 아니오 | P(정지·일시정지는 capture 문맥이라 영수증 무관) | 아니오 | 행마다 새 창(녹음) | `library.py:1245-1251` |
| O1-K2 종료 실패 (2: A0,A1 × F2) | 예(생성자) | 아니오 | 아니오 | P | 아니오 | **행마다 새 창 필수**(`_closing_requested`가 되돌아가지 않음) | `main.py:1470-1505` |
| LT-01·02·04 (3) | 예(생성자) | 아니오 | 아니오 | P | 아니오 | 행마다 새 창 | 일반 operation |
| LT-03 실패 → 결과 있는 성공 (1) | 예 | 경로에 따름 | 아니오 | P. [추론] 성공 경로가 RECOVERED·FINALIZED·EXPORTED면 C | 아니오 | 행마다 새 창 | r2에 경로 미지정 |
| LT-05 결과가 재주장 alert·tick 3회 뒤 유지 (1) | 예 | 아니오 | 아니오 | P | 아니오 | 행마다 새 창 | `main.py:1415-1424` |
| LT-06 동기 거부가 교체 (1) | **예(inspection_error 항목 + `_show_refusal` 재조회)** | 아니오 | 아니오 | **C** | 아니오 | 행마다 새 창 | `main.py:864-867`, `:809-811` |
| LT-07 절전 연쇄 (1) | 예(`paused` 재조회) | 아니오 | 아니오 | suspend 전 READY | **예(제품이 무효화: `_power_event`가 `invalidate_deletion_history` + coordinator suspended)** | **행마다 새 창 필수**. suspended 동안 `audit()`의 `_request_history()`는 None이라 READY 단언이 실패함 | `main.py:419-452`, `history.py:55-56`, `:118-121` |
| LT-08 범위 밖 경로 (1) | 예 | 아니오 | 아니오 | 절전 전 READY | **예**(`:434`·`:436` 전원 알림 경로가 `_power_event`를 탐). `:542`·`:1466` 부분만 떼면 P | **행마다 새 창 필수** | 계약 C-O8 |
| G05 alert × 4결과 (8: A0,A1 × DONE, PENDING-ROW, PENDING-NOROW, NOTFOUND) | 예 | **예** | 아니오 | **C**(NOT_FOUND도 `_require_history` 뒤 판정) | 아니오 | 행마다 새 창(template 복제 root에 새 Library) | `library.py:3831-3840`, `test_pending_deletion_ui.py:96-104` 선례 |
| G05 재시도 (4: A0,A1 × RT-DONE, RT-FAIL) | 예 | **예(`retry_deletion`)** | 아니오 | **C**. 시작 조건 `_pending_unconfirmed=False`도 영수증 필요 | 아니오. [추론] RT-FAIL을 Blocker(PermissionError)로 만들면 예외 아님. 만료 시 `_retry_one`이 "DELETION_HISTORY_UNAVAILABLE"을 실패로 보여 공허 통과 위험 | 행마다 새 창 | `main.py:1240-1302` |
| S1 DEVICES (2) | 예(생성자만) | 아니오 | 아니오 | P | 아니오 | 행마다 새 창 | `main.py:520-535` |
| S1 STARTED (2) | 예(started 재조회) | 아니오 | 아니오 | P | 아니오 | 행마다 새 창 | `:560-565` |
| S1 REFUSAL 비동기 (2) | 예 | 예(관리 거부) | 아니오 | **C**(`_admit_session`이 거부 판정 전에 영수증 검사. 만료면 거부 문구 대신 "작업 실패") | 아니오 | 행마다 새 창 | `library.py:1455`, `main.py:874-879` |
| S1 REFUSAL-SYNC (2) | **예** | 아니오 | 아니오 | **C**(inspection_error 항목 + 재조회) | 아니오 | 행마다 새 창 | `main.py:864-867` |
| S1 RECOVERED (2) | 예 | 예 | 아니오 | **C** | 아니오 | 행마다 새 창 | `:873` |
| S1 FINALIZED (2) | 예 | 예 | 아니오 | **C** | 아니오 | 행마다 새 창 | `:949` |
| S1 EXPORTED (2) | 예(생성자) | 아니오 | 아니오 | **C**(schema 2 health면 `capture_health_details`) | 아니오 | 행마다 새 창 | `cli.py:247-256` |

### 3.3 가족 단위 집계

| 단위 | 가족 | 행 | 창 사용 | 영수증 필요(C+P, 예외 제외) | 그중 C | 예외(E) | 설계 확인 | 해당 없음 | Job 전이 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| b | T1 | 75 | 75 | 75 | 9(R8 3, R10 6) | 0 | 0 | 0 | 0 |
| b | T2 | 21 | 21 | 10(Q4 2, Q4S 2, Q8 3, QG 2, Q9 1) | 5(Q4S 2, Q8 3) | 10(Q1 3, Q2 3, Q3 2, Q7 2) | 1(Q1S) | 0 | 0 |
| b | L | 13 | 13 | 13 | 1(L12) | 0 | 0 | 0 | 0 |
| b | C16P | 8 | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| b | C16W | 3 | 3 | 3 | 0 | 0 | 0 | 0 | 0 |
| **b 합** | | **120** | **112** | **101** | **15** | **10** | **1** | **8** | **0** |
| c | O1 | 35 | 35 | 35 | 14(K1) | 0 | 0 | 0 | 0 |
| c | LT | 8 | 8 | 6 | 1(LT-06) | 2(LT-07, LT-08) | 0 | 0 | 0 |
| c | G05 | 12 | 12 | 12 | 12 | 0 | 0 | 0 | 0 |
| c | S1 | 14 | 14 | 14 | 10 | 0 | 0 | 0 | 0 |
| **c 합** | | **69** | **69** | **67** | **37** | **2** | **0** | **0** | **0** |

- 예외 행도 손상·절전 **전에는** READY가 필요하다. 그래서 "창을 쓰는 모든 행은 행동 전 READY"가 b 112행·c 69행 모두에 걸린다.
- 삭제 관리(삭제·재시도 구동) 행: b는 L12 1행. b의 R10·Q8 복구·확정 9행도 관리 작업이다. c는 O1-K1 14 + G05 12 = 26행. c의 S1 REFUSAL·RECOVERED·FINALIZED 6행도 관리 작업이다.
- Q1S는 §3.1 주의의 (a)를 택하면 C로, (b)를 택하면 예외로 센다.

## §4 단위 a 결론

- `src/recoryn/ui/privacy.py`는 Library·JobStore를 import하거나 부르지 않는다. "library"는 범위 콤보 값(`:686`, `:1066-1067`, `:1078-1135`)뿐이다 [확인, grep].
- 패널의 view 사실은 `ConsentStore`가 읽는다. 세션 "deleted"·"checking" 판정은 security DB의 `security_sessions`·`deleted_sessions`와 `deletion-journal` 디렉터리 이름(`<id>.json`, `.tmp-`)을 직접 본다. Library 영수증이 아니다(`security/consent.py:566-588`) [확인].
- 기존 시험 fixture
  - `tests/ui/test_privacy_ui.py:71-88`: 행마다 standalone `PrivacyPanel`(ConsentStore+CostLedger)이고 MainWindow·Library가 없다 [확인].
  - r2가 지정한 helper `tests/ui/test_consent_scope_ui.py:129-183`의 `panel`도 같다 [확인].
  - G2C `.tmp-` 행의 선례는 `tmp_path/"deletion-journal"`에 파일을 쓰는 방식이다(`test_consent_scope_ui.py:588-590`) [확인].
  - 같은 파일에서 Library를 여는 곳은 `:829` 한 행(스트리밍 전송)뿐이고 G2 가족과 무관하다.
- G2A·G2B·G2C·G2S의 사건(sX = `select_session`, P, T, R = view 응답, cfg, refresh = `_action(k,"refresh")`)은 목록 조회·삭제·Job 전이를 하지 않는다(r1 cases-draft §3.1~3.3, contract a.1) [확인].
- **결론:** a 276행에는 영수증 전제가 걸리지 않는다. 계약 r3에는 "단위 a는 standalone 패널 fixture이고 Library 영수증과 무관"이라고 적고, G2C의 `.tmp-`는 ConsentStore 판정용 파일 fixture이지 Library 이력 손상이 아님을 구별하면 된다. 단서가 하나 있다. a 시험이 MainWindow 경유(`ai_bridge.selection`→`privacy.select_session`, `ai_bridge.py:468-474`)로 바뀌면 선택 전 목록이 영수증을 쓰므로 b와 같은 전제가 필요해진다.

## §5 fixture 선례와 권장 계약 문장

### 5.1 선례

| 모듈 | 창 범위 | Library 범위 | timer.stop | audit 구동 | settle 조건 | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| `tests/ui/test_desktop_ui.py` | 시험마다 새 창 | 시험마다 `with Library(tmp_path/...)` | 대부분 안 함(실제 timer가 감사를 돌림). `:176`만 매개변수로 정지 | 없음 | busy | `:21-23`(module은 application뿐), `:39-40`, `:59-60`, `:96-98`, `:172-177`, `:26-32` |
| `tests/ui/test_track_health_ui.py` | 시험마다 새 창 | 시험마다 새 Library | 함(`:68`, `:145`, `:222`, `:264`) | 없음 | `_inventory_loading`, busy | `:112-114`, `:143-145`, `:251-308` |
| `tests/ui/test_recovery_ui.py` | 시험마다 새 창(function `opened`) | function `library` | 함(`:403`) | 없음 | busy·`_inventory_loading` | `:37-53`, `:388-410` |
| `tests/ui/test_pending_deletion_ui.py`(G05, c 회귀 대상) | 시험마다 새 창(`Windows.open`) | module template을 복제한 root에 시험마다 새 Library | 함(`:102`) | 없음 | busy·`_inventory_loading`·`_pending_loading` | `:53-55`, `:71-78`, `:96-122` |
| `tests/ui/test_device_policy_ui.py`(fb6c500) | **module 공유** `senv` | module 공유 | 함(`:164`) | **`SEnv.audit()`**(`:264-275`)을 행 시작에 호출(`:388`) | `spin` 기본 30 s(`:69-75`) | `:326-335` |
| `tests/ui/test_resource_policy_ui.py`(cbd4d23) | **module 공유** `env` | module 공유 | 함(`:91`) | **`Window.audit()`**(`:131-142`, G16과 바이트 동일)을 `:230`·`:572`에서 호출 | — | `git show cbd4d23:…` `:170-185` |

- 새 창 선례(desktop·track_health·recovery·pending_deletion)는 Library도 시험마다 새로 열기 때문에 생성 직후 영수증이 새것이다. 그래서 audit 구동 없이도 잠복 결함이 없었다 [확인·추론].
- 공유 창 선례 두 곳은 모두 timer를 멈춘 module 공유 창에서 30 s 만료로 실패한 뒤 `audit()`을 더했다(fb6c500·cbd4d23 commit 메시지, `docs/reviews/test-g16s-audit-01-review.md` 추가분) [확인].
- `audit()`은 coordinator가 due로 판단할 때만 감사를 시작한다. due가 아니면 `_last_requested`를 갱신하지 않고 곧바로 READY만 단언한다(`history.py:57-64`) [확인].

### 5.2 권장 계약 문장(그대로 넣을 수 있는 한국어)

1. GS-P01b·GS-P01c의 창을 쓰는 모든 행(b 112행, c 69행)은 삭제 이력 영수증이 유효하다는 전제에서 시작한다. 창 생성과 새로고침이 `list_sessions`·`unfinished_inventory`·`pending_deletions`를 부르고, 삭제·재시도·복구·확정·건강 상세·내보내기는 그 자체로 영수증을 요구하기 때문이다(`library.py:1369-1370`·`:1121`·`:3398`·`:3831`·`:1455`·`:1928-1931`). 두 단위에는 Job 전이 행이 없다.
2. 두 모듈의 기본 fixture 범위는 **행마다 새 창**이다. 행마다 Library를 새로 열고(또는 module template을 복제한 root에서 새로 열고) `MainWindow`를 만든 뒤 `timer.stop()`을 한다. busy·`_inventory_loading`·`_pending_loading`이 풀리고 `_history_tasks`가 빌 때까지 settle한 다음, 행 동작 전에 `library.deletion_history_status() == {"status": "READY", "code": ""}`를 단언한다. 공유 Library에 새 창만 여는 방식은 쓰지 않는다.
3. GS-P01b에서 실행 시간 때문에 창을 공유한다면, 공유는 녹음 객체가 없는(D=N) T1 주입 행(R2-N·R3·R4·R5·R6-N·R8, 28행)으로 한정한다. 행 시작마다 공개된 `audit()` 구동을 쓴다(창의 `_request_history()` → `_history_tasks`가 빌 때까지 대기 → READY 단언, fb6c500 `tests/ui/test_device_policy_ui.py:264-275`와 같은 형태). 녹음·손상·닫기·파괴·절전·삭제·복구·확정 행과 GS-P01c 전체는 창을 공유하지 않는다.
4. 영수증 전제의 예외는 의도적으로 손상 이력을 만들거나 제품이 영수증을 무효화하는 행이다. b의 Q1·Q2·Q3·Q7(10행)과 c의 LT-07·LT-08(2행)이 여기에 든다. 이 행들도 손상·절전 사건 **전에는** READY를 단언하고, 그 뒤에는 HISTORY_UNAVAILABLE 계열 관측(빈 목록과 실패 문구, "삭제 이력 확인 불가", 안전 문구)을 기대로 둔다. Q3은 손상을 제거하고 ‘새로고침’ 감사가 끝난 뒤 다시 READY를 단언한다.
5. T1의 X1과 O1의 F3처럼 한 호출 지점에 주입한 `ValidationError("DELETION_HISTORY_UNAVAILABLE")`는 예외 행이 아니다. 주입 지점 밖의 호출이 실제 만료로 같은 code를 내면 행이 공허하게 통과하므로, 이 행들도 READY 전제를 지킨다. 주입 지점이 1회 이상 호출됐는지는 보조로 확인한다.
6. `_inventory_pool`(max 1)에 선택 읽기를 barrier로 보류한 동안에는 `audit()`을 부르지 않는다. 감사 task가 같은 직렬 pool 뒤에 줄 서므로 대기가 끝나지 않는다. 실행 순서를 단언하는 행(Q4·Q4S·Q8·QG·Q9)은 보류 전에 감사와 settle을 끝내고, 순서 기록 대상을 선택 읽기 task로 한정한다(§6).

## §6 `_inventory_pool` 간섭과 권장

### 6.1 사실

| 항목 | 사실 | 근거 |
| --- | --- | --- |
| pool | `_inventory_pool` max 1. 이력 감사·inventory·pending 세 사용자가 기본 priority로 `start(task)`하고 결과는 QueuedConnection. GS-P01b C-R1이 선택 읽기를 더한다 | `main.py:164-165`, `:656`, `:695`, `:1104`. 계약 r2 C-R1 [확인] |
| 감사 task 진입점 | ① 생성자 `:211`(READY로 시작하면 due 아님) ② `_tick()` 첫 줄 `:1415`(마지막 요청 후 5 s 이상이면 due) ③ ‘새로고침’ fresh `:611` ④ `_power_event` resume force `:430` ⑤ 완료 뒤 following `:649-650` ⑥ 시험의 `audit()` | `history.py:54-74`, `:102-111` [확인] |
| due가 아닌 요청 | None을 반환하고 `_last_requested`를 바꾸지 않는다 | `history.py:63-64` [확인] |
| 감사 완료의 부수효과 | 현재 요청이고 닫히지 않았으면 history_status를 쓴다. READY이고 `_history_needs_refresh`이면 `refresh_sessions()`를 부른다. 그러면 `_render_sessions`가 같은 선택이면 `_session_selected()`를 다시 부른다 | `main.py:633-650`, `:733-740` [확인] |
| 같은 선택 재렌더 | C-R1은 `_session_selected` 호출마다 선택 읽기 세대를 올린다(같은 선택 포함) | 계약 r2 C-R1 [확인] |
| 닫기 | shutdown이 `_inventory_pool.waitForDone()`으로 보류된 읽기를 기다린다 | `main.py:1498`. r2 unit-b.md §1.5 [확인] |

### 6.2 행 설계 영향 [추론]

- **Q4(실행 순서 = 제출 순서).** 시험이 `_tick()`을 부르거나 행이 생성·마지막 요청 후 5 s를 넘기면, 감사 task가 선택 읽기 B와 C 사이 FIFO에 끼어든다. 원시 pool 순서 기록은 시간에 따라 달라지고, 선택 읽기만의 상대 순서(B→C)는 바뀌지 않는다. 감사가 READY이고 `_history_needs_refresh`이면 완료 뒤 `refresh_sessions()`가 같은 선택 재렌더로 세대를 올린다. 그러면 진행 중이던 C 결과가 버려지고 새 읽기가 하나 더 줄 선다. 이 경우 "최종은 C" 기대는 유지되지만 순서 기록에 항목이 더 생긴다.
- **Q4S.** C의 DIRECTORY_ONLY 표시는 inventory 결과(`_inventory`)에 의존한다. 감사나 inventory 완료가 행 도중에 `_render_sessions(items)`를 다시 부르면 동기 경로가 다시 그려진다. 행 시작 전에 inventory·pending·감사가 모두 settle되어야 한다.
- **Q8.** 명시 상세는 제어 pool(`operation`)에서 돌므로 `_inventory_pool` FIFO와 무관하다. 하지만 복구·확정 done의 `refresh_sessions()`(`:894`, `:966`)가 같은 선택 재렌더로 선택 읽기를 하나 더 만든다. 이것은 제품 경로이고 C-R1d(적용 시점 `_review_details`)가 다룬다. 감사 task가 끼어도 C-R1d 판정은 같다. 영수증 자체는 §3 C라서 READY가 필수다.
- **QG.** 닫기 요청 뒤 `history.close()`로 새 감사가 생기지 않는다. 보류 전에 감사를 끝내지 않으면, 닫기 shutdown의 `waitForDone`이 보류된 선택 읽기와 그 뒤에 줄 선 감사까지 기다린다. barrier 해제 순서를 그만큼 정확히 짜야 한다.
- **Q9.** 정지는 제어 pool이라 즉시 dispatch된다. 정지 done의 `refresh_sessions()`가 inventory·pending task를 보류된 선택 읽기 뒤에 줄 세우고, 동기 `list_sessions`는 READY여야 선택이 유지된다.
- **교착.** `audit()`은 `_history_tasks`가 빌 때까지 기다린다. 선택 읽기가 barrier로 보류된 동안 감사를 시작하면 감사 task가 그 뒤에서 기다리므로, `spin`이 시간 초과(30 s)로 실패한다.

### 6.3 권장 처리

1. **행 시작 순서.** 창 생성 → `timer.stop()` → settle(busy·`_inventory_loading`·`_pending_loading` False, `_inventory_tasks`·`_pending_tasks`·`_history_tasks` 빔) → `audit()` 또는 READY 단언 → 행 동작. 행마다 새 창·새 Library이면 생성 후 5 s 동안 `audit()`이 감사를 만들지 않으므로 READY 단언과 같다(`history.py:52`, `:57-64`). pool에 감사가 끼지 않는 구간도 그만큼 확보된다.
2. **순서 단언에서 감사 제외.** Q4의 "실행 순서 기록"은 선택 읽기 task만 기록한다. 예를 들어 Library `get_session`·`chunks`·`capture_health` spy에 session id와 thread를 남기거나, 선택 읽기 Task 생성 지점을 기록한다. `HistoryAuditCoordinator.execute`·`unfinished_inventory`·`pending_deletions` 실행은 기록에서 뺀다.
3. **순서 구간에서 `_tick()` 금지.** 순서 민감 구간(B 보류부터 C 적용까지)에서는 `_tick()`을 부르지 않는다. 불러야 한다면 그 행은 시작 5 s 안에 끝나야 한다는 조건을 둔다. 공유 창이면 `audit()`이 due가 아닐 때 5 s 창을 다시 열어 주지 않으므로 이 조건을 보장하지 못한다. 확실히 비우려면 `_request_history(force=True)` 뒤 대기하는 변형이 필요하다. 이것은 공개된 `audit()`과 다른 helper라 쓰려면 계약에 따로 적는다.
4. **보류 중 감사 금지.** barrier 보류 중에는 `audit()`·`refresh_sessions(fresh_history=True)`·`_power_event`를 부르지 않는다. 부른다면 그 task가 보류 뒤에 줄 선다는 것을 기대에 넣는다.
5. **`_history_needs_refresh` False 확인.** 순서 행 시작 때 `window._history_needs_refresh is False`를 단언한다. 그러면 감사 완료가 `refresh_sessions()`를 연쇄로 부르지 않는다.
6. **계약 r2 cases.md:107 보강.** "Q4의 실행 순서 단언으로 근거를 남긴다"를 "선택 읽기 task 사이의 실행 순서"로 좁힌다. 감사·inventory·pending task가 끼어드는 것은 정상 동작이라고 적는다.

## §7 확인 범위·한계

- 정적 읽기와 grep만 했다. pytest·probe·변이·실제 시간 측정은 0이다. §2.1의 6, §3의 공허 통과 위험, Q1S 모순, §6.2는 코드 흐름 추론이며 실행으로 확인하지 않았다.
- Q4 "늦은 실패", Q7, LT-03, G05 RT-FAIL의 실패 생성 방식은 r2·r1 문서에 확정되어 있지 않다. 표의 예외 여부는 각 행의 [추론] 가정(T2=실제 `.tmp-` 손상, RT-FAIL=Blocker)에 따른다. 구현 방식이 바뀌면 그 행의 범주(C·P·E)를 다시 매긴다.
- 행 수는 r2 `work/case-ids-r2.json`(b 120, c 69, a 276) 기준이다. 같은 폴더의 r3 `work/` 산출물은 읽지 않았으므로, r3에서 ID가 바뀌었으면 §3.3 집계를 다시 맞춘다.
- b 112행을 행마다 새 창·새 Library로 돌릴 때 60 s 모듈 예산 안에 드는지는 재지 않았다. 예산을 넘으면 §5.2-3의 D=N 공유 창 선택지를 쓴다.
- main.py 행 번호는 fb6c500이다. QTIMER `4d7b297` 공개 뒤에는 +3(475~1481)·+7(1488~)로 옮긴다. cbd4d23(공개 후보)의 `Window.audit()`은 `git show`로 읽었으며 main에는 아직 없다.
- privacy.py는 grep과 ConsentStore 판정부만 읽었고 전체를 정독하지 않았다. 결론은 "Library 호출 0"이라는 grep 결과에 기댄다.
