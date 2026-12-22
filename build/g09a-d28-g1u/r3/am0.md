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
