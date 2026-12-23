## G09a D28: 유형 지정 G1U 표 변형과 security G1U S family 4형

### 범위·채택·BASE

BASE는 main `fb6c500b7e314ba69c5c583af98741c73f3930ba`(tree `ed86588eee37c96f7efd8c198019ae9ea56ff7cc`)다. D27 공개 `cf1e561f8972f19c72f1417590fca8e69cdb6cde` 뒤의 시험 commit 1개이며, D28 대상 7파일과 golden `tests/fixtures/g09_schema_v1.json`은 두 commit에서 같다. U2가 먼저 공개되면 그 commit으로 BASE를 다시 고정한다. <!-- BASE CI TBD --> 이번 문서 초안 작성자는 원격 조회나 제품/시험 실행을 하지 않았다.

D16 inventory 투영과 private legacy 분류가 구 consent의 G1U 형태를 인식하게 한다. 대상은 두 가지다. 하나는 30703fe·9d46b4a의 consent 생성자가 만든 C04다. C04는 `security_execution`, `security_sessions`, `security_local_endpoints`(4열) 세 표와 열 type이 지정된 `security_grants`(8열, 앞3열 PK)로 이루어지며 관측 physical은0이다. 다른 하나는 규범 §2.2 G1U B안 단락이 지원하는 standalone S family 4개다. 기존 private legacy 표22행 끝에 4행을 더해 **22→26행**으로 만든다. 새4행은 모두 physical0/1이며 기존22행의 값과 physical 정책은 바꾸지 않는다.

**KNOWN_LEGACY/MIGRATION_REQUIRED는 schema 사실이며 이행 허가가 아니다.** 옛 표 정리·재동의·target 이행 migration(`test_named_legacy_profile_policy`의 이행 동작)·owner/ACK·동의/금융/삭제 권위·old grant 승계는 이 단위에서 만들지 않는다. 무타입 G1U 지원, L 계열 G1U 16 family, CONS2 local3·cost meta8·cost-only·Library/security 동거, CONS2 없는 G1U+cost, public inspector·readonly-WAL, 실사용자 업그레이드 성공 주장도 범위 밖이다.

root는 범위 r1에 대한 판정 G09a-D28-DECISIONS-R1(2026-12-22T17:54:09Z)에서 Q1~Q6를 권고대로 채택했다. 조건은 네 가지다. (1) 규범 변경은 root가 hash로 명시 채택해 봉인하는 append 전용 개정 AM0이다. (2) golden은 고치지 않는다. AM0이 변형 key, component 이름·version·FP, profile_id 4개를 손으로 고정한다(CONS2_LOCAL3 선례). (3) consent 세 표 component의 이름·version·FP를 범위에서 확정한다. (4) D18 native 메모리 좌표는 강한 제약이다. 범위 r2 `e08938ee…`(p8)는 이 조건과 root 지정 독립 평가 `2d97cf08…`의 사실 정정6건, 기능2행 보완을 반영했다. 비작성자 r2 재검토는 범위 본문을 수용했다. 다만 AM0 문구 정정과 단독 봉인 파일을 요구했다(CHANGES_REQUESTED, S2 1/S3 9). <!-- AM0 adoption record and re-review hash TBD --> AM0 봉인 hash가 채택 기록에 남기 전에는 code를 쓰지 않는다.

### G09a-D28-AM0: 유형 지정 G1U 표 변형(봉인 원문)

아래 AM0은 root가 raw SHA256으로 채택한 단독 파일의 bytes를 접두나 수정 없이 옮긴 것이다. 문서 검토는 그 bytes가 이 절의 부분 문자열인지 기계적으로 확인한다. AM0은 append 전용이다. 규범 §2.2의 legacy 명명형 단락과 G1U B안 단락, 유효 규범 조립안 §10.2의 `G09a-X-G1U-01`~`07` 행, golden 원문은 고치지 않는다. 이 절의 다른 문장은 AM0을 요약하거나 적용할 뿐 개정하지 않는다.

<!-- AM0 sealed bytes go here verbatim (root-adopted sha256 TBD) -->

### profile·분류·비권위

| golden `source_named_family` | 새 profile_id | 이름순 component 집합 | 허용 physical | 근거 형태 | golden target(이행은 D28 밖) |
| --- | --- | --- | --- | --- | --- |
| `G1U_ONLY` | `LEGACY_SECURITY_G1U_TYPED_ONLY` | security.consent.legacy, security.grants_legacy | `(0,1)` | C04 관측(physical0) | `F2_S_CONS` |
| `G1U_CONS2` | `LEGACY_SECURITY_G1U_TYPED_CONS2_LOCAL4` | security.consent, security.grants_legacy | `(0,1)` | 규범 명명+코드 추론, 관측0 | `F2_S_CONS` |
| `G1U_CONS2_COST1` | `LEGACY_SECURITY_G1U_TYPED_CONS2_LOCAL4_COST1` | security.consent, security.cost.legacy, security.grants_legacy | `(0,1)` | 규범 명명+코드 추론, 관측0 | `F2_S_CONS_COST1` |
| `G1U_CONS2_COST2` | `LEGACY_SECURITY_G1U_TYPED_CONS2_LOCAL4_COST2_META9` | security.consent, security.cost, security.cost.legacy, security.grants_legacy | `(0,1)` | 규범 명명+코드 추론, 관측0 | `F2_S_CONS_COST2` |

이 표는 AM0의 profile literal을 요약한다. 허용 physical `(0,1)`은 golden `G1U_named_source_target_policy`의 S family 4개가 모두 `[0,1]`인 데서 온다. L 계열 family는 `[1]`이며 이번 범위 밖이다. 관측 physical은 C04의0뿐이고 **physical1은 caller PRAGMA로 만든 규범상 합성 입력**이다. CONS2와 결합한 3 family는 consent 생성자가 옛 `security_grants`를 남긴다는 코드 추론과 규범 명명에 근거한다. 실제 업그레이드 파일의 관측은0이며 업그레이드 호환·실사용 지원을 주장하지 않는다. "G1U_ONLY = consent 세 표+`security_grants`"는 범위 작성자의 해석이다. golden은 family별 정확한 객체 집합을 정하지 않으며 X00의 원 의도는 미검증이다.

`security.grants_legacy` v1은 그대로 쓰고, 열 type이 지정된 변형은 FP로 구별한다. CONS2_LOCAL3이 같은 component·version 안에서 FP로 구별되는 선례를 따른다. 유형 지정 손 wire는 690B `33ae4fbb…`이며 golden 무타입 G1U의 652B `7c59f858…`와 다르다. consent 세 표 component `security.consent.legacy` v1은 golden `security.consent` 손 모델의 세 표 객체를 그대로 담으며 1047B `3510b4e7…`다. 이 component는 CONS2 없이 유형 지정 `security_grants`와 함께 있을 때만 쓰인다. FP 전문은 AM0이 정본이다. 두 legacy component는 `_CATALOG`·current12·target30·공개 S1 component가 아니다. `_CATALOG`, `_CP_COMPONENTS`, catalog expected 생성은 바뀌지 않는다. 무타입 `security_grants`(golden `legacy_variants.G1U`)는 명명형으로 남지만 D28에서는 지원하지 않는다. 투영 단계에서 거부되어 None이다.

S1 등록 식별자(`_IDENTIFIERS`)에는 토큰 `security_grants` 하나만 더한다. 공개 `expected_shape_wire`는 catalog DDL만 parse하므로 입출력이 그대로다. 실제 DB DDL을 읽는 `component_shape_wire`와 private inventory에서는 `security_grants`를 참조하는 객체가 ValueError 대신 기술 가능해질 뿐이다. 이것은 catalog FP 일치가 아니다. 다른 식별자의 일반 확장은 금지이며 감사가 증분을 이 토큰 하나로 고정한다. 이 토큰 때문에 `security_grants`를 참조하는 다른 미등록 형식은 투영 None 대신 profile 불일치 None이나 FP 불일치 INVALID로 바뀔 수 있다. GU011·GU013과 감사가 이 경계를 고정한다.

D22 `_inspect_schema_facts`가 None이 아니면 같은 결과를 즉시 반환한다. true EMPTY나 current INVALID/UNSUPPORTED/INDETERMINATE를 legacy로 우회하지 않는다. None일 때만 두 번째 inventory→logical 객체 전체 exact match(첫 일치)→실제 bounded S1/고정 FP→행별 physical 순서다. legacy 루프는 profile의 component를 catalog component와 legacy 전용 component의 합집합에서 찾고, legacy component의 shape wire는 legacy expected로 만든다. **component 읽기와 ComponentFact 순서는 이름순이다.** 새4행에서는 catalog 이름순 뒤 legacy 이름순과 같으며, 손 trace도 이 순서로 합산한다. 새4행의0/1은 KNOWN_LEGACY/MIGRATION_REQUIRED·정확 profile·이름순 ComponentFact·AbsentPointer("ABSENT")다. FP 불일치는 version보다 먼저 INVALID/SCHEMA_COMPONENT_MISMATCH다. physical2/음수는 INVALID, 3 이상은 UNSUPPORTED/UNSUPPORTED_SCHEMA다. 투영/catalog 불일치는 None, S1 ValueError는 원 객체 전파다. 닫힌 오류5code, 예산 선검사, 누적 usage, inventory2회·version1회 읽기, DTO 형태는 D23~D27과 같다.

AM0과 이 절은 schema 분류 사실만 정한다. KNOWN_LEGACY/MIGRATION_REQUIRED는 이행 실행, owner/ACK, 동의·금융·삭제 권위, old grant 승계를 허가하지 않으며 `old_grant_transferred=false`는 불변이다. role 대응(G1U-only는 consent1-legacy, CONS2 결합은 consent)은 규범 §2.2 G1U B안 단락의 전사다. RolePath나 검증된 physical role map(golden `G1U_split_map_requires_explicit_verified_physical_role_map: true`)을 만들거나 바꾸지 않는다. 규범 §2.2의 "schema 사실만으로 입장0"을 유지한다. 두 inventory의 일관성은 caller의 안정 view 전제이며 새 원자 snapshot 인증이 아니다.

### 준비·손 oracle·변경 제약

GU001은 C04를 SQL 재생으로 만든다. 30703fe(`30703feeb8b109dcfbf5093df58c964076e43ae9`)의 `src/recoryn/security/consent.py` blob `be085f2c7b2900c0adc3991b81d51b3a1b3e2ffc`에서 두 부분을 동결 literal로 옮긴다. schema executescript 원문, 그리고 `security_local_endpoints`의 `expires` 열 탐지 뒤 조건부 ALTER다. literal에는 commit·blob·범위 출처를 함께 적고 소유 TEMP DB에서 실행한다. 9d46b4a의 같은 파일도 같은 blob이다. 원문의 `security_execution` 행 INSERT는 schema와 무관해 생략하며, 그 사실을 literal 옆에 적는다. GU015는 여기에 같은 commit의 `src/recoryn/security/ledger.py` blob `5eb103cfa37b93e1045b2a557fff45866775bf8b` schema executescript(UNIQUE 포함)를 더한 정확 C05다. CI checkout에서 과거 commit을 읽지 않도록 모두 literal로 동결한다. 나머지 입력 DDL은 golden 손 모델에서 만든 DDL과 유형 지정 `security_grants` literal이다.

손 FP는 규범 §2.2 첫 단락의 shape wire 계약을 따른다. 직렬화는 sort_keys·compact·ensure_ascii=False·allow_nan=False이고, FP=`recoryn-shape-v1:`+SHA256(wire UTF-8)이다. 먼저 이 방법이 golden `legacy_variants.G1U`(652B `7c59f858…`)와 `components["security.consent"]`(2837B `6a9f50c4…`)의 wire를 byte 그대로 재현함을 확인했다. 유형 지정 `security_grants` wire는 golden G1U 손 모델에서 8열의 type 칸만 30703fe 값으로 바꿨다. 나머지 칸(explicit_notnull, default, pk 순번, hidden, BINARY, autoindex, rowid, strict)은 그대로다. `security.consent.legacy` wire는 golden `security.consent` 손 모델의 세 표 객체를 바꾸지 않고 version1로 감쌌다. 제품 parser·catalog·enum·observed FP로 expected를 만들지 않았다. 분석 probe가 제품 parser로 관측한 유형 지정 FP는 손 값과 같았다. 이것은 교차 확인일 뿐 oracle이 아니다. `security.consent.legacy`는 구현 전 제품 측 대조가 없다.

단계별 SQL은 d22 / 두 번째 inventory / legacy shape / version(U) 순서다. 각 SQL의 반환 행은 golden 손 모델과 동결 DDL에서 손으로 만든 PRAGMA 응답 모델(table_info·index_list·index_xinfo·foreign_key_list 등)로 정한다. 예산 소모는 query 수·행 수·UTF-8 text bytes를 기존 charge 규칙으로 손 합산한다. 선례는 D26 57 query·행214·text 22612B, D27 75 query·행321·text 43673B다. QUOTA 경계는 `…_COST2_META9` shape 누적에서 component별 reset으로는 가려지는 누적 양수 값으로 고른다. exact와 1부족을 모두 두고, 첫 부족 query·charge·fetch 여부·close·뒤 읽기0도 손으로 고정한다. 손 예산 값은 코드 전 plan에 봉인한다. <!-- QUOTA hand budget TBD (plan seal) --> 제품 usage 관측·이진 탐색·제품 상수 import로 기대값을 만들지 않는다. 불일치하면 oracle을 바꾸지 않고 준비 오류나 제품 결함으로 보고한다.

D23~D27과 달리 D28은 legacy helper body를 바꾼다. Q5 채택에 따른 변경이며 대상은 legacy 루프의 component 조회와 legacy shape wire 생성이다. 대신 **D18 native 메모리 좌표 불변이 강한 제약이다.** D18 좌표 범위(project·read_rows·stamp·collector) 앞의 편집은 하나뿐이다. S1 등록 식별자 식에 토큰을 더하는 줄 수 보존 inline 편집이다. 투영의 `known` 집합과 `_inv_parse_table`·`_table`의 문법·type 집합은 바꾸지 않는다. 유형 지정 `security_grants`는 PK autoindex 때문에 기존 implicit 경로로 이미 parse 단계에 들어간다. legacy 전용 component 표, expected 생성기, 새 tuple4개는 좌표 범위 뒤에 둔다. version 판정 블록(INVALID fallback 포함)은 byte 동일이다. 이 제약이 지켜지면 native fixture 변경은 D26·D27처럼 source/prior metadata 4값에 그친다. 불가능하다고 판명되면 code를 멈추고 root가 좌표 표류 수락을 다시 결정한다.

### 경우의 수

신규 node는 `tests/unit/test_schema_catalog.py::test_private_legacy_g1u[PRIVATE-GU001]`~`[PRIVATE-GU024]`와 `test_private_legacy_g1u_literal_audit`다(제안 철자이며 BASE 확정 뒤 다시 고정한다). 모든 기능 행은 손 기대와 비교한다. 비교 대상은 전체 DTO, None 또는 정확 예외, 첫 실패, 단계별 SQL·usage, cursor close, I/O·쓰기0이다.

| family | 새 기능 수·ID | 입력(physical 기본0) | 손 기대/경계 |
| --- | --- | --- | --- |
| PASS | 8·GU001~008 | GU001 C04 SQL 재생, GU002 GU001+physical1(합성). GU003/004 CONS2+유형 지정 `security_grants`, GU005/006 +V1, GU007/008 +V1+V2, 각 physical0/1 | 4 profile×physical0/1 정확 DTO. KNOWN_LEGACY/MIGRATION_REQUIRED, legacy component 손 FP, AbsentPointer ABSENT |
| VERSION | 2·GU009~010 | `LEGACY_SECURITY_G1U_TYPED_ONLY` 형태의 physical2/3 | 2는 INVALID/SCHEMA_COMPONENT_MISMATCH, 3은 UNSUPPORTED/UNSUPPORTED_SCHEMA(D26 LS007/008 규칙) |
| SHAPE | 3·GU011~013 | GU011 TYPED_ONLY의 `security_grants` 비-key 열 type 1개(`allowed INTEGER`→`TEXT`). GU012 TYPED_ONLY의 `security_local_endpoints.model_digest TEXT`→`TEXT COLLATE NOCASE`(LS009 방식, local3 미사용). GU013 CONS2+유형 지정 `security_grants`에서 `security_grants` 비-key 열 type 1개 | 실제 투영/S1 뒤 해당 component 고정 FP mismatch→INVALID, version 읽기0. GU013은 `security.consent` FP 통과 뒤 `security.grants_legacy` FP 불일치이며, 혼합 profile에서만 legacy FP 비교를 건너뛰는 변이를 잡는 유일한 행이다 |
| MATCH | 7·GU014~020 | GU014 무타입 `security_grants`+consent 세 표. GU015 정확 C05 재생. GU016 consent 세 표+유형 지정+V1+V2(CONS2 없음). GU017 Library(physical1)+consent 세 표+유형 지정. GU018 유형 지정 `security_grants` 단독. GU019 `security_consent_meta`를 뺀 부분 CONS2+유형 지정. GU020 유효 current `F2_S_CONS`(CONS2+`g09.management`+registry 행, physical2)+유형 지정 | 모두 None, legacy shape·version 읽기0. GU014는 투영 거부(무타입). GU015~019는 투영 성공 뒤 profile 불일치다. GU020은 **CURRENT가 아니다.** current 후보는 객체 집합 exact 불일치로 성립하지 않고, legacy26행에는 `g09.management`를 포함한 행이 없다. current 후보가 `security_grants`를 무시하는 fail-open 변이를 잡는다 |
| QUOTA | 4·GU021~024 | `…_COST2_META9` physical0의 shape 누적 rows exact/1부족(GU021/022), text bytes exact/1부족(GU023/024) | exact는 KNOWN_LEGACY·version 읽기1, 1부족은 실제 LIMIT/INDETERMINATE·version 읽기0 |

별도 감사1은 제품26행을 독립 손26 literal과 정확 비교한다. 객체 집합 고유성, legacy component 2개의 손 wire·FP 일치를 확인한다. S1 등록 식별자에서 catalog DDL의 단어를 뺀 차가 손 literal `{"security_grants"}`와 같은지도 확인한다. D28-AM1·AM2의 old/new 보존도 감사한다.

**기능24(PASS8/VERSION2/SHAPE3/MATCH7/QUOTA4, N24/P0)+감사1=고유 선택25**이며 formal G09 분모 증분0이다. 세 모듈 B는 1087+25=**1112**, D23~D28 계열은 148+25=173이다. 두 수는 서로 다른 선택 집합이다. AM1·AM2는 node를 늘리지 않는다. 모두 설계 수이며 실행 결과가 아니다.

분할 인자는 family(4), physical(허용 {0,1} 전수, 거부 대표 {2,3}), `security_grants` 형태(유형 지정/무타입/비-key type 변이), consent 세 표 형태(정상/중립 collation 변이), profile 성격(legacy 전용/catalog 혼합), 동거(없음/Library/부분 CONS2/current+`g09.management`)다. 직적 전수는 만들지 않는다(규범 §2.2의 powerset 금지). 양성은 family×허용 physical 전수다. physical1 양성4행은 합성이지만 tuple별 (0,1) 오기를 동적으로 잡기 위해 유지한다. SHAPE는 새 legacy component 2개와 혼합 profile 1개다. MATCH는 규범 정책, Q1·Q3·Q4 결정, current fail-open 경계마다 1개다. QUOTA는 가장 큰 profile의 exact/1부족이다.

반복을 줄인 갈래는 기존 node에 기댄다. S1 ValueError·close는 LD032/033·LS022, 두 번째 inventory의 닫힌 5code는 LJ025~037·LD031, budget 선검사는 LD038~042, EMPTY/current 위임은 LJ020~024·LS020/021이다. 음수·미래 physical(LJ010/012, LL006/008)은 version 판정 블록이 byte 동일이고 이 node들이 실제 PASS일 때만 생략할 수 있다. 깨지면 행을 다시 더한다. H05~H07, LJ020~024, LS020/021, D23~D27의 다른 기능 행의 결과가 바뀌면 구현을 멈추고 보고한다.

### D28-AM1·AM2: 기존 기대와 감사의 명시 적응

**D28-AM1은 D26 절 MATCH 행 "U/C05 … None" 가운데 U인 `PRIVATE-LS016`의 None 기대를 대체한다.** D26 원문과 원 None literal은 당시 미지원 상태의 이력으로 보존하고 소급 수정하지 않는다. LS016의 입력은 `_D26_HAND`의 U DDL, 곧 consent 세 표+유형 지정 `security_grants`(C04와 같은 형태)이며 physical0이다. 같은 ID·입력·분모를 유지하고 **기대만** 새 지원 정책에 맞춰 바꾼다. skip·입력 교체·분모 추가가 아니다. <!-- AM1 adoption record TBD -->

| 같은 기존 ID | D26 원 기대 | D28 유효 기대 | 실제 d22 / inventory2 / shape / version 읽기 수 |
| --- | --- | --- | --- |
| PRIVATE-LS016(u-only, physical0) | None, legacy shape·version 읽기0 | `LEGACY_SECURITY_G1U_TYPED_ONLY` KNOWN_LEGACY/MIGRATION_REQUIRED 손 DTO(`security.consent.legacy`·`security.grants_legacy` 손 FP, AbsentPointer ABSENT) | <!-- AM1 trace TBD --> |

새 손 기대는 별도 literal로 둔다. 기존 `_D26_HAND`와 그 SHA256은 역사 자료로 보존한다. 비-v2 `security_grants`가 기존 시험에 나오는 곳은 LS016·LS017의 config와 trace뿐이다. 따라서 유효 None 가운데 새 profile과 겹치는 행은 LS016 하나다.

**D28-AM2는 D27 감사의 제품표 전체22 비교 한 곳만 `[:22]` prefix 비교로 적응한다.** D24 `[:7]`·D25 `[:15]`·D26 `[:18]` 비교와 기존 손22 literal·다른 단언은 불변이다. 새 D28 감사가 26행 전체를 독립 손26과 정확 대조하므로 prefix 밖 정책을 놓치지 않는다. 기능 불변과 감사 비교 적응을 섞어 모두 무수정이라고 표현하지 않는다.

`PRIVATE-LS017`(u-cost1, physical0)은 기대 None을 유지한다. 행 tuple의 `1`은 physical이 아니라 profile index COST1이다. CONS2 없는 G1U+cost는 규범 §2.2 G1U B안 단락과 golden `G1U_unsupported_cost_without_CONS2: true`에 따라 미지원이다. D28 뒤에는 투영이 성공할 수 있으므로 phase prefix가 바뀌지 않는지 plan에서 손으로 다시 고정한다. LS017 준비는 UNIQUE를 제거한 형태라 관측 C05의 정확 counterpart가 아니며, 결과는 정책상 같은 None이다. 정확 C05는 GU015가 맡는다.

### formal G09a-X-G1U-01~07 대응

| formal 행 | D28 대응 |
| --- | --- |
| X-G1U-01~04(`L/LJ/LC/LJC_G1U_ONLY`, physical1) | 미룸. D28 분류 대상이 아니다. GU017이 Library+consent 세 표+유형 지정 `security_grants`의 None을 고정한다 |
| X-G1U-05(`STANDALONE_G1U_CONS2`, physical0) | 유형 지정 변형에 한해 분류 전제를 GU003이 고정한다. formal 입력 `UNTYPED8_FIRST3_PK`는 D28에서도 투영 None(GU014와 같은 무타입 거부)이므로 이 행의 분류 전제는 충족되지 않는다. 이행 기대와 함께 D28 밖이다 |
| X-G1U-06(`STANDALONE_G1U_CONS2_COST2_VALID_WITNESS`, physical0) | 같은 한정으로 GU007이 유형 지정 변형의 분류 전제를 고정한다. 무타입 입력, witness 유효성, 이행 기대는 D28 밖이다 |
| X-G1U-07(`STANDALONE_G1U_COST2_NO_CONS2`, physical0, 미지원) | GU016이 유형 지정 형태의 None을 고정한다 |
| 이행 동작(`explicit_migration_supported`, target, old grant 0) | D28 구현0. `test_named_legacy_profile_policy`는 여전히 없다 |

formal 행의 입력(`"G1U":"UNTYPED8_FIRST3_PK"`)과 기대는 바꾸지 않는다. golden S family 중 `G1U_ONLY`와 `G1U_CONS2_COST1`은 formal 행이 없다. D28은 GU001/002와 GU005/006으로 분류만 다룬다.

### 후속 관측

- 30703fe/9d46b4a의 완료된 보안 파일 C05(consent 세 표+유형 지정 `security_grants`+V1)는 **D28 뒤에도 규범상 미지원(None)**이다. 지원하려면 별도 규범 결정이 필요하다. G09a 후속으로 기록하며 D28에서 다루지 않는다.
- 보류된 public inspector 범위안(P1)에는 G1U를 UNSUPPORTED로 적은 문구가 있다. 유형 지정 S family가 KNOWN_LEGACY가 되므로 P1은 D28 뒤 이 문구를 재기준한다. 두 단위는 같은 `src/recoryn/schema.py`를 바꾸므로 직렬이다.
- [v1 gap plan](../implementation/v1-gap-plan.md) D27 절의 원 후속 순서(public inspector→G1U)는 root 결정 G1U-ORDER-01이 대체했다. 대체 사실은 그 문서의 D28 절에 적는다.
- 배정표의 D28 행은 U2 공개 뒤 별도 문서 commit에 넣는다(G1U-ORDER-01). 배정표는 U2 공개 spec에 포함되어 있어 D28 정확 파일에서 빠진다.
- L 계열 G1U 16 family, 무타입 G1U, G1U+CONS2 local3, X00의 G1U_ONLY 원 의도는 별도 결정 대상이다.

### 실행 결과

<!-- RESULTS TBD -->

### 미검증·남은 gate

이 절은 설계와 범위 채택 상태를 기록한다. 다음은 작성 시점에 확인되지 않았다.

- AM0 봉인 hash와 문서 내 부분 문자열 일치
- `security.consent.legacy` FP의 제품 측 대조(구현 전 component 없음)
- GU020의 실행 trace(기대 None은 비작성자 재검토의 정적 코드 읽기로 확인했고 실행 trace는 plan에서 손으로 고정한다)
- X00의 G1U_ONLY 원 의도, CONS2 결합 3 family의 실제 업그레이드 관측, physical1 실제 파일
- node 철자와 BASE 확정 뒤의 좌표
- 정확7 tree full·coverage7·offline wheel·실3.11·새CI/공개, 실사용자 DB/장치
