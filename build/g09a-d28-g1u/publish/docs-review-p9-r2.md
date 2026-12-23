ACCEPTABLE — OPEN: S0 0 / S1 0 / S2 0 / S3 0. R1의 S3 1건(P9GP-01)은 CLOSED다. 새 후보 b1ad8f3은 e66fb49 대비 검토 문서 머리말 1줄만 다르다. commit 메시지, 나머지 6파일, R1·R2 원문 bytes는 그대로다.

# G09a-D28-G1U-PUBLISH-DOCS-R2 재확인(p9)

## 0. 대상·방법

- **검토자:** rcy-claude-p9, root 대기 입력. 범위·구현·공개 묶음에는 관여하지 않았다. 실린 R1·R2 원문은 내 글이므로 바이트 보존만 본다.
- **대상:** commit `b1ad8f3facc060e37ecac454305e6602db9f2235`
  - parent `6a69f8ce3e5cd9e3fc6aebc05a53a2e024432549`, tree `918238e0…`
  - 원격 `task/g09a-d28-g1u-publish-r2`
- **비교 기준:** 이전 후보 `e66fb49`, R1 검토문 `docs-review-p9-r1.md` `aa76843f…`
- **방법:** Git 읽기만 했다(`cat-file`, `diff`, `interpret-trailers --parse`). 시험·원격 조회·하위 에이전트는 0이다. 쓰기는 이 파일 하나다.

## 1. 바뀐 범위

- **diff:** `git diff --stat e66fb49 b1ad8f3`는 `docs/reviews/g09a-legacy-g1u-d28-review.md` 1파일, +1/−1이다. 바뀐 줄은 머리말 3행뿐이다.
- **검토 문서:** blob `6e9fcc24fd6e63c0…`, 25886 B로, 배정 값과 같다. CR은 0이다.
- **R1·R2 원문:** 문서 끝이 `## 검토 R1 원문\n\n` + R1 원문(`4f3ae914…`) + `\n` + `## 검토 R2 원문\n\n` + R2 원문(`02929392…`)과 bytes가 같다. 머리말은 2783 B다.
- **tree:** `git diff --name-status 6a69f8c b1ad8f3`는 R1과 같은 7파일이고, 검토 문서 외 6개 blob은 e66fb49와 같다.
- **commit 메시지:** 본문이 e66fb49와 같다(`diff` 0). trailer는 0이다.

## 2. P9GP-01 판정

| ID | R1 내용 | b1ad8f3 머리말 3행 | 판정 |
| --- | --- | --- | --- |
| P9GP-01 | 머리말이 "G1U는 무타입 8열"이라고만 적어, 이 단위가 분류하는 유형 지정 형태와 계속 미지원인 무타입 G1U를 구별하지 않음 | 다음 네 가지를 구별해 적는다. | **CLOSED.** 원 기록과 맞는다 |
| | | - 규범의 G1U는 무타입 8열(앞 3열 PK)이다. 근거는 범위 r3 §2·§3 Q1이다. | |
| | | - 실제 30703fe C04·C05는 같은 8열에 type을 붙인 유형 지정 형태다. `consent.py`@30703fe 68~71행에서 내가 직접 확인했다. | |
| | | - D16 투영이 `security_grants`를 등록 식별자로 몰라 None으로 떨어뜨렸다. S1 토큰 변경과 R1 변이 M1이 근거다. | |
| | | - 이 단위는 유형 지정 형태(변형 key `G1U_TYPED8_FIRST3_PK`, 범위 r3 고정 literal)만 KNOWN_LEGACY로 분류하고, 무타입은 계속 None이다(시험 GU014). | |

## 3. 관찰(OPEN 아님)

- **O-1:** 새 문장 "유형 지정 형태만 KNOWN_LEGACY로 분류"는 형태 수준의 말이다.
  - 유형 지정이라도 AM0 profile 4개에 맞지 않는 조합은 None이다: C05(trio+GR+V1, CONS2 없음), GR 단독, L 동거.
  - 같은 머리말 아래 단락이 "C05는 계속 미지원(None)"을 따로 적으므로 오해의 여지는 작다. 문구를 고칠 필요는 없다.
- **O-2:** R1 관찰 O-1(스택: 6a69f8c → ddbb909 → main 4d7b297)과 O-2(정확 tree 원격 CI 미확인)는 그대로다.

## 4. 한계

- 원격 CI·정확 tree QA는 조회하거나 실행하지 않았다.
- 같은 모델 사이의 검토다(D06 예외). 나는 이 재확인을 최종 승인하지 않으며, 통합·공개는 root가 판단한다.
