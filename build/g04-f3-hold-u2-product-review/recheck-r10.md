**HOLD(U2P-R-12 원격 CI 대기) — OPEN: S0 0 / S1 0 / S2 1 / S3 1.**
- **CLOSED:** U2P-R-15·16·17
- **MP8 생존:** 설계 동치로 수용한다.
- **새 발견 U2P-R-18(S3):** `safety.md:61`의 줄 번호가 다른 판 기준이다. 문서 1줄 정정으로 끝난다.
- **U2P-R-12(S2):** 정확 tree fb55c83 core 3.11 원격 CI 결과를 root가 알려 주면 판정한다.

G04-F3-HOLD-U2-PRODUCT-RECHECK-R10 비작성자 재확인이다(root 배정 r38 (2)).
- **역할:** 검토자는 rcy-claude-pb(w5:pB)이고, FIX-R17·R18 작성자 rcy-claude-pa(w5:pA)가 아니다. D06 예외(같은 모델)이며 자기 최종 승인은 0이다.
- **하위 에이전트·Workflow:** 0개다.

## 고정 입력

| 입력 | sha256 |
|---|---|
| FIX-R17 갱신 보고 `fix-r17/report.md` | `39a336b2…`(변이 24개 중 23 KILLED, MP8 SURVIVED) |
| FIX-R17 변이 결과 `fix-r17/mutants/results-r17.json` | `ac905f19…`. 집계를 다시 셌다: KILLED 23, SURVIVED 1(MP8), CONTROL-PASS 1 |
| FIX-R18 보고 `fix-r18/report.md` | `caf4626f…` |
| FIX-R18 spec `spec-exact23-r18.json` | `6d958ba3…`(base ddbb909, 23 파일) |
| FIX-R18 문서 | `safety.md` `f998b63f…`, `case-space.md` `b45d9fcc…` |
| FIX-R18 변이 결과 `mutants/results-r18.json` | `17425e9d…` |
| 직전 재확인 `recheck-r9.md` | `d7f03b69…` |

R17 → R18 제품 차이: `_library_db.py`의 `_PLAIN_READ_HEADS`에서 `"EXPLAIN"` 1개를 빼고 주석 2줄을 더한 것뿐이다(원문 diff 확인). 그 밖의 제품 파일은 byte가 같다.

## 판정 요약

| ID | 심각도 | 상태 | 근거 요지 |
|---|---|---|---|
| U2P-R-12 | S2 | **OPEN(CI 대기)** | 안전성은 r9에서 수용했다. 종결 조건은 원격 CI다(§4) |
| U2P-R-15 | S3 | **CLOSED** | 코드·행·독립 e2e·변이 모두 확인했다(§1) |
| U2P-R-16 | S3 | **CLOSED** | 단계별 양성 단언, probe 분리, 독립 변이 2개 KILLED(§2) |
| U2P-R-17 | S3 | **CLOSED** | 서술을 정정했고 도달 불가 근거를 적었다. 그 근거 중 Windows 공유 모드를 이번에 실측했다(§3) |
| MP8 | — | **동치 수용** | `_retain_reader` 호출처가 1곳이고, 그 앞에서 같은 조건이 이미 보장된다(§5) |
| **U2P-R-18** | S3 | OPEN | `safety.md:61`이 "R17 후보 `_library_db.py:862`, `:873`"이라 쓰지만, R17에서 두 확인은 860·871행이다. 862·873은 R18 번호다(§3) |

## 1. U2P-R-15: EXPLAIN 연결 상태의 pool 잔존

**코드.** R18 `_library_db.py:95-105`의 `_PLAIN_READ_HEADS`는 SELECT·WITH·VALUES·BEGIN·COMMIT·END·ROLLBACK이고 EXPLAIN이 없다. `EXPLAIN` 머리(대소문자 무관)와 앞 주석이 붙은 문장은 모두 `_plain_read`가 False를 낸다. 그래서 `_note`가 `reusable=False`를 세우고, loan은 R16처럼 닫힌다.

**우회 경로 점검(원문).**
- R loan 위의 실행 경로는 세 가지이고, 모두 실행 전에 `_note(sql)`를 부른다.
  - `_ConnectionLoan.execute`·`executemany`(:633·:639)
  - `_SQLAccess.execute`(:1207·:1211)
- `_SQLAccess.executemany`는 `self.loan`이 없으면 `WRITE_LANE_REQUIRES_PERMIT`로 거부한다. 읽기 구간의 view는 `loan=None`이다(`library.py` `_sql_section`: write가 아니면 loan을 만들지 않음).
- 모듈 밖 `_check()` 4곳은 모두 L·M·W lane이다.
  - `store.py:407`, `jobs/__init__.py:283`: L
  - `library.py:986`: write view
  - `library.py:6404`: `_native` M/L
- R raw는 `_raw()` 두 곳(store·jobs)뿐이다. R이 `_note`를 거치지 않는 경로는 0이다.
- compat `_LooseSQLAccess`(`library.py:6375`)는 여전히 EXPLAIN을 R로 보낸다. 다만 그 loan이 닫히므로 상태가 남지 않는다. 아래 e2e로 확인했다.

**독립 e2e**(`probes/test_review_r10.py`, 제품 compat 경로 `Library._db` 그대로, 손 oracle은 SQLite 기본값). 순서는 다음과 같다.
1. pool을 데운다.
2. EXPLAIN 문장을 1회 실행한다.
3. `SELECT 'a' LIKE 'A'`와 `PRAGMA reverse_unordered_selects`를 3회씩 읽는다(상한 2인 pool을 모두 지나감).

| 문장 | R17 overlay | R18 LF / CRLF |
|---|---|---|
| `EXPLAIN PRAGMA case_sensitive_like=1` | **FAIL**: 이후 LIKE `[0, 0, 0]` | PASS: `[1, 1, 1]` |
| `EXPLAIN PRAGMA reverse_unordered_selects=1` | **FAIL**: 이후 reverse `[1, 1, 1]` | PASS: `[0, 0, 0]` |
| `EXPLAIN QUERY PLAN SELECT …` | PASS(상태 변경 없음) | PASS |

- 즉 r9에서 표준 sqlite3로만 보인 결함이 R17 제품 경로에서 그대로 재현된다. R18에서는 사라진다.
- 작성자 행 RP-C05는 EXPLAIN loan 1개, view 2개, 양성 대조 SELECT, 분류 손 표 15행을 둔다. LF·CRLF PASS다(`rows-r18-*`).

**변이 M-c(EXPLAIN 복귀)** = 작성자 MR15. **KILLED**: RP-C05 7062행과 내 e2e 2행.

## 2. U2P-R-16: lane-audit close 단언

**시험**(R18 `test_management_commit_isolation.py`, diff 원문).
- **운영 단계:**
  - `content.list_revisions` 전후 close 증가를 `operational_closes > 0`과 `rejections == []`로 단언한다(store read transaction의 `_raw()` R).
  - `library.get_session` 뒤 idle reader가 1개 이상인지 단언한다.
- **close 단계:**
  - probe close 증가 == 1(시험 자신의 몫을 분리)
  - store close 동안 증가 ≥ idle 수
  - 기록한 idle 연결이 모두 닫혔는지(`execute`가 `ProgrammingError`)
- r9에서 지적한 "시험 자신의 probe close만으로 참"이 구조적으로 막혔다.

**독립 변이**(내 정의, 작성자 MR16a·b와 같은 지점, LF 1회).
- **M-a**(`_raw()`가 `reusable=False`를 세우지 않음): **KILLED**. lane-audit 2066행 `assert (0 > 0)`
- **M-b**(`_close_native`가 idle을 닫지 않고 목록만 비움): **KILLED**
  - RP-E04 7133행: WAL 파일이 남음
  - lane-audit 2098행: `5 >= 1 and False`. 계수 조건은 통과하고 닫힘 직접 확인이 잡는다. 작성자 보고와 같다.

| 실행 | 결과 |
|---|---|
| rows-r18-lf / crlf(RP-C05·RP-E04·lane-audit + e2e 3) | 6/6 / 6/6 PASS |

## 3. U2P-R-17: 안전 논증 서술

**정정 내용**(`safety.md` R17 → R18 diff 원문).
- handle을 "connect 직전(2)과 직후(3)에 경로가 기대 (dev, ino)였던 handle"로 바로잡았다.
- ABA 반례와 R16 대비 노출 증가(1회 읽기 → handle 수명)를 적었다.
- 도달 불가 근거를 적었다: 세 owner의 legacy와 Windows 공유 모드.
- 선택 강화를 적용하지 않은 이유와 root 결정 사항을 밝혔다.
- r9 제안과 맞는다. 세 owner의 legacy 인용(`library.py:402-404`, `store.py:328-334`, `jobs/__init__.py:174-182`)은 R18 원문과 맞는다.

**Windows 공유 모드 실측**(`rename_probe.py`, 표준 sqlite3 3.45.3만 사용, 제품 import 0, 결과 `rename-probe.json`). WAL 쓰기 연결과 `mode=ro` 읽기 연결이 열린 동안의 결과는 다음과 같다.

| 시도 | 결과 |
|---|---|
| DB rename | 거부(PermissionError, winerror 32) |
| 다른 파일로 replace | 거부(winerror 5) |
| 상위 폴더 rename | 거부(winerror 5) |
| unlink | 거부(winerror 32) |
| 연결을 닫은 뒤 rename | 허용 |

- 이로써 `safety.md`가 "정적 지식이고 실측이 아니다"라고 둔 전제가 이 장비에서 실측으로 뒷받침된다.
- 작성자가 다음 판에서 이 실측을 인용할 수 있다. 다른 Windows 판·파일 시스템·네트워크 드라이브는 확인하지 않았다.

**U2P-R-18(S3, 새 발견).**
- `safety.md:61`은 "`_open`의 두 확인(R17 후보 `_library_db.py:862`, `:873`)"이라고 쓴다.
- R17 후보에서 두 `identity.check()`는 860·871행이고(`grep -n`), 862·873은 R18 번호다.
- 같은 문서 머리말(3~8행)은 "줄 번호는 R17 후보 기준"이라 선언하므로 서로 어긋난다. 작성자 보고 §2의 `:862`·`:873`도 기준 판을 밝히지 않았다.
- **제안:** "R17 `:860`·`:871`(R18 `:862`·`:873`)"으로 고친다.

## 4. U2P-R-12(S2): 남은 조건

- R18은 재사용 경로에서 EXPLAIN 분류만 바꾼다(제품 호출처 0).
- **회귀 확인:** r9 probe 7행(warm pool의 모든 k번째 identity 실패 거부, 외부 commit 신선도, 스레드 이동)을 R18 위에서 다시 돌렸고 LF 7/7 PASS다.
- **종결 조건(r9와 같음):**
  - 정확 tree fb55c83 원격 CI의 core 3.11 결과(G05-TRACE depth-4 node의 600 s 안 완료, 전체 suite 통과)
  - 변이 묶음 결과: 이번에 결과 파일로 확인했다(23/24, MP8 동치)
- CI는 R17 정확 tree다. R18 정확 tree로 다시 CI를 돌릴지는 root가 정한다. 차이는 분류 1줄과 시험 2파일이라 성능 영향은 없다고 본다(추론).

## 5. MP8: retain의 트랜잭션 확인 생략

**변이:** `_retain_reader`(R18 `:917-927`)의 첫 두 줄 `if connection.in_transaction: return False`를 지운다.

**동치 논증(원문 확인).**
1. `_retain_reader` 호출처는 `_ConnectionLoan.release`(:752) 1곳뿐이다(`grep`).
2. release는 그 전에 다음을 차례로 한다(:739-745).
   - `if connection.in_transaction: connection.rollback()`
   - `native_debt = connection.in_transaction`
   - 남아 있으면 `_LaneError("TRANSACTION_CLEANUP_PENDING")`. 이 예외는 `errors`로 들어간다.
3. `_retain_reader`는 `not errors and primary is None and self.reusable`일 때만 불린다(:750). 그 사이에 실행되는 SQL이 없다.
4. loan은 그 시점까지 `slot.mutex`를 쥐고 있다(:764에서 놓기 전). R 연결은 loan 전용이라 다른 스레드가 같은 handle을 쓰지 않는다.

그러므로 호출 시점에 `connection.in_transaction`은 항상 False이고, 변이는 관측 가능한 차이를 만들 수 없다.

- **조건:** 이 동치는 "호출처 1곳"이라는 현재 구조에 의존한다. 확인을 지우지 말고 방어 코드로 두는 것이 맞다(작성자도 동치로 분류만 했다).
- **선택:** 변이 점수를 24/24로 만들려면 `_retain_reader`를 직접 부르는 단위 행(트랜잭션 중인 R 연결 → False)을 하나 둘 수 있다. 필수는 아니다.
- **관찰:** case-space r17 §4 표(79행)는 MP8의 목표 행을 "B03(rollback 실패 주입)"으로 적었다. 그런데 rollback이 실패하면 errors가 생겨 retain에 닿지 않으므로 B03은 MP8을 잡을 수 없다. 같은 문서 89행의 "동치 예상"이 맞다. 표의 목표 열은 설계 초안이 남은 것이다.

## 6. 실행 기록

**실행 방식.** 사본마다 선택한 node를 1회 실행했고, 자동 retry는 0이다.
- BASE는 `git archive ddbb909`다. blob 단위로 `git ls-tree`와 대조했고, 23개 경로의 기존 blob이 4d7b297과 같은지도 확인했다.
- 그 위에 R18(또는 비교용 R17) 정확 23 LF overlay를 얹었다. CRLF는 `.py`만 바꿨다.
- 부모는 제품을 import하지 않고 물리 interpreter를 자식으로 띄웠다. 정확 선택, 선언 파일 raw 전후 불변, `-I -B`, offscreen, `-W error::ResourceWarning`, 소켓 audit 차단을 썼다.
- TEMP는 `C:\Users\gangd\AppData\Local\Temp\recoryn-pb-r10\`다.
- 메모리 gate는 RAM 8·커밋 3이다(시작 때 RAM 11.6 GB, 커밋 8.1 GB). 동시 시험 프로세스는 1개다.
- **변이 실행의 HEAVY 분류:** 3개 × 6 node, 각 8 s 안이었다. 작성자 R18 변이와 같은 가벼운 규모로 보고 HEAVY 요청 없이 돌렸다. root가 이 분류를 받아들이지 않으면 참고로만 써 달라.

| 실행 | 결과 | wall(s) |
|---|---|---:|
| e2e-r18-lf / crlf | 3/3 / 3/3 PASS | 5.2 / 4.8 |
| e2e-r17-lf(비교) | 2 FAIL(67행, 예상) / 1 PASS | 4.6 |
| rows-r18-lf / crlf | 6/6 / 6/6 PASS | 7.6 / 7.4 |
| mut-M-a / M-b / M-c | 1 / 2 / 3 FAIL(모두 목표 단언) | 7.7 / 7.9 / 8.2 |
| r9probes-r18-lf | 7/7 PASS | 11.0 |

- **도구 hash:** `prepare.py` `e18bb748…`, `runner.py` `170edaf7…`, `probes/test_review_r10.py` `0f44741f…`, `rename_probe.py` `dca66b8b…`(결과 `rename-probe.json` `84f181ab…`)
- **보존:** 관측은 `recheck-r10-evidence/retained/`, 실행별 `phases.jsonl`·`results.xml`·`audit.json`이다. 사본 tree와 TEMP는 지웠다.

## 7. 미실행·한계

- 전체 suite, coverage, wheel, depth-4 node, 24 변이 묶음 재실행은 하지 않았다(HEAVY, root·작성자 소관). 변이 묶음은 결과 파일 집계만 다시 셌다.
- 3.11 실행, 원격 CI, 실장비는 다루지 않았다. Windows 공유 모드는 이 장비의 로컬 NTFS 1건만 실측했다.
- 쓰기 범위는 이 문서, `recheck-r10-evidence/`, C: TEMP다. 그 전에 쓴 (1)의 산출 `build/gs-p01a/publish/docs-review-pb-r2.md`도 있다. Git, 공유 src/tests/docs, 작성자 산출, 배정표, 자동 메모리에는 쓰지 않았다.
