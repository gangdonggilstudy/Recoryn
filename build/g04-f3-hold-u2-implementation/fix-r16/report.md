**REVIEW_READY — G04-F3-HOLD-U2-FIX-R16 / 작성자 게이트 충족(최종 후보, BASE fb6c500): 정적 3종 PASS, 신규 89 LF·CRLF 각 89/89, recheck-r7 probe(유효 18/18 + r7b 5/5), 승인 변이 묶음 23/23 KILLED(CONTROL 5/5 PASS), N-scaled PASS. 남은 것: root의 전체 CRLF suite·coverage 7종·wheel(`spec-exact23-r16-b.json`). 관찰: D08 간헐 실패 1회(R16-OBS-D08), T10-M05/M05a의 실패 형태(§4)**

## 0. 정보

| 항목 | 내용 |
| --- | --- |
| 배정 | G04-F3-HOLD-U2-FIX-R16(root 배정 r3) + root r7 지시(I10 원인 수정, BASE fb6c500, 변이 묶음 승인, 보고 갱신) |
| 판정 근거 | `build/g04-f3-hold-u2-scope/decision-r16-recheck-r7.json`(75a575c6…). 입력은 pB `recheck-r7.md`(92c082d4…). 제약은 R12-ACK01(460dd1b7…), R13HAND01(986ef0c0…) |
| 작성자 | rcy-claude-pa(w5:pA). 이번 수정의 작성자다. 자기 최종 승인 0 |
| 예정 비작성자 검토 | rcy-claude-pb(w5:pB) recheck r8 |
| 독립성 한계 | D06 예외(같은 모델 Claude). 인간 전문가와 실장비 검증을 대체하지 않는다 |
| 하위 에이전트(D07) | 3개를 이 세션의 일부로 썼다. t10은 U2P-R-10 분석·시험 초안, perf는 PERF 측정 도구와 R15 기준선, prop-timeout은 CI 속성 시험 확인을 맡았다. 결론은 pA가 실행이나 산출물로 확인한 것만 넣었다. 보고 파일은 pA가 전사했다(`t10/analysis.md`, `perf/report.md`, `prop-timeout/report.md`) |
| BASE | 새 사본은 `fb6c500`(TEST-G16S-AUDIT-01 공개)이다. fb6c500의 변경 3파일(리뷰 문서, g16 문서, test_device_policy_ui.py)은 정확 23과 겹치지 않는다. cf1e561 기준 증거(이전 runs)는 그대로 보존한다 |
| 범위 | 정확 23 안이다. 새 파일 0, 새 시험 ID 0, 분모 89(기능 86 + 감사 3) 불변. 문서 4는 R15 원본 그대로 |
| 경우의 수 | `case-space.md`(00f11870…). §1~§5는 코드 작성 전에 썼다. §6(U2P-R-10)과 §6c(I10)는 수정 뒤 문서화했다(각 절 머리에 순서 기록, 규칙 이탈) |
| 운영 규칙 | 시험 프로세스는 pA 1개 + 하위 에이전트 최대 1개였다. 실행 전마다 메모리를 확인했다. 변이 묶음 중에는 다른 시험 0, 하위 에이전트 0이었다. 실행 뒤 pytest-temp를 삭제했고 증거 JSON은 `runs/<label>/evidence/`에 보존했다 |

## 1. 변경 파일(R15 대비, 나머지 16 code와 문서 4는 R15와 bytes 동일)

| 파일 | LF bytes | LF sha256 | R15 대비 |
| --- | ---: | --- | --- |
| `src/recoryn/storage/library.py` | 290617 | `f4eb9a660bcf764ded54925dc971420831f1c70199e1a98e04b9907e55b81c29` | +154/−36 (`diffs/library.py.diff` c20d24b9…) |
| `tests/unit/test_library_db_lanes.py` | 259522 | `7bd3096a823402bbd2c42b4a6944da15f18e5c90ab93dcbe7b637b5c608a55fb` | +1187/−13 (`diffs/test_library_db_lanes.py.diff` e4efd184…) |
| `tests/integration/test_management_commit_isolation.py` | 246787 | `a41ae2b7d5f71ac54737ff2572d3b1dd7b52ad553adb5151397a0d9a3355c3bb` | +18/−1 (`diffs/test_management_commit_isolation.py.diff` 011c2a41…) |

- **spec(현행):** `spec-exact23-r16-b.json`(99b37185…), base `fb6c500b7e314ba69c5c583af98741c73f3930ba`. 19 code는 이 후보에서, 문서 4는 fix-r15 spec과 같은 원본에서 가져왔다.
- **spec(대체됨):** `spec-exact23-r16.json`(a1db3dbc…, base cf1e561)은 I10 수정 전 후보라 쓰지 않는다.

## 2. 변경마다 판정 조항과 이유

### 제품(`library.py`)

| 변경 | 판정 조항 | 이유와 내용 |
| --- | --- | --- |
| `_sql_section` 진입 재조정 생략 조건을 "query_only이고 capture scope와 sql_capture가 모두 없을 때"로 좁힘 | U2P-R-07 | capture 문맥의 조회가 R11처럼 단회 재조정(`retry_contention=False`)을 유지한다(ACK01 "Capture paths unchanged") |
| get_session/chunks: 진입 시 1 s 예산. 두 번째 proof가 None이고 `_query_only_retry`(문자열 id, proof 적격, fence 없음, 예산 남음)일 때만 일반 조회를 정확히 1회 재시도 | U2P-R-08 | 거부와 두 번째 proof 사이에 fence가 사라진 창을 막는다. capture/root/loan 문맥은 재시도하지 않는다 |
| 비page proof의 `ValidationError`(lane 매핑 포함)를 `ValidationError(DELETION_HISTORY_UNAVAILABLE)`로 바꾸고 같은 관측 cut이면 무효화(`_query_only_unavailable`) | U2P-R-09 | 일반 경로 `_live`가 같은 상태에서 하는 일과 같다. KeyError, StateConflict, "Library is closed"는 그대로다 |
| page proof는 page 행만, 일반 page의 필터 순서(authority → reservation → DB 행 검증)로 검증 | U2P-R-09 | 숨은 fenced 대상의 손상 행 때문에 생기던 차이를 없앤다 |
| page proof는 schema 버전을 권한보다 먼저 검사 | U2P-R-09 | 일반 page 순서와 같게 한다 |
| 일반 `sessions_page`: 행별 `_db_intent` 대신 `_db_intents`(page당 `IN` 1문장, page 순서로 같은 검증) | U2P-PERF-01 P1 | R 연결과 identity 확인이 page 수에 묶인다 |
| page proof의 deleted 행 읽기를 page당 1문장으로 | U2P-PERF-01 P1(proof 경로) | R09 재구성과 함께 행별 문장을 없앴다(호출 수 측정 없음, §6) |
| 감사 읽기 4문장을 `fetchall()` 1회로 | U2P-PERF-01 P2 | 같은 R transaction이고 결과와 검증 순서도 같다. identity 확인은 문장·fetch마다 그대로다 |

### 시험

| 변경 | 판정 조항 | 내용 |
| --- | --- | --- |
| R15 7b/7c 뒤 "무효화 관측 + fresh 재감사" | U2P-R-09의 결과 | 일반 경로와 같은 무효화 때문에 7e가 실패하던 것(`new89-prod-r1-lf` 보존)을 해소한다. 기대값 약화는 없다 |
| R15 #8: plain 차등 + 양쪽 재감사 | U2P-R-09/10 | 상수 literal 대신 fence 없는 Library의 실제 결과를 쓴다 |
| R15 #10: plain 차등 + 완전 복원 + projection 동일 + 재감사 | U2P-R-09/10 | TA-03 해소 |
| R16-C01~C05 | U2P-R-07 | capture scope get/chunks는 값과 stamp 0, recover는 성공(R11 기준값). scope 밖에서는 proof가 fence를 유지한다 |
| R16-Q01~Q10 | U2P-R-08 | 소멸, 예산 소진, 재fence, fence 유지, capture의 호출 수와 결과 |
| R16-D(58비교) | U2P-R-09 | 7상태 × 2순서 × 4조회 + proof PRAGMA 읽기 주입 2. 기대는 plain 차등 |
| R16-P01~P06b | PERF P1 동치 | 손 기대(제외 행, 오류 literal, reservation 우선, page 순서) |
| R16-N01~N04, A2 | PERF P1/P2 회귀(호출 수) | 목록은 page 수에만, 감사와 생성자는 N·H·P와 무관 |
| R16-R01a/b | PERF 탐지 불약화 | 묶은 문장 사이의 identity 불일치 → 목록 HISTORY_UNAVAILABLE, 감사 UNAVAILABLE |
| R16-T01/T05/T06a/T07/T08/T10, R16-M05-A/B/C | U2P-R-10 | t10 초안을 통합해 경로 1/5/6a/7을 판별화하고, 8은 도달, 10은 완전 복원, M05는 실제 `_sql_section` 경로로 다룬다. R15 원 경로의 판별 주장은 철회하고 R16-T*가 대신 진다 |
| I10 강제 순서(`test_management_commit_isolation.py`) | root r7 (1) | §3a |

## 3. 실행 결과(실패 실행 포함, `runs/runs-index.json` ee73f964…, 74건)

runner는 `tools/run_nodes.py`(9ff13f20…, 실행별 hash는 각 summary)다. tree는 `git -c core.autocrlf=false archive <BASE>`에 정확 23 overlay를 얹은 것이다(CRLF는 `.py`만 변환).

**최종 후보(BASE fb6c500)**

| 실행 | 결과 |
| --- | --- |
| c-static-r1 | ruff check PASS, ruff format 243 PASS, mypy(src/recoryn scripts packaging) 101 PASS |
| c-new89-r1-lf | **89/89 PASS**(197.6 s) |
| c-new89-r1-crlf | **89/89 PASS**(201.7 s) |
| i10-final-plain / i10-final-slow05 | I09·I10·I11 3/3 PASS / seal +0.5 s에서 I10 PASS |
| b-probes-r1-lf / -crlf | 각 18 PASS / 5 FAIL. 5 FAIL은 모두 pB r1 harness TypeError(`Injector.__call__`)로, pB가 무효 처리했고 r7b가 대체한다(r7b 5/5 PASS). D 7상태, C, capture 3, race 2 모두 PASS |
| mutants m1a~m1e | §4 |

**fb6c500 중간 후보(I10 단언 1줄 제거 전)**
- b-static-r1 PASS
- b-new89-r1-lf 89/89
- b-new89-r1-crlf **88/89: D08 FAIL**(§3b, 원 로그 보존)

**cf1e561 시절(보존, 요약)**
- 정적 r1~r4 PASS
- new89-r16-r1-lf 89/89
- new89-r16-r1-crlf, r3-lf, r3-crlf: I10 FAIL(§3a의 원인)
- new89-r16-r2-crlf 89/89
- probes-prod-r1(D[user_version2] 불일치 → 수정)
- new89-prod-r1-lf(R15 7e 실패 → 재감사 추가)
- dev-r16-r1(호출 수 설계 오류 → 수정)
- 개발 harness 실행들
- I10 A/B 1회차(R15·R16 각 27/27)와 2회차 중단(RESOURCE, §3c)

**N-scaled probe**(`perf/runs/analysis-r16-b.md`, library.py 최종본)

| 조건 | R16 | R15 |
| --- | --- | --- |
| N=8,000, 생성자 직후 첫 `list_sessions` | 1.458 s 성공 | 19.3 s 뒤 `DELETION_HISTORY_UNAVAILABLE` |
| N=8,000, 생성자 | 0.144 s | — |
| N=1,000, 첫 목록 | 0.135 s | 4.44 s |

- 호출 수: 목록 16/4 × page, 감사 22/1, 생성자 28.
- L1, L2, S1, A1, A2, A3, C1, E1, P 모두 PASS.

### 3a. I10: 원인과 수정(root r7 (1))

**원인(확인됨).**
- 단언 `assert "inject_end" not in injection`은 관측이 M1 hold 안에 있음을, 고정 1.0 s `sleep`과의 경쟁으로 확인했다. hold 안에서 sealer의 실제 seal(fsync 0.5~0.8 s), 등록 요청, PCM 투입과 관측이 모두 끝나야 했다.
- **H1(기제):** 진단 plugin(`work/i10_probe.py`, 후보 밖)으로 seal 뒤에 +0.5 s를 넣으면 원 시험이 R15(`runs/i10-h1-r15-slowseal`)와 R16(`i10-h1-r16-slowseal`) 모두에서 같은 단언으로 결정적으로 실패한다.
- **H2(R16 영향):** 지연 없는 I10에서 capture 경로 작업량이 R15와 R16에서 같다. 진입 재조정 시도 0, 값을 낸 proof 0, query_only section 80, None proof 160(`i10-h2-r15-count`, `i10-h2-r16-count`). R07 재조정은 I10 경로에서 한 번도 돌지 않는다.
- 따라서 R15에도 있는 시험 결함이며, 부하나 coverage 아래에서 hold가 먼저 끝나는 것이 원인이다.

**수정(강제 순서, 시간 상한 증가 없음).**
- hold는 요청값 1.0 s를 `sleep` 하한으로 유지한다. 그 뒤에는 시험이 관측을 마치고 `sampled`를 설정할 때까지 이어진다(60 s는 정리용 상한).
- 관측 시점에 두 capture 등록 ordinal이 grant되지 않았음(`active`에 없음)을 구조적으로 단언한다.
- 끝에서 `sample_inside_hold is True`를 단언하고, hold 길이는 단언 없이 증거로만 기록한다.
  - 처음에는 `hold ≥ 1.0` 단언을 넣었다. 그런데 23개 표본의 최솟값이 1.000115 s라, `sleep` 하한과 경쟁하는 새 실시간 단언이 된다는 것을 확인하고 뺐다.
- Δ ≤ 1.5와 FIFO 판정식은 바꾸지 않았다. 실패한 실행은 `finally`에서 hold를 해제한다.
- 확인 결과:
  - seal +0.5 s: PASS. hold 1.14 s, 관측이 hold 안, 등록 대기, Δ 0.057, FIFO_ok
  - seal +0.3 s: PASS
  - 실제 seal: I09·I10·I11 PASS(hold 1.0 s)
  - 신규 89 LF·CRLF 89/89

### 3b. D08 관찰(R16-OBS-D08, 미수정)

- `b-new89-r1-crlf`에서 1회 실패했다: `test_management_deadline[G04-HU2-D08]`의 `_public_fence_subtraces`, `observations[1]["result"] == ["INTERRUPTED", 2]`가 RECORDING/1이었다.
- 같은 후보 계열의 다른 신규 89 실행 10회에서는 통과했다.
- **증거:** 실패 실행에서는 공개 부분 경로 전에 이미 fence(stamp 1)가 있었다. 통과 실행은 0이었다.
- **코드 분석:**
  - 주입된 등록 실패 뒤 sealer의 `_mark_interrupted`(recording.py:294, 예외를 삼킴)가 INTERRUPTED로 전이한다.
  - fence가 미리 있으면 `get_session` proof가 RECORDING/1을 읽고, 엄격 `transition`이 녹음 중 ACK 때문에 거부되어 RECORDING/1에 남는다.
  - R15와 R16의 이 경로 동작은 같다(proof 없이도 엄격 transition은 같은 이유로 거부). 선행 fence의 출처는 등록 실패 처리의 타이밍으로 보이며, 이 경로는 R16이 바꾸지 않은 U2 코드다.
- **판단:** 이번 지시(I10) 범위를 넘는 기존 경쟁으로 보고, 고치지 않는다. 원인 확정과 수정 여부는 root·pB 판단 사항이다.

### 3c. 중단(RESOURCE) 기록(이전 차수)

- I10 A/B 2회차는 Claude Code가 메모리 부족으로 백그라운드 셸을 회수해 중단됐다.
- 셸과 자식이 남아 다음 실행을 시작했다. pA가 명령줄로 식별한 자기 프로세스 10개(셸 2, runner·pytest 8)를 종료했다.
- 다시 시작하지 않았다. 해당 실행의 `INTERRUPTED-RESOURCE.txt`를 보존했다.
- 이 경험 뒤로 백그라운드 셸을 쓰지 않고, 전경 실행만 썼다.

## 4. 변이 묶음(root r7 (3) 승인, HEAVY 1건)

| 항목 | 값 |
| --- | --- |
| 시작 | 2026-12-23 03:20:28 +0900, 여유 메모리 15.36 GB(기준 6 GB 이상) |
| 종료 | 2026-12-23 03:31:51 +0900, 여유 메모리 15.21 GB |
| 방식 | `tools/run_mutants.py`(3270a038…), 전경 10분 한도 때문에 5개 묶음(m1a~m1e, 각 CONTROL 포함)으로 순차 실행. 변이마다 새 tree, L21 노드 1회, LF |
| 동시 실행 | 0(다른 시험·하위 에이전트 없음) |
| 결과 | **KILLED 23 / SURVIVED 0 / INVALID 0**, CONTROL 5/5 PASS(`mutants/results-m1-summary.json` 56837e32…, `mutants/batch-log.txt` 1a519106…) |

| 변이 | 목표 | 잡은 위치(L21 helper 줄) |
| --- | --- | --- |
| M-R07 | R07 되돌림 | `_r16_capture_scope_reads`(4776) StateConflict |
| M-R08a | 재시도 없음 | `_r16_retry_once` cleared(4872) |
| M-R08b | 예산 검사 없음 | `_r16_retry_once` budget(4888) DID NOT RAISE |
| M-R08d | capture 문맥 재시도 | `_r16_retry_once` capture(4925) 호출 2 ≠ 1 |
| M-R09a | literal 정규화 없음 | R15 #8 plain 차등(4679) |
| M-R09b | 무효화 없음 | R15 7b 무효화 관측(4592) |
| M-R09c | page가 숨은 대상 검증 | R16-D corrupt_row B page(5027) |
| M-R09d | page 권한 먼저 | R16-D user_version2 A page(5027) |
| M-P1 | 행별 `_db_intent` | N01(5239) 16/4 ≠ 520/130 |
| M-P2s / M-P2h / M-P2v | 감사 sessions / deleted / visible 커서 순회 | N03(5246) / N03 H3·P2(5246) / N04 생성자(5248) |
| T10-M-P1/P5/P6S/P6C/P7/P8/P10S/P10P | t10 경로 1/5/6a/7/8/10 | 각 R16-T* 단언(5463/5527/5583/5583/5640/5073/4711/5782) |
| T10-M05b | sql_capture conjunct | R16-M05-C(5985) BUSY 기대 |
| T10-M05 / T10-M05a | capture scope `retry_contention` | R16-M05-B `_r16_m05_recover_session`(5900)에서 실패 |

- **T10-M05·M05a의 실패 형태:** 변이에서는 거부되어야 할 `recover_session`이 성공해 dict를 반환했다. 출력 helper `_r16t_outcome`가 그 dict를 Session처럼 그리려다 `AttributeError`(5352)가 났다.
- 목표 부분 경로에서 제품 결과가 바뀐 것을 잡은 것이므로 KILLED로 분류한다. 단언 메시지 형태는 아니다.
- helper를 dict도 그리도록 고치면 단언 실패로 보이게 되지만, 그 경우 L21과 두 변이를 다시 돌려야 한다(HEAVY). 이번에는 고치지 않았다.

## 5. 참고: CI 속성 시험 시간 초과(root r7 참고 항목, `prop-timeout/report.md`)

- **대상:** `tests/property/test_pending_deletion_case_space.py::test_bounded_command_sequences_follow_the_model[G05-TRACE-depth-4]`. CI(3.13.17, branch coverage)에서 worker 자식이 `process.wait(600)` 시간 초과로 실패했다.
- **P1·P2는 줄이지 못한다.** 이 node에서 R15와 R16의 SQL 문장 수가 trace마다 같다(597, 151 trace 표본). R16의 차이는 빈 목록 `_db_intents` 호출(SQL 0)뿐이다.
- 로컬 노드 시간(coverage 없음, worker 4)은 R15 410.0/342.9 s, R16 342.9/369.9 s로 겹친다. BASE fb6c500은 107.2 s다.
- **원인:** U2 전체의 읽기마다 R 연결 생성이다. trace당 `sqlite3.connect`가 BASE 3.1회에서 U2 84.3회로 늘었다(lane PRAGMA 문장 증가). P5(R 연결 재사용)와 P3/P4 영역이다.
- R16도 CI에서 시간 초과가 날 가능성이 높다(추정).

## 6. 미검증·한계

- **전체 CRLF suite, coverage 7종, offline wheel.** root가 `spec-exact23-r16-b.json`으로 실행한다. storage branch coverage 여유(R15 1761/1954)는 미측정이다.
- **D08 간헐 실패(§3b).** 원인 미확정이고 고치지 않았다.
- **I10 수정의 잔여 위험.** 제품이 hold 중 PCM 기록을 막도록 퇴행하면 관측 `until`(15 s)이 시간 초과로 실패해 잡히는 구조다. 이 퇴행을 직접 주입한 변이는 실행하지 않았다.
- **문서 4.** R15 원본 그대로다. 그 안의 R15 서술(부분 경로 표, I10의 1.0 s hold 서술 등)은 R16에 맞게 갱신하지 않았다. 문서 갱신 단위가 필요한지는 root가 판단한다.
- **범위 밖.**
  - `_inventory`는 여전히 행마다 `_db_intent`를 부른다.
  - R13 부분 경로의 트리거 미복원 형태(t10 지적)가 남아 있다.
  - fence가 있을 때의 page proof 호출 수는 측정하지 않았다.
  - CI 속성 시험 시간 초과(§5)는 P3~P5 단위 후보다.
- 실 3.11, 원격 CI, 실장비·음성·모델·네트워크는 0이다.
- Git, 공유 src/tests/docs, R15 후보 원본, 배정표, 자동 메모리에 쓴 것은 0이다. 쓰기는 `fix-r16/`과 C: TEMP뿐이다.
- **사본 tree 정리.** root 긴급 운영 공지 ⑤에 따라 끝난 실행의 사본 tree 83개를 지웠다(`cleanup-trees.md`에 목록과 근거). 대상은 `runs/*/tree`, `perf/trees/*/`, `t10/tree`, `prop-timeout/trees/*/`, 그리고 이전 배정의 `test-g16s-audit-01/review-pa-r1/trees`다.
  - 증거(summary, pytest.log, junit, evidence JSON, manifest)와 후보, 도구, diff, 변이 명세는 보존했다.
  - 각 tree는 BASE 커밋과 기록된 overlay LF sha256으로 재구성할 수 있다.
  - 정리 시점의 커밋 여유는 6.3~6.8 GB였고, 새 실행은 시작하지 않았다.

## 7. 남은 HEAVY(root)

- 정확 23 CRLF 전체 suite + coverage 7종 + offline wheel
  - spec: `fix-r16/spec-exact23-r16-b.json`(base fb6c500)
  - 도구: `build/orchestrator-tools/qa_crlf_tree_v2.py`
