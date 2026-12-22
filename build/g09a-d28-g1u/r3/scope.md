# G09a D28 범위안 r3 — 구 consent G1U 투영 확장(AM0 봉인 준비)

- **상태:** 범위 r3. r2 비작성자 재검토 `root-eval/r2-review.md`(raw sha256 `ece1b817…`, CHANGES_REQUESTED S2 1 / S3 9)에서 범위 본문은 모두 CLOSED였고 AM0 봉인만 막혀 있었다. r3는 AM0을 단독 파일 `r3/am0.md`로 분리하고(R2-01) AM0 문구 정정(R2-02~05, R2-10)과 범위 본문의 작은 정정(R2-06~09)을 반영한다. 아래는 r2 상태 문장이다. 범위 r2. root 판정 `build/g09a-d28-g1u/decisions-r1.json`(G09a-D28-DECISIONS-R1, 2026-12-22T17:54:09Z)이 Q1~Q6를 r1 권고대로 채택했다. 이 r2는 그 조건 4건, 사실 정정 6건, 경우의 수 보완을 반영한다. **AM0 문안의 봉인(root 명시 채택 hash)과 p8이 아닌 세션의 범위 재검토가 남았다.** 코드 변경은 0이다.
- **작성:** rcy-claude-p8(w5:p8, Claude). r1·r2 파일은 고치지 않았다(r3는 `r2/scope.md`에서 정확 치환으로 만들었다). 근거 평가는 `root-eval/eval.md`(root가 지정한 독립 평가, 작성자와 다른 세션)다. r2 발견별 대응은 `r2/response.md`, r3 대응은 `r3/response.md`에 있다.
- **기준(FI-5):** BASE = main `fb6c500b7e314ba69c5c583af98741c73f3930ba`. D28 대상 파일은 cf1e561과 fb6c500에서 같다(평가 확인). U2가 먼저 공개되면 그 commit으로 다시 고정한다.
- **손 wire 산출:** `r2/hand-wires.json`(golden에서 손으로 도출, 제품 parser 미사용, §5).

## 1. 목표·보존·비목표

- **목표:** D16 inventory 투영과 private legacy 분류가 구 consent G1U 형태를 인식하게 한다. 실제 30703fe·9d46b4a 생성 파일 C04(trio+GR, physical 0)와 규범이 지원하는 standalone G1U family 4개를 KNOWN_LEGACY로 분류한다.
- **보존:**
  - G09a-X-G1U-01~07과 golden 정책 20행의 physical 구별(S [0,1], L 계열 [1])
  - `old_grant_transferred=false`
  - CONS2 없는 G1U+cost 미지원(C:806, golden `G1U_unsupported_cost_without_CONS2: true`)
  - 기존 22행과 D16~D27의 분류·오류 결과
  - 공개 S1의 기존 FP01~08 결과
- **비목표:** 옛 표 정리, 재동의, target 이행 migration(`test_named_legacy_profile_policy`의 이행 동작), owner/ACK, 동의·금융 권위, public inspector, readonly-WAL, CONS2 local3·cost meta8·cost-only·Library/security 동거, L 계열 16 family, 무타입 G1U 지원, 실사용자 업그레이드 성공 주장. KNOWN_LEGACY는 schema 사실이며 migration 허가가 아니다.
- **후속 관측(이 단위 밖, decisions follow_up):**
  - (a) 완료된 30703fe/9d46b4a 보안 파일 **C05(trio+GR+V1)는 D28 뒤에도 규범상 미지원(None)**으로 남는다. 지원하려면 별도 규범 결정이 필요하다.
  - (b) 보류된 P1의 `build/g09a-public-inspector-scope/proposal-r2.md:51` "None … → UNSUPPORTED(… G1U …)" 문구는 D28 뒤 재기준해야 한다. 유형 지정 S family가 KNOWN_LEGACY가 되기 때문이다.
  - (c) `docs/implementation/v1-gap-plan.md:369`의 원 순서(public inspector → G1U)는 G1U-ORDER-01이 대체했다고 D28 절에 적는다.

## 2. 용어(FI-2: 규범 C:802의 G와 충돌하지 않게)

| 기호 | 뜻 |
|---|---|
| **GR** | 구 G1U 표 `security_grants`(8열, 앞 3열 PK). 유형 지정이면 GR-typed, 무타입이면 GR-untyped |
| **trio** | `security_execution`, `security_sessions`, `security_local_endpoints`(4열) |
| CONS2 | `security.consent` v2 = trio + `security_consent_meta` + `security_grants_v2` |
| V1 / V2 | `security.cost.legacy` / `security.cost` |
| **G** | 규범 C:802 그대로 **g09.management**. 이 문서에서 G1U 표를 G로 쓰지 않는다 |

## 3. 채택 결정과 조건(decisions-r1)

| ID | 채택 | 조건과 반영 위치 |
|---|---|---|
| Q1 | GR-typed를 명명 legacy 변형으로 추가한다. GR-untyped는 명명형으로 남기되 미지원이다(투영 None) | append 전용 개정 AM0을 root가 명시 채택(hash)해 봉인한다. C:804·C:1229~1235 원문은 고치지 않는다. X-G1U-01~07 입력 `UNTYPED8_FIRST3_PK`도 바꾸지 않는다(§4) |
| Q2 | golden은 고치지 않는다. AM0과 시험 `_D28_HAND`에 손 wire를 둔다 | AM0이 변형 key, component 이름·version·wire·길이·FP, profile_id 4개를 손으로 고정한다(CONS2_LOCAL3 선례, §4·§5) |
| Q3 | G1U_ONLY = trio+GR(=C04) | trio component의 이름·version·FP를 확정한다(§4, AM0 3항). "trio+GR"은 작성자 해석이며 X00 원의도는 미검증이라고 AM0에 남긴다 |
| Q4 | S 4 family만, 22 → 26행. L 계열 16행은 미룬다 | X-G1U-01~07 대응을 D28 절에 적는다(§10, AM0 7항) |
| Q5 | helper body 변경을 허용한다 | **D18 좌표 불변이 제약이다(§6).** 3390줄 이전은 `_IDENTIFIERS`의 줄 수 보존 편집만 허용하고, `known` 불변, version 판정 줄 byte 동일. 불가능하면 멈추고 root가 다시 결정한다 |
| Q6 | 업그레이드 형태(GR-typed+CONS2*)는 규범 명명과 코드 추론으로 만든다 | "규범 명명 + 코드 추론, 관측 0"으로 표기한다. 업그레이드 호환·실사용 지원을 주장하지 않는다. CI 밖 사본 관측은 선택이다 |

## 4. AM0 정본(단독 파일, root 봉인 대상)

- **정본(R2-01):** `r3/am0.md` — 7904 B, LF, CR 0, BOM 0, 끝 LF, raw sha256 `571511678825716bd51196ffebf5223d012f14d73a67ca42939c560ee67cadbb`. root는 이 raw sha256으로 봉인한다. r2의 scope 안 인용 블록은 더 이상 AM0이 아니다. 이 범위안은 AM0의 내용을 다시 쓰지 않고 위 파일을 가리킨다.
- **붙일 위치:** `docs/testing/g09-migration-backup-cases.md`의 git blob(LF) 끝에 새로 만드는 `## G09a D28: …` 절의 **첫 하위 절**이다. D28 절 제목과 도입 단락 뒤, 빈 줄 하나 다음에 `am0.md` bytes를 접두·변형 없이 그대로 둔다.
- **경계(문서 단위가 기계적으로 확인한다):**
  1. `am0.md` bytes가 문서 LF blob 안에 정확히 1회 부분 문자열로 있다.
  2. 바로 앞 2 bytes가 `\n\n`이다.
  3. 바로 뒤가 `\n###`(다음 하위 절) 또는 파일 끝이다.
  4. 작업 트리 CRLF 사본(`core.autocrlf=true`)이 아니라 git blob(LF)으로 대조한다.

  모의 확인: fb6c500 blob(499271 B, sha256 `561f285b…`) 끝에 예시 제목·도입, `am0.md`, `\n### …`를 붙이면 1회, 앞 `\n\n`, 뒤 `\n###`이다. 기존 문서에 `D28-AM0`과 `G1U_TYPED8`은 0건이다.
- **r2 재검토 반영(AM0 안):**
  - R2-02: 비권위 문장(5항)
  - R2-03: 한 글자 기호 없이 표 이름과 "trio 3표"(첫 단락에서 정의)만 쓴다
  - R2-04: S1 문구(6항). `expected_shape_wire` 입출력 불변, 새 legacy component 2개는 공개 S1·카탈로그·current·target이 아니다
  - R2-05: 참조를 절·단락 이름, commit+blob(줄은 blob 고정)으로 바꿨다. build 문서 인용 0, HEAD 행 번호 0, C:NNN 표기 0. formal 대응표는 7항 안에 있다
  - R2-10: 4항 표에 golden family와 target을 함께 적었다
- **고정 literal(변경 없음, r2 재검토 §2.2에서 독립 재계산으로 일치):**
  - 변형 key `G1U_TYPED8_FIRST3_PK`
  - `security.grants_legacy` v1: 690 B, `33ae4fbb…`
  - `security.consent.legacy` v1: 1047 B, `3510b4e7…`
  - profile_id 4개
- **봉인 절차:** 비작성자가 `am0.md` raw sha256과 내용을 재확인한다(재검토 §5-2: 범위 재검토는 필요 없고 AM0 파일만 확인). 그다음 root가 채택 기록에 그 hash를 남긴다. 구현 plan과 문서 단위는 그 hash를 결속한다.

## 5. 손 wire 도출(독립 oracle)

- **방법:** shape wire 계약(C:790 "UTF-8/no BOM/no LF·sort_keys·compact·ensure_ascii=False·allow_nan=False")대로 `json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)`를 쓰고, FP = `"recoryn-shape-v1:" + sha256(wire UTF-8)`이다.
- **방법 검증:** 이 직렬화가 golden `legacy_variants.G1U`와 `components["security.consent"]`의 `expected_wire_utf8`을 byte 그대로 재현하고, 두 golden FP(`7c59f858…`, `6a9f50c4…`)와 길이도 맞음을 확인했다.
- **GR-typed:** golden G1U 모델에서 8열의 type 칸만 위 30703fe 값으로 바꿨다. 나머지 칸(explicit_notnull false, default null, pk 1/2/3, hidden 0, BINARY, autoindex, rowid, strict)은 그대로다.
- **trio:** golden `security.consent` 모델의 세 표 객체를 바꾸지 않고 component `security.consent.legacy`, version 1로 감쌌다.
- **교차 확인(oracle 아님):** 분석 probe가 제품 parser로 관측한 GR-typed FP(`analysis/probe-output.json`, `33ae4fbb…`)와 손 FP가 **정확히 같다**. trio component는 제품에 아직 없어 직접 대조는 없다. 다만 C04의 세 표 모델이 현재 CONS2의 같은 표와 같음을 분석 probe가 확인했다.
- **산출:** `r2/hand-wires.json`(두 wire 전문, 길이, FP). 구현의 `_D28_HAND`는 이 값을 손 literal로 옮긴다. 제품 상수에서 import하지 않는다.

## 6. schema.py 변경 지점과 D18 제약(Q5)

D18 좌표(`tests/fixtures/g09_inventory_native_memory_literals_v1.json`의 `source_binding.locations_for_future_rebinding_only`, 4341행~): project 3110~3223, read_rows 3261~3309, stamp 3312~3316, collector 3319~3390. 모두 **3390줄 이하**다.

| ID | 변경 | 제약 |
|---|---|---|
| S1 | `_IDENTIFIERS`(83~90)에 토큰 `"security_grants"`를 **줄 수를 바꾸지 않는 inline 편집**으로 더한다. 예: 기존 식의 한 줄 안에 `\| {"security_grants"}`. 뒤에서 정의할 legacy DDL은 import 순서상 여기서 참조할 수 없으므로 literal로 둔다 | 3390줄 이전의 유일한 편집이다. 줄 수 불변 |
| S2 | legacy 전용 component 표(GR-typed·trio의 DDL 또는 손 모델과 FP literal)와 expected 생성기를 **3390줄 뒤**(legacy 루프 근처)에 둔다. `_CATALOG`, `_CP_COMPONENTS`, `_expected`(475~485, `lru_cache(maxsize=12)`)는 바꾸지 않는다 | current 12/30 검사(:2834)와 공개 S1 component 집합 불변 |
| S3 | `_inv_parse_table`과 `_table` 문법·타입 집합은 바꾸지 않는다 | GR-untyped는 계속 :297에서 거부된다 |
| S4 | **`known`(:3116)은 바꾸지 않는다.** GR은 PK autoindex 때문에 이미 :3150~3156 경로로 parse된다. `_project_supplied_inventory`는 건드리지 않는다 | current 후보 판정 불변 |
| S5 | legacy 루프(:3746~3769)가 profile의 component를 `_CP_COMPONENTS`와 legacy 전용 표의 합집합에서 찾게 하고, legacy component의 shape wire는 legacy expected로 만든다 | 3390줄 뒤 |
| S6 | `_LEGACY_INSPECTION_PROFILES`(3805행~) 끝에 AM0의 4 tuple을 더한다. 26행의 객체 집합은 서로 달라야 한다 | 첫 일치 break 의미 보존 |
| S7 | **version 판정 줄(:3771~3787, 3787은 INVALID fallback, R2-06)은 byte 동일.** D22 위임, 예산 선검사·누적 usage, inventory 2회, version 1회 읽기, 오류 code, DTO 형태는 불변 | 음수·미래 physical 생략의 전제(§7) |

이 제약이 지켜지면 fixture 변경은 D26·D27처럼 source/prior metadata 4값에 그친다. 구현 중 불가능하다고 판명되면 code를 멈추고 root가 R2(좌표 표류 수락)를 다시 결정한다.

## 7. 기존 시험 대응

| ID | 대상 | 처리 |
|---|---|---|
| D28-AM1 | LS016 u-only(`_D26_HAND["U_DDL"]` :40360 = trio+GR-typed, physical 0, 현재 NONE) | 같은 ID와 입력, 기대를 `LEGACY_SECURITY_G1U_TYPED_ONLY` KNOWN_LEGACY 손 DTO로 바꾼다. 원 NONE literal과 `_D26_HAND_SHA256`(:44595)은 역사로 보존한다. 유효 None 중 새 profile과 겹치는 행은 LS016 하나뿐이다(평가 확인: non-v2 `security_grants`는 LS016·LS017의 config와 trace에만 있다) |
| D28-AM2 | D27 exact-22 감사(:52659~52663) | `제품표[:22] == hand22` 한 곳만 적응한다. `[:7]`·`[:15]`·`[:18]`은 불변이다. 새 감사가 26행 전체를 본다 |
| 유지 | **LS017 u-cost1(physical 0, FI-1. 원 행의 `1`은 profile index COST1)** | 기대 NONE 그대로다(CONS2 없는 G1U+cost 미지원). 투영은 이제 성공할 수 있으니 trace 변화가 없는지 plan에서 손으로 다시 고정한다. 준비가 실제 C05와 다르다(UNIQUE 제거, :44683~44689; 실제는 `ledger.py@30703fe:45`). 정확한 C05는 새 GU015가 맡는다 |
| 유지 | H05~H07, LJ020~024, LS020/021, D23~D27의 다른 기능 행 | 바뀌면 구현을 멈추고 보고한다 |
| 전제 | 음수·미래 physical(LJ010/012, LL006/008) | S7이 byte 동일이고 이 행들이 실제 PASS여야 생략할 수 있다. 깨지면 행을 다시 더한다 |

## 8. 경우의 수 — 새 기능 24 + 감사 1 = 25

ID 제안: `tests/unit/test_schema_catalog.py::test_private_legacy_g1u[PRIVATE-GU001~024]`, `test_private_legacy_g1u_literal_audit`.

공통 기대: 모든 행이 전체 DTO, None 또는 정확한 예외, 첫 실패, 단계별 SQL·usage, cursor close, I/O·쓰기 0을 손 기대와 비교한다.

| ID | 분류 | 입력(기본 physical 0) | 손 기대 |
|---|---|---|---|
| GU001 | PASS | **30703fe C04 SQL 재생(FI-3).** `consent.py`@30703fe(blob `be085f2c…`) 65~77행 executescript 원문과 78~85행 열 탐지·조건부 ALTER(`expires` 없을 때, R2-08)를 출처(commit, blob, 줄)와 함께 시험 literal로 동결해 소유 TEMP DB에서 실행한다. 원문의 INSERT(86~89행)는 schema에 무관하므로 생략하며, 그 사실을 literal 옆에 적는다 | KNOWN_LEGACY `…_G1U_TYPED_ONLY`, trio·GR-typed 손 FP, AbsentPointer |
| GU002 | PASS | GU001 + caller PRAGMA physical 1(합성) | KNOWN_LEGACY |
| GU003/004 | PASS | GR-typed+CONS2(손 DDL: golden CONS2 + GR-typed literal), physical 0/1 | KNOWN_LEGACY `…_CONS2_LOCAL4` |
| GU005/006 | PASS | GR-typed+CONS2+V1, physical 0/1 | KNOWN_LEGACY `…_COST1` |
| GU007/008 | PASS | GR-typed+CONS2+V1+V2, physical 0/1 | KNOWN_LEGACY `…_COST2_META9` |
| GU009 | VERSION | G1U_ONLY physical 2 | INVALID/SCHEMA_COMPONENT_MISMATCH(LS007 규칙) |
| GU010 | VERSION | G1U_ONLY physical 3 | UNSUPPORTED/UNSUPPORTED_SCHEMA(LS008 규칙) |
| GU011 | SHAPE | G1U_ONLY의 GR-typed 비key 열 type 1개(`allowed INTEGER`→`TEXT`) | GR FP 불일치 → INVALID, version 0 |
| GU012 | SHAPE | G1U_ONLY의 trio 중립 변이: `security_local_endpoints.model_digest TEXT` → `TEXT COLLATE NOCASE`(LS009 방식). local3은 쓰지 않는다 | trio FP 불일치 → INVALID, version 0 |
| **GU013** | SHAPE(M9) | **혼합 profile:** GR-typed+CONS2에서 GR-typed 비key 열 type 1개 변경 | CONS2 FP 통과 뒤 GR FP 불일치 → INVALID, version 0. 혼합 profile에서 legacy FP 비교를 건너뛰는 변이를 잡는다 |
| GU014 | MATCH | GR-untyped(규범 무타입) + trio | 투영 None(:297) → None, legacy shape·version 0. Q1 결과를 고정한다 |
| GU015 | MATCH | **정확한 C05 재생:** GU001 SQL + `ledger.py`@30703fe(blob `5eb103cf…`) 38~47행 executescript(UNIQUE 포함, R2-08) | 정책 미지원 → None. 투영 성공·profile 불일치이며 shape·version 0 |
| GU016 | MATCH | trio+GR-typed+V1+V2(CONS2 없음, X-G1U-07 대응) | None |
| GU017 | MATCH | Library(L, physical 1) + trio+GR-typed | L 계열 미룸 → None |
| GU018 | MATCH | GR-typed 단독 | None(G1U_ONLY = trio+GR) |
| GU019 | MATCH | CONS2에서 `security_consent_meta` 제거 + GR-typed | None(부분 CONS2를 정상화하지 않음) |
| **GU020** | MATCH(R309, M10) | **유효 current F2_S_CONS**(CONS2 + g09.management와 registry 행, physical 2) **+ GR-typed** | **CURRENT가 아니다.** current 후보는 extra 객체 때문에 profile 0이고, legacy에도 G를 포함한 행이 없다 → None(`ca-fix1-recheck.md:23` "current2 G1U 잔류 profile0"). current 후보가 `security_grants`를 무시하는 fail-open 변이를 잡는다 |
| GU021/022 | QUOTA | `…_COST2_META9` shape 누적 rows R exact / R−1 | exact KNOWN_LEGACY / 실제 LIMIT → INDETERMINATE, 부족이면 version 0 |
| GU023/024 | QUOTA | 같은 profile, text bytes exact / −1 | 같음 |
| 감사 | AUDIT | 제품 26행 대 손 26 literal | 정확 비교. 객체 집합 고유성. legacy component 2개의 손 wire·FP 일치. `_IDENTIFIERS − words(_CATALOG DDL) == {"security_grants"}`(손 literal). AM1·AM2의 old/new 보존 |

- **분모:** PASS 8 / VERSION 2 / SHAPE 3 / MATCH 7 / QUOTA 4 = **기능 24 + 감사 1 = 고유 25**. 세 모듈 B는 1087 + 25 = **1112**. formal G09 증분은 0이다. AM1·AM2는 node를 늘리지 않는다. 설계 수이며 실행 결과가 아니다.
- **분할 근거:** 인자는 family(4), physical(허용 {0,1} 전수, 거부 대표 {2,3}), GR 형태(typed / untyped / 비key type 변이), trio 형태(정상 / 중립 collation 변이), profile 성격(legacy 전용 / catalog 혼합), 동거(없음 / L / 부분 CONS2 / current+G)다. 직적 전수는 만들지 않는다(C:802 powerset 금지). 양성은 family × 허용 physical 전수다. SHAPE는 새 component 2개와 혼합 profile 1개다. MATCH는 규범 정책과 Q1·Q3·Q4 결정, current fail-open 경계마다 1개다. QUOTA는 가장 큰 profile에 exact/−1이다. physical 1 양성 4행(합성)은 tuple별 (0,1) 오기를 동적으로 잡기 위해 유지한다.
- **반복을 줄인 갈래(기존 의존):** S1 ValueError·close(LD032/033, LS022), 두 번째 inventory의 닫힌 5 code(LJ025~037, LD031), budget 선검사(LD038~042), EMPTY/current 위임(LJ020~024, LS020/021), 음수·미래 physical(§7 전제). BASE 확정 뒤 node 철자와 실제 결과를 다시 고정한다.

## 9. QUOTA·SQL trace의 손 도출(코드 전 plan에 봉인)

1. 각 행의 입력 DDL은 동결 literal(GU001/015는 30703fe 원문, 나머지는 golden 손 모델에서 만든 DDL)이다. 단계별 SQL은 D22 → inventory 1 → inventory 2 → legacy shape(component별) → version 순서다. 각 SQL이 반환하는 행은 golden 손 모델과 동결 DDL에서 손으로 만든 **PRAGMA 응답 모델**(table_info / index_list / index_xinfo / foreign_key_list 등, 기존 `_D26_HAND`·`_D27_HAND`의 query 목록 형식)로 정한다.
2. budget 소모는 query 수, 행 수 R, UTF-8 text bytes(이하 text)를 `_inventory_read_rows`의 기존 charge 규칙(header 포함 여부는 D26·D27 hand와 같은 규칙)으로 손 합산한다. 선례: D26 57 query/R214/T22612 B, D27 75 query/R321/T43673 B.
3. QUOTA의 R/text 경계는 `…_COST2_META9`(CONS2 5표 + V1 3표 + V2 + GR-typed)의 shape 누적에서 component별 reset으로는 가려지는 누적 양수 값으로 고르고, exact와 −1을 모두 둔다. 첫 부족 query·charge·fetch 여부·close·뒤 읽기 0도 손으로 고정한다.
4. **읽기 순서(R2-09):** profile의 component 읽기와 DTO component 순서는 profile tuple의 이름순으로 고정한다. catalog component와 legacy component를 합친 이름순이다(현재 `_CP_COMPONENTS`의 이름순 규칙과 같다). R−1·text−1의 첫 부족 query·charge·fetch는 이 순서로 손 합산한다. 구현이 다른 순서를 쓰면 코드 전에 plan을 다시 봉인한다.\n5. **금지:** 제품 usage 관측, 이진 탐색, 제품 상수 import로 기대값을 만들지 않는다. 실행 결과는 손 값과 대조할 뿐이다. 불일치하면 oracle을 바꾸지 말고 준비 오류나 제품 결함으로 보고한다.

## 10. X-G1U-01~07 대응(문서 조건, Q4)

| formal 행 | D28 대응 |
|---|---|
| X-G1U-01~04(L/LJ/LC/LJC_G1U_ONLY, physical 1) | 미룸. D28 분류 대상 아님(GU017이 L+trio+GR-typed None을 고정) |
| X-G1U-05(STANDALONE_G1U_CONS2, 0) | 분류 전제만 충족: GU003(유형 지정 GR). 입력 `UNTYPED8`과 이행 기대는 D28 밖 |
| X-G1U-06(STANDALONE_G1U_CONS2_COST2, 0) | 분류 전제만 충족: GU007 |
| X-G1U-07(G1U+COST2, CONS2 없음, 미지원) | GU016 None |
| 이행 동작(`explicit_migration_supported`, target, old grant 0) | D28 구현 0. `test_named_legacy_profile_policy`는 여전히 없다 |

golden family 중 S G1U_ONLY와 G1U_CONS2_COST1은 formal 행이 없다. D28은 GU001/002와 GU005/006으로 분류만 다룬다.

## 11. 정확 파일(7) — 배정표는 나중 문서 commit

| 구분 | 파일 | 허용 변화 |
|---|---|---|
| runtime1 | `src/recoryn/schema.py` | §6 S1~S7만 |
| runtime2 | `tests/unit/test_schema_catalog.py` | 새 24+감사1 append, AM1·AM2, loader pin 재결속 |
| runtime3 | `tests/fixtures/g09_inventory_native_memory_literals_v1.json` | source/prior metadata 4값만(§6 제약) |
| runtime4 | `tests/property/test_management_wire_case_space.py` | 새 25의 선택 함수와 union(약 10줄) |
| 문서1 | `docs/testing/g09-migration-backup-cases.md` | D28 절 append(AM0 봉인문, AM1·AM2, §10 대응, 후속 관측) |
| 문서2 | `docs/implementation/v1-gap-plan.md` | D28 절 append(G1U-ORDER-01이 :369의 원 순서를 대체했다고 명시) |
| 문서3 | `docs/reviews/g09a-legacy-g1u-d28-review.md`(신규) | 비작성자 제품 검토 원문 |

- `docs/collaboration/assignments.md`는 빠진다. U2 공개 spec에 들어 있으므로(U2 소유) D28 행은 U2 뒤 별도 문서 commit에 넣는다(G1U-ORDER-01). D26·D27 8파일 패턴에서 배정표만 뺀 것이다.
- **U2 중첩(FI-6, R2-07 갱신):**\n  - U2 현재 후보 R15 `85a16d4`는 감사 commit `eb6d8ca` 대비 23파일(src 7 / tests 12 / docs 4)이다.\n  - R16 WIP `1622f9c`는 merge-base 대비 25파일이다(작성자 직접 확인).\n  - D28 대상과 겹치는 것은 배정표뿐이며, 배정표는 D28 집합에서 빠져 있다. U2 BASE(cf1e561)의 main 재대조는 U2 쪽 일이다.
- 작업 트리의 미추적 4건(`docs/reviews/g09a-readiness-*.md` 2개, g10·g14 cases)은 D28 stage에 넣지 않는다.
- 보류된 P1은 같은 schema.py이므로 D28 뒤에 재기준한다(§1 후속 b).

## 12. 역할·게이트·변이

- **구현과 property:** pA(U2 공개로 비면 착수). **제품 검토:** pB, 단일 span 변이 10개와 LF/CRLF B 실행. **세 모듈 B(1112) 실행은 HEAVY**이므로 root만 시작한다(여유 메모리 6 GB 이상 확인).
- **AM0 재확인과 봉인(r3):** 범위 본문은 r2 비작성자 재검토에서 수용됐다. r3에서는 `r3/am0.md` 한 파일만 비작성자가 재확인하고(재검토 §5-2), root가 그 raw sha256으로 봉인한다. 문서 초안은 p9, 문서 검토는 전사 충실도 기준으로 p8이 해도 된다(평가 §5). D28 절 문서 단위는 `am0.md` bytes 포함을 §4 경계 규칙으로 확인한다.
- **변이 후보 10:**
  - M1: 토큰 `security_grants` 제거 → GU001~008 None
  - M2: 새 tuple의 (0,1)을 (0,) 또는 (1,)로 → physical 행 FAIL
  - M3: G1U_ONLY tuple 삭제
  - M4: CONS2 없는 G1U+cost 행 추가 → GU015/016 FAIL
  - M5: `_IDENTIFIERS` 일반 확장 → H05~H07·감사 FAIL
  - M6: `_table` 무타입 열 허용 → GU014 FAIL
  - M7: legacy 루프가 legacy component 무시
  - M8: trio에서 local_endpoints 열 1개 누락 → GU001 INVALID
  - **M9:** 혼합 profile의 legacy FP 비교 생략 → GU013
  - **M10:** current 후보(또는 투영)가 `security_grants`를 무시 → GU020이 CURRENT로 오분류

## 13. 위험·미검증

- **R1:** AM0이 봉인되지 않은 채 code를 쓰면 규범 근거가 없는 분류가 된다. 봉인 hash가 선행 조건이다.
- **R2(축소):** D18 좌표는 §6 제약으로 불변을 목표로 한다. 불가능할 때만 root가 다시 결정한다.
- **R3:** 토큰 1개 추가로 `security_grants`를 참조하는 다른 미등록 형식이 투영 성공 → profile 불일치 None이나 GR FP INVALID로 바뀔 수 있다. 공개 S1도 같은 토큰을 기술 가능으로 다룬다(AM0 6). GU011·GU013과 감사로 고정한다.
- **R4:** GR-typed+CONS2* 손 모델은 코드 추론이다(관측 0).
- **R5:** physical 1 양성 4행은 합성 입력이다.
- **R6:** B 1112 LF/CRLF 실행과 정확 tree QA는 HEAVY다.
- **닫힌 항목:** GU020의 기대(private None)는 r2 비작성자 재검토 §1.3이 정적으로 확인했다. `_current_profile_candidate`는 정확한 집합만 받고, legacy 26행에 g09.management를 포함한 행이 없다. 실행 trace는 plan에서 손으로 고정한다.
- **미검증:**
  - trio FP의 제품 측 교차 확인(component가 아직 없음)
  - X00의 G1U_ONLY 원의도
  - 업그레이드 사슬 실제 관측
  - 행 번호(fb6c500 기준이며 구현 BASE에서 다시 고정)
