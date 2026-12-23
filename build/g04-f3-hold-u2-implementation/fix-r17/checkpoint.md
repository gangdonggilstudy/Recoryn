# CHECKPOINT — G04-F3-HOLD-U2 FIX-R17(root r16) / rcy-claude-pa(w5:pA), 작성자

**갱신 1(2026-12-23, 착수 직후).**

## 입력

| 입력 | sha256 |
|---|---|
| root 판정 `build/g04-f3-hold-u2-scope/decision-r17-recheck-r8.json` | `0cd21d61…` |
| pB 재확인 `build/g04-f3-hold-u2-product-review/recheck-r8.md` | `2b84d217…` |
| CI 로그 `build/ci-evidence/r16-gate-2e38575-core311.log` | `6a83cf40…` |

- **출발점:** `fix-r16/candidate`(19 code, LF)를 `fix-r17/candidate`에 그대로 복사했다. 문서 4개는 R16 spec 출처와 같다.
- **BASE:** main `4d7b297`. U2 파일과 겹침이 0이다.

## 범위

- **U2P-R-12(S2):** 읽기당 R 연결 비용을 줄인다. 시험 시간 상한은 올리지 않는다. 서면 안전 논증을 붙이고, DATABASE_REPLACED 탐지와 lane/root 불변식을 약화하지 않는다. 호출 수 단언과 CRLF node 실제 시간으로 보인다.
- **U2P-R-11(S3):** 결합 상태(`.tmp-` + `user_version` 2)의 page·list literal을 정규화한다. oracle은 fence 없는 plain Library와의 차등이다.
- **U2P-R-13(S3):** I10 Δ에서 관측 지연을 구조적으로 뺀다.
- **U2P-R-14(S3):** D08의 sealer `_mark_interrupted`와 선행 fence의 순서를 강제하거나 두 행으로 나눈다.

## 지금까지의 사실(코드 직접 확인, R16 후보)

- **R read 구조.** `_SQLAccess.execute`(`_library_db.py:1090-1100`)는 read view일 때 문장마다 `owner.borrow("R")`를 한다.
  - `try_borrow`는 R마다 새 `_Slot()`을 만들고 `_open`을 부른다. `_open`은 identity check, connect, `_configure`(PRAGMA foreign_keys, busy_timeout, query_only, journal_mode, user_version = 5문장), identity check 순서다.
  - release(`:677-724`)는 R 연결을 close한다.
  - 각 문장은 `Library._sql_call`(`library.py:5731`)의 `_without_root` 안에서 실행된다. root를 놓고 loan을 빌리고, 반환한 뒤 root를 다시 잡는다(`_library_db.py:1061-1067` 주석).
  - identity check(`resolve(strict)+stat`)는 try_borrow, `_check`(execute·fetch 앞마다), `_open`의 앞뒤에서 돈다.
- **lane/root 불변식.** loan을 반환한 뒤에 root를 다시 잡는다. 그래서 "구간 전체에 loan 하나"(문장 사이 root 재획득 중 loan 보유)는 이 불변식과 충돌한다.
- **유력 설계 P-POOL.** loan 수명은 그대로 둔다. 깨끗하게 반환된 R **연결**만 owner의 idle pool(상한 소수)에 보관해 재사용한다.
  - 대출마다 현재 `trace_callback`과 `row_factory`를 다시 적용한다.
  - `validate_read_version`이면 `user_version`을 다시 검증하고, `journal_mode`도 다시 검증한다.
  - 오류, 트랜잭션 잔여, authorizer·trace 변경이 있는 반환은 pool하지 않고 닫는다.
  - `_close_native`가 idle 연결을 닫는다.
  - 안전 논증과 비용 실측(connect·PRAGMA·identity·check_path 분해)은 진행 중이다.

## 진행

- [ ] perf 분해 계측(하위 에이전트 A): `fix-r17/perf/decomp/`. 실행 중이고 결과 대기다.
- [ ] R-11/13/14 초안(하위 에이전트 B): `fix-r17/drafts/`. 실행 중이고 결과 대기다.
- [x] case-space.md(코드보다 먼저, RP 20행 + N02 증거).
- [x] **R-12 구현(갱신 2):** `_library_db.py`에 P-POOL을 적용했다. 후보 LF `ab74239e…`, diff는 `diffs/_library_db.py.diff`.
  - `_idle_readers`·`_READ_POOL_LIMIT=2`·`_idle_reader`·`_reuse_reader`·`_retain_reader`를 더했다.
  - release R 분기와 `_close_native` idle 닫기를 바꿨다.
- [x] **시험(갱신 2):** `test_library_db_lanes.py` 끝에 `test_library_db_reader_reuse` 20행(`G04-HU2-R17-RP-A01..N01`)을 추가했다.
  - L21의 `_open` 주입을 `_reuse_reader`에도 걸었다.
  - 후보 LF `c7911d8a…`. **아직 한 번도 실행하지 않았다.** 메모리 때문에 실행을 보류했다(커밋 여유 1.5~2.5 GB).
- [x] 안전 논증 `safety.md` 초안. [ ] 독립 안전 검토(하위 에이전트, 메모리 회복 뒤).
- [x] **갱신 3: 첫 실행.** `tools/run_nodes.py`(BASE 4d7b297, R16 실행기를 옮긴 것, tree는 실행 뒤 삭제)로 돌렸다.
  - `runs/rp3-lf`: RP 20 + L21 = 21 PASS(37 s).
  - L21과 `:2431`·`:2547`·`:3899`의 R `_open` 주입을 `_r17_each_reader`(open과 reuse 모두)로 바꿨다. 의미는 같다. `runs/rp2-lf`는 주입 갱신 전 실행이며, L21이 epoch-cut 대기에서 FAIL했다.
  - **N01 증거**(trace당, pool / R16 경로):
    - G05-TRACE-2059: connect 1/165, identity 641/969, R open 0/164
    - G05-TRACE-0520(reopen 포함): connect 3/23, identity 129/169
  - **D03:** 따뜻한 pool에서 확인 수가 list_plain 8, list_fenced 13, get 11, chunks 13, audit 20이다. 모든 k에서 거부됐다.
  - 변이 정의: `mutants/r12-mutants.json` MP1~MP12. MP8은 동치로 예상한다. 아직 실행하지 않았다(HEAVY 요청 대상).
- [x] **갱신 4: 계측 반영으로 설계 r17c를 확정했다.**
  - **계측(하위 에이전트 A, `perf/decomp/report.md` 전사).** R16 초과 비용의 62%가 identity 확인(1회 약 0.34 ms: check_path 13 lstat, resolve, stat)이다. pool만으로는 BASE의 2배 이상이 남는다.
  - **P-ACQ.** `_ConnectionLoan.acquired_checked`. try_borrow가 새 loan을 반환할 때 True로 둔다. `_check(acquisition=True)`는 `_SQLAccess.execute`의 R materialize만 쓴다. 다른 `_check`는 표식을 지운다.
  - **P-ID.** `_DatabaseIdentity.check`를 check_path(정규 경로)와 stat의 (dev, ino) 비교로 바꿨다. resolve를 다시 하지 않는다. `read()`는 그대로다.
  - **후보 `_library_db.py` LF:** `865e0cba…`(r17c)
  - **측정**(`perf/r17/*.json`, 61 trace `indexes[0::40]`, plain, 교차):

    | 판 | 바퀴 2 | 바퀴 3 | coverage branch |
    |---|---:|---:|---:|
    | R16/BASE | 2.96 | 2.90 | 4.11 |
    | r17b(pool + P-ACQ)/BASE | 2.03 | 2.64 | — |
    | r17c/BASE | 1.54 | 1.40 | 1.57 |

    full 계측은 부하로 ±50% 흔들려 비율 근거로 쓰지 않는다.
  - **시험:** RP 23행(G01, G02, H01 추가) + L21이 `runs/rp4-lf`에서 24 PASS다.
    - D03: list_plain 4, list_fenced 13, get 11, chunks 13, audit 20회이고 모든 k에서 거부됐다.
    - N01(2059): connect 1/165, identity 477/805.
  - **남은 선택지(미적용):** 쓰기 admission의 연속 identity 3회(request, try_acquire, try_borrow; trace당 52회, 약 5%). 쓰기 permit 경계라 이번 범위 밖으로 둔다.
- [x] **갱신 5.**
  - 변이 MP13~MP16(P-ACQ·P-ID)을 추가해 `mutants/r12-mutants.json`이 16개다.
  - `safety.md` §2b(P-ACQ)와 §2c(P-ID), case-space RP-G·H, 코드 뒤 변경을 기록했다.
  - ruff check와 format(B023 수정)을 통과했다. 시험 LF `126f0d0b…`는 format 전 값이라 다시 잰다.
  - `tools/make_spec.py`(base 4d7b297)를 준비했다. 아직 실행하지 않았다.
  - **독립 안전 검토 하위 에이전트 C가 실행 중이다.** 산출은 `fix-r17/safety-review/`다.
  - **하위 에이전트 B(R-11/13/14 초안)가 실행 중이다.** r11 patch는 page proof의 journal 오류를 version·history 뒤로 미룬다.
- [x] **갱신 6: 하위 에이전트 결과 수신(둘 다 종료).**
  - **C 안전 검토**(`safety-review/findings.json`, probe 28 PASS):
    - SR17-01 S2: close가 RW slot을 idle R보다 먼저 닫아 WAL이 checkpoint되지 않는다. idle R을 먼저 닫는 것으로 고친다.
    - SR17-02 S3: raw 노출 loan의 미완 cursor가 snapshot을 고정한다.
    - SR17-03 S3: 반환된 raw handle이 살아 있다.
    - SR17-04 S3: `_configure` 밖 연결 상태(PRAGMA 호출형, ATTACH 등)가 남는다.
    - SR17-05 S3: P-ACQ 경계 시험 공백. 변이 MX14가 RP·L01~L24에서 생존하고 P08로만 죽는다.
    - **적용 계획:** raw 노출(`_check()` 외부 호출) loan과 순수 읽기가 아닌 문장을 실행한 loan은 retain하지 않는다. close 순서를 바꾼다. RP-B05·C05·E04·G03 행과 MX14를 추가한다.
  - **B 초안**(`drafts/`, report.md는 하네스가 막아 메시지로 받음):
    - r11: product patch `1beb7ec8…`, tests patch `f50a0835…`. L21 부분 경로 52행이고, R16 FAIL 10에서 초안 PASS 52가 됐다.
    - r13: tests patch `bb5cbb1d…`. 연장 hold와 enqueue의 겹침을 Δ에서 빼고 1.5 s는 유지한다. 지연 0~3 s에서 PASS, 제품 +1.5 s에서 FAIL.
    - r14: tests patch `ba5392b8…`. D08을 mark-first와 fence-first 두 강제 순서로 나눴다. CRLF 20/20.
    - 세 초안을 결합하면 new89가 LF·CRLF 89/89다. patch base는 fix-r16 후보다.
- [x] **갱신 7: 통합(직접 검토 후).**
  - **R-11:** product patch(library.py → `3cdee32e…`, 초안과 같음)와 tests patch(L21 부분 경로 52행)를 적용했다.
  - **R-13·R-14:** tests patch를 차례로 적용했다(management 파일).
  - **안전 수정(`_library_db.py`):**
    - close가 idle을 먼저 닫는다(SR17-01).
    - loan.`reusable`: `_note`로 순수 읽기 외 문장을 표시하고, `_raw()`로 외부 노출을 표시한다(SR17-02..04).
    - ContentStore·JobStore의 R 읽기는 `_raw()`를 쓴다.
    - P-ACQ를 다시 설계했다. 모든 네이티브 사용은 인자 없는 `_check()`를 지나고(기존 시험 hook 호환), R 읽기 view만 대출 직후 표식을 세운다.
  - **gate1-lf 30 FAIL(경위).** 내부 경로를 `_connection()`으로 바꿔 기존 시험의 `_ConnectionLoan._check` hook을 우회한 것이 원인이었다. 되돌렸다.
  - **gate2-lf 2 FAIL.**
    - RP-A03: legacy 없는 새 WAL의 동시 첫 접근. 시험을 제품 형태로 고쳤다.
    - lane_map_audit: 창 안 close 0회. close 단언을 finally 뒤 store close로 옮겼다.
  - **새 RP 행:** B05·B06·C05·E04·G03을 추가해 RP는 28행이다. `runs/rp6-lf` 28 PASS, `runs/fix2-lf` 감사 PASS.
  - **변이:** `mutants/r12-mutants.json` 22개(MP1~13·15·16, MX14, MS1~MS5b). `tools/make_r12_mutants.py`로 재생성한다.
  - **관련 모듈 18개(2,754개):** `nodes/modules-r17.json`. 5묶음으로 나눠 LF·CRLF를 실행한다.
  - **관련 모듈 LF 전부 PASS(2,754개).**
    - 묶음별: A 638, B 598, C1 298, C2 200, D 383, E 637.
    - `runs/modC-lf`는 작성자가 실행기 한도를 280 s로 잘못 잡아 중단됐다. 고아 0이고 NOTE를 남겼다. C1과 C2로 다시 돌렸다.
- [x] **갱신 8: 작성자 게이트(HEAVY 제외)를 마쳤다.**
  - 관련 모듈 CRLF 2,754개 PASS. 정적 검사 PASS.
  - 최종 61 trace 측정: plain 1.36~1.42배, coverage 1.57~1.9배(BASE 대비). R16은 각각 2.68~2.96배, 2.8~4.1배.
  - `spec-exact23-r17.json`(`0d73e5f1…`)을 만들었다.
  - **`report.md` 첫 줄은 BLOCKED다(HEAVY 2건 승인 대기).**
    1. 변이 묶음(22 + R-11 2 + CONTROL)
    2. CRLF depth-4 node 실제 시간(`PYTHON_CPU_COUNT=4`, BASE·R16·R17)
  - 운영 공지 수신: Workflow 금지, 하위 에이전트는 Agent만 최대 2개. 이 배정에서 Workflow는 0회 썼다.
  - **재개 때:** root가 HEAVY를 승인하면 `tools/run_nodes.py --mutant`로 변이를 하나씩 돌리고, node 시간을 잰다. 그 결과로 report.md를 REVIEW_READY로 바꾼다.
- [x] **갱신 9: root 승인 HEAVY 변이 묶음 완료**(root r27·r28 승인, 시작 L34 RAM 10.7 GB, 커밋 여유 6.8 GB).
  - 결과: CONTROL PASS, KILLED 23, SURVIVED 1(MP8 동치, 설계 때 예상), INVALID 0. `mutants/results-r17.json` `ac905f19…`.
  - `report.md`를 REVIEW_READY로 갱신했다(`39a336b2…`).
  - depth-4 node 시간은 정확 tree `fb55c837…` 원격 CI가 확인한다(root).
  - 비작성자 재확인 r9는 pB가 한다.
  - 남은 차례(이전 계획 기록):
    1. 관련 모듈 CRLF를 실행한다.
    2. C 결과를 반영한다.
    3. LF·CRLF 관련 모듈을 실행한다.
    4. mypy를 돌린다.
    5. HEAVY를 요청한다(변이 묶음, CRLF depth-4 node 실제 시간, `PYTHON_CPU_COUNT=4`).
    6. spec과 report를 쓴다.
- [ ] 게이트: 신규 행, 변이(HEAVY 요청), 정적, 관련 모듈 LF·CRLF, depth-4 node CRLF 실제 시간, spec-exact23-r17.json(base 4d7b297), report.md

## 주의

- 백그라운드 셸로 시험을 돌리지 않는다. 동시 시험 프로세스 2개, 하위 에이전트 2개 이하다. 메모리 기준은 L34다.
- 미추적 보류 4건은 건드리지 않는다. Git 쓰기는 하지 않는다.
