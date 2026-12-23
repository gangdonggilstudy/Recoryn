CHANGES_REQUESTED — OPEN: S0 0 / S1 0 / S2 0 / S3 1. 공개 후보 e66fb49의 commit 메시지, tree 7파일, 검토 R1·R2 원문의 바이트 보존, AM0 붙임 4규칙, 머리말의 hash·수치는 모두 원 기록과 맞다. 다만 새 검토 문서 머리말 첫 단락이 "G1U는 무타입 8열"이라고만 적어, 이 단위가 분류하는 실제 30703fe 형태(유형 지정 `security_grants`)와 계속 미지원인 무타입 G1U를 구별하지 않는다(P9GP-01).

# G09a-D28-G1U-PUBLISH-DOCS-R1 문서 검토(p9)

## 0. 대상·독립성·방법

- **검토자:** rcy-claude-p9(w5:p9, D06 Claude 세션), root 배정 r22 (1).
  - 이 단위의 비작성자 제품 검토 R1·R2를 쓴 세션이다. 범위(p8)·구현(pB)·공개 묶음(root)에는 관여하지 않았다.
  - 새 검토 문서에 실린 R1·R2 원문은 내 글이다. 그래서 이 검토에서 원문 내용은 다시 판정하지 않는다. 바이트 보존과 머리말만 본다.
- **대상:** commit `e66fb49ec34b4cc1270aff73965f60d3599f1487`
  - parent `6a69f8ce3e5cd9e3fc6aebc05a53a2e024432549`(OBS1-FIX 후보), tree `c51d717b…`
  - 원격 `task/g09a-d28-g1u-publish`. 공개 기록 `publish/publish-spec-result.json`은 PUSHED_VERIFIED다
- **방법**
  - Git 읽기만 했다: `cat-file`, `diff`, `log`, `interpret-trailers --parse`.
  - 원 기록을 정적으로 대조했다.
  - 원격 조회·시험 실행·하위 에이전트는 0이다.
  - 쓰기는 이 파일 하나다.

## 1. 확인한 것(MATCH)

### 1.1 tree(정확 7파일)

- `git diff --name-status 6a69f8c e66fb49`는 7파일이다.

  | 상태 | 파일 | numstat |
  | --- | --- | --- |
  | M | `docs/implementation/v1-gap-plan.md` | 25/0 |
  | A | `docs/reviews/g09a-legacy-g1u-d28-review.md` | 267/0 |
  | M | `docs/testing/g09-migration-backup-cases.md` | 209/0 |
  | M | `src/recoryn/schema.py` | 70/3 |
  | M | `tests/fixtures/g09_inventory_native_memory_literals_v1.json` | 4/4 |
  | M | `tests/property/test_management_wire_case_space.py` | 8/0 |
  | M | `tests/unit/test_schema_catalog.py` | 4599/11 |

- **blob sha256이 내가 R2에서 검토한 r5 후보와 같다.**
  - `schema.py` `da01c7a7…`
  - fixture `0d16599b…`
  - 시험 `d2604d08…`
  - property `2697734f…`
  - cases `0c85b948…`
  - gap plan `09f2f4da…`
  - 새 검토 문서는 `35e6626969f49abc…`(25640 B)로, 배정이 준 hash와 같다.
  - 공개 기록의 bytes 5372314는 7개 blob 크기의 합과 같다.
- **parent 쪽(4d7b297..6a69f8c, RECEIPT-02·OBS1-FIX)이 바꾼 7파일은 G1U 7파일과 겹치지 않는다.** 그래서 G1U 파일의 기준 blob은 4d7b297과 같다. R1의 변이 실행과 root B1112는 4d7b297 기준이었고, 이 점에서 유효하다.

### 1.2 commit 메시지

- **본문 일치:** 본문 sha256이 `publish/message.txt`와 같다(`5c34c905…`, 17줄).
- **trailer·귀속:** `interpret-trailers --parse` 출력이 0 B이고, `co-authored|signed-off|generated|claude|anthropic`은 0건이다. author와 committer는 저장소 사용자 하나다.
- **형식:** 모든 줄이 72자 이하이고, subject는 50자다.
- **사실 대조:** 모두 R1·R2에서 확인한 사실과 같다.
  - S1 식별자를 기존 줄에 등록했다.
  - legacy component 2개와 손 FP가 있다.
  - profile 4개(physical 0·1)가 있다.
  - old grant 승계는 0이고 이행·owner 권한은 없다.
  - native-memory 좌표를 유지하고 fixture source hash를 재결속했다.
  - 30703fe SQL literal 재생, 기능 24행 + 감사, 세 모듈 1112
  - AM0 덧붙임, D28 plan, 검토 문서 기록

### 1.3 새 검토 문서

- **구조:** 머리말 2537 B, `## 검토 R1 원문\n\n`, R1 원문, `\n`, `## 검토 R2 원문\n\n`, R2 원문 순서다.
- **R1:** `build/g09a-d28-g1u/review-p9-r1/report.md`(`4f3ae914b5766a5d…`)의 bytes와 같다.
- **R2:** `review-p9-r2/report.md`(`0292939208daf9c0…`)의 bytes와 같고, 끝에 남는 bytes는 0이다.
- **형식:** CR은 0이다.
- **머리말 hash와 수치(모두 직접 계산)**
  - AM0 `am0.md` 7904 B `571511678825716b…`, 봉인 기록 `am0-seal.json` `dc052c3052a70b40…`
  - R1·R2 hash, 작성자 r5 보고 `f40ab41e…`
  - 기능 24 + 감사 1 = 25, 세 모듈 1112
  - root r5 B1112: LF·CRLF 각 1112 PASS. R2 §4에서 junit으로 직접 집계했다.
- **머리말의 결속 내용:** AM0 append 전용 봉인, S1 식별자, legacy component 2개와 손 FP 690 B·1047 B, profile 4개. 범위 r3 §4·§6, AM0, 후보 코드와 맞다.
- **C05 후속 관측:** "30703fe의 완료된 security 파일 C05는 규범상 계속 미지원(None), 지원하려면 별도 규범 결정"은 범위 r3 §1 후속 (a), decisions-r1 `follow_up`과 같다. 시험 GU015(정확한 C05 → None)도 이를 고정한다.
- **역할 서술:** "범위 판정과 AM0 봉인 전 재확인은 오케스트레이터 하위 에이전트"는 `root-eval/`과 `am0-seal.json`의 `independent_check`와 같다.

### 1.4 AM0 붙임 4규칙(commit의 사례 문서 LF blob)

| 규칙 | 결과 |
| --- | --- |
| am0.md bytes가 정확히 1회 | 1회 |
| 앞 2 bytes `\n\n` | 맞음(앞 3 bytes는 `.\n\n`, 빈 줄 정확히 하나) |
| 뒤는 `\n###` 또는 끝 | `\n### ` |
| git blob(LF) 기준 | `git cat-file blob e66fb49:…`로 확인. CR 0, BOM 0, 끝 LF 1개 |
| 추가: D28 절의 첫 하위 절 | `\n## G09a D28` 제목과 AM0 사이 `\n###` 0개 |
| 추가: append only | parent `6a69f8c` blob(499271 B)이 바이트 접두. v1-gap-plan도 parent blob(67790 B)이 접두 |

## 2. 발견(OPEN)

| ID | 심각도 | 위치 | 내용 | 권고 |
| --- | --- | --- | --- | --- |
| P9GP-01 | S3 | 새 검토 문서 머리말 첫 단락(3행) | "D16 inventory 투영은 구 consent G1U 이름을 몰랐다. G1U는 무타입 8열, 앞 3열 PK인 `security_grants`와 … 이뤄진다. 그래서 실제 과거 security 파일 C04 … C05가 투영 단계에서 None으로 떨어졌다"라고 쓴다. 그런데 이 단위가 KNOWN_LEGACY로 분류하는 것은 **유형 지정** `security_grants`다(AM0 제목 "관측된 유형 지정 `security_grants`", 변형 key `G1U_TYPED8_FIRST3_PK`). 실제 30703fe C04의 `security_grants`도 열 type이 있는 형태다(`consent.py`@30703fe 65~77행, R1 §1(4)). 규범의 **무타입** G1U(`UNTYPED8_FIRST3_PK`)는 D28 뒤에도 투영 None으로 미지원이다(범위 r3 §3 Q1, 시험 GU014). 머리말이 "무타입"만 말하고 "유형 지정"을 말하지 않아, 무타입 G1U가 이번에 지원되는 것처럼 읽힌다. 실제 None의 원인도 무타입이 아니라 `security_grants`가 S1 등록 식별자에 없던 것이다 | 다음처럼 고친다. "규범의 G1U는 무타입 8열(앞 3열 PK) `security_grants`이고, 실제 30703fe 파일 C04·C05는 같은 8열에 type을 붙인 유형 지정 형태다. D16 투영은 `security_grants`를 등록 식별자로 몰라 이 파일들을 None으로 떨어뜨렸다. 이 단위는 유형 지정 형태만 KNOWN_LEGACY로 분류하고, 무타입 G1U는 계속 미지원(None)이다." 검토 원문 bytes는 바꾸지 않는다 |

S0·S1·S2는 0건이다. 머리말만 고치면 되므로 시험·제품·R1·R2 원문 bytes에는 영향이 없다. 다만 검토 문서 blob이 바뀌므로 tree와 commit을 다시 만들어야 한다.

## 3. 관찰(OPEN 아님)

- **O-1(스택):** 이 commit의 parent는 OBS1-FIX 후보 `6a69f8c`이고, 그 아래가 RECEIPT-02 `ddbb909`, 그 아래가 main `4d7b297`이다. main에 fast-forward하려면 두 후보가 같은 SHA로 먼저 들어가야 한다.
- **O-2(실행 기준):** G1U의 실행 증거(R1 변이, root B1112 r4·r5)는 4d7b297 tree 기준이다. 6a69f8c 위의 정확 tree 실행 결과는 이 검토 시점에 받지 못했다(원격 CI 진행 중, 미확인).
- **O-3:** R1의 관찰 O-2(catalog FK 파일의 None→INVALID 전환)와 O-3(M6·M8 동치 보강 단언)은 검토 원문에 그대로 실려 있다. 다음 단위 후보로 남는다.

## 4. 한계

- 원격 CI·정확 tree QA는 조회하거나 실행하지 않았다.
- 같은 모델 사이의 검토다(D06 예외). 나는 이 검토를 최종 승인하지 않으며, 통합·공개는 root가 판단한다.
