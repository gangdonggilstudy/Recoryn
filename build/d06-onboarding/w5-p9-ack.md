ACK rcy-claude-p9 w5:p9

작성 2026-12-22, 새 Claude 대화(이전 Codex w5:p9의 대화 기억 없음). 이 파일 외 쓰기 0, Git 조작 0, Herdr 조작 0.

## 역할

- 작업자 rcy-claude-p9(w5:p9). D06에 따라 이전 Codex w5:p9(전 X00) 자리를 새 Claude 세션으로 이어받았다.
- 예정 역할: 문서 초안과 조사(사례 문서, gap 문서, 검토 문서, 배정 행 초안, 진단 조사). `build/orchestrator-current.json` `directive_D06.roles_plan`의 w5:p9 항목과 같다.
- 오케스트레이터는 w5:pC rcy-claude04다. 공유 Git, 배정표, 공용 계약, 통합, 공개, 최종 판정은 오케스트레이터만 한다.

## 배정 ID

없음, 읽기 전용 대기.

## 수정 가능한 파일

- 이번 지시(교육·ACK)로 쓸 수 있는 파일은 `build/d06-onboarding/w5-p9-ack.md` 하나다.
- 그 밖의 파일은 실제 배정을 받기 전에는 쓰지 않는다.

## 수락 기준(이 ACK)

1. 첫 줄이 `ACK rcy-claude-p9 w5:p9`이다.
2. 역할, 배정 ID, 수정 가능한 파일, 수락 기준, 미검증 사항, 읽은 문서 목록, 이해한 금지 규칙을 한국어로 적는다.
3. 이 파일만 새로 만들고 다른 파일, Git 인덱스, 브랜치, 미추적 보류 4건은 건드리지 않는다.
4. 화면 요약을 짧게 남기고 대기한다. 자기 결과를 최종 승인하지 않는다(판정은 오케스트레이터).

## 현재 상태 확인(읽기만, 판정 아님)

- `git status --short`: 미추적 4건뿐이다. `docs/reviews/g09a-readiness-cross-review.md`, `docs/reviews/g09a-readiness-review.md`, `docs/testing/g10-export-split-cases.md`, `docs/testing/g14-retention-diagnostics-cases.md`. staged 0, 수정된 추적 파일 0.
- HEAD `cf1e561` (`feat: classify four legacy Library and Content constructor prefixes`). 이 commit에 D27의 8파일(schema, unit, fixture, property, cases, gap, 검토 문서, 배정표)이 들어 있다. 배정표의 G09a-D27-PUBLISH 행은 작성 시점의 `DOC_REVIEW_QA_PUBLISH_PENDING`을 그대로 담고 있다. 자기 SHA를 넣지 않는 규칙에 따른 것으로 보이며, 충돌로 보지 않았다.
- G04-F3-HOLD-U2-FIX-R15: `fix-r15/report.md` 첫 줄은 PENDING이다. 정확 23 QA는 정적 3종, coverage 7종, wheel이 PASS였다. 전체 suite 5 FAIL(G16-S-176..180)은 BASE부터 있던 `senv` fixture의 감사 영수증 만료 결함으로 분류돼 있다. 비작성자 검토자는 아직 정해지지 않았다.
- 정확 25 QA `fix-r15/qa-exact25-r1`(spec `spec-exact25-r15-audit.json`, tree `9380c0fa…`, QA commit `5175a38d…`)은 2026-12-22T13:52:13Z에 시작됐다. 내가 읽은 시점(13:52:39Z 무렵)에는 정적 3종만 exit 0이었고 pytest가 진행 중이었다. console log는 0 bytes였다. 결과는 판정하지 않았다.
- TEST-G16S-AUDIT-01: `qa-exact1-r1/qa.json`의 기록은 tree `2239303c…`, QA commit `60dc8905…`, 31239 passed, coverage 7종 PASS(all line 93.82%, branch 87.62%), wheel PASS, `all_exit_zero: true`, `shared_repo_writes: 0`이다. orchestrator-current의 "작성자 게이트 통과" 기록과 일치한다.
- 관찰 1건: `build/test-g16s-audit-01/report.md`의 첫 줄은 아직 "작성자 게이트 진행 중(… QA 실행 중). 결과가 나오면 이 첫 줄을 갱신한다"이다. QA 완료 결과가 보고서 본문에 반영되지 않았다. 고칠지는 작성자(오케스트레이터)가 판단할 일이고, 나는 수정하지 않았다.

## 미검증 사항

- 위 QA 수치는 파일에 기록된 값을 읽기만 한 것이다. 재실행이나 독립 재현은 하지 않았다.
- exact25 QA의 최종 결과는 미확인이다(진행 중).
- 원격 ref와 CI 상태는 직접 조회하지 않았다. D06과 orchestrator-current의 기록(`cf1e561` = 원격, CI success)을 전사한 것이다.
- `HERDR_ENV`, `herdr --skill`, pane 목록은 확인하지 않았다. 이번 지시는 다른 pane 입력과 세션 제어를 금지하며, Herdr를 쓸 필요가 없었다.
- 온보딩 필수 문서 중 일부는 절 제목과 핵심 절만 읽었다(아래 목록에 표시). 실제 배정을 받으면 그 범위의 문서를 다시 정독한다.
- `docs/reviews/`(98개 파일)는 배정과 관련된 것만 읽는 규칙이라 이번에는 읽지 않았다.

## 읽은 문서

정독:

1. `AGENTS.md`
2. `docs/collaboration/onboarding.md`
3. `docs/design-input-v1.md`
4. `docs/collaboration/workflow.md`
5. `docs/validation-plan.md`
6. `docs/quality-system.md`
7. `docs/testing/case-space.md`
8. `docs/collaboration/push-units.md`
9. `D:/project/Maestryn/directives/D06-2026-12-22-all-claude-sessions.md`
10. `build/orchestrator-current.json`의 `directive_D06` 항목(그리고 `pending_assignment_table_updates_after_HP03`, `status` 값)
11. `build/g04-f3-hold-u2-implementation/fix-r15/report.md`(전문)
12. `build/test-g16s-audit-01/report.md`(전문)
13. 두 QA의 `qa.json`(`qa-exact1-r1`, `qa-exact25-r1`)

부분 읽기:

- `docs/collaboration/assignments.md`: 머리말, H04 절, H02 절, H03 절의 머리와 최근 행(1~60행), 절 제목 목록, `TEST-G16S`·`FIX-R15`·`D06`·`G04-F3-HOLD-U2` 검색(배정표에는 두 현재 단위 행이 아직 없다).
- `docs/architecture-v1.md`: 머리, 제품 범위와 원칙, 전문가 검토, 개발 단계와 완료 기준, 결정 기록 ADR01~ADR17. 나머지는 절 제목만.
- `docs/implementation/product-contracts.md`: 진행 단위, 공통 경계, B10, 완료 추적. B11~B14는 절 제목만.
- `docs/implementation/product-results.md`: 머리, 기존 기준, 외부 검증과 배포 조건. 나머지는 절 제목만.
- `docs/implementation/p0-results.md`, `p0-contracts.md`: 절 제목만.

## 이해한 금지 규칙

- 배정된 파일만 쓴다. 다른 파일의 문제는 직접 고치지 않고 경로와 수정 제안을 보고한다. 공용 계약 변경은 영향과 대안을 먼저 보고하고 재배정을 받는다.
- `git add`, commit, push, merge, reset, clean, stash, checkout을 하지 않는다. 다른 세션의 변경을 취소하지 않는다. 미추적 보류 4건을 건드리지 않는다.
- 승인 대화상자에 대신 답하지 않는다. pane, 탭, 세션, 서버를 만들거나 끄지 않는다. 다른 작업자 pane에 입력하지 않는다.
- 하위 에이전트와 새 세션 재위임은 오케스트레이터의 명시 배정이 있을 때만 한다.
- 실음성 캡처, 모델 다운로드, 유료·외부 네트워크 호출을 하지 않는다.
- 자기 결과를 최종 승인하지 않는다. 작성 세션과 검토 세션은 달라야 하고, 한 세션이 여러 페르소나를 맡아도 검토자 1명으로 센다.
- D06 예외: Codex↔Claude 교차 모델 검토는 "작성자가 아닌 다른 Claude 세션"의 검토로 대신하고 프로젝트가 D06 예외로 기록한다. 같은 모델의 검토이므로 독립성의 한계를 숨기지 않는다.
- 제품 불변식: 녹음 저장과 AI 독립, 마이크·시스템 원본 분리 보존(변환은 파생), 외부 전송 기본 차단과 동의·다운로드 구분, 비밀은 Credential Manager(SQLite, 설정, 로그, 내보내기에 넣지 않음), 손실·복구·성능·호환성은 시험 없이 보장하지 않음, 파일 저장 완료와 전원 장애 내구성 구분, VoiceLocal 소스 없이 이관 완료를 주장하지 않음.
- 시험 변경은 case-space의 분할, 분모, 독립 oracle을 먼저 쓴다. line/branch 수치만으로 충분성을 승인하지 않는다. 정의, 예시, 생성 개수, 실제 실행을 구분한다. 실행 로그 없이 통과로 기록하지 않는다.
- 부분 stage된 workspace의 시험 결과를 commit 결과로 쓰지 않는다. 문서 작업에 의미 없는 구현 시험을 더하지 않는다.
- commit 메시지 trailer와 attribution 금지(사용자 지시)는 오케스트레이터 영역이며, 나는 commit하지 않는다.
- 모든 보고는 한국어로 한다. Claude 사용 한도 화면이 나오면 멈추고 그 사실만 남긴다.

## 오케스트레이터에게 확인할 사항

1. H04의 세션 표는 w5:p9를 "Codex (전 X00)"로 적고, 그 자리의 자기 작성물(GS-P04a, D19 root companion, D19 root 결정·scope 문서)의 독립 검토를 금한다. 나는 새 세션이지만 같은 자리를 잇는다. 이 제한을 이전 p9 작성물 전체(D26·D27 범위 초안, 문서 초안, V1-NEXT-SURVEY, G04-F3-HOLD 선택지·설계 메모 등)로 넓혀 적용할지 정해 주기 바란다. 정하기 전까지 이전 p9 작성물의 독립 검토는 맡지 않는 쪽으로 보수적으로 해석한다.
2. 이전 p9의 진행 중 작업(예: D27의 p9 v2 QA 역할)은 `cf1e561` 공개로 끝난 것으로 이해한다. 이어받을 미완 p9 작업이 있으면 새 배정으로 알려 주기 바란다.
3. U2 보고서의 "문서 4의 갱신(p9 final은 fix-r5 기준)"이 내 첫 문서 초안 후보로 보인다. 배정이 오면 그 기준판과 정확한 소유 파일을 함께 받기 원한다.
