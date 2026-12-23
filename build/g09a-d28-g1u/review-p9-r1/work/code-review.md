CODE_REVIEW: FINDINGS 2 (S0 0 / S1 0 / S2 0 / S3 2) / CHECKS_OK 21

# G09a-D28-G1U 제품 코드 정적 검토(p9 하위 에이전트 A)

- **검토자:** rcy-claude-p9 세션의 하위 에이전트. 이 단위의 작성자(pB)나 범위 작성자(p8)가 아니다. 같은 모델(Claude)이므로 D06 예외에 해당한다.
- **대상:**
  - 후보 `impl/candidate/src/recoryn/schema.py`(148299 B, sha256 `da01c7a722fa…`)
  - `impl/candidate/tests/fixtures/g09_inventory_native_memory_literals_v1.json`(183259 B, `0d16599b65ae…`)
  - diff `impl/diffs-r4/schema.py.diff`(`1a328a86…`), `impl/diffs-r4/g09_inventory_native_memory_literals_v1.json.diff`(`39b7971b…`)
- **BASE:** `git cat-file blob 4d7b297:src/recoryn/schema.py`(blob `d09a86c7…`, sha256 `ceaab4a3…`, 145711 B)
- **기준 문서:**
  - 범위 r3 `r3/scope.md`(`cf3acdb6…`)
  - AM0 `r3/am0.md`(`57151167…`, 봉인 `am0-seal.json` `dc052c30…`)
  - 판정 `decisions-r1.json`(`84ab7bbf…`)
  - 작성자 보고 `impl/report.md`(`16d47cb2…`) §2
  - `impl/native-coordinates.json`(`3eefe85b…`), `impl/base-rebind.json`(`d8f6ec90…`)
  - 위 hash는 모두 다시 계산해 인용값과 맞췄다.
- **방법:** git은 읽기 명령(`rev-parse`, `cat-file`, `show`, `diff`, `grep`, `log`)만 썼다. 계산은 `work/code_check.py` 한 파일로 했고, 텍스트·바이트 대조, `ast` 구문 분석(제품 import 없음), 산술만 한다. 결과는 **74/74 PASS**다. pytest, SQLite, 제품 import는 쓰지 않았다. 아래에서 `[스크립트 ID]`는 그 스크립트의 검사 ID다.

## 1. 확인 표

| # | 기준 조항 | 확인 방법 | 결과 | 근거(파일:행) |
|---|---|---|---|---|
| 1 | FI-5 BASE 결속, `base-rebind.json` | `git rev-parse`로 세 commit의 blob id를 비교했다. `git diff --stat fb6c500 4d7b297`도 확인했다. [BASE-01/02] | OK | schema.py blob `d09a86c7…`, fixture blob `f608df71…`가 4d7b297·fb6c500·cf1e561에서 같다. 두 commit 사이 변경은 4파일(ui/main.py, test_desktop_ui.py, priv-qtimer 문서 2개)이다. 이 중 D28 대상과 겹치는 파일은 없다 |
| 2 | 후보 정체·형식 | sha256, bytes, CR/BOM, 줄 수를 쟀다. BASE에 diff를 다시 적용해 후보가 나오는지 확인했다. r3 이력 사본과도 대조했다. [CAND-01/02, LINES-01, DIFF-02/03/05] | OK | 3921→3988줄, +70/−3, LF만, CR 0, BOM 0, 끝 LF 1개다. BASE+`schema.py.diff`가 후보와 byte 단위로 같다. diff sha256이 `summary.json`과 일치한다. `history/candidate-r3`의 schema.py·fixture sha256도 r4와 같다 |
| 3 | §11 "§6 S1~S7만" 변경 | `difflib` 줄 opcode를 전수로 뽑았다. 제거 줄을 원문으로 나열했다. [DIFF-01/06] | OK | 변경 묶음은 5개다. ①90행 ②3747→3747~3751 ③3764→3768~3769 ④profile 삽입 3926~3945 ⑤파일 끝 삽입 3947~3988. 제거 줄은 90 `)`, 3747 components 식, 3764 `_expected(name)` 호출 3줄뿐이다 |
| 4 | S1 `_IDENTIFIERS` inline 1토큰 | AST로 확인했다. 후보 식은 `BinOp(BASE 식 \| {"security_grants"})`이다. catalog DDL에서 식별자 집합을 텍스트로 다시 만들어 보았다. [S1-01/02, D18-03] | OK | schema.py:83~90, 그중 90행 `) \| {"security_grants"}`가 바뀌었다. 줄 수는 그대로다. catalog 유래 식별자 173개에는 `security_grants`가 없다(`security_grants_v2`는 regex가 한 단어로 잡는다). 따라서 증분은 정확히 1개다. 사용처는 `_tokens` 123·131행뿐이다 |
| 5 | S1 충분성(새 DDL 토큰화) | legacy DDL 두 문자열의 단어가 모두 keyword ∪ 식별자 ∪ `{"security_grants"}` 안에 있는지 확인했다. [S1-tok-*] | OK | 집합 밖 단어는 0개다. 그래서 `_legacy_expected`(3981~3988)의 `_objects(text)`는 정적 DDL에서 `_invalid()`를 낼 수 없다 |
| 6 | S2 `_CATALOG`·`_CP_COMPONENTS`·`_expected` 불변, 새 정의는 3390행 뒤 | 모듈 수준 할당의 AST를 BASE와 비교했다. 정의 행을 찾았다. 1~3390행은 byte 단위로 비교했다. [S2-*, S2-pos, D18-02] | OK | `_CATALOG`, `_CP_COMPONENTS`, `_CP_PROFILES`, `_KEYWORDS`, `_COLLATIONS`, `_TOKEN`, `_LEGACY_JOBS_PROFILES`의 AST가 같다. `_expected`(475~485, `lru_cache(maxsize=12)`)와 12/30 검사(2834)는 byte 동일하다. 새 정의 위치는 `_LEGACY_COMPONENTS` 3951, `_LEGACY_COMPONENT_DDL` 3969, `_legacy_expected` 3981이며 BASE에는 0건이다 |
| 7 | S3 `_table`·`_inv_parse_table` 문법 불변, GR-untyped 거부 | byte 비교 후 코드 경로를 읽었다 | OK | `_table` 269~374와 `_inv_parse_table` 3005~3019가 byte 동일하다. 무타입 열은 `_table:296~297`의 `item.pop()`에서 빈 절을 만나 `_Cursor.pop:159~160`의 `_invalid()`로 간다. 이어서 `_inv_parse_table:3010~3012`가 None을 돌려주고, `_project_supplied_inventory:3157~3158`이 None, legacy `:3744~3745`도 None이 된다. GU014 기대(None)와 맞는다 |
| 8 | S4 `known`·`_project_supplied_inventory` 불변 | 구간 byte 비교 [D18-project] | OK | 3110~3223(`known` 3116~3118 포함)이 같다. GR은 PK autoindex 때문에 `implicit` 조건(3150, 3155)으로 parse된다 |
| 9 | S5 legacy 루프의 component 탐색과 expected 선택 | 코드를 읽고, AST 상수로 26 profile을 모의 계산했다. [S5-01/02/03] | OK | 탐색 집합은 `_CP_COMPONENTS + _LEGACY_COMPONENTS`(3747~3751)이고 이름 겹침은 0이다(12+2). legacy 이름이면 `_legacy_expected`, 아니면 `_expected`를 쓴다(3768). 기존 22행은 새 탐색 집합에서도 BASE와 같은 component를 고른다. 연결 순서는 26행 모두 이름순과 같다(범위 §9-4, R2-09) |
| 10 | S6 22→26, AM0 4 tuple, 객체 집합 고유 | AST literal을 AM0 4항 표와 정확히 비교했다 [S6-01~08] | OK | 3810~3946에서 앞 22행은 BASE와 같다. 새 4행(3926~3945)은 profile_id·component·`(0, 1)`이 AM0과 정확히 같고 이름순이다. id 26개가 고유하고 객체 집합도 26/26 서로 다르며, profile 안 중복 이름은 0이다. TYPED_ONLY는 trio 3표 + `security_grants`다. C05형(trio+GR+V1), GU016형(+V2), GU018형(GR만)은 26 집합 어디에도 없다 |
| 11 | S7 version 판정 byte 동일과 주변 불변 | BASE 3771~3787과 후보 3776~3792를 줄 단위로 비교했다. 함수 전체(BASE 3725~3804, 후보 3725~3809)의 opcode도 확인했다. [S7-01/02] | OK | version 블록 17줄이 같다(`physical = _inventory_stamp(` ~ INVALID fallback). 함수 안 변경은 묶음 ②·③뿐이다. 예산 선검사(3735~3736), D22 위임(3737~3741), inventory 2회째(3743), version 1회 읽기(3776~3780), except 5 code(3793~3807)는 그대로다. DTO `_SchemaInspectionFacts`(3621~3634)는 3390 이전이라 byte 동일하다 |
| 12 | AM0 2·3항: 손 wire와 후보 legacy component가 같은 객체인지 | 아래 다섯 가지로 확인했다. [AM0-*, LC-*, DDL-*, GOLD-*] ① am0.md의 text 블록 2개를 다시 hash했다. ② `_LEGACY_COMPONENTS`의 이름·version·FP literal·객체 목록과 DDL version을 대조했다. ③ 내가 따로 쓴 축소 DDL→모델 변환기로 후보 DDL에서 wire를 만들었다(제품 parser 미사용). ④ golden `legacy_variants.G1U`의 type 8칸을 바꿔 보았다. ⑤ golden `components["security.consent"]`의 trio를 감싸 보았다 | OK | GR wire 690 B `33ae4fbb…`, trio wire 1047 B `3510b4e7…`이다. 후보 3951~3968의 FP literal과 객체 목록이 같다. 축소 변환기 wire가 AM0 두 wire와 byte 동일하다. GR DDL 열 문자열이 AM0 1항 literal과 같다. trio DDL은 catalog `security.consent`의 앞 3문장에서 `IF NOT EXISTS`만 뺀 것과 같다. golden 두 경로의 결과도 AM0 wire와 byte 동일하다 |
| 13 | AM0 1·3항 출처(30703fe) | `git cat-file blob 30703fe:src/recoryn/security/consent.py`를 읽어 65~77행 DDL과 78~85행 조건부 ALTER를 공백 정규화한 뒤 비교했다 [SRC30-*] | OK | blob id가 `be085f2c…`(AM0 1항)이다. `security_grants` 8열과 PK가 후보 GR DDL과 같다. trio는 `security_local_endpoints` 3열에 `ADD COLUMN expires REAL NOT NULL DEFAULT 0`을 더하면 후보 trio DDL과 같다 |
| 14 | AM0 5항 비권위, old grant 승계 0 | 추가 70줄에서 `migrat\|owner\|ack\|RolePath\|DatasetLayout\|transfer\|INSERT\|UPDATE\|DELETE\|DROP\|ALTER\|execute\|commit\|old_grant\|role`을 찾았다. `git grep`으로 BASE src의 소비처를 찾았다 [AUTH-01] | OK | 추가 줄에서 일치는 0건이다. `KNOWN_LEGACY`·`MIGRATION_REQUIRED`는 schema.py 안(DTO Literal과 3783~3784)에만 있다. `_inspect_schema_with_legacy_jobs`를 부르는 곳은 src에 없고 tests뿐이다. 결과는 private `_SchemaInspectionFacts` 사실 DTO와 `AbsentPointer("ABSENT")`뿐이다. role map(`_mb_ROLES` 678)은 byte 동일하다 |
| 15 | physical 0/1 구별 | tuple 값과 분기를 읽었다 [S6-03] | OK | 새 4행은 정확히 `(0, 1)`(int)이다. `physical in _versions`이면 KNOWN_LEGACY(3781), `>= 3`이면 UNSUPPORTED(3790), 그 밖(2·음수)은 INVALID(3792)다. `_inventory_stamp`(3312~3316)가 `type(value) is int`를 강제하므로 bool이 섞일 수 없다 |
| 16 | AM0 6항 공개 S1 ValueError | 코드 경로를 읽었다 | OK | `expected_shape_wire`(488~493)와 `component_shape_wire`(663~673) 모두 첫 동작이 `_expected(component)`다. `_expected:477~478`은 `_CATALOG`에 없는 이름에 `_invalid()` = `ValueError("Unsupported component shape")`를 낸다. `component_shape_wire`에서는 이 호출이 try(670) 앞에 있어 DB 읽기 0으로 바로 올라간다. `_CATALOG`가 불변이므로 두 legacy 이름은 거부된다 |
| 17 | GU020/M10 current fail-open 경계 | 코드를 읽고 S6 자료와 맞췄다 [추론: 실행 없음] | OK | `_current_profile_candidate`(2814~)는 정확한 집합만 받으며 byte 동일하다. 그래서 GR이 더해진 F2_S_CONS 집합은 current 후보가 되지 못한다(`_collect_profile_shape_facts:3442~3444` → None). legacy 26행에는 `g09.management`를 포함한 행이 없다 → None |
| 18 | D18 좌표 불변(§6 제약) | 1~3390 전 줄 비교, fixture `locations_for_future_rebinding_only` 4구간 byte 비교, fixture 안 `*line*` 정수 잎 전수 [D18-01~05, D18-*] | OK | 3390행 이전 차이는 90행 1줄뿐이다. project 3110~3223, read_rows 3261~3309, stamp 3312~3316, collector 3319~3390이 byte 동일하다. fixture의 행 참조 15개(3270·3295·3296·3305)와 inner_text_raise 3305·slot_raise 3296 줄도 같다. `rebinding.coordinates` 5개도 바뀌지 않았다 |
| 19 | §6·§11 fixture는 source/prior metadata 4값만 | JSON 잎을 전수 비교했다. fixture 줄 opcode를 확인하고 diff를 재적용했다. 4값을 직접 계산했다. 선례 규칙(0c3bcaf→cf1e561)도 확인했다 [FIX-01~07, DIFF-04] | OK | 바뀐 잎은 정확히 4개다. `/literals/source_binding/current_source_SHA256`(4340)과 `rebinding.current_source_sha256`은 sha256(후보 schema) `da01c7a7…`다. `prior_source_sha256`은 sha256(BASE schema) `ceaab4a3…`, `prior_fixture_sha256`은 sha256(BASE fixture) `de7490be…`이며 4897~4899행이다. BASE fixture도 prior=0c3bcaf, current=cf1e561 규칙을 따르고, D27(cf1e561)도 같은 4잎만 바꿨다. 줄 수 4936은 그대로, CR 0이다 |
| 20 | 예외 처리 변화와 fail-open | 변경 줄에서 `try\|except\|raise\|finally`를 찾았다. 새 호출의 예외 경로를 읽었다 [EXC-01] | OK | 변경 줄 안의 예외 구문은 0개다. `_legacy_expected`의 KeyError는 `name in _LEGACY_COMPONENT_DDL` 조건이 막는다(3768). `_objects`는 정적 DDL에서 실패할 수 없다(#5). `_component_shape_wire_read`가 내는 ValueError는 BASE의 CP component 경로와 같은 방식으로 전파된다(변화 없음). 혼합 profile에서는 모든 component FP를 비교하고 첫 불일치에서 INVALID를 낸다(3767~3774, M9 경계) |
| 21 | 근거 파일 결속 | sha256을 다시 계산했다 | OK | native-coordinates `3eefe85b`, base-rebind `d8f6ec90`, am0-seal `dc052c30`, decisions `84ab7bbf`, scope `cf3acdb6`, am0 `57151167`, report `16d47cb2`, summary `edbf987a`. 모두 인용 prefix와 같다 |

## 2. 발견

| ID | 심각도 | 내용 | 근거 | 심각도 근거 | 권고 |
|---|---|---|---|---|---|
| CR-01 | S3 | `impl/native-coordinates.json`의 `"base_lines": 3922`, `"candidate_lines": 3989`가 실제 줄 수보다 1 크다. 실제는 3921/3988이며 `diffs-r4/summary.json`과 report §1도 3921→3988이다 | `impl/build-candidate.py:91`이 `decode().split("\n")`로 세어 끝 LF 뒤의 빈 원소를 포함한다. 내 계산은 `split(b"\n")[:-1]`로 3921/3988이다 [LINES-01] | 증거 파일의 표기 불일치다. 좌표 값(1-based 행)과 동일성 판정은 맞다(#18). 제품·시험·fixture에는 영향이 없다 | 검토 문서나 보고에 줄 수를 옮길 때 3921/3988을 쓴다. 이 파일을 고칠지는 작성자·root가 정한다 |
| CR-02 | S3 [추론] | 범위 §13 R3는 토큰 추가의 결과를 "profile 불일치 None 또는 GR FP INVALID"로만 적었다. 실제로는 결과가 하나 더 있다. **catalog 표 SQL이 `security_grants`를 참조하는 파일**(예: 열 `REFERENCES security_grants(provider)`)은 BASE에서 None이었는데, 후보에서는 **catalog component FP 불일치 INVALID**로 바뀔 수 있다 | BASE 경로: `_inv_parse_table:3009~3012`가 토큰화 실패로 None을 내고, 투영 None을 거쳐 최종 None이 된다. 후보 경로: parse가 성공한다. 투영은 FK를 대조하지 않으므로(3144~3205) 집합이 current/legacy profile과 같을 수 있다. 그러면 shape wire에 FK가 들어가 FP가 달라지고, current 경로는 `_ProfileShapeError`(3457~3458)에서 `_inspect_current_candidate:3585~3590`의 INVALID로, legacy 경로는 3771~3774의 INVALID로 간다 | 잘못된 승인(fail-open)이 아니다. None과 INVALID 모두 비승인이고, AM0 6항("이 표를 참조하는 객체가 … 기술 가능해진다. … FP가 일치한다는 뜻이 아니다")의 범위 안이다. 다만 25행 어느 것도 이 전환을 고정하지 않는다. 실행하지 않은 정적 추론이다 | 제품 수정은 필요 없다. 비작성자 검토 문서나 D28 절 위험 항목에 "R3: catalog FP INVALID 전환 가능"을 한 줄 더하는 것을 권한다. 시험을 추가할지는 root가 정한다 |

S0, S1, S2 발견은 없다.

## 3. 관찰(발견 아님)

- **O-1 [추론]:** 대소문자가 다른 `security_grants`(예: `SECURITY_GRANTS`)는 분류되지 않는다.
  - 경로: `known`에 없으므로 `_inv_canonical`(2994~2996)이 원 이름을 그대로 돌려준다. 그러면 `_inv_parse_table:3017`에서 이름이 맞지 않아 None이 되고, 투영도 None이다. 반면 trio 표는 `known` 덕분에 대소문자를 접는다.
  - S4(`known` 불변)의 귀결이며 None 쪽으로 닫힌다.
  - 30703fe 생성 DDL은 소문자이므로(SRC30) 관측된 C04에는 영향이 없다.
- **O-2:** `_legacy_expected`에는 cache가 없어 검사 1회에 정적 DDL 1~2개를 다시 parse한다. 비용은 무시할 만하다. 이 함수를 `_expected`(maxsize=12, `_component_shape_wire_read:605`가 12개를 모두 채움)에 넣지 않은 선택은 cache 크기를 지킨다.
- **O-3:** `native-coordinates.json`은 r3 시점(03:39, fb6c500)에 만들어졌다. r3과 r4의 schema.py·fixture sha256이 같으므로(#2) r4에도 그대로 적용된다.
- **O-4:** legacy 이름이 담긴 `ComponentFact`(1997~2000, 검증 없는 dataclass)는 private DTO 안에만 들어간다. src 안에 소비처가 없다(#14).

## 4. 확인하지 못한 범위

- **동적 동작은 확인하지 않았다(실행 0).** 실제 30703fe C04 DB에서 제품 parser가 AM0 wire를 내는지, PRAGMA 응답과 `_verify_table`이 일치하는지, SQL trace, usage, budget, cursor close는 보지 못했다. 이것은 작성자 실행 결과와 root HEAVY(B1112 LF/CRLF, 정확 tree QA)의 몫이다.
- **축소 DDL→모델 변환기의 한계.** 이 변환기는 이 DDL 부분집합(열 type, NOT NULL, inline/표 PK, 숫자 DEFAULT)만 다루는 내 복제본이다. 후보 DDL literal과 AM0 wire가 문서화된 규칙 아래 같은 객체를 기술한다는 것까지만 보인다. 제품 `_objects`의 동치를 증명하지는 않는다.
- **다른 하위 에이전트(B)의 범위.** 시험 파일(`test_schema_catalog.py`, property), 손 oracle, 문서 2개는 이 검토 밖이다. fixture를 소비하는 시험이 LF로 정규화한 source hash를 쓴다는 점(`test_schema_catalog.py:5678` `source_lf`)만 확인했다.
- **fixture의 나머지 hash 잎.** fixture에는 sha 이름의 잎이 55개 있다(예: `source_root_contract_SHA256`). 이 값들을 다시 결속할 필요가 없다는 판단은 D27 선례(같은 4잎만 변경)와 작성자의 native 4 PASS 보고에 기댄 [추론]이다. 내가 실행해 확인하지는 않았다.
- **그 밖에 보지 못한 것:** CRLF 사본 동작, Python 3.11, 원격 CI, 변이 10개, physical 1 실제 파일, X00 원 의도, CONS2 결합 3 family의 실제 관측.
