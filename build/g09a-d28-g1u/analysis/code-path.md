# G09a-D28-G1U 코드 경로 분석 (하위 에이전트 산출, 범위 초안 입력용)

- 작성: rcy-claude-p8(w5:p8)의 하위 에이전트. 최종 범위 문서는 상위 세션이 쓴다. 이 문서는 근거 자료이며 승인이나 결정이 아니다.
- 기준: HEAD `cf1e561`. `src/recoryn/schema.py` 작업 트리 blob = HEAD blob = 사본(`build/gs-p01-reaudit/work/tree/src/recoryn/schema.py`) blob = `d09a86c7979fc28732232ebbe93862bb029d9d62`(git ls-tree/hash-object로 확인). 그래서 아래 행 번호는 저장소 원본과 사본에 똑같이 맞다.
- 표기: **확인**은 코드를 읽거나 probe로 직접 본 것이다. **추정**은 추론이다.
- probe 산출물(같은 폴더): `probe_d28_g1u.py`, `probe-output.json`, `probe-stdout.txt`.

## 0. 핵심 결론

1. **C04(유형 지정)의 거부 지점은 (a) 하나뿐이다(확인).**
   - `_tokens`의 `schema.py:131-134`에서 거부된다. `security_grants`가 `_IDENTIFIERS`(`schema.py:83-90`, `_CATALOG` DDL에서 파생)에 없어서다. catalog에는 `security_grants_v2`만 있고, 정규식이 이를 한 단어로 읽기 때문이다.
   - 이 표는 PK autoindex가 있어서 `schema.py:3150-3156`에서 파싱에 들어간다. `_inv_parse_table`(`schema.py:3009-3012`)이 ValueError를 None으로 바꾸고, 투영은 `schema.py:3157-3158`에서 None이 된다.
   - probe로 `security_grants` 토큰 하나만 in-memory로 더하면 C04와 C05의 투영이 성공한다. 남은 장애는 (c)뿐이다. 논리 객체 집합이 어떤 profile과도 맞지 않아 `schema.py:3751-3752`에서 None이 된다.
2. **규범 무타입 G1U는 (a) 다음에 (b)에서도 거부된다(확인).**
   - 토큰을 더해도 `_table`의 `schema.py:297`(`column_type = item.pop()[1]`)이 빈 cursor를 `pop`한다. 그래서 `schema.py:159-160`에서 `raise`된다.
   - `schema.py:298-299`의 타입 집합 검사까지는 가지 않는다. 열 이름 뒤에 토큰이 없기 때문이다.
3. **(d)는 원인이 아니다(확인).**
   - C04의 security_execution, security_sessions, security_local_endpoints는 현재 `security.consent`의 해당 표 모델과 dict가 같다(probe `equals_current_security_consent_object: true`, false 0건).
   - local_endpoints는 **4열**이다. 30703fe 생성자가 3열 CREATE 뒤에 ALTER로 `expires REAL NOT NULL DEFAULT 0`을 더한다. 저장된 SQL도 4열이다.
   - 다만 C04에는 `security_consent_meta`와 `security_grants_v2`가 없다. 그래서 `security.consent` component 전체로는 맞지 않는다. 이는 (c)의 일부다.
4. **golden G1U는 무타입 1표 component다(확인).**
   - component는 `security.grants_legacy` v1, 표는 `security_grants` 하나다. 8열의 type은 모두 `""`, PK 순서는 provider/endpoint/data_type = 1/2/3이다. FP는 `7c59f858…`, 652B다.
   - 출처는 시험 fixture `tests/unit/test_consent_scope.py:79-85`다(`build/g09a-prep/manifest-golden-review-r1.md:89`의 "과거 전체 배포물 인증 아님").
   - 유형 지정 C04 표는 열 타입만 다르고 나머지는 모두 같다(probe 확인). 제품 parser로 같은 component 이름의 wire를 만들면 FP는 `33ae4fbb…`로 golden과 다르다. 이 값은 관찰값일 뿐이며 oracle로 쓰지 않는다.
5. **trio의 소속은 golden에 정의되어 있지 않다(확인).**
   - golden에는 trio(execution/sessions/local_endpoints)만 담은 component가 없다.
   - "G1U_ONLY" family의 객체 집합도 golden에 정의되어 있지 않다. map20은 family 이름, 물리 version, target만 준다.
   - 실제 C04는 G1U와 "CONS2 5표 중 3표"를 함께 가진다.
6. **C05는 규범상 미지원이다(확인).**
   - `docs/testing/g09-migration-backup-cases.md:806`이 "CONS2 없는 G1U+cost는 미지원"이라고 정한다. golden도 `G1U_unsupported_cost_without_CONS2: true`이고, map20에 G1U+COST(무CONS2) family가 없다.
7. **consent.py는 옛 `security_grants`를 읽지도, 이전하지도, 정리하지도 않는다(확인).**
   - 그래서 무타입인지 유형 지정인지에 대한 가정이 없다.
   - 현재 `ConsentStore._initialize`는 C04 파일을 열면 consent_meta와 grants_v2를 더하고 옛 표를 그대로 둔다. 그러면 파일이 "유형 지정 G1U+CONS2(6표)"가 된다(코드 읽기 확인, 실제 업그레이드 사슬 관측은 0).
   - 이것이 규범 G1U_CONS2(G09a-X-G1U-05)의 현실 형태로 추정된다.

## 1. 투영 경로 추적과 거부 지점

### 1.1 호출 사슬(확인)

`_inspect_schema_with_legacy_jobs`(`schema.py:3725`)의 흐름은 다음과 같다.

1. `_inspect_schema_facts`(`3737`)를 부른다.
2. `_inspect_current_candidate`(`3702`)를 거쳐 `_collect_registry_facts`(`3583`)에 들어간다.
3. `_collect_profile_shape_facts`(`3486`)가 `_collect_supplied_inventory`(`3439`)를 부른다. 투영이 None이면 `3440-3441`에서 None을 돌려준다. 그러면 `3487-3488`에서 None, `3705-3706`에서 None, `3740`에서도 previous가 None이 된다.
4. 다시 `_collect_supplied_inventory`(`3743`)를 부른다. 투영이 None이면 `3744-3745`에서 None을 돌려준다.
5. 투영이 성공하면 `_LEGACY_INSPECTION_PROFILES` 루프(`3746-3750`)에 들어간다. 맞는 profile이 없으면 `3751-3752`에서 None이다.
6. 맞으면 component마다 `_component_shape_wire_read`와 고정 FP를 비교한다(`3763-3769`). 다르면 INVALID/SCHEMA_COMPONENT_MISMATCH다.

`_collect_supplied_inventory`(`3319`)는 PRAGMA 증거를 모두 수집한 뒤 `_project_supplied_inventory`(`3390`에서 호출, 정의 `3110`)를 부른다. 그래서 읽기 trace는 투영 성공 여부와 관계없이 같다(D26 prefix26의 d22/inventory2 trace가 `index_xinfo("sqlite_autoindex_security_grants_1")`까지 포함하는 것과 일치한다).

`_project_supplied_inventory`의 표 루프(`3144-3159`)는 다음과 같다.
- `implicit`(`3150`)은 pk/u autoindex다. `null_schema`(`3151-3153`)는 sql이 NULL인 index 행이다.
- `3155`: 이름이 `known`(`3116`, `_CP_COMPONENTS`에서 파생)에 있거나, implicit이나 null_schema가 있으면 `_inv_parse_table`을 부른다.
- `security_grants`는 known에 없다. 그러나 `PRIMARY KEY(provider,endpoint,data_type)`의 `sqlite_autoindex_security_grants_1`이 있어서 **파싱 대상이 된다**.

### 1.2 C04 유형 지정(30703fe와 9d46b4a의 실제 DDL)

실제 DDL의 출처는 `git show 30703fe:src/recoryn/security/consent.py:66-85`다. 9d46b4a에서도 consent.py는 바뀌지 않았다(`git log -- consent.py`가 30703fe→66f0a85→234dd31).

```
CREATE TABLE IF NOT EXISTS security_grants(
    provider TEXT, endpoint TEXT, data_type TEXT, grant_id TEXT,
    generation TEXT, epoch INTEGER, expires REAL, allowed INTEGER,
    PRIMARY KEY(provider,endpoint,data_type));
```

판정(확인, probe baseline):
- **(a) 미등록 식별자: 해당.** 거부 frame은 `_objects:450 → _tokens:134`다.
- (b) 열 타입 검사: 해당 없음. TEXT, INTEGER, REAL만 쓴다. 토큰을 패치하면 `_objects`와 `_inv_columns_match`를 통과한다.
- (c) profile 매칭 실패: 투영이 None이라 baseline에서는 도달하지 않는다. 토큰을 패치하면 다음 장애가 된다. 논리 객체 `{security_execution, security_grants, security_local_endpoints, security_sessions}`에 맞는 profile이 없다. 그래서 candidate는 None이고(`_current_profile_candidate`, `2814`), legacy 루프는 `3752`에서 None이다.
- (d) trio shape 불일치: 해당 없음(1.4).

C05(C04+cost V1, UNIQUE 포함)도 같다. baseline에서는 `_tokens:134`, 패치하면 7표 투영 뒤 `3752`에서 None이다.

### 1.3 규범 무타입 G1U(`test_consent_scope.py:82` 형태)

`CREATE TABLE security_grants(provider,endpoint,data_type,grant_id,generation,epoch,expires,allowed,PRIMARY KEY(provider,endpoint,data_type))`

판정(확인, probe):
- **(a) 해당.** baseline은 `_tokens:134`에서 거부된다.
- **(b) 해당.** 토큰을 패치하면 `_objects:464 → _table:297 → _Cursor.pop:160`에서 거부된다. 거부 원인은 "타입 토큰 부재"다. `298`의 타입 집합 검사보다 앞이다.

이 결과는 다음 세 경우에서 같았다: 표 하나만 있을 때, trio를 더했을 때, trio+CONS2를 더했을 때.

### 1.4 C04 나머지 세 표와 현재 `security.consent` 비교(확인)

| 표 | C04 저장 SQL(probe sqlite_schema) | 현재 catalog(`schema.py:68-69`) | 모델 dict 동일 |
|---|---|---|---|
| security_execution | `id INTEGER PRIMARY KEY, generation TEXT` | 같음 | true |
| security_sessions | `session_id TEXT PRIMARY KEY, generation INTEGER, revoked INTEGER` | 같음 | true |
| security_local_endpoints | 3열 CREATE 뒤 ALTER로 `…model_digest TEXT, expires REAL NOT NULL DEFAULT 0)`, **4열** | 4열 | true |

- `build/g09a-legacy-mixed-research/facts.json`의 C04 columns에서도 local_endpoints는 4열이다(`expires REAL notnull=1 dflt "0"`). 해당 위치는 154940-154990행이다.
- local3 가능성(추정): 30703fe는 `executescript("BEGIN IMMEDIATE; … COMMIT;")` 뒤에 별도 ALTER를 실행한다(git show 30703fe consent.py 66-85). 그 사이에 중단되면 G1U+trio(local3)가 생길 수 있다. 관측은 0이다. 현재 consent.py는 BEGIN IMMEDIATE(`consent.py:159`)부터 COMMIT(`173`)까지 한 트랜잭션에서 ALTER(`165-168`)를 하므로 원자적이다.

### 1.5 판정 요약

| 입력 | (a) 식별자 | (b) 열 타입 | (c) profile 매칭 | (d) trio shape |
|---|---|---|---|---|
| C04 유형 지정 | **거부** `schema.py:131-134` | 통과 | 다음 장애 `3751-3752` | 동일(원인 아님) |
| C05 유형 지정 | **거부** 같은 곳 | 통과 | 다음 장애 `3751-3752`(규범상 미지원) | 동일 |
| 무타입 G1U(단독/trio/trio+CONS2) | **거부** 같은 곳 | **거부** `297→160` | 미도달 | trio 동일 |
| 유형 지정 G1U+CONS2(업그레이드 모사) | **거부** 같은 곳 | 통과 | 다음 장애 `3751-3752` | 동일 |

## 2. golden G1U(`tests/fixtures/g09_schema_v1.json`)

모든 값은 확인한 것이다. 그중 golden 파일을 읽을 때 한 번 `python -I`로 JSON을 parse했다(8절 참고).

- 위치: `legacy_variants.G1U`(6779행~). `legacy_variants`의 키는 `CONS2_LOCAL3`, `COST2_META8`, `G1U` 3개다.
  - hand model은 `{"component":"security.grants_legacy","format":"recoryn-shape-v1","version":1,"objects":[table security_grants]}`이다.
  - 열은 `[provider,"",false,null,1,0,BINARY]`, `[endpoint,…,2]`, `[data_type,…,3]`, 그리고 grant_id/generation/epoch/expires/allowed(모두 type `""`, pk 0)다.
  - autoindexes는 `[["pk",[[provider,ASC,BINARY],[endpoint,…],[data_type,…]]]]`이다. checks와 FK는 없다. rowid=true, strict=false, autoincrement=false다.
  - wire는 652B이고 FP는 `recoryn-shape-v1:7c59f8580cf34879f134570171511b6b888adffaea82ba42d6e2811c6027dfc8`다.
  - probe로 sha256(expected_wire_utf8)==FP이고 `_wire(model)`==expected_wire임을 확인했다.
- **규범 G1U는 무타입이다(확인).** 사례 문서 `:804`("무타입8열/앞3PK G1U")와 계획 행 `:1229-1235`(`"G1U":"UNTYPED8_FIRST3_PK"`)가 같은 뜻이다. 출처는 공개 시험 fixture다(`build/g09a-prep/ca-fix1-recheck.md:23`, `manifest-golden-review-r1.md:89`).
- map20(`G1U_named_source_target_policy`, 1-187행)은 `{source_named_family, source_physical_versions, target_profile, old_grant_transferred:false, existing_consent_cost_history_and_debt_preserved:true}` 형식이다.

  | family | 물리 version | target |
  |---|---|---|
  | G1U_ONLY | 0/1 | F2_S_CONS |
  | L/LJ/LC/LJC_G1U_ONLY | 1 | F2_{L,LJ,LC,LJC}_CONS |
  | G1U_CONS2 | 0/1 | F2_S_CONS |
  | L*_G1U_CONS2 | 1 | F2_L*_CONS |
  | G1U_CONS2_COST1 | 0/1 | F2_S_CONS_COST1 |
  | L*_G1U_CONS2_COST1 | 1 | 대응 target |
  | G1U_CONS2_COST2 | 0/1 | F2_S_CONS_COST2 |
  | L*_G1U_CONS2_COST2 | 1 | 대응 target |

  위 5 family × (S+L/LJ/LC/LJC) = 20행이다.
- 같은 파일의 최상위 플래그는 `G1U_split_map_requires_explicit_verified_physical_role_map: true`와 `G1U_unsupported_cost_without_CONS2: true`다.
- **정의되지 않은 것**:
  - family별 정확 객체 집합. 예를 들어 G1U_ONLY가 security_grants 1표인지 trio를 포함한 4표인지 정해져 있지 않다.
  - trio 전용 component.
  - 유형 지정 G1U 변형.
- 관측 범위(확인, facts.json 군집 20개 대조): security_grants가 있는 군집은 C04와 C05뿐이고 둘 다 standalone security다. Library와 G1U가 함께 있는 형태(L*_G1U)와 G1U+CONS2는 조사 군집에 없다. 조사는 commit별 새 생성이었고, 이전 파일을 새 코드로 여는 업그레이드 사슬은 조사하지 않았다.
- golden을 쓰는 시험: 원 G1U 항목(`legacy_variants`, `G1U_*`)을 읽는 시험 코드는 0건이다(grep 확인). golden 파일 전체 sha 결속은 `test_schema_catalog.py`에 11곳 있다(6절 후보 B 참고). 따라서 golden을 바꾸면 이 sha 상수가 모두 바뀐다.

## 3. 제품의 기존 G1U 처리(`src/recoryn/security/consent.py`)

- 옛 `security_grants`(접미사 `_v2` 없음)는 src 전체에서 0건이다(`git grep`과 rg로 확인). HEAD consent.py의 grants 참조는 모두 `security_grants_v2`다(187, 195, 212, 237, 392, 397, 417, 422, 434, 453, 501, 600행). 66f0a85와 234dd31에서도 0건이다.
- `_initialize`(`consent.py:183-248`)의 동작:
  - 이미 있는 표 이름을 읽는다.
  - consent_meta와 grants_v2 중 **하나만** 있으면 UNSUPPORTED_SCHEMA를 낸다(`187-189`).
  - 5표를 CREATE IF NOT EXISTS로 만든다(`190-207`; trio `191-193`, CONS2 쌍 `194-206`).
  - 4표의 열 이름을 검사한다(`208-236`). 옛 `security_grants`는 검사 대상이 아니다.
  - 그 뒤 grants_v2 PK 순서(`237-239`)와 meta 행(`240-245`)을 검사하고 meta를 기록한다(`246-248`).
  - 생성자는 `_initialize` 뒤에 ALTER(`165-168`)를 실행하고 COMMIT(`173`)한다.
- **가정**: 무타입이든 유형 지정이든 상관하지 않는다. 옛 표를 읽지도, 복사하지도, DROP하지도 않는다.
  - `docs/testing/g02-consent-scope-cases.md:107`이 정책이다: "v2로 복사하지 않고 새 동의를 요구… v1 표는 이 단위에서 삭제하지 않으며".
  - 시험 `tests/unit/test_consent_scope.py:79-85`(case 2)는 무타입 G1U 파일에서 ConsentStore를 연다. 이 시험이 보는 것은 옛 grant를 승계하지 않는다는 점뿐이다.
- 결과(코드 읽기 확인, 실행 관측 0):
  - 현재 코드가 C04를 열면 유형 지정 G1U+CONS2(6표)가 된다.
  - C05를 열면 G1U+CONS2+COST1이 된다. 68fbbda 이후 ledger가 열면 COST2 계열로 간다(ledger 이력: 30703fe→68fbbda→5dda553, UNIQUE(provider,request_id)는 처음부터 있음).
  - 현실의 G1U_CONS2 계열은 **유형 지정**일 가능성이 높다(추정).

## 4. 기존 시험 대응(`tests/unit/test_schema_catalog.py`)

### 4.1 G1U 관련 행(확인)

- `_D26_HAND["U_DDL"]`(`40360`)은 **유형 지정** G1U 4표다(execution, grants typed 8열/앞3PK, sessions, local_endpoints 4열).
- `rows26`:
  - `PRIVATE-LS016`(`40377`): `["MATCH","N",0,"u-only",0,"NONE","NONE"]`
  - `PRIVATE-LS017`(`40378`): `["MATCH","N",1,"u-cost1",0,"NONE","NONE"]`
- configs:
  - LS016(`40628-40637`): names `["G1U"]`, logical은 4표다.
  - LS017(`40638-40649`): names `["G1U","security.cost.legacy"]`, logical은 7표다.
- 읽기 trace prefix26:
  - LS016(`42423-42461`), LS017(`42462-~42510`)
  - d22와 inventory2는 security_grants의 xinfo/index_list/index_xinfo까지 포함한다. `shape: []`, `version: []`.
- 준비 코드 `_d26_prepare`(`44681-44689`):
  - `u-` 라벨이면 U_DDL을 실행한다.
  - `u-cost1`이면 security_cost_requests를 **UNIQUE 없이** 다시 만든다. 주석은 "C05 source counterpart predates UNIQUE(provider,request_id)"다.
  - 그런데 이 주석은 이력과 다르다(확인). ledger.py의 모든 commit(30703fe:45, 68fbbda:107, 5dda553:127)에 UNIQUE가 있다. facts.json C05에도 `sqlite_autoindex_security_cost_requests_2`가 있고 `fp_equal_current:true`다.
  - 따라서 LS017은 관측 C05와 같지 않은 변형이다. 지금 기대 NONE에는 영향이 없다. 그러나 D28이 G1U+COST1을 어떻게 다루느냐에 따라 의미가 달라진다.
- 단언(`44950-45070`): `expected=="NONE"`이면 `result is error is None`이고 phase별 trace가 prefix26과 같아야 한다. **"projected False"는 단언하지 않는다.** 그래서 투영만 성공하고 profile이 맞지 않는 변경이면 LS016과 LS017은 그대로다. probe에서도 패치 후 candidate None, legacy None, shape/version 읽기 0이었다.

### 4.2 기대가 바뀌는 기존 행(후보별, 6절과 대응)

| 기존 행 / 감사 | 후보 C(투영만) | 후보 A(golden 무타입 component + G1U profile) | 후보 B(유형 지정 G1U 인정) |
|---|---|---|---|
| LS016 u-only(유형, 물리0) | 불변 NONE(추정, probe 근거) | G1U_ONLY를 1표로 정의하면 불변 NONE. trio를 포함하면 유형 FP 불일치로 **INVALID/SCHEMA_COMPONENT_MISMATCH**가 되고 shape trace가 생긴다 | trio 포함 profile이면 **KNOWN_LEGACY**가 되고 shape/version trace가 생긴다 |
| LS017 u-cost1(물리1) | 불변 NONE | 불변 NONE(규범 미지원, profile 없음) | 불변 NONE(같음) |
| `_D26_HAND_SHA256`(`44595`, 단언 `45177`) | 불변 | LS016이 바뀌면 원 hand를 고치지 말고 D26-AM1/D27-AM1처럼 **명시 대체 블록**이 필요하다 | 같음 |
| `test_private_legacy_lcprefix_literal_audit` `s._LEGACY_INSPECTION_PROFILES == expected and len==22`(`52661`, "D27_EXACT_ALL22_POLICY") | 불변 | profile을 추가하면 **깨진다**. 대체가 필요하다 | 같음 |
| prefix 감사 `[:7]`(`26007`), `[:15]`(`40173`), `[:18]`(`45158`) | 불변 | 끝에 append하면 불변. 중간에 넣으면 깨진다 | 같음 |
| D16 `_INV_CORE_RAW`(`4399`) "historical-unsupported-vocabulary/observed/H05~H07"(hand_compositepk/ipk/textpk/wr_pu/wr_up 외래 PK 표, 기대 `"kind":"None"`) | `security_grants` 한 토큰만 더하면 불변. 일반적으로 넓히면(임의 식별자 허용) **None→투영 성공으로 뒤집힌다** | 같음 | 같음 |
| `_CP_PROFILES` 축소 시험(`5150-5269`, INVALID_CURRENT_PROFILE_CATALOG) | 불변 | `_CP_COMPONENTS`에 넣고 `2834`의 12를 13으로 바꾸면 여전히 발화한다(추정). 시험이 `_CP_COMPONENTS`를 참조하는 곳은 0건이다 | 같음 |
| S1 `test_component_shape_wire`(`96-`, `_CASES` 12 component, `281`) | 불변 | 무타입 문법을 열어도 기존 lexical 사례에 bare-name 열이 없으므로 불변(추정, grep 근거) | 불변 |

- `test_consent_scope.py` case 2(무타입)는 schema.py와 관계가 없어 불변이다.
- `test_named_legacy_profile_policy`와 `G09a-X-G1U-01~07`은 tests 전체에서 0건이다(rg 확인). 계획 행은 사례 문서 `:1229-1235`에만 있다.
  - 01~04: L/LJ/LC/LJC_G1U_ONLY, 물리1 → F2_*_CONS
  - 05: STANDALONE_G1U_CONS2, 물리0 → F2_S_CONS
  - 06: G1U_CONS2_COST2_VALID_WITNESS → F2_S_CONS_COST2
  - 07: G1U_COST2_NO_CONS2 → 미지원
  - 모든 계획 행이 `"G1U":"UNTYPED8_FIRST3_PK"`다. **standalone G1U_ONLY(=C04 대응) 행과 G1U_CONS2_COST1 행은 계획 7행에 없다.**

## 5. probe(1회 실행)

- 조건:
  - 실행 전 여유 메모리는 7.88GB였다.
  - 명령은 `PYTHONPATH=<사본 src> .venv/Scripts/python.exe -B -X utf8 probe_d28_g1u.py <out.json> <scratch\d28probe> <golden>`이다. cwd는 scratch였다.
  - sqlite 파일은 `C:\Users\gangd\AppData\Local\Temp\claude\e47d15555ed7cfa9\b3f2e477-f602-4413-b005-00849a9b3b36\scratchpad\d28probe\`에만 만들었다.
  - 환경은 Python 3.13.1, SQLite 3.45.3이다.
  - 패치 모드는 in-memory로 `s._IDENTIFIERS |= {"security_grants"}`를 적용하고 실행 뒤 되돌렸다(`identifiers_restored: true`).
- 입력은 모두 literal이다. 과거 DDL은 git show 결과를 전사했고, 무타입은 `test_consent_scope.py:82`에서, trio는 `consent.py:191-193`(+ALTER `165-168`)에서, CONS2 쌍은 `consent.py:194-206`에서 가져왔다. 물리 version은 0이다.
  - 정정: 스크립트 주석의 consent.py 행 번호(190-192, 193-205, 163-166)는 1~2행씩 어긋나 있다. 실행한 산출물을 보존하려고 스크립트는 고치지 않았다. DDL 문자열 자체는 원문과 같다.
- 결과(`probe-stdout.txt`):

| case | baseline 투영/inspect | 패치 투영/inspect | 거부 frame |
|---|---|---|---|
| C04_typed_hist | None/None | 4표 투영, candidate None / None | baseline `_tokens:134`, 패치 통과 |
| C05_typed_hist_cost1 | None/None | 7표 투영, candidate None / None | 같음 |
| G1U_untyped_alone | None/None | None/None | baseline `_tokens:134`, 패치 `_table:297→pop:160` |
| G1U_untyped_with_trio | None/None | None/None | 같음 |
| G1U_typed_plus_CONS2_upgrade_sim | None/None | 6표 투영, candidate None / None | baseline `_tokens:134`, 패치 통과 |
| G1U_untyped_plus_trio_CONS2 | None/None | None/None | `_tokens:134` / `pop:160` |
| CONTROL_CONS2_LOCAL4 | 5표 투영 / **probe 직렬화 결함** | 같음 | 없음 |

- golden과 유형 지정 비교: `typed_equals_golden_except_types: true`. 유형 지정 FP는 `33ae4fbb…`, golden FP는 `7c59f858…`다.
- 한계(정직 기록): CONTROL의 inspect 결과는 probe 스크립트의 결함 때문에 기록되지 못했다(`[list(c) for c in res.components]`에서 ComponentFact를 순회하려다 TypeError, 예외 frame에 schema.py 0개). 비어 있지 않은 components를 가진 non-None 결과였다는 것만 확정된다. G가 없으므로 KNOWN_LEGACY로 추정한다. 같은 양성 경로는 D26 LS001이 시험으로 고정하고 있다. 재실행은 지시상 하지 않았다.

## 6. 변경 지점 후보와 위험

모든 후보에 공통인 사실(확인):
- `_IDENTIFIERS`는 `_CATALOG` DDL 단어에서 파생된다(`83-90`). G1U DDL이 새로 들이는 단어는 `security_grants` **하나뿐**이다. 나머지 열 이름은 grants_v2에 이미 있고, 타입은 keyword다. probe에서 토큰 하나만 더해도 유형 지정 G1U가 파싱되었다.
- `_CATALOG`에 넣으면 다음이 함께 바뀐다.
  - 공개 S1 API `expected_shape_wire`와 `component_shape_wire`가 새 component 이름을 받아들인다(`_expected` `476-477`).
  - `_expected`의 `lru_cache(maxsize=12)`(`475`)는 13개가 되어 성능만 영향을 받는다.
  - `_component_shape_wire_read`의 `all_objects`(`605`)도 바뀐다. 다만 표뿐이라 index/trigger 충돌은 없다.
- `_CP_COMPONENTS`에 넣으면 `_current_profile_candidate`의 `len(fixed)!=12` 검사(`2834`)를 고치지 않는 한 **모든 투영에서 RuntimeError**가 난다. 실패가 드러나는 쪽이라 안전하다. legacy 루프(`3747`)와 `known`(`3116`)은 `_CP_COMPONENTS`에서 읽는다.
- `known`에 넣는 것은 파싱 자체에는 필요 없다. 파싱은 implicit PK로 시작된다. 다만 대문자 표 이름(`SECURITY_GRANTS`) 정규화(`_inv_canonical`, `3017`)에는 필요하다.

**후보 C: 투영만 인식(최소, 양성 분류 0)**
- 변경: `security_grants` 토큰이 `_IDENTIFIERS`에 들어가게 한다. `_CATALOG` 대신 legacy 전용 DDL 표(예: `_LEGACY_ONLY_CATALOG`)에서 `_IDENTIFIERS`를 파생하는 방식이 쓰인다. profile은 추가하지 않는다.
- 효과(probe 근거): C04, C05, 유형 지정 G1U+CONS2의 투영이 non-None이 되고 논리 객체가 보이지만, 분류는 그대로 None이다. 무타입은 계속 None이다(`297→160`).
- 위험: 기존 행 기대 변화 0(추정). 그러나 KNOWN_LEGACY 양성이 없어서 D28의 목적(G1U 분류)을 거의 달성하지 못한다. 후속 public inspector가 G1U 객체를 보고 UNSUPPORTED 사유를 붙일 수 있게 하는 정도다. 일반적으로 넓히는 구현으로 바꾸면 D16 H05~H07이 뒤집힌다.

**후보 A: golden에 충실한 무타입 G1U component(규범 그대로)**
- 변경:
  1. `_CATALOG["security.grants_legacy"]=(1, 무타입 DDL)`을 넣는다. `_IDENTIFIERS`에 `security_grants`가 자동으로 들어간다.
  2. `_table`(`296-299`)에 bare-name 열을 type `""`로 받아들이는 문법을 추가한다.
  3. G1U component와 golden FP `7c59f858…`을 `_CP_COMPONENTS`(또는 legacy 전용 component 표)에 넣는다. 12→13 검사를 고치거나 legacy 루프가 두 표를 함께 보게 한다.
  4. G1U_CONS2(6표), +COST1, +COST2 profile을 물리 0/1로 `_LEGACY_INSPECTION_PROFILES` **끝에** 추가한다.
  5. G1U_ONLY의 객체 집합(1표 또는 trio 포함)을 정한다. trio를 포함하면 trio component가 golden에 없으므로 새 정의가 필요하다.
- 효과(추정): 무타입 규범 파일은 KNOWN_LEGACY가 된다. 그러나 **실제 유형 지정 파일**은 G1U FP 불일치로 INVALID/SCHEMA_COMPONENT_MISMATCH가 된다. 업그레이드된 실사용 G1U+CONS2(+cost)가 여기에 해당하고, G1U_ONLY에 trio를 포함하면 C04도 해당한다. 관측된 형태를 "손상"처럼 분류하게 될 위험이 있다.
- 위험:
  - 문법 확장은 component에 무관하게 작동한다. 그래서 현재/legacy 표의 bare-name 변형이 S1 ValueError나 투영 None에서 "기술 가능, FP 불일치(INVALID)"로 바뀐다. 기존 시험 fixture에서 그런 변형은 grep상 0건이라 기존 행 영향은 0으로 추정하지만, 의미상 분류 경계가 넓어진다.
  - D27 exact-22 감사(`52661`)를 대체해야 한다.
  - LS016은 G1U_ONLY 정의에 따라 바뀐다.

**후보 B: 관측된 유형 지정 G1U를 인정(규범/golden 보완 필요)**
- 변경:
  1. 유형 지정 G1U DDL(30703fe 그대로)을 `_CATALOG`에 넣는다. 토큰은 하나만 늘고 **문법 변경은 0**이다.
  2. legacy component를 정의한다. 선택지는 두 가지다: G1U 1표, 또는 C04에 맞춘 "consent1" 4표(trio+grants)나 trio 별도 component.
  3. G1U_ONLY(C04), G1U_CONS2(+COST1/COST2) profile을 끝에 추가한다. C05(G1U+COST1, 무CONS2)는 규범대로 추가하지 않고 None으로 남긴다.
  4. 무타입을 함께 받으려면 후보 A의 문법 확장과 두 번째 FP가 더 필요하다.
- 효과(추정): C04와 업그레이드된 실사용 형태가 KNOWN_LEGACY(물리 0/1)가 된다. C05는 None이다. LS016은 NONE에서 KNOWN_LEGACY로 바뀐다(AM 블록 필요).
- 위험:
  - 규범(`:804` "무타입8열", 계획 행의 `UNTYPED8_FIRST3_PK`)과 golden(G1U 무타입 1개, 306337B/sha `8b3611…`)이 실제 형태와 다르다.
  - golden 파일을 고치면 golden sha `8b3611…` 결속 11곳이 모두 바뀐다(`test_schema_catalog.py:103`, `4224`, `16672`(provenance), `17968`, `18454`, `19507`, `23491`, `25992`, `40159`, `45144`, `52647`). 사례 문서 `:798`의 306337B/sha 문장도 바뀐다. golden을 그대로 두고 유형 지정 손 model을 D28 hand에 두면 결속은 그대로지만 정본 data 규칙(`:798` "golden이 정본 data")과 충돌할 수 있다. 상위 결정이 필요하다.
  - 제품이 만든 FP(`33ae4fbb…`)를 oracle로 쓰지 말고 손으로 쓴 wire에서 계산해야 한다.

공통 위험: `_IDENTIFIERS`를 "관측 이름 허용"처럼 **일반적으로** 넓히면 D16 H05~H07(외래 PK 표, 기대 None)이 투영 성공으로 뒤집힌다. 외래 표가 섞인 다른 None 행도 같이 흔들린다. 반드시 `security_grants` 한 토큰으로 한정해야 한다. 그리고 G1U와 비G1U 외래 표를 구별하는 음성 시험(예: `security_grants2`나 대문자/따옴표 변형)이 필요하다.

## 7. 상위 범위 초안에 넘길 결정 쟁점

1. 대상 형태: 규범 무타입만 받을지(A), 관측 유형 지정을 받을지(B), 둘 다 받을지 정해야 한다. B와 "둘 다"는 규범 `:804`/`:1229-1235`와 golden 보완 결정이 먼저 필요하다.
2. G1U_ONLY 객체 집합: security_grants 1표인지, C04처럼 trio를 포함한 4표인지 정해야 한다. trio를 포함하면 trio 소속 component를 새로 정의해야 한다(golden에 없음). trio local3/local4 변형을 각각 지원할지도 정해야 한다.
3. C05와 LS017: 규범대로 미지원(None 유지)이다. 다만 LS017 fixture가 관측 C05와 다르다(UNIQUE 제거). D28에서 이 차이를 보정 메모로 남길지 정해야 한다.
4. 업그레이드 사슬(G1U+CONS2 유형 지정)이 실사용에서 가장 흔할 것으로 추정되지만 관측 근거는 0이다. 범위 안에 사슬 재현 조사를 넣을지 정해야 한다.
5. 기존 감사 대체: D27 exact-22(`52661`)와 LS016(후보 A의 trio 포함 또는 B)의 대체를 D27-AM1 형식으로 할지 정해야 한다.

## 8. 실행 기록과 지시 이탈(정직 기록)

- 쓰기는 이 폴더에만 했다: `code-path.md`, `probe_d28_g1u.py`, `probe-output.json`, `probe-stdout.txt`. scratch에는 `d28probe\*.sqlite`를 썼다. 상위 폴더 `build/g09a-d28-g1u/`가 없어서 `analysis/`를 만들 때 함께 만들었다. scope-draft.md와 report.md는 만들지 않았다.
- Git은 읽기 명령만 썼다: log, show, grep, ls-tree, diff --stat, hash-object(쓰기 없음).
- **probe 외 Python 실행 2회(이탈)**:
  1. probe 전에 golden G1U 항목을 보려고 `python -B -X utf8 -I -c "json.load(...)"`로 fixture를 읽기 전용 parse했다. 제품 import는 없었다.
  2. probe 뒤에 의도하지 않은 `python -B -I -c "print('noop')"`를 1회 실행했다. 출력만 하고 효과는 없다.
  - pytest, coverage, 변이, 네트워크는 0이다.
- probe의 CONTROL 직렬화 결함은 5절에 적었다.
