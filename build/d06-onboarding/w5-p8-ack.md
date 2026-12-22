ACK rcy-claude-p8 w5:p8

- 작성: 2026-12-22, rcy-claude-p8(w5:p8, D06에 따른 새 Claude 대화). 이 파일은 교육 확인(ACK)이며 작업 결과나 검토 판정이 아니다.
- 신원 확인: `HERDR_ENV=1`, `HERDR_PANE_ID=w5:p8`, `HERDR_WORKSPACE_ID=w5`, `HERDR_TAB_ID=w5:t4`, cwd `D:\project\Recoryn`, 브랜치 `main`, HEAD `cf1e561`.

## 1. 역할

- 예정 역할: **문서 검토**. 작성자가 아닌 세션으로서 사례 문서, 검토 문서, 배정 행, 보고서의 전사 정확성(수치·hash·ID·상태·링크가 원 산출물과 맞는지)을 검토한다. 근거는 `build/orchestrator-current.json`의 `directive_D06.roles_plan`("w5:p8": "docs review")이다.
- 지금은 실제 배정이 없다. 오케스트레이터가 ACK를 확인한 뒤 배정을 따로 보내면 그때 시작한다.

## 2. 배정 ID

없음, 읽기 전용 대기.

## 3. 수정 가능한 파일

- `build/d06-onboarding/w5-p8-ack.md`(이 파일) 하나뿐이다.
- 그 밖의 파일은 쓰지 않는다. 같은 폴더의 `send_onboarding.py`, `sent.jsonl`, 미추적 보류 4건, 배정표, 보고서, 산출물 모두 해당된다.

## 4. 수락 기준(이번 ACK)

1. 첫 줄이 정확히 `ACK rcy-claude-p8 w5:p8`이다.
2. 한국어로 역할, 배정 ID, 수정 가능한 파일, 수락 기준, 미검증 사항, 읽은 문서 목록, 이해한 금지 규칙을 적는다.
3. 이 파일 말고는 쓰지 않는다. Git 인덱스·브랜치·작업 트리의 다른 파일이 작성 전과 같다.
4. 자기 결과를 최종 승인하지 않는다. ACK의 수락 여부는 오케스트레이터가 판정한다.

## 5. 현재 상태 확인(읽기만)

`git status --short` 결과(작성 직전):

```text
?? docs/reviews/g09a-readiness-cross-review.md
?? docs/reviews/g09a-readiness-review.md
?? docs/testing/g10-export-split-cases.md
?? docs/testing/g14-retention-diagnostics-cases.md
```

- HEAD `cf1e561`. staged 변경 0, tracked 수정 0, 미추적 보류 4건. 지시 및 D06 기록과 같다. 보류 4건은 열거나 수정하지 않았다.
- 작성 후 다시 확인: `git status --short`는 위 4줄 그대로이고 HEAD는 `cf1e561`이다. `git check-ignore -v`로 보면 이 파일은 `.gitignore:13:build/` 규칙의 무시 대상이라 `git status`에 나타나지 않는다.

## 6. 읽은 문서 목록

| 순서 | 문서 | 읽은 범위 |
|---|---|---|
| 1 | `AGENTS.md` | 전체(세션 컨텍스트로 제공됨) |
| 2 | `docs/collaboration/onboarding.md` | 전체 |
| 3 | `docs/design-input-v1.md` | 전체 |
| 4 | `docs/architecture-v1.md` | 전체 |
| 5 | `docs/collaboration/workflow.md` | 전체 |
| 6 | `docs/collaboration/assignments.md` | 1~45행(머리말, H04 전체, H02, H03 서두와 표 첫 행들), 46~70행과 465~489행은 각 행 앞부분만 |
| 7 | `docs/validation-plan.md` | 전체 |
| 8 | `docs/quality-system.md` | 전체 |
| 9 | `docs/testing/case-space.md` | 전체 |
| 10 | `docs/collaboration/push-units.md` | 전체 |
| 11 | `docs/implementation/product-results.md` | 1~30행만 |
| 12 | `D:/project/Maestryn/directives/D06-2026-12-22-all-claude-sessions.md` | 전체 |
| 13 | `build/orchestrator-current.json` | `directive_D06` 항목 전체, 최상위 key 목록 |
| 14 | `build/g04-f3-hold-u2-implementation/fix-r15/report.md` | 전체 |
| 15 | `build/test-g16s-audit-01/report.md` | 전체 |

읽지 않은 것(배정이 정해지면 그 범위에 맞춰 먼저 읽겠다):

- 온보딩 7번의 구현 배정 전제 문서: `product-contracts.md`, `p0-contracts.md`, `p0-results.md`. `product-results.md`는 30행 이후를 읽지 않았다.
- 온보딩 5번의 배정 관련 `docs/reviews/` 문서: 배정이 없어 고르지 않았다.
- `assignments.md`의 나머지 행(711행 가운데 일부만 읽음).
- Herdr `herdr --skill`, `herdr --help`: 이번 지시는 pane 조작을 금지하므로 열지 않았다. Herdr를 써야 하는 배정이 오면 그때 먼저 읽는다.

## 7. 이해한 현재 단위(보고서 원문 요약, 검증 아님)

- **G04-F3-HOLD-U2 FIX-R15** — PENDING. 작성자는 rcy-claude04(D05로 직접 작성)이다. R14 대비 바뀐 것은 `tests/unit/test_library_db_lanes.py`(+260/−0, storage branch coverage 보강) 1파일이다. 정확 23 QA 결과는 정적 3종 PASS, coverage 7종 PASS(storage branch 90.12%), wheel PASS다. 전체 suite는 31323 PASS / 5 FAIL이고, 5 FAIL은 `test_device_policy_ui.py` G16-S-176..180이다. 보고서는 이를 BASE부터 있던 fixture 잠복 결함(타이머 정지로 감사 영수증 30초 만료)으로 분류한다. 남은 일은 TEST-G16S-AUDIT-01을 포함한 재QA, 비작성자 제품 재확인(U2P-PERF-01 포함), 문서 4 갱신, QA-R2, 공개, CI다.
- **TEST-G16S-AUDIT-01** — 작성자 게이트 통과, 비작성자 검토 대기. 작성자는 rcy-claude04이다. `tests/ui/test_device_policy_ui.py`(+14/−0)와 `docs/testing/g16-device-policy-cases.md`(§10.4 1항목)를 바꿨다. 정확 code tree QA 결과는 31239 PASS / 0 FAIL, coverage 7종·정적 3종·wheel PASS다(tree `2239303c…`). 수명 단축 기제 시험으로 원본 FAIL과 수정본 PASS를 대조했다. mutation 실행은 0이다.
- 두 단위 모두 작성자가 w5:pC이다. 따라서 D06 예외에 따라 비작성자 검토는 w5:pC가 아닌 Claude 세션이 맡아야 한다.

## 8. 이해한 금지 규칙

- 쓰기 범위: 배정된 파일만 쓴다(지금은 이 ACK 1개). 다른 파일의 문제는 고치지 않고 경로와 수정 제안만 보고한다. 공용 계약을 바꿔야 하면 먼저 영향과 대안을 보고하고 재배정을 받는다.
- Git: `git add/commit/push/merge/reset/clean/stash/checkout`을 실행하지 않는다. 다른 세션의 변경을 취소하지 않는다. 인덱스와 브랜치를 건드리지 않는다. commit, push, 배정표 수정은 오케스트레이터만 한다(commit trailer 금지 규칙 포함).
- 세션·도구: 승인 대화상자에 대신 답하지 않는다. pane, 탭, 세션, 서버를 만들거나 끄지 않는다. 다른 작업자 pane에 입력하지 않는다. 하위 에이전트나 새 세션 재위임은 명시 배정이 있을 때만 한다.
- 제품·외부: 실음성 캡처, 모델 다운로드, 유료·외부 네트워크 호출을 하지 않는다. 비밀을 SQLite, 설정, 로그, 내보내기에 넣지 않는다.
- 제품 불변식: 원본 트랙 분리 보존, 녹음과 AI 분리, 외부 전송 기본 차단, Credential Manager 비밀 계약, 시험 없는 손실·복구·성능 보장 금지, 파일 저장 완료와 전원 장애 내구성 구분, VoiceLocal 소스 없이 이관 완료 주장 금지.
- 검토 독립성: 자기 결과를 최종 승인하지 않는다. 자체 검증 로그를 베껴 승인하지 않고, 요구사항과 명세를 먼저 읽은 뒤 반례를 만든다. 한 세션이 여러 페르소나를 맡아도 검토자 1명으로 센다. 발견 사항은 S0~S3 심각도와 `OPEN → FIXED → RECHECKED → CLOSED`로 기록하며, 수정자가 단독으로 닫지 않는다.
- 증거: 실행 로그가 없으면 통과로 기록하지 않는다. line/branch 수치만으로 충분성을 승인하지 않는다. 분모, 제외, oracle 독립성, mutant 검출을 확인한다. 정의, 예시, 생성 개수, 실제 실행을 구별한다. 문서 리뷰는 확인한 버전(hash)과 지적·해결 근거를 남긴다.
- 한도: Claude 사용 한도 화면이 나오면 멈추고 그 사실만 남긴다. 보고는 모두 한국어로 한다.

## 9. 미검증 사항

- 두 보고서의 수치, hash, tree, QA commit은 보고서 본문만 읽었다. `qa.json`, `junit.xml`, `coverage.json`, spec 파일과 대조하지 않았고 재실행도 하지 않았다.
- `build/g04-f3-hold-u2-implementation/fix-r15/qa-exact25-r1/`이 있다(mtime 2026-12-22 22:52, `qa-exact25-r1.console.log` 0 bytes). 진행 중인지, 중단됐는지, 끝났는지는 판단하지 않았다.
- §6에 적은 미독 범위는 아직 이해했다고 주장하지 않는다.

## 10. 오케스트레이터 확인 요청(질문과 관찰, 판정 아님)

1. **작성자 독립성의 단위.** 예전 Codex가 w5:p8 자리에서 작성하거나 검토한 산출물이 있다(예: G09a-D27-PRODUCT-REVIEW, 여러 docs-review). 새 Claude 대화인 이 세션이 그 산출물을 검토하게 되면 "작성자와 다른 세션"으로 보는지 확인을 요청한다. pane ID는 같고 대화와 모델은 다르다.
2. **재QA 범위 표기 차이.** FIX-R15 report 1행은 "정확 23+1 재QA"라고 쓴다. TEST-G16S-AUDIT-01 report 51행과 파일명 `spec-exact25-r15-audit.json`은 "정확 25(U2 23 + 이 단위 2)"다. +1(시험 코드만)과 +2(시험과 사례 문서)가 다르다. 정본을 어느 쪽으로 할지 확인을 요청한다.
3. **D06 이후 갱신이 필요해 보이는 문구**(소유자가 아니어서 고치지 않았다):
   - FIX-R15 report 3행 "비작성자 검토 미정(Codex 한도 해제 뒤 pB 예정)"
   - AUDIT report 51행 "qa-exact25-r1에서 진행 중": D06 기록은 2026-12-12 재부팅으로 백그라운드 QA가 사라졌다고 적는다.
   - `assignments.md` H04 표의 "w5:p8 / w5:pA / w5:pB Codex": 이미 계획된 갱신이면 무시해도 된다.

대기 중이다. 배정이 오기 전에는 아무 파일도 더 쓰지 않는다.
