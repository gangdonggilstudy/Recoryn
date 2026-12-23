**CHANGES_REQUESTED — OPEN: S0 0 / S1 0 / S2 1 / S3 3.**
- U2P-R-11·13·14는 CLOSED(재확인)다.
- U2P-R-12(S2)는 설계와 안전성을 수용하되, 종결은 원격 CI의 G05-TRACE-depth-4 통과와 작성자 HEAVY(변이 묶음) 결과를 본 뒤 판정한다.
- 새 발견은 S3 3건이다: U2P-R-15 EXPLAIN 연결 상태의 pool 잔존, U2P-R-16 lane-audit close 단언 공허화, U2P-R-17 안전 논증의 handle 결속 서술.

G04-F3-HOLD-U2-PRODUCT-RECHECK-R9 비작성자 재확인이다(root 배정 r27).
- **역할과 한계:** 검토자는 rcy-claude-pb(w5:pB)이고, FIX-R17 작성자 rcy-claude-pa(w5:pA)와 그 하위 에이전트가 아니다. 둘 다 Claude이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다. 자기 결과를 최종 승인하지 않는다.
- **하위 에이전트:** D07에 따라 1개를 썼다(정적 적대 안전 검토, `recheck-r9-evidence/safety-pb.md`). 그 결론은 내가 원문과 실행으로 확인한 것만 넣었다. Workflow 도구는 쓰지 않았다.

## 고정 입력

- **FIX-R17:** `fix-r17/report.md` `da77bea3…`. 첫 줄은 BLOCKED이고, 사유는 HEAVY 2건 대기(① 변이 묶음 24개, ② CRLF 사본 depth-4 node 실제 시간)다.
- **작성자 문서:** `safety.md` `72bcf736…`, `case-space.md` `509bdd73…`, spec `spec-exact23-r17.json` `0d73e5f1…`(base 4d7b297)
- **root 판정:** `decision-r17-recheck-r8.json` `0cd21d61…`
- **직전 재확인:** `recheck-r8.md` `2b84d217…`
- **diff:** 6개를 R16 후보 대비로 대조했다.
- **전체 hash:** `recheck-r9-evidence/inputs.json`. spec의 23개 출처 bytes는 모두 LF hash와 일치했다(`prepare.py`가 실행마다 대조).

## 판정 요약

| ID | 심각도 | 상태 | 요지 |
|---|---|---|---|
| U2P-R-12 | S2 | **OPEN(검증 대기)** | 요지는 아래 표와 같다 |
| U2P-R-11 | S3 | **CLOSED** | page proof의 journal 오류를 version·history 뒤로 미뤘다(`library.py` diff). r8 E probe의 결합 상태 `tmp_uv2` page·list가 LF·CRLF 모두 일치한다 |
| U2P-R-13 | S3 | **CLOSED** | Δ에서 시험이 늘린 hold 중 enqueue 뒤 부분만 뺀다. 관측 지연 2.0 s에서도 PASS다(R16은 FAIL). 1.5 s 상한은 그대로다 |
| U2P-R-14 | S3 | **CLOSED** | D08이 두 순서(mark-first INTERRUPTED/2, fence-first RECORDING/1)를 각각 강제하고 손 기대를 둔다. CRLF 5회 반복에서 순서 기록이 같았다 |
| **U2P-R-15** | S3 | OPEN | `_plain_read`가 `EXPLAIN`을 순수 읽기로 분류한다. `EXPLAIN PRAGMA x=v`가 바꾼 연결 상태가 idle reader에 남아 이후 읽기의 의미를 바꿀 수 있다(실측). 제품 호출처는 0이라 잠재 결함이다 |
| **U2P-R-16** | S3 | OPEN | lane-audit의 `connection.close > 0` 단언이 finally 뒤로 옮겨져, 시험 자신의 probe close만으로 항상 참이 된다. 운영 중 제품 R close의 양성 대조가 사라졌다 |
| **U2P-R-17** | S3 | OPEN | `safety.md` §2의 "처음 열 때 확인한 inode의 handle" 서술이 부정확하다(`_open`의 사후 확인은 경로를 본다). ABA 교체의 노출이 1회 읽기에서 handle 수명으로 늘어난다. 제품 형태에서는 도달할 수 없다 |

U2P-R-12 요지:
- 연결 재사용(P-POOL), 획득당 1회 확인(P-ACQ), identity 경량화(P-ID)의 안전성을 수용한다.
  - DATABASE_REPLACED 탐지 약화 없음(warm pool 모든 k 거부)
  - lane/root 불변식 유지
  - 시험 시간 상한 불변
- 성능 목표(CI 600 s 안 완료)는 원격 CI와 작성자 HEAVY ②로 확인할 일이다.

U2P-R-01~10과 PERF-01은 이전 재확인의 CLOSED 상태를 유지한다. 이번 범위에서 다시 열 근거를 찾지 못했다.

## 1. U2P-R-12: 연결 재사용·획득당 확인·identity 경량화

### 1.1 코드와 서면 논증 대조(`_library_db.py` R17, diff `0b9cb99f…`)

| 항목 | 확인 |
|---|---|
| P-POOL retain 조건 | R loan release에서 다음을 모두 만족할 때만 `_retain_reader`를 부른다: 정리 오류 0, body 예외 0, `reusable`(모든 문장이 `_plain_read`, `_raw()` 미노출). `_retain_reader`는 `in_transaction` False, authorizer·trace 해제, `_condition` 안의 OPEN, 상한 2 미만을 요구한다. pop·push는 모두 `_condition` 안이다 |
| 재사용 설정 | `_reuse_reader`가 `_configure(readonly=True)` 전체(foreign_keys, busy_timeout, query_only, WAL 검증, user_version 검증)와 row_factory·trace를 다시 적용한다. 연결은 처음부터 `mode=ro` URI이고 `check_same_thread=False`다 |
| close 순서 | `_close_native`가 idle reader를 RW slot보다 먼저 닫는다(SR17-01). 실패하면 `failed_readers`로 넘겨 다음 close가 재시도한다 |
| P-ACQ | `_SQLAccess.execute`의 R 읽기만 `acquired_checked=True`를 세우고, 바로 다음 `_check()`가 소비한다. 다른 경로는 사용 전마다 확인한다. 하위 검토에서 누수 경로는 0이었다(CONFIRMED-SAFE) |
| P-ID | `check_path(정규 경로)` + `stat` (dev, ino) 비교다. `check_path`가 링크·reparse·hard link·특수 파일을 거부하므로 resolve 생략은 R16과 판정이 같다. 대소문자·8.3·끝 점·`\\?\`·네트워크·hard link 모두 같다(하위 검토 CONFIRMED-SAFE) |
| 시험 시간 상한 | 시험 diff 두 개에서 기존 상한(600 s, 1.5 s, 15 s, `wait(5)`, `join(10)`)을 바꾼 줄은 0이다. 새 대기는 순서 강제용 Event·barrier뿐이다 |

### 1.2 실행(비작성자, R17 정확 23 overlay + BASE 4d7b297 blob 472, 새 사본)

| 실행 | 결과 |
|---|---|
| r9 GW(warm pool G probe) LF·CRLF | 5 연산 모두 **어느 k번째 identity 확인을 실패시켜도 성공 0**이다. 확인 수는 list_plain 4, list_fenced 13, get 11, chunks 13, audit 20(R16은 16·15·13·15·22)이고, 작성자 RP-D03과 독립적으로 같다. 생성자 감사가 이미 pool을 데우므로 r8 G probe도 R17에서 같은 수였다 |
| r9 FR(외부 commit 신선도) | idle reader 재사용 뒤 get_session·sessions_page가 외부 commit PAUSED/2를 본다 |
| r9 TH(스레드 이동) | thread 3개와 main이 차례로 같은 idle reader를 재사용한다. 값은 모두 RECORDING/1이고 idle은 1~2다 |
| r7 probe 18 LF·CRLF | 18/18. D 7상태, C, r7b 5, capture 3, race 2 |
| r8 probe 57 LF·CRLF | 57/57. E 48(단일 7상태 + 결합 5상태 × 4조회), F 4, G 5 |
| 원 GS02 harness × 3(CRLF) | 24/24. `error=None`, `_fail` 0 |

**판단.**
- DATABASE_REPLACED 탐지는 약해지지 않았다. warm pool의 모든 k가 거부되고, 확인이 줄어든 만큼(R16 대비 2~12회) 남은 각 확인이 실제로 결과를 막는다.
- 작성자 OBS-1(재사용 설정 수십 µs 동안의 교체 창)은 R16의 "확인과 문장 사이" 창과 같은 종류다. 열린 handle은 기대 identity의 inode를 읽으므로 수용한다.
- 성능은 측정하지 않았다(HEAVY). 작성자 61 trace 비율(plain 1.36~1.42배, coverage 1.57~1.9배)은 원문 인용이고, CI 600 s 안 완료는 root의 원격 CI가 확인한다.
- 작성자 변이 묶음(HEAVY ①)이 아직 없어서 RP 행의 검출력은 확인하지 못했다. 이것도 종결 조건에 넣는다.

## 2. 새 발견

### U2P-R-15 · S3 OPEN — `EXPLAIN PRAGMA`가 바꾼 연결 상태가 pool에 남음

- **위치:** `_library_db.py:95-103`의 `_PLAIN_READ_HEADS`에 `EXPLAIN`이 있다. `library.py:6375`의 `_LooseSQLAccess`도 `EXPLAIN`을 readonly로 보고 R lane으로 보낸다.
- **실측**(`recheck-r9-evidence/pb01_explain_pragma.py`, 표준 sqlite3 3.45.3만 사용, 제품 import 0, 결과 `pb01-explain-pragma.json`): `mode=ro` + `query_only=ON` 연결에서도 상태가 바뀐다.
  - `EXPLAIN PRAGMA case_sensitive_like=1` 뒤 `'a' LIKE 'A'`가 1 → 0
  - `EXPLAIN PRAGMA reverse_unordered_selects=1` 뒤 그 값이 0 → 1
  - `in_transaction`은 False다.
- **결과:** `_plain_read`가 이 문장을 순수 읽기로 보므로 `_retain_reader`가 이 연결을 idle에 남긴다. `_reuse_reader`는 foreign_keys·busy_timeout·query_only만 다시 쓰므로, 이후 R 읽기의 LIKE 의미나 ORDER BY 없는 결과 순서가 바뀔 수 있다.
- **R16 대비:** 같은 문장이 1회용 R 연결에만 영향을 주고 닫혔다. 그래서 이것은 R17이 들여온 잠재 결함이다. SR17-04 처치("구조적 차단")를 이 입력이 우회한다.
- **제품 영향:** 제품 코드에 `EXPLAIN` 호출처는 0이다(grep). compat 경로로 들어오는 시험이나 향후 코드에서만 생긴다.
- **제안:**
  - `EXPLAIN`을 plain 목록에서 빼거나, 위치와 관계없이 `PRAGMA`가 들어 있으면 `=`/`(` 규칙을 적용한다.
  - RP-C05에 `EXPLAIN PRAGMA …=…` 입력 행을 더한다.

### U2P-R-16 · S3 OPEN — lane-audit의 close 단언이 공허해짐

- **위치:** `test_management_commit_isolation.py`(R17) 2080행 `assert rejections == [] and counts["connection.close"] > 0`. 이 단언이 finally 뒤로 옮겨졌다(diff 336·347행).
- **R16에서의 의미:** 같은 단언이 운영 단계(try 안)에 있었다. 제품 R 연결의 close가 ROOT·G·W·gate 밖에서 실제로 일어났다는 양성 대조였다.
- **R17에서의 의미:** finally 안에서 시험 자신이 연 probe 연결(2036행 `sqlite3.connect(...)`)이 감사가 켜진(armed) 채 닫힌다(2074행). 그래서 계수는 제품 close가 하나도 없어도 1 이상이다.
- 기능 단언이 사라진 것은 아니다. 하지만 감사 시험이 고정하던 양성 관측이 빠졌다.
- **제안:**
  - probe를 감사 밖에서 열고 닫거나, probe close 전 계수를 snapshot한다.
  - 운영 중 `_raw()` R close(store read transaction)와 close 단계의 idle R close를 각각 양성으로 단언한다.

### U2P-R-17 · S3 OPEN — 안전 논증의 handle 결속 서술과 ABA 노출

- **서술의 부정확함.** `safety.md` §2는 "재사용 연결은 처음 열 때 (2)·(3)으로 확인한 inode의 handle을 그대로 쓴다"고 쓴다. 그러나 `_open`의 사후 확인(`_library_db.py:871`)은 handle이 아니라 경로의 (dev, ino)를 본다.
- **반례 순서:** connect 시점에 경로가 B로 바뀌었다가 사후 확인 전에 A로 돌아오면(ABA), B에 결속된 handle이 확인을 통과한다. R16은 그 handle을 1회 쓰고 닫았지만, R17은 pool에 남겨 수명 동안 재사용한다.
- **도달 가능성(하위 검토, 코드 확인):** 제품 형태에서는 도달할 수 없다.
  - 세 owner(Library `library.py:400-404`, ContentStore `store.py:327-334`, JobStore `jobs:174-182`)가 모두 legacy 연결을 열어 두고, 그 연결은 `_close_native`에서만 닫힌다.
  - SQLite Windows VFS는 `FILE_SHARE_DELETE` 없이 열기 때문에, owner가 OPEN인 동안 DB나 상위 디렉터리를 rename·교체할 수 없다. [정적 지식, 실측 아님]
  - 남는 경로는 위협 모형 밖이다(같은 사용자의 DOS device 재정의, legacy 없는 시험 owner).
- **제안:**
  - 논증 문장을 "경로가 처음 열 때와 사후 확인 때 같은 (dev, ino)였던 handle"로 바로잡고, 위 도달 불가 근거를 적는다.
  - 선택: legacy 연결이 있는 owner에서만 retain하는 1줄 강화.

## 3. U2P-R-11·13·14 종결 근거

- **U2P-R-11**
  - 제품: page proof에서 journal 이름·존재 확인의 `OSError`·`ValueError`를 `journal_error`로 미루고, version 검사(`Unsupported library schema`)와 `history_error` 뒤에 던진다. 비page는 R16과 같다(즉시 거부). r8에서 제안한 방식과 같다.
  - 실행: r8 E probe 48행 LF·CRLF 일치. `tmp_uv2-sessions_page`와 `tmp_uv2-list_sessions`는 R16·R15에서 FAIL이었고 이제 PASS다.
- **U2P-R-13**
  - 시험: `requested_end`를 기록한다. `extension = inject_end − max(requested_end, enqueue)`(주입 M1이 leading M일 때)만 Δ에서 빼고, `assert 0 ≤ extension ≤ delta_raw`를 둔다. residual은 원래 Δ로 계산한다. 1.5 s 판정은 그대로다.
  - 실행(r8 진단 plugin `i10_delay.py` 재사용, R17 시험):

    |관측 지연|hold|Δ raw → 연장분 → 판정 Δ|결과|
    |---|---:|---|---|
    |0 s|1.000|0.304 → 0 → 0.304|PASS|
    |0.6 s|1.317|0.658 → 0.317 → 0.341|PASS|
    |2.0 s|2.745|2.026 → 1.745 → 0.281|PASS(R16은 `PERFORMANCE_DELTA_EXCEEDS_1_5` FAIL)|

  - 빠지는 것은 시험이 만든 hold뿐이다. 요청 hold, M1 자체 commit·반환, handoff는 Δ에 남는다. 작성자 초안 실행에서 제품 M COMMIT +1.5 s는 FAIL이었다(원문 인용, 재실행 안 함).
- **U2P-R-14**
  - 시험: `_d08_order`가 두 순서를 강제하고, `_d08_order_facts`가 순서 발생을 사실로 단언한다. root 판정의 "두 명시 행 또는 강제 순서, 손 기대"를 충족한다.
    - mark-first: writer 주기 health를 sealer 표시 뒤로 늦춤
    - fence-first: writer health COMMIT 직후 root를 시험이 잡음
  - 실행: r8 D08 계측 harness(`test_management_deadline(8)` 호출)를 CRLF로 5회 돌렸고 5/5 PASS다. 회차마다 fence 12회이고 sealer 표시 순서가 같았다(fence-first에서 마지막 sealer 표시가 `SESSION_OPERATION_IN_PROGRESS`로 거부).
  - 관찰: 제품이 거부된 marking을 재시도할지는 root 판단 사항으로 남는다(작성자 보고 §3, 하위 검토 PB-OBS-4). fence-first 순서는 global subtraces를 생략하지만, mark-first 순서가 그것을 계속 수행한다.

## 4. 관찰(발견으로 세지 않음)

- **PB-OBS-1:** R loan에서 `_check()`로 raw handle을 얻는 통로가 남아 있다. 지금 모듈 밖 R 호출은 0이다. 향후 회귀를 막으려면 AST 시험으로 "모듈 밖 R raw 사용 = `_raw()`만"을 고정하기를 권한다.
- **PB-OBS-2:** `_retain_reader`의 append와 return 사이에 비동기 예외가 나면 닫힌 연결이 idle에 남을 수 있다. 실질 위험은 낮다.
- **PB-OBS-3:** 재사용 때 `busy_timeout` 재적용은 Python 문장 cache와 flag PRAGMA의 재준비에 기댄다. 지금은 안전하지만 고정하는 행이 있으면 좋다.
- **HEAVY 대기:** 작성자 HEAVY ①(변이 24개)·②(CRLF 사본 depth-4 node 시간)과 root 원격 CI(fb55c83의 전체 suite·coverage·wheel·depth-4) 결과를 이 재확인 뒤에 받아 U2P-R-12를 판정한다.

## 5. 실행 결과

**실행 방식.** 각 사본 선택은 1회이고 자동 retry는 0이다.
- 부모는 제품을 import하지 않고, 물리 interpreter를 직접 자식으로 띄웠다. 선택 노드를 정확히 대조했고, 실행 전후 선언 파일 raw가 같았다.
- `-I -B`, offscreen, `ResourceWarning` error, 소켓 audit 차단을 썼다. TEMP는 `C:\Users\gangd\AppData\Local\Temp\recoryn-pb-r9\`다.
- 사본은 `prepare.py`(R17 spec, BASE 4d7b297 blob 472 git id 대조)로 만들었다. CRLF는 `.py`만 바꿨다.
- 메모리 gate는 RAM 8 GB·커밋 3 GB다(`memory-gate.json`).

|실행|수집|PASS|FAIL|부모 wall(s)|
|---|---:|---:|---:|---:|
|probes18 LF / CRLF|18 / 18|18 / 18|0|9.0 / 8.3|
|r8probes LF / CRLF|57 / 57|57 / 57|0|19.7 / 22.5|
|r9probes LF / CRLF|7 / 7|7 / 7|0|14.9 / 14.1|
|i10-r17-d0 / d06 / d20|1 / 1 / 1|1 / 1 / 1|0|26.5 / 29.6 / 21.9|
|d08-repeat-crlf|5|5|0|119.3|
|gs02-eight-1/2/3(CRLF)|8 / 8 / 8|8 / 8 / 8|0|95.9 / 88.4 / 110.4|

- **관측:** `recheck-r9-evidence/retained/`(GW·FR·TH, E·F·G, D·C·CAP·RACE, I10 profile, D08 회차 로그, GS02 24행)
- **PB-01 실측:** `pb01-explain-pragma.json`
- **무효 실행:** 없다.
- **도구 오류:** 입력 hash 기록 스크립트를 heredoc으로 넘길 때 백슬래시가 망가져 SyntaxError가 2번 났다(시험 전). 파일로 다시 써서 실행했다.

## 6. 미실행·한계

- 전체 suite, coverage, wheel, depth-4 node, 변이 묶음은 실행하지 않았다(HEAVY, root·작성자 소관).
- 실 3.11, 원격 CI, 실장비·음성·모델·네트워크는 다루지 않았다.
- OS 수준 파일 교체(Windows 공유 모드)와 OP_Expire 동작은 정적 지식이다. 실측은 EXPLAIN PRAGMA 1건뿐이다.
- 하위 검토는 `drafts/`·`mutants/`·`perf/`·RP 전수를 읽지 않았다. RP는 C01~C05와 helper만 읽었다.
- 쓰기 범위는 이 문서, `recheck-r9-evidence/`, C: TEMP뿐이다. Git, 공유 src/tests/docs, FIX-R17 산출, 배정표, 자동 메모리에는 쓰지 않았다.
