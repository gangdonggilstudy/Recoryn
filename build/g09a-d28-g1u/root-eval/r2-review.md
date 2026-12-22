CHANGES_REQUESTED — AM0을 지금 문안 그대로 봉인할 수 없다(봉인할 정본 파일이 없고, AM0 안 문구 정정 5건이 필요하다). OPEN S0 0 / S1 0 / S2 1 / S3 9. 범위 본문의 결정 조건, FI-1~6, 추가 2행은 모두 CLOSED다.

# G09a-D28-G1U 범위 r2 비작성자 검토

- **검토자:** rcy-claude04(root)가 지정한 비작성자 검토 에이전트. 작성자 rcy-claude-p8과 다른 세션이다.
- **대상(raw SHA256):**
  - `build/g09a-d28-g1u/r2/scope.md`: 24168 B, LF, CR 0, `e08938ee1281c9240268cb7b50661ceac6a09e59acb394268d15c3507b3a9c6c`
  - `r2/response.md`: `5aa4a703…`
  - `r2/report.md`: `9eb5dc52…`
  - `r2/hand-wires.json`: `3994a9de8c1ae9782053f32cb8cf21185b3142ec75275061042e57f412337544`
  - 판정 기준: `decisions-r1.json`, `root-eval/eval.md`
- **AM0 위치:** 별도 파일이 없다. AM0은 `scope.md` §4 안의 인용 블록(48~61행)에만 있다.
- **기준 tree:** main `fb6c500`. D28 대상 파일과 golden은 `git diff --stat cf1e561 HEAD -- <7파일 + golden>` 결과가 비어 있어 같다. `schema.py`, g09 cases, golden의 현재 raw sha는 각각 `6fd4d94e…`, `fcad6aa1…`, `8b361190…`(306337 B)이다.
- **실행 범위:**
  - 코드·문서·git 객체 읽기
  - golden JSON parse와 손 wire 재계산(python `-I`, stdlib json·hashlib만 사용, 제품 import 0)
  - S1 편집이 줄 수를 지키는지 확인: `ruff format`에 stdin으로 넣었고 파일 쓰기는 없다
  - **하지 않은 것:** pytest·변이 실행, 네트워크, Git 쓰기, herdr, 메모리 쓰기는 0이다.
  - **쓴 파일:** repo 안에서는 이 파일 하나다. 그 밖에는 세션 scratchpad(repo 밖)에 임시 검산 스크립트와 출력 2개만 썼다.

## 1. 판정 조건, FI, 추가 행

### 1.1 root 결정 조건(decisions-r1)

| ID | 요구 | 상태 | r2 근거 | 코드·문서 근거(HEAD) |
|---|---|---|---|---|
| Q1(a) | AM0은 root가 명시 채택(hash)해 봉인하는 규범 개정이고, 코드보다 먼저 봉인한다 | 문안 **CLOSED** / 봉인 **OPEN**(root 몫이며 R2-01 때문에 지금은 봉인할 수 없다) | scope:46 "채택 hash 전 code 금지", :63 봉인 절차, :187 R1 | — |
| Q1(b) | append 전용. C:804와 C:1229~1235 원문은 고치지 않는다 | **CLOSED** | scope:46, :49("golden `legacy_variants.G1U`(무타입)는 그대로"), :160(D28 절 append) | g09 cases에 `AM0` 0건(grep). C:804 원문 "무타입8열/앞3PK G1U"와 C:1229~1235 `"G1U":"UNTYPED8_FIRST3_PK"`는 그대로다 |
| Q1(c) | formal X-G1U 입력을 바꾸지 않는다고 명시 | **CLOSED** | scope:61, :140~150 | C:1229~1235 |
| Q2 | golden 불변. AM0에 변형 key, component 이름·version·FP, profile_id 4개를 손으로 고정(CONS2_LOCAL3 선례) | **CLOSED** | scope:49~56. golden은 7파일 목록(:154~162)에 없다 | golden `legacy_variants.CONS2_LOCAL3.model`은 `security.consent` v2, FP `c422673f…`다. current `components["security.consent"]`도 v2이고 FP는 `6a9f50c4…`다. 선례 사실이 맞다 |
| Q3 | T component의 이름·version·FP 확정 | **CLOSED** | scope:51(`security.consent.legacy` v1, 1047 B, `3510b4e7…`), :59 해석 한계 | §2.2의 독립 재계산과 일치 |
| Q4 | D28 절에 X-G1U-01~07 대응을 적는다 | **CLOSED** | scope:140~150 | 단, scope:40은 위치를 "(§9)"로 잘못 적었다(R2-08) |
| Q5① | 3390행 이전은 `_IDENTIFIERS`를 줄 수가 바뀌지 않게 편집하는 것만 허용 | **CLOSED** | scope:80 | `schema.py:83-90`. `) \| {"security_grants"}`를 90행에 넣은 8행을 `ruff format`에 넣어도 8행으로 남는다(CI가 `ruff format --check`를 쓴다: `core.yml:35`). D18 좌표(fixture:4341~4361, 4897~4924의 3110~3390, 3270/3295/3296/3305)는 모두 3390 이하다 |
| Q5② | 새 상수, 생성기, tuple은 3390행 뒤에 둔다 | **CLOSED** | scope:81, :84, :85 | legacy 루프는 `schema.py:3746-3770`, 표는 :3805~에 있다 |
| Q5③ | S4: `known`을 바꾸지 않는다 | **CLOSED** | scope:83 | `schema.py:3116`. GR은 `implicit`(PK autoindex, :3150)를 거쳐 :3155의 parse 경로로 들어간다. 이름 대조 `_inv_parse_table` :3017~3018은 `known` 밖 이름을 원문 그대로 비교하므로, 소문자 `security_grants`는 일치한다 |
| Q5④ | version 판정 줄을 byte 그대로 둔다 | **CLOSED**(범위 nit은 R2-06) | scope:86, :88, :98 | 실제 판정 블록은 `schema.py:3771-3787`이다. 3787은 INVALID fallback이다 |
| Q6 | "규범 명명 + 코드 추론, 관측 0"으로 표기하고 호환을 주장하지 않는다 | **CLOSED** | scope:42, :59, :190 | `consent.py:183`(`_initialize`)~248 |
| files | D26/D27 패턴에서 assignments.md만 뺀 7파일 | **CLOSED** | scope:152~166 | `0c3bcaf`과 `cf1e561`은 둘 다 같은 8파일이다(`git show --stat`). D28 7파일은 여기서 assignments.md만 뺀 집합이다 |
| roles | pA 구현, pB가 변이 10개 실행, B는 HEAVY로 root만 시작 | **CLOSED** | scope:171~183 | — |
| follow_up | C05 미지원 유지, P1 proposal-r2:51 재기준 | **CLOSED** | scope:18~21 | `v1-gap-plan.md:369` 순서 문구 확인 |
| case_space | 기능 +2행, QUOTA·SQL trace 손 도출 방법 명시 | **CLOSED**(수치는 plan 봉인 대상) | scope:117, :124, :129, :133~138 | §3 참조 |

### 1.2 사실 정정 FI-1~6

| FI | 상태 | r2 근거 | 확인 근거 |
|---|---|---|---|
| FI-1 LS017 physical 0 | **CLOSED** | scope:96 | `test_schema_catalog.py:40378` `["PRIVATE-LS017","MATCH","N",1,"u-cost1",0,"NONE","NONE"]`, 언패킹 :44644 |
| FI-2 G 기호 충돌 | **CLOSED**(새 기호 T는 R2-03) | scope:23~31. GR로 바꾸고 G는 g09.management로만 쓴다 | C:802 `G=g09.management`. g09 cases에서 GR은 0건이다 |
| FI-3 GU001을 SQL 재생으로 | **CLOSED** | scope:108(GU001), :119(GU015) | blob `be085f2c7b2900c0adc3991b81d51b3a1b3e2ffc`(consent), `5eb103cfa37b93e1045b2a557fff45866775bf8b`(ledger)이 일치한다. consent 65~77 executescript, 78~85 열 탐지+ALTER, 86~89 INSERT. ledger 38~47 executescript(:45 UNIQUE). `core.yml:24,56` checkout에 fetch-depth가 없고, `.gitignore:13`이 `build/`를 무시한다. 줄 범위 nit은 R2-08 |
| FI-4 공개 S1 tokenizer 영향 | **CLOSED**(문구 정밀화는 R2-04) | scope:60, :127, :189 | `schema.py:83-90`, :123/:131(토큰 판정), :476-492, :663-674. 시험 전체에서 non-v2 `security_grants`는 golden 2건, `test_consent_scope.py` 2건(ConsentStore 시험이며 schema 경로 아님), `test_schema_catalog.py` 11건(LS016/017 config·trace)뿐이다. 시험이 `_IDENTIFIERS`를 직접 참조하는 곳은 0이다 |
| FI-5 BASE fb6c500 | **CLOSED** | scope:5 | HEAD는 `fb6c500`이다. 대상 파일 diff는 비어 있다 |
| FI-6 U2 파일 수 | **CLOSED**(평가 요구대로 반영). 다만 사실이 낡았다(R2-07) | scope:165 | 19 = 12월 3일 `build/g04-f3-hold-u2-publish/spec.json` 기준이다. 현재 U2는 exact23이다. 결론(겹침은 배정표뿐)은 그대로 유지된다 |

### 1.3 추가 기능 2행

| 행 | 상태 | r2 근거 | 기대값 검증(정적 코드 읽기) |
|---|---|---|---|
| GU013 SHAPE(M9) | **CLOSED** | scope:117, :182 | 루프는 `_CP_COMPONENTS` 순서(이름순)로 component를 고른 뒤 FP를 순서대로 비교한다(:3763-3769). 그래서 consent FP를 통과한 다음 GR FP 불일치로 INVALID가 되고 version 읽기는 0이다. 혼합 profile에서만 legacy 비교를 건너뛰는 변이를 이 행만 잡는다 |
| GU020 MATCH R309(M10) | **CLOSED** | scope:124, :183. scope:194는 이를 "미검증"으로 적었다 | **기대 None이 맞다.** `_current_profile_candidate`는 객체 집합 전체가 정확히 같아야 일치한다(:2863-2866). extra GR이 있으면 None이고, `_collect_profile_shape_facts` :3443-3444에서도 None이다. 그래서 D22는 None이다. legacy 26행 중 g09.management를 포함한 행은 없으므로 :3746-3752의 for-else가 None을 낸다. 근거는 `ca-fix1-recheck.md:23` "current2 G1U 잔류 profile0"이다. HEAD에서는 투영 단계에서 None이 되고 D28 뒤에는 profile 불일치로 None이 된다. M10(current 후보만 `security_grants`를 무시)은 GU020만 잡는다. scope:194의 GU020 미검증 항목은 이 정적 확인으로 닫을 수 있다. 실행 trace 고정은 plan의 몫이다 |

## 2. AM0 문안 검토(scope.md:48~61)

### 2.1 append 전용인가 — 예

- AM0은 새 D28 절에 붙는 항목 7개다. C:788~808, C:1229~1235, golden(306337 B, `8b361190…`)의 원문을 고치지 않는다.
- golden은 7파일 목록에 없다.
- 기존 명명형 G1U(무타입)는 "명명형으로 남고 미지원"으로 한정할 뿐 삭제하지 않는다(:49).
- formal 입력과 기대도 불변이다(:61).

### 2.2 고정 literal이 완전하고 손으로 만든 값인가 — 예

| 항목 | AM0 값 | 독립 확인 |
|---|---|---|
| 변형 key | `G1U_TYPED8_FIRST3_PK` | 30703fe `consent.py:68-71`의 type 8개, PK(provider,endpoint,data_type)와 같다 |
| GR component | `security.grants_legacy` v1, 690 B, `recoryn-shape-v1:33ae4fbba32d45ccd075176e5444e9729cdf1a84d4d6fdcba6e8bba218664bc8` | golden `legacy_variants.G1U.model`의 직렬화가 golden wire(652 B, `7c59f858…`)를 byte 그대로 재현함을 먼저 확인했다. 그 model에서 type 칸 8개(원래 모두 `""`)만 바꿔 다시 계산했다. 결과가 690 B, `33ae4fbb…`로 같고 `hand-wires.json` wire와도 byte 일치한다. 제품 probe 관측 FP와도 같다(`analysis/probe-output.json` 1건, 교차 확인용) |
| T component | `security.consent.legacy` v1, 1047 B, `recoryn-shape-v1:3510b4e79e42aca1c3c58cd517b3a0894bf0bb3eb2feff9cf6ad1dac114794f0` | golden `components["security.consent"].model`의 직렬화가 golden wire(2837 B, `6a9f50c4…`)를 재현함을 확인했다. 그 model에서 `security_execution`, `security_local_endpoints`, `security_sessions` 3표를 그대로 꺼내 다시 계산했다. 결과가 1047 B, `3510b4e7…`로 같고 wire도 byte 일치한다. 30703fe DDL(:67, :72-75)과 ALTER(:84)의 열 정의와도 맞는다 |
| profile_id 4개 | `LEGACY_SECURITY_G1U_TYPED_ONLY`, `…_CONS2_LOCAL4`, `…_CONS2_LOCAL4_COST1`, `…_CONS2_LOCAL4_COST2_META9`. component는 이름순, physical (0,1) | golden `G1U_named_source_target_policy`의 S family 4개(`G1U_ONLY`, `G1U_CONS2`, `G1U_CONS2_COST1`, `G1U_CONS2_COST2`)가 모두 `[0,1]`이고, `old_grant_transferred=false`다. 객체 집합은 서로 다르고 기존 22행과도 겹치지 않는다 |
| role | consent1-legacy / consent / consent·cost | C:806, `ca-fix1-recheck.md:21`과 같다 |

- 값은 golden 손 모델을 기계적으로 바꾼 뒤 stdlib json과 sha256으로 구했다. 제품 parser, enum, catalog는 쓰지 않았다. 제품 관측은 GR-T 교차 확인 1건뿐이다.
- root 결정이 요구한 literal(key, 이름, version, FP, profile_id 4개)은 모두 있다.
- 한 가지가 빠졌다. 4개 profile_id가 golden family 이름 중 어느 것에 대응하는지 적혀 있지 않다(R2-10).

### 2.3 이름 충돌

| 이름·기호 | 결과 |
|---|---|
| G | 해소됨. 범위안은 G를 g09.management로만 쓴다(scope:31) |
| GR | g09 cases에서 0건이라 충돌은 없다. 다만 AM0 본문(:59 "T + GR", "옛 GR")에서 **정의 없이** 쓰인다. 정의는 scope §2에만 있어 doc에 append하면 미정의 기호가 된다(R2-03) |
| **T** | **충돌한다.** g09 cases에서 T는 이미 두 뜻으로 쓰인다. ① case 군 T: C:370 "T \| health 상태6 × 동작4 × library 배치3 \| 72", C:1116. ② QUOTA text bytes: C:2181 "text T/T−1", C:2191 "R=673행/T=95466 UTF-8 B", D26 절 "R214/T22612B". D28 절 안에서도 GU023/024가 "text T exact / T−1"(scope:126)이다. AM0:51 "T component", :59 "T + GR"과 한 절에서 뜻이 겹친다(R2-03) |
| `G09a-D28-AM0`, D28-AM1/AM2 | g09 cases에 AM0은 없다. 기존 AM1은 D26-AM1, D27-AM1처럼 단위 접두가 붙어 있어 D28-AM1과 겹치지 않는다 |
| `G1U_TYPED8_FIRST3_PK` | 새 이름이다. golden 변형 key는 `CONS2_LOCAL3`, `COST2_META8`, `G1U` 3개다 |
| `security.consent.legacy` | golden components 12개, legacy_variants, `_CATALOG`, `_CP_COMPONENTS` 어디에도 없다. 다만 `security.cost.legacy`는 **current 12 component이자 target profile 구성요소**다. 철자가 비슷해 catalog component로 오해할 수 있으니 AM0에 "catalog·current·target·공개 S1 component가 아니다"를 명시한다(R2-04) |
| `LEGACY_SECURITY_G1U_TYPED_*`, `PRIVATE-GU001~024` | 기존 22 tuple, target 30, 시험 ID와 모두 0건이다 |

### 2.4 이행·소유 권위를 주는가 — 명시적으로 주지는 않지만 막는 문장이 없다

- 권위를 주는 문장은 없다. :61은 이행 동작 구현이 0이라고 적는다.
- 그런데 AM0 안에는 "KNOWN_LEGACY/MIGRATION_REQUIRED는 schema 사실일 뿐"이라는 비권위 문장이 없다. 이 문장은 범위안 §1(:17)에만 있다.
- :53~58의 role 대응은 C:820 `DatasetLayout/RolePath`의 role과 같은 어휘다. golden은 `G1U_split_map_requires_explicit_verified_physical_role_map: true`라고 정한다. 따라서 이 role 대응을 검증된 role map이나 RolePath 결속으로 읽을 여지가 있다.
- C:800("schema 사실만으로 입장0")과 C:806("old grant 복사0")이 상위 규범으로 막고 있으므로 위험은 낮다. 그래도 봉인하면 문안이 고정되므로 그 전에 한 문장을 넣기를 권한다(R2-02).

### 2.5 지금 그대로 봉인할 수 있는가 — 아니다

- **R2-01(S2):** 봉인할 정확한 AM0 파일이 없다. AM0은 `> ` 접두를 단 인용 블록으로 scope.md 안에만 있다. 게다가 문안이 범위안 내부를 가리키는 참조("대응은 §9다")를 담고 있어, doc에 append할 bytes와 지금 해시할 수 있는 bytes가 반드시 달라진다.
- 봉인 전에 AM0 문구 정정 5건(R2-02, 03, 04, 05, 10)을 반영해야 한다.
- 참고로 이번에 검토한 bytes는 다음과 같다. **봉인 권고 hash가 아니다.**
  - scope.md 48~61행(LF, 3208 B): `365c3123e33ec59be505d4b9a0f09b612a6e848e0f929b7946fdf6c9f1dbce9c`
  - scope.md 전체: `e08938ee…`

## 3. 분모, 파일, 충돌

- **산술(맞음):**
  - PASS 8(GU001~008) + VERSION 2(GU009~010) + SHAPE 3(GU011~013) + MATCH 7(GU014~020) + QUOTA 4(GU021~024) = 기능 24, 감사 1을 더하면 25다.
  - B 기준값 1087은 C:2325~2329(D27: 1069 + 18)에서 확인했다. 1087 + 25 = **1112**다.
  - D26과 D27에서도 B 증가분이 새 node 수와 같았다. property 변경은 선택 함수만 바꾸므로 node를 늘리지 않는다. AM1과 AM2도 node를 늘리지 않는다. formal 증분은 0이다.
- **QUOTA·trace 손 도출:** 방법은 명시되어 있다(scope:133~138, 제품 usage·이진 탐색·상수 import 금지). 다만 R−1과 T−1 행의 "첫 부족 query"는 component를 읽는 순서에 달려 있는데, 이 순서가 고정되어 있지 않다(R2-09).
- **정확 파일 7개(맞음):** `src/recoryn/schema.py`, `tests/unit/test_schema_catalog.py`, `tests/fixtures/g09_inventory_native_memory_literals_v1.json`, `tests/property/test_management_wire_case_space.py`, `docs/testing/g09-migration-backup-cases.md`, `docs/implementation/v1-gap-plan.md`, `docs/reviews/g09a-legacy-g1u-d28-review.md`(신규). golden과 `assignments.md`는 빠진다.
- **U2와의 충돌: 0.**
  - `task/g04-f3-hold-u2`의 R15 후보 `85a16d4`는 `eb6d8ca`(감사) 기준 23파일이다(src 7, 시험 12, 문서 4).
  - R16 WIP `1622f9c`는 merge-base `cf1e561` 기준 25파일이고, 감사 2파일을 포함한다.
  - D28 7파일, `ui/main.py`, `privacy.py`와 교집합을 내면 `docs/collaboration/assignments.md` 하나만 나온다. 이 파일은 D28 집합에서 빠져 있다.
  - U2의 property 파일은 `test_publication_case_space.py`로, D28의 `test_management_wire_case_space.py`와 다르다.
- **OBS-1, PRIV-QTIMER-S3, GS-P01과의 충돌: 0.**
  - `gs-p01-obs1-fix/candidate`는 `ui/main.py`, `tests/ui/test_operation_busy_ui.py`를 바꾼다.
  - `priv-qtimer-s3/candidate`는 `ui/main.py`, `tests/ui/test_desktop_ui.py`, `docs/testing/priv-qtimer-s3-cases.md`를 바꾼다.
  - `gs-p01-contract/r2`의 contract와 cases에는 D28 파일 언급이 0건이다.
  - D28은 `ui/main.py`와 `privacy.py`를 건드리지 않는다.
- **미추적 4건:** stage 제외가 명시되어 있다(scope:166).

## 4. 발견

| ID | 심각도 | 봉인 전 | 위치 | 문제 | 조치 |
|---|---|---|---|---|---|
| R2-01 | S2 | 필수 | scope:44~63 | 봉인할 정본 파일이 없다. AM0은 인용 블록(`> `)이고 scope 내부 참조를 포함해서, doc에 들어갈 bytes와 해시할 수 있는 bytes가 다르다. 그래서 root가 "정확한 AM0"을 봉인하고 나중에 대조할 수 없다 | 아래 정정을 반영한 **append할 bytes 그대로**(LF, 접두 없음)의 단독 파일(예: `r2/am0.md`)을 만든다. root는 그 raw sha를 채택 기록에 남긴다. 문서 단위는 D28 절에 그 bytes가 정확히 부분 문자열로 들어 있는지 기계적으로 확인한다 |
| R2-02 | S3 | 권고 | AM0 :53~58, :61 | AM0 안에 비권위 문장이 없다. role 어휘가 C:820 RolePath 및 golden `…_requires_explicit_verified_physical_role_map: true`와 겹친다 | 한 문장을 넣는다: "AM0은 schema 분류 사실만 정한다. KNOWN_LEGACY/MIGRATION_REQUIRED는 이행 실행, owner/ACK, 동의·금융·삭제 권위, old grant 승계(`old_grant_transferred=false` 불변)를 허가하지 않는다. role 대응은 C:806의 전사이며 RolePath·검증된 physical role map·`_mb_ROLES`를 만들거나 바꾸지 않는다" |
| R2-03 | S3 | 필수(문구) | AM0 :51, :59 | AM0에 미정의 기호 GR과 T가 있다. T는 기존 규범의 case 군 T(C:370, C:1116)와 QUOTA text T(C:2181, C:2191, D26 절), D28 자신의 GU023/024와 충돌한다 | AM0 안에서는 기호 대신 표 이름(`security_grants`, trio 3표)과 component 이름을 쓴다. 기호를 꼭 쓴다면 AM0 첫 줄에 정의하고, T가 아닌 미사용 기호를 고른다. 시험 식별자도 T 단독은 피한다 |
| R2-04 | S3 | 필수(문구) | AM0 :60 | `expected_shape_wire`는 `_CATALOG` DDL만 parse하므로(:476-492) 출력이 바뀌지 않는다. 실제 DB DDL을 읽는 `component_shape_wire`(:663-674)와 private 투영만 영향을 받는다. 또 새 legacy component 2개가 공개 S1 component가 아니라는 문장이 없다(범위안 S2 :81에만 있음) | 다음 취지로 고친다: "`expected_shape_wire` 입출력은 불변. `component_shape_wire`·private inventory에서 `security_grants` 참조가 ValueError 대신 기술 가능해질 뿐이며, 이는 catalog FP 일치가 아니다. `security.grants_legacy`, `security.consent.legacy`는 `_CATALOG`/current 12/target 30/공개 S1 component가 아니다(공개 호출은 ValueError 유지)" |
| R2-05 | S3 | 필수(문구) | AM0 :49, :52, :58, :59, :61 | 첫째, 규범 문서는 "C:NNN" 표기를 쓰지 않는다(0건). 둘째, git 무시 대상인 `build/g09a-prep/ca-fix1-recheck.md:21`(`.gitignore:13`)을 규범 근거로 인용한다. 셋째, HEAD 행 번호(`schema.py:678`, `consent.py:183-248`)는 표류한다. 넷째, "대응은 §9다"는 범위안 §9(QUOTA)를 가리키는 오기다. 대응표는 §10이고, doc 안에서는 의미가 없다 | 절과 단락 이름(§2.2 명명형·G1U B안 단락, §5 X-G1U 행)으로 참조한다. 소스는 commit+blob으로 고정한다. build 문서는 비규범 출처 메모로 내리거나 C:806 원문으로 대체한다. "§9"는 D28 절 안의 대응표 제목으로 바꾼다 |
| R2-06 | S3 | 아님 | scope:86 | version 판정 블록은 :3771~**3787**이다. 3787의 INVALID fallback이 음수 physical 생략 전제(LJ010/012·LL006/008)를 받친다 | S7과 plan의 byte 동일 범위를 3771~3787로 고친다 |
| R2-07 | S3 | 아님 | scope:165, report:6항 | U2를 "19 = 7+8+4"라 적었는데 낡은 spec(12월 3일) 기준이다. 현재 U2는 exact23(src 7 / 시험 12 / 문서 4, `85a16d4`·`1622f9c`)이다 | 수만 갱신한다. 겹침 결론(배정표뿐, D28에서 제외)은 유효하다 |
| R2-08 | S3 | 아님 | scope:40, :67, :83, :108 | 작은 참조 오기 4건: ① Q4 행 "(§9)"는 §10이다. ② shape wire 계약은 C:790이다(C:794는 token 단락). ③ S4 ":3150"은 :3150~3156이다. ④ GU001의 조건부 ALTER는 78~85(열 탐지 78~81 포함)이고 executescript는 65~77이다 | literal 출처 주석과 plan에서 바로잡는다 |
| R2-09 | S3 | 아님(plan) | scope:133~138 | QUOTA R−1/T−1의 첫 부족 query·charge·fetch를 손으로 정하려면 component 읽기 순서가 필요한데 고정되어 있지 않다. 구현이 legacy 표를 먼저 돌면 순서와 DTO 순서가 함께 바뀐다 | plan에 "component 읽기와 DTO 순서 = 이름순(`_CP_COMPONENTS` 이름순 뒤 legacy 이름순과 같음)"을 고정하고, 손 trace는 그 순서로 합산한다 |
| R2-10 | S3 | 권고 | AM0 :52~56 | profile_id 4개가 golden `G1U_named_source_target_policy`의 어느 `source_named_family`에 대응하는지 적혀 있지 않다. physical (0,1)의 출처를 추적하기 어렵다 | 각 행에 `G1U_ONLY` / `G1U_CONS2` / `G1U_CONS2_COST1` / `G1U_CONS2_COST2`와 target(`F2_S_CONS…`, 이행은 D28 밖)을 함께 적는다 |

## 5. 결론과 root에게

1. **범위 본문(r2)은 수용 가능하다.** root 조건, FI-1~6, 추가 2행(GU013, GU020)이 모두 닫혔다. 손 FP 4개(길이 2개, FP 2개)는 독립 재계산과 일치한다. 분모 25와 B 1112, 7파일, 충돌 0이 맞다.
2. **AM0은 그대로 봉인하지 않는다.** p8(또는 root가 지정한 작성자)이 R2-02~05와 R2-10을 반영한다. 그리고 doc에 append할 bytes 그대로의 단독 파일을 만든다(R2-01). 그 파일의 raw sha256을 비작성자가 다시 확인하면 root가 봉인한다. 고칠 내용이 문구뿐이라 범위 재검토는 필요 없고, AM0 파일 한 개만 재확인하면 된다.
3. R2-06~09는 plan과 문서 단계에서 반영해도 된다(봉인을 막지 않음).
4. scope:194의 "GU020 기대 미검증"은 §1.3의 정적 확인으로 닫을 수 있다. 실행 trace는 plan의 손 고정 대상이다.
5. **검증하지 않은 것:** 실제 실행(pytest, B 1112, 변이 10), QUOTA 수치, T FP의 제품 측 대조(component가 아직 없음), X00 원의도, 업그레이드 사슬 관측.
