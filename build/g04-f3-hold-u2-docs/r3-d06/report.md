**DRAFT_READY — G04-F3-HOLD-U2-DOCS-R3-DRAFT / 문서 4개의 다음 판 LF 후보 조립 완료(BASE cf1e561). 자리표시 `[r7 판정 대기]`·`[정확25 QA 결과 대기]`가 남아 있고, 자기 최종 승인은 0이다.**

작성 rcy-claude-p9(w5:p9, D06 새 Claude 세션). final 초안을 쓴 것은 같은 pane의 이전 Codex 세션이다. 배정은 root rcy-claude04가 했다(`build/d06-onboarding/assign-r1-sent.jsonl` p9 항목, 2026-12-22T13:56:49Z). D07 보충에 따라 사실 대조를 같은 세션의 하위 에이전트 2개로 병렬 처리했다. 이 대조는 비작성자 검토가 아니다. 다음 게이트는 p8 문서 검토(예정)와 root 판정이다.

## 산출

| 파일 | bytes | raw=LF SHA256 | 형태 |
| --- | ---: | --- | --- |
| `candidate/g04-management-commit-boundary.md` | 29554 | `b532bdd1975d3bc94bbcfe7231ac7920fd0f36ccd0d5484f97b2a9c8549eab55` | 새 문서(BASE에 없음). final 16754B 대비 +65/−18줄 |
| `candidate/g04-unfinished-session-cases.md` | 170547 | `a23eefb55e0ea081f6c68f34d66aecb1a5e894c0b2f984f052deda323c057557` | BASE 133624B(`52d2d4d5…`) byte 보존 + `\n` + §19 |
| `candidate/g04-f3-hold-review.md` | 84417 | `3059428311379dfbed18252c6c1e3ccc90c39768f3df170c37af44a62d9799c8` | 새 문서. 새 머리말 + r1~r6 원문 byte 그대로 |
| `candidate/assignments.md` | 376245 | `727903b8e72637812f0156f4cc8401d9a6622d07d13a8ccf63d925252e17a1dc` | BASE 368494B(`dc167e8b…`) + 15행 + 상태 칸3. 역변환하면 BASE와 같음 |
| `sources.md` | — | `814bb64a…` | 원 기록 S01~S38(경로·hash)과 문서별 변경→근거 대응표 |
| `work/` | — | 생성기 `make_r3.py` `9b8eced5…`, 검사기 `check_r3.py` `425b7bda…`, 증명 `docs-proof-r3.json` `aa88a494…`, 치환 기록 `cases-replacements-r3.json` `896eba5a…`, AST 집계 `audit-global-policy.json` `6fe673fb…`, 대조 반영 `factcheck-fixes-A.json` `b9eb7953…`·`-B.json` `42567cf5…`, 조각 5개, BASE 추출 2개 | 재생성 가능한 조립 자료 |
| `factcheck/A.md`·`B.md` | — | `c55021ba…`·`7519978c…` | 하위 에이전트 사실 대조 원문(반영 전 결과) |

네 후보 모두 CR0, 끝 줄바꿈이 있다. 생성기는 다음을 assert한다.
- final 입력 4개의 pin과 r1~r6 원문 hash
- r1~r4 원문이 final 조립본의 bytes와 같음
- 두 새 문서가 BASE에 없음
- 사례 문서의 BASE 접두가 그대로임
- 배정표가 BASE로 역변환됨

`final/`과 원 후보·원 보고서는 고치지 않았다.

## 반영한 이력

final은 FIX-R5와 r4(RECHECKED_ACCEPTABLE) 시점에 멈춰 있었다. 그 뒤의 이력을 원 기록에서 옮겼다(근거는 `sources.md` §2).

- **QA와 범위 개정·결정:** 정확19 QA-R1 FAIL, U2-AM2(SEAL_CAPACITY 4→5), U2-AM3(외부 시험3 관측 적응, seal_phases 불변·정상 append 연결0 복원), R7-DEAD-01, U2-AM4(close ACK 관측1, R8HAND01, R8DIAG01), R12-ACK01(비capture 조회의 query-only proof), R13HAND01(시험 계약 귀결 ①~④).
- **fleet 판정:** AM3-R01~R06, R9HAND02와 첫 오류 정정 사전 승인, REG01, r6의 try-only 경합 명확화.
- **작성자 보고:** FIX-R6~R15 각 보고의 판정·수치·원 실패 보존. FIX-R14·R15는 root가 D05로 직접 작성했다. 정확23은 runtime7+시험12+문서4다.
- **재확인:** r5 U2P-R-05 S2(GS02 재현, 6 KILLED), r6 U2P-R-06 S2(GS02 tick 조회 거부, 05 원인 정정 확인, 4 KILLED/1 MASKED). r7은 자리표시로 두었다.
- **U2P-PERF-01:** 관찰로 기록했다. 수용 판단은 비작성자 검토와 PM에게 있고, r7 의견은 자리표시로 두었다.
- **의존 단위 TEST-G16S-AUDIT-01:** UI 5 FAIL의 원인 분류와 정확1 QA를 반영했다. 분류한 주체가 작성자 root임을 밝혔다.
- **D06 표기:** 같은 pane·다른 세션, 같은 모델 검토는 D06 예외이며 인간 전문가·실장비를 대체하지 않는다는 문구를 넣었다(root 답변 ①②).
- **배정표:** 새 행 4개(D05-D06-U2-ROLE-CHANGE, G04-F3-HOLD-U2-ROOT-DECISIONS, G04-F3-HOLD-U2-QA-R1, U2P-PERF-01)를 넣었다. 교체 행은 3개(IMPLEMENTATION, PRODUCT-REVIEW, PUBLISH)다. TEST-CODEC-ORDER-S3는 "후속 Codex 미배정"을 D06에 맞춰 한 곳만 고쳤다. 그 밖의 final 행 7개와 상태 칸 2개는 그대로 두었다. U1-U2-PROGRESS 상태 칸은 갱신했다.

## 검증

- **정적 검사(`check_r3.py`):** 표 열 수·상대 링크 존재·build 링크 금지·금지 패턴(trailer, TODO, CR) 모두 문제0이다. 배정표 BASE 545행(GS06 행)의 기존 열 불일치 1건은 BASE에 원래 있던 것이며 건드리지 않았다.
- **사실 대조 A(boundary·검토 머리말):** MISMATCH 4 / OVERSTATED 3 / MATCH 61이었다. 7건 모두 원문을 직접 확인한 뒤 반영했다(10개 치환). 주요 정정은 다음과 같다.
  - R15를 "제품 후보"가 아니라 "작성 후보(root 인수 전)"로 썼다.
  - BASE 의미 복원 주체를 FIX-R6-CONT로 바로잡았다.
  - 손 기대 변경을 빠짐없이 열거했다.
  - UI 분류 주체가 root이고 비작성자 검토는 별도임을 밝혔다.
  - U2P-PERF-01의 "수정 시험"과 판단 주체를 넣었다.
  - r7이 보는 변경의 작성자를 R12/R13 pA, R14/R15 root로 고쳤다.
  - 의존 단위가 사례 문서도 고친다는 점을 넣었다.
  - NOT RUN에 full/coverage7/wheel을 더했다.
- **사실 대조 B(사례 조각·치환·배정표 행):** MISMATCH 3 / OVERSTATED 1 / MATCH 77이었다. 4건 모두 원문을 확인해 반영했다.
  - 배정 시각을 13:56:49Z로 고쳤다(fleet 336행 정정).
  - 정상 append 연결0 복원 주체를 FIX-R6-AM3로, F5 손 값 재유도 주체를 FIX-R6-CONT로 바로잡았다.
  - "문서 검토 p8"을 "p8(예정)"로 썼다.
  - A와 같은 종류의 표현 4곳도 사례 조각과 행에서 함께 고쳤다.
- **수치 재계산:** B는 storage branch 1741/1954·1761/1954와 G16-S 구간 시간을 raw coverage.json·junit에서 다시 계산해 일치를 확인했다. A는 S01~S33, B는 S01~S33·S35·S36의 hash를 직접 계산해 sources.md와 일치함을 확인했다(S34 fleet 로그는 append-only라 제외).
- **반영 뒤 재대조:** 반영 뒤의 최종 후보는 하위 에이전트가 다시 대조하지 않았다. 반영분은 내가 원문 행과 대조한 정확 치환이다.
- **실행하지 않은 것:** 제품 시험·전체 suite·coverage·mutation·QA는 0이다(root 정확25 QA 진행 중 제한 준수). 동시 시험 프로세스도 0이다.

## 자리표시

| 자리표시 | boundary/cases/review/assignments | 채울 근거 |
| --- | --- | --- |
| `[r7 판정 대기]` | 3/5/3/5 | pB recheck-r7 원문과 root 판정. 검토 문서에는 R7 verbatim 절을 생성기 `REVIEWS` 목록에 더해 붙인다 |
| `[정확25 QA 결과 대기]` | 1/1/0/2 | `fix-r15/qa-exact25-r1/qa.json`과 root 판정 |

배정에서 지정한 자리표시는 `[r7 판정 대기]`뿐이다. 정확25 QA가 작성 시점에 실행 중이어서(정적3만 결과 있음) 결과 문장을 추정으로 채우지 않으려고 `[정확25 QA 결과 대기]`를 추가로 썼다. 이 방식을 받아들일지는 root가 정한다. PRODUCT-REVIEW 행은 상태 칸의 첫 토큰이 자리표시다. r7을 반영할 때 대문자 상태 토큰으로 바꿔야 한다.

## root에게 확인할 사항

1. **pB r7 배정문의 작성자 표기:** pB 배정문(`assign-r1-sent.jsonl` w5:pB 항목)에는 "이 네 보고서의 작성자는 root"라고 적혀 있다. 원 보고서(`fix-r12/report.md`·`fix-r13/report.md` 3행)와 fleet 322·324행 기준으로 R12/R13의 작성자는 pA이고, root는 R14/R15만 썼다. 이 초안은 원 보고서를 따랐다. r7 검토자에게 정정할지는 root가 판단할 일이다.
2. **변하는 원 기록:** S22 `fix-r15/report.md`(`63b7af5f…`)와 S32 TEST-G16S-AUDIT-01 보고(`cfaf44a9…`, 작성 중 첫 줄이 PENDING에서 REVIEW_READY로 바뀜)는 작성 시점의 raw다. 공개 전에 다시 pin해야 한다. fleet 로그도 append-only라 hash가 바뀐다.
3. **TEST-G16S-AUDIT-01과의 순서:** 이 단위의 행은 넣지 않았다. 그 보고는 "먼저 공개할 수 있다"고 한다. 그 단위가 assignments.md를 먼저 바꾸면 이 배정표 후보를 새 BASE에서 다시 생성해야 한다(생성기의 BASE·HEADER 상수 변경).
4. **새 행 4개의 채택 여부:** ROLE-CHANGE, ROOT-DECISIONS, QA-R1, U2P-PERF-01은 원장 공백을 메우려는 제안이다. 빼도 다른 행은 성립한다.
5. **QA-R2:** 진행 중인 정확25 QA의 spec은 final 문서4를 담고 있다. r3 문서를 채택하면 정확 tree QA-R2가 따로 필요하다.
6. **D08 기록:** fleet 로그 끝에 D08 백업 기록이 보였다(task/g04-f3-hold-u2 `85a16d4`, CI running). 이 초안에는 반영하지 않았다. 공개 방식이 바뀌면 PUBLISH 행을 다시 써야 한다.

## 미검증·한계

- R6-CONT·R6-AM3·R7 등 일부 긴 보고서는 판정 줄·요약·관련 절만 읽었다. 세부 표 전체를 대조하지는 않았다.
- final에서 그대로 둔 문장(FIX-R1~R5 이력, inspector 행 등)은 다시 대조하지 않았다. inspector 행 4개는 `orchestrator-current.json` in_progress(U0 PARTIAL·P1 HELD)와 모순이 없음만 확인했다.
- 하위 에이전트 대조는 같은 세션의 일부라 독립 검토가 아니며, 같은 모델이라는 한계가 있다. 문서 의미의 최종 승인은 p8 검토와 root 판정이다.
- 실음성·모델·유료/외부 네트워크 호출은 0이다.

## 규칙 준수

- 쓰기는 `build/g04-f3-hold-u2-docs/r3-d06/` 안에서만 했다. 하위 에이전트도 각자 `factcheck/A.md`·`B.md` 하나씩만 썼다.
- `git cat-file`/`ls-tree`/`diff --no-index` 읽기만 했다. add·commit·push·merge·reset·clean·stash·checkout은 0이고, `git status`는 배정 시작 때와 같다(미추적 보류 4건).
- 공유 src/tests/docs·배정표·final·원 후보·Claude 자동 메모리·herdr·다른 pane 쓰기와 조작은 0이다.
