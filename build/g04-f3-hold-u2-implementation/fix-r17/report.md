**REVIEW_READY — G04-F3-HOLD-U2 FIX-R17(갱신: root 승인 HEAVY 변이 묶음 실행 완료). 변이 24개 중 23 KILLED, MP8 1개 SURVIVED(설계 때 예상한 동치), CONTROL PASS. depth-4 node의 실제 시간은 root 배정 r27에 따라 정확 tree `fb55c837…` 원격 CI(진행 중)가 확인한다. 그 밖의 내용은 아래 원래 요약과 같다. 자기 최종 승인 0.**

<!-- 원래 첫 줄(BLOCKED, HEAVY 대기) -->
원래 첫 줄: BLOCKED — HEAVY 2건 승인 대기. ① 변이 묶음은 이 갱신에서 끝났다. ② node 시간은 원격 CI로 대체됐다(root r27).
- **U2P-R-12:** R 연결 재사용, 획득당 1회 확인, identity 확인 경량화로 61 trace 측정 시간이 R16의 약 절반이 됐다(BASE 대비 plain 1.36~1.42배, branch coverage 1.57~1.9배. R16은 2.7~2.96배, 2.8~4.1배).
- **U2P-R-11·13·14**를 반영했다.
- **독립 안전 검토 5건**(S2 1, S3 4)을 처치했다.
- **시험:** 관련 모듈 18개 2,754개가 LF·CRLF 모두 PASS이고, ruff·format·mypy도 PASS다.

- **배정:** root r16. 판정은 `build/g04-f3-hold-u2-scope/decision-r17-recheck-r8.json`(`0cd21d61…`)이다.
- **작성자와 검토자:** 작성자는 rcy-claude-pa(w5:pA, Claude)다. 비작성자 검토는 pB recheck-r9 예정이다. 같은 모델 사이의 검토는 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다.
- **입력:**
  - pB `recheck-r8.md`(`2b84d217…`)
  - CI 로그 `build/ci-evidence/r16-gate-2e38575-core311.log`(`6a83cf40…`)
- **출발점과 BASE:** 출발점은 `fix-r16/candidate`(R16)이고, BASE는 main `4d7b297`(U2 파일과 겹침 0)이다.
- **spec:** `spec-exact23-r17.json`(`0d73e5f1…`, base 4d7b297 full sha). 코드 19개와 문서 4개이고, 문서는 R16 spec과 같은 출처다.
- **D07 하위 에이전트 3개.** 결론은 모두 직접 대조했다. A·B·C의 .md는 하네스가 막아 pA가 전사했다.
  - A: 비용 분해 계측 → `perf/decomp/`
  - B: R-11/13/14 초안 → `drafts/`
  - C: 적대적 안전 검토 → `safety-review/`

## 1. 후보(R16 대비 변경 6개 파일, 모두 LF)

| 파일 | LF sha256 | 변경 |
|---|---|---|
| `src/recoryn/storage/_library_db.py` | `86f04b1c…` | R 연결 idle pool, P-ACQ, P-ID, 안전 처치(`diffs/_library_db.py.diff`, ±118줄) |
| `src/recoryn/storage/library.py` | `3cdee32e…` | R-11: page proof journal 오류 지연(±10줄) |
| `src/recoryn/content/store.py` | `2fa06065…` | R 읽기가 `loan._raw()`(1줄) |
| `src/recoryn/jobs/__init__.py` | `4f31fcda…` | R 읽기가 `loan._raw()`(1줄) |
| `tests/unit/test_library_db_lanes.py` | `ba3c0873…` | RP 28행(새 node `test_library_db_reader_reuse`), R-11 52행(L21 부분 경로), R `_open` 주입 4곳을 `_r17_each_reader`로 |
| `tests/integration/test_management_commit_isolation.py` | `af355fea…` | R-13(I10 Δ), R-14(D08 두 순서), lane_map_audit의 close 단언 위치 |

나머지 13개 코드 파일은 R16과 bytes가 같다.

## 2. U2P-R-12(S2): 읽기당 R 연결 비용

### 2.1 원인 분해(측정, `perf/decomp/report.md`)

- R16 trace의 시간 구성:
  - identity 확인: 1회 0.34 ms(check_path 13 lstat 171 µs, `resolve(strict)` 176 µs, stat 24 µs), trace당 458회, 40.8%
  - R 연결 수명(connect, PRAGMA 5, close): 16.4%
- BASE 대비 초과분의 62%가 identity다. 연결 재사용만으로는 BASE의 약 2배가 남는다.

### 2.2 설계(`safety.md`, `case-space.md`)

- **P-POOL.** 깨끗하게 반환된 R 연결만 owner의 idle 목록(상한 2)에 남긴다.
  - 재사용 대출마다 `_configure` 전체(5문장)를 다시 하고, row_factory·trace를 다시 맞춘다. 반환 때 authorizer·trace를 해제한다.
  - loan 수명, 대출·반환 지점, root 해제·재획득, `_active`, close 대기는 그대로다.
  - **retain 조건:** body·정리 오류 없음, 트랜잭션 없음, OPEN, 상한 미만, 순수 읽기 문장만 실행, raw handle 미노출.
  - close는 idle을 RW slot보다 먼저 닫는다.
- **P-ACQ.** `_SQLAccess.execute`의 R 읽기만 대출 직후 덮음 표식을 세운다. 이어지는 `_check()`가 이를 소비해, try_borrow가 방금 한 확인으로 그 한 문장을 덮는다.
  - M/W loan, 다문장 R loan, 외부 raw 사용은 R16처럼 사용 전마다 확인한다.
  - 모든 네이티브 사용은 인자 없는 `_check()`를 지난다. 기존 시험 hook과 호환된다.
- **P-ID.** `_DatabaseIdentity.check`를 `check_path(정규 경로)`와 stat의 (dev, ino) 비교로 바꿨다. `read()`는 그대로다.
  - check_path가 통과하면 resolve는 같은 경로만 낸다. WindowsPath 비교는 원래 대소문자를 무시한다.
  - 교체 판정은 같은 (dev, ino)다(§2c).
- **불변식 근거(safety.md):** §1(lane/root), §2·2b·2c(DATABASE_REPLACED), §5b(안전 검토 반영)

### 2.3 독립 안전 검토(하위 에이전트 C, 결론에 끌리지 않게 코드와 논증만 주고 반례를 찾게 함)

| ID | 심각도 | 발견 | 처치·행·변이 |
|---|---|---|---|
| SR17-01 | S2 | close 순서 때문에 WAL이 남음(재열기 손실은 없음) | idle 먼저 닫기. RP-E04, MS4 |
| SR17-02 | S3 | raw 노출 loan의 미완 cursor가 snapshot을 고정한 채 retain됨 | `_raw()` 표시. RP-B05·B06, MS1·MS2·MS5a·MS5b |
| SR17-03 | S3 | 반환된 raw handle이 살아 있음 | 위와 같음 |
| SR17-04 | S3 | `_configure` 밖 연결 상태가 남음 | `_note`·`_plain_read`. RP-C01(a)·C05, MS3 |
| SR17-05 | S3 | P-ACQ 경계 변이가 생존 | RP-G03, MX14·MP13 |

- **확인된 불변식:** idle pop·push는 `_condition` 안이고, push가 `_returned`보다 먼저이며, CLOSING이면 거부된다. 4 thread 25회 경쟁에서 연결 누수 0, P-ACQ 위반 0, P-ID 7종이 R16 규칙과 같았다.
- **관찰 OBS-1:** 재사용 설정(수십 µs) 중 교체는 그 한 읽기에서 거부되지 않는다(원래 inode를 읽음). P-ACQ가 인정한 창이며, root 판정이 "대출당 1회 확인"을 선택지로 열어 두었다. 비작성자 검토에서 판단을 바란다.

### 2.4 행(RP 28, pytest node `test_library_db_reader_reuse[G04-HU2-R17-RP-*]`)

- A01~04 재사용과 호출 수, B01~06 보수적 반환, C01~05 설정 동치와 상태 차단, D01~03 외부 변화와 k번째 확인 지속 실패, E01~04 수명, F01 pool 켬/끔 차등(G05 trace 14개), G01~03 P-ACQ, H01 P-ID 차등(5 파일시스템 상태), N01 trace 단계별 호출 구조
- **D03(pB G probe 형식, 따뜻한 pool):** 확인 수 list_plain 4, list_fenced 13, get 11, chunks 13, audit 20. **모든 k에서 거부**됐다.
- **N01**(G05-TRACE-2059, pool / pool 0):

  | 항목 | pool | pool 0 |
  |---|---:|---:|
  | connect | 1 | 165 |
  | identity | 477 | 805 |
  | R open | 0 | 164 |

  R16 같은 trace의 identity는 969다. 단계별 구조식(`_open` 안 identity = 2 × open, pool은 reopen이 아닌 단계의 R open 0)이 실행마다 성립했다.
- **기존 시험 조정(의미 같음):**
  - L21과 3곳: R 연결 주입을 `_open`과 `_reuse_reader` 모두로 옮겼다.
  - lane_map_audit: close 감사가 store close 때 일어나므로 단언을 finally 뒤로 옮겼다. 거부 0과 close 1회 이상은 그대로 단언한다.

### 2.5 시간(측정, `perf/r17/*.json`, depth-4 `indexes[0::40]` 61 trace, 같은 시간대 교차)

| 판 | plain(바퀴 2·3·4·5) | branch coverage(바퀴 1·2·3) |
|---|---|---|
| R16/BASE | 2.96, 2.90, 2.68, 2.79 | 4.11, 3.17, 2.80 |
| r17c(pool+ACQ+ID)/BASE | 1.54, 1.40, —, — | 1.57, —, — |
| **최종/BASE** | —, —, 1.36, 1.42 | —, 1.90, 1.57~1.65 |

- **잡음:** 같은 기계를 다른 세션이 공유했다(CPU 약 46~62%). full 계측은 ±50% 흔들려 비율 근거로 쓰지 않았다.
- **CI 여유(추정, 확인 아님).**
  - 과거 CI core 로그로 BASE node를 약 300~390 s로 추정했다(-q 로그라 node 시간은 위치로 추정).
  - 그러면 최종은 coverage 1.6~1.9배로 약 480~600 s다. 600 s worker 한도에 여유가 크지 않을 수 있다.
  - CI 경로 깊이(13 component)는 로컬과 같다.
- **남은 지렛대(미적용, 범위 판단 필요).**
  - 쓰기 admission의 연속 identity 3회(request, try_acquire, try_borrow; trace당 52회, 약 5%)
  - identity check의 Python 경로 부하(coverage 아래 check_path 반복)
  - 원격 CI 결과에 따라 root가 정하기를 바란다.

## 3. U2P-R-11·13·14(S3)

**R-11.**
- page proof의 journal 오류를 version·history 검사 뒤로 미뤘다.
- 시험은 L21 부분 경로 52행이다. J4×D4−4 = 12상태 × 4조회 + race 4. oracle은 plain 차등, 손 literal, stamp 불변이다.
- 초안 실행: R16 제품에서 FAIL 10행(tmp_uv2 page·list 포함), 초안 제품에서 52/52.
- 변이 M-R11a·M-R11b는 초안 실행에서 KILLED였고, 묶음 재실행은 HEAVY 요청에 넣었다.

**R-13.**
- 시험이 늘린 hold `[requested_end, inject_end]` 가운데 enqueue 뒤에 겹친 부분만 Δ에서 뺀다(leading M = 주입 M1일 때). 1.5 s와 시간 상한은 그대로다.
- 초안 실행: 관측 지연 0~3 s에서 PASS, 제품 M COMMIT +1.5 s에서 FAIL, W COMMIT +1.5 s에서 FAIL(FIFO).

**R-14.**
- 선행 fence의 출처(writer 주기 health COMMIT 직후 try-only root 재획득 실패)를 코드로 추적하고 강제해 재현했다.
- D08 안에서 두 순서를 강제한다. mark-first는 INTERRUPTED/2, fence-first는 RECORDING/1이다.
- `_d08_order_facts`가 순서 발생을 사실로 단언한다. 초안 CRLF 20/20.
- 제품이 거부된 marking을 재시도할지는 root 판단 사항이다.

## 4. 작성자 게이트

| 게이트 | 결과 |
|---|---|
| 경우의 수 먼저 | `case-space.md`(`509bdd73…`). r1은 코드보다 먼저 썼다. 코드 뒤 변경(P-ACQ·P-ID, 안전 처치, N01 구조식)은 문서에 기록했다 |
| 서면 안전 논증 + 독립 확인 | `safety.md`(`72bcf736…`) + `safety-review/`(probe 28, 처치 반영) |
| 관련 모듈 LF·CRLF | 18개 모듈 2,754개, 묶음 A 638 / B 598 / C1 298 / C2 200 / D 383 / E 637. LF·CRLF 모두 FAIL·ERROR 0(`runs/mod*`). 모든 실행의 overlay 해시는 spec과 같다 |
| 정적 | ruff check, format(243 files), mypy(`src/recoryn scripts packaging`, 101 files) PASS(`runs/static1-lf`) |
| 변이 | **실행 완료(HEAVY ①, root 승인).** 정의는 `mutants/r12-mutants.json`(`99538920…`, 22개)과 `drafts/r11/mutants/`(2개)다. 결과 `mutants/results-r17.json`(`ac905f19…`): CONTROL PASS, KILLED 23, SURVIVED 1(MP8, 동치). §4.1 참조 |
| node 실제 시간 | 61 trace 교차 측정을 했다. depth-4 node는 root r27에 따라 정확 tree `fb55c837…` 원격 CI가 실제 실패 환경에서 확인한다(진행 중, 결과는 root가 알림) |
| 시험 시간 상한 | 바꾸지 않았다(600 s, 1.5 s, 15 s 모두 그대로) |

### HEAVY 처리(root r27·승인)

1. **변이 묶음(실행 완료).**
   - 시작 직전 L34: RAM 10.7 GB, 커밋 여유 6.8 GB. 실행 중 이 세션의 다른 시험은 0이었다.
   - 방식: 변이마다 새 사본(4d7b297 + 후보)에서 `test_library_db_reader_reuse`와 `test_library_db_lane[G04-HU2-L21]`을 LF로 1회 실행했다. 실행기는 `tools/run_mutants.py`, 기록은 `runs/mut-<ID>-lf`·`mutants/batch/<ID>.json`이다.
2. **depth-4 node 실제 시간.** root r27에 따라 정확 tree `fb55c837…` 원격 CI가 대신 확인한다. 이 세션은 실행하지 않았다.

### 4.1 변이 결과(`mutants/results-r17.json`)

| 변이 | 판정 | 실패 행 | 기대 행 적중 |
|---|---|---|---|
| CONTROL | PASS | — | — |
| MP1 body 예외도 retain | KILLED | RP-B01, L21(경계 부분 경로: 오류 row_factory 연결이 다음 읽기로 샘) | B01 |
| MP2 재사용 `_configure` 생략 | KILLED | RP-A01·C01·D01·E03·G01, L21(`:2458` future-config 미거부) | C01, D01 |
| MP3 진입 identity 생략 | KILLED | RP-A01·D02·D03·G01·G02, L21(`:5243` R16 호출 수 증가 0) | D02, A01 |
| MP4 trace 재적용 생략 | KILLED | RP-C03 | C03 |
| MP5 close가 idle 미종료 | KILLED | RP-A01·E01·E02·E04 | E01 |
| MP6 CLOSING 중 retain | KILLED | RP-B04 | B04 |
| MP7 상한 없음 | KILLED | RP-A03·N01 | A03 |
| MP8 retain의 트랜잭션 확인 생략 | **SURVIVED** | — | 동치(release가 먼저 rollback하고, 잔여는 정리 오류로 걸러 retain 전에 닫힘). case-space §4가 설계 때 예상 |
| MP9 row_factory 재적용 생략 | KILLED | RP-C02 | C02 |
| MP10 재사용 실패 때 미종료 | KILLED | RP-D01·E03 | D01, E03 |
| MP11 authorizer 해제 생략 | KILLED | RP-C04 | C04 |
| MP12 상한 0(pool 미사용) | KILLED | RP 17행(A01~04, B03, B06, C01~04, D02, D03, E01~04, G01) | A01 |
| MP13 모든 새 loan에 덮음 | KILLED | RP-A01·G02·G03 | G02, G03 |
| MP15 identity check의 check_path 생략 | KILLED | RP-H01 | H01 |
| MP16 R 읽기 view 덮음 제거 | KILLED | RP-G01·G02 | G01, G02 |
| MX14 loan 묶음 view도 덮음 | KILLED | RP-G03 | G03 |
| MS1 reusable 무시 | KILLED | RP-B05·B06·C01·C05 | 전부 |
| MS2 `_raw` 표시 생략 | KILLED | RP-B05·B06 | 전부 |
| MS3 `_note` 무력화 | KILLED | RP-C01·C05 | 전부 |
| MS4 close 순서 되돌림 | KILLED | RP-E04 | E04 |
| MS5a ContentStore `_check` | KILLED | RP-B06 | B06 |
| MS5b JobStore `_check` | KILLED | RP-B06 | B06 |
| M-R11a | KILLED | L21 `R17-R11` 4행(gone 계열) | 초안과 같음 |
| M-R11b | KILLED | L21 `R17-R11` 2행(race_tmp) | 초안과 같음 |

모든 KILLED는 단언 실패로 잡혔다. 수집 오류, import 오류, timeout(INVALID)은 0이다. 각 변이는 정확히 1회 일치하는 구간 치환이다(`run_nodes.py` 단언).

## 5. 범위 밖·미검증

- Python 3.11 실제 실행은 하지 않았다(`set_authorizer(None)`은 문서상 3.11부터 지원). 원격 CI, 전체 suite, coverage 예산, wheel도 root 소관이다.
- 실제 OS 파일 교체는 Windows가 열린 DB에 대해 막는다. 기대 identity 바꿔치기와 독립 파일(H01)로 대신했다.
- R-13 FIFO 여유(F_required 5)와 R-14 sealer 충돌 강제는 초안 B의 잔여다(`drafts/report.md`).
- 문서 4개(spec 포함)는 R17 동작과 어긋나는 서술이 없다. boundary 문서의 "R은 별도 readonly snapshot lane"은 그대로 맞다.

## 6. 운영

- **쓰기:** `fix-r17/` 밖에는 쓰지 않았다. 공유 src/tests/docs, 배정표, Git, Claude 메모리는 바꾸지 않았다. `git status`는 미추적 보류 4건 그대로다.
- **동시 실행:** 시험 프로세스는 최대 2개, 하위 에이전트는 최대 2개였다. 메모리 기준 미달 때(커밋 여유 1.5~2.5 GB) 실행을 보류했다.
- **중단 기록:**
  - `runs/rp1-lf`: nodes 파일 없음으로 빈 실행이었고 삭제했다.
  - `runs/modC-lf`: 작성자가 실행기 한도를 280 s로 잘못 잡아 중단됐다. 고아 0이고 NOTE를 남겼으며, C1·C2로 다시 실행했다.
  - `runs/gate1-lf`: 30 FAIL. 원인은 §2.2 hook 우회이고 수정했다.
  - `runs/gate2-lf`: 2 FAIL. 수정했다.
- **보존:** 사본 tree와 TEMP(`recoryn-pa-r17`, `rcy-pa-r17-*`)는 실행마다 지웠다. 증거(summary, log, junit, 관측 JSON)는 남겼다.
- **산출 hash:** spec `0d73e5f1…`, 변이 `99538920…`, perf 보고 `e3a736bd…`, 안전 검토 findings `988c64a2…`, 초안 보고 `68e07e99…`, 도구 `run_nodes.py` `fead2a09…` / `make_tree.py` `7eeb58d3…` / `make_spec.py` `ea7a7d40…` / `make_r12_mutants.py` `f589923c…`
