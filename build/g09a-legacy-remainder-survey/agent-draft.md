요약: 규범 §2.2 명명 legacy 15형 / private 22행으로 분류된 형 12개(그중 cost1·cost2 meta9 두 형은 CONS2 current4와 함께 있을 때만 분류) / 미분류 3형(CONS2 local3·cost2 meta8·G1U) / fallback: HEAD `cf1e561`에는 public inspector가 없어 공개 fallback을 코드로 확인한 형 0/3. private 사슬의 종점(None 또는 INVALID)은 정적 코드 읽기로 3/3 확인했고, 제안(proposal-r2 §2.1)상 결과와의 대응도 3/3 기술했다.

# G09a-LEGACY-REMAINDER-SURVEY 하위 에이전트 초안

상위 세션 rcy-claude-p8(w5:p8)용 초안이다. 정적 읽기만 했다. 시험·제품 코드 실행, Git 쓰기, 네트워크 사용은 0이다. 기준은 HEAD `cf1e561`이며 `src/recoryn/schema.py`는 작업 트리 변경이 없다(`git status`의 미추적 4건은 docs뿐이다).

약어:
- S = `src/recoryn/schema.py`
- T = `tests/unit/test_schema_catalog.py`
- C = `docs/testing/g09-migration-backup-cases.md`
- R = `build/g09a-legacy-mixed-research/report.md`
- F = `build/g09a-legacy-mixed-research/facts.json`
- G = `tests/fixtures/g09_schema_v1.json`
- P = `build/g09a-public-inspector-scope/proposal-r2.md`

공통 private 진입점(코드 확인):
- S:3725 `_inspect_schema_with_legacy_jobs`가 S:3737-3741에서 D22 `_inspect_schema_facts`(S:3637)를 호출한다.
- count>0이면 S:3702-3706 `_inspect_current_candidate`로 간다. G 관리표가 없는 입력은 S:2812-2863 `_current_profile_candidate`가 None을 낸다. 30개 current profile은 모두 g09.management를 포함한다.
- 그러면 S:3443-3444 → S:3487-3488 → S:3609-3610 → S:3705-3706 순으로 None이 올라가고, S:3743에서 두 번째 inventory를 읽는다.

종점 기호:
- **N1**: 투영 None. S:3155-3158(`_inv_parse_table` 실패 시 `return None`)를 거쳐 S:3744-3745 → private None.
- **N2**: 투영은 성공했지만 22행 중 객체 집합이 정확히 같은 행이 없다. S:3746-3752 for-else → private None.
- **I**: 행과 객체 집합이 일치(S:3746-3750)하지만 component 고정 FP가 다르다. S:3763-3769 → INVALID/SCHEMA_COMPONENT_MISMATCH. fallback보다 앞선다.

공개 fallback은 **제안이며 HEAD에 없다**(P:47-52). None이고 physical0/1이며 G가 없으면 UNSUPPORTED(P:51). physical2이거나 G 표가 있으면 INVALID(P:49). physical≥3이면 UNSUPPORTED(P:48). physical<0이면 INVALID(P:50).

| # | 명명 legacy(규범 표기) | 규범 출처 | 현재 private 분류(단위·소스·시험) | 관측 여부 근거 | 미분류 형/문맥이 닿는 경로·결과 |
| --- | --- | --- | --- | --- | --- |
| 1 | Library H0/G0 | C:804 | **분류됨.** D24 S:3810 `LEGACY_LIBRARY_H0G0` `(1,)`. 동거 행: D25 S:3814·3819·3824·3829(+Content+Jobs R1), D27 S:3899·3901(+Content). 시험: `test_private_legacy_library[PRIVATE-LL001]`(T:23870, 함수 T:25738), `test_private_legacy_desktop[PRIVATE-LD001~LD004]`(T:30806-30809, 함수 T:39786), `test_private_legacy_lcprefix[PRIVATE-LC001·LC002]`(T:47513-47514, 함수 T:52314) | **과거 버전 산출(빈 생성 파일).** e589410·30703fe·8e09b62·133b010에서 `Library(root)`를 새로 생성했고 physical1이다(C:2123, `build/g09a-legacy-history-research/history-facts.json`). 실제 사용자 DB 아님 | 형 자체는 분류됨. 미분류 문맥: Content 없이 Library+Jobs만 있으면 N2 None(LD021 T:30826). Library+security 동거도 N2 None(LC016 T:47525). 둘 다 제안 기준 UNSUPPORTED(P:51). physical0은 분류 행의 version 거부로 INVALID(S:3787, LL009 T:23878)이며 fallback이 아님 |
| 2 | Library H3/G0 | C:804 | **분류됨.** D24 S:3811, D25 S:3841·3853, D27 S:3906. 시험: LL002(T:23871), LD005·LD006(T:30810-30811), LC003(T:47515) | **과거 버전 산출.** 31bc88b·8126c1f(C:2123, R:138) | H3G0+Content S0: 관측 없음(Q는 9d46b4a, H3는 31bc88b에 도입, R:136-138). 해당 행이 없어 N2 None. health 일부 유실도 N2 None(LL015 T:23884). 제안 기준 UNSUPPORTED |
| 3 | Library H3/G3+trigger5 | C:804 | **분류됨.** D24 S:3812, D25 S:3866·3879, D27 S:3911. 시험: LL003(T:23872), LD007·LD008(T:30812-30813), LC004(T:47516) | **과거 버전 산출.** 494342a·d127019·5ab8534(C:2123, R:138) | H0/G3는 규범이 정상화를 금지한다(C:804). N2 None(LL014 T:23883, LD028 T:30833). 제안 기준 UNSUPPORTED |
| 4 | Jobs R0K0 | C:804 | **분류됨.** D23. 원래 표 S:3717-3722 `_LEGACY_JOBS_PROFILES`는 현재 정의만 남고 참조되지 않는다. 현재 행은 S:3806 `(0,1)`(blame 2688a04: D24가 통합 표로 옮김). 시험: `test_private_legacy_jobs[PRIVATE-LJ001·LJ002]`(T:19888-19889, 함수 T:23157) | **이력 산출로는 관측 근거 없음.** "실제 생성 자료에는 R0가 없다"(R:133-134). F `git_pickaxe`상 job_create_receipts가 첫 commit e589410부터 있다. 근거는 **fixture(합성)**뿐이다: 현재 JobStore로 생성한 뒤 receipts를 DROP(C:2080, `build/g09a-legacy-jobs-d23-scope/proposal-r2.md:19`·`jobs-facts.out.txt`) | R0+Library/Content 혼합은 N2 None(LD023 T:30828, LC015 add-r0 T:47524). 제안 기준 UNSUPPORTED |
| 5 | Jobs R0K1 | C:804 | **분류됨.** D23, 현재 S:3807 `(0,1)`. 시험: LJ003·LJ004(T:19890-19891) | 4행과 같음. **이력 관측 없음, 합성 fixture만** | R0 혼합은 N2 None(LD024 T:30829). 제안 기준 UNSUPPORTED |
| 6 | Jobs R1K0 | C:804 | **분류됨.** D23, S:3808 `(0,1)`. D25 혼합 행 S:3814·3824·3841·3866. 시험: LJ005·LJ006(T:19892-19893), LD001·LD003·LD005·LD007 | **현재 생성자 산출**(TEMP 측정, physical0, C:2080). **과거 버전 산출**: C03/C08/C15/C19(R 조합표) | Library+Jobs(Content 없음)는 N2 None(LD021·LD022 T:30826-30827). 제안 기준 UNSUPPORTED |
| 7 | Jobs R1K1 | C:804 | **분류됨.** D23, S:3809 `(0,1)`. D25 S:3819·3829·3853·3879. 시험: LJ007·LJ008(T:19894-19895), LD002·LD004·LD006·LD008 | **현재 생성자 산출**: 첫 checkpoint 게시(C:2080). **과거 버전 산출**: C06/C09/C16/C20(R) | 6행과 같음 |
| 8 | Library-backed Content summary0 | C:804 | **분류됨(H0G0 문맥만).** D25 S:3814·3819(+Jobs R1), D27 S:3899. 시험: LD001·LD002(T:30806-30807), LC001(T:47513). D27-AM1로 LD017 기대 대체(C:2292-2298) | **과거 버전 산출.** 30703fe의 C02/C03/C06("Q0는 30703fe", R:136) | H3G0/H3G3+S0: 관측 없음. 행이 없어 N2 None(H3G3+S0는 LC013 no-summary T:47522로 시험됨). L 없는 bare Content는 규범상 미지원(C:802)이며 N2 None. 제안 기준 UNSUPPORTED |
| 9 | Library-backed Content summary1 | C:804 | **분류됨.** D25 S:3824·3829·3841·3853·3866·3879, D27 S:3901·3906·3911. 시험: LD003~LD008(T:30808-30813), LC002~LC004(T:47514-47516), D27-AM1 LD018~LD020 | **과거 버전 산출.** 9d46b4a 이후 C07~C09, 31bc88b 이후 C14~C16, 494342a 이후 C18~C20(R 조합표, R:135-136) | S1+R0 Jobs, S1+security 동거는 N2 None(LC016 T:47525). 제안 기준 UNSUPPORTED |
| 10 | CONS2 local3 | C:804, golden G:5071 `CONS2_LOCAL3`(FP c422673f…) | **미분류.** catalog의 security.consent 고정 FP는 local4인 6a9f50c4…(S:2448-2459, FP 행 S:2451)뿐이다 | **관측 근거 없음.** "규범의 local3/meta8 legacy 변형을 이 fresh-constructor 조사로 생성했다는 증거는 없다"(R:142-144). `git log -S "ADD COLUMN expires" -- src`의 결과는 30703fe 하나뿐이며, 이는 security_local_endpoints를 도입한 commit과 같다. 따라서 커밋된 생성자는 처음부터 4열로 보정했다. 남은 근거는 golden 손 model(문서상 가정)과 현재 보정 코드 `security/consent.py:161-168`뿐이다 | **(a) 단독 / +V1 / +V1+V2(meta9) → I.** 투영은 성공한다(표 이름 5개가 같고 열 수만 다름). S:3746-3750에서 LOCAL4·COST1·COST2_META9 행과 각각 객체가 일치한다. S:3764-3769에서 security.consent FP가 고정 6a9f50c4…와 달라 **INVALID/SCHEMA_COMPONENT_MISMATCH**가 된다. fallback보다 앞서며 P:54와 일치한다. **(b) Library 동거 → N2 None**, 제안 기준 UNSUPPORTED(P:51). local3 자체를 다루는 시험은 0건이다. 같은 FP 불일치 분기는 다른 변형인 LS009 shape-consent(T:40370)가 실행한다 |
| 11 | CONS2 current4 | C:804 | **분류됨.** D26 S:3892 `LEGACY_SECURITY_CONS2_LOCAL4`, S:3893 `_COST1`, S:3895 `_COST2_META9`, 모두 `(0,1)`. 시험: `test_private_legacy_security[PRIVATE-LS001~LS006]`(T:40362-40367, 함수 T:44776). D26-AM1 LD030(C:2238-2244) | **과거·현재 버전 산출.** C10(66f0a85~HEAD), C11, C12(R 조합표). 관측된 physical은 0뿐이고 physical1은 caller PRAGMA로 만든 합성 입력이다(C:2213) | Library 동거(L+CONS2)는 N2 None(LS015 T:40376, LD029 T:30834, LC016 T:47525). 제안 기준 UNSUPPORTED. G1U와 공존하는 경우는 15행 참조 |
| 12 | cost1(security.cost.legacy) | C:804(그리고 C:802 "COST1=security.cost.legacy") | **CONS2 current4와 함께일 때만 분류.** D26 S:3893 COST1, S:3895 COST2 안의 V1. 시험: LS003·LS004(T:40364-40365), LS005·LS006, LS010 shape-legacy(T:40371) | **과거 버전 산출.** C05 U+V1(30703fe·9d46b4a), C11 S+V1(66f0a85~133b010), C12 안의 V1(R:140-141). cost만 있는 파일은 관측 없음 | **cost1-only → N2 None**(LS018 T:40379), 제안 기준 UNSUPPORTED. **G1U+V1(C05) → N1 None**(LS017 T:40378), 제안 기준 UNSUPPORTED. 규범도 "CONS2 없는 G1U+cost 미지원"이다(C:806) |
| 13 | cost2 meta8 | C:804, golden G:5605 `COST2_META8`(FP da702576…) | **미분류.** security.cost 고정 FP는 meta9인 1cb2ff7b…(S:2460-2470, FP 행 S:2463)뿐이다 | **관측 근거 없음.** V2 meta는 68fbbda부터 9열이었다(R:142-144). `git log -S "ADD COLUMN clock_reset_audit" -- src`의 결과는 68fbbda 하나뿐이며, 이는 security_cost_meta_v2를 도입한 commit과 같다. 남은 근거는 golden 손 model과 현재 보정 코드 `security/ledger.py:219-231`뿐이다 | **(a) CONS2 current4+V1+V2(meta8) → I.** S:3746-3750에서 COST2_META9 행과 객체가 일치하고 consent FP도 일치한다. 그러나 security.cost FP가 1cb2ff7b…와 달라 S:3766-3769에서 **INVALID**가 된다(fallback 이전). **(b) CONS2 local3와 함께**면 consent 단계에서 먼저 INVALID가 된다. **(c) cost만(V1+V2 meta8) → N2 None**, 제안 기준 UNSUPPORTED. **(d) Library 동거 → N2 None**, 제안 기준 UNSUPPORTED. meta8 자체를 다루는 시험은 0건이다. (a)와 같은 분기는 LS011 shape-cost(T:40372), (c)와 같은 분기는 LS019 cost2-only(meta9, T:40380)가 실행한다 |
| 14 | cost2 meta9 | C:804 | **CONS2 current4와 함께일 때만 분류.** D26 S:3894-3898 `LEGACY_SECURITY_CONS2_LOCAL4_COST2_META9`. 시험: LS005·LS006(T:40366-40367), LS007·LS008(version), LS011(shape) | **과거·현재 버전 산출.** C12(68fbbda~5ab8534 샘플), physical0(R 조합표, R:140-143) | **cost2-only → N2 None**(LS019 T:40380), 제안 기준 UNSUPPORTED. Library 동거 → N2 None |
| 15 | 무타입8열/앞3PK G1U | C:804. 명명 이행 범위는 C:806. golden G:6779 `G1U`(FP 7c59f858…), source/target map20은 G:2 | **미분류.** 12개 component(S:2373-2480) 중 어느 것도 security_grants를 갖지 않는다 | **무타입 형태: 관측 근거 없음.** 시험 fixture에만 있다(`tests/unit/test_consent_scope.py:82`, 66f0a85에 도입). **유형 지정 8열/앞3PK**(`provider TEXT … epoch INTEGER, expires REAL, allowed INTEGER`) security_grants는 **과거 버전 산출**로 관측됐다: 30703fe·9d46b4a의 C04/C05, physical0(F `files[4]·[5]·[10]·[11]`, R:97-98). 이 DDL은 30703fe에 생겨 66f0a85에서 제거됐다(`git log -S`) | security_grants가 있으면 문맥과 무관하게(단독, +CONS2, +cost, L/LJ/LC/LJC 동거) **N1**이다. PK autoindex 때문에 S:3155-3156에서 `_inv_parse_table`가 호출되고 `_objects`/`_tokens`로 간다. `security_grants`는 catalog에서 파생한 `_IDENTIFIERS`(S:83-90)에 없으므로 S:133-134에서 `_invalid()`가 나온다. S:3010-3012에서 None이 되고 S:3157-3158에서 투영 None이 된다. D22 쪽은 S:3440-3441~S:3705-3706로 None, legacy 쪽은 S:3744-3745로 **private None**. 무타입 열은 이름이 알려졌더라도 S:298의 타입 검사에서 다시 거부된다. 제안 공개 결과는 physical0/1이고 G가 없으므로 **UNSUPPORTED**이며, P:51은 G1U를 명시해 이를 정한다. 시험은 유형 지정 U로만 있다: LS016 u-only, LS017 u-cost1(T:40377-40378, U_DDL T:40360) → None. 무타입 형태의 private 사슬 시험은 0건이다. 정책 시험 G09a-X-G1U-01~07(C:1229-1235)은 tests에 해당 함수가 없다(미구현) |

## 규범 §2.2의 정확한 출처

- 파일은 `docs/testing/g09-migration-backup-cases.md`다. 별도 addendum 파일이 아니다.
- 채택 절은 "## G09 잔여 a 코어 공용 규범 채택"(C:724-731)이다.
- 본문 경로는 "# G09 잔여 a 코어 유효 규범 조립안"(C:733) → "## 2. schema·profile·독립 bootstrap"(C:754) → "### 2.2 static shape와 명명 profile"(C:788-808)이다.
- 명명 legacy 열거는 **C:804**에 있다. profile 약어와 명명30·powerset 비지원은 C:802, G1U B안의 이행 범위는 C:806에 있다.
- P:19도 같은 범위를 "§2.2(:788~808)"로 인용한다.
- next-wave-survey가 말하는 "memo §1"은 `build/v1-next-survey/memo.md:20`이다.

## 세는 방법

- 15형의 구성: Library 3(H0/G0·H3/G0·H3/G3+trigger5) + Jobs 4(R0K0·R0K1·R1K0·R1K1) + Content 2(summary0·summary1) + CONS2 2(local3·current4) + cost 3(cost1·cost2 meta8·cost2 meta9) + G1U 1.
- "cost1/cost2 meta8/meta9"는 3형으로 셌다. meta8/meta9는 security_cost_meta_v2의 열 수이므로 V2를 포함한 cost2에만 해당한다(golden G:5605의 COST2_META8, 현재 security.cost meta는 9열). cost1의 meta 표 `security_cost_meta`는 2열(`id, revision`)이라 cost1×meta8/9 조합은 정의되지 않는다.
- 이름 대응: "current4" = D26의 "local4" = security_local_endpoints 4열(golden components의 security.consent). "local3" = 같은 표의 3열.
- **분류됨**의 기준: 22행(D23 Jobs4 S:3806-3809, D24 Library3 S:3810-3812, D25 desktop8 S:3813-3891, D26 security3 S:3892-3898, D27 LC4 S:3899-3920. 합 22) 가운데 그 component 변형을 고정 FP로 담은 행이 하나 이상 있으면 분류됨으로 셌다. 문맥별 공백은 행을 따로 만들지 않고 같은 행의 마지막 칸에 적었다.
- 다음은 명명형이 아니라 조합이라 행으로 세지 않았다(powerset 금지): H0/G3·부분 schema(규범상 정상화 금지), R0 혼합, LC+R0, Library+Jobs만, cost-only, Library/security 동거, U/C05.
- "fallback 확인 수"는 세 겹으로 나눴다. 공개 fallback의 코드 확인은 0이다(public inspector 미구현). private 사슬 종점의 정적 확인은 미분류 3형 모두다. 제안 표 대응도 3형 모두 기술했다.

## 불확실한 판단과 확인하지 못한 것

1. **public inspector는 HEAD에 없다.** `src/`에서 `inspect_schema(` 정의는 0건이다. fallback 값은 제안 문서 기준이다. P(sha256 8194c0b8…)는 root가 S0로 채택했다(`build/g09a-public-inspector-scope/adopted.json`). 그러나 U0는 PARTIAL이고 P1 구현·공개는 사용자 결정 UD-INSPECTOR-01 대기로 보류 중이다(`build/g09a-public-inspector-u0-review/root-verdict.json`). 따라서 "UNSUPPORTED/INVALID" 결과는 **제안 기준이며 실행이나 코드로 확인한 것이 아니다.**
2. **local3/meta8의 I(INVALID) 경로는 정적 추론이다.** 실제 local3/meta8 DDL이 golden 손 model처럼 생겼다고 가정했다. 3열 local endpoint와 8열 meta의 열 이름은 모두 현재 catalog의 식별자이므로 S1 parse가 성공하고 FP가 달라 INVALID라고 판단했다. 실제 DDL에 미등록 토큰이나 문법이 있다면 N1 None이 되고, 그 경우 제안 기준 결과는 UNSUPPORTED로 바뀐다. 실행으로 확인하지 않았다. 관측 FP가 golden 값(c422673f…/da702576…)과 정확히 같은지도 미실행이다.
3. **G1U의 N1은 토큰화 단계의 정적 추론이다.** 유형 지정 U의 투영 None은 조사(R:162-163, D23 HEAD 기준)와 LS016/017의 최종 None으로 뒷받침된다. 무타입 G1U에 대한 private 사슬 실행 근거는 없다.
4. **규범 G1U와 관측 U는 다르다.** 규범과 golden의 G1U는 **무타입** 8열이고, 실제 과거 생성자가 만든 security_grants는 **유형 지정** 8열이다. 그래서 관측 U는 golden G1U FP와 일치하지 않을 것으로 추정한다(미실행). 관측 C04에는 execution/sessions/local_endpoints(4열)가 함께 있고 consent_meta/grants_v2는 없다. 이것이 규범의 "whole-file G1U-only"에 해당하는지는 판정하지 못했다.
5. **실제 사용자 데이터 근거는 15형 모두 0이다.** "과거 버전 산출"은 과거 commit 생성자로 만든 빈 파일과 최소 합성 사용이며 업그레이드 경로나 실제 데이터의 증거가 아니다. local3/meta8의 git pickaxe는 src 경로의 문자열 증감만 본 것이다. Recoryn 이전 원본(예: VoiceLocal)이나 커밋되지 않은 개발 빌드에서 그런 파일이 있었을 가능성은 배제하지 못했다.
6. D25의 LD001~LD008과 profile의 대응(index 0~7 = S:3814~3879 순서)은 T:26123 이하 `profiles8`의 순서로 확인했다. 행별 config를 모두 열어 보지는 않았다. LC013이 H3G3+S0라는 것은 config(T:47803-47815)로 확인했다.
7. S:3717-3722 `_LEGACY_JOBS_PROFILES`는 정의만 있고 참조가 없는 잔존 상수다(같은 파일 grep으로 1건). 분류에는 영향이 없으며 참고로만 적는다.
8. 미분류 형이 physical2 또는 ≥3을 가진 경우: N1/N2라면 제안의 physical 분기(P:48-50)를 따르고, I라면 physical과 무관하게 INVALID다(shape를 version보다 먼저 본다, C:2082).
