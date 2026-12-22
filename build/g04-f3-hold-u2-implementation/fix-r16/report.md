**BLOCKED — G04-F3-HOLD-U2-FIX-R16 / 제품·시험 수정 완료. 막힌 항목 3가지: (1) "결함마다 변이 1개 이상 KILLED"를 닫을 변이 묶음(23개, L21 노드)이 HEAVY라 root 승인·실행 대기 (2) 최종 후보의 신규 89 3회차가 LF·CRLF 모두 88/89이고, 실패는 I10 시간 의존 단언(R16 배치 5회 중 3회 실패, 원인 미확정, A/B는 중단(RESOURCE)) (3) 전체 CRLF suite·coverage 7종은 root QA 알림 대기. 정적 3종, probe, N-scaled, 나머지 88노드는 PASS**

## 0. 정보

| 항목 | 내용 |
| --- | --- |
| 배정 | G04-F3-HOLD-U2-FIX-R16(root 배정 r3, 2026-12-22) |
| 판정 근거 | `build/g04-f3-hold-u2-scope/decision-r16-recheck-r7.json`(75a575c6…). 입력은 pB `recheck-r7.md`(92c082d4…). 제약은 R12-ACK01(460dd1b7…), R13HAND01(986ef0c0…) |
| 작성자 | rcy-claude-pa(w5:pA). 이번 수정의 작성자다. 자기 최종 승인 0 |
| 예정 비작성자 검토 | rcy-claude-pb(w5:pB) recheck r8(판정 파일 기재) |
| 독립성 한계 | D06 예외(같은 모델 Claude). 인간 전문가와 실장비 검증을 대체하지 않는다 |
| 하위 에이전트(D07) | 2개를 이 세션의 일부로 썼다. t10은 U2P-R-10 분석·시험 초안, perf는 PERF 측정 도구와 R15 기준선을 맡았다. 결론은 pA가 실행으로 확인한 것만 넣었다. 두 하위 에이전트의 보고 파일 작성이 하네스에 막혀, pA가 `t10/analysis.md`, `perf/report.md`로 전사했다 |
| 출발점과 범위 | `fix-r15/candidate`(19 code, spec-exact23-r15 LF hash 일치). 정확 23 안이고 새 파일 0, 새 시험 ID 0, 분모 89(기능 86 + 감사 3) 불변. 문서 4는 R15 원본 그대로 |
| 경우의 수 | `case-space.md`(e8891ff1…). §1~§5는 코드 작성 전에 썼다. §6(U2P-R-10)은 통합 뒤 문서화했다(§6 머리에 순서를 기록, 규칙 이탈) |
| 운영 공지 준수 | 시험 프로세스는 늘 1개였고, 실행 전마다 메모리를 확인했다(6.4~8.0 GB). 전체 suite·coverage·변이 묶음 실행 0. 각 실행 뒤 pytest-temp를 삭제하고 증거 JSON은 `runs/<label>/evidence/`에 보존했다 |

## 1. 변경 파일(R15 대비)

| 파일 | LF bytes | LF sha256 | R15 대비 |
| --- | ---: | --- | --- |
| `src/recoryn/storage/library.py` | 290617 | `f4eb9a660bcf764ded54925dc971420831f1c70199e1a98e04b9907e55b81c29` | +154/−36 (`diffs/library.py.diff` c20d24b9…) |
| `tests/unit/test_library_db_lanes.py` | 259522 | `7bd3096a823402bbd2c42b4a6944da15f18e5c90ab93dcbe7b637b5c608a55fb` | +1187/−13 (`diffs/test_library_db_lanes.py.diff` e4efd184…) |

- 나머지 17 code는 R15와 bytes가 같다.
- spec은 `spec-exact23-r16.json`(a1db3dbc…)이다. 19 code는 이 후보에서, 문서 4는 fix-r15 spec과 같은 원본에서 가져왔다.

## 2. 변경마다 판정 조항과 이유

### 제품(`library.py`)

| 변경 | 판정 조항 | 이유와 내용 |
| --- | --- | --- |
| `_sql_section` 진입 재조정 생략 조건을 "query_only이고 capture scope와 sql_capture가 모두 없을 때"로 좁힘 | U2P-R-07 | capture scope 안의 조회가 R11처럼 단회 capture 재조정(`retry_contention=False`)을 유지한다(ACK01 "Capture paths unchanged") |
| get_session/chunks: 진입 시 1 s 예산. 두 번째 proof가 None이면 `_query_only_retry`(문자열 id, proof 적격, fence 없음, 예산 남음)일 때만 일반 조회를 정확히 1회 재시도 | U2P-R-08 | 거부와 두 번째 proof 사이에 fence가 사라진 창을 막는다. capture/root/loan 문맥은 재시도하지 않는다(capture 경로 불변). 재시도도 실패하면 그 오류를 그대로 낸다 |
| 비page proof의 `ValidationError`와 lane 오류(ValidationError로 매핑되는 것)를 `ValidationError(DELETION_HISTORY_UNAVAILABLE)`로 바꾸고, 같은 관측 cut이면 권한 무효화(`_query_only_unavailable`) | U2P-R-09 | 일반 경로 `_live`(library.py `_live`)가 같은 상태에서 하는 일과 같다. KeyError, StateConflict, "Library is closed"는 그대로다 |
| page proof는 page 행만, 일반 page의 필터 순서(authority → reservation → DB 행 검증)로 검증 | U2P-R-09 | 숨은 fenced 대상의 손상 행 때문에 일반 page와 결과가 달라지던 문제를 없앤다 |
| page proof는 schema 버전을 권한보다 먼저 검사(권한 오류는 버전 검사 뒤에 냄) | U2P-R-09 | 일반 page 순서(`_check_version` → `_require_history`)와 같게 한다. `probes-prod-r1-lf`의 D[user_version2] 불일치로 발견했다 |
| 일반 `sessions_page`: 행별 `_db_intent` 대신 `_db_intents`(page당 `IN` 1문장, page 순서로 같은 검증) | U2P-PERF-01 P1 | R 연결과 identity 확인이 행 수가 아니라 page 수에 묶인다 |
| page proof의 deleted 행 읽기를 page당 `IN` 1문장으로 | U2P-PERF-01 P1(proof 경로) | 위 R09 재구성과 함께 행별 문장을 없앴다. fence가 있을 때만 타는 경로라 호출 수 측정은 없다(§6) |
| `verify_deletion_history` 감사 읽기 4문장(deleted, sessions, visible, pending)을 `fetchall()` 1회로 | U2P-PERF-01 P2 | 같은 R transaction이고 결과와 검증 순서도 같다. identity 확인은 문장·fetch마다 그대로다 |

DATABASE_REPLACED 탐지는 약화하지 않았다. 행마다 하던 중복 확인만 사라졌다. 묶은 문장 사이의 identity 불일치도 거부·UNAVAILABLE로 끝남을 R16-R01로 단언했다.

### 시험(`test_library_db_lanes.py`, 모두 L21 노드 안, 새 ID 0)

| 변경 | 판정 조항 | 내용 |
| --- | --- | --- |
| R15 7b/7c 뒤 "무효화 관측 + fresh 재감사" | U2P-R-09의 결과(일반 경로와 같은 무효화) | 무효화 때문에 7e가 실패했다(`new89-prod-r1-lf` 보존). 기대값 약화는 없다 |
| R15 #8: plain 차등 + 양쪽 재감사, R lane 열기의 버전 검사라고 명시 | U2P-R-09/10 | 상수 literal 대신 fence 없는 Library의 실제 결과. proof의 자체 PRAGMA 검사는 R16-D와 R16-T08이 도달한다 |
| R15 #10: plain 차등 + 완전 복원(deleted 삭제, pending 삭제, visible 재삽입) + projection 동일 단언 + 재감사 | U2P-R-09/10 | TA-03 복원 불완전을 해소한다 |
| R16-C01~C05 | U2P-R-07 | capture scope get/chunks는 값과 stamp 0, recover는 성공(R11 기준값). scope 밖에서는 proof가 fence를 유지한다 |
| R16-Q01~Q10 | U2P-R-08 | 소멸(2회 호출로 값), 예산 소진(1회, BUSY), 재fence(2회, BUSY), fence 유지(1회, proof 값), capture(1회) |
| R16-D(58비교) | U2P-R-09 | 7상태 × 2순서 × 4조회 = 56, proof PRAGMA 읽기 주입 2. 기대는 plain 차등이고 stamp는 불변 |
| R16-P01~P06b | PERF P1 동치 | 손 기대: 제외 행, "Unsupported deletion status", "Invalid integer", reservation 우선, page 순서의 첫 오류 |
| R16-N01~N04, A2 | PERF P1/P2 회귀(시간이 아니라 호출 수) | N ∈ {1, 127, 129, 255, 257, 383}. 목록은 page 수에만 의존하고 page당 증가가 일정하다. 감사와 생성자는 N과 무관하다. 카탈로그 383 고정에서 H=3·P=2도 감사 비용이 같다 |
| R16-R01a/b | PERF 탐지 불약화 | 목록은 page 행 뒤·intent 문장 전, 감사는 첫 fetchall 뒤에 identity 불일치를 넣는다 → 목록 HISTORY_UNAVAILABLE, 감사 UNAVAILABLE |
| R16-T01/T05/T06a/T07/T08/T10, R16-M05-A/B/C | U2P-R-10 | t10 초안을 접두사만 바꿔 통합했다(`work/t10-integrated.py.txt`). 경로 1/5/6a/7을 판별화하고, 8은 R 연결을 연 뒤 BEGIN 전 버전 변경으로 도달, 10은 완전 복원, M05는 실제 `_sql_section` 경로에서 barrier 경합으로 다룬다. R15 원 경로의 판별 주장은 철회하고 R16-T*가 대신 진다 |

## 3. 실행 결과(실패 실행 포함, `runs/runs-index.json` b321e3a2…)

모든 실행은 자체 runner(`tools/run_nodes.py`)로 했다. tree는 BASE `git -c core.autocrlf=false archive cf1e561`에 정확 23 overlay를 얹은 것이다(CRLF는 `.py`만 변환).

| 실행 | 조건 | 결과 | 비고 |
| --- | --- | --- | --- |
| static-r1/r2/r3/r4 | LF | ruff check PASS, ruff format 243 files PASS, mypy(src/recoryn scripts packaging) 101 files PASS | r4가 최종 후보 |
| probes-prod-r1-lf | 제품 수정 중간 | 17 PASS / 6 FAIL | D[user_version2] page 불일치(→ page 버전 순서 수정). 나머지 5는 pB r1 harness TypeError(무효) |
| new89-prod-r1-lf | 제품만 수정, R15 시험 | 88 PASS / 1 FAIL(L21) | R15 7e가 R09 무효화로 실패(→ 7b/7c 재감사) |
| dev-r16-r1-lf | 개발 harness | 4 PASS / 1 FAIL | 호출 수 설계 오류(빈 끝 page)(→ N 선택 수정) |
| dev-r16-r2-lf, t10-draft-r1-lf, dev-counts-r1, dev-replaced-r1, dev-explore-r1 | 개발 harness(후보 밖 파일) | 모두 PASS | 증거만 |
| l21-r1-lf / l21-r2-crlf / l21-r3-lf | L21 단독 | PASS / PASS / PASS | — |
| new89-r16-r1-lf | 신규 89 | **89 PASS** | 242.99 s |
| new89-r16-r1-crlf | 신규 89 | **88 PASS / 1 FAIL**: I10 `assert "inject_end" not in injection` | 1.0 s hold 안에 진행해야 하는 시간 의존 단언. 원 로그 보존. 단독 진단 `i10-diag-r1-crlf`/`-lf` PASS 2/2 |
| new89-r16-r2-crlf | 신규 89 | **89 PASS** | 위 실패를 덮지 않고 함께 기록한다 |
| probes-r16-r1-lf / -crlf | recheck-r7 probe 4파일 | 각 18 PASS / 5 FAIL | 5 FAIL 모두 pB r1 harness TypeError(`Injector.__call__`)로, pB가 무효 처리했고 r7b가 같은 5건을 대체한다(r7b 5/5 PASS). D 7상태, C, capture 3, race 2 모두 PASS |
| static-r4 | 최종 후보 | ruff check, format 243, mypy 101 모두 PASS | — |
| new89-r16-r3-lf | 최종 후보(R16-R01 추가 뒤) | **88 PASS / 1 FAIL: I10** 같은 단언 | 248.77 s, 원 로그 보존 |
| new89-r16-r3-crlf | 최종 후보 | **88 PASS / 1 FAIL: I10** 같은 단언 | 253.26 s, 원 로그 보존 |
| ab-i10-r15-a-lf / ab-i10-r16-a-lf | I10 A/B 진단(격리 모듈 27노드, R15 후보 / R16 후보) | 27/27 PASS / 27/27 PASS | 진단 전용 |
| ab-i10-r15-b-lf, ab-i10-r16-b-lf | A/B 2회차 | **중단(RESOURCE)** | 아래 §3b |

**N-scaled probe**(perf 도구, tree `r16-b` = 최종 library.py, `perf/runs/analysis-r16-b.md`):
- N=8,000: 생성자 0.144 s, 생성자 직후 첫 `list_sessions` **성공** 1.458 s. R15는 같은 조건에서 19.3 s 뒤 `DELETION_HISTORY_UNAVAILABLE`.
- N=1,000: 첫 목록 0.135 s(R15 4.44 s).
- 호출 수: 목록 identity/R = 16/4 × page, 감사 22/1, 생성자 28. N과 H와 무관하다.
- 판정 L1, L2, S1, A1, A2, A3, C1, E1, P 모두 PASS.

### 3a. I10 조사(R16-OBS-I10, 미해결)

**단언.** `tests/integration/test_management_commit_isolation.py:1330` `assert "inject_end" not in injection`
- `finalize_unfinished("old")`의 M1 native commit을 1.0 s 붙잡는 동안(:1234), 다음이 모두 끝나야 한다: sealer 2개의 등록 요청, m2/m3 생성, Job·content 생성, PCM 투입과 관측.
- 이 파일은 R15와 bytes가 같다(R16은 수정하지 않음).

**관측.**

| 구분 | 결과 |
| --- | --- |
| R16 신규 89 배치 | 5회 중 3회 실패(r1-crlf, r3-lf, r3-crlf), 2회 통과(r1-lf, r2-crlf) |
| I10 단독 | 2/2 통과 |
| 격리 모듈 A/B 1회차 | R15 27/27, R16 27/27 |

통과한 실행의 I10 profile에서 hold 안 seal 단계 시간은 다음과 같다. R15와 R16 사이에 체계적 차이가 보이지 않고, 두 쪽 모두 hold 1.0 s 대비 여유가 0.2~0.4 s뿐이다.

| 실행 | seal_seconds(sealer 3) |
| --- | --- |
| R15 ab-a | 0.693, 0.709, 0.599 |
| R16 ab-a | 0.704, 0.729, 0.530 |
| R16 r1-lf | 0.725, 0.755, 0.556 |
| R16 r2-crlf | 0.685, 0.713, 0.686 |
| R16 diag-lf | 0.725, 0.807, 0.773 |
| R16 diag-crlf | 0.674, 0.742, 0.696 |

실패 실행은 단언 전에 profile을 쓰지 않아 seal 시간을 비교할 수 없다.

**판단.**
- 원인은 확정하지 않는다.
  - 기계 부하와 여유 부족의 조합일 가능성이 있다. 시험 시각에 다른 세션의 python이 수십 개였다(perf 하위 에이전트 관측).
  - R16 제품 변경이 기여했을 가능성도 배제하지 못한다. 특히 R07은 capture/sql_capture 문맥의 fenced query_only 조회에 R11과 같은 진입 재조정을 되살린다.
  - R15 쪽 같은 배치 반복 표본이 없어서, 실패율을 비교할 수 없다.
- 결정적 재현이나 A/B 반복(R15·R16 각 여러 회)은 메모리 공지 아래에서 HEAVY에 가까우므로 root 판단을 요청한다(§6 HEAVY 요청 3).

### 3b. 중단(RESOURCE) 기록

- A/B 2회차(`ab-i10-r15-b-lf`)가 01:01:41에 시작했고(시작 전 여유 3 GB), Claude Code가 메모리 부족으로 백그라운드 셸을 회수했다.
- 그런데 자식 프로세스는 살아 있었다. pA가 명령줄로 식별한 runner와 pytest 4개를 종료했다.
- 회수된 셸(`ab_i10.sh`)도 실제로는 살아 있어서 01:02:28에 다음 반복(`ab-i10-r16-b-lf`)을 시작했다. pA가 셸 2개와 그 자식 4개를 종료했다.
- 두 실행 모두 결과는 무효이고 다시 시작하지 않았다. pytest-temp는 삭제했고 tree와 `INTERRUPTED-RESOURCE.txt`를 보존했다.
- 다른 세션의 프로세스는 건드리지 않았다. 정리 뒤 남은 pA 시험 프로세스는 0이고, 여유 메모리는 7.44 GB였다.

## 4. 변이(작성자 게이트, HEAVY 대기)

- 명세: `mutants/manifest.json`(fd1076ae…), 23개. 각 원문이 최종 library.py(`f4eb9a66…`)에 정확히 1회 출현함을 `tools/make_mutants.py`로 검증했다.
  - pA 12개: M-R07, M-R08a/b/d, M-R09a/b/c/d, M-P1, M-P2s/h/v
  - t10 11개: T10-M-P1/P5/P6S/P6C/P7/P8/P10S/P10P, T10-M05/M05a/M05b
- 실행기: `tools/run_mutants.py`(3270a038…).
  - CONTROL을 먼저 돌리고, 변이마다 새 tree에서 L21 노드 1회를 돈다.
  - 실행 전마다 메모리 3 GB 이상을 확인한다.
  - 분류는 KILLED(목표 노드 failure), SURVIVED, INVALID(수집/import 오류, timeout, exit 2~5)다.
- **실행 0회.** HEAVY 규칙(변이 묶음은 root만 시작)을 따른다.
- 예상(설계상, 미확인): 각 변이가 `manifest.json`의 target 부분 경로에서 FAIL한다. M-R08c(반복 재시도)는 적용하지 않는다(구현에 반복 구조가 없음).

## 5. 미검증·한계·관찰

- **I10(R16-OBS-I10).** 최종 후보의 신규 89가 LF·CRLF 3회차 모두 I10으로 88/89다. 원인은 미확정이다(§3a). R07의 capture 문맥 재조정이 기여했을 가능성을 배제하지 않는다.
- **변이 KILLED 0건 확인.** HEAVY 대기다. 경로 8(R16-T08, R16-D의 1934 주입)이 proof 자체 검사에 실제로 닿는다는 판별은 T10-M-P8과 M-R09a가 KILLED여야 확정된다.
- **전체 CRLF suite, coverage 7종, offline wheel.** root QA 알림 뒤 `qa_crlf_tree_v2`로 `spec-exact23-r16.json`을 돌린다(HEAVY). storage branch 여유(R15 1761/1954)가 바뀌었는지는 미측정이다.
- **문서 4.** R15 원본 그대로다. 문서 안 R15 서술(부분 경로 1~10 표 등)의 R16 반영은 하지 않았다. 범위(배정: 문서 4는 fix-r15 원본)이고, 문서 갱신 단위가 필요하면 root가 판단한다.
- **범위 밖 관찰.**
  - `_inventory`는 여전히 행마다 `_db_intent`를 부른다(perf 하위 에이전트 코드 확인. pB R15 측정 N=1,000에 R 1,001). P3~P5와 함께 별도 단위 후보다.
  - R13 부분 경로의 복원 패턴(test 4347/4375 근처)도 #10과 같은 트리거 미복원 형태다(t10 지적). 이번에는 고치지 않았다.
  - fence가 있을 때의 page proof 호출 수는 측정하지 않았다.
- 실 3.11, 원격 CI, 실장비·음성·모델·네트워크는 0이다.
- Git, 공유 src/tests/docs, 후보 원본(fix-r15), 배정표, 자동 메모리에 쓴 것은 0이다. 쓰기는 `fix-r16/`과 C: TEMP뿐이다.

## 6. HEAVY 요청

- **HEAVY 요청 1: FIX-R16 변이 묶음.**
  - 명령: `python -I tools/run_mutants.py r1`. CONTROL 1회 + 23회이고, 각 L21 노드 약 60 s, 1프로세스, 메모리 확인 포함.
  - 이유: 판정 조항 U2P-R-07~10과 PERF의 "결함마다 변이 1개 이상 KILLED" 작성자 게이트를 닫기 위해서다.
- **HEAVY 요청 2: 정확 23 CRLF 전체 suite + coverage 7종 + offline wheel.**
  - spec: `fix-r16/spec-exact23-r16.json`, 도구: `qa_crlf_tree_v2.py`
  - 이유: 작성자 게이트의 전체 회귀와 coverage 예산 확인. root QA 알림 뒤에 한다.
- **HEAVY 요청 3: I10 A/B 반복.**
  - 대상: 격리 모듈(27노드) 또는 신규 89를 R15 후보와 R16 후보로 번갈아 각 3회 이상. 실행기는 `tools/ab_i10.sh`의 방식을 쓰되, 셸이 회수되면 자식도 함께 끝내도록 운영해야 한다.
  - 대안: R07만 되돌린 후보로 같은 비교(변이 M-R07 tree 재사용 가능).
  - 이유: R16-OBS-I10의 원인(부하 대 R16 변경)을 가려 작성자 게이트의 신규 89 항목을 닫기 위해서다.
