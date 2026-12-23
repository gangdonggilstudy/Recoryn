# FIX-R17 경우의 수 — U2P-R-12(R 연결 재사용)와 R-11·R-13·R-14

- **상태:** 작성자 경우의 수 r1. 코드보다 먼저 썼다. R-11·R-13·R-14 절은 초안 조사(`drafts/`)를 직접 확인한 뒤 채운다.
- **작성:** rcy-claude-pa(w5:pA). 배정은 root r16이고 판정은 `decision-r17-recheck-r8.json`(`0cd21d61…`)이다.
- **BASE:** main `4d7b297`. 출발점은 `fix-r16/candidate`(R16)이다. 행 번호는 R16 후보 LF 기준이다.

## 1. U2P-R-12 요구사항과 위험

**결함.** R16의 read view는 문장마다 새 R 연결을 연다(`_SQLAccess.execute` → `owner.borrow("R")` → `_open`).
- 한 번 열 때마다 connect, PRAGMA 5개, identity 확인 2회가 들고, release 때 close한다.
- 여기에 대출 진입과 `_check`에서 identity 확인이 1회씩 더 있다.
- 그래서 G05 depth-4 trace의 비용이 BASE의 3.2~3.8배다. 원격 CI 3.11(branch coverage)에서 worker 600 s를 넘었다.

**요구.**
- **R12-1(비용).** 깨끗하게 반환된 R 연결은 같은 owner의 idle pool(상한 `_READ_POOL_LIMIT`)에 남기고 다음 R 대출에 재사용한다.
  - 정상 상태의 R 대출은 새 `sqlite3.connect`를 하지 않는다.
  - 재사용 대출의 identity 확인은 진입 1회다. 그 뒤 문장마다 `_check`가 1회씩 한다.
  - **P-ACQ:** `_SQLAccess.execute`의 R materialize(대출 직후 한 문장)만 진입 확인이 그 문장을 덮는다.
  - **P-ID:** identity 확인은 check_path와 정규 경로 stat의 (dev, ino) 비교다. R16의 재-resolve와 동치이고 근거는 `safety.md` §2c다.
- **R12-2(설정 동치).** 재사용 대출은 대출마다 새로 연 연결과 같은 설정과 검증을 거친다.
  - `_configure(readonly=True)` 전체: foreign_keys, busy_timeout 0, query_only를 다시 쓰고, WAL과 `user_version`을 다시 검증한다.
  - row_factory는 legacy 값(없으면 None), trace callback은 owner의 현재 값(None 포함)으로 맞춘다. authorizer는 반환 때 None으로 지운다.
- **R12-3(보수적 반환).** 다음 경우에는 연결을 남기지 않고 지금처럼 닫는다.
  - body 예외, cursor·rollback 정리 오류가 있었을 때
  - rollback 뒤에도 트랜잭션이 남았을 때
  - owner가 OPEN이 아닐 때
  - pool이 상한일 때
  - 재사용 준비(`_configure`)가 실패한 연결은 닫는다. 닫기가 실패하면 `failed_readers`로 보낸다.
- **R12-4(탐지 불변).** DATABASE_REPLACED 탐지 지점을 줄이지 않는다.
  - 모든 R 대출의 첫 동작은 identity 확인이다. 재사용 경로에서는 설정 문장보다 앞선다.
  - 연결 위의 모든 문장 앞에는 `_check`가 있다.
  - 재사용 연결은 경로로 다시 열지 않으므로 `_open`의 사후 확인(경로 → 새 파일)이 다룰 새 TOCTOU가 없다. (R18 정정 U2P-R-17: 그 handle은 "connect 전후에 경로가 기대 identity였던 handle"이다. ABA와 도달 불가 근거는 safety.md §2를 본다.)
- **R12-5(lane/root 불변).** loan 수명과 대출 지점은 바꾸지 않는다.
  - root를 놓은 상태에서 대출하고, 다시 잡기 전에 반환한다. `_active` 계산과 close 대기도 같다.
  - idle 연결은 loan이 아니다. `_close_native`가 `_active == 0` 뒤 slot·failed_readers와 함께 닫는다.
- **R12-6(측정).** 단언은 호출 수(연결, identity)로 한다. 실제 시간은 CRLF 사본에서 해당 node(`G05-TRACE-depth-4`)의 wall로 보인다. 시험 시간 상한은 바꾸지 않는다.

**위험 등급:** S2(공개 차단). 보안 경계인 DATABASE_REPLACED, 설정 검증, close 수명을 건드리므로 R12-2~5를 행과 변이로 고정한다.

## 2. 인자와 동치류

| 인자 | 동치류 | 근거 |
|---|---|---|
| A 대출 경로 | 새로 열기(pool 비어 있음) / 재사용(pool 있음) / 중첩 readonly_snapshot(부모 R 사용 중) / 동시 thread(상한 초과) | R12-1·5 |
| B 반환 상태 | 깨끗함 / body 예외 / cursor 정리 오류 / rollback 뒤 트랜잭션 잔여 / owner CLOSING / pool 상한 | R12-3 |
| C 연결 상태 오염 | 없음 / R에서 PRAGMA 대입(busy_timeout, query_only, foreign_keys) / row_factory 변경 / trace callback 설치·해제 / authorizer 설치 | R12-2 |
| D 외부 변화(idle 중) | 없음 / user_version 변경 / identity 불일치(교체) | R12-2·4 |
| E 수명 | owner close(idle 있음) / close 실패 / 재사용 준비 실패 | R12-3·5 |

## 3. 분모(R-12, 계획)

| 가족 | 행 | 수 |
|---|---|---:|
| RP-A 재사용 기본 | A01 연속 R 대출: connect 0, 대출당 identity 진입 1회. A02 중첩 snapshot: 두 번째 연결 열기, 반환 뒤 둘 다 남음. A03 thread 4개 동시 대출: 남는 수 ≤ 상한, 나머지는 닫힘. A04 다른 thread에서 재사용 | 4 |
| RP-B 보수적 반환 | B01 body 예외 → 닫힘. B02 cursor 정리 오류 → 닫힘(기존 reader-cleanup 의미). B03 BEGIN 뒤 반환 → rollback, 깨끗하면 재사용. B04 CLOSING 중 반환 → 닫힘 | 4 |
| RP-C 설정 동치 | C01 PRAGMA 대입 3종 뒤 다음 대출의 값이 0/1/1. C02 row_factory: legacy 값 반영(시험이 바꾼 값). C03 trace: 연결이 pool에 있는 동안 설치·해제한 owner trace가 다음 대출에 반영. C04 authorizer 설치 뒤 다음 대출에 거부 없음 | 4 |
| RP-D 외부 변화 | D01 idle 중 `user_version=2` → 다음 읽기가 "Unsupported library schema"(pool 끈 owner와 같은 literal). D02 idle 중 identity 불일치 → 설정 문장 전에 DATABASE_REPLACED, 값 0. D03 k번째 확인 지속 실패(list, get_session, chunks, audit fresh): 모든 k에서 값·READY 0 | 3 |
| RP-E 수명 | E01 close가 idle 연결을 닫음(close 수, CLOSED, ResourceWarning 0). E02 idle close 실패 → 기존 close 실패 의미(재시도 가능). E03 재사용 준비 실패 → 연결 닫힘, `_active` 0, 오류 literal 동치 | 3 |
| RP-F 차등 | F01 같은 명령열을 pool 상한 기본값 owner와 0(R16 동작) owner에서 실행: 공개 결과·저장 상태가 같다(G05 depth-2 trace 대표 + R09 7상태 × 4조회) | 1(묶음) |
| RP-G 대출당 1회 확인(P-ACQ) | G01 materialize 읽기: 새로 열기 identity 3(진입 1 + open 2), 재사용 1. G02 사용된 loan(첫 사용 1)과 그 loan의 중첩 대출(진입 1 + 외부 `_check` 1 + 문장 1 = 3)은 표식을 물려받지 않음 | 2 |
| RP-H identity 구현(P-ID) | H01 독립 파일 5상태(변경 없음, 파일 교체, 디렉터리 교체, 같은 파일을 가리키는 junction, 삭제)에서 R17 `check()`와 R16 규칙(재-read 전체 비교)이 같고 손 기대(PASS, REPLACED, REPLACED, ValidationError 링크, FileNotFoundError)와 같다 | 1 |
| RP-N 호출 수와 시간 | N01 G05 trace 2개의 단계별 구조식(실행마다 성립): `_open` 안 identity = 2 × open. pool 0에서는 R 대출마다 open, pool에서는 reopen이 아닌 단계의 R open이 0. 총 connect·identity는 pool이 적다. N02(증거, pytest 행 아님): CRLF 사본 depth-4 node wall과 61 trace 교차 측정 | 1 |

**합계:** RP pytest 23행(A01~A04, B01~B04, C01~C04, D01~D03, E01~E03, F01, G01~G02, H01, N01). N02는 증거 실행이다. 각 행은 손 기대값이고 제품 helper로 기대를 계산하지 않는다. F01과 N01은 pool을 끈 owner를, H01은 R16 규칙의 독립 재구현을 차등 oracle로 쓴다.

**코드 뒤 변경(기록).** 하위 에이전트 A의 계측(`perf/decomp/report.md`)에서 identity 확인이 R16 초과 비용의 62%로 나왔다. 그래서 P-ACQ와 P-ID를 더하고 RP-G·H 행과 MP13~MP16을 추가했다. 기존 RP 행의 손 기대값은 바뀌지 않았다(A01은 `loan.execute` 경로라 P-ACQ 비대상). N01은 처음 쓴 "pool 켬/끔 차이 = 피한 open × 2" 등식을 실행마다 성립하는 구조식으로 바꿨다. 삭제 이력 영수증의 시간 기반 갱신 때문에 두 실행의 읽기 수가 같다는 보장이 없어서다.

## 4. 변이(R-12, 계획)

| ID | 변이 | 죽일 행 |
|---|---|---|
| MP1 | body 예외 반환도 pool에 남김 | B01, L21 오류 row_factory 행 |
| MP2 | 재사용 때 `_configure` 생략 | C01, D01 |
| MP3 | 재사용 진입 identity 확인 생략 | D02(설정 문장이 먼저 실행), A01 수 |
| MP4 | trace callback 재적용 생략 | C03 |
| MP5 | close가 idle 연결을 닫지 않음 | E01 |
| MP6 | CLOSING 중 반환을 pool에 남김 | B04 |
| MP7 | 상한 없음 | A03 |
| MP8 | rollback 뒤 트랜잭션 확인 생략 | B03(rollback 실패 주입) |
| MP9 | row_factory 재적용 생략 | C02 |
| MP10 | 재사용 준비 실패 때 닫지 않음 | E03 |
| MP11 | 반환 때 authorizer 초기화 생략 | C04 |
| MP12 | 상한 0(pool 미사용) | A01, N01 |
| MP13 | 중첩 반환에도 acquisition 표식 | G02 |
| MP14 | acquisition 인자 무시(표식만 보고 생략) | A01, G02 |
| MP15 | identity check에서 check_path 생략 | H01 |
| MP16 | materialize도 매번 확인(P-ACQ 제거) | G01(성능 성질) |

MP8(retain의 트랜잭션 확인 생략)은 동치로 예상한다. release가 먼저 rollback하고, 잔여 트랜잭션은 정리 오류로 거르기 때문이다. 정의는 `mutants/r12-mutants.json`이다. 변이 묶음 실행은 HEAVY 요청이다.

## 4b. 안전 검토 반영(하위 에이전트 C, `safety-review/findings.json`)

| 발견 | 처치 | 행 | 변이 |
|---|---|---|---|
| SR17-01 S2: close가 RW slot을 먼저 닫아 WAL이 남음 | `_close_native`가 idle을 먼저 닫는다 | E04(owner+legacy, Library: WAL 없음, main 파일만으로 행 2) | MS4 |
| SR17-02·03 S3: raw 노출 loan의 미완 cursor가 snapshot을 고정하고 handle이 살아 있음 | 외부 raw 대출은 `_raw()`(ContentStore·JobStore R 읽기)이고 retain하지 않는다 | B05(raw 노출 뒤 최신 값 2, handle 닫힘), B06(store owner idle 0) | MS1, MS2, MS5a, MS5b |
| SR17-04 S3: `_configure` 밖 연결 상태가 남음 | `_note(sql)`: 순수 읽기(SELECT·WITH·VALUES·BEGIN·COMMIT·END·ROLLBACK, `=`·`(` 없는 PRAGMA. R18에서 EXPLAIN 제외, §7.1)가 아니면 retain하지 않는다 | C01(a)(설정 문장 loan 버림), C05(PRAGMA 3종·ATTACH·호출형 PRAGMA 뒤 기본값) | MS1, MS3 |
| SR17-05 S3: P-ACQ 경계 시험 공백 | 덮음 표식은 R 읽기 view가 대출 직후 세우고, 다음 `_check()`가 소비한다 | G03(M·R loan 묶음 view의 첫 문장도 교체 거부) | MX14, MP13 |

R12-2의 "같은 설정" 주장은 다음 집합으로 좁혔다.
- `_configure` 5문장, row_factory, trace, authorizer
- 그 밖의 연결 상태는 위 표시로 막는다. 상태를 바꿀 수 있는 문장이나 raw 노출이 있었던 연결은 남기지 않는다.

**최종 RP:** pytest 28행(A01~04, B01~06, C01~05, D01~03, E01~04, F01, G01~03, H01, N01). 변이는 22개다(`mutants/r12-mutants.json`).

## 5. R-11·R-13·R-14(하위 에이전트 B 초안을 pA가 검토해 통합, 근거 `drafts/r1{1,3,4}/notes.md`)

### R-11 결합 상태의 page·list literal

- **분할:** J(journal) {none, tmp, touch, gone} × D(DB) {none, corrupt, uv2, corrupt_uv2} = 16칸이다. R16 단일 상태 4칸(none×{none, corrupt, uv2}, tmp×none)을 빼면 12상태다.
- **분모:** 12상태 × 조회 4(get_session, chunks, sessions_page, list_sessions) = 48행. 여기에 fail-closed race 4행(race_tmp × {none, uv2} × {page, list})을 더해 **52행**이다.
- **위치:** L21 부분 경로 `_r17_r11_combined_states`. ID는 `R17-R11-<state>-<read>`이고 증거는 `L21-R17-r11-combined-states.json`이다.
- **oracle:** 행마다 새 plain/fenced 쌍의 차등이다. 여기에 fence 없는 프로그램 순서로 쓴 손 literal, stamp 불변, 세 표 복원을 함께 단언한다.
  - page·list: uv2이면 "Unsupported library schema", 아니면 HISTORY_UNAVAILABLE
  - get·chunks: (touch, none)만 값이고, 나머지는 HISTORY_UNAVAILABLE
- **제품:** page proof의 journal 오류를 `journal_error`로 미뤄, version·history 검사 뒤에 던진다. 비page는 바꾸지 않았다.
- **변이:** M-R11a(gone 4행 검출), M-R11b(미룬 raise 삭제, race 2행 검출). 정의는 `drafts/r11/mutants/`다.

### R-13 I10 Δ의 관측 지연

- `requested_end`(요청 hold의 sleep 끝)를 기록한다. 시험이 늘린 구간 `[requested_end, inject_end]` 가운데 그 등록의 enqueue 뒤에 겹친 부분만, leading M이 주입 M1일 때 Δ에서 뺀다.
- 1.5 s 판정식과 시간 상한은 그대로다. 사건 분할 r은 raw Δ로 계산한다.
- **행:** 기존 I10 node. 증거로 `delta_raw`와 `test_hold_extension`을 기록한다.
- **확인(초안 실행):**
  - 관측 지연 0, 0.6, 2.0, 3.0 s에서 PASS
  - 제품 M COMMIT 뒤 +1.5 s에서 FAIL(PERFORMANCE_DELTA)
  - 제품 W COMMIT 뒤 +1.5 s에서 FAIL(FIFO)

### R-14 D08 fence와 marking의 순서

- **원인(코드 추적과 강제 재현):** 선행 fence는 writer의 주기 health COMMIT 직후, try-only root 재획득이 실패한 데서 나온다.
- **분할:** D08 node 하나 안에서 두 강제 순서를 실행한다.
  - mark-first: INTERRUPTED/2, 첫 공개 stamp 0
  - fence-first: RECORDING/1, stamp > 0
- **사실 단언:** `_d08_order_facts`가 강제한 순서가 실제로 일어났음을 단언한다(fence 출처 thread와 purpose, marks_before, 각 mark의 결과).
- **확인(초안 실행):** CRLF 20/20. dev 포함 45행이 각 순서마다 한 형태로만 나왔다.

### 통합 확인(pA 실행)

- 관련 모듈 18개 2,754개 LF·CRLF PASS(`runs/mod*-lf`, `runs/mod*-crlf`)
- 정적 검사 PASS(`runs/static1-lf`)

## 6. 제외·미검증(계획)

- 실제 파일 교체: Windows에서 열린 DB 파일의 rename·삭제가 막히므로 기대 identity를 바꿔치기하는 기존 방식(R16-R01, pB G probe)을 쓴다.
- `journal_mode` 변경: 열린 연결이 있으면 WAL을 해제할 수 없다. 그래서 재사용 중 DATABASE_NOT_WAL은 구성할 수 없다. 검증 문장은 남긴다.
- 원격 CI 3.11 실제 통과는 root 원격 CI가 확인한다.

## 7. FIX-R18 — pB recheck-r9(`d7f03b69…`)의 새 S3 3건(코드보다 먼저 씀)

### 7.1 U2P-R-15: `EXPLAIN`이 남기는 연결 상태

- **요구:** idle pool에 돌아가는 R 연결은 순수 읽기만 실행한 연결이어야 한다.
  - `EXPLAIN <문장>`은 머리 단어만 보고는 안의 문장이 무엇인지 모른다. 실측으로 `EXPLAIN PRAGMA x=v`는 `mode=ro`+`query_only`에서도 연결 상태를 바꾼다(pB `pb01-explain-pragma.json`).
  - 그래서 `EXPLAIN`(`EXPLAIN QUERY PLAN` 포함)은 모두 순수 읽기가 아니다. 그 loan은 retain하지 않고 닫는다(R16과 같은 1회용).
- **제품 영향:** 제품 호출처는 0이다(grep). compat 경로(`_LooseSQLAccess`)의 R 분류는 그대로 둔다. R loan은 닫히므로 상태가 남지 않는다.
- **분류 손 표(`_plain_read`, 독립 기대):**

| 입력 | 기대 |
|---|---|
| `SELECT 1` | 참 |
| `  with a AS (SELECT 1) SELECT * FROM a` | 참 |
| `VALUES(1)` | 참 |
| `BEGIN` / `COMMIT` / `ROLLBACK` / `END` | 참 |
| `PRAGMA user_version` | 참 |
| `PRAGMA case_sensitive_like=1` / `PRAGMA case_sensitive_like(1)` | 거짓 |
| `EXPLAIN SELECT 1` | 거짓 |
| `explain query plan SELECT 1` | 거짓 |
| `EXPLAIN PRAGMA case_sensitive_like=1` | 거짓 |
| `ATTACH DATABASE ':memory:' AS aux` | 거짓 |
| `-- c\nSELECT 1` | 거짓(보수: 머리가 주석이면 retain하지 않음) |

- **행(RP-C05 확장, 같은 node):**
  - (c) `EXPLAIN PRAGMA case_sensitive_like=1`만 실행한 loan: 반환 뒤 `_idle_readers == []`이고 그 연결이 닫혔다.
  - (d) read view `EXPLAIN PRAGMA reverse_unordered_selects=1`: 반환 뒤 `_idle_readers == []`
  - (e) read view `EXPLAIN QUERY PLAN SELECT 1`: 반환 뒤 `_idle_readers == []`
  - 그 뒤 새 loan은 기본값을 본다: `reverse 0`, `'a' LIKE 'A' = 1`, `database_list = ["main"]`
  - 분류 손 표 전체가 일치한다.
- **변이:** MR15는 `_PLAIN_READ_HEADS`에 `"EXPLAIN"`을 되돌린다. C05에서 검출해야 한다.

### 7.2 U2P-R-16: lane-audit close 단언의 양성 대조

- **요구:** 감사 시험은 시험 자신의 probe close와 무관하게, 제품 R 연결의 close가 두 단계에서 실제로 일어났고 감사(ROOT·G·W·gate 밖)를 통과했음을 단언해야 한다.
  - **운영 단계:** 녹음 정지 뒤 store read transaction 1회(`content.list_revisions("content")`). 이것은 `_raw()` 노출이라 retain하지 않는다. 그 close로 계수가 1 이상 늘어야 한다.
  - **idle 형성:** Library R read view 1회(`library.get_session("content")`). 반환 뒤 `library._sql_owner._idle_readers`가 1개 이상이다. 그 연결 객체를 기록한다.
  - **close 단계:** probe close 전후 계수 차이는 정확히 1이다(시험 자신의 몫, 분리). store들을 닫는 동안의 계수 증가는 기록한 idle 수 이상이다. 기록한 idle 연결은 모두 닫혔다(`execute`가 `ProgrammingError`).
  - 두 단계 모두 `rejections == []`다.
- **변이:**
  - MR16a: `_raw()`가 `reusable=False`를 세우지 않는다. 운영 단계 close 증가가 0이 되므로 감사에서 검출한다.
  - MR16b: `_close_native`가 idle reader를 닫지 않는다. close 단계 단언과 RP-E04에서 검출한다.

### 7.3 U2P-R-17: 안전 논증 서술(문서)

- `safety.md` §2 문장을 바로잡는다. 재사용 handle은 "처음 열 때 경로가 사후 확인 시점에 기대 (dev, ino)였던 handle"이다. ABA(connect 때 B, 사후 확인 때 A)는 경로 확인으로 배제되지 않는다.
- 도달 불가 근거를 적는다.
  - 세 owner가 legacy 연결을 연 채 OPEN이다.
  - Windows SQLite VFS는 `FILE_SHARE_DELETE` 없이 연다. 그래서 OPEN 동안 DB와 상위 디렉터리의 rename·교체가 막힌다. 이것은 정적 지식이고 실측이 아니다.
  - 남는 경로는 위협 모형 밖이다.
- 선택 강화("legacy 있는 owner만 retain")는 적용하지 않는다. 이유는 다음과 같다.
  - 제품 세 owner는 모두 legacy가 있어 동작이 같다.
  - legacy 없는 시험 owner의 RP 행이 의미를 잃는다.
  - 이 판단은 root 결정 사항으로 보고한다.
- 시험 행은 없다(문서). 근거는 비작성자 검토가 확인한다.

### 7.4 분모

- 바뀌는 node는 2개다.
  - `test_library_db_reader_reuse[G04-HU2-R17-RP-C05]`
  - `test_management_commit_isolation.py`의 lane-audit node
- 새 node는 0이다. RP 28행 그대로이고, 행 안의 확인이 늘어난다.
- 변이는 3개(MR15, MR16a, MR16b)이고 CONTROL을 함께 돌린다.

## 8. FIX-R19 — 3.11 CI의 depth-4 한도 초과(성능 회귀, U2P-R-12)와 U2P-R-18(코드보다 먼저 씀)

### 8.1 원인(측정, `perf/`, 3.13 단일 프로세스, depth-4 61 trace)

- R18의 trace당 stat+lstat은 8,656회로 BASE 4,257회의 2.03배다. check_path는 649회 대 308회다.
- 늘어난 몫의 대부분은 identity 확인 249회다. 회당 DB 경로의 모든 구성요소를 lstat하고 마지막에 stat을 한다.
- 나머지 원천은 셋이다.
  - `_list_journal`의 같은 경로 중복 `check_path`. 이 줄은 BASE부터 있었고, U2에서 호출 빈도가 4.6배가 됐다.
  - `_writer_intent`의 두 번째 관측
  - 관리 사전 검증
- 3.11은 Windows stat이 느린 경로라 stat 배수가 더 크게 나타난다고 본다(정적 근거, 추정).

### 8.2 요구

- **R19-A(identity 확인 비용):** 연결을 쓸 때마다 하는 identity 확인은 DB 파일 lstat 1회로 끝낸다.
  - 이 lstat 결과에 check_path의 마지막 구성요소 규칙(링크·reparse, hard link, 특수 파일 거부)을 적용한다.
  - (dev, ino)가 다르면 DATABASE_REPLACED다.
  - 조상 전체 검사는 handle을 경로로 결속하는 곳에서만 한다: `read()`(owner 생성)와 `_open`(새 연결의 connect 앞뒤).
  - 기존 hook 시험의 호출 수를 지키기 위해 `_open`의 `identity.check()` 2회는 그대로 둔다.
- **R19-W(두 번째 관측):** `_writer_intent`의 두 번째 관측은 같은 journal 디렉터리를 stat 1회로 다시 stamp한다. 첫 관측이 방금 safe_path로 조상을 검사했다. 바뀐 stamp는 목록 경로로 보내고, 목록 경로는 다시 전부 검사한다. 시그니처는 바꾸지 않고 thread-local 표식만 쓴다. 이유는 기존 시험이 `_writer_target`을 인자 1개 함수로 바꿔치기하기 때문이다.
- **R19-E1(중복 제거):** `_list_journal`은 journal 디렉터리를 `safe_path` 1회와 stamp 1회로 검사한다. R18은 중복 `check_path`까지 3회였다.
- **의미 변화(R19-A, 판정 요청):** 같은 파일을 가리키는 조상 junction의 처리가 달라진다.
  - R18은 연결 사용 때마다 거부했다.
  - R19는 결속 때만 거부하고, 사용 때는 통과시킨다(같은 파일이므로 교체가 아니다).
  - 근거는 셋이다.
    - 제품 owner 셋은 모두 legacy 연결을 연 채라서 OPEN 동안 조상을 바꿀 수 없다(U2P-R-17과 같은 근거, 정적 지식).
    - BASE에는 사용 때 identity 확인이 없었다.
    - Library의 조상 정책 검사는 BASE와 같게 `Library._db` 접근마다 남는다.

### 8.3 행(새 node 6, 변경 1)

| ID | 입력 | 손 기대 |
|---|---|---|
| RP-H01(변경) | 독립 파일 5상태(그대로, 파일 교체, 디렉터리 교체, 같은 파일 junction, 삭제) | 아래 목록 참고 |
| R19-ID01 | identity 확인 1회의 syscall | DB 경로 lstat 정확히 1회, `check_path` 0회, stat 0회 |
| R19-ID02 | owner 생성 뒤 DB에 hard link 추가 | `identity.check()`가 `check_path(path)`와 같은 `ValidationError("Hard-linked files are not supported")`를 낸다 |
| R19-ID03 | legacy 없는 시험 owner, 생성 뒤 DB 상위 디렉터리를 같은 파일 junction으로 바꿈 | 아래 목록 참고 |
| R19-E1 | `_list_journal(stamp)` 1회 | journal 디렉터리 경로 검사가 안정 전 1회, 안정 뒤 2회다(R18은 2·3회). 처음 쓴 "정확히 2회"는 안정 전 단락 평가를 놓친 작성자 오류여서 실행 뒤 고쳤다 |
| R19-W1 | stamp가 안정된 뒤 `_writer_intent` 1회(관측 2번) | journal 경로 검사가 정확히 1회다(R18은 2회). 끝난 뒤 revisit 표식이 꺼져 있다 |
| R19-W2 | 첫 관측과 둘째 관측 사이에 `.tmp-` 게시가 시작됨 | 둘째 관측이 이를 보고 `ValidationError("Incomplete deletion intent")`를 낸다. 관측 표식 순서는 [False, True]다 |

RP-H01의 손 기대:
- 사용 확인(`check`)은 그대로 PASS, 파일 교체와 디렉터리 교체 DATABASE_REPLACED, 같은 파일 junction PASS, 삭제 FileNotFoundError다.
- 결속 확인(`read`)은 같은 파일 junction에서 ValidationError(links)를 낸다.
- R16 규칙과의 차이는 같은 파일 junction 1상태뿐이다.

R19-ID03의 손 기대:
- 따뜻한 idle reader를 재사용하는 R 대출은 PASS다(같은 파일).
- pool이 빈 R 대출(`_open`)은 ValidationError(links)를 낸다.
- 정책은 결속 시점에 남는다.

### 8.4 변이(7개 + CONTROL)

| ID | 주입 | 검출 행 |
|---|---|---|
| MR19-A1 | `check`에 조상 전체 검사(`check_path`)를 되돌림 | ID01 |
| MR19-A2 | `check`의 마지막 구성요소 규칙 제거 | ID02 |
| MR19-A3 | `check`의 (dev, ino) 비교 제거 | H01(교체 2상태)과 기존 RP·L 행 |
| MR19-A4 | `_open`의 결속 전 조상 검사 제거 | ID03(빈 pool 대출) |
| MR19-E1 | `_list_journal`에 중복 `check_path`를 되돌림 | E1 |
| MR19-W1 | revisit 표식을 끄지 않음 | W1(다음 쌍의 첫 관측도 재stamp) |
| MR19-W2 | 재stamp가 stat 대신 저장된 `_intent_stamp`를 돌려줌 | W2(변화를 못 봄) |

### 8.5 판정 요청(측정값만, (W)는 구현함)

- **(W)는 구현으로 옮겼다(8.2 R19-W).** 실측은 −194 stat/trace다.
- **(P)** `_health_authority`의 사전 검증(AM3P-03)을 검증된 index가 현재일 때 생략한다. 약 −757 stat/trace이고, BASE의 본문 검증 빈도로 돌아간다.
- **시험 쪽 여유:** main(d19)도 depth-4에 500 s(한도의 83%)를 쓴다. CI 4 vCPU면 worker 4개, worker당 600 trace다.

### 8.6 U2P-R-18

`safety.md:61`의 줄 번호를 "R17 `:860`·`:871`(R18 `:862`·`:873`)"로 고친다. 시험 행은 없다.

## 9. FIX-R20 — 관리 사전 검증 재사용(P)과 depth-4 분할(decision-r20 `22d25708…`)

**작성 순서(사실대로).** 이 절은 시험 초안을 쓴 뒤, 실행하기 전에 썼다. 규칙상 순서(경우의 수를 먼저)를 지키지 못했다. 그래서 손 기대는 실행 결과를 보지 않고 이 절에 고정한다.

### 9.1 (P) 요구

- **재사용 조건.** `_health_authority`(비캡처)는 직전에 받아들인 fresh 관측(`_health_verified`)이 아래를 모두 만족할 때만 사전 검증을 생략한다(`_verified_health_index`).
  - 같은 세대(`version == _history_version`)
  - 그 뒤 다른 관측이 게시되지 않음(`epoch == _published_observation`)
  - 같은 index 객체(`journal is _intent_journal`)
  - 안정된 관측(`settled`)
  - stamp가 `_intent_stamp`·현재 `_journal_stamp()`와 같음
  - 실패 기억 없음
  - history 있음, 열림
- **결정 시점 재확인.** 결정 시점(D/C 구간 안)에 같은 조건을 다시 보고, 재사용 index의 이 세션 세대가 authority 기대와 같아야 VALID 계열로 간다. 아니면 HISTORY_UNAVAILABLE이다(fail closed). fresh 관측이 수락되지 않을 때와 같다.
- **BASE 빈도 복귀.** stamp를 바꾸지 않는 본문 제자리 수정은 BASE의 `_index_current`와 같은 범위 밖이다(decision-r20 2_P "BASE 본문 검증 빈도로 복귀").

### 9.2 (P) 행(`test_management_preflight_reuse`, `G04-HU2-R20-*`)

**공통.**
- 실제 Library와 실제 journal을 쓴다. 기본은 mtime을 10 s 전으로 돌려 안정 상태로 둔다.
- 그 뒤 `verify_deletion_history(fresh=True)`로 authority를 다시 세운다(실행 뒤 정정). mtime 변경은 제품이 history 변화로 보아 authority를 무효화하기 때문이다(`_observe_history_stamp`). 처음 초안에서는 이 단계를 빠뜨려 첫 호출 7행이 HISTORY_UNAVAILABLE이었다.
- 첫 호출은 fresh(prefetch 1, 본문 1, 목록 2)이고 PASS다.
- 두 번째 호출의 횟수와 결과를 손으로 고정한다.

| ID | 자극(두 호출 사이) | 두 번째 호출 손 기대 |
|---|---|---|
| P1 | 없음 | 생략(prefetch 0, 본문 0, 목록 0), 결과가 첫 호출과 같음 |
| P2 | journal 디렉터리 mtime 변경(stamp 변화) | 전체(1/1/2). 바뀐 stamp가 authority도 무효화하므로 `StateConflict(DELETION_HISTORY_UNAVAILABLE)`다(실행 뒤 정정: 처음 기대는 PASS였다) |
| P3 | `_history_version += 1` | 전체, PASS |
| P4 | 안정 전 mtime(첫 관측 unsettled) | 전체(prefetch 1, 본문 1), PASS |
| P5 | 실제 index 갱신(`_refresh_intent_index`, 다른 게시) | 전체, PASS |
| P6 | 같은 내용의 다른 index 객체 | 전체, PASS |
| P7 | 재사용 판단 뒤 결정 전에 index 객체 교체(stamp·authority는 그대로) | `StateConflict(DELETION_HISTORY_UNAVAILABLE)`, 0/0/0. 세 번째 호출은 전체·PASS |
| P8 | 같은 index 객체의 이 세션 세대를 99로 바꿈 | `StateConflict(DELETION_HISTORY_UNAVAILABLE)`, 0/0/0 |

**변이(후보).**

| ID | 주입 | 검출 행 |
|---|---|---|
| MR20-P1 | 늘 재사용(조건 무시) | P2~P6 |
| MR20-P2 | 세대 조건 제거 | P3 |
| MR20-P3 | 안정 조건 제거 | P4 |
| MR20-P4 | epoch 조건 제거 | P5 |
| MR20-P5 | 객체 동일성 조건 제거 | P6 |
| MR20-P6 | 결정 시점 재확인 제거 | P7 |
| MR20-P7 | 재사용 경로의 세션 세대 비교 제거 | P8 |
| MR20-P8 | 수락 뒤 기억하지 않음 | P1 |

### 9.3 depth-4 분할

- **분할.** depth-4 2,401 trace를 `indexes[k::4]`(k = 0..3)의 4 node로 나눈다.
  - ID: `G05-TRACE-depth-4-shard-{k+1}of4`
  - 모델 검사, 손 기대, worker당 600 s 대기, faulthandler 600 s는 그대로다.
- **분할 census(`test_depth4_shards_partition_the_depth`).**
  - 크기는 [601, 600, 600, 600]이다(손: 2401 = 4 × 600 + 1).
  - 합집합은 depth-4 전체와 같고, 중복은 0이다.
  - DEPTH_CASES ID 8개(depth-0~3, shard 1~4)가 정확히 그 순서다.
- **분모.** `test_declared_trace_denominator_is_complete_and_unique`(2,801)는 그대로다. node 수는 depth 5개에서 depth 0~3 + shard 4 = 8 node가 된다.
- **변이.**
  - MR20-S1: shard 간 중복(`indexes[shard::3]`). 분할 census가 검출한다.
  - MR20-S2: 하나를 빠뜨림(`[shard::5]`). 분할 census가 검출한다.

## 10. FIX-R22 — pB recheck-r11의 S3 3건(decision-r22 `421990f4…`, 코드보다 먼저 씀)

### 10.1 U2P-R-20: (P)에서 동작을 바꾸는 조건 2개

| ID | 자극 | 손 기대 | 고정하는 조건 | 검출할 변이 |
|---|---|---|---|---|
| R20-P9 | 기억을 만드는 첫 fresh 관측에서 `_read_journal`이 OSError를 1회 낸다. 관측은 journal None·stamp S로 수락된다 | 첫 호출은 `StateConflict(DELETION_HISTORY_UNAVAILABLE)`(prefetch 1, 본문 1, 목록 1: OSError가 두 번째 목록 앞에서 바깥 except로 간다. 처음 쓴 "목록 2"는 실행 전 코드 읽기로 정정했다). 두 번째 호출은 재사용하지 않고 전체 검증(1/1/2)을 한 뒤 PASS다(일시 오류에서 회복) | `memo.journal is None` → 재사용 안 함 | pB M-P9(조건 제거: 두 번째가 기억을 재사용해 계속 거부) |
| R20-P10 | 기억이 현재인 두 번째 호출에서, 재사용 판단(`_verified_health_index`) 안의 `_journal_stamp()`가 OSError를 1회 낸다(호출자 frame으로 한정) | 재사용하지 않고 전체 검증(1/1/2)을 한 뒤 PASS다. 분류되지 않은 OSError가 `_health_input` 밖으로 나가지 않는다 | stat 오류 → 재사용 안 함(try) | pB M-P10(try 제거: OSError가 그대로 나감) |

**공통 준비(§9.2와 같음).** journal mtime을 10 s 전으로 돌린 뒤 `verify_deletion_history(fresh=True)`로 authority를 다시 세운다.

### 10.2 U2P-R-21: T1 단언의 상시 음성 대조(`tests/integration/test_append_durability_crash.py`)

- **oracle helper 분리.** writer별 기대 계산을 `crash_expectations(root, observed, persistence)`로 옮긴다. 기존 C 78행은 같은 helper를 써서 동작이 같다.
- **T1 단언에 고유 메시지를 붙인다.** `assert info["records"] == [], T1_REFUSAL`. 음성 행은 다른 단언의 AssertionError와 이 단언을 구별해야 하기 때문이다.
- **새 행 2개(`test_t1_refuses_a_recorded_writer_without_its_files`):**

| ID | 이미지 | 자극 | 손 기대 |
|---|---|---|---|
| G17-T1-NEG-journal | stage 10, tracks 2(C와 같은 cache) | 기록(records)이 있는 첫 writer 폴더의 `blocks.jsonl` 삭제 | `crash_expectations`가 `AssertionError(match=T1_REFUSAL)` |
| G17-T1-NEG-pcm | 같음 | 같은 writer의 `audio.pcm` 삭제 | 같음 |

- **전제 단언.** 고른 writer는 `records`가 1건 이상이고 두 파일이 모두 있다(자극 전).
- **변이.** M-T1: T1 단언(`assert info["records"] == [], T1_REFUSAL`) 삭제. 두 음성 행이 검출한다(다른 단언이 나도 메시지가 맞지 않는다).

### 10.3 U2P-R-19(문서만)

`safety.md` §8.1 조건 목록, §8.2 근거, '범위 밖' 서술을 코드 행과 GS11-A(`tests/integration/test_deletion_history_authority.py` 208·273·307행)에 맞춘다.

### 10.4 분모

- 새 node 4개: R20-P9, R20-P10, G17-T1-NEG 2개
- 바뀌는 node: C 78행(helper 사용, 기대 동일)
- 변이: M-P9, M-P10, M-T1 + CONTROL
