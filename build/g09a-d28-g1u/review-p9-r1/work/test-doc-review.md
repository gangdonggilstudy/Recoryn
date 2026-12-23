TEST_DOC_REVIEW: FINDINGS 4 (S0 0 / S1 0 / S2 0 / S3 4) / CHECKS_OK 136

# G09a-D28-G1U 시험·문서 후보 정적 검토 (p9 하위 에이전트 B)

- **검토자:** rcy-claude-p9 세션의 하위 에이전트. 작성자(pB)·범위 작성자(p8)가 아니다. 단독 최종 승인이 아니다.
- **대상:** `impl/candidate/tests/unit/test_schema_catalog.py`(LF `18068429…`), `impl/candidate/tests/property/test_management_wire_case_space.py`(`2697734f…`), `impl/candidate/docs/testing/g09-migration-backup-cases.md`(`b75efcb9…`), `impl/candidate/docs/implementation/v1-gap-plan.md`(`77811b38…`). BASE는 `4d7b297`(tree `8fe22de2fdb1f48d370123bb6e7e66c8b2b1a08c`, 재계산 일치).
- **방법:** 읽기 전용. 대조 스크립트 `work/test_doc_check.py`(31258 B, sha256 `566124eee44af8f0441b98957cf938cd43b432e5fa34306cf40771c1b12fe65f`)를 `.venv/Scripts/python -I`로 돌렸다. 표준 라이브러리(ast.literal_eval로 literal 파싱만, json, hashlib, re, subprocess로 `git cat-file`/`rev-parse`)만 썼다. 제품 import 0, pytest 0, SQLite 실행 0, 네트워크 0. 결과는 **137 checks, OK 136, FAIL 1**이다. FAIL 1은 T-03의 근거로 일부러 둔 문자 그대로의 주장 검사다.
- **줄 번호:** 별도 표기가 없으면 후보 파일 기준이다. "cases"는 g09 cases 문서, "gap"은 v1 gap plan, "test"는 test_schema_catalog.py다.

## 1. 확인 표

### 1.1 신규 25행의 손 oracle 독립성

| 항목 | 결과 | 근거 |
|---|---|---|
| 기대값 생성 경로 | OK | DTO는 `_D28_HAND["dto24"]`(test:57024-57034), 단계별 SQL은 `prefix24`(test:57001-57004), shape FP는 `_D28_HAND["components"]`의 손 FP(test:57056-57061), QUOTA는 `quota.details`, 누적값, query 수(test:57085-57099), LS016은 `_D28_AM1_LS016`(test:45015-45019, 45036-45044)에서 온다. 제품 심볼은 SUT 호출(`_inspect_schema_with_legacy_jobs`), 기록용 wrapper(원 함수 그대로 호출), 입력 budget, 타입 검사, 감사의 비교 대상으로만 쓰인다. 기대값을 제품 함수나 상수로 계산하는 경로는 0이다 |
| `_D28_HAND`와 hand-oracle 대조 | OK | ast로 파싱한 `_D28_HAND`(test:52773-56546)가 `hand-oracle.json["hand"]`의 25 key 전체와 정확히 같다(표본이 아니라 전수). canonical sha `51ec8942…`가 test:56547 literal과 같다 |
| 코드 전 봉인 | OK | `precode-seal.json`(`d2bb5c1c…`)의 5개 항목(plan `a267b506…`, hand-oracle `4ebe98de…`, prepare-hand.py, BASE tar, crosscheck)의 bytes와 sha가 모두 일치한다. [추론] mtime 순서는 hand-oracle 03:27:38 → seal 03:28:16 → history candidate-r1 03:30:50이다. mtime은 작성 순서의 증명이 아니다 |
| oracle 생성기 입력 | OK | `prepare-hand.py`의 import는 ast, collections, hashlib, json, pathlib, re, subprocess, tarfile뿐이다(recoryn·sqlite3 0). 입력은 BASE tar의 golden, 시험 literal(`_DDL`, `_D26_HAND`, `_D27_HAND`), 30703fe blob이다. schema.py는 좌표 줄 assert에만 쓴다(prepare-hand.py:372-379). 교차 확인 `crosscheck/quota-engine.json`(sqlite3 3.45.3, 261/30567, mismatches [])은 oracle 밖이다 |
| legacy wire와 FP | OK | `_D28_HAND.legacy_wires`가 `r2/hand-wires.json`의 `wire_utf8` 2개 및 `r3/am0.md`의 text 블록 2개와 같다. 길이 690/1047과 FP `33ae4fbb…`/`3510b4e7…`를 직접 다시 계산했다. 시험 감사와 다른 경로(golden `expected_wire_utf8` 문자열에서 시작해 type 8칸, component, version만 바꿈)로 다시 만들어도 두 wire가 byte 동일하다 |
| 행 ID·분류·입력과 범위 §8 | OK | 24행 ID GU001~024는 순서대로다. 분류는 PASS 8 / VERSION 2 / SHAPE 3 / MATCH 7 / QUOTA 4다. family, profile, physical, 기대 kind, label이 범위 §8 표와 1:1이다. configs24의 logical 집합 24개도 §8 입력 서술과 같다: GU015 = trio+GR+V1, GU016 = trio+GR+V1+V2(CONS2 없음), GU017 = Library 4표+trio+GR(physical 1), GU018 = GR만, GU019 = CONS2−meta+GR, GU020 = CONS2+management 2표+GR(physical 2). shape_change는 GU011/013 `allowed INTEGER→TEXT`, GU012 `model_digest TEXT→TEXT COLLATE NOCASE`뿐이다. dto24의 10행(PASS 8, GU021/023)은 profiles4, 손 FP, 행 physical과 일치한다. GU020 registry 2행의 FP와 version은 golden과 같다 |
| 감사 행이 범위 §8 항목을 모두 단언하는지 | OK | 26행 손 literal 정확 비교(test:57220-57225), profile id 고유(57229), 객체 집합 고유성(57230-57232), legacy component의 손 wire·FP·길이와 제품 `_LEGACY_COMPONENTS` 정확 비교(57171-57198), `_IDENTIFIERS − words(_CATALOG DDL) == {"security_grants"}`(57235-57242, 기대는 손 literal), AM1 old/new(57264-57271), AM2 old 22(57226-57228)와 new 26(57223), 공개 S1 거부(57200-57213, `expected_shape_wire`·`component_shape_wire` 모두 ValueError("Unsupported component shape"), `total_changes==0`). 범위 밖 추가 단언으로 R2-09 읽기 순서(57214-57219), node 25 집합과 skip/xfail 0(57255-57263), family Counter(57245-57252), `_D28_HAND_SHA256`(57253-57254)이 있다 |
| D28-AM1 | OK | `_D26_CASES`의 LS016 행은 그대로 `NONE`이다. ast 재계산으로 `_D26_HAND` canonical sha가 `3f08ee49…`이고 `_D26_HAND_SHA256` literal(test:44655)도 그대로다. D26 감사(test:45252)가 계속 이를 단언한다. 새 기대는 별도 literal `_D28_AM1_LS016`(test:56550-56681)이다. 원 row, config, prefix는 D26과 같다. 새 prefix는 16/15/21/1이고 d22·inventory2는 원본과 같으며, shape·version은 GU001과 같다. dto는 dto24 GU001과 같다. 다만 이 literal은 해시된 `_D28_HAND["AM1"]`과 시험 안에서 묶이지 않는다(T-04) |
| D28-AM2 | OK | D27 감사의 변경은 test:52736 `[:22]` 한 줄뿐이다. `[:7]`, `[:15]`, `[:18]`은 각 1회 있고 바뀌지 않았다. `_D27_HAND` canonical sha `4d945efc…`는 보존됐다. D28 `profiles22`는 D27 `profiles18+profiles4`와 같다 |
| 기존 행 변경 −11줄 전부 | OK(범위 §11 runtime2 안) | diff-r4를 BASE에 적용하면 후보와 byte 동일하다. ① BASE 5581: native fixture sha pin `de7490be→0d16599b` ② 5617-5619: rebinding prior_fixture, prior_source, current_source 3줄 ③ 5664: `current_source_SHA256` ④ 5732: `d26_fixture = json.loads(json.dumps(data))`를 d27 상태 역복구 사슬로 교체(후보 5732-5792, +60, BASE fixture sha `de7490be`·183259 B 재현 단언). ①~④는 loader pin 재결속이다 ⑤ 44955-44957: D26 phase prefix 단언에 LS016이면 `_D28_AM1_LS016["prefix"]` 선택(후보 45015-45019) ⑥ 45038: D26 shape FP 조회에 `_D28_HAND["components_legacy"]` 추가(후보 45109-45113). ⑤·⑥과 +9줄 LS016 DTO 분기(후보 45036-45044)는 AM1 적응이다 ⑦ 52661: `[:22]`(AM2). 이 밖의 변경은 신규 블록 append(후보 52767~)다 |

### 1.2 30703fe SQL literal 재생(byte 대조)

| 항목 | 결과 | 근거 |
|---|---|---|
| blob 경로·id | OK | `git rev-parse 30703fe:src/recoryn/security/consent.py` = `be085f2c7b2900c0adc3991b81d51b3a1b3e2ffc`, `…/ledger.py` = `5eb103cfa37b93e1045b2a557fff45866775bf8b`. 9d46b4a의 두 blob도 같다. 두 blob 모두 CR 0이다 |
| C04_SCRIPT | OK, **811 B byte 동일** | consent 65행 `self._db.executescript("""`와 77행 `""")` 사이 문자열이 `_D28_HAND["C04_SCRIPT"]`와 byte 단위로 같다(선행 `\n`과 들여쓰기 포함) |
| 78~85 열 탐지·조건부 ALTER | OK | 80행 `"PRAGMA table_info(security_local_endpoints)"` = `C04_COLUMNS_SQL`, 82행 `if "expires" not in columns:` = `_d28_replay_c04`의 `altered = "expires" not in columns`(test:56695), 84행 문자열 = `C04_ALTER`다 |
| INSERT 생략 표기 | OK | 86~89행이 `INSERT INTO security_execution …`임을 확인했다. 재생 함수 바로 위 주석(test:56685-56688)이 commit, blob, 65-77·78-85, "INSERT (lines 86-89) … omitted"를 적는다. `source_refs`도 같은 내용이다 |
| C05_LEDGER_SCRIPT | OK, **593 B byte 동일** | ledger 38행 `executescript("""`와 47행 `""")` 사이 문자열과 같다. `UNIQUE(provider,request_id)`를 포함한다 |
| 다른 schema SQL 누락 | OK | 두 blob에서 CREATE/ALTER/DROP는 consent 67·68·72·74·84행과 ledger 40·41·42행뿐이다(ledger 236 `def create()`는 함수명). 재생 범위 밖의 schema 문은 0이다 |
| GR 열 type | OK | consent 68-71행 열 type 8개 = `gr_types_30703fe` |

### 1.3 AM0 붙임 4규칙(후보 cases, LF)

| 규칙 | 결과 | 근거 |
|---|---|---|
| am0.md 자체 | OK | 7904 B, sha256 `571511678825716bd51196ffebf5223d012f14d73a67ca42939c560ee67cadbb`. `am0-seal.json`(`dc052c30…`)의 at·raw_sha256과 일치 |
| 1. 정확히 1회 | OK | 후보 문서 bytes 안 출현 1회(cases:2343-2396) |
| 2. 앞 2 bytes `\n\n` | OK | 앞 3 bytes는 `\n\n\n`이 아니어서 빈 줄이 정확히 하나다 |
| 3. 뒤 `\n###` | OK | 바로 뒤가 `\n### 범위·채택·역할`(cases:2398)이다 |
| 첫 하위 절 | OK | `## G09a D28: …`(cases:2339)와 AM0 사이에 `\n###` 0이고, AM0은 `### D28-AM0`으로 시작한다 |
| CR·BOM·끝 LF | OK | 두 문서 모두 CR 0, BOM 0, 끝 LF 1개(`\n\n` 아님) |
| append only | OK | BASE 4d7b297 blob이 byte 접두다. cases는 499271 → 524935 B(+25664 B, 195줄), gap은 67790 → 73694 B(+5904 B, 25줄). 추가분은 `\n## G09a D28: `로 시작하고 `## ` 절은 1개다. BASE에 `D28-AM0`·`G1U_TYPED8` 0건 |
| 4. git blob 대조 | OK | 후보 6파일이 gate commit `3cea06f`의 blob과 같다(`git hash-object --no-filters` 대 `rev-parse`, 6/6 SAME). 그래서 위 대조는 LF git blob 대조와 같다 |

### 1.4 문서 2개의 정확성

| 주장 | 결과 | 근거 |
|---|---|---|
| BASE·tree, 6파일+golden blob이 fb6c500=4d7b297, 두 문서가 cf1e561=4d7b297 (cases:2341, gap:373) | OK | rev-parse 9건 일치 |
| 인용 hash (cases:2341, 2400, 2419; gap:377) | OK | am0-seal `dc052c30`, decisions-r1 `84ab7bbf`(id·at 일치), r2 scope `e08938ee`, eval `2d97cf08`, r2-review `ece1b817`, r3 scope `cf3acdb6`, r3-am0-review `4a31536c`, plan `a267b506`, seal `d2bb5c1c`, hand-oracle `4ebe98de`, fb6c500 consent blob `6c4c7782…`(AM0 8항), G1U-ORDER-01 at `2026-12-22T15:30:09Z` |
| 25 분할, B 1112 = 1087 + 25 (cases:2448, gap:379) | OK | 행 Counter, node 25 선택, 수집 `nodes-b1112.txt` 1112줄 중 신규 25. 1087은 BASE gap:363 `B1069+18=1087`과 같다 |
| QUOTA 64 query, R 261, text 30567 B, component별 72/7873·100/8513·48/7294·41/6887, −1 지점 (cases:2419) | OK | details 64개 합 = (261, 30567), `usage_after` 누적 일치, details SQL = GU021 shape prefix, 마지막 query는 schema_version 1행·header 14 B, 직전 누적 (260, 30553). component별 값은 모두 누적보다 작다(§9.3 reset으로 가려지는 값) |
| prefix 표 수치 (cases:2434-2438)와 AM1 16/15/0/0 → 16/15/21/1 (cases:2473, gap:379) | OK | prefix24 길이와 `prepare-hand.stdout.json`이 행별로 일치한다 |
| non-v2 `security_grants`는 LS016·LS017의 config와 trace에만 (cases:2475) | OK | BASE 시험에서 정규식 `security_grants([^_]\|$)` 11줄: 40360(U_DDL), 40633·40646(config), 42431~42504(trace 8줄) |
| D26-AM1과 달리 별도 채택 hash 없음 (cases:2467, gap:379) | OK(사실) | BASE cases:2240에 D26-AM1 채택 `a3438b7b…`가 있다. 권한 해석은 관찰 O-2 |
| X-G1U-01~07 대응, 후속 관측 (cases:2483-2489, gap:375·394) | OK | 범위 §10의 대응과 같다: GU003→05, GU007→06, GU016→07, GU017→01~04 L 계열 None, 이행 0. §1 후속 관측도 같다: (a) C05 None, 별도 규범 결정(cases:2485, gap:394) (b) P1 재기준(cases:2486. build 경로는 지웠다. `proposal-r2.md:51`은 실제로 "UNSUPPORTED … G1U" 행이다) (c) gap:369의 원 순서를 G1U-ORDER-01이 대체(gap:375. BASE gap:369는 D27 절 마지막 문단) |
| 게이트 결과 서술 (cases:2493-2516, gap:383-392) | OK | runs r4 results.xml: new25 LF/CRLF 25/25, impact55 55/55(구성 26+1+17+1+5+4+1), impact2 199/199. 정적 로그: ruff "All checks passed", "239 files already formatted", mypy "100 source files". 자기 변이 r4: M01 24건(GU014를 뺀 23행+감사), M02 2건, M07 17건(MATCH 7을 뺀 행), M09 GU013, M10 GU020, 전부 assert. 이력: impact-lf-r1 failures 4/59, impact-lf-r4 NOT_RUN(superseded), r3→r4는 시험 파일만 바뀜(history/candidate-r3과 대조). 3390줄 이전 차이는 90행 1줄, version 블록 BASE 3771-3787 = 후보 3776-3792, fixture leaf 변경 4개(모두 재계산) |
| 과장 여부 | 대체로 OK | 업그레이드 호환·실사용자 지원을 주장하지 않는다(cases:2395, 2402. gap:373, 394). 작성자 게이트는 "비작성자 검토 전"으로 표시했다(cases:2491, 2518, 2532). 예외는 T-02, T-03 |

### 1.5 property 변경(+8)

| 항목 | 결과 | 근거 |
|---|---|---|
| 범위 §11 runtime4 "새 25의 선택 함수와 union(약 10줄)" | OK | diff-r4를 BASE에 적용하면 후보와 byte 동일하다. 추가는 선택 함수 `_private_legacy_g1u_nodes`(property:409-413, `range(1, 25)` → GU001~024 + 감사 = 25)와 빈 줄 2개, union 1줄(property:442)이고 삭제 0이다. impact55에 `test_management_wire_selected_scope`가 PASS로 포함된다 |

## 2. 발견

| ID | 심각도 | 위치 | 내용 | 권고 |
|---|---|---|---|---|
| T-01 | S3 | cases:2404, cases:2523, gap:381, gap:394 | 역할 기재가 낡았다. 두 문서는 "비작성자 제품 검토와 단일 span 변이 10개는 rcy-claude-pa(w5:pA)"라고 쓴다. 현재 배정은 root r17에 따라 p9가 비작성자 제품 검토와 변이 10개를 맡는다(`review-p9-r1/checkpoint.md:3-4`, 이 검토의 지시문). 이대로 공개하면 기록이 독립 검토 주체를 잘못 적는다. 심각도 근거: quality-system:112의 "경미한 문서·표시 문제"이며 기능 영향은 없다 | 공개 전에 r17 배정과 실제 검토자(p9)로 4곳을 고친다. 리뷰 원문 링크도 함께 넣는다 |
| T-02 | S3 | cases:2430(범위 §8 "공통 기대"와 같은 문구) 대 test:57071-57099 | 문서는 "모든 기능 행은 … 단계별 SQL·usage … 를 손 기대와 비교한다"고 쓴다. 시험은 단계별 SQL은 24행 모두 비교한다. 그러나 query별 rows/header/cell과 누적 usage의 손 비교는 QUOTA 4행에서만 한다(57085-57099). 나머지 20행은 usage 객체 분리(57071-57084)만 단언하고 usage는 로그에만 남긴다(57120). "첫 실패"도 예외로는 LIMIT 행만 단언한다(57043-57045). FP_MISMATCH는 shape 사건으로 간접 단언한다. D25~D27도 같은 방식이다(test:40161, 45161, 52664) | 문구를 실제 단언 범위로 줄인다. 예: "usage는 QUOTA 행에서 query별·누적 손 값, 다른 행은 phase별 usage 객체 분리". 또는 행별 usage 손 기대를 추가한다(선택) |
| T-03 | S3 | cases:2419("생성 규칙은 D26 26행과 D27 17행의 손 prefix를 모두 재현한 뒤에"). 같은 문구가 report §3, checkpoint, prepare-hand.py:5에도 있다 | 생성기 검증 범위를 과장했다. prepare-hand.py:216-235가 실제로 비교하는 것은 D26 24행의 d22·inventory2(LS021·LS022 제외), security 3 component의 shape 프로그램, D27 17행의 inventory2뿐이다. D27의 d22·shape·version과 D26 LS021/022는 재현 대조가 없다(스크립트 FAIL 1이 이 근거다). 기대값의 독립성에는 영향이 없다. 새 GU 행은 실행에서 손 prefix와 일치했다 | 문구를 실제 범위로 바꾼다. 예: "D26 24행의 d22·inventory2와 security 3 component shape 프로그램, D27 17행의 inventory2를 재현한 뒤" |
| T-04 | S3 | test:56550-56681(`_D28_AM1_LS016`), test:57264-57271 | LS016의 실제 oracle `_D28_AM1_LS016`이 해시된 `_D28_HAND["AM1"]["PRIVATE-LS016"]`과 시험 안에서 묶이지 않는다. 지금은 두 literal이 같다(정적 확인). 감사는 original_* 3개와 새 prefix의 d22·inventory2만 본다. 그래서 새 shape·version prefix와 DTO는 해시 보호 밖이다. 변이 검출력에는 영향이 없다(제품 출력이 고정되어 있다). 손 기대 기록의 무결성 결속만 빠졌다 | 감사에 `json.loads(json.dumps(_D28_AM1_LS016)) == _D28_HAND["AM1"]["PRIVATE-LS016"]` 한 줄을 더한다(tuple 정규화). 또는 `_D28_HAND`에서 직접 선택한다 |

## 3. 관찰(발견 아님)

- **O-1:** 저장소 문서가 gitignore된 `build/` 경로를 인용한다(cases:2493 `build/g09a-d28-g1u/impl/runs/*-r4`, gap:375 `build/g09a-g1u-order-decision.json`. `.gitignore:13 build/`). 선례가 있고(BASE cases:656-667, gap:369) 작성자도 남긴 사실을 보고했다(report §5).
- **O-2:** D28-AM1·AM2는 범위 r3 §7 정의와 r2 재검토 CLOSED에 근거하며, 별도 root 채택 hash는 없다. 문서는 이를 명시한다. D26-AM1은 별도 hash `a3438b7b…`, D27-AM1은 범위 채택으로 승인됐다. [추론] root의 r16 재개 지시가 범위 r3를 정본으로 지정했으므로(impl/checkpoint.md "root 알림") 실질 채택으로 볼 수 있다. 다만 공개 전에 root가 확인하는 것이 좋다.
- **O-3:** `_D28_HAND`의 `shape`, `legacy_DDL`, `profile_golden_family`, `source_refs`, `AM1`은 시험 단언에 쓰이지 않고 해시 기록으로만 남는다. `legacy_DDL`은 제품 `_LEGACY_COMPONENT_DDL`과 대조하지 않는다. DDL이 틀리면 GU 행의 FP·prefix가 잡을 것이다[추론].
- **O-4:** 감사 주석 "(ValueError, no read)"(test:57200)의 "no read"는 단언되지 않는다. `probe.total_changes == 0`은 쓰기만 본다. AM0 6항의 요구(ValueError)는 충족한다.
- **O-5:** 입력 준비는 D26 선례대로 실제 ConsentStore·CostLedger 생성자(`_d26_database`, test:44659)와 시험 literal `_DDL`을 쓴다. 이것은 입력 쪽이며 기대값 경로와 분리된다.
- **O-6:** root gate 기록 `gate/b1112.console.log`에는 B 1112가 LF·CRLF 모두 passed로 적혀 있다. gate commit `3cea06f`(parent 4d7b297)의 6파일은 후보와 byte 동일하다. 이것은 root 실행이며 이 검토가 실행한 것이 아니다.

## 4. 확인 못 한 범위

- pytest와 실행 대조는 하지 않았다(금지). 동적 결과는 작성자 runs와 root gate 기록을 읽은 것뿐이다.
- 제품 `schema.py`의 의미 검토는 하지 않았다(하위 에이전트 A 담당). 줄 차이, version 블록 동일성, fixture leaf 수만 텍스트로 대조했다.
- 시험 4.4 MB 중 diff 구간, 신규 블록 함수부(test:56547-57271), D26 시험 일부(test:45040-45135)만 읽었다. `_D28_HAND`, `_D26_HAND`, `_D27_HAND`는 파싱해 기계 대조했다. prefix24의 SQL 문자열 하나하나를 손으로 재도출하지는 않았다. hand-oracle과의 동일성, 행별 길이, QUOTA 합산, AM1·GU001 교차 일치로 대신했다.
- 손 oracle 생성기 `prepare-hand.py`는 import, 입력, 검증 범위만 읽었다. 생성 논리 전체를 재구현해 독립 재생성하지는 않았다.
- 작성 시각과 코드 전 봉인 순서는 mtime으로만 봤다.
- root r17 배정 원문은 보지 못했다. T-01은 p9 checkpoint와 이 검토의 지시문에 근거한다.
