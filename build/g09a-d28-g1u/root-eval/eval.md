EVAL — G09a-D28-G1U scope: AGREE 6 / DISAGREE 0 / factual issues 6

- 평가자: rcy-claude04(root)가 지정한 독립 평가 에이전트. 대상: `build/g09a-d28-g1u/scope-draft.md`(23231 B, 2026-12-23 00:50 +0900), `report.md`(DRAFT_READY, 4338 B). 작성자 p8과 다른 세션이다.
- 기준: main `fb6c500`. D28 대상 파일(`src/recoryn/schema.py`, `tests/unit/test_schema_catalog.py`, 두 fixture, property, g09 cases, v1-gap-plan)은 `cf1e561`과 `fb6c500`에서 같다(`git diff --stat cf1e561 HEAD -- …`가 비어 있음).
- 실행 범위: 코드·문서·git 이력 읽기, golden JSON과 native-memory fixture의 짧은 parse만 했다. pytest, 변이, 네트워크, Git 쓰기, herdr 사용은 0이다. 쓴 파일은 이 파일 하나다.
- 판정 6건은 모두 AGREE다. 다만 Q1·Q2·Q3·Q5에는 채택 전에 범위안에 반영해야 할 조건이 붙는다(§4). 이 평가가 p8 아닌 세션의 비작성자 범위 검토를 대신하는지는 root가 정한다.

## 1. 결정표

| ID | 질문(요약) | 초안 권고 | 전제 확인(file:line) | 판정 | 이유·조건 |
|---|---|---|---|---|---|
| D28-Q1 | 결속할 G1U 표 형태 | 규범 개정 AM0로 유형 지정 G1U 표를 명명 legacy 변형으로 추가. 무타입은 명명형으로 남기되 이번에는 미지원(투영 None) | **확인.** 규범은 무타입: C:804 "무타입8열/앞3PK G1U", C:1229~1235 `"G1U":"UNTYPED8_FIRST3_PK"`, golden `legacy_variants.G1U`(component `security.grants_legacy` v1, 652 B, FP `7c59f858…`, 열 type `""`). 실제 생성자는 유형 지정: `git show 30703fe:src/recoryn/security/consent.py:68-71`. `git log -S "CREATE TABLE IF NOT EXISTS security_grants(" -- src`는 30703fe(추가)와 66f0a85(삭제) 2건뿐이다. 무타입 문자열은 66f0a85의 시험 `tests/unit/test_consent_scope.py:82`에만 있다. golden 출처는 `build/g09a-prep/manifest-golden-review-r1.md:89`("과거 전체 배포물 인증 아님")다. 무타입 열은 `schema.py:297`의 `item.pop()`이 빈 cursor에서 `_invalid()`(:158-159)로 거부된다. 무타입만 결속하면 유형 지정 C04는 객체가 일치한 뒤 `:3763-3769`에서 FP가 달라 INVALID가 된다 | **AGREE**(조건부) | 실제로 만들어진 형태를 분류하면서 parser 문법은 넓히지 않는다. 무타입은 None을 거쳐 UNSUPPORTED로 닫힌다(fail closed). 조건: (a) AM0은 root의 명시 채택 기록(hash)과 비작성자 문서 검토가 필요한 규범 개정이다. 코드 전에 AM0 문안을 봉인한다. (b) C:804와 C:1229~1235 원문은 고치지 않고 AM0을 append해 한정한다(D26-AM1·D27-AM1 방식). (c) formal 행 `G09a-X-G1U-01~07`의 입력 `UNTYPED8_FIRST3_PK`는 바꾸지 않는다고 명시한다 |
| D28-Q2 | 유형 지정 형태의 정본 기록 위치 | golden(`8b3611…`)은 고치지 않는다. 사례 문서 AM0과 시험 `_D28_HAND`에 손 wire를 둔다 | **확인.** golden sha는 `test_schema_catalog.py`에 정확히 11회 결속되어 있다(grep -c). golden 자체에 같은 (component, version)에서 FP만 다른 legacy 변형 선례가 있다. `CONS2_LOCAL3` = `security.consent` v2, FP `c422673f…`이고 현재 값은 `6a9f50c4…`다 | **AGREE**(조건부) | golden을 다시 열면 sha 11곳과 검토 이력을 모두 재결속해야 한다. 조건: AM0에 다음을 손으로 고정한다. 변형 key(예: `G1U_TYPED8_FIRST3_PK`), component 이름과 version(`security.grants_legacy` v1을 유지하면 CONS2_LOCAL3 선례에 따라 FP로 변형을 구별한다고 명시), wire bytes, byte length, FP. FP는 제품 parser가 아닌 손 wire의 sha256으로 구한다. T component도 같은 방식으로 적는다 |
| D28-Q3 | S `G1U_ONLY`의 객체 집합 | T+G1U 표 4개 = C04. T 전용 legacy component를 둔다 | **확인.** 규범 C:806 "G1U-only role은 consent1-legacy". `build/g09a-prep/ca-fix1-recheck.md:21` "X22는 consent1-legacy를 CONS2 없는 G1U-only security subprofile로 제한". 제품에도 `schema.py:678`의 `_mb_ROLES`에 `consent1-legacy`가 있다. 30703fe 생성자는 4개 표를 한 transaction에서 만든다(`consent.py@30703fe:65-77`). G1U 표 단독 파일은 관측 0이다 | **AGREE**(조건부) | role "consent1-legacy"는 consent v1 subprofile 전체(T 포함)로 읽는 것이 자연스럽다. G1U_CONS2에서 T가 CONS2 안에 흡수되어 component가 이중이 되지 않는다. 조건: T component의 이름·version·FP와 4개 profile_id를 AM0에서 확정한다. "G1U_ONLY = T+G1U 표"는 작성자 해석이며 X00 원의도는 미검증이라고 AM0에 남긴다 |
| D28-Q4 | 이번 증분의 family 범위 | S 4 family × physical (0,1), 22행 → 26행. L 계열 16행은 미룬다 | **확인.** golden map 20행: S `[0,1]`, L/LJ/LC/LJC `[1]`, 모두 `old_grant_transferred=false`. security는 관측상 늘 별도 파일이다(혼합 조사 `report.md:105-106, 124-127`). X-G1U-01~04는 L 계열, 05/06은 S CONS2 계열, 07은 CONS2 없음 → 미지원이다(C:1229~1235) | **AGREE** | S CONS2 계열은 C04/C05를 현재 앱으로 연 결과(업그레이드 후손)다. 오래된 사용자에게는 가장 흔한 G1U 상태일 가능성이 크다. L 계열은 생성 경로 자체가 관측되지 않았다. 문서 조건: D28 절에 X-G1U-01~07과의 대응을 적는다(05·06 분류 전제만 충족, 07은 GU015 None, 01~04 미룸, formal `test_named_legacy_profile_policy`의 이행 동작은 0) |
| D28-Q5 | helper body 변경 허용 | §4 S1~S6 범위로 허용. D18 좌표가 바뀌면 plan에서 diff를 고정하고 root가 수락(R2) | **확인.** 현재 legacy 루프는 `_CP_COMPONENTS`(:3747)와 `_expected`(:475-485, `_CATALOG`만 허용, `lru_cache(maxsize=12)`)를 쓴다. 그래서 legacy component를 쓰려면 body 변경이 불가피하다. `_CP_COMPONENTS`에 넣으면 `:2834`의 `len(fixed) != 12`가 실패한다. D18 좌표(`g09_inventory_native_memory_literals_v1.json` `source_binding.locations_for_future_rebinding_only`): read_rows 3261~3309, stamp 3312~3316, collector 3319~3390, project 3110~3223. 모두 3390줄 이하다 | **AGREE**(조건 강화) | 허용에는 동의한다. 다만 R2(좌표 표류 수락)는 피할 수 있으니 설계 제약으로 올린다. ① 3390줄 이전은 `_IDENTIFIERS`(:83-90) 편집만 허용하고, 줄 수가 바뀌지 않게 한다(예: comprehension 원천에 토큰 한 개를 inline으로 추가). ② 새 legacy 상수, expected 생성기, 4 tuple은 3390줄 뒤(legacy 루프 근처)에 둔다. ③ S4는 지금 정한다: `known`(:3116)은 불변이다. G1U 표는 PK autoindex 때문에 `:3150` 경로로 이미 parse되므로 `_project_supplied_inventory`를 건드리지 않는다. ④ version 판정 줄(:3771-3786)은 byte 동일로 둔다. 그러면 fixture 변경은 D26/D27처럼 metadata 4값에 그친다. 불가능할 때만 root가 R2를 다시 결정한다 |
| D28-Q6 | 업그레이드 형태(G1U+CONS2)의 근거 | 코드 추론과 golden family로 손 모델을 만든다. 실제 업그레이드 사슬 관측은 선택 선행 조사 | **확인.** `src/` 전체에서 `security_grants[^_]` 참조는 0이다(grep). `consent.py:183-248` `_initialize`는 `IF NOT EXISTS` 생성과 meta/grants_v2 추가만 한다. 열 검사는 execution/sessions/meta/grants_v2만 대상이므로 C04의 G1U 표는 남는다 | **AGREE** | 코드 근거가 강하고 관측은 oracle이 아니다. 조건: G1U_CONS2* 3 family는 "규범 명명 + 코드 추론, 관측 0"으로 표기하고, 업그레이드 호환이나 실사용 지원을 주장하지 않는다. root가 근거를 원하면 C04/C05 → 현재 ConsentStore/CostLedger 열기를 CI 밖 사본으로 한 번 관측할 수 있다. 막는 조건은 아니다 |

## 2. 사실 문제(6)

| # | 심각도 | 초안 위치 | 문제 | 근거 | 조치 |
|---|---|---|---|---|---|
| FI-1 | S3 | F9, §5 "유지" 행 | LS017 u-cost1을 "physical 1"이라 적었다. 실제 physical은 **0**이고, `1`은 profile index(COST1)다 | `test_schema_catalog.py:40378` `["PRIVATE-LS017","MATCH","N",1,"u-cost1",0,…]`. 언패킹 `:44644` `identifier, family, origin, profile, label, version, expected, first`. `PRAGMA user_version=version` `:44756` | 기대(None)는 같다. plan과 문서에는 physical 0으로 적는다 |
| FI-2 | S2(문서) | §2 용어 "C:802 기준" | 초안은 G = `security_grants`로 정의하고 C:802를 기준이라 했다. 그러나 C:802에서는 **G = g09.management**다. D26 LS020/021의 "partial G/full G"도 g09.management를 뜻한다 | C:802, C:2228(D26 MATCH "partial G/full G") | AM0, 문서, 시험 식별자에서 G1U 표를 다른 기호로 쓴다(예: `GR`, "G1U 표"). 그대로 두면 규범 개정문이 G 정의와 충돌한다 |
| FI-3 | S2 | GU001, §7.4 | "30703fe 생성자가 실제로 만든 C04(archive 사본)"는 시험 실행 중에 만들 수 없다. CI checkout은 기본 shallow여서 30703fe가 없고, `build/`는 git 무시 대상이라 archive도 없다 | `.github/workflows/core.yml:24,56`(fetch-depth 없음), `.gitignore:13` `build/` | GU001은 "30703fe SQL 재생"으로 정의한다. `consent.py@30703fe:65-85`의 executescript 원문과 조건부 ALTER를 출처(commit, blob, 줄)와 함께 시험 literal로 동결하고 TEMP에서 실행한다. 혼합 조사 facts와의 sqlite_master 원문 일치는 CI 밖 교차 확인으로만 쓴다. binary DB fixture를 추가하는 방식은 파일 집합을 바꾸므로 권하지 않는다 |
| FI-4 | S3 | F10, R3 | `_IDENTIFIERS`는 투영뿐 아니라 공개 S1 tokenizer(`_tokens` → `_objects` → `_expected`, `expected_shape_wire`, `component_shape_wire`)도 함께 쓴다. 초안은 이 영향을 적지 않았다. 토큰을 추가하면 `security_grants`를 참조하는 객체가 공개 S1에서도 ValueError 대신 기술 가능으로 바뀐다 | `schema.py:83-90, 130-134, 475-492, 663-674` | AM0에 "`security_grants`는 규범 명명 component의 identifier로서 S1 등록 식별자가 된다"고 명시한다. 기존 S1 FP01~08 회귀는 B 전체 실행으로 확인한다. 일반 확장 금지와 토큰이 1개뿐임은 감사로 고정한다(초안 S2와 같음) |
| FI-5 | S3 | 머리말, 선행 | 초안 기준 HEAD `cf1e561`이 낡았다. main은 이미 `fb6c500`(TEST-G16S-AUDIT-01, 2026-12-23 00:29 +0900)이다. "TEST-G16S-AUDIT-01이 먼저 들어가면" 조건은 이미 충족됐다 | `git log -3`. D28 파일은 두 commit에서 동일 | 구현 BASE는 `fb6c500`으로 하거나, U2가 먼저 공개되면 그 commit으로 고정한다 |
| FI-6 | S3 | §8 U2 중첩 | 초안은 "U2 runtime7과 시험 12"라 적었다. U2 공개 spec은 src 7, 시험 8, 문서 4로 모두 19파일이다 | `build/g04-f3-hold-u2-publish/spec.json`, `dry-r1.json` | 수만 정정한다. 겹침이 0이라는 결론은 유효하다 |

그 밖의 초안 전제는 원문으로 확인했다(일부 ±1줄 차이).
- F1~F5: `schema.py:83-90, 130-134, 297-298, 3005-3013, 3150-3158, 3746-3752`, golden parse
- F7: golden map 20행, X-G1U에 S G1U_ONLY와 G1U_CONS2_COST1 행 없음
- F9: U_DDL `:40360`, D27 감사 `:52659-52663`, `[:7]`·`[:15]`·`[:18]` 선례
- 실제 C05의 `UNIQUE`: `ledger.py@30703fe:45`
- 새 토큰이 `security_grants` 하나뿐: 유형 지정 G1U 표와 T의 비keyword 단어는 그 하나를 빼면 모두 CONS2 DDL에 이미 있다
- 기존 시험에서 `security_grants`(non-v2)는 LS016/LS017의 config와 trace(`:40360, 40633, 40646, 42431~42504`)에만 나온다. 따라서 유효 None 중 새 profile과 겹치는 것은 **LS016 하나뿐**이고, AM1 범위가 맞다

## 3. 파일 집합과 충돌

- **D26/D27 패턴과의 일치.** `0c3bcaf`와 `cf1e561`은 모두 8파일이다(assignments, v1-gap-plan, 신규 review, g09 cases, schema.py, native-memory fixture, property, test_schema_catalog). D28 제안은 같은 집합에서 assignments만 뺀 7파일이다. 일치한다. Q2에서 golden 보완을 고르면 `tests/fixtures/g09_schema_v1.json`이 더해진다(권하지 않음). FI-3을 binary fixture로 풀어도 1파일이 늘어난다(권하지 않음).
- **`docs/collaboration/assignments.md`.** U2 공개 spec에 포함되어 있으므로 U2 소유다. D28 commit에서는 빼고, D28의 범위·검토·채택 행은 U2 공개 뒤 별도 문서 commit에 넣는다(G1U-ORDER-01). 그 전까지 D28 진행 기록은 root가 `build/`에만 둔다.
- **U2 나머지 18파일.** 겹침 0이다(recording, content/store, jobs/__init__, `_coordination`, `_library_db`, chunks, library, 시험 8, g04 문서 3). U2 BASE는 `cf1e561`이므로 main `fb6c500` 위에서 재대조해야 한다. 이는 U2 쪽 일이다.
- **보류된 P1(public inspector).** 같은 `schema.py`를 쓰므로 직렬이고, D28 뒤에 재기준한다. 설계 문서도 재기준해야 한다. P1 `proposal-r2.md:51`은 "None … → UNSUPPORTED(… G1U …)"라고 적는데(잔여 조사 `report.md:30`), D28 뒤에는 유형 지정 S family가 KNOWN_LEGACY가 된다. UD-INSPECTOR-01은 여전히 PENDING_USER다.
- **작업 트리의 미추적 4건**(`docs/reviews/g09a-readiness-*.md` 2개, g10 cases, g14 cases)은 D28 집합 밖이다. D28 통합 때 함께 stage하지 않는다.
- **gap plan 순서 문구.** `v1-gap-plan.md:369`에는 원 순서(public inspector → G1U)가 적혀 있다. D28 절에서 G1U-ORDER-01이 이를 대체했다고 명시한다.

## 4. 경우의 수 점검

**산술.** PASS 8(GU001~008) + VERSION 2 + SHAPE 2 + MATCH 6(GU013~018) + QUOTA 4 = 22이고, 감사 1을 더하면 고유 23이다. 맞다. 세 모듈 B는 1087 + 23 = 1110이 된다. AM1·AM2는 node를 늘리지 않는다.

**독립 oracle — 맞는 점.**
- G1U 표 손 wire는 golden 무타입 wire에서 type 8개만 손으로 치환해 만들고, T 손 wire는 golden `security.consent` 모델에서 3표를 골라 만든다. 두 FP 모두 손 wire bytes의 sha256이다.
- 제품 관측 FP `33ae4fbb…`는 교차 확인에만 쓴다.
- 손 profile 26행은 제품 표를 import하지 않는다.
- AM1은 별도 손 literal로 두고, `_D26_HAND`와 sha `:44595`는 역사 자료로 보존한다.

**독립 oracle — 보완 필요.**
1. QUOTA의 R/T 경계와 행별 단계 SQL·usage·읽기 수(d22/inventory2/shape/version)를 어떻게 도출하는지 §7에 없다. D26(57 query/R214/T22612 B)과 D27(75 query/R321/T43673 B)처럼, 동결 DDL과 PRAGMA 응답 모델에서 손으로 도출해 코드 전에 봉인하고 실제 usage를 복사하지 않는다고 명시해야 한다.
2. `_IDENTIFIERS` 증분 감사는 "제품 `_CATALOG` 단어 집합과의 차이 == 손 literal `{"security_grants"}`"로 둔다.

**커버리지 보완(권고: 기능 +2).**
- **(+1 SHAPE) 혼합 profile의 legacy FP 비교.** GU011과 GU012는 모두 G1U_ONLY(legacy component만 있는 profile)에 있다. 그래서 "catalog와 legacy가 섞인 profile에서 legacy component를 읽기는 하지만 FP 비교를 건너뛰는" 변이는 살아남는다. 읽기 수가 같아 QUOTA와 trace로도 잡히지 않는다. G1U_CONS2 계열에서 G1U 표의 비key 열 type 하나를 바꾼 행을 더한다. 기대는 consent 통과 뒤 INVALID, version 0이다.
- **(+1 MATCH) fail-open 방지(R309).** 유효한 current F2_S_CONS(registry 포함) + 유형 지정 G1U 표 → CURRENT가 아니라 None이어야 한다(C:806, `ca-fix1-recheck.md:23`의 "current2 G1U 잔류 profile0"). 이번에 `security_grants`가 처음 parse 가능해지므로, current 후보가 이 표를 무시하는 변이는 CURRENT라는 오분류(fail-open)를 낸다. 지금 분모에는 이를 막는 행이 없다.
- **GU012.** local3 재구성은 규범 명명형 CONS2_LOCAL3과 이웃한 결과(INVALID)를 동결한다. 중립 변이(예: `security_sessions` 비key 열에 NOCASE, D26 LS009 방식)를 권한다. local3을 그대로 쓰려면 "local3 지원 아님"을 기대 literal에 명시한다.
- **음수·미래 physical 생략의 전제.** 루프 body가 바뀌므로 D27식 전제가 필요하다. version 판정 줄 `:3771-3786`이 byte 동일하고, 기존 LJ010/012·LL006/008이 실제로 PASS해야 한다. 이 전제가 깨지면 행을 다시 더한다.
- **권고 분모.** PASS 8 / VERSION 2 / SHAPE 3 / MATCH 7 / QUOTA 4 = 기능 24 + 감사 1 = 고유 25다. B는 1112, formal G09 증분은 0이다. physical 1 양성 4행(합성)은 유지를 권한다. 각 tuple의 (0,1) 오기를 동적으로 잡는 비용이 작다.

**변이 후보.** 초안의 8건에 2건을 더한다.
- M9: 혼합 profile에서 legacy component의 FP 비교를 생략 → 새 SHAPE 행으로 잡힌다.
- M10: `_current_profile_candidate`(또는 투영)가 `security_grants`를 무시 → 새 MATCH 행으로 잡힌다.

## 5. 종합 권고

**판정: 결정 6건은 채택 가능하다. 범위안은 r2로 작게 고친 뒤 채택한다(재설계는 필요 없다).** 채택 전에 바꿀 것:
1. **AM0 문안 확정과 봉인.**
   - 유형 지정 변형 key, T와 G1U 표 component의 이름·version·wire·길이·FP, profile_id 4개, role 대응(consent1-legacy / consent)을 정한다.
   - C:804와 C:1229~1235는 append로 한정하고, golden은 고치지 않는다.
   - root 명시 채택 hash와 비작성자 문서 검토가 필요하다(Q1~Q3).
2. **FI-2:** 용어 G 충돌을 해소한다.
3. **FI-3:** GU001을 30703fe SQL 재생 literal로 바꾼다.
4. **Q5 강화:** D18 좌표 불변을 제약으로 둔다(3390줄 이전은 줄 수 불변인 `_IDENTIFIERS` 편집만, S4 = `known` 불변, version 판정 줄 byte 동일).
5. **분모:** 기능 +2(혼합 SHAPE, R309 MATCH)와 QUOTA/trace 손 도출 방법을 명시한다.
6. **사실 정정:** FI-1, FI-4, FI-5, FI-6을 반영하고, P1 `proposal-r2:51` 재기준과 gap plan 순서 문구를 메모한다.

**root에게 알릴 가치 한계(막지 않음).** C04는 "CostLedger 전 MainWindow prefix"이고, 완료된 30703fe/9d46b4a 보안 파일은 C05다(`report.md:105-106`). D28 뒤에도 C05는 규범(C:806 "CONS2 없는 G1U+cost 미지원")에 따라 None으로 남고, P1에서는 UNSUPPORTED가 된다. C05를 지원하려면 별도 규범 결정이 필요하다. D28 범위 밖이다.

**역할.** 구현과 property는 pA가 맡는다. U2 공개로 pA가 비면 착수한다. 제품 검토는 pB가 맡고, 단일 span 변이 10건(초안 8 + M9·M10)과 LF/CRLF B 실행을 포함한다. 범위 재검토는 p8이 아닌 세션이 한다(예: p9가 AM0 문안 포함). 문서 초안은 p9, 문서 검토는 전사 충실도 기준으로 p8이 해도 된다. AM0 내용은 범위 검토와 root 채택에서 이미 독립 확인되었기 때문이다.

**예상 크기: M~L.** 추정치다.
- `schema.py`: 약 +60~100줄(legacy 상수와 FP literal, expected 생성기, 루프 component 출처, tuple 4개. `_IDENTIFIERS`는 줄 수 불변)
- `test_schema_catalog.py`: 약 +6k~9k줄(D26은 27 node에 +5180, D27은 18 node에 +7503. 13표 QUOTA trace 포함)
- fixture: metadata 4값
- property: 약 10줄
- 문서: 약 +170줄
- 검증: 신규 25 단독 실행과 세 모듈 B 1112의 LF/CRLF 실행. B 전체는 HEAVY이므로 root만 시작한다.
