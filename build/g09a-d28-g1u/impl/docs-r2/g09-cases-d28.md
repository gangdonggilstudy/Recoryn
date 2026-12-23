
## G09a D28: 유형 지정 `security_grants`와 standalone G1U family 4형

BASE는 main `4d7b29756915d7a9b3be243be53d34a90f6e2546`(tree `8fe22de2fdb1f48d370123bb6e7e66c8b2b1a08c`)다. D28이 고치는 기존 6파일과 golden `tests/fixtures/g09_schema_v1.json`은 fb6c500과 4d7b297에서 같은 git blob이며, 이 문서와 v1 gap plan은 D27 공개 `cf1e561` 뒤 바뀌지 않았다. D16 inventory 투영과 private legacy 분류가 구 consent의 G1U 형태를 인식하게 하고, private legacy 표를 22행에서 26행으로 넓힌다. 바로 아래 첫 하위 절 D28-AM0은 append 전용 규범 개정이다. root 봉인 G09a-D28-AM0-SEAL(2026-12-22T19:03:50Z, 봉인 기록 `dc052c30…`)이 채택한 단독 파일 7904B, raw SHA256 `571511678825716bd51196ffebf5223d012f14d73a67ca42939c560ee67cadbb`의 bytes를 접두나 수정 없이 옮겼다. 이 절의 다른 하위 절은 D28-AM0을 가리키거나 적용할 뿐 개정하지 않는다.

### D28-AM0(규범 개정, append 전용): 관측된 유형 지정 `security_grants`와 standalone G1U family 4개

이 개정은 "G09 잔여 a 코어 유효 규범 조립안" §2.2 "static shape와 명명 profile"의 명명형 단락(무타입8열/앞3PK G1U)과 G1U B안 단락, 같은 조립안 §10.2의 `G09a-X-G1U-01`~`G09a-X-G1U-07` 행, versioned golden `tests/fixtures/g09_schema_v1.json`을 고치지 않는다. 다음 내용을 더할 뿐이다. 이 개정에서 "trio 3표"는 `security_execution`, `security_sessions`, `security_local_endpoints`(4열)를 뜻한다.

1. **변형 key `G1U_TYPED8_FIRST3_PK`.**
   - 표 `security_grants`의 이름, 열 이름과 순서, PK(provider, endpoint, data_type)는 명명 G1U와 같다. 열 type만 commit `30703fe`의 `src/recoryn/security/consent.py`(blob `be085f2c7b2900c0adc3991b81d51b3a1b3e2ffc`) 65~77행 생성 DDL을 따른다: `provider TEXT, endpoint TEXT, data_type TEXT, grant_id TEXT, generation TEXT, epoch INTEGER, expires REAL, allowed INTEGER, PRIMARY KEY(provider,endpoint,data_type)`.
   - 명명 G1U(무타입, golden `legacy_variants.G1U`)는 명명형으로 남고, 이 개정에서는 지원하지 않는다(inventory 투영 None).
2. **component `security.grants_legacy` v1.** golden `legacy_variants.G1U`와 같은 이름과 version이다. `legacy_variants.CONS2_LOCAL3`처럼 FP로 변형을 구별한다.
   - 손 wire는 golden G1U 손 모델에서 열 type 8개만 1항의 값으로 바꾼 것이다. 직렬화와 FP는 §2.2 첫 단락(shape wire 계약)을 따른다.
   - 690 B, FP `recoryn-shape-v1:33ae4fbba32d45ccd075176e5444e9729cdf1a84d4d6fdcba6e8bba218664bc8`:

```text
{"component":"security.grants_legacy","format":"recoryn-shape-v1","objects":[{"autoincrement":false,"autoindexes":[["pk",[["provider","ASC","BINARY"],["endpoint","ASC","BINARY"],["data_type","ASC","BINARY"]]]],"checks":[],"columns":[["provider","TEXT",false,null,1,0,"BINARY"],["endpoint","TEXT",false,null,2,0,"BINARY"],["data_type","TEXT",false,null,3,0,"BINARY"],["grant_id","TEXT",false,null,0,0,"BINARY"],["generation","TEXT",false,null,0,0,"BINARY"],["epoch","INTEGER",false,null,0,0,"BINARY"],["expires","REAL",false,null,0,0,"BINARY"],["allowed","INTEGER",false,null,0,0,"BINARY"]],"foreign_keys":[],"kind":"table","name":"security_grants","rowid":true,"strict":false}],"version":1}
```

3. **component `security.consent.legacy` v1.** golden `components["security.consent"]` 손 모델의 trio 3표 객체를 바꾸지 않고 담는다.
   - `security_local_endpoints`는 30703fe 생성자의 결과와 같다. 생성자는 이 표를 3열로 만든 뒤, 같은 blob 78~85행에서 열을 탐지하고 `ALTER TABLE security_local_endpoints ADD COLUMN expires REAL NOT NULL DEFAULT 0`으로 4열을 만든다.
   - 1047 B, FP `recoryn-shape-v1:3510b4e79e42aca1c3c58cd517b3a0894bf0bb3eb2feff9cf6ad1dac114794f0`:

```text
{"component":"security.consent.legacy","format":"recoryn-shape-v1","objects":[{"autoincrement":false,"autoindexes":[],"checks":[],"columns":[["id","INTEGER",false,null,1,0,"BINARY"],["generation","TEXT",false,null,0,0,"BINARY"]],"foreign_keys":[],"kind":"table","name":"security_execution","rowid":true,"strict":false},{"autoincrement":false,"autoindexes":[["pk",[["endpoint","ASC","BINARY"]]]],"checks":[],"columns":[["endpoint","TEXT",false,null,1,0,"BINARY"],["generation","TEXT",false,null,0,0,"BINARY"],["model_digest","TEXT",false,null,0,0,"BINARY"],["expires","REAL",true,[["n","0"]],0,0,"BINARY"]],"foreign_keys":[],"kind":"table","name":"security_local_endpoints","rowid":true,"strict":false},{"autoincrement":false,"autoindexes":[["pk",[["session_id","ASC","BINARY"]]]],"checks":[],"columns":[["session_id","TEXT",false,null,1,0,"BINARY"],["generation","INTEGER",false,null,0,0,"BINARY"],["revoked","INTEGER",false,null,0,0,"BINARY"]],"foreign_keys":[],"kind":"table","name":"security_sessions","rowid":true,"strict":false}],"version":1}
```

4. **profile 4개.** 모두 physical (0, 1)이고 component는 이름순이다. golden `G1U_named_source_target_policy`의 S family physical `[0, 1]`을 따른다.

| profile_id | component | golden family / target | role(G1U B안 단락) |
|---|---|---|---|
| `LEGACY_SECURITY_G1U_TYPED_ONLY` | `security.consent.legacy`, `security.grants_legacy` | `G1U_ONLY` / `F2_S_CONS` | consent1-legacy |
| `LEGACY_SECURITY_G1U_TYPED_CONS2_LOCAL4` | `security.consent`, `security.grants_legacy` | `G1U_CONS2` / `F2_S_CONS` | consent |
| `LEGACY_SECURITY_G1U_TYPED_CONS2_LOCAL4_COST1` | `security.consent`, `security.cost.legacy`, `security.grants_legacy` | `G1U_CONS2_COST1` / `F2_S_CONS_COST1` | consent, cost |
| `LEGACY_SECURITY_G1U_TYPED_CONS2_LOCAL4_COST2_META9` | `security.consent`, `security.cost`, `security.cost.legacy`, `security.grants_legacy` | `G1U_CONS2_COST2` / `F2_S_CONS_COST2` | consent, cost |

   target 열은 golden의 대응을 옮겨 적은 것일 뿐이며, 이 개정은 이행하지 않는다. L/LJ/LC/LJC 계열 16 family는 이 개정 밖이다.
5. **비권위.** 이 개정은 schema 분류 사실만 정한다.
   - KNOWN_LEGACY/MIGRATION_REQUIRED는 이행 실행, owner/ACK, 동의·금융·삭제 권위를 허가하지 않는다. old grant도 승계하지 않는다(`old_grant_transferred=false` 불변).
   - 4항의 role 열은 G1U B안 단락을 옮겨 적은 것이다. `DatasetLayout`/`RolePath`, 검증된 physical role map, 제품의 role 집합을 만들거나 바꾸지 않는다.
6. **공개 S1 영향.** `expected_shape_wire`의 입력과 출력은 바뀌지 않는다.
   - `security_grants`가 S1 등록 식별자에 하나 더해진다. 그래서 `component_shape_wire`와 private inventory 투영에서 이 표를 참조하는 객체가 ValueError 대신 기술 가능해진다. 이는 어떤 catalog component와도 FP가 일치한다는 뜻이 아니다. 추가 식별자는 이 하나뿐이다.
   - `security.grants_legacy`와 `security.consent.legacy`는 카탈로그, current 12 component, target 30 profile, 공개 S1 component 어디에도 속하지 않는다. 공개 S1 호출에 이 이름을 주면 지금처럼 ValueError다.
7. **formal 행.** §10.2의 `G09a-X-G1U-01`~`G09a-X-G1U-07` 입력(`"G1U":"UNTYPED8_FIRST3_PK"`)과 기대는 바꾸지 않는다. 이 개정은 그 이행 동작을 구현하지 않는다. 대응은 다음과 같다.

| formal 행 | 이 개정의 대응 |
|---|---|
| `G09a-X-G1U-01`~`04`(L/LJ/LC/LJC_G1U_ONLY, physical 1) | 대응 없음(L 계열 밖) |
| `G09a-X-G1U-05`(STANDALONE_G1U_CONS2, physical 0) | 분류 전제만: `LEGACY_SECURITY_G1U_TYPED_CONS2_LOCAL4`(유형 지정 `security_grants`) |
| `G09a-X-G1U-06`(STANDALONE_G1U_CONS2_COST2_VALID_WITNESS, physical 0) | 분류 전제만: `LEGACY_SECURITY_G1U_TYPED_CONS2_LOCAL4_COST2_META9` |
| `G09a-X-G1U-07`(STANDALONE_G1U_COST2_NO_CONS2, 미지원) | 대응 profile 없음(None) |

   golden S family 중 `G1U_ONLY`와 `G1U_CONS2_COST1`은 formal 행이 없다.
8. **해석과 근거의 한계.**
   - "G1U_ONLY = trio 3표 + `security_grants`"는 이 개정의 해석이다. golden은 family별 객체 집합을 정하지 않으며, 원 규범 작성 의도는 확인하지 않았다.
   - 관측된 생성 파일은 `G1U_ONLY` 형태(commit 30703fe·9d46b4a, user_version 0)뿐이다.
   - `G1U_CONS2` 계열 3 family는 규범 명명과 코드 추론에 근거하며 관측은 0이다. 코드 추론의 근거: commit fb6c500의 `src/recoryn/security/consent.py`(blob `6c4c77826693af6e63864180d8eae06f9d12918a`) `ConsentStore._initialize`는 옛 `security_grants`를 읽지도 지우지도 않고 consent 표만 더한다. 그래서 업그레이드 호환이나 실사용자 지원을 주장하지 않는다.
   - CONS2 없는 G1U+cost는 G1U B안 단락대로 계속 미지원이다. 30703fe·9d46b4a에서 완료된 security 파일(trio 3표 + `security_grants` + `security.cost.legacy`)도 여기에 포함된다.

### 범위·채택·역할

root는 범위 r1에 대한 판정 G09a-D28-DECISIONS-R1(2026-12-22T17:54:09Z, `84ab7bbf…`)에서 Q1~Q6를 권고대로 채택했다. 조건은 네 가지다. 규범 변경은 root가 hash로 봉인하는 append 전용 개정이다. golden은 고치지 않고 개정이 변형 key, component 이름·version·FP, profile_id 4개를 손으로 고정한다. trio 3표 component를 범위에서 확정한다. D18 native 메모리 좌표는 강한 제약이다. 범위 r2 `e08938ee…`는 이 조건과 root 지정 독립 평가 `2d97cf08…`의 사실 정정 6건, 기능 2행 보완을 반영했다. r2 비작성자 재검토 `ece1b817…`은 범위 본문을 모두 CLOSED로 판정했고 AM0 봉인만 막았다(CHANGES_REQUESTED, S2 1/S3 9). 범위 r3 `cf3acdb6…`는 AM0을 단독 파일로 분리하고 문구 정정을 반영했다. 비작성자 재확인 `4a31536c…`가 SEAL_READY로 판정한 뒤 root가 봉인했다.

이 단위는 schema 분류만 다룬다. 비권위는 D28-AM0 5항, 해석과 근거의 한계는 8항이 정본이다. 옛 표 정리, 재동의, target 이행(`test_named_legacy_profile_policy`), 무타입 G1U 지원, L 계열 16 family, CONS2 local3·cost meta8·cost-only·Library/security 동거, public inspector·readonly-WAL, 실사용자 업그레이드 성공 주장은 범위 밖이다.

역할은 root 배정 r8을 따른다. 구현 작성자는 rcy-claude-pb(w5:pB)다. 비작성자 제품 검토와 단일 span 변이 10개는 rcy-claude-pa(w5:pA)가 맡는다. 범위 r3 §12의 "구현 pA, 제품 검토 pB" 문구는 이 배정으로 대체됐다. 세 모듈 B 1112의 LF/CRLF 실행과 정확 tree QA는 HEAVY이므로 root가 시작한다.

### 분류·준비·변경 제약

새 component·profile·허용 physical은 D28-AM0 1~4항, 공개 S1 영향은 6항이 정본이다. 분류 순서는 D23~D27과 같다. D22 `_inspect_schema_facts`가 None이 아니면 그 결과를 그대로 반환한다. None일 때만 두 번째 inventory → logical 객체 전체 exact match(첫 일치) → 실제 bounded S1과 고정 FP → 행별 physical 순서로 진행한다. legacy 루프는 profile의 component를 catalog component와 legacy 전용 component를 합친 집합에서 찾는다. legacy component의 기대 shape는 legacy 전용 생성기로 만든다. **component 읽기와 ComponentFact 순서는 profile tuple의 이름순이다(catalog와 legacy 병합).** 후보 감사가 26 profile 모두에서 이 순서를 단언한다. FP 불일치는 version보다 먼저 INVALID/SCHEMA_COMPONENT_MISMATCH다. physical 2와 음수는 INVALID, 3 이상은 UNSUPPORTED/UNSUPPORTED_SCHEMA다. 투영이나 catalog가 맞지 않으면 None이고, S1 ValueError는 원 객체 그대로 전파한다. 닫힌 오류 5 code, 예산 선검사, 누적 usage, inventory 2회와 version 1회 읽기, DTO 형태는 바뀌지 않는다. 두 inventory의 일관성은 caller의 안정 view 전제이며, 새 원자 snapshot을 인증하지 않는다.

후보 감사(`test_private_legacy_g1u_literal_audit`)는 `security.grants_legacy`와 `security.consent.legacy` 두 이름에 대해 공개 `expected_shape_wire`와 `component_shape_wire`가 모두 ValueError("Unsupported component shape")를 내는지 단언한다. 이것이 D28-AM0 6항의 시험 대응이다. 같은 감사는 S1 등록 식별자에서 catalog DDL 단어를 뺀 차가 손 literal `{"security_grants"}`와 같은지도 확인한다. 무타입 `security_grants`는 `_table` 문법이 그대로이므로 투영에서 거부된다. 이 거부는 GU014가 고정한다.

준비는 다음과 같다.
- **GU001(C04):** commit 30703fe `src/recoryn/security/consent.py` blob `be085f2c7b2900c0adc3991b81d51b3a1b3e2ffc`의 65~77행 executescript와 78~85행 열 탐지·조건부 ALTER를 출처와 함께 시험 literal로 동결한다. 이 literal은 소유 TEMP DB에서 실행한다. 86~89행 INSERT는 schema와 무관해 생략하고, 그 사실을 literal 옆에 적었다.
- **GU015(정확한 C05):** GU001에 같은 commit `src/recoryn/security/ledger.py` blob `5eb103cfa37b93e1045b2a557fff45866775bf8b`의 38~47행 executescript(UNIQUE 포함)를 더한다. CI checkout이 과거 commit을 읽지 않도록 모두 literal로 둔다.
- **CONS2 결합 family:** D26 준비(실제 ConsentStore·CostLedger 생성 뒤 golden 밖 객체 제거) 위에 같은 C04 literal을 재생한다. `IF NOT EXISTS` 때문에 `security_grants`만 새로 생긴다.
- **GU020:** CONS2, `g09.management` DDL, 손 registry 2행(`F2_S_CONS`), NORMAL pointer를 두고 user_version을 2로 맞춘다.
- **physical 1:** caller PRAGMA로 만든 합성 입력이다.

손 oracle은 작성자가 표준 라이브러리만으로 만들었고 제품과 SQLite는 쓰지 않았다. 생성 규칙은 D26 26행과 D27 17행의 손 prefix를 모두 재현한 뒤에 D28에 적용했다. legacy component wire와 FP는 D28-AM0 2·3항과 같다. QUOTA 기준인 `…_COST2_META9`의 shape 누적은 64 query, 행 261, text 30567B다. component별로는 `security.consent` 72/7873, `security.cost` 100/8513, `security.cost.legacy` 48/7294, `security.grants_legacy` 41/6887이다. 행 1부족은 마지막 `schema_version` 행에서, text 1부족은 그 header에서 LIMIT에 걸린다. 표준 sqlite3로 교차 확인한 64 query가 모두 일치했지만 이는 oracle이 아니다. 코드 작성 전에 pre-code seal `d2bb5c1c…`이 plan `a267b506…`와 hand-oracle `4ebe98de…`을 봉인했다. 제품 usage 관측, 이진 탐색, 제품 상수 import로 기대값을 만들지 않았다.

D23~D27과 달리 D28은 legacy helper body를 바꾼다(Q5). 대신 D18 native 메모리 좌표를 바꾸지 않는다.
- 좌표 범위 앞의 편집은 S1 등록 식별자 식의 닫는 줄 하나다. 줄 수를 지키는 inline 토큰 추가뿐이다.
- 투영의 `known` 집합과 `_inv_parse_table`·`_table` 문법은 그대로다.
- legacy 전용 component 표, 기대 생성기, 새 tuple 4개는 좌표 범위 뒤에 둔다.
- version 판정 블록(INVALID fallback 포함)은 byte 동일이다.
- native fixture는 source/prior metadata 4값만 다시 결속한다.

### 경우의 수

신규 node는 `tests/unit/test_schema_catalog.py::test_private_legacy_g1u[PRIVATE-GU001]`~`[PRIVATE-GU024]`와 `test_private_legacy_g1u_literal_audit`다. 모든 기능 행은 손 기대와 비교한다. 비교 항목은 전체 DTO, None 또는 정확한 예외, 첫 실패, 단계별 SQL·usage, cursor close, I/O·쓰기 0이다. 손 prefix는 d22 / 두 번째 inventory / shape / version 읽기 수다.

| family | 새 기능 수·ID | 입력(physical 기본 0) | 손 기대 / prefix |
| --- | --- | --- | --- |
| PASS | 8·GU001~008 | GU001 C04 SQL 재생과 GU002 physical 1, GU003/004 CONS2+`security_grants`, GU005/006 +V1, GU007/008 +V1+V2(각 physical 0/1) | D28-AM0 4항 profile의 정확한 KNOWN_LEGACY/MIGRATION_REQUIRED DTO와 AbsentPointer ABSENT. prefix는 16/15/21/1, 22/21/29/1, 31/30/44/1, 44/43/64/1 |
| VERSION | 2·GU009~010 | `LEGACY_SECURITY_G1U_TYPED_ONLY` 형태, physical 2/3 | 2는 INVALID/SCHEMA_COMPONENT_MISMATCH, 3은 UNSUPPORTED/UNSUPPORTED_SCHEMA(D26 LS007/008 규칙). 16/15/21/1 |
| SHAPE | 3·GU011~013 | GU011: TYPED_ONLY의 `security_grants` 비-key 열 `allowed INTEGER`→`TEXT`. GU012: TYPED_ONLY의 `security_local_endpoints.model_digest`→`TEXT COLLATE NOCASE`. GU013: CONS2+`security_grants`에서 `security_grants` 비-key type 1개 변경 | 해당 component FP 불일치 → INVALID, version 읽기 0. 16/15/21/0, 16/15/14/0, 22/21/29/0. GU013은 `security.consent` FP를 통과한 뒤 `security.grants_legacy` FP에서 걸린다 |
| MATCH | 7·GU014~020 | GU014 무타입 `security_grants`+trio 3표. GU015 정확한 C05. GU016 trio 3표+`security_grants`+V1+V2(CONS2 없음). GU017 Library(physical 1)+C04. GU018 `security_grants` 단독. GU019 `security_consent_meta`를 뺀 CONS2+`security_grants`. GU020 유효 current `F2_S_CONS`+`security_grants`(physical 2) | 모두 None, legacy shape·version 읽기 0. 16/15/0/0, 25/24/0/0, 38/37/0/0, 28/27/0/0, 8/7/0/0, 20/19/0/0, 27/26/0/0. GU014는 투영 거부, GU015~019는 투영 뒤 profile 불일치다. GU020은 CURRENT가 아니다. current 후보는 객체 집합이 정확히 같지 않아 성립하지 않고, legacy 26행에는 `g09.management`를 포함한 행이 없다 |
| QUOTA | 4·GU021~024 | `…_COST2_META9` physical 0의 shape 누적 행 exact/1부족(GU021/022), text exact/1부족(GU023/024) | exact는 KNOWN_LEGACY, 44/43/64/1. 1부족은 실제 LIMIT/INDETERMINATE, 44/43/64/0 |

별도 감사 1행은 제품 26행을 독립 손 26 literal과 정확히 비교한다. 확인 항목은 다음과 같다.
- 객체 집합이 서로 다르다.
- legacy component 2개의 손 wire와 FP가 맞는다.
- 공개 S1이 두 legacy 이름을 거부한다.
- 26 profile의 component 읽기 순서가 맞다.
- S1 식별자 증분이 하나뿐이다.
- D28-AM1·AM2의 원본과 대체본이 함께 보존된다.

PASS 8 / VERSION 2 / SHAPE 3 / MATCH 7 / QUOTA 4 = **기능 24 + 감사 1 = 고유 25**다. 세 모듈 B는 1087 + 25 = **1112**다. formal G09 증분은 0이다. AM1·AM2는 node를 늘리지 않는다. 이 수들은 설계 수이며 실행 결과가 아니다.

분할 인자는 다음 여섯이다. 직적 전수는 만들지 않는다(§2.2의 powerset 금지).
- family 4개
- physical: 허용 {0,1} 전수, 거부 대표 {2,3}
- `security_grants` 형태: 유형 지정 / 무타입 / 비-key type 변이
- trio 3표 형태: 정상 / 중립 collation 변이
- profile 성격: legacy 전용 / catalog 혼합
- 동거: 없음 / Library / 부분 CONS2 / current+`g09.management`

physical 1 양성 4행은 합성이지만 tuple별 (0,1) 오기를 동적으로 잡으려고 유지한다. 다음 갈래는 기존 node에 기대어 반복하지 않는다.
- S1 ValueError·close: LD032/033, LS022
- 두 번째 inventory의 닫힌 5 code: LJ025~037, LD031
- budget 선검사: LD038~042
- EMPTY/current 위임: LJ020~024, LS020/021
- 음수·미래 physical: LJ010/012, LL006/008. version 판정 블록이 byte 동일이고 이 node들이 실제 PASS여야 생략할 수 있다.

### D28-AM1·AM2: 기존 기대와 감사의 명시 적응

D28-AM1과 AM2는 범위 r3 §7 표가 정의한다. r2 비작성자 재검토가 범위 본문을 CLOSED로 판정했다. D26-AM1과 달리 **별도 채택 hash는 없다.**

**D28-AM1은 D26 절 MATCH 행 "U/C05 … None" 가운데 U인 `PRIVATE-LS016`의 None 기대를 대체한다.** D26 원문과 원 None literal은 당시 미지원 상태의 이력으로 보존하고 소급해 고치지 않는다. LS016의 입력은 `_D26_HAND`의 U DDL이며, C04와 같은 trio 3표+`security_grants`에 physical 0이다. 같은 ID·입력·분모를 유지하고 **기대만** 바꾼다. skip, 입력 교체, 분모 추가가 아니다.

| 같은 기존 ID | D26 원 기대 | D28 유효 기대 | 손 prefix d22 / inventory2 / shape / version |
| --- | --- | --- | --- |
| PRIVATE-LS016(u-only, physical 0) | None | `LEGACY_SECURITY_G1U_TYPED_ONLY` KNOWN_LEGACY/MIGRATION_REQUIRED 손 DTO(D28-AM0 2·3항 FP, AbsentPointer ABSENT) | 16/15/0/0 → 16/15/21/1 |

새 손 기대는 별도 literal로 두었다. 기존 `_D26_HAND`(`3f08ee49…`)와 그 SHA256 literal은 역사 자료로 그대로 남겼다. 기존 시험에서 non-v2 `security_grants`가 나오는 곳은 LS016·LS017의 config와 trace뿐이다. 그래서 유효 None 가운데 새 profile과 겹치는 행은 LS016 하나다.

**D28-AM2는 D27 감사의 제품표 전체 22행 비교 한 곳만 `[:22]` prefix 비교로 바꾼다.** D24 `[:7]`, D25 `[:15]`, D26 `[:18]` 비교와 기존 손 22 literal, 다른 단언은 그대로다. 새 D28 감사가 26행 전체를 독립 손 26과 정확히 대조하므로 prefix 밖 정책을 놓치지 않는다. 기능 불변과 감사 비교 적응을 한데 묶어 "모두 무수정"이라고 쓰지 않는다.

`PRIVATE-LS017`(u-cost1, physical 0)은 기대 None을 유지한다. 행 tuple의 `1`은 profile index COST1이다. CONS2 없는 G1U+cost가 미지원이기 때문이다(D28-AM0 8항). 투영은 이제 성공할 수 있지만 inventory가 같고 shape·version 읽기가 0이라 trace도 그대로임을 손으로 다시 확인했다. LS017 준비는 UNIQUE를 뺀 형태여서 관측 C05와 정확히 대응하지 않는다. 결과는 정책상 같은 None이다. 정확한 C05는 GU015가 맡는다.

### formal 대응과 후속 관측

formal `G09a-X-G1U-01`~`07` 대응은 D28-AM0 7항이 정본이다. 시험에서 이 대응의 분류 전제를 고정하는 행은 GU003(X-G1U-05), GU007(X-G1U-06), GU016(X-G1U-07), GU017(X-G1U-01~04 쪽 L 계열 None)이다. `test_named_legacy_profile_policy`의 이행 동작은 구현하지 않았다.

- **C05:** 30703fe·9d46b4a에서 완료된 보안 파일 C05는 D28 뒤에도 미지원(None)이다(D28-AM0 8항). 지원하려면 별도 규범 결정이 필요하다. G09a 후속으로 기록한다.
- **P1 재기준:** 보류된 public inspector 범위안(P1)은 G1U를 UNSUPPORTED로 적고 있다. 유형 지정 S family가 KNOWN_LEGACY가 되므로 P1은 D28 뒤 이 문구를 다시 기준한다. 두 단위는 같은 `src/recoryn/schema.py`를 바꾸므로 직렬로 진행한다.
- **순서 대체:** [v1 gap plan](../implementation/v1-gap-plan.md) D27 절의 원 후속 순서(public inspector → G1U)는 root 결정 G1U-ORDER-01이 대체했다. 이 사실은 그 문서의 D28 절에 적는다.
- **배정표:** D28 행은 U2 공개 뒤 별도 문서 commit에 넣는다(G1U-ORDER-01). 배정표는 U2 공개 spec에 들어 있어 D28 정확 7파일에서 빠진다.
- **미검증 관찰:** 유형 지정 `security_grants` + CONS2 local3이 None임을 고정하는 행은 없다. 25행 설계 밖이다.

### 작성자 게이트 결과(비작성자 검토 전)

작성자 게이트(비작성자 검토 전) 결과는 다음과 같다. 대상은 최종 후보 r4이고, BASE 4d7b297의 raw git blob 472개에 후보 4파일을 덮은 새 사본에서 각 1회 실행했다. 실행 기록은 `build/g09a-d28-g1u/impl/runs/*-r4`에 있다.
- **새 25 node:** LF 25/25, CRLF 25/25 PASS.
- **영향 55 node:** LF 55/55 PASS. D26 LS001~026과 감사, D27 LC 1·2·3·4·8~20과 감사, D25 LD017~020·LD030, native-memory 4, property 범위 시험이다.
- **감사 4계열 전체 199 node:** LF 199/199 PASS(desktop·library·jobs·profile shape).
- **정적 3종:** ruff check, ruff format(239 files), mypy(100 files) PASS.
- **세 모듈 수집:** property·schema·API 세 모듈은 실행 없이 수집만 했고 1112 node다(신규 25 포함). 실행은 아래 HEAVY gate다.
- **native-memory 좌표:**
  - BASE 3390행 이전에서 달라진 줄은 90행의 토큰 1개뿐이다.
  - 좌표 코드는 같다.
  - fixture는 leaf 4개만 바뀌었다.
  - version 블록은 BASE 3771~3787과 후보 3776~3792의 내용이 같다.
  - 이 대조는 r3 후보에서 했다. r4의 source와 fixture는 r3와 bytes가 같고, 두 BASE의 해당 blob도 같다.
- **자기 변이 5개:** M1, M2, M7, M9, M10 모두 단언 실패로 KILLED였다(r4 사본).
  - M1: 23행과 감사
  - M2: GU002와 감사
  - M7: MATCH를 뺀 17행
  - M9: GU013만
  - M10: GU020만

작성 중 실패와 정정도 원본으로 남겼다.
- 후보 r1은 ruff B007로 실패했다.
- 후보 r2는 공개 S1 거부 단언을 넣기 전 상태였다.
- 후보 r3는 fb6c500 BASE에서 위와 같은 게이트를 모두 통과했다. r4는 범위 r3 §9의 읽기 순서 조항을 26 profile 전체에서 확인하는 감사 단언 하나를 더하고, BASE를 4d7b297로 다시 결속했다. 바뀐 후보 파일은 시험 파일 하나다. r1~r3는 `history/`에 보존했다.
- 영향 실행 r1에서 감사 4건이 FAIL했다. 계열 전체를 요구하는 감사를 일부만 골라 실행한 선택 오류였다. 그래서 계열 전체 199 실행으로 대체했다.

이 실패들을 PASS로 소급하지 않으며 자동 retry는 0이다. 이 결과는 작성자 단독 결과이며 비작성자 승인이 아니다.

### 미검증·남은 gate

다음은 이 절 작성 시점에 끝나지 않았다.
- 비작성자 제품 검토와 단일 span 변이 10개(pA). 원문은 공개 때 `docs/reviews/`에 싣는다.
- 세 모듈 B 1112 LF/CRLF 실행과 정확 7 tree QA(root HEAVY)
- full·coverage7·offline wheel·실제 3.11·새 CI와 공개
- `security.consent.legacy` FP의 독립 제품 측 대조
- X00의 G1U_ONLY 원 의도
- CONS2 결합 3 family의 실제 업그레이드 관측과 physical 1 실제 파일
- 유형 지정 `security_grants` + CONS2 local3 None
- 실사용자 DB와 장치

작성자 게이트의 PASS를 이 gate들의 완료로 넓혀 읽지 않는다.
