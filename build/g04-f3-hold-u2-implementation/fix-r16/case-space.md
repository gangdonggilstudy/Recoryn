# G04-F3-HOLD-U2-FIX-R16 경우의 수 설계(코드 작성 전)

작성 rcy-claude-pa(w5:pA, 이번 수정의 작성자), 2026-12-22. 근거:
- root 판정 `build/g04-f3-hold-u2-scope/decision-r16-recheck-r7.json`(75a575c6…)
- pB 재확인 `build/g04-f3-hold-u2-product-review/recheck-r7.md`(92c082d4…)
- 제약 R12-ACK01(`decision-r12-ack01.json` 460dd1b7…)과 R13HAND01(`decision-r13-hand01.json` 986ef0c0…)

출발점은 `fix-r15/candidate`(19 code, spec-exact23-r15 LF hash 일치 확인)이고, 범위는 정확 23 안이다.

**작성 순서 기록.** §1~§5는 제품 코드를 고치기 전에 썼다. §6(U2P-R-10)의 경로별 세부는 하위 에이전트 분석(`fix-r16/t10/`)을 확인한 뒤, 해당 시험 코드를 쓰기 전에 보강한다. 보강 시점은 §6 머리에 적는다.

## 0. 공통 규칙

- **새 시험 ID 없음.** 신규 89 노드(기능 86 + 감사 3)와 그 분모는 바꾸지 않는다. R15처럼 기존 노드 `test_library_db_lane[G04-HU2-L21]` 안에 이름 있는 부분 경로(R16-*)를 더하고, 증거 JSON(`L21-R16-*.json`)을 남긴다. 문서 4는 fix-r15 spec 원본 그대로다(이 단위에서 수정하지 않음).
- **oracle 원칙.**
  - 기대값은 제품 상수나 함수로 계산하지 않는다. 손 값(create/transition으로 만든 CREATED/0, RECORDING/1, chunks `[]`)을 쓴다.
  - fence 없는 plain Library와의 차등을 쓴다(R09).
  - 호출 수는 wrapper로 관측한다(PERF).
  - capture 경로는 R11 동작이 기준이다(R07: R11 library 사본 차등 probe를 별도 증거로 둔다).
- **결정적 순서.** monkeypatch 주입 지점, 가짜 `_entry_clock`, 명시 fence 발행(`_sql_fenced.add`, `discard_when`)만 쓴다. sleep에 의존하지 않는다.
- **변이.** 결함마다 1개 이상, 임시 사본에서 하나씩 적용한다. 목표 노드가 정상본에서 PASS하고 변이본에서 목표 단언으로 FAIL해야 KILLED다. import·수집 실패나 timeout은 KILLED로 세지 않는다.

## 1. U2P-R-07 — capture scope 안 query_only 진입 재조정 유지

**요구.** `_sql_section`은 query_only이고 capture scope와 sql_capture가 **모두 없을 때만** 진입 재조정을 건너뛴다. capture scope나 sql_capture 안에서는 원래의 단회 capture 재조정(R11 동작, `retry_contention=False`)을 유지한다(ACK01 "Capture paths unchanged").

**입력 분할.**
- D1 문맥: {없음, capture scope, sql_capture}
- D2 조회: {get_session, chunks, recover_session(capture_control) 내부 조회}
- D3 fence: {scope 진입 뒤 새 fence 있음, 없음}
- D4 controller: {drained(정지), 미배출}

**제약.** recover_session(capture_control)은 capture scope 문맥에서만 의미가 있다. 문맥 없음에서는 proof가 적용되어 fence를 유지한 채 committed 값을 돌려준다(R13 계약, 기존 R13 부분 경로가 덮음). sql_capture는 capture 쓰기 내부 상태라, 공개 경로로 결정적으로 만들 수 없으면 조건식 동치와 변이로만 다룬다(§1 한계).

**필수 행(유일 ID).**

| ID | 문맥 | 조회 | fence | controller | 기대(손 oracle) |
| --- | --- | --- | --- | --- | --- |
| R16-C01 | capture scope | get_session | 새 fence | drained | RECORDING/1 반환, 재조정이 fence를 지움(stamp 0). R11과 같음 |
| R16-C02 | capture scope | chunks | 새 fence | drained | `[]` 반환, stamp 0 |
| R16-C03 | capture scope(recover) | recover_session 엄격 section 뒤 새 fence | 새 fence | drained | 성공(previous RECORDING → INTERRUPTED) |
| R16-C04 | 없음 | get_session | fence | drained 등록 | proof가 RECORDING/1을 돌려주고 fence 유지(stamp 불변) |
| R16-C05 | 없음 | chunks | fence | drained 등록 | `[]`, fence 유지 |

분모: 필수 5행. 무제약 곱 3×3×2×2=36 가운데 위 제약으로 실행 가능한 대표 행을 고른다. 미배출 controller와 sql_capture 행은 §6에서 M05 시험이 덮는 범위와 함께 정한다.

**변이.** M-R07: 조건을 R15의 `not query_only`로 되돌림 → R16-C01~C03 FAIL(StateConflict SESSION_OPERATION_IN_PROGRESS) 예상.

## 2. U2P-R-08 — 두 번째 proof가 None이면 같은 1 s 예산 안에서 일반 조회 1회 재시도

**요구.**
- get_session/chunks에서 일반 조회가 `SESSION_OPERATION_IN_PROGRESS`로 거부되고 두 번째 proof가 None이면(fence가 이미 사라짐), 공개 호출 진입 때 정한 1 s 예산이 남은 경우에만 일반 조회를 **정확히 1회** 다시 한다.
- 재시도도 거부되면 그 오류를 그대로 던진다(더 반복하지 않음).
- proof가 적용되지 않는 문맥(capture scope, root/loan 안)에서는 재시도하지 않는다(capture 경로 불변).

**입력 분할.**
- D1 조회: {get_session, chunks}
- D2 두 번째 proof 시점 상태: {fence 사라짐, fence 남음(값 반환)}
- D3 예산: {남음, 소진}
- D4 재시도 결과: {성공, 다시 fence로 거부}
- D5 문맥: {일반, capture scope}

**필수 행.**

| ID | 조회 | 순서(주입) | 기대 |
| --- | --- | --- | --- |
| R16-Q01/Q02 | get/chunks | fence 발행 → 일반 조회 거부 → 같은 stamp `discard_when` → 두 번째 proof None, 예산 남음 | committed 값(get CREATED/0, chunks `[]`), 일반 조회 정확히 2회, fence 없음 |
| R16-Q03/Q04 | get/chunks | 같음, 단 거부 직후 가짜 시계를 진입+1.0 s로 | 원 `SESSION_OPERATION_IN_PROGRESS`, 일반 조회 1회 |
| R16-Q05/Q06 | get/chunks | 같음, 단 재시도 직전에 새 fence 발행 | `SESSION_OPERATION_IN_PROGRESS`, 일반 조회 정확히 2회(무한 반복 없음), 새 fence 유지 |
| R16-Q07/Q08 | get/chunks | 거부 뒤 fence가 남아 있음 | proof 값 반환, 일반 조회 1회(기존 R15 경로 6 conflict-then-fence와 같은 계약) |
| R16-Q09/Q10 | get/chunks | capture scope 안, 일반 조회가 `SESSION_OPERATION_IN_PROGRESS` | 그대로 거부, 일반 조회 1회 |

분모 10. 무제약 곱 2×2×2×2×2=32에서, fence가 남으면 재시도 분기에 들어가지 않으므로 D3·D4가 무의미하다. capture scope에서는 proof가 적용되지 않으므로 D2~D4가 무의미하다. 이 제약으로 10행이 된다.

**변이.** M-R08a: 재시도 제거(R15 동작) → Q01/Q02 FAIL. M-R08b: 예산 검사 제거 → Q03/Q04 FAIL. M-R08c: 재시도를 반복(1회 제한 제거) → Q05/Q06 FAIL(호출 수). M-R08d: capture 문맥에서도 재시도 → Q09/Q10 FAIL.

## 3. U2P-R-09 — proof 공개 오류를 fence 없는 일반 경로와 같게

**원인 분석**(코드와 pB 관측 `recheck-r7-evidence/M01/tree/r7-observations/D-*.json`).
- user_version 2: get_session/chunks의 일반 경로는 `_live` → `_writer_intent` → `_check_version`에서 ValueError가 나고, 그 결과 `_invalidate_same_history_observation(cut)`와 `ValidationError(DELETION_HISTORY_UNAVAILABLE)`가 된다(library.py:1529-1545, 1162-1210). proof는 R lane 열기의 `DATABASE_VERSION_INVALID` → `_raise_sql_failure` → "Unsupported library schema"를 낸다.
- 손상 deleted 행: page 차이의 원인은 literal이 아니라 **무효화 부작용의 차이**다. 일반 get_session은 실패하며 권한을 무효화하므로 뒤의 page가 `_require_history`에서 HISTORY_UNAVAILABLE이 된다. proof는 무효화하지 않으므로 page proof가 숨은 fenced 대상의 손상 행을 검증해 "Unsupported deletion status"를 낸다.
- page를 먼저 부르면(무효화 전), 일반 page는 숨은 세션('old'는 트리거로 visible에서 빠짐)을 보지 않아 `[]`를 돌려준다. page proof는 fenced 대상 전체를 검증해 오류를 낸다. 같은 committed 상태에서 결과가 다르다.

**요구.**
- (R09-a) 비page proof(get_session/chunks)가 내는 `ValidationError`는 일반 경로처럼 `ValidationError(DELETION_HISTORY_UNAVAILABLE)`로 바꾸고, 같은 관측 cut이면 권한을 무효화한다(`_live`와 같은 규칙). KeyError, StateConflict, ValueError("Library is closed")는 바꾸지 않는다.
- (R09-b) page proof는 일반 page처럼 **page 행 가운데 authority known이 아니고 reserved가 아닌 행만**, page 순서대로 deleted 행을 검증한다(`_db_intent`와 같은 오류: 정수 검사, 상태 "Unsupported deletion status"). page에 없는 fenced 대상은 검증하지 않는다(일반 경로도 보지 않음).

**입력 분할.**
- D1 상태: {normal, missing, db_row_only, journal_tmp, corrupt_row, user_version2, public_deleted}(pB 7상태) + {user_version2_at_proof_read: R lane 열기 뒤 proof의 PRAGMA 읽기 직전에 버전 변경, 1934-1935 경로}
- D2 순서: {A: get → chunks → page → list, B: page → list → get → chunks}
- D3 조회: 4종(get_session, chunks, sessions_page, list_sessions)

**분모.**
- 7상태 × 2순서 × 4조회 = 56 비교
- + 1934 경로 2비교(get, chunks)
- = **58**

oracle은 같은 상태와 순서를 plain Library에 적용한 결과와의 튜플 동치(예외 타입, args, 또는 값)다. 모든 비교에서 fenced 쪽의 fence stamp가 불변이어야 한다. 1934 경로의 plain 기준은 user_version2 상태의 plain 결과다(일반 경로에는 lane 열기 뒤 버전 변경이라는 구분이 없다).

**R15 손 oracle 갱신(판정 조항).**
- #8과 #10의 기대를 상수 literal에서 plain 차등으로 바꾼다.
- #8 뒤에는 fresh 재감사로 권한을 복구해서, #9(catalog meta)와 #10이 각자의 목표 분기에 닿게 한다(무효화 때문에 `_require_history`에서 먼저 실패해 비판별이 되는 것을 막음).

**변이.** M-R09a: 비page literal 정규화 제거 → user_version2 순서 A의 get/chunks 불일치. M-R09b: 무효화 생략 → corrupt_row 순서 A의 page/list 불일치. M-R09c: page가 숨은 fenced 대상까지 검증 → corrupt_row 순서 B의 page/list 불일치.

## 4. U2P-PERF-01 — P1과 P2

**요구.**
- (P2) `verify_deletion_history`의 R 감사 읽기(deleted_sessions, sessions, storage_visible_sessions, storage_pending_deletions)를 행 단위 커서 순회 대신 문장마다 `fetchall()` 1회로 바꾼다. 같은 R transaction이고, 결과 집합과 검증 순서는 같다.
- (P1) `sessions_page` 일반 경로의 행별 `_db_intent`를 페이지당 1문장으로 바꾼다. 행 필터 순서(known → reserved → DB intent)와 오류(정수 검사, "Unsupported deletion status")의 첫 발생 위치(page 순서)는 같다.
- DATABASE_REPLACED 탐지는 약화하지 않는다. identity 확인은 문장, fetch, borrow마다 그대로이고, 행마다 하던 중복 확인만 사라진다.

**입력 분할(P1 동치).**
- D1 page 행의 deleted 행: {없음, DELETE_PENDING, DELETED_LOCAL, 상태 손상, generation 0}
- D2 known/reserved: {아님, known}
- D3 위치: {첫 행, 중간 행}

visible에 남은 행과 deleted 행이 공존하는 상태는 트리거 때문에 정상 경로로는 생기지 않는다. 그래서 외부 SQL로 visible 행을 다시 넣는 명시 손상 주입으로 만든다.

필수 행 R16-P01~P06:
- P01 정상 행만 → 전부 반환
- P02 중간 행 DELETE_PENDING → 그 행만 제외
- P03 중간 행 상태 손상 → "Unsupported deletion status"
- P04 첫 행 generation 0 → 정수 검사 오류(일반 경로와 같은 타입과 args를 plain 차등으로)
- P05 손상 행이 authority known 세션이면 → 검증하지 않고 제외(known 우선)
- P06 두 손상 행 → 첫 page 순서 행의 오류

손 기대값으로 판정한다.

**호출 수 회귀(시간 아님).** 하위 에이전트의 R15 기준선(`fix-r16/perf/`)을 확인한 뒤 수치를 고정한다. 단언 형태는 다음과 같다.
- R16-N01: 같은 페이지 수(예: 129와 256 세션, 2페이지)에서 `list_sessions` 1회의 identity 확인 수와 R borrow 수가 같다(행 독립).
- R16-N02: 페이지 수가 1 늘 때의 증가가 상수 이하다.
- R16-N03: 정상 상태 두 번째 `verify_deletion_history` 1회의 identity 확인 수가 세션 수(예: 10과 300)와 무관하다.

**N-scaled probe(시험 아님, 증거).** N=1,000과 8,000에서 생성자 직후 list_sessions 성공을 보인다. R15 기준선과 비교한다.

**탐지 불약화.** R16-R01: `list_sessions`와 `verify_deletion_history` 진행 중 identity 불일치(기존 L21의 inode 교체 주입 방식, 파일:줄 4110-4120 패턴)가 여전히 거부/UNAVAILABLE로 끝난다. 기존 DATABASE_REPLACED 시험도 전부 통과해야 한다.

**변이.** M-P1: 행별 `_db_intent` 복원 → N01/N02 FAIL. M-P2: 커서 순회 복원 → N03 FAIL.

## 5. 기존 시험과의 대응

- R13 부분 경로("read", "stamp-*", "deleted", "tmp", "bad-row")의 손 기대는 바꾸지 않는다. tmp/bad-row는 R09-a 뒤에도 같은 literal(HISTORY_UNAVAILABLE)이다. 무효화가 추가되므로 끝의 fresh 재감사(이미 있음)가 복구한다.
- R15 경로 1~10은 §6에서 판별력을 다시 정한다. #8과 #10은 §3대로 plain 차등이 된다.
- 신규 89 노드의 LF·CRLF 실행, recheck-r7 probe 4파일(D·C·S·Q, capture, race, r7b)의 재실행은 작성자 게이트다. probe 기대는 R07/R08/R09 수정 뒤에 모두 PASS여야 한다. D probe는 7상태 모두 mismatches `[]`.

## 6. U2P-R-10 — 시험 판별력

판정 조항:
- M05 kill(capture scope의 `retry_contention=False` 분기를 실제 `_sql_section` 경로로)
- R15 경로 1/5/6a/7 판별화 또는 주장 철회
- 경로 8 도달(proof의 PRAGMA 검사) 또는 철회
- 경로 10 완전 복원(visible/pending 행까지)

**작성 순서(사실대로).**
1. 이 절의 경로별 설계는 하위 에이전트 t10의 분석(`t10/analysis.md`, `t10/proposed_tests.py`)이 맡았다.
2. pA는 초안 9개를 R16 후보에서 먼저 실행해 9 passed를 확인했다(`runs/t10-draft-r1-lf`).
3. 그 뒤 접두사만 바꿔 L21에 통합했다.
4. 이 절의 문서화는 통합 **뒤에** 했다. "경우의 수를 먼저 쓴다"는 규칙에서 벗어난 점이고, 보고서에 기록한다.

| ID | 경로 | 입력(분할) | 독립 oracle | 판별 변이 |
| --- | --- | --- | --- | --- |
| R16-T01 | 1 | 비문자열 id {123, `[]`}, str 하위형 1 | 손 literal "Unsafe identifier"와 plain 차등. 하위형은 fenced BUSY / plain CREATED/0 | T10-M-P1 |
| R16-T05 | 5 | 첫 cut 뒤 fence 소멸 + committed 삭제 행 | `Session has a deletion intent`(손)와 plain 차등, cut 2회 | T10-M-P5 |
| R16-T06a | 6a | {get_session, chunks} × 원 조회 직후 삭제 commit과 fence | deletion intent(손)와 plain 차등 | T10-M-P6S/P6C |
| R16-T07 | 7 | page section 종료 직후 삭제 commit과 fence | [other](손)와 plain 차등, catalog 불변 | T10-M-P7 |
| R16-T08 | 8 | {get, chunks, page} × R 연결을 연 뒤 BEGIN 전 버전 2 | 비page HISTORY_UNAVAILABLE, page schema literal(손)과 plain 정적 v2 차등 | T10-M-P8 |
| R16-T10 | 10 | 10a 숨은 손상 행(get, chunks) / 10b visible 유지 손상(page) | 손 literal과 plain 차등. 세 표 snapshot 동일, 공개 page [old, other], pending [] | T10-M-P10S/P10P |
| R16-M05-B | M05 | recover_session(capture_control) + root 경합(barrier) | BUSY, 재시도 대기 0. 양성 대조: 경합 없으면 성공하고 stamp 0 | T10-M05, T10-M05a |
| R16-M05-A | M05 | capture scope get/chunks + S 경합 | 같음. 양성 대조가 R07 되돌림도 잡음 | T10-M05, T10-M05a, M-R07 |
| R16-M05-C | M05 | sql_capture 문맥(`_capture_registration`) + S 경합 | 같음 | T10-M05, T10-M05b |

- R15 경로 1/5/6a/7/8/10의 원 부분 경로는 남겼고 기대도 그대로다.
  - #8과 #10만 §3대로 plain 차등과 완전 복원으로 바꿨다.
  - 판별 주장은 위 R16-T*가 진다. R15 원 경로 자체의 판별 주장은 철회한다.
- §1의 sql_capture 행은 R16-M05-C가 덮는다.

## 6b. 구현 중 보강·정정(코드 작성 전 설계와의 차이)

- **§2:** M-R08c(반복 재시도)는 적용하지 않는다. 구현에 반복 구조가 없어서, 그 변이는 새 구조를 추가하는 것이 된다. 1회 제한은 R16-Q05/Q06의 호출 수 2로 단언한다.
- **§3:** page proof는 schema 버전을 권한보다 먼저 검사한다(일반 page 순서). 순서 차이로 user_version2 순서 A의 page가 불일치한 실행(`probes-prod-r1-lf`) 뒤에 발견해서 반영했다. 변이 M-R09d.
- **§4:**
  - R16-P06b를 추가했다(오류 종류를 바꾼 두 손상 행으로 page 순서를 판별).
  - 호출 수는 page 수 = N//128 + 1을 반영해 N을 {1, 127}, {129, 255}, {257, 383}으로 골랐다. 첫 설계 {1, 128, 129, 256, 257}은 빈 끝 page 때문에 틀렸다(`dev-r16-r1-lf` FAIL 보존).
  - N04(생성자 identity)와 A2(카탈로그 크기 고정, H=3·P=2 감사)를 추가했다. perf 하위 에이전트가 H=P=0만으로는 deleted·pending 순회 되돌림을 잡지 못한다고 지적했다.
  - R16-R01을 `_r16_replaced_between_statements`로 구현했다: 묶은 문장 사이의 identity 불일치 → 목록 HISTORY_UNAVAILABLE, 감사 UNAVAILABLE.
- **R15 7b/7c:** R09-a의 무효화로 7e가 HISTORY_UNAVAILABLE로 실패했다(`new89-prod-r1-lf` 보존). 7b/7c 뒤에 "무효화 관측 + fresh 재감사"를 더했다. 일반 경로도 같은 조건에서 무효화한다.

## 6c. I10 시간 의존 단언(root r7 지시, R16-OBS-I10)

**작성 순서.** 원인 가설 H1과 H2의 실행(`runs/i10-h1-*`, `runs/i10-h2-*`)은 수정 전에 했다. 이 절의 문서화는 수정 뒤에 했다.

- **요구(성질).** M1 native commit이 붙잡혀 있어 capture 등록이 대기하는 동안에도 PCM이 수락·기록된다. 그 관측이 hold 안에서 이루어진다.
- **결함(시험).** 관측이 hold 안에 있다는 것을 고정 1.0 s `sleep`과 경쟁해서 확인했다. hold 안에서 sealer의 실제 seal(fsync, 0.5~0.8 s), 등록 요청, PCM 투입과 관측이 모두 끝나야 했다. 부하나 coverage 아래에서는 hold가 먼저 끝난다. R15와 R16에 똑같이 있다(H1).
- **입력 분할.**
  - seal 시간 {실제, +0.3 s, +0.5 s}(진단 plugin `work/i10_probe.py`, 후보 밖)
  - 후보 {R15, R16}
  - case {9, 10, 11}. 11은 4 s 한계 profile이라 이 단언이 없다.
- **고친 뒤 계약(강제 순서).**
  - hold는 요청값 1.0 s를 하한으로 유지한다.
  - 그 뒤에는 시험이 관측을 마치고 `sampled`를 설정할 때까지 이어진다. 60 s는 정리용 상한이고 긍정 oracle이 아니다.
  - 관측 시점에 두 capture 등록 ordinal이 아직 grant되지 않았음(`active`에 없음)을 구조적으로 단언한다.
  - 끝에서 `sample_inside_hold is True`와 hold ≥ 1.0 s를 단언한다.
  - Δ ≤ 1.5와 FIFO 판정식은 바꾸지 않았다.
  - 실패한 실행은 `finally`에서 `sampled`를 설정해 M1 hold를 남기지 않는다.
- **oracle과 증거.**

| ID | 조건 | 결과 |
| --- | --- | --- |
| R16-I10-H1 | 원 시험 + seal +0.5 s | R15·R16 모두 결정적으로 FAIL(`inject_end`). 고친 시험의 판별 대조 역할 |
| R16-I10-H2 | 원 시험 | 지연 없이 R15와 R16의 capture 경로 작업량이 같다(재조정 시도 0, 값을 낸 proof 0, query_only section 80). R16 변경은 I10 경로에 일을 더하지 않는다 |
| R16-I10-F1 | 고친 시험 + seal +0.5 s | PASS. hold 1.14 s, 관측이 hold 안, 등록 대기, Δ 0.057, FIFO_ok |
| R16-I10-F2 | 고친 시험 + seal +0.3 s | PASS |
| R16-I10-F3 | 고친 시험, 실제 seal | I09·I10·I11 PASS. hold 1.0 s 그대로 |

- **잔여 위험.** 제품이 hold 중 PCM 기록을 막도록 퇴행하면, 이제 관측 `until`(15 s)이 시간 초과로 실패한다. M1이 관측 전까지 붙잡혀 있으므로 검출력은 유지된다. 다만 이 퇴행을 직접 주입한 변이 실행은 하지 않았다.

## 7. 미검증 계획

- 실 3.11, 원격 CI, 실장비·음성·모델은 하지 않는다.
- 전체 CRLF suite와 coverage 7종은 root QA 알림 뒤에만 돌린다.
- N=8,000 probe는 1회 표본이고, 시간 수치는 부하 영향을 받으므로 성공/실패와 호출 수만 판정에 쓴다.
