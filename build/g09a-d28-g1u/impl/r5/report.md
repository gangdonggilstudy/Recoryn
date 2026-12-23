**REVIEW_READY — G09a-D28-G1U-IMPL-R5(후보 r5, BASE main 4d7b297).** 비작성자 검토 R1(p9)의 S3 4건(P9G-01~04)을 고쳤다. 제품 `schema.py`, fixture, property는 r4와 bytes가 같다. 시험 파일만 감사 결속 단언 2개가 늘었다(+11줄). r5 게이트는 새 25 LF·CRLF 각 25/25, 영향 55/55, 정적 3종 PASS이고, P9G-04 결속 변이는 새 단언에서만 실패했다. 문서 2개의 AM0 경계 4규칙은 PASS다. 남은 것은 r5의 세 모듈 B 1112 LF·CRLF와 정확 tree(root HEAVY, `heavy-request.md`), 그리고 p9 재확인이다.

## 0. 정보

| 항목 | 내용 |
|---|---|
| 배정 | G09a-D28-G1U-IMPL-R5(root 배정 r18) |
| 작성자 | rcy-claude-pb(w5:pB). 자기 최종 승인은 하지 않는다. D06 예외(같은 모델 Claude) |
| 대응한 검토 | `../../review-p9-r1/report.md` `4f3ae914…`(rcy-claude-p9, CHANGES_REQUESTED S3 4. 제품 코드·oracle 수용, 변이 8 KILLED·2 동치) |
| 정본 | AM0 봉인 `../../am0-seal.json` `dc052c30…`(am0.md `57151167…`), 범위 `../../r3/scope.md` `cf3acdb6…` |
| r4 보존 | `../candidate/`와 `../report.md`(`16d47cb2…`)는 바꾸지 않았다. r5 산출은 모두 이 폴더 `impl/r5/`에 있다 |
| 하위 에이전트(D07) | 1개(작성자 측 문서 대조 → `docs-check.md` `6d1e2f0a…`, MATCH 34 / MISMATCH 2 / UNDETERMINED 1)를 이 세션의 일부로 썼다. 지적 3건(MISMATCH 2, UNDETERMINED 1)은 원문으로 확인한 뒤 문서를 고쳤다(§3). 이 에이전트는 비작성자 검토자가 아니다 |

## 1. 후보(`candidate/`, 정확 6파일)

모두 LF이고 CR·BOM은 0이다. 줄 수는 빈 줄을 포함한다(`diffs/summary.json` `c41ad5b1…`).

|파일|bytes|LF sha256|BASE 4d7b297 대비|r4 대비|
|---|---:|---|---|---|
|`src/recoryn/schema.py`|148299|`da01c7a722fa89091b27c32595ded08e29a26dbc8a603a3ac37f7841921005fb`|+70/−3(3921→3988)|같음|
|`tests/fixtures/g09_inventory_native_memory_literals_v1.json`|183259|`0d16599b65ae1521ef47d717531f076ba391aa9a02d5f0b7f3434afd56e35b34`|+4/−4|같음|
|`tests/unit/test_schema_catalog.py`|4398517|`d2604d087159f75e96bc9b181b4691a392fd26c3fc133c1c4df01d8b41f4b9d3`|+4599/−11(52694→57282)|+11/−0|
|`tests/property/test_management_wire_case_space.py`|15055|`2697734ffe3aad974ba71a6af749a70b2b8fadf7b31947cd8fda824950883c83`|+8/−0|같음|
|`docs/testing/g09-migration-backup-cases.md`|527421|`0c85b948eafead448fc0a191ec8453bda5485d12acc141bc8c12ea96f63e624e`|+209/−0|+25/−11|
|`docs/implementation/v1-gap-plan.md`|74123|`09f2f4da69622e1e711188c96ff4be93983bbdc9fac618523e765451ae3a66c7`|+25/−0|+4/−4|

- schema와 fixture가 r4와 같으므로 D18 native-memory 결속, 손 oracle, 코드 전 봉인(`../precode-seal.json` `d2bb5c1c…`)은 그대로다.
- 생성 경로:
  - 시험 파일: `d28_tests_template.py`(`dc85b241…`) → `build-candidate-r5.py`(`caadca8c…`, r4 생성기와 같고 템플릿·출력 경로만 r5)
  - 문서: `docs/parts/` → `docs/build.py`(봉인 am0.md bytes를 그대로 이음)

## 2. 발견별 대응(상세는 `response.md` `dcf0a9e9…`)

| ID | 처리 |
|---|---|
| P9G-01 | 두 문서의 검토·변이 담당을 rcy-claude-p9(root 배정 r17)로 고쳤다. r8의 pA 예정과 범위 §12 문구 대체는 이력으로만 남겼다(cases 역할 문단 2곳). 남은 gate에 검토 R1 결과와 r5 대응, r4 B1112 결과를 적었다 |
| P9G-02 | cases '경우의 수' 첫 단락을 실제 단언 범위로 바꿨다. 24행 공통 6항목을 적었고, QUOTA 4행 전용(query별 usage, 누적 usage, shape 읽기 수 64)과 1부족 2행 전용(`LIMIT`)을 구분했다. 단계별 query 수는 SQL 정확 일치로 24행 모두에서 고정된다는 문장도 넣었다 |
| P9G-03 | 손 literal 대조 범위를 `prepare-hand.py` 216~235행의 실제 범위로 줄였다. 대조한 것은 security 3 component shape SQL 프로그램, D26 24행(LS021 빈 inventory·LS022 명시 제외)의 inventory2·d22, D27 17행의 inventory2다. 행별 shape·version prefix는 대조하지 않았다고 명시했다. 행 수는 BASE 손 literal에 그 조건을 적용해 직접 셌다 |
| P9G-04 | 감사에 `set(_D28_HAND["AM1"]) == {"PRIVATE-LS016"}`와 `_D28_AM1_LS016 == 봉인 AM1(components만 tuple)` 두 단언을 더했다(후보 시험 57265~57275행). `_D28_HAND`는 같은 감사에서 `_D28_HAND_SHA256` = 코드 전 봉인 hand의 canonical hash(`51ec8942…`)로 묶여 있다 |

관찰 O-1~O-6의 처리도 `response.md` §2에 있다. O-1 정정: `../native-coordinates.json`의 줄 수 3922·3989는 끝 빈 요소를 센 값이고, 실제는 3921·3988이다(좌표 판정 영향 없음).

## 3. 작성자 측 문서 대조 반영

하위 에이전트의 `docs-check.md` 지적을 원문으로 확인하고 고쳤다. 고치기 전 조각과 조립본은 `docs/parts-pre-check/`, `history/`에 보존했다.
- **MISMATCH 1:** 처음 문안 "query 수는 QUOTA 4행에서만"은 틀렸다. 24행 모두 네 단계 SQL 목록을 손 prefix와 정확히 비교하므로 query 수가 고정된다. "usage 기준 shape 읽기 수(64)"로 좁혔다.
- **MISMATCH 2:** "r5는 … P9G-01~03 문장만 바뀌었다"가 좁았다. 결과·남은 gate 갱신도 바뀌었으므로 그대로 적었다.
- **UNDETERMINED:** "정확 7 tree QA도 r5로 다시 한다"를 바꿨다. 새 문구는 "r4 tree(원격 CI) 기준으로 올라갔고 r5 tree로 root가 다시 올린다"이다(root 배정 r18 문구).
- **정보:** "감사 단언 하나"는 실제로는 assert 2개이므로 "감사 결속 단언 2개"로 고쳤다.

수정 뒤 조각을 다시 조립하고 경계 4규칙을 다시 확인했다(`docs-boundary-check.json` `6bd38796…`).
- AM0 1회
- 앞 `\n\n`, 뒤 `\n###`
- AM0이 D28 절의 첫 하위 절
- CR·BOM 0, 끝 LF 1개
- BASE blob 접두

조각에서 pA가 나오는 곳은 cases 역할 문단의 이력 2곳뿐이다.

## 4. 실행 결과

실행기는 `../runner.py`다. 메모리 gate(RAM 8 GB·커밋 3 GB 이상)를 쓰고, 부모는 제품을 import하지 않는다. 선택 노드를 정확히 대조하고, 실행 전후 파일 불변을 확인한다. 각 실행은 1회이고 자동 retry는 0이다. 사본은 BASE 4d7b297 raw blob 472개에 r5 후보 4파일을 덮었다(`build_runs_r5.py` `d7f19e2c…`). CRLF는 `.py`만 바꿨다.

|실행|결과|
|---|---|
|`runs/new25-lf-r5` / `new25-crlf-r5`|25/25 / 25/25|
|`runs/impact55-lf-r5`|55/55(D26 LS001~026+감사, D27 LC 1·2·3·4·8~20+감사, D25 LD017~020·LD030, native-memory 4, property 범위)|
|정적 3종(`static/`)|ruff check PASS, ruff format 239 files PASS, mypy 100 files PASS|
|`runs/MP9G04-new25-r5`(작성자 시험 변이: LS016 literal에 키 추가)|감사 1 FAIL(57270행, 새 결속 단언), 24 PASS → 새 단언이 실제로 결과를 막는다|

**r4에서 그대로 유효한 것**(r5가 바꾼 줄과 무관)
- 감사 4계열 199/199
- 세 모듈 수집 1112
- 자기 변이 5개 KILLED(`../mutation-results-r4.json`)

**root B1112(r4) 직접 집계:** `../../gate/b1112/junit-lf.xml` `d1d35fb5…`와 `junit-crlf.xml` `93441e91…`은 각 1112 tests, failure·error·skip 0, g1u 25다. 실행 tree의 후보는 `impl/candidate`(r4)다.

## 5. HEAVY 요청과 남은 gate

- `heavy-request.md`(`8d3d2380…`): r5 세 모듈 B 1112 LF·CRLF(기대 1112 PASS, node 집합은 r4와 같음)와 r5 정확 tree.
- p9의 r5 재확인이 남았다.
- 다음은 이번 단위 밖이다.
  - O-2: catalog 표가 `security_grants`를 참조하는 파일의 None → INVALID 전환을 고정하는 행이 없다.
  - O-3: M6·M8 동치를 보강하는 단언 2줄.
  - 유형 지정 `security_grants` + CONS2 local3 None 행.
  - 실 3.11·원격 CI·실장비.

## 6. 쓰기 범위와 운영

- **쓰기 범위.** `build/g09a-d28-g1u/impl/r5/`와 C: TEMP뿐이다. Git, 공유 src/tests/docs, 배정표, r4 후보, 검토·범위·봉인 원본, 자동 메모리에는 쓰지 않았다.
- **메모리 L34.** 각 실행 직전에 RAM과 커밋 여유를 확인했다(최저 RAM 14.7 GB, 커밋 3.7 GB). 동시 시험은 1개였다.
- **정리.** 끝난 사본 tree와 TEMP는 지웠다. spec, 로그, phases, audit은 남겼다.
- **오류 이력.**
  - `build_runs_r5.py` 첫 실행이 SyntaxError로 시작 전에 실패했다(heredoc이 `\n` 이스케이프를 실제 줄바꿈으로 바꿈). Edit 도구로 고친 뒤 실행했다.
  - 시험 결과에는 영향이 없다.
