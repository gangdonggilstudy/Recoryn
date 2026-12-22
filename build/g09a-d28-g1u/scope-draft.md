# G09a D28 범위안 r1 — 구 consent G1U 투영 확장(초안)

- 상태: **범위 초안. 비작성자 범위 검토와 root 채택 전**이다. 코드 변경은 0이다.
- 작성: rcy-claude-p8(w5:p8, Claude). 이 단위에서는 p8이 작성자다. 비작성자 범위 검토는 p8이 아닌 세션이 맡아야 한다. 입력인 `build/g09a-legacy-remainder-survey/report.md`도 이 세션이 썼다.
- 하위 에이전트 1개(D07, 이 세션의 일부)가 코드 경로 분석과 작은 probe 1회를 했다. 산출은 `build/g09a-d28-g1u/analysis/code-path.md`와 probe 파일 3개다. 아래 "확인"은 이 세션이 원문을 직접 다시 본 것이고, 분석 문서에만 근거한 것은 "분석"으로 표시했다.
- 기준: HEAD = 로컬 origin/main = `cf1e561f8972f19c72f1417590fca8e69cdb6cde`. `src/recoryn/schema.py` blob은 `d09a86c7…`(분석)이다. 구현 BASE는 root 채택 때 다시 고정한다.
- 근거 결정: `build/g09a-g1u-order-decision.json`(G1U-ORDER-01, 2026-12-22T15:30:09Z). G1U 투영 확장이 P1(public inspector)보다 먼저다. 둘은 같은 schema.py를 쓰므로 직렬이다. G1U의 code 파일은 U2와 겹치지 않으며, 배정표 행만 U2 뒤 문서 commit에 넣는다.

## 1. 목표와 비목표

**목표.** D16 inventory 투영과 private legacy 분류가 구 consent G1U 형태를 인식하게 한다. 그래서 실제 과거 생성 파일 C04가 투영 단계에서 None이 되지 않고, 규범이 지원하는 standalone G1U family가 KNOWN_LEGACY로 분류되게 한다.

**보존.**
- G09a-X-G1U-01~07과 golden `G1U_named_source_target_policy`의 물리 version 구별(S family [0,1], L 계열 [1])
- `old_grant_transferred=false`(old grant 승계 0)
- CONS2 없는 G1U+cost 미지원(`G1U_unsupported_cost_without_CONS2: true`, C:806)
- 기존 22행과 D16~D27의 분류·오류 결과

**비목표.**
- 옛 표 정리, 재동의, target 이행 migration(G1U-01~07의 `explicit_migration_supported` 이행 동작)
- owner/ACK, 동의·금융 권위 부여
- public `inspect_schema`, readonly-WAL
- CONS2 local3·cost meta8·cost-only·Library/security 동거
- 실사용자 파일 업그레이드 성공 주장

KNOWN_LEGACY는 schema 사실이며 migration 허가가 아니다.

## 2. 확인된 사실

**용어**(C:802 기준과 혼합 조사 표기):
- T = trio: `security_execution`, `security_sessions`, `security_local_endpoints`(4열)
- G = `security_grants`(8열, 앞 3열 PK)
- CONS2 = `security.consent` = T + `security_consent_meta` + `security_grants_v2`
- V1 = `security.cost.legacy`, V2 = `security.cost`

| # | 사실 | 근거 |
|---|---|---|
| F1 | **규범과 golden의 G1U는 무타입이다.** golden `legacy_variants.G1U`는 component `security.grants_legacy` v1, 표 `security_grants` 1개, 8열 type `""`, PK provider/endpoint/data_type, 652 B, FP `recoryn-shape-v1:7c59f858…`이다. G09a-X-G1U-01~07도 `"G1U":"UNTYPED8_FIRST3_PK"`다 | `tests/fixtures/g09_schema_v1.json`(직접 parse), C:804, C:1229~1235 |
| F2 | **실제 생성자의 G는 유형 지정이다.** `provider TEXT, endpoint TEXT, data_type TEXT, grant_id TEXT, generation TEXT, epoch INTEGER, expires REAL, allowed INTEGER, PRIMARY KEY(provider,endpoint,data_type)`. src 이력에서 이 DDL은 30703fe에 생겼고 66f0a85(G-P02)에서 없어졌다. **무타입 G DDL은 src 이력에 한 번도 없다.** 시험 `tests/unit/test_consent_scope.py`(66f0a85 이후, :82)의 legacy 모사에만 있다. golden G1U의 출처도 이 fixture다(분석: `manifest-golden-review-r1.md:89`) | `git log -S`(직접), `test_consent_scope.py:79~85`(직접) |
| F3 | **관측 파일.** C04 = T+G(유형 지정), user_version 0(30703fe·9d46b4a, MainWindow prefix before CostLedger). C05 = T+G+V1, 0. 둘 다 지금 투영 None이다. G가 들어간 군집은 20개 중 이 둘뿐이다. L 계열+G와 G1U+CONS2는 관측 0이다 | `build/g09a-legacy-mixed-research/report.md` 조합표 C04/C05(직접) |
| F4 | **거부 지점.** C04는 `security_grants`가 `_IDENTIFIERS`(`schema.py:83~90`, `_CATALOG` DDL에서 파생, catalog에는 `security_grants_v2`만 있음)에 없어 `_tokens`(:130~134)에서 `_invalid()` → `_inv_parse_table` None(:3005~3013) → 투영 None(:3150~3158)이 된다. 무타입 G는 그다음 `_table`:297 `column_type = item.pop()[1]`에서도 빈 cursor로 거부된다(:159~160). :298의 타입 집합도 `{INTEGER, TEXT, REAL, BLOB}`뿐이다 | 행은 직접 확인. 경로는 probe로 재현(분석) |
| F5 | **토큰 `security_grants` 하나만 더하면** C04는 4표, C05는 7표, 유형 지정 G1U+CONS2는 6표로 투영된다. 그 뒤에는 맞는 profile이 없어 legacy 루프의 for-else에서 None(:3746~3752)이 된다. shape·version 읽기는 0이다 | probe(분석, in-memory 토큰 추가, 사본 src) |
| F6 | **C04의 T는 현재 CONS2의 같은 3표와 모델이 같다.** local_endpoints는 30703fe가 3열 CREATE 뒤 ALTER로 `expires REAL NOT NULL DEFAULT 0`을 더한 4열이다 | probe(분석), 혼합 조사 "local-endpoints는 최초 desktop부터 4열"(직접) |
| F7 | **golden 정책 20행.** family {G1U_ONLY, G1U_CONS2, G1U_CONS2_COST1, G1U_CONS2_COST2} × {S [0,1], L/LJ/LC/LJC [1]}, 모두 `old_grant_transferred=false`. 그러나 **family별 정확한 객체 집합과 T 전용 component는 golden에 없다.** G09a-X-G1U-01~07(계획 행, tests 0건)에는 S G1U_ONLY와 G1U_CONS2_COST1 행이 없다 | golden parse(직접), `test_named_legacy_profile_policy` grep 0(직접) |
| F8 | **제품 consent.py는 옛 `security_grants`를 읽지도, 옮기지도, 지우지도 않는다**(참조 0). `ConsentStore._initialize`는 C04를 열면 meta와 grants_v2를 만들고 G를 그대로 둔다. 그 결과가 "유형 지정 G + CONS2"(6표)일 것으로 추정한다(코드 읽기, 업그레이드 실행 관측 0) | grep 0(직접), `consent.py:183~248`(분석) |
| F9 | **기존 시험.** `_D26_HAND["U_DDL"]`(:40360) = C04와 같은 T+유형 지정 G다. LS016 u-only(physical 0)와 LS017 u-cost1(physical 1)은 둘 다 NONE이다(:40377~40378). D27 감사(:52659~52663)는 `_LEGACY_INSPECTION_PROFILES == expected and len == 22`("D27_EXACT_ALL22_POLICY")다. `[:7]`·`[:15]`·`[:18]` prefix 감사도 있다. LS017 준비는 cost_requests의 UNIQUE를 빼고 "C05 source counterpart predates UNIQUE"라고 적는다(:44683~44689). 그러나 실제 C05에는 UNIQUE가 있다(분석: ledger.py 30703fe:45, facts C05 autoindex_2) | 직접(감사·LS 행·주석), 분석(UNIQUE 이력) |
| F10 | **`_CP_COMPONENTS`에 component를 더하면** `len(fixed) != 12` 검사(:2834)가 RuntimeError를 낸다. 그 결과 모든 current 투영이 실패한다. `_CATALOG`에 더하면 public S1 API(`expected_shape_wire`/`component_shape_wire`)가 새 이름을 받아들이게 된다. `_IDENTIFIERS`를 일반적으로 넓히면 D16 `_INV_CORE_RAW` H05~H07(외래 PK 표 None 기대)이 뒤집힐 수 있다 | :2833~2835(직접), :475~477·H05~H07(분석) |

## 3. root 결정이 필요한 사항(채택 조건)

| ID | 질문 | 권고(R) | 다른 선택과 영향 |
|---|---|---|---|
| D28-Q1 | 결속할 G 형태 | **유형 지정 G(F2, 실제 생성 형태)를 명명 legacy 변형으로 추가하는 규범 개정 D28-AM0.** 무타입 G1U는 명명형으로 유지하되 이번에는 지원하지 않는다(투영 None → 제안 fallback UNSUPPORTED). 이유: 실제로 만들어진 적 있는 형태를 분류하고, parser 문법을 넓히지 않는다 | (A) **golden 그대로 무타입만**: parser에 무타입 열 문법이 필요하다(:297). 문법 확장이 component를 가리지 않아 bare-name 변형 전반의 결과가 바뀐다. 실제 유형 지정 C04와 업그레이드 파일은 G 객체가 일치하는데 FP가 달라 **INVALID(손상처럼 분류)**가 된다. 목표와 정면으로 충돌하므로 비권고다. (C) **둘 다**: A의 문법 위험에 행 수 2배. 관측 0인 무타입을 위한 비용이다 |
| D28-Q2 | 유형 지정 G의 규범 기록 방식 | golden(`g09_schema_v1.json`, 정본 sha `8b3611…`)은 **고치지 않는다.** 사례 문서 D28 절에 개정 AM0과 손 wire(golden G1U wire에서 열 type 8개만 F2 값으로 바꾼 것)를 적는다. 시험 손 자료 `_D28_HAND`에 같은 wire를 둔다 | golden을 보완하면 sha 결속 11곳(분석: test_schema_catalog의 :103·:4224·…·:52647)과 golden 검토 이력을 다시 열어야 한다. 정본 data의 단일성을 우선한다면 이 길이고, 파일 1개와 감사가 늘어난다 |
| D28-Q3 | S G1U_ONLY의 객체 집합 | **T + G(4표) = C04.** T 전용 legacy component를 둔다. T는 CONS2 5표 중 3표이고, CONS2 없이 G와 함께 있을 때만 의미가 있다 | G 1표만으로 정의하면 C04가 계속 None이다(관측 형태 미지원). T를 G component에 묶은 4표 bundle로 정의하면 G1U_CONS2(CONS2+G)에서 G를 따로 써야 해 component가 이중이 된다 |
| D28-Q4 | 이번 증분의 family 범위 | **S 4 family만.** G1U_ONLY{T,G}, G1U_CONS2{CONS2,G}, G1U_CONS2_COST1{CONS2,V1,G}, G1U_CONS2_COST2{CONS2,V1,V2,G}, 각 physical (0,1). 기존 22행에 4행을 더해 26행이 된다. **L 계열 16행은 미룬다**(관측 0. security는 관측 이력에서 언제나 별도 파일이다) | golden 20행 전부: 행 +16, 손 모델 L/LJ/LC/LJC × 4 family. 관측 근거가 없는 합성이 대부분이다 |
| D28-Q5 | helper body 변경 허용 | 필요하다(§4). D23~D27의 "끝에 tuple만 추가, helper/body 변경 0"과 "D18 좌표 불변" 전제가 깨진다. 허용 범위를 §4로 한정해 채택한다 | 불허하면 G1U는 이 구조로는 결속할 수 없다. 투영만 바꾸는 후보(토큰만 추가)는 분류 결과 변화가 0이라 목표를 이루지 못한다(F5) |
| D28-Q6 | 업그레이드 형태(G1U+CONS2)의 근거 | 코드 추론(F8)과 golden family로 손 모델을 만든다. 실제 업그레이드 사슬(30703fe 생성 → 현재 ConsentStore 열기)의 관측 조사는 **선택 선행 조사**로 따로 둔다(가벼운 사본 실행, 시험 아님) | 조사를 필수 선행으로 하면 관측 근거가 생기는 대신 일정이 1단계 늘어난다 |

이 표의 권고는 작성자 제안이다. 채택은 root가 하고, 비작성자 범위 검토가 그 전에 반례를 낸다.

## 4. schema.py 변경 지점(권고안 R, 정확 범위)

| ID | 변경 | 이유·경계 |
|---|---|---|
| D28-S1 | legacy 전용 DDL 표(새 상수)에 유형 지정 G와 T 전용 component 2개를 둔다. `_CATALOG`와 `_CP_COMPONENTS`에는 넣지 않는다 | F10: current 12/30 검사, 공개 S1 API, current profile 조립을 그대로 둔다 |
| D28-S2 | `_IDENTIFIERS`에 **정확히 토큰 1개 `security_grants`**를 더한다(legacy DDL에서 파생). 일반 확장은 금지한다 | H05~H07과 다른 미등록 형식의 None 유지(F10). 새 토큰이 1개뿐인지는 분석이 probe로 확인했고, 구현 plan에서 다시 단언한다 |
| D28-S3 | `_inv_parse_table`/`_table`의 문법·타입 집합은 바꾸지 않는다 | 무타입 열은 계속 거부된다(Q1 R) |
| D28-S4 | 투영의 known 집합(:3116)에 G를 포함할지 plan에서 확정한다. G는 PK autoindex 때문에 이미 parse 경로에 들어가므로(F4) known에 넣지 않아도 투영될 수 있다(F5 probe). 넣는다면 legacy 전용 집합으로 한정한다 | current 후보 판정(:2812~2863) 결과 불변을 기존 시험으로 확인한다 |
| D28-S5 | legacy 루프(:3746~3769)가 profile의 component를 `_CP_COMPONENTS`와 legacy 전용 표의 합집합에서 찾게 한다. shape wire는 legacy DDL로 만든다(`_expected` 공개 경로를 쓰지 않는다) | 기존 22행은 같은 component 출처를 쓴다. 새 4행은 legacy component를 포함한다 |
| D28-S6 | `_LEGACY_INSPECTION_PROFILES` 끝에 4 tuple을 더한다. 객체 집합은 26행 전체에서 서로 달라야 한다(F2의 CONS2+G ≠ D26 CONS2) | 루프의 첫 일치 break 의미를 보존한다 |
| D28-S7 | 변경하지 않는 것: D22/current 위임 우선, 예산 선검사와 누적 usage, inventory 2회 읽기, version 1회 읽기, 오류 code 집합, DTO 형태 | D23~D27 결정표 D06·D07과 같다 |

D18 native-memory fixture는 helper body 변경으로 좌표가 바뀔 수 있다. 그러면 지금까지의 "metadata 4값만 재결속"을 넘는다. 실제 범위는 구현 plan에서 old/new 좌표 diff로 고정하고 root가 수락한다(위험 R2).

## 5. 기존 시험 대응과 기대 적응

| ID | 대상 | 처리 |
|---|---|---|
| D28-AM1 | LS016 u-only(U_DDL = C04, physical 0, 현재 NONE) | 같은 ID와 입력을 유지하고 기대를 G1U_ONLY KNOWN_LEGACY 손 DTO로 바꾼다. 원 NONE literal과 `_D26_HAND_SHA256`(:44595)은 역사로 보존하고, D26-AM1·D27-AM1처럼 새 절에서 명시 대체한다 |
| D28-AM2 | D27 exact-22 감사(:52661) | `제품표[:22] == hand22`로 한 곳만 적응한다. 새 D28 감사는 26행 전체를 독립 손 26행과 비교한다. `[:7]`·`[:15]`·`[:18]` 감사는 바뀌지 않는다 |
| 유지 | LS017 u-cost1(physical 1) NONE | CONS2 없는 G1U+cost 미지원이므로 기대가 그대로다. 투영은 이제 성공할 수 있지만 결과는 None이다. trace prefix(shape [], version [])가 바뀌지 않는지 plan에서 확인한다 |
| 기록 | LS017 준비가 실제 C05와 다름(UNIQUE 제거, F9) | 시험은 고치지 않는다. D28 cases 절에 "LS017은 관측 C05의 정확 counterpart가 아니며 결과는 정책상 같은 None"이라고 적는다. 정확 C05 입력은 새 행 GU014가 맡는다 |
| 유지 | D16 `_INV_CORE_RAW` H05~H07, D22 위임 LJ020~024, LS020/021, D23~D27 기능 행 | 기대가 바뀌지 않는다. 바뀌면 구현을 멈추고 보고한다 |

## 6. 최소 경우의 수(권고안 R) — 새 기능 22 + 감사 1

ID 제안: `tests/unit/test_schema_catalog.py::test_private_legacy_g1u[PRIVATE-GU001~022]`, `test_private_legacy_g1u_literal_audit`.

공통 기대: 모든 행은 전체 DTO, None 또는 정확한 예외, 첫 실패, 단계별 SQL과 usage, cursor close, I/O·쓰기 0을 확인한다.

| ID | 입력(기본 physical 0, 정확 객체) | 손 기대 |
|---|---|---|
| GU001 | **실제 30703fe 생성자 산출 C04**(T+G, archive 사본에서 생성, 원 SQL text 보존) | KNOWN_LEGACY G1U_ONLY. T·G 손 FP, AbsentPointer |
| GU002 | GU001과 같은 객체, caller PRAGMA physical 1 | KNOWN_LEGACY(physical 1은 합성 입력으로 표시) |
| GU003~004 | G1U_CONS2(손 DDL: CONS2 5표 + G) physical 0/1 | KNOWN_LEGACY G1U_CONS2 |
| GU005~006 | G1U_CONS2_COST1(CONS2+V1+G) physical 0/1 | KNOWN_LEGACY |
| GU007~008 | G1U_CONS2_COST2(CONS2+V1+V2+G) physical 0/1 | KNOWN_LEGACY |
| GU009 | G1U_ONLY physical 2 | INVALID/SCHEMA_COMPONENT_MISMATCH(shape 뒤 version, D26 LS007 규칙) |
| GU010 | G1U_ONLY physical 3 | UNSUPPORTED/UNSUPPORTED_SCHEMA(LS008 규칙) |
| GU011 | G1U_ONLY에서 G의 열 1개 type만 바꿈(예: `allowed INTEGER`→`TEXT`) | 투영·기술 뒤 G FP 불일치, INVALID, version read 0 |
| GU012 | G1U_ONLY에서 local_endpoints를 3열로 재구성(T FP 불일치) | INVALID, version read 0. local3 자체를 지원한다는 뜻은 아니다 |
| GU013 | **규범 무타입 G** + T | 투영 None(:297) → None, legacy shape/version 0. Q1 R의 결과를 고정한다 |
| GU014 | **정확한 C05**(T+G+V1, UNIQUE 포함) | 정책 미지원으로 None. 투영 성공·profile 불일치 경로이며 shape/version 0 |
| GU015 | T+G+V1+V2(CONS2 없음, G1U-07 대응) | None |
| GU016 | Library(L, physical 1) + T+G | L 계열 미룸(Q4) → None |
| GU017 | G 단독 1표 | None(G1U_ONLY = T+G) |
| GU018 | CONS2에서 `security_consent_meta` 제거 + G | None(부분 CONS2를 정상화하지 않음) |
| GU019/020 | G1U_CONS2_COST2 shape 누적 rows R exact / R−1 | exact KNOWN_LEGACY / 실제 LIMIT → INDETERMINATE, 부족이면 version 0 |
| GU021/022 | 같은 profile, text T exact / T−1 | 같음 |
| 감사1 | 제품 26행과 손 26 literal 정확 비교. 객체 집합 고유성, legacy 전용 component 2개의 DDL과 손 wire 일치, `_IDENTIFIERS` 증분이 `{security_grants}` 하나뿐인지 | 누락·중복 0. D28-AM1·AM2의 old/new 보존 |

- **분모:** PASS 8 / VERSION 2 / SHAPE 2 / MATCH 6 / QUOTA 4 = 22, 감사 1. 고유 ID 23개다. formal G09 분모 증분은 0이다. 기존 적응은 AM1(LS016 기대)과 AM2(D27 감사 1곳)다. 이 수는 설계 제안이며 실행 결과가 아니다.
- **입력 분할 근거:** 인자는 family(4), physical({0,1} 허용, {2,3} 거부 대표), G 형태(유형 지정 / 무타입 / 열 type 변형), T 형태(4열 / 3열), 동거(없음 / L / CONS2 부분)다. 전체 직적은 만들지 않는다(C:802 powerset 금지). 위험 기준으로 다음을 고른다. 양성은 family × 허용 physical 전수(8). 거부 version은 관측 family(G1U_ONLY)에 대표 2개. shape 불일치는 새 component 2개에 각 1개. 경계 None은 규범 정책과 Q1·Q3·Q4 결정이 갈리는 지점마다 1개. 예산은 가장 큰 profile에 exact/−1.
- **반복을 줄인 갈래(기존 의존):** 음수·큰 미래값(LJ010/012, LL006/008), S1 실제 ValueError·close(LD032/033, LS022), 두 번째 inventory의 닫힌 5 code(LJ025~037, LD031), budget 선검사(LD038~042), EMPTY/current 위임(LJ020~024, LS020/021)은 새로 반복하지 않는다. BASE 확정 뒤 node 철자와 실제 결과를 다시 고정한다.
- **선택적 축소(검토자·root 판단):** GU002/004/006/008(physical 1)은 관측이 0인 합성이다. 하나만 남기고 줄일 수 있다. 다만 각 tuple의 `(0, 1)` 오기를 동적으로 잡으려면 4행이 모두 필요하다(D27 LC005~007 축소 때와 같은 판단).

## 7. 독립 oracle과 준비

1. **G 손 wire:** golden `legacy_variants.G1U.expected_wire_utf8`에서 열 type 8개만 F2의 실제 DDL 값으로 바꾼다. FP는 shape wire 계약(C:794)에 따라 시험이 손 wire에서 계산한다. 제품 parser가 계산한 관측 FP(분석의 `33ae4fbb…`)는 기대값 생성에 쓰지 않는다. 교차 확인에만 쓴다.
2. **T 손 wire:** golden `components["security.consent"]`의 손 모델에서 3표만 골라 만든다. FP도 손 wire에서 계산한다.
3. **profile 손 26행:** 기존 22행의 손 literal(`_D27_HAND`)과 새 4행을 채택 정책에서 손으로 옮긴다. 제품 표를 import해 기대를 만들지 않는다.
4. **GU001 준비:** 기존 `build/g09a-legacy-mixed-research/archive-30703fe.tar`와 같은 방식으로, 소유 TEMP에서 30703fe 생성자가 실제로 만든 C04 파일을 쓴다(G 원 SQL text, ALTER로 생긴 local_endpoints 포함). 준비 사본과 실행 BASE를 구분한다. 그 밖의 행은 손 DDL과 정확 재구성으로 만든다. 재구성할 때 index·trigger·FK 복원과 나머지 schema map 불변을 확인한다.
5. **D26·D27 교훈 고정:** 출처 감사(`co_filename`만으로 판단하지 않음), recorder 부재 필드, 기대 정책 충돌(AM)은 코드 전에 plan에서 고정한다. 원 실패는 보존하고 자동 retry 0이다.

## 8. 정확 파일 구성

| 구분 | 파일 | 허용 변화 |
|---|---|---|
| runtime1 | `src/recoryn/schema.py` | §4 D28-S1~S6만 |
| runtime2 | `tests/unit/test_schema_catalog.py` | 새 22+감사1 append, AM1(LS016 기대), AM2(D27 감사 1곳), loader pin 재결속 |
| runtime3 | `tests/fixtures/g09_inventory_native_memory_literals_v1.json` | source/prior metadata 재결속. helper body 변경에 따른 D18 좌표 변화가 있으면 그 diff만(위험 R2) |
| runtime4 | `tests/property/test_management_wire_case_space.py` | 새 23의 선택 함수와 union, 기존 선택 보존 |
| 문서1 | `docs/testing/g09-migration-backup-cases.md` | D28 절 append, 규범 개정 AM0(유형 지정 G 변형, G1U_ONLY 객체 집합, S 4 family 범위), AM1·AM2 대체 기록 |
| 문서2 | `docs/implementation/v1-gap-plan.md` | D28 절 append |
| 문서3 | `docs/reviews/g09a-legacy-g1u-d28-review.md`(신규) | 비작성자 제품 검토 원문 |
| 문서4 | `docs/collaboration/assignments.md` | **이번 commit에서 제외.** U2 뒤 별도 문서 commit에 넣는다(G1U-ORDER-01) |

정확 공개는 runtime 4 + 문서 3 = **7파일**이고, 배정표는 나중 문서 commit이다. Q2에서 golden 보완을 고르면 `tests/fixtures/g09_schema_v1.json`이 더해지고 sha 결속 11곳이 바뀐다.

- **U2와의 중첩:** U2 runtime7과 시험 12에 schema.py, test_schema_catalog, 두 fixture, property 파일은 없다. U2 문서 4에도 g09 cases와 v1-gap-plan은 없다. 겹치는 것은 배정표뿐이다.
- **다른 단위와의 중첩:** PRIV-QTIMER-S3(ui/main.py), GS-P01, TEST-G16S-AUDIT-01과는 파일이 겹치지 않는다. P1(public inspector)은 같은 schema.py이므로 D28 뒤에 재기준한다.

## 9. 위험·선행·변이 후보·미검증

**위험**
- **R1 (Q1 오선택):** 무타입만 결속하면 실제 유형 지정 파일이 INVALID가 된다. 권고안은 이를 피하지만 규범 개정이 필요하다.
- **R2 (D18 좌표·fixture):** helper body 변경으로 native-memory fixture의 좌표 사슬이 metadata 재결속을 넘어 바뀔 수 있다. plan에서 old/new를 고정하고 root가 수락한다.
- **R3 (토큰 확장의 파급):** `_IDENTIFIERS`에 토큰 1개를 더해도 `security_grants`라는 이름을 쓰는 다른 미등록 형식이 이제 투영될 수 있다. 결과는 profile 불일치 None 또는 G FP INVALID다. 새 INVALID 경로가 의도한 것인지 GU011로 고정한다.
- **R4 (업그레이드 형태 근거):** G1U_CONS2 계열의 손 모델은 코드 추론이다(F8). Q6 선택 조사로 보강할 수 있다.
- **R5 (분모):** physical 1 양성 4행은 합성이다(관측 physical은 0뿐).
- **R6 (HEAVY):** 구현 검증의 세 모듈 B 전체(D27 기준 1087) 실행과 정확 tree QA는 현재 메모리 규칙상 HEAVY다. root만 시작한다.

**선행**
- root 채택(Q1~Q6). 그 전에 비작성자 범위 검토(p8 아닌 세션)가 있어야 한다.
- 구현 BASE와 같은 SHA의 CI 고정. TEST-G16S-AUDIT-01이 main에 먼저 들어가면 그 commit 위로 고정한다.
- U2 공개는 배정표 문서 commit에만 선행이다.

**변이 후보(제품 검토자용)**
1. 토큰 `security_grants` 제거 → GU001~008 None
2. 새 4 tuple의 `(0, 1)` → `(0,)` 또는 `(1,)` → 해당 physical 행 FAIL
3. G1U_ONLY tuple 삭제 → GU001/002/009~012 변화
4. CONS2 없는 G1U+cost 행 추가(정책 위반) → GU014/015 FAIL
5. `_IDENTIFIERS` 일반 확장 → H05~H07 FAIL
6. `_table`의 무타입 열 허용 → GU013 FAIL
7. legacy 루프가 legacy component를 무시 → GU001~008 None
8. T component에서 local_endpoints 열 1개 누락 → GU001 INVALID

**미검증**
- 규범 무타입 G1U의 실제 존재(관측 0, F2)
- 업그레이드 사슬 실행(F8)
- golden의 family별 객체 집합에 대한 원 작성자(X00)의 의도. G1U_ONLY = T+G는 이 초안의 해석이다
- probe CONTROL(CONS2 local4)의 KNOWN_LEGACY는 probe 스크립트 결함으로 직렬화가 실패해 확인하지 못했다. 다만 D26 기존 시험이 그 경로를 PASS로 덮는다
- 행 번호는 HEAD `cf1e561` 기준이며 구현 BASE에서 다시 고정한다
