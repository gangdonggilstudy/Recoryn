요약: 규범 §2.2 명명 legacy 15형 중 private 22행으로 분류된 형은 12형이다. 그중 cost1과 cost2 meta9는 CONS2 current4와 함께 있을 때만 분류된다. 미분류는 3형(CONS2 local3, cost2 meta8, G1U)이다. 실제 사용자 데이터로 관측된 형은 0이다. 미분류 3형이 private 사슬에서 어디서 끝나는지는 3/3 정적으로 확인했다. public inspector는 HEAD에 없으므로 공개 fallback(INVALID/UNSUPPORTED) 결과는 제안 문서 기준이며 코드로 확인한 것은 0/3이다.

# G09a-LEGACY-REMAINDER-SURVEY — 남은 명명 legacy 대조(읽기 전용)

## 기준·독립성·방법

- 배정: r2(C). 영수증 `build/d06-onboarding/assign-r2-p8-sent.jsonl` 2026-12-22T14:13:55Z. 기준은 HEAD `cf1e561`이다(`src/`, `tests/` 작업 트리 변경 없음).
- 작성: rcy-claude-p8(w5:p8, Claude).
- 하위 에이전트 1개가 정적 조사 초안 `agent-draft.md`(17765 B)를 썼다. D07 규칙상 하위 에이전트는 이 세션의 일부다. 초안에서 핵심 주장을 이 세션이 직접 다시 확인했고, 확인한 것과 초안에만 근거한 것을 §4에서 나눴다.
- 이 조사에서 시험 실행, Git 쓰기, 네트워크, herdr 사용은 0이다. powerset은 만들지 않았다.
- 약어: S=`src/recoryn/schema.py`, T=`tests/unit/test_schema_catalog.py`, C=`docs/testing/g09-migration-backup-cases.md`, P=`build/g09a-public-inspector-scope/proposal-r2.md`(sha256 `8194c0b8…`, 직접 확인), R=`build/g09a-legacy-mixed-research/report.md`.

**규범 §2.2의 위치(직접 확인).** 별도 addendum이 아니고 C 안에 있다. "### 2.2 static shape와 명명 profile" 절은 C:788~808이다.
- C:804 명명 legacy 열거: "Library H0/G0·H3/G0·H3/G3+trigger5, Jobs R0K0/R0K1/R1K0/R1K1, Library-backed Content summary0/1, CONS2 local3/current4, cost1/cost2 meta8/meta9, 무타입8열/앞3PK G1U"
- C:802 명명30과 "powerset … 지원하지 않는다"
- C:806 G1U B안 이행 범위

**private 22행(직접 확인).** S:3805 `_LEGACY_INSPECTION_PROFILES`의 구성은 다음과 같다. 합계 22다.
- D23 Jobs 4: S:3806~3809
- D24 Library 3: S:3810~3812
- D25 desktop 8: S:3813~3891
- D26 security 3: S:3892~3898
- D27 LC 4: S:3899~3920

진입은 S:3725 `_inspect_schema_with_legacy_jobs`이고 종점은 셋이다.
- **N1**(투영 None): S:3744~3745
- **N2**(객체 집합이 같은 행 없음): S:3746~3752 for-else → None
- **I**(행은 일치하지만 고정 FP 불일치): S:3763~3769 → `INVALID/SCHEMA_COMPONENT_MISMATCH`. fallback보다 앞선다.

**공개 fallback은 제안뿐이다.** `src/`에 `def inspect_schema(`가 0건이다(직접 확인). P:51은 "None, physical0/1·G 없음 → UNSUPPORTED(… G1U …)"이고 P:54는 "알려진 component의 FP 불일치는 fallback보다 앞서 INVALID … local3/meta8 등은 INVALID가 될 수 있다"이다. P1 구현은 사용자 결정 UD-INSPECTOR-01(PENDING_USER, `build/g09a-public-inspector-u0-review/root-verdict.json`, 직접 확인) 대기로 보류 중이다.

## 1. 대조표(형식당 한 행)

| # | 명명 legacy(C:804 표기) | private 분류(단위·S 행) | 관측 근거 | 미분류 형식이나 미지원 문맥이 닿는 경로와 결과(제안 기준) |
|---|---|---|---|---|
| 1 | Library H0/G0 | 분류. D24 S:3810. 동거는 D25·D27 행 | 과거 commit 생성자의 빈 파일, physical1(C:2123) | Library+Jobs만, Library+security → N2 None → UNSUPPORTED(P:51) |
| 2 | Library H3/G0 | 분류. D24 S:3811, D25·D27 | 과거 생성자 산출(31bc88b 이후) | H3G0+Content S0는 행 없음 → N2 → UNSUPPORTED |
| 3 | Library H3/G3+trigger5 | 분류. D24 S:3812, D25·D27 | 과거 생성자 산출(494342a 이후) | H0/G3·부분 schema는 규범이 정상화 금지(C:804) → N2 → UNSUPPORTED |
| 4 | Jobs R0K0 | 분류. D23, 현재 S:3806 | 과거 산출 없음(R:133~134). 합성 fixture(receipts DROP)뿐 | R0+Library/Content → N2 → UNSUPPORTED |
| 5 | Jobs R0K1 | 분류. S:3807 | 4와 같음 | 4와 같음 |
| 6 | Jobs R1K0 | 분류. S:3808, D25 혼합 행 | 현재와 과거 생성자 산출 | Library+Jobs(Content 없음) → N2 → UNSUPPORTED |
| 7 | Jobs R1K1 | 분류. S:3809, D25 혼합 행 | 현재와 과거 생성자 산출 | 6과 같음 |
| 8 | Library-backed Content summary0 | 분류(H0G0 문맥만). D25 S:3813~, D27 S:3899 | 과거 생성자 산출(30703fe) | H3G0/H3G3+S0, bare Content → N2 → UNSUPPORTED |
| 9 | Library-backed Content summary1 | 분류. D25·D27 다수 행 | 과거 생성자 산출(9d46b4a 이후) | S1+R0, S1+security → N2 → UNSUPPORTED |
| 10 | **CONS2 local3** | **미분류.** security.consent 고정 FP는 local4 값 `6a9f50c4…`(S:2451)뿐이다 | **없음.** 생성자는 처음부터 4열이었다(R:142~144). `git log -S "ADD COLUMN expires" -- src`는 30703fe 1건이다. 남은 근거는 golden 손 model과 보정 코드뿐이다 | 단독, +V1, +V1+V2: 표 이름이 같아 LOCAL4 계열 행과 객체가 일치한다. 이어서 S:3763~3769에서 consent FP가 달라 **I → INVALID**(fallback 이전, P:54와 일치, **정적 추론**). Library 동거 → N2 → UNSUPPORTED. local3 자체를 다루는 시험은 0이다. 같은 FP 분기는 LS009 shape-consent(T:40370)가 실행한다 |
| 11 | CONS2 current4(=D26 "LOCAL4") | 분류. D26 S:3892, S:3893, S:3895, 각 (0,1). 시험 LS001~LS006(T:40362~40367) | 과거·현재 생성자 산출, physical0. physical1은 합성 입력 | L+CONS2 → N2 → UNSUPPORTED(LS015 T:40376) |
| 12 | cost1 | CONS2 current4와 함께일 때만 분류(S:3893, S:3895) | 과거 생성자 산출. cost만 있는 파일은 관측 없음 | cost1-only → N2(LS018 T:40379) → UNSUPPORTED. G1U+V1 → N1(LS017) → UNSUPPORTED. 규범도 "CONS2 없는 G1U+cost 미지원"이다(C:806) |
| 13 | **cost2 meta8** | **미분류.** security.cost 고정 FP는 meta9 값 `1cb2ff7b…`(S:2463)뿐이다 | **없음.** V2 meta는 68fbbda부터 9열이었다(R:142~144). `git log -S "ADD COLUMN clock_reset_audit" -- src`는 68fbbda 1건이다 | CONS2+V1+V2(meta8): COST2_META9 행과 객체가 일치하고 cost FP가 달라 **I → INVALID**(**정적 추론**, 같은 분기는 LS011 T:40372). local3와 함께면 consent 단계에서 먼저 INVALID. cost만이면 N2 → UNSUPPORTED(같은 분기는 LS019 T:40380). meta8 자체를 다루는 시험은 0이다 |
| 14 | cost2 meta9 | CONS2 current4와 함께일 때만 분류(S:3894~3898) | 과거·현재 생성자 산출 | cost2-only → N2(LS019) → UNSUPPORTED |
| 15 | **G1U(무타입 8열, 앞 3열 PK)** | **미분류.** catalog component에 `security_grants`가 없다(catalog에는 `security_grants_v2`만 있다) | **무타입 형태는 관측 없음.** 시험 fixture `tests/unit/test_consent_scope.py:82`(무타입 DDL)에만 있다. 과거 생성자(30703fe·9d46b4a)가 만든 것은 **유형 지정** 8열(`provider TEXT … epoch INTEGER, expires REAL, allowed INTEGER`)이다(`facts.json`에서 직접 확인) | 문맥과 무관하게 **N1**이다. `_IDENTIFIERS`(S:83~90)는 `_CATALOG` DDL에서 만들어지므로 `security_grants`가 없다. 그래서 S:130~134에서 `_invalid()`, S:3005~3013에서 None, S:3155~3158에서 투영 None, S:3744~3745에서 private None이 된다. 무타입 열은 S:298~299의 타입 검사에서도 거부된다. 제안 결과는 UNSUPPORTED(P:51이 G1U를 명시). 시험은 유형 지정 U인 LS016 u-only, LS017 u-cost1(T:40377~40378, U_DDL T:40360)뿐이고 결과는 None이다 |

## 2. 결론과 root 결정을 위한 사실

1. **남은 명명형은 3형이다: CONS2 local3, cost2 meta8, G1U.** 셋 다 실제 생성자 산출로 관측된 근거가 없다. local3와 meta8은 golden 손 model에만 있다. G1U는 규범 형태(무타입)로는 관측되지 않았고, 관측된 것은 유형 지정 형태다.
2. **fallback 도달 방식이 갈린다.**
   - local3과 meta8은 표 이름이 current와 같다. 그래서 공개 fallback에 가기 전에 private 사슬의 FP 검사에서 INVALID가 될 가능성이 높다(정적 추론). P:54가 이미 이 가능성을 적었다.
   - G1U는 토큰화 단계에서 투영이 None이므로 fallback의 UNSUPPORTED로 간다.
   - "모든 과거 형식 = UNSUPPORTED"가 아니다. 공개 판정 전에 local3/meta8을 INVALID로 둘지, 명명 profile로 분류할지를 root가 정해야 한다.
3. **G1U에는 규범과 관측 사이에 틈이 있다.**
   - 규범 G1U(무타입)를 구현해도, 실제로 생성된 적 있는 유형 지정 U(C04/C05)는 그 profile FP와 맞지 않을 것으로 추정한다(미실행).
   - 관측 C04에는 execution, sessions, local_endpoints 표가 함께 있어, 규범의 "whole-file G1U-only"에 해당하는지 판정하지 못했다.
   - 계획된 정책 시험 G09a-X-G1U-01~07(C:1229~1235, `test_named_legacy_profile_policy`)은 tests에 함수가 0건이다(직접 확인). 미구현이다.
   - D28-G1U 범위 초안이 이 틈(대상 형태를 무타입으로 할지, 유형 지정을 포함할지)을 먼저 다뤄야 한다.
4. **실제 사용자 데이터로 관측된 형은 15형 모두 0이다.** "관측"은 과거 commit 생성자로 만든 빈 파일과 합성 사용이다. git pickaxe는 `src` 문자열 증감만 본 것이므로, Recoryn 이전 원본(VoiceLocal)이나 커밋되지 않은 빌드에서 그런 파일이 있었을 가능성은 배제하지 못한다.
5. **참고(분류 영향 없음).** S:3717 `_LEGACY_JOBS_PROFILES`는 정의 1건만 있고 참조가 없는 잔존 상수다(grep 1건, 직접 확인). D24가 통합 표로 옮긴 뒤 남은 것으로 보인다. 정리할지는 root가 판단한다.

## 3. 세는 방법

- 15형의 구성: Library 3 + Jobs 4 + Content 2 + CONS2 2 + cost 3(cost1, cost2 meta8, cost2 meta9) + G1U 1이다.
- meta8/meta9는 `security_cost_meta_v2`의 열 수라 cost2에만 해당한다. cost1×meta 조합은 정의되지 않는다. 이 해석은 초안에 따른 것이고 golden components 원문은 열지 않았다.
- "분류됨"은 22행 중 그 component 변형을 고정 FP로 담은 행이 하나 이상 있다는 뜻이다. 문맥별 공백(혼합, 동거)은 행을 늘리지 않고 마지막 칸에 적었다. powerset은 만들지 않았다.

## 4. 직접 확인한 것과 초안에만 근거한 것

**직접 확인(이 세션):**
- C:788~808, C:802·804·806
- S:3805~3920의 22행 구성, 진입과 종점 3개(S:3725, 3744~3752, 3763~3769)
- `def inspect_schema(` 0건
- `_IDENTIFIERS`가 `_CATALOG`에서 파생되고 `security_grants`는 `_v2`로만 있다는 것, S:130~134, S:298~299, S:3005~3013, S:3150~3160
- FP 행 S:2451과 S:2463, pickaxe 두 건
- R:142~144
- LS001~LS020 기대 행(T:40362~40381)과 U_DDL 유형 지정
- `test_consent_scope.py:82` 무타입, `facts.json`의 유형 지정 `security_grants`(10회)
- C:1229~1235와 정책 시험 0건
- P:49~55와 sha256, UD-INSPECTOR-01 PENDING_USER
- `v1-gap-plan.md:355`의 "U/C05·local3/meta8·cost-only·Library 동거 … 완료하지"

**초안에만 근거(이 세션 미확인):**
- LL/LD/LC 시험 node의 정확한 T 행 번호
- R 조합표의 commit별 생성 이력(C02~C20 범위)
- golden G:5071/5605/6779의 FP 값
- `adopted.json`의 S0 채택
- 관측 C04의 동거 표 구성
- D25 LD001~LD008과 행의 대응 순서

**실행하지 않은 것(모두 추정으로 남김):**
- local3/meta8 DDL이 실제로 private 사슬에서 INVALID가 되는지
- 관측 FP가 golden과 같은지
- 무타입 G1U가 N1으로 끝나는지

필요하면 build 아래 사본에서 노드 단위 합성 DB로 확인할 수 있다. root QA가 진행 중이라 이번에는 하지 않았다.

## 5. 자기 점검

- 쓴 파일은 이 보고서와 하위 에이전트 초안 `agent-draft.md`(같은 폴더) 둘이다. 공유 src/tests/docs, 배정표, Git은 수정하지 않았다.
- 이 조사는 판정이 아니라 root 결정의 입력이다. 최종 승인이 아니다.
