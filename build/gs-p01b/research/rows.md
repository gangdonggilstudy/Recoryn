# GS-P01b 경우의 수 120행 명세 통합(하위 에이전트 조사)

- **상태:** 조사 결과다. 계약·시험·제품은 바꾸지 않았다. 결론은 상위 세션(p8)이 직접 확인한다. 자기 최종 승인 0.
- **쓰기:** 이 파일과 같은 폴더의 `rows.json`(ID별 dict 120개, 이 문서 §4 표의 원본) 두 개뿐이다.
- **실행:** 시험·빌드·변이 실행 0. 파이썬은 `-I`로 ID 집계·L 산술·이 문서 표 생성에만 썼다.
- **입력(sha256 앞 16자리, 모두 `build/gs-p01-contract/` 기준):** r4 `cases.md` `4df90e708bce0594`, r4 `contract.md` `cc36dc486c8ae2cc`, r4 `work/case-ids-r4.json` `6829e22df668054f`, r4 `work/case_ids_r4.py` `11bf12ccd9b79167`, r1 `cases-draft.md` `9db1d73adb93c1b1`, r1 `contract-draft.md` `2cf88689a0775291`, r2 `cases.md` `ece0b701cce99ef2`, r2 `research/unit-b.md` `f743531e2c8ae451`, r3 `cases.md` `5ba43021fe8fad36`, r3 `contract.md` `07015d90e3a51dac`, `decisions-r1.json` `512c4d517271464c`, `decisions-r2.json` `cc12dc1f3413cf7e`, r1 `research/readmodel.md` `83c093c30e20fa40`, r1 `research/warning.md` `f53ba8b36034dec1`, OBS1-FIX r2 `case-space.md` `438d02d5382b2d88`.
- **BASE:** OBS1-FIX 공개 후보 `6a69f8ce3e5cd9e3fc6aebc05a53a2e024432549`. 사본 `build/gs-p01b/run/base-lf`의 `src/recoryn/ui/main.py` sha256 `91d9ee8f…`가 `git show 6a69f8c:src/recoryn/ui/main.py`와 같음을 확인했다. 아래 "BASE 행"은 이 파일의 줄이다. 원 문서의 행 번호는 fb6c500 기준이라 BASE와 다르다.
- **표기:** [원문] 원 문서에 그대로 있음. [BASE 원문] BASE 소스에 있으나 계약 문서에는 리터럴이 없음. [추론] 정적 읽기에 근거했고 실행하지 않음. 출처는 `파일:줄`이다. 파일 이름만 적으면 `build/gs-p01-contract/` 아래다.

## 0. 요약

- **120행 확정.** `r4/work/case-ids-r4.json`의 `ids.b`에서 T1 75, T2 21, L 13, C16P 8, C16W 3, 합계 120을 뽑았다. 스크립트의 `declared` assert와 r4 `cases.md:10`·`:135-140`과 같다. 중복 0.
- **BASE 예상(모두 정적 [추론], L06·L11·L12·L13만 원 문서에 HEAD 값이 있음).**
  - FAIL-D(결함이 oracle로 드러남) **85**: T1 73, T2 8(Q1·Q2·Q4), L 4(L06·L11·L12·L13)
  - FAIL-S(비동기 선택 읽기 보류 seam이 BASE에 없어 행을 만들 수 없음. 최종 상태 oracle만 보면 PASS 가능) **8**: Q4S 2, Q8 3, QG 2, Q9 1
  - PASS(회귀 방지) **25**: T1 R8-X1-N·R8-X6-N 2, Q7 2, Q1S 1, L 9, C16P 8, C16W 3
  - COND **2**: Q3-N·Q3-E. 표시 oracle만이면 PASS, C-R1 spy(GUI thread 직접 읽기 0)를 붙이면 FAIL
  - R2 12·R3 5행의 BASE 실패는 AI 패널(·선택 직후 WAIT) 부가 단언에만 기댄다. 그 단언을 빼면 FAIL-D는 68이다(§5)
- **L 산술 검산:** L02~L13 기대 리터럴과 L06·L11·L13의 HEAD 값, M17·M19·M11 변이 값을 frames×100/rate 분수 산술과 product식 float 서식으로 다시 계산했다. 모두 원문과 같고, 소수 셋째 자리가 정확히 5인 값은 없다(§7).
- **판 사이 불일치**는 §6에 미정·공백 10개(U1~U10)와 정의·리터럴 판 차이 34개로 모았다. 구현에 직접 걸리는 것은 다음 넷이다.
  - R4 실패 때 details 기대가 정해지지 않았다(AP-1에서 worker 읽기는 성공할 수 있음)
  - R2·R3·R5 실패 때 `panel.session_id`가 r1은 {None, 새 id}, r2 이후 C-R2는 None이다
  - R9·R10의 "안전 문구" 리터럴이 어느 판에도 없다
  - C16P의 플래그 3문구 리터럴이 계약 문서에 없다(BASE `status.py`에만 있음)

## 1. 120 ID 확정

| 가족 | 산식(case_ids_r4.py) | 수 | 원문 |
| --- | --- | ---: | --- |
| T1 | R2 5×3 + R3 6 + R4 4 + R5 6 + R6 4×2 + R7 6×3 + R8 3 + R9 4×2 = 68, R10 3×2 = 6, R6-XO 1 | 75 | `r4/work/case_ids_r4.py:73-86`, r4 `cases.md:135` |
| T2 | Q1 3 + Q2 3 + Q3 2 + Q4 2 + Q4S 2 + Q7 2 + Q8 3 + QG 2 + Q1S 1 + Q9 1 | 21 | `case_ids_r4.py:87-97`, r4 `cases.md:136`·`:217-224` |
| L | L01~L13 | 13 | `case_ids_r4.py:98`, r4 `cases.md:137` |
| C16P | (sf, ack, fail) ∈ {0,1}³ | 8 | `case_ids_r4.py:99` |
| C16W | after-pause, next-tick, after-resume | 3 | `case_ids_r4.py:100` |
| 합계 | | **120** | r4 `cases.md:10` |

- T2 ID에는 `T2` 토큰이 없다(`GSP01B-Q1-N` 형식, r4 `cases.md:212`).
- r1 대비 b는 −13이다. R1 15·R1c 5·Q5 2·Q6 2를 빼고 R6-XO 1·Q4S 2·Q8 3·QG 2·Q1S 1·Q9 1·L13 1을 더했다(r4 `cases.md:17`).

## 2. 공통 정의

### 2.1 녹음 상태 D(r1 `cases-draft.md:139`)

| D | 뜻 | BASE에서 `_update_controls` 읽기(`main.py:499-517`) |
| --- | --- | --- |
| N | 녹음 객체 없음(`recorder.session_id` 없음) | 읽기 0 → IDLE |
| A | 녹음 중(ACTIVE) | 메모리로 판단, 읽기 0 → LIVE |
| P | 일시정지(PAUSED) | 메모리로 판단, 읽기 0 → LIVE |
| E | 끝난 뒤 session_id 유지(ENDED, DB FINALIZED) | GUI thread `get_session` 1회(`:514`). 성공이면 IDLE, 실패면 LIVE_OR_UNKNOWN |

컨트롤 표기는 OBS1-FIX r2 `case-space.md:102-104`을 따른다.

- **IDLE:** 녹음 시작·마이크·시스템·장치 새로고침 활성, 정지·일시정지 비활성(busy 아님).
- **LIVE_OR_UNKNOWN:** 정지·일시정지 활성, 녹음 시작·마이크·시스템·장치 새로고침 비활성.
- D=A·P는 메모리 판단이라 화면은 LIVE_OR_UNKNOWN과 같다. 이 문서에서는 "LIVE"로 적는다. r4는 A·P 행의 컨트롤 기대를 다시 적지 않았으므로 [추론]이다(OBS1-FIX RM-01·RM-05 규칙).

### 2.2 예외 X(r1 `cases-draft.md:139`, 근거 `research/readmodel.md:19-26`)

| X | 예외 | BASE 선택 slot except `(KeyError, ValueError, OSError)`(`main.py:804`)가 잡나 |
| --- | --- | --- |
| X1 | `ValidationError("DELETION_HISTORY_UNAVAILABLE")` | 예(ValueError 계열) |
| X2 | `StateConflict("Session has a deletion intent")` | 예 |
| X3 | `KeyError` | 예 |
| X4 | 다른 `ValidationError`(손상 JSON "Invalid JSON", 손상 descriptor) | 예 |
| X5 | Content 전용 오류: `StateConflict("CONTENT_SESSION_DELETED"/"CONTENT_SESSION_MISSING"/"CONTENT_STORE_CLOSED")`, `ValidationError("UNSUPPORTED_CONTENT_LIBRARY_SCHEMA")` | 예 |
| X6 | raw `OSError`(예 PermissionError) | 예 |
| X7 | raw `sqlite3.Error` | **아니오** |
| XO | 안전 집합 밖 예외(예 `RuntimeError`, r2 `research/unit-b.md:242`). R6-XO 1행만 | 해당 없음 |

제외: X8 `ValueError("Library is closed")`(닫기 뒤에만, r4 `cases.md:163`).

### 2.3 읽기 지점 R(주입 지점)

| R | 무엇 | 원 문서 행(fb6c500) | BASE 행 | 새 구현 위치(계약) | 출처 |
| --- | --- | --- | --- | --- | --- |
| R2 | 선택 slot `Library.get_session(selected)` | `:772` | `:801`(try `:800-811`) | `_inventory_pool` worker 선택 읽기(C-R1). 주입은 worker 선택 읽기 호출 지점으로 한정, GUI `_recording_live` 읽기는 제외(r4 `cases.md:174`) | `cases-draft.md:128`, `research/readmodel.md:37` |
| R3 | 선택 slot `Library.chunks(selected)` | `:773` | `:802` | worker | `cases-draft.md:129` |
| R4 | `ai_bridge.selection(selected)` → privacy `select_session` → `content.load`(`content.py:311`에서 `session_id` 선대입 뒤 store `_live` → `library.get_session`) | `:774` | `:803`(`ai_bridge.py:468-474`) | slot 동기 + 호출 지점 guard(AP-1, GD-24 미판정) | `cases-draft.md:130`, `research/readmodel.md:39` |
| R5 | `Library.capture_health(selected)` | `:794`(try 밖) | `:823`(details f-string 안, try 밖) | worker | `cases-draft.md:131` |
| R6 | `_tick` → `ai_bridge.tick()` | `:1418` | `:1447`(녹음 블록 `:1451-1476`·미터 `:1477-1480`·삭제 대기 `:1481-1483`보다 앞) | 순서 변경 + 안전 집합 격리(C-R4, GD-26 미판정) | `cases-draft.md:132` |
| R6-XO | R6과 같은 지점, XO | — | `:1447` | 격리하지 않음. 단 그 전에 녹음 표시 갱신 | `case_ids_r4.py:86`, r4 `contract.md:260` |
| R7 | `_tick` → `Library.chunks(recording.session_id)`(busy가 아닐 때) | `:1436` | `:1465` | 격리 + C-L 캐시 | `cases-draft.md:133` |
| R8 | `_render_sessions` → `Library.list_sessions()` | `:700`(except `:701`) | `:729`(except `(ValueError, OSError)` `:730`) | 동기 except에 `sqlite3.Error` 추가(C-R9) | `cases-draft.md:134` |
| R9 | `pause_resume` → `Library.get_session(recorder.session_id)` | `:571` | `:600` | guard(C-R5) | `cases-draft.md:135` |
| R10 | 복구·확정 done의 `get_session(selected).state_version` | `:895`·`:967` | `:924`·`:996` | guard(C-R5) | `cases-draft.md:136` |

### 2.4 공통 손 리터럴

| 이름 | 리터럴 | 출처 |
| --- | --- | --- |
| SAFE(C-R2 안전 문구, 정확 일치) | `세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요.` | r4 `contract.md:259`, r1 `contract-draft.md:109`. BASE `main.py:809` |
| WAIT(C-R1b 대기 문구, 선택이 바뀐 경우만) | `세션 상태 확인 중 · 원본과 상태를 변경하지 않습니다` | r4 `contract.md:256`, r2 `research/unit-b.md:176` |
| 금지 부분문자열(응답 전·실패 뒤) | `세션: <이전 id>`, `녹음 상태:`, `확정 청크:`, `건강 정보:` | r4 `contract.md:256` |
| R8 실패 문구(C-R9, 따옴표는 U+2018·U+2019) | `미확정 세션을 확인하지 못했습니다. ‘새로고침’으로 다시 확인하세요.` | r2 `research/unit-b.md:215`. BASE `main.py:733` |
| 건강 대기 | `건강 이력 확인 중 · 원본과 상태를 변경하지 않습니다` | r4 `contract.md:246`. BASE `:847` |
| 건강 결과 꼬리(fixture에 맞는 쪽) | `현재 snapshot 상세 마지막 페이지` 또는 `다음 페이지 있음 · 미조회는 유실 0을 뜻하지 않습니다` | r2 `research/unit-b.md:138` |
| 복구 결과 | `다음 행동: 복구 검토 / 세션 확정 / 세션 삭제` 포함 | r2 `research/unit-b.md:142`(`tests/ui/test_recovery_ui.py:467`) |
| 확정 결과 | `세션을 확정했습니다` 포함, `다음 행동: 내보내기 / 전사 요청 / 세션 삭제` 포함 | r2 `research/unit-b.md:143`(`test_recovery_ui.py:564-565`) |
| captured 접두 | `수락된 오디오 (저장 확정과 별개): ` | r2 `research/unit-b.md:281`. BASE `:1476` |
| captured 초기 | `수락된 오디오: 없음` | `cases-draft.md:175`. BASE `:270` |
| captured 접근성 이름 | `트랙별 수락된 오디오 시간; 경과 시간과 다릅니다` | `cases-draft.md:175`. BASE `:271` |
| 저장 실패 tick indicator | `저장 오류 · 녹음 지속을 확인할 수 없습니다` | `cases-draft.md:182`. BASE `:1459` |
| 저장 실패 warning(alert) | `확정된 원본은 보존됩니다. 정지 후 복구 정보를 확인하세요.` | `cases-draft.md:182`. BASE `:1460` |
| 저장 실패 capture_status | `저장 오류 · 확정된 원본 보존 · 종료 확인 필요` | `cases-draft.md:183`. BASE `status.py:30` |
| C-16c PAUSED | `Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다` | r4 `contract.md:267`, `cases-draft.md:193`. BASE `status.py:38` |
| ack_pending | `종료 확인 대기 · 일부 원본 보존` | **[BASE 원문] 계약 문서에 리터럴 없음.** BASE `status.py:32` |
| failure | `장치 오류 · 일부 원본 보존 · 상태 확인 필요` | **[BASE 원문] 계약 문서에 리터럴 없음.** BASE `status.py:34` |
| QG stderr | `Internal C++ object already deleted` 0회 | r4 `cases.md:153` |
| 미터 | fixture PCM 손계산값(예 int16 0x4000 → 50) | r4 `cases.md:186`, `research/readmodel.md:307` |

### 2.5 공통 oracle(모든 창 행)

- slot 예외는 `sys.excepthook` 수집 0(r4 `cases.md:34`·`:183`). R6-XO만 예외 1건을 기대한다.
- 창을 쓰는 112행은 행 동작 전에 `library.deletion_history_status() == {"status": "READY", "code": ""}`를 단언한다(r4 `contract.md:84`).
  - 공유 창은 D=N T1 28행(R2-N·R3·R4·R5·R6-N·R8)에서만 허용한다. 행마다 공개된 `audit()`를 쓴다(r4 `contract.md:85`).
  - 예외 행 Q1·Q2·Q3·Q7은 손상 전에 READY를 단언한다(r4 `contract.md:86-88`).
  - 순서 행 Q4·Q4S·Q8·QG·Q9는 보류 전에 감사와 settle을 끝내고 `_history_needs_refresh is False`를 단언한다. 보류 중에는 `audit()`를 부르지 않는다(r4 `contract.md:91`).
- 주입 행(X1 포함)도 READY 전제를 지키고, 주입 지점이 1회 이상 호출됐는지 보조로 확인한다. 셈은 주입 대상 호출 지점 기준이다(r4 `contract.md:90`, r4 `cases.md:175`).
- 기대값은 손 리터럴이다. `capture_status`·`track_health_lines`·`_REFUSALS`·`Task.SAFE_CODES` 등을 import해 기대를 만들지 않는다(r4 `cases.md:31`).
- 저장 진실은 DB·journal·세션 폴더 hash와 시험이 직접 부른 조회로 본다(C-R7, r4 `contract.md:263`).

## 3. 가족별 기대 요지

### 3.1 T1(75)

| R | 조작 | 손 기대(수정본) | 필수 변이 | 권고 후보 |
| --- | --- | --- | --- | --- |
| R2·R3·R5 | 이전 선택 A 정상 표시 → B 선택(주입은 B의 worker 선택 읽기) | 선택 직후 details = WAIT(선택 변경). settle 뒤 details = SAFE 정확 일치, 금지 부분문자열 없음. AI 패널 비활성, A 내용 없음, `panel.session_id` ∈ {None, B}(§6 U2). 저장소 hash 불변. 컨트롤 N·E IDLE, A LIVE | M3, M10 | — |
| R4 | 같음(주입은 slot 동기 `content.load`) | AI 패널 초기화: 비활성, `panel.session_id is None`, 전사 표·요약·versions 콤보에 A 내용 없음(GD-25 P-b). excepthook 0. details는 미정(§6 U1) | M4. X7 행은 M5도 | — |
| R6 | `timer.stop()` 뒤 `_tick()` 직접 호출 | excepthook 0. 같은 tick에서 장치·저장 alert, indicator, 미터(fixture PCM), 삭제 대기 갱신 | M6. X7 행은 M5도 | — |
| R6-XO | 같음, XO | 예외 1건(격리 안 함). 그 전에 indicator·captured·alert·미터·삭제 대기가 갱신돼 있음 | 없음(M6 무관 [추론]) | 선택 M6b |
| R7 | `_tick()` | excepthook 0. captured는 C-L 캐시(같은 key의 이전 previous + 현재 수락), 미터·삭제 대기 갱신. 컨트롤 A·P LIVE, E IDLE | M7. X7 행은 M5도 | — |
| R8 | 새로고침(`refresh_sessions`) → `_render_sessions` | `recovery_status` = R8 실패 문구 정확 일치, 세션 목록 빈 상태, excepthook 0 | X7 행만 M5 | — |
| R9 | 일시정지·재개 클릭(`pause_resume`) | slot 밖 예외 0, "안전 문구"(리터럴 없음, §6 U3), "나머지 처리 수행"(의미 미정) | X7 행만 M5 | — |
| R10 | 복구·확정 실행 → done | slot 밖 예외 0, "안전 문구"(리터럴 없음), 나머지 처리 수행(r1: `_update_controls`·`_drain_power`) | 없음 | — |

### 3.2 T2(21)

| 행 | 준비·조작 | 손 기대 | BASE |
| --- | --- | --- | --- |
| Q1-{N,A,E} | A 정상 → 실제 `.tmp-` deletion-journal 잔여(G05-UI-0057 기법) → B 선택 | 선택 직후 금지 부분문자열 없음(WAIT). settle 뒤 SAFE 정확 일치. AI 패널 P-b 초기화. 컨트롤 N IDLE, A LIVE, E LIVE_OR_UNKNOWN(r4 `cases.md:178`) | FAIL-D: AI 패널에 A가 남음 |
| Q2-{N,A,E} | Q1 + `_tick()` 3회 | 매 tick excepthook 0, alert·indicator·미터·삭제 대기 갱신. E는 LIVE_OR_UNKNOWN | FAIL-D: `ai_bridge.tick`의 `panel.load(B)`와 A·E의 `chunks`가 DHU를 `_tick` 밖으로 냄 |
| Q3-{N,E} | Q1 → 손상 제거 → 명시 새로고침(감사 뒤 READY 재단언) → B 정상 표시 | B 정상 상세(O-h). E IDLE(r4 `cases.md:179`). C-R1 spy 부가 권고(r2 `research/unit-b.md:236`) | COND |
| Q4-resB-resC-{late-ok,late-fail} | A → B(worker 안 barrier 보류) → C(비동기) → B 해제 → C 결과 전 관측 → C 결과 | B 해제·적용 직후 details = WAIT(C), B 내용·B 실패 문구 없음. 최종 C. 선택 읽기 task 실행 순서 = 제출 순서 | FAIL-D: 보류 불가, WAIT 없음 |
| Q4S-directory-only-{late-ok,late-fail} | A → B(보류) → C(DIRECTORY_ONLY 동기 표시) → B 해제·적용 | details = C의 DIRECTORY_ONLY 문구 그대로(리터럴 계약 문서에 없음), 패널 비활성 유지, B 적용 0 | FAIL-S |
| Q7-{inventory,pending} | 실제 손상 중 inventory·pending complete | 요청 합치기 계속(`_inventory_loading`·`_pending_loading` 고착 0, 최신 요청 시작), excepthook 0 [추론, 구체 기대 원문 없음] | PASS [추론] |
| Q8-track-health-detail | A 정착 → B 선택(보류) → 건강 상세 요청 → 건강 done → B 해제·적용 | 최종 details = 건강 결과(꼬리 문구), `녹음 상태:`·`확정 청크:` 없음, AI 패널 B, excepthook 0 | FAIL-S |
| Q8-review-details-{recover,finalize} | B 선택(v0 보류) → 복구·확정 → done(내부 `refresh_sessions`가 v1 요청 뒤 review 설정) → v0 해제 → v1 적용 | 최종 details = 복구·확정 결과 문구, v0 버림, `녹음 상태:` 없음 | FAIL-S |
| QG-{closing-requested,destroyed} | 선택 읽기 보류 중 닫기 요청·창 파괴 → 결과 도착 | 적용 0, excepthook 0, stderr `Internal C++ object already deleted` 0 | FAIL-S |
| Q1S-same-selection-failure | A 정상 → A 세션 데이터 손상(이력 READY 유지, inspection_error를 만들지 않는 손상) → 새로고침(선택 불변) | 대기 문구 없이 SAFE 정확 일치, `녹음 상태:` 없음. AI 패널 비활성+유지(GD-25) | PASS [추론] |
| Q9-stop-while-selection-read-pending | D=A, 선택 읽기 보류(worker 함수 안 barrier) → 정지 클릭 | 정지 dispatch·완료, busy False | FAIL-S |

### 3.3 L(13, 48 kHz, frames×100/rate)

| 행 | D | 입력(원문) | 기대 `captured.text()` 정확 일치 | BASE | 출처 |
| --- | --- | --- | --- | --- | --- |
| L01 | N | 창만 연다 | `수락된 오디오: 없음` + 접근성 이름 `트랙별 수락된 오디오 시간; 경과 시간과 다릅니다` | PASS | `cases-draft.md:175` |
| L02 | A | mic 48k 시작, 수락 0 | `수락된 오디오 (저장 확정과 별개): mic 0.00초` | PASS | `:176` |
| L03 | A | mic 480×3 수락, 봉인 전(큰 chunk_frames) | `수락된 오디오 (저장 확정과 별개): mic 0.03초`, 시험이 읽은 `library.chunks` frame 합 0 | PASS | `:177` |
| L04 | A | mic 48k 1440 + system 44.1k 882(441×2) | `수락된 오디오 (저장 확정과 별개): mic 0.03초 · system 0.02초` | PASS | `:178`, `research/readmodel.md:193` |
| L05 | A | L03 → pause(E1 1440 봉인) → resume → 480×2 | `수락된 오디오 (저장 확정과 별개): mic 0.05초` | PASS | `:179` |
| L06 | A | L05 → busy tick | `수락된 오디오 (저장 확정과 별개): mic 0.05초` | **FAIL-D: 0.02**(원문 "HEAD는 0.02다") | r4 `cases.md:143`, `cases-draft.md:180` |
| L07 | E | L05 → stop | `수락된 오디오 (저장 확정과 별개): mic 0.05초` 유지 | PASS | `:181` |
| L08 | A | 480 수락 → 봉인 실패 주입(`ChunkWriter.seal` OSError) | captured `수락된 오디오 (저장 확정과 별개): mic 0.01초`, indicator `저장 오류 · 녹음 지속을 확인할 수 없습니다`, warning `확정된 원본은 보존됩니다. 정지 후 복구 정보를 확인하세요.`, indicator에 "REC" 없음, 봉인 합 0 | PASS | `:182`, `research/readmodel.md:197` |
| L09 | A | L08에서 tick 없이 `_show_capture_status()`만 | indicator `저장 오류 · 확정된 원본 보존 · 종료 확인 필요` | PASS | `:183` |
| L10 | A | 1 frame 수락 | `수락된 오디오 (저장 확정과 별개): mic 0.00초`(REC와 독립) | PASS | `:184` |
| L11 | A | L05 → `chunks` X1 주입 → 480 수락 → tick | `수락된 오디오 (저장 확정과 별개): mic 0.06초`, 같은 tick 미터·삭제 대기 갱신, excepthook 0 | **FAIL-D: 0.05 동결 + 예외**(원문 "HEAD는 0.05에서 멈춘다") | r4 `cases.md:144`, r2 `research/unit-b.md:286` |
| L12 | N | L05 → 현재 녹음 세션 삭제(`recording=None`) → tick | `수락된 오디오: 없음` | **FAIL-D: 0.05 잔류**(원문) | r4 `cases.md:145`, r2 `research/unit-b.md:287` |
| L13 | A | L05 → stop → 같은 mic로 새 녹음 → `chunks` X1 주입 → 480 수락 → tick | `수락된 오디오 (저장 확정과 별개): mic 0.01초`(M17이면 0.04) | **FAIL-D: 0.05 동결 + 예외**(원문 "HEAD … 0.05초(동결)") | r4 `cases.md:146`, r2 `research/unit-b.md:288` |

L14(busy 중 재개 epoch 변경)는 GD-15a 미판정이라 분모 밖이다(r4 `cases.md:165`).

### 3.4 C16P(8, 창 없음, 순수 함수)·C16W(3, 실제 창)

- C16P: `CaptureProgress(control_mode="PAUSED", storage_failed=sf, ack_pending=ack, failure=fail)`. 우선순위 storage_failed > ack_pending > failure > PAUSED(r4 `contract.md:267`).
  - sf=1: `저장 오류 · 확정된 원본 보존 · 종료 확인 필요`
  - sf=0, ack=1: `종료 확인 대기 · 일부 원본 보존` [BASE 원문]
  - sf=0, ack=0, fail=1: `장치 오류 · 일부 원본 보존 · 상태 확인 필요` [BASE 원문]
  - 셋 다 0: `Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다`
- C16W: 실제 창에서 사용자 일시정지 완료 직후 indicator = PAUSED 문구, 다음 `_tick()` 뒤에도 같음, 재개 뒤 그 문구 없음(`cases-draft.md:193`).
- BASE: 8 + 3 모두 PASS [추론]. BASE `status.py:29-38` 분기 순서가 기대 우선순위와 같고, `pause_resume.done`(`main.py:602-605`)과 `_tick`(`:1453`)이 `_show_capture_status`를 부른다. checkpoint의 "C16P·C16W는 회귀 방지 행"과 같다.

## 4. ID별 표(120행, `rows.json`에서 생성)

열: D·X, BASE 예상, 필수 변이(b.4), 권고 후보(M17~M24), 선택 변이, 이력 영수증 범주. 행별 준비·주입·조작·손 기대 전문과 출처는 `rows.json`에 있다.

| # | ID | D | X | BASE | 필수 변이 | 권고 후보 | 선택 | 영수증 | BASE 근거 요지 |
| ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `GSP01B-T1-R2-X1-N` | N | X1 | FAIL-D | M3, M10 | — | — | 공유 허용 | BASE except(:804)가 잡아 details는 SAFE(:808-810)로 같지만, R2 읽기가 ai_bridge.selection(:803)보다 먼저 실패해 AI 패널이 A로 남음(panel.session_id=A, A 내용) → AI 패널 단언 FAIL. 동기라 선택 직후 WAIT도 없음 |
| 2 | `GSP01B-T1-R2-X1-A` | A | X1 | FAIL-D | M3, M10 | — | — | 새 창 | BASE except(:804)가 잡아 details는 SAFE(:808-810)로 같지만, R2 읽기가 ai_bridge.selection(:803)보다 먼저 실패해 AI 패널이 A로 남음(panel.session_id=A, A 내용) → AI 패널 단언 FAIL. 동기라 선택 직후 WAIT도 없음 |
| 3 | `GSP01B-T1-R2-X1-E` | E | X1 | FAIL-D | M3, M10 | — | — | 새 창 | BASE except(:804)가 잡아 details는 SAFE(:808-810)로 같지만, R2 읽기가 ai_bridge.selection(:803)보다 먼저 실패해 AI 패널이 A로 남음(panel.session_id=A, A 내용) → AI 패널 단언 FAIL. 동기라 선택 직후 WAIT도 없음 |
| 4 | `GSP01B-T1-R2-X2-N` | N | X2 | FAIL-D | M3, M10 | — | — | 공유 허용 | BASE except(:804)가 잡아 details는 SAFE(:808-810)로 같지만, R2 읽기가 ai_bridge.selection(:803)보다 먼저 실패해 AI 패널이 A로 남음(panel.session_id=A, A 내용) → AI 패널 단언 FAIL. 동기라 선택 직후 WAIT도 없음 |
| 5 | `GSP01B-T1-R2-X2-A` | A | X2 | FAIL-D | M3, M10 | — | — | 새 창 | BASE except(:804)가 잡아 details는 SAFE(:808-810)로 같지만, R2 읽기가 ai_bridge.selection(:803)보다 먼저 실패해 AI 패널이 A로 남음(panel.session_id=A, A 내용) → AI 패널 단언 FAIL. 동기라 선택 직후 WAIT도 없음 |
| 6 | `GSP01B-T1-R2-X2-E` | E | X2 | FAIL-D | M3, M10 | — | — | 새 창 | BASE except(:804)가 잡아 details는 SAFE(:808-810)로 같지만, R2 읽기가 ai_bridge.selection(:803)보다 먼저 실패해 AI 패널이 A로 남음(panel.session_id=A, A 내용) → AI 패널 단언 FAIL. 동기라 선택 직후 WAIT도 없음 |
| 7 | `GSP01B-T1-R2-X3-N` | N | X3 | FAIL-D | M3, M10 | — | — | 공유 허용 | BASE except(:804)가 잡아 details는 SAFE(:808-810)로 같지만, R2 읽기가 ai_bridge.selection(:803)보다 먼저 실패해 AI 패널이 A로 남음(panel.session_id=A, A 내용) → AI 패널 단언 FAIL. 동기라 선택 직후 WAIT도 없음 |
| 8 | `GSP01B-T1-R2-X3-A` | A | X3 | FAIL-D | M3, M10 | — | — | 새 창 | BASE except(:804)가 잡아 details는 SAFE(:808-810)로 같지만, R2 읽기가 ai_bridge.selection(:803)보다 먼저 실패해 AI 패널이 A로 남음(panel.session_id=A, A 내용) → AI 패널 단언 FAIL. 동기라 선택 직후 WAIT도 없음 |
| 9 | `GSP01B-T1-R2-X3-E` | E | X3 | FAIL-D | M3, M10 | — | — | 새 창 | BASE except(:804)가 잡아 details는 SAFE(:808-810)로 같지만, R2 읽기가 ai_bridge.selection(:803)보다 먼저 실패해 AI 패널이 A로 남음(panel.session_id=A, A 내용) → AI 패널 단언 FAIL. 동기라 선택 직후 WAIT도 없음 |
| 10 | `GSP01B-T1-R2-X6-N` | N | X6 | FAIL-D | M3, M10 | — | — | 공유 허용 | BASE except(:804)가 잡아 details는 SAFE(:808-810)로 같지만, R2 읽기가 ai_bridge.selection(:803)보다 먼저 실패해 AI 패널이 A로 남음(panel.session_id=A, A 내용) → AI 패널 단언 FAIL. 동기라 선택 직후 WAIT도 없음 |
| 11 | `GSP01B-T1-R2-X6-A` | A | X6 | FAIL-D | M3, M10 | — | — | 새 창 | BASE except(:804)가 잡아 details는 SAFE(:808-810)로 같지만, R2 읽기가 ai_bridge.selection(:803)보다 먼저 실패해 AI 패널이 A로 남음(panel.session_id=A, A 내용) → AI 패널 단언 FAIL. 동기라 선택 직후 WAIT도 없음 |
| 12 | `GSP01B-T1-R2-X6-E` | E | X6 | FAIL-D | M3, M10 | — | — | 새 창 | BASE except(:804)가 잡아 details는 SAFE(:808-810)로 같지만, R2 읽기가 ai_bridge.selection(:803)보다 먼저 실패해 AI 패널이 A로 남음(panel.session_id=A, A 내용) → AI 패널 단언 FAIL. 동기라 선택 직후 WAIT도 없음 |
| 13 | `GSP01B-T1-R2-X7-N` | N | X7 | FAIL-D | M3, M10 | — | — | 공유 허용 | sqlite3.Error는 BASE except(:804)에 없어 slot 밖 예외(excepthook 1). details는 A 상세 잔류 |
| 14 | `GSP01B-T1-R2-X7-A` | A | X7 | FAIL-D | M3, M10 | — | — | 새 창 | sqlite3.Error는 BASE except(:804)에 없어 slot 밖 예외(excepthook 1). details는 A 상세 잔류 |
| 15 | `GSP01B-T1-R2-X7-E` | E | X7 | FAIL-D | M3, M10 | — | — | 새 창 | sqlite3.Error는 BASE except(:804)에 없어 slot 밖 예외(excepthook 1). details는 A 상세 잔류 |
| 16 | `GSP01B-T1-R3-X1-N` | N | X1 | FAIL-D | M3, M10 | — | — | 공유 허용 | BASE except(:804)가 잡아 details는 SAFE(:808-810)로 같지만, R3 읽기가 ai_bridge.selection(:803)보다 먼저 실패해 AI 패널이 A로 남음(panel.session_id=A, A 내용) → AI 패널 단언 FAIL. 동기라 선택 직후 WAIT도 없음 |
| 17 | `GSP01B-T1-R3-X2-N` | N | X2 | FAIL-D | M3, M10 | — | — | 공유 허용 | BASE except(:804)가 잡아 details는 SAFE(:808-810)로 같지만, R3 읽기가 ai_bridge.selection(:803)보다 먼저 실패해 AI 패널이 A로 남음(panel.session_id=A, A 내용) → AI 패널 단언 FAIL. 동기라 선택 직후 WAIT도 없음 |
| 18 | `GSP01B-T1-R3-X3-N` | N | X3 | FAIL-D | M3, M10 | — | — | 공유 허용 | BASE except(:804)가 잡아 details는 SAFE(:808-810)로 같지만, R3 읽기가 ai_bridge.selection(:803)보다 먼저 실패해 AI 패널이 A로 남음(panel.session_id=A, A 내용) → AI 패널 단언 FAIL. 동기라 선택 직후 WAIT도 없음 |
| 19 | `GSP01B-T1-R3-X4-N` | N | X4 | FAIL-D | M3, M10 | — | — | 공유 허용 | BASE except(:804)가 잡아 details는 SAFE(:808-810)로 같지만, R3 읽기가 ai_bridge.selection(:803)보다 먼저 실패해 AI 패널이 A로 남음(panel.session_id=A, A 내용) → AI 패널 단언 FAIL. 동기라 선택 직후 WAIT도 없음 |
| 20 | `GSP01B-T1-R3-X6-N` | N | X6 | FAIL-D | M3, M10 | — | — | 공유 허용 | BASE except(:804)가 잡아 details는 SAFE(:808-810)로 같지만, R3 읽기가 ai_bridge.selection(:803)보다 먼저 실패해 AI 패널이 A로 남음(panel.session_id=A, A 내용) → AI 패널 단언 FAIL. 동기라 선택 직후 WAIT도 없음 |
| 21 | `GSP01B-T1-R3-X7-N` | N | X7 | FAIL-D | M3, M10 | — | — | 공유 허용 | sqlite3.Error는 BASE except(:804)에 없어 slot 밖 예외(excepthook 1). details는 A 상세 잔류 |
| 22 | `GSP01B-T1-R4-X1-N` | N | X1 | FAIL-D | M4 | — | — | 공유 허용 | :804가 잡아 details SAFE·패널 비활성이지만 content.py:311 선대입으로 panel.session_id=B, A 표·versions 잔류 → P-b 초기화 단언 FAIL(M4 대상, readmodel.md:39) |
| 23 | `GSP01B-T1-R4-X2-N` | N | X2 | FAIL-D | M4 | — | — | 공유 허용 | :804가 잡아 details SAFE·패널 비활성이지만 content.py:311 선대입으로 panel.session_id=B, A 표·versions 잔류 → P-b 초기화 단언 FAIL(M4 대상, readmodel.md:39) |
| 24 | `GSP01B-T1-R4-X5-N` | N | X5 | FAIL-D | M4 | — | — | 공유 허용 | :804가 잡아 details SAFE·패널 비활성이지만 content.py:311 선대입으로 panel.session_id=B, A 표·versions 잔류 → P-b 초기화 단언 FAIL(M4 대상, readmodel.md:39) |
| 25 | `GSP01B-T1-R4-X7-N` | N | X7 | FAIL-D | M4, M5 | — | — | 공유 허용 | sqlite3.Error는 :804에 없어 slot 밖 예외. content.load 선대입으로 panel.session_id=B, A 표·versions 잔류 |
| 26 | `GSP01B-T1-R5-X1-N` | N | X1 | FAIL-D | M3, M10 | — | — | 공유 허용 | capture_health(:823)가 try 밖이라 모든 X가 slot 밖 예외(excepthook 1). details는 A 상세 잔류, AI 패널은 B로 활성(:812)(readmodel.md:40) |
| 27 | `GSP01B-T1-R5-X2-N` | N | X2 | FAIL-D | M3, M10 | — | — | 공유 허용 | capture_health(:823)가 try 밖이라 모든 X가 slot 밖 예외(excepthook 1). details는 A 상세 잔류, AI 패널은 B로 활성(:812)(readmodel.md:40) |
| 28 | `GSP01B-T1-R5-X3-N` | N | X3 | FAIL-D | M3, M10 | — | — | 공유 허용 | capture_health(:823)가 try 밖이라 모든 X가 slot 밖 예외(excepthook 1). details는 A 상세 잔류, AI 패널은 B로 활성(:812)(readmodel.md:40) |
| 29 | `GSP01B-T1-R5-X4-N` | N | X4 | FAIL-D | M3, M10 | — | — | 공유 허용 | capture_health(:823)가 try 밖이라 모든 X가 slot 밖 예외(excepthook 1). details는 A 상세 잔류, AI 패널은 B로 활성(:812)(readmodel.md:40) |
| 30 | `GSP01B-T1-R5-X6-N` | N | X6 | FAIL-D | M3, M10 | — | — | 공유 허용 | capture_health(:823)가 try 밖이라 모든 X가 slot 밖 예외(excepthook 1). details는 A 상세 잔류, AI 패널은 B로 활성(:812)(readmodel.md:40) |
| 31 | `GSP01B-T1-R5-X7-N` | N | X7 | FAIL-D | M3, M10 | — | — | 공유 허용 | capture_health(:823)가 try 밖이라 모든 X가 slot 밖 예외(excepthook 1). details는 A 상세 잔류, AI 패널은 B로 활성(:812)(readmodel.md:40) |
| 32 | `GSP01B-T1-R6-X1-N` | N | X1 | FAIL-D | M6 | — | — | 공유 허용 | ai_bridge.tick(:1447)에 보호가 없어 예외가 _tick 밖으로 나가고 그 tick의 alert·녹음 표시·미터·삭제 대기(:1448-1483)가 갱신되지 않음 |
| 33 | `GSP01B-T1-R6-X1-A` | A | X1 | FAIL-D | M6 | — | — | 새 창 | ai_bridge.tick(:1447)에 보호가 없어 예외가 _tick 밖으로 나가고 그 tick의 alert·녹음 표시·미터·삭제 대기(:1448-1483)가 갱신되지 않음 |
| 34 | `GSP01B-T1-R6-X2-N` | N | X2 | FAIL-D | M6 | — | — | 공유 허용 | ai_bridge.tick(:1447)에 보호가 없어 예외가 _tick 밖으로 나가고 그 tick의 alert·녹음 표시·미터·삭제 대기(:1448-1483)가 갱신되지 않음 |
| 35 | `GSP01B-T1-R6-X2-A` | A | X2 | FAIL-D | M6 | — | — | 새 창 | ai_bridge.tick(:1447)에 보호가 없어 예외가 _tick 밖으로 나가고 그 tick의 alert·녹음 표시·미터·삭제 대기(:1448-1483)가 갱신되지 않음 |
| 36 | `GSP01B-T1-R6-X5-N` | N | X5 | FAIL-D | M6 | — | — | 공유 허용 | ai_bridge.tick(:1447)에 보호가 없어 예외가 _tick 밖으로 나가고 그 tick의 alert·녹음 표시·미터·삭제 대기(:1448-1483)가 갱신되지 않음 |
| 37 | `GSP01B-T1-R6-X5-A` | A | X5 | FAIL-D | M6 | — | — | 새 창 | ai_bridge.tick(:1447)에 보호가 없어 예외가 _tick 밖으로 나가고 그 tick의 alert·녹음 표시·미터·삭제 대기(:1448-1483)가 갱신되지 않음 |
| 38 | `GSP01B-T1-R6-X7-N` | N | X7 | FAIL-D | M6, M5 | — | — | 공유 허용 | ai_bridge.tick(:1447)에 보호가 없어 예외가 _tick 밖으로 나가고 그 tick의 alert·녹음 표시·미터·삭제 대기(:1448-1483)가 갱신되지 않음 |
| 39 | `GSP01B-T1-R6-X7-A` | A | X7 | FAIL-D | M6, M5 | — | — | 새 창 | ai_bridge.tick(:1447)에 보호가 없어 예외가 _tick 밖으로 나가고 그 tick의 alert·녹음 표시·미터·삭제 대기(:1448-1483)가 갱신되지 않음 |
| 40 | `GSP01B-T1-R7-X1-A` | A | X1 | FAIL-D | M7 | — | — | 새 창 | chunks(:1465) 보호 없음 → 예외가 _tick 밖으로, captured(:1476)·미터(:1477-1480)·삭제 대기(:1481-1483) 미갱신(alert·indicator :1453-1464는 갱신) |
| 41 | `GSP01B-T1-R7-X1-P` | P | X1 | FAIL-D | M7 | — | — | 새 창 | chunks(:1465) 보호 없음 → 예외가 _tick 밖으로, captured(:1476)·미터(:1477-1480)·삭제 대기(:1481-1483) 미갱신(alert·indicator :1453-1464는 갱신) |
| 42 | `GSP01B-T1-R7-X1-E` | E | X1 | FAIL-D | M7 | — | — | 새 창 | chunks(:1465) 보호 없음 → 예외가 _tick 밖으로, captured(:1476)·미터(:1477-1480)·삭제 대기(:1481-1483) 미갱신(alert·indicator :1453-1464는 갱신) |
| 43 | `GSP01B-T1-R7-X2-A` | A | X2 | FAIL-D | M7 | — | — | 새 창 | chunks(:1465) 보호 없음 → 예외가 _tick 밖으로, captured(:1476)·미터(:1477-1480)·삭제 대기(:1481-1483) 미갱신(alert·indicator :1453-1464는 갱신) |
| 44 | `GSP01B-T1-R7-X2-P` | P | X2 | FAIL-D | M7 | — | — | 새 창 | chunks(:1465) 보호 없음 → 예외가 _tick 밖으로, captured(:1476)·미터(:1477-1480)·삭제 대기(:1481-1483) 미갱신(alert·indicator :1453-1464는 갱신) |
| 45 | `GSP01B-T1-R7-X2-E` | E | X2 | FAIL-D | M7 | — | — | 새 창 | chunks(:1465) 보호 없음 → 예외가 _tick 밖으로, captured(:1476)·미터(:1477-1480)·삭제 대기(:1481-1483) 미갱신(alert·indicator :1453-1464는 갱신) |
| 46 | `GSP01B-T1-R7-X3-A` | A | X3 | FAIL-D | M7 | — | — | 새 창 | chunks(:1465) 보호 없음 → 예외가 _tick 밖으로, captured(:1476)·미터(:1477-1480)·삭제 대기(:1481-1483) 미갱신(alert·indicator :1453-1464는 갱신) |
| 47 | `GSP01B-T1-R7-X3-P` | P | X3 | FAIL-D | M7 | — | — | 새 창 | chunks(:1465) 보호 없음 → 예외가 _tick 밖으로, captured(:1476)·미터(:1477-1480)·삭제 대기(:1481-1483) 미갱신(alert·indicator :1453-1464는 갱신) |
| 48 | `GSP01B-T1-R7-X3-E` | E | X3 | FAIL-D | M7 | — | — | 새 창 | chunks(:1465) 보호 없음 → 예외가 _tick 밖으로, captured(:1476)·미터(:1477-1480)·삭제 대기(:1481-1483) 미갱신(alert·indicator :1453-1464는 갱신) |
| 49 | `GSP01B-T1-R7-X4-A` | A | X4 | FAIL-D | M7 | — | — | 새 창 | chunks(:1465) 보호 없음 → 예외가 _tick 밖으로, captured(:1476)·미터(:1477-1480)·삭제 대기(:1481-1483) 미갱신(alert·indicator :1453-1464는 갱신) |
| 50 | `GSP01B-T1-R7-X4-P` | P | X4 | FAIL-D | M7 | — | — | 새 창 | chunks(:1465) 보호 없음 → 예외가 _tick 밖으로, captured(:1476)·미터(:1477-1480)·삭제 대기(:1481-1483) 미갱신(alert·indicator :1453-1464는 갱신) |
| 51 | `GSP01B-T1-R7-X4-E` | E | X4 | FAIL-D | M7 | — | — | 새 창 | chunks(:1465) 보호 없음 → 예외가 _tick 밖으로, captured(:1476)·미터(:1477-1480)·삭제 대기(:1481-1483) 미갱신(alert·indicator :1453-1464는 갱신) |
| 52 | `GSP01B-T1-R7-X6-A` | A | X6 | FAIL-D | M7 | — | — | 새 창 | chunks(:1465) 보호 없음 → 예외가 _tick 밖으로, captured(:1476)·미터(:1477-1480)·삭제 대기(:1481-1483) 미갱신(alert·indicator :1453-1464는 갱신) |
| 53 | `GSP01B-T1-R7-X6-P` | P | X6 | FAIL-D | M7 | — | — | 새 창 | chunks(:1465) 보호 없음 → 예외가 _tick 밖으로, captured(:1476)·미터(:1477-1480)·삭제 대기(:1481-1483) 미갱신(alert·indicator :1453-1464는 갱신) |
| 54 | `GSP01B-T1-R7-X6-E` | E | X6 | FAIL-D | M7 | — | — | 새 창 | chunks(:1465) 보호 없음 → 예외가 _tick 밖으로, captured(:1476)·미터(:1477-1480)·삭제 대기(:1481-1483) 미갱신(alert·indicator :1453-1464는 갱신) |
| 55 | `GSP01B-T1-R7-X7-A` | A | X7 | FAIL-D | M7, M5 | — | — | 새 창 | chunks(:1465) 보호 없음 → 예외가 _tick 밖으로, captured(:1476)·미터(:1477-1480)·삭제 대기(:1481-1483) 미갱신(alert·indicator :1453-1464는 갱신) |
| 56 | `GSP01B-T1-R7-X7-P` | P | X7 | FAIL-D | M7, M5 | — | — | 새 창 | chunks(:1465) 보호 없음 → 예외가 _tick 밖으로, captured(:1476)·미터(:1477-1480)·삭제 대기(:1481-1483) 미갱신(alert·indicator :1453-1464는 갱신) |
| 57 | `GSP01B-T1-R7-X7-E` | E | X7 | FAIL-D | M7, M5 | — | — | 새 창 | chunks(:1465) 보호 없음 → 예외가 _tick 밖으로, captured(:1476)·미터(:1477-1480)·삭제 대기(:1481-1483) 미갱신(alert·indicator :1453-1464는 갱신) |
| 58 | `GSP01B-T1-R8-X1-N` | N | X1 | PASS | — | — | — | 공유 허용·직접 | BASE except(:730)가 잡아 sessions=[] + 같은 문구(:732-734). C-R9 회귀 방지 행 [추론] |
| 59 | `GSP01B-T1-R8-X6-N` | N | X6 | PASS | — | — | — | 공유 허용·직접 | BASE except(:730)가 잡아 sessions=[] + 같은 문구(:732-734). C-R9 회귀 방지 행 [추론] |
| 60 | `GSP01B-T1-R8-X7-N` | N | X7 | FAIL-D | M5 | — | — | 공유 허용·직접 | BASE except(:730)는 (ValueError, OSError)뿐이라 sqlite3.Error가 slot 밖으로 나감 |
| 61 | `GSP01B-T1-R9-X1-A` | A | X1 | FAIL-D | — | — | — | 새 창 | pause_resume의 get_session(:600) 보호 없음 → slot 밖 예외, 일시정지·재개 operation 미실행(readmodel.md:45) |
| 62 | `GSP01B-T1-R9-X1-P` | P | X1 | FAIL-D | — | — | — | 새 창 | pause_resume의 get_session(:600) 보호 없음 → slot 밖 예외, 일시정지·재개 operation 미실행(readmodel.md:45) |
| 63 | `GSP01B-T1-R9-X2-A` | A | X2 | FAIL-D | — | — | — | 새 창 | pause_resume의 get_session(:600) 보호 없음 → slot 밖 예외, 일시정지·재개 operation 미실행(readmodel.md:45) |
| 64 | `GSP01B-T1-R9-X2-P` | P | X2 | FAIL-D | — | — | — | 새 창 | pause_resume의 get_session(:600) 보호 없음 → slot 밖 예외, 일시정지·재개 operation 미실행(readmodel.md:45) |
| 65 | `GSP01B-T1-R9-X6-A` | A | X6 | FAIL-D | — | — | — | 새 창 | pause_resume의 get_session(:600) 보호 없음 → slot 밖 예외, 일시정지·재개 operation 미실행(readmodel.md:45) |
| 66 | `GSP01B-T1-R9-X6-P` | P | X6 | FAIL-D | — | — | — | 새 창 | pause_resume의 get_session(:600) 보호 없음 → slot 밖 예외, 일시정지·재개 operation 미실행(readmodel.md:45) |
| 67 | `GSP01B-T1-R9-X7-A` | A | X7 | FAIL-D | M5 | — | — | 새 창 | pause_resume의 get_session(:600) 보호 없음 → slot 밖 예외, 일시정지·재개 operation 미실행(readmodel.md:45) |
| 68 | `GSP01B-T1-R9-X7-P` | P | X7 | FAIL-D | M5 | — | — | 새 창 | pause_resume의 get_session(:600) 보호 없음 → slot 밖 예외, 일시정지·재개 operation 미실행(readmodel.md:45) |
| 69 | `GSP01B-T1-R10-X1-recover` | — | X1 | FAIL-D | — | — | — | 새 창·직접 | done 안 get_session(:924·:996) 보호 없음 → done 예외(excepthook), details·warning 미기록(:927-930·:999-1007), success 꼬리 _update_controls·_drain_power(:472-474) 생략 |
| 70 | `GSP01B-T1-R10-X1-finalize` | — | X1 | FAIL-D | — | — | — | 새 창·직접 | done 안 get_session(:924·:996) 보호 없음 → done 예외(excepthook), details·warning 미기록(:927-930·:999-1007), success 꼬리 _update_controls·_drain_power(:472-474) 생략 |
| 71 | `GSP01B-T1-R10-X2-recover` | — | X2 | FAIL-D | — | — | — | 새 창·직접 | done 안 get_session(:924·:996) 보호 없음 → done 예외(excepthook), details·warning 미기록(:927-930·:999-1007), success 꼬리 _update_controls·_drain_power(:472-474) 생략 |
| 72 | `GSP01B-T1-R10-X2-finalize` | — | X2 | FAIL-D | — | — | — | 새 창·직접 | done 안 get_session(:924·:996) 보호 없음 → done 예외(excepthook), details·warning 미기록(:927-930·:999-1007), success 꼬리 _update_controls·_drain_power(:472-474) 생략 |
| 73 | `GSP01B-T1-R10-X3-recover` | — | X3 | FAIL-D | — | — | — | 새 창·직접 | done 안 get_session(:924·:996) 보호 없음 → done 예외(excepthook), details·warning 미기록(:927-930·:999-1007), success 꼬리 _update_controls·_drain_power(:472-474) 생략 |
| 74 | `GSP01B-T1-R10-X3-finalize` | — | X3 | FAIL-D | — | — | — | 새 창·직접 | done 안 get_session(:924·:996) 보호 없음 → done 예외(excepthook), details·warning 미기록(:927-930·:999-1007), success 꼬리 _update_controls·_drain_power(:472-474) 생략 |
| 75 | `GSP01B-T1-R6-XO-A` | A | XO | FAIL-D | — | — | M6b | 새 창 | ai_bridge.tick(:1447)이 녹음 블록(:1451-1476)·미터·삭제 대기보다 먼저 불려 예외 때 녹음 표시가 갱신되지 않음(M6b 대상) |
| 76 | `GSP01B-Q1-N` | N | — | FAIL-D | M3, M4 | M24 | — | 예외 | details는 :804가 잡아 SAFE로 같지만 get_session(B)(:801)이 ai_bridge.selection(:803)보다 먼저 실패해 AI 패널이 A로 남음 → P-b 단언 FAIL. E 컨트롤 LIVE_OR_UNKNOWN은 OBS1-FIX로 이미 같음 |
| 77 | `GSP01B-Q1-A` | A | — | FAIL-D | M3, M4 | M24 | — | 예외 | details는 :804가 잡아 SAFE로 같지만 get_session(B)(:801)이 ai_bridge.selection(:803)보다 먼저 실패해 AI 패널이 A로 남음 → P-b 단언 FAIL. E 컨트롤 LIVE_OR_UNKNOWN은 OBS1-FIX로 이미 같음 |
| 78 | `GSP01B-Q1-E` | E | — | FAIL-D | M3, M4 | M24 | — | 예외 | details는 :804가 잡아 SAFE로 같지만 get_session(B)(:801)이 ai_bridge.selection(:803)보다 먼저 실패해 AI 패널이 A로 남음 → P-b 단언 FAIL. E 컨트롤 LIVE_OR_UNKNOWN은 OBS1-FIX로 이미 같음 |
| 79 | `GSP01B-Q2-N` | N | — | FAIL-D | — | — | — | 예외 | 첫 tick에서 ai_bridge.tick → panel.load(B) → DHU가 _tick 밖으로(readmodel.md:41 trace). D=A·E는 매 tick chunks(:1465) DHU도 전파. 미터·삭제 대기 미갱신 |
| 80 | `GSP01B-Q2-A` | A | — | FAIL-D | — | — | — | 예외 | 첫 tick에서 ai_bridge.tick → panel.load(B) → DHU가 _tick 밖으로(readmodel.md:41 trace). D=A·E는 매 tick chunks(:1465) DHU도 전파. 미터·삭제 대기 미갱신 |
| 81 | `GSP01B-Q2-E` | E | — | FAIL-D | — | — | — | 예외 | 첫 tick에서 ai_bridge.tick → panel.load(B) → DHU가 _tick 밖으로(readmodel.md:41 trace). D=A·E는 매 tick chunks(:1465) DHU도 전파. 미터·삭제 대기 미갱신 |
| 82 | `GSP01B-Q3-N` | N | — | COND | — | — | — | 예외 | 표시는 BASE도 같음(동기 읽기 성공) → 표시 oracle만이면 PASS. C-R1 spy를 붙이면 BASE의 GUI thread 동기 읽기(:801-803, :823)로 FAIL |
| 83 | `GSP01B-Q3-E` | E | — | COND | — | — | — | 예외 | 표시는 BASE도 같음(동기 읽기 성공) → 표시 oracle만이면 PASS. C-R1 spy를 붙이면 BASE의 GUI thread 동기 읽기(:801-803, :823)로 FAIL |
| 84 | `GSP01B-Q4-resB-resC-late-ok` | N | — | FAIL-D | M8 | M24 | — | 순서 | BASE는 선택 읽기가 동기라 B 보류 seam이 없고, C 선택 즉시 일반 상세라 WAIT 관측이 없음 |
| 85 | `GSP01B-Q4-resB-resC-late-fail` | N | — | FAIL-D | M8 | M24 | — | 순서 | BASE는 선택 읽기가 동기라 B 보류 seam이 없고, C 선택 즉시 일반 상세라 WAIT 관측이 없음 |
| 86 | `GSP01B-Q4S-directory-only-late-ok` | N | — | FAIL-S | M8 | — | — | 순서·직접 | 보류 seam 없음(동기 읽기). 최종 상태 oracle(DIRECTORY_ONLY 문구·패널 비활성)은 BASE도 만족 가능 [추론] |
| 87 | `GSP01B-Q4S-directory-only-late-fail` | N | — | FAIL-S | M8 | — | — | 순서·직접 | 보류 seam 없음(동기 읽기). 최종 상태 oracle(DIRECTORY_ONLY 문구·패널 비활성)은 BASE도 만족 가능 [추론] |
| 88 | `GSP01B-Q7-inventory` | — | — | PASS | — | — | — | 예외 | r1 결함 경로(complete 안 _update_controls 예외, readmodel.md:55-56)는 OBS1-FIX _recording_live(:513-516)가 없앰. _render_sessions list_sessions DHU는 :730이 잡음 [추론] |
| 89 | `GSP01B-Q7-pending` | — | — | PASS | — | — | — | 예외 | r1 결함 경로(complete 안 _update_controls 예외, readmodel.md:55-56)는 OBS1-FIX _recording_live(:513-516)가 없앰. _render_sessions list_sessions DHU는 :730이 잡음 [추론] |
| 90 | `GSP01B-Q8-track-health-detail` | N | — | FAIL-S | — | M21 | — | 순서·직접 | 보류 seam 없음. BASE 동기 흐름의 최종 details는 명시 상세(건강·복구·확정 결과)라 최종 상태 oracle은 만족 가능 [추론] |
| 91 | `GSP01B-Q8-review-details-recover` | N | — | FAIL-S | M8 | M22 | — | 순서·직접 | 보류 seam 없음. BASE 동기 흐름의 최종 details는 명시 상세(건강·복구·확정 결과)라 최종 상태 oracle은 만족 가능 [추론] |
| 92 | `GSP01B-Q8-review-details-finalize` | N | — | FAIL-S | M8 | M22 | — | 순서·직접 | 보류 seam 없음. BASE 동기 흐름의 최종 details는 명시 상세(건강·복구·확정 결과)라 최종 상태 oracle은 만족 가능 [추론] |
| 93 | `GSP01B-QG-closing-requested` | N | — | FAIL-S | — | M20 | — | 순서 | 보류할 비동기 선택 읽기가 없음. 적용 0·excepthook 0은 BASE도 자명하게 만족 [추론] |
| 94 | `GSP01B-QG-destroyed` | N | — | FAIL-S | — | M20 | — | 순서 | 보류할 비동기 선택 읽기가 없음. 적용 0·excepthook 0은 BASE도 자명하게 만족 [추론] |
| 95 | `GSP01B-Q1S-same-selection-failure` | N | — | PASS | M3 | — | — | 새 창·직접 | 새로고침 → _render_sessions → 같은 선택 _session_selected(:765) → chunks X4가 :804에서 잡혀 SAFE(:808-810) [추론]. 손상이 inspection_error를 만들면 :788-793 동기 분기로 깨짐 |
| 96 | `GSP01B-Q9-stop-while-selection-read-pending` | A | — | FAIL-S | — | M23 | — | 순서 | 보류할 비동기 선택 읽기가 없음(동기). 정지 자체는 BASE도 동작 [추론] |
| 97 | `GSP01B-L01` | N | — | PASS | — | — | — | 새 창 | BASE :270-271 |
| 98 | `GSP01B-L02` | A | — | PASS | — | — | M14 | 새 창 | BASE :1465-1476, frames 0 |
| 99 | `GSP01B-L03` | A | — | PASS | — | — | M13, M14 | 새 창 | 봉인 0 + 현재 1440 |
| 100 | `GSP01B-L04` | A | — | PASS | — | — | M12, M13, M14 | 새 창 | 트랙별 rate, recording.formats 순서 |
| 101 | `GSP01B-L05` | A | — | PASS | M11 | — | M14 | 새 창 | 봉인 E1 1440(epoch≠현재) + 현재 960 |
| 102 | `GSP01B-L06` | A | — | FAIL-D | M11 | M19 | M14 | 새 창 | 원문 "HEAD는 0.02다": busy면 chunks=[](:1465)라 previous 0 → mic 0.02초 |
| 103 | `GSP01B-L07` | E | — | PASS | — | — | M14 | 새 창 | stop은 epoch를 바꾸지 않음, 봉인 E1 + 현재 960 |
| 104 | `GSP01B-L08` | A | — | PASS | M15 | — | M14, M16 | 새 창 | BASE :1458-1460 |
| 105 | `GSP01B-L09` | A | — | PASS | M15 | — | M14 | 새 창 | BASE status.py:30 |
| 106 | `GSP01B-L10` | A | — | PASS | — | — | M14 | 새 창 | 1×100/48000 → 0.00(REC 여부와 독립) |
| 107 | `GSP01B-L11` | A | X1 | FAIL-D | M7, M11 | M19 | M14 | 새 창 | 원문 "HEAD는 0.05에서 멈춘다": chunks 예외(:1465)로 captured 동결 + 예외 전파, 미터·삭제 대기 미갱신 |
| 108 | `GSP01B-L12` | N | — | FAIL-D | — | M18 | — | 새 창·직접 | 원문 "HEAD … 0.05초 잔류": recording None이면 갱신 안 함(:1452) |
| 109 | `GSP01B-L13` | A | X1 | FAIL-D | — | M17 | M14 | 새 창 | 원문 "HEAD … 0.05초(동결)": chunks 예외로 마지막 값 동결 + 예외 전파 |
| 110 | `GSP01B-C16P-sf0-ack0-fail0` | P | — | PASS | MC-1, MC-2 | — | — | 창 없음 | BASE status.py:29-38 분기 순서가 기대 우선순위와 같음 [추론] |
| 111 | `GSP01B-C16P-sf0-ack0-fail1` | P | — | PASS | MC-2 | — | — | 창 없음 | BASE status.py:29-38 분기 순서가 기대 우선순위와 같음 [추론] |
| 112 | `GSP01B-C16P-sf0-ack1-fail0` | P | — | PASS | MC-2 | — | — | 창 없음 | BASE status.py:29-38 분기 순서가 기대 우선순위와 같음 [추론] |
| 113 | `GSP01B-C16P-sf0-ack1-fail1` | P | — | PASS | MC-2 | — | — | 창 없음 | BASE status.py:29-38 분기 순서가 기대 우선순위와 같음 [추론] |
| 114 | `GSP01B-C16P-sf1-ack0-fail0` | P | — | PASS | MC-2 | — | — | 창 없음 | BASE status.py:29-38 분기 순서가 기대 우선순위와 같음 [추론] |
| 115 | `GSP01B-C16P-sf1-ack0-fail1` | P | — | PASS | MC-2 | — | — | 창 없음 | BASE status.py:29-38 분기 순서가 기대 우선순위와 같음 [추론] |
| 116 | `GSP01B-C16P-sf1-ack1-fail0` | P | — | PASS | MC-2 | — | — | 창 없음 | BASE status.py:29-38 분기 순서가 기대 우선순위와 같음 [추론] |
| 117 | `GSP01B-C16P-sf1-ack1-fail1` | P | — | PASS | MC-2 | — | — | 창 없음 | BASE status.py:29-38 분기 순서가 기대 우선순위와 같음 [추론] |
| 118 | `GSP01B-C16W-after-pause` | P | — | PASS | MC-1 | — | MC-3 | 새 창 | pause_resume.done(:602-605)과 _tick(:1453)이 _show_capture_status를 부르고 status.py:38이 같은 문구 [추론]. power.resume_required가 거짓이어야 함(미확인) |
| 119 | `GSP01B-C16W-next-tick` | P | — | PASS | MC-1 | — | — | 새 창 | pause_resume.done(:602-605)과 _tick(:1453)이 _show_capture_status를 부르고 status.py:38이 같은 문구 [추론]. power.resume_required가 거짓이어야 함(미확인) |
| 120 | `GSP01B-C16W-after-resume` | A | — | PASS | — | — | — | 새 창 | pause_resume.done(:602-605)과 _tick(:1453)이 _show_capture_status를 부르고 status.py:38이 같은 문구 [추론]. power.resume_required가 거짓이어야 함(미확인) |

## 5. BASE 예상 집계

| 가족 | FAIL-D | FAIL-S | PASS | COND | 합 |
| --- | ---: | ---: | ---: | ---: | ---: |
| T1 | 73 | 0 | 2 | 0 | 75 |
| T2 | 8 | 8 | 3 | 2 | 21 |
| L | 4 | 0 | 9 | 0 | 13 |
| C16P | 0 | 0 | 8 | 0 | 8 |
| C16W | 0 | 0 | 3 | 0 | 3 |
| **합** | **85** | **8** | **25** | **2** | **120** |

- **FAIL-D 근거 유형(모두 [추론], 정적 읽기)**
  - 잡히지 않는 예외: R2·R3·R4의 X7(except에 `sqlite3.Error` 없음, `main.py:804`), R5 전부(try 밖 `:823`), R6·R7 전부(`_tick` 보호 없음 `:1447`·`:1465`), R8-X7(`:730`), R9 전부(`:600`), R10 전부(done 안 `:924`·`:996`)
  - AI 패널 잔류(P-b 위반): R2의 X1·X2·X3·X6 × {N, A, E}와 R3의 X1·X2·X3·X4·X6(`get_session`·`chunks`가 `ai_bridge.selection` `:803`보다 먼저 실패해 패널이 A로 남음), R4의 X1·X2·X5(`content.py:311` 선대입으로 `session_id`=B, 표·versions는 A), Q1
  - 순서: R6-XO(`ai_bridge.tick`이 녹음 블록보다 앞)
  - 캐시 없음: L06(busy면 `chunks=[]`), L11·L13(`chunks` 예외로 동결), L12(`recording is None`이면 갱신 안 함)
  - 비동기·대기 문구 없음: Q4
- **BASE가 예외를 잡는 23행(R2 12, R3 5, R4 3, Q1 3)은 details가 BASE에서도 SAFE 정확 일치다.** 이 행들의 BASE 실패는 AI 패널 단언(그리고 선택 직후 WAIT 단언을 넣으면 그것)에서만 난다.
  - R4 3·Q1 3은 AI 패널 초기화가 M4 검출의 핵심 단언이라 빠질 수 없다.
  - R2 12·R3 5 = 17행은 AI 패널 단언이 M3·M10 검출과 무관한 부가 단언이다. 시험이 그 단언과 WAIT 단언을 넣지 않으면 BASE PASS가 된다. 그러면 BASE FAIL-D는 85에서 68로 줄어든다.
- **FAIL-S 8행은 BASE 결함 판별 행이 아니다.** 새 비동기 구조의 경쟁·guard를 지키는 행이고, BASE에는 보류 seam이 없어 행을 만들 수 없다. 최종 상태 oracle은 BASE도 만족할 수 있다.

## 6. 판 사이 불일치(최신 우선: r4 > r3 > r2 > r1)

### 6.1 구현에 직접 걸리는 미정·공백(U)

| ID | 내용 | 판별 | 권고(이 조사의 판단 아님, 확인 필요) |
| --- | --- | --- | --- |
| U1 | **R4 실패 때 details.** r1 C-R2는 선택 읽기 실패(X1~X7) 전부에 SAFE를 요구한다(`contract-draft.md:109`). AP-1(r2 `research/unit-b.md:189`, r4 GD-24)에서는 `content.load`가 slot에서 동기로 실패해도 worker 읽기(get_session·chunks·capture_health)는 성공할 수 있다. 그때 details가 SAFE인지 B 정상 상세인지, 비동기 성공 적용이 패널을 다시 켜는지 어느 판에도 없다. M4 검출 행 정의(r4 `cases.md:235`)는 패널 초기화만 본다 | 미정 | p8이 계약 권고로 정하고 report에 적을 것 |
| U2 | **R2·R3·R5 실패 때 `panel.session_id`.** r1 O-c는 `∈ {None, 새 id}`(`cases-draft.md:151`), r2 이후 C-R2는 "`panel.session_id=None`"(r4 `contract.md:259`)이다. AP-1에서는 slot의 동기 `ai_bridge.selection(B)`가 성공해 패널이 B가 된 뒤 worker 실패가 온다. GD-25 P-b의 근거는 `content.load` 실패의 선대입이라(r4 `contract.md:324`) R2·R3·R5에도 None을 요구하는지 불분명하다 | 판 충돌 | 최신(r4) 문자대로면 None. 근거 범위로 보면 {None, B} |
| U3 | **R9·R10의 "안전 문구".** C-R5 기대는 r1 "안전 문구, `_update_controls`·`_drain_power` 수행"(`contract-draft.md:112`), r2 이후 "안전 문구, 나머지 처리 수행"(r4 `contract.md:261`)이다. 어느 위젯(details·warning)에 어떤 리터럴을 쓰는지, R9에서 일시정지·재개가 계속 실행되는지 없다 | 공백 | 손 리터럴과 "나머지 처리"의 뜻을 경우의 수 문서에 먼저 적을 것 |
| U4 | **C16P 플래그 문구 3개.** r1은 "기대 문구 4종은 손 리터럴"이라 했지만(`cases-draft.md:193`) PAUSED 문구만 적었다. 나머지 3개는 BASE `status.py:30`·`:32`·`:34`에만 있다 | 공백 | 손 리터럴로 경우의 수 문서에 옮길 것(`capture_status` 호출 금지) |
| U5 | **Q4S의 DIRECTORY_ONLY 문구.** "C의 DIRECTORY_ONLY 문구 그대로"(r4 `cases.md:151`)만 있고 리터럴이 없다. BASE는 `app/recovery.py:290-295` `directory_only_lines`다 | 공백 | 손 리터럴로 적거나 "C 표시 직후 값과 같음"으로 정의 |
| U6 | **Q7 기대.** r1 "성공 callback·inventory/pending complete 중 실패 → 요청 합치기 계속"(`cases-draft.md:167`) 한 줄뿐이다. r1의 결함 경로(complete 안 `_update_controls` 예외, `research/readmodel.md:55-56`)는 OBS1-FIX가 없앴다. 무엇을 주입·단언하는지 없다 | 공백 | 회귀 방지 행으로 정의를 다시 적을 것 |
| U7 | **Q2 기대.** r1 "Q1 + tick 3회"(`cases-draft.md:162`)뿐이다. 공통 O-a~O-g를 적용한다고 읽었다 [추론]. D=A에서 실제 `.tmp-` 잔여가 writer를 실패시켜 storage_failed가 될 수 있다(OBS1-FIX r2 `case-space.md:50-51`) | 공백 | Q1-A·Q2-A의 indicator 기대에 저장 실패 가능성을 반영할 것 |
| U8 | **Q4 late-fail·Q4S late-fail의 실패 생성 방법.** 주입인지 실제 손상인지 정하지 않았다. 실제 손상이면 영수증 예외가 최대 12행이 된다(r4 `contract.md:105`) | 미정 | 주입 권고(영수증 집계 유지) |
| U9 | **T1 D=E 행의 선택 대상.** 선택 세션이 녹음 세션과 같은지 정하지 않았다(r4 `research/obs1-r2-map.md:231`). 주입을 worker 호출 지점으로 한정하면 영향이 없다 | 미정 | 주입 한정(r4 `cases.md:174`) 유지 |
| U10 | **Q8 D, Q4·Q4S·QG·Q1S D.** 원문에 D가 없다(r2 조사 ID는 `Q1S-N`). N으로 읽었다 [추론] | 미정 | — |

### 6.2 정의·리터럴의 판 차이

| # | 항목 | r1 | r2 | r3 | r4(최신) |
| --- | --- | --- | --- | --- | --- |
| 1 | T1 R1·R1c | 15 + 5행(`cases-draft.md:126-127`) | 뺌(OBS1-FIX) | 뺌 | 뺌. OBS1-FIX r2 대응표(r4 `contract.md:192-212`) |
| 2 | T2 Q5·Q6 | 각 2행(`cases-draft.md:165-166`) | 뺌 | 뺌 | 뺌 |
| 3 | b 분모 | 133(T1 94, T2 16, L 12, C16 11) | 조사 139/144(`unit-b.md:381-382`), cases 120 | 120 | 120 |
| 4 | R10 X 집합 | 조사 X1,X2,X3,X7(`readmodel.md:46`), cases X1,X2,X3(`cases-draft.md:136`) | X7 +2를 선택으로(`unit-b.md:391`) | X1~X3 | X1~X3. R10은 M5 검출 밖 |
| 5 | R6-XO | 없음 | 조사 선택(`unit-b.md:391`) → cases 필수 1행 | 필수 | 필수(`case_ids_r4.py:86`) |
| 6 | AI 패널 기대 | `panel.session_id ∈ {None, 새 id}`, 이전 내용 없음(`cases-draft.md:151`) | C-R2: AP-1·P-b, `panel.session_id=None`, 표·요약·versions 비움(GD-24·25) | 같음 | 같음(GD-24·25 미판정) |
| 7 | A·P 컨트롤 | 정지 활성, 녹음·**재개** 비활성(C-R3, `cases-draft.md:152`, `contract-draft.md:110`) | C-R3 삭제(OBS1-FIX) | 같음 | E만 명시(IDLE / Q1-E·Q2-E LIVE_OR_UNKNOWN / Q3-E IDLE). OBS1-FIX는 일시정지(=재개 토글) **활성** |
| 8 | L 가족 이름·수 | "L12" 12행, 조사는 L1~L12 한 자리(`readmodel.md:190-201`) | L 13행(L13 추가), L14 조건부 | 같음 | 같음 |
| 9 | L06 | 조사 "계약값은 결정 D-5", cases "권고 0.05, 현재 0.02" | 0.05, HEAD 0.02 | 같음 | 같음 |
| 10 | L11 | 조사 "마지막 값 유지 + 확인 불가 표시 등", cases "권고: 마지막 값 유지"(입력 "R7 읽기 실패 중 tick") | **0.06**(현재 epoch 수락은 계속 갱신), 입력 "L05 → chunks X1 → 480 수락 → tick" | 같음 | 같음 |
| 11 | L12 | 조사 "초기화/유지 결정", cases "권고: 없음" | 없음 | 같음 | 같음 |
| 12 | L13·M17 | 없음 | 조사: M17 = "key에서 session_id 제거", "sid를 뺀 key 변이는 0.04"(`unit-b.md:288`·`:463`). cases·response: sid만 빼면 epoch가 새 uuid4라 동치 → M17 = "key 비교 제거", 0.03+0.01 = 0.04(`r2/response.md:42`) | cases 정의 | cases 정의 |
| 13 | C-L key | 없음 | `(recording.session_id, tuple(sorted(epochs.items())))` | 같음 | 같음 |
| 14 | M3 | "실패 분기에서 details 갱신 생략" → R2·Q1(`cases-draft.md:252`) | 위치 "비동기 실패 적용", 정확 일치 필요 → R2·R3·R5, Q1, Q1S | 정의 고정 31행 | 같음 |
| 15 | M4 | "실패 분기 AI 패널 초기화 생략" → Q1, O-c(`readmodel.md:319`) | AP에 따라 위치 달라짐 | AP-1: R4 4 + Q1 3 | 같음 |
| 16 | M5 | "except에서 sqlite3.Error 누락" → T1 X7 행 | 동기 guard 한정: R1·R7·R8·R9의 X7 | "R7·R8·R9의 X7"(6행) | **모듈 상수 1 span**, R4·R6·R7·R8·R9의 X7 9행(r4 `cases.md:236`·`:246`) |
| 17 | M7 | R7 | R7 + L11 | 같음 | 19행 |
| 18 | M8 | Q4 | Q4, Q4S, E-RECOVER·E-FINALIZE | 같음 | 6행 |
| 19 | M11 | L05 | L05(0.02 대 0.05), L06, L11 | 같음 | 3행 |
| 20 | MC-2 | "PAUSED 분기 우선순위 이동"(`cases-draft.md:249`). 조사 "STOPPING 뒤로 **또는** ack_pending 앞으로"(`warning.md:369`) | 같음 | 같음 | **고정: 함수 첫 분기(storage_failed 앞)로 올림.** STOPPING 뒤 변형은 동치라 제외(r4 `cases.md:233`) |
| 21 | M15 | "문구 교체 **또는** 순서 교환"(`cases-draft.md:256`) | 같음 | 같음 | **고정: 문구 교체**(r4 `cases.md:242`) |
| 22 | 선택 변이 MC-3·M12·M13·M14·M16 | 선택(`cases-draft.md:229`) | 이유 없이 빠짐 | 되살림(재계산 A5) | 유지 |
| 23 | M6과 순서 | M6 → R6, O-f | 순서 변경 시 O-f는 통과, excepthook이 죽임(`unit-b.md:451`). M6b는 선택 | 같음 | M6 8행, R6-XO는 M6 무관 [추론] |
| 24 | Q4 실행 순서 단언 | — | "실행 순서 기록 = 제출 순서" | **선택 읽기 task 사이만**, 감사·inventory·pending 제외 | 같음 |
| 25 | Q1S 손상 방식 | 없음 | 조사 `Q1S-N` 권고 행. cases "A 손상"(미정) | **A의 세션 데이터 손상, 이력 READY 유지.** `.tmp-`는 목록 조회 실패로 선택이 사라져 기대 불성립 | 같음 |
| 26 | Q8 기대 상세 | 없음 | 조사: 건강 꼬리 문구 2종, 복구 `다음 행동: 복구 검토 / 세션 확정 / 세션 삭제`, 확정 `세션을 확정했습니다`·`다음 행동: 내보내기 / 전사 요청 / 세션 삭제`(`unit-b.md:137-143`). cases는 "건강·복구·확정 결과 문구"로 줄임 | cases와 같음 | cases와 같음. 리터럴은 r2 조사에만 있다 |
| 27 | QG·Q1S·Q9 | 없음 | 조사 권고 행(분모 밖) → cases 필수 | 필수 | 필수 |
| 28 | case ID 형식 | `GSP01-RO2-T1-{R}-{X}-{D}`, R1c·R10 접두(`cases-draft.md:155`) | 조사 `GSP01B-T1-R{n}-X{n}-{D}`, `GSP01B-T1-R10-{RECOVER,FINALIZE}-X{n}`, `GSP01B-T2-…`, `C16P-S0A0F0`, `C16W-{PAUSED,TICK,RESUMED}`(`unit-b.md:413-420`) | `GSP01B-T1-R10-{X}-{recover,finalize}`, T2 토큰 없음, C16 소문자 꼬리 | r3와 같음(r4 `cases.md:211-215`) |
| 29 | C-R1 oracle | "GUI thread 읽기 0"(`contract-draft.md:108`) | "선택 slot이 **직접** 부르는 GUI `get_session`·`chunks`·`capture_health` 0", spy thread·frame | 같음 | "직접" = 바로 위 호출자 frame, `_recording_live` frame 제외(r4 `cases.md:180`) |
| 30 | D=E 주입 | 없음 | 없음 | 없음 | worker 선택 읽기 호출 지점으로 한정, 1회성 주입은 그 지점 호출만 셈(r4 `cases.md:174-175`) |
| 31 | 영수증 전제 | 없음 | 없음 | §2.1 신설(RV-02) | 같음. b 112/102/16/10/8 |
| 32 | MC-1 검출 | C16P·C16W | C16P-S0A0F0, C16W-PAUSED·TICK | 3행 | 3행 |
| 33 | 행 번호 기준 | cf1e561 | fb6c500(→QT 이동표) | fb6c500 | fb6c500. OBS1-FIX 공개 tree에서 다시 고정(BASE 행은 §2.3) |
| 34 | 변이 X 이름 충돌 | — | — | — | OBS1-FIX r2의 변이 X1~X12와 예외 X1~X7이 같은 이름(r4 `contract.md:190`). 이 문서의 X는 예외다 |

## 7. L 산술 검산

산식: 표시값 = Σ(봉인 chunk frame / chunk rate, 현재 epoch 제외) + 현재 epoch 수락 frame / rate, 서식 `:.2f`(BASE `main.py:1469-1475`). 기대는 frames×100/rate 분수로 정확히 계산했고, product식 float 덧셈 뒤 `:.2f`로도 다시 찍었다.

| 행 | 구성(frame@rate) | 정확값(1/100초) | float `:.2f` | 원문 기대 | 일치 |
| --- | --- | ---: | --- | --- | --- |
| L02 | 0@48k | 0 | 0.00 | 0.00 | 예 |
| L03 | 1440@48k | 3 | 0.03 | 0.03 | 예 |
| L04 mic / system | 1440@48k / 882@44.1k | 3 / 2 | 0.03 / 0.02 | 0.03 / 0.02 | 예 |
| L05 | 1440 봉인 + 960 현재 | 5 | 0.05 | 0.05 | 예 |
| L06 기대 / BASE | 캐시 1440 + 960 / 0 + 960 | 5 / 2 | 0.05 / 0.02 | 0.05 / HEAD 0.02 | 예 |
| L07 | 1440 + 960 | 5 | 0.05 | 0.05 | 예 |
| L08 | 480 | 1 | 0.01 | 0.01 | 예 |
| L10 | 1 | 1/480 | 0.00 | 0.00 | 예 |
| L11 기대 / BASE | 캐시 1440 + (960+480) / 동결 | 6 / 5 | 0.06 / 0.05 | 0.06 / HEAD 0.05 | 예 |
| L13 기대 / M17 / BASE | 0 + 480 / 캐시 1440 + 480 / 동결 | 1 / 4 / 5 | 0.01 / 0.04 / 0.05 | 0.01 / 0.04 / HEAD 0.05 | 예 |
| (참고) M19 L11 | 0 + 1440 | 3 | 0.03 | 원문 수치 없음 | — |
| (참고) M11 L05 | 같은 epoch 봉인분만 0 + 960 | 2 | 0.02 | r2 "0.02 대 0.05" | 예 |
| (참고) L14 (a) | 1440 → 1440 + 480 | 3 → 4 | 0.03 → 0.04 | r2 0.03 → 0.04 | 예 |

- 모든 값에서 소수 셋째 자리가 정확히 5인 경우는 0이다.
- L13 BASE 0.05는 "새 녹음 시작 뒤 주입 전에 비busy tick이 없다"는 전제의 값이다. 시작 중 busy tick이 있으면 BASE도 `mic 0.00초`를 거쳐 0.01이 될 수 있다(r2 `research/unit-b.md:292`). 그래서 주입을 첫 tick 전에 걸어야 BASE·정답·M17이 셋 다 갈린다.

## 8. 관찰

- **필수 변이(b.4 11개) 검출 행이 아닌 행은 35행이다.** 정확한 목록은 §4 표의 필수 변이 칸이 "—"인 행이다.
  - T1 15: R8-X1-N·R8-X6-N 2, R9의 X1·X2·X6 × {A, P} 6, R10 6, R6-XO-A 1
  - T2 11: Q2 3, Q3 2, Q7 2, Q8-track-health-detail 1, QG 2, Q9 1
  - L 8: L01·L02·L03·L04·L07·L10·L12·L13
  - C16W 1: after-resume
- **권고 후보(M17~M24)까지 넣어도 검출 행이 아닌 행은 29행이다.** 위 35에서 Q8-track-health-detail(M21)·QG 2(M20)·Q9(M23)·L12(M18)·L13(M17)을 뺀 것이다. 이 29행은 선택 변이(M6b·M12·M13·M14)를 빼면 어느 변이도 죽이지 않는 회귀·관측 행이다.
  - Q2는 자연 발생 R6·R7 실패를 지나므로 M6·M7이 죽일 수 있다 [추론]. 원문 검출 목록에는 없다.
  - L13은 M7(chunks 실패 때 tick 나머지 return)에서도 captured가 동결되므로 검출될 수 있다 [추론]. 원문 목록에는 없다.
- **R8-X1·X6은 BASE에서 이미 잡힌다**(`main.py:730`). 수정본에서는 C-R9 회귀 방지 행이다. OBS-8(목록 조회 실패 뒤 details가 이전 세션으로 남음, r4 `contract.md:341`)은 범위 밖이라 R8 행은 details를 단언하지 않는다.
- **Q1S는 BASE에서 PASS로 보인다**(같은 선택 재렌더 `main.py:765` → `chunks` X4가 `:804`에서 잡힘). 손상 형이 inventory `inspection_error`를 만들면 동기 분기 `:788-793`으로 가서 기대가 깨진다(r4 `cases.md:154`).
- **QG 보류 함정.** barrier로 보류한 선택 읽기가 `_inventory_pool`에 있으면 닫기의 `waitForDone`(BASE `:1524`)과 pool 소멸자가 막힌다. 해제는 파괴 전에 하거나 다른 thread timer로 한다(r2 `research/unit-b.md:98-101`).
- **Q9 barrier 위치.** 정지 성공 뒤 ENDED 흐름이 GUI thread에서 `get_session`을 부르므로 barrier를 `Library.get_session` 전체에 걸면 GUI가 멈출 수 있다. 선택 worker 함수 안에 둔다(r4 `cases.md:181`).
- **GD-27.** `tests/ui/test_track_health_ui.py:292-300`은 선택 직후 details를 캡처한다. details를 비동기로 바꾸면 최소 대기가 필요하다(r4 `cases.md:188`).

## 9. 확인하지 못한 것

- BASE 예상은 모두 정적 읽기다. 시험·probe 실행은 0이다. L06·L11·L12·L13의 HEAD 값도 원 문서의 정적 서술이고 실행 기록이 아니다.
- AI 패널 단언이 R2·R3 caught 행의 BASE 판별을 결정한다는 판단은 "이전 선택 A에서 `ai_bridge.selection(A)`가 성공해 `panel.session_id == A`"라는 fixture 가정에 기댄다. 첫 선택에서 실패를 주입하면 BASE도 통과할 수 있다.
- Q7·Q1S의 BASE PASS는 손상·주입 방식이 정해지지 않아 조건부다.
- C16W의 사용자 일시정지에서 `power.resume_required`가 거짓이라는 것(절전 문구로 덮이지 않음)은 실행으로 확인하지 않았다.
- R6 X5(Content 전용 오류)를 `ai_bridge.tick` 안 어느 호출에 주입하는지(`panel.load` 경유인지 `tick` 자체 raise인지) 원문에 없다.
- `content.py`·`ai_bridge.py`·`recovery.py`·`status.py`는 BASE 사본에서 필요한 줄만 읽었다. 전체 코드 지도는 별도 조사(`research/code-map.md`) 몫이다.
