ACK rcy-claude-pb w5:pB

작성 2026-12-22. D06 작업자 온보딩(교육과 ACK) 결과. 작업 배정이 아니며 이 파일 외에는 아무것도 쓰지 않았다.

## 신원과 역할

- 세션: 새 Claude 세션. 환경 변수로 `HERDR_ENV=1`, `HERDR_PANE_ID=w5:pB`, `HERDR_WORKSPACE_ID=w5`, `HERDR_TAB_ID=w5:t5`를 확인했다. terminal ID `term_66339168053d2c`는 `build/orchestrator-current.json`의 기록이며, herdr 명령을 실행하지 않았으므로 직접 대조하지 않았다.
- 예정 역할(`directive_D06.roles_plan`): 제품·시험의 비작성자 검토, 정확 tree QA 실행. 실제 역할은 별도 배정으로 확정된다.
- 이전 Codex 작업자의 대화, 기억, agent 이름은 이어받지 않았다. 판단 근거는 저장소 파일뿐이다.

## 배정과 범위

| 항목 | 내용 |
| --- | --- |
| 배정 ID | 없음, 읽기 전용 대기 |
| 수정 가능한 파일 | `build/d06-onboarding/w5-pB-ack.md` 이 파일 하나 |
| 이번 지시의 수락 기준 | ① 첫 줄이 `ACK rcy-claude-pb w5:pB`다. ② 역할, 배정 ID, 수정 가능 파일, 수락 기준, 미검증 사항, 읽은 문서, 금지 규칙을 한국어로 적는다. ③ 이 파일 외 쓰기 0, Git 조작 0, 다른 pane 입력 0이다. ④ 화면에 짧게 요약하고 대기한다 |
| 경우의 수·push 항목 | 배정이 없어서 해당 없음. 입력 인자, 분모, oracle, 선택 계층, push ID, 소유 파일, 필수 게이트는 배정을 받은 뒤 먼저 작성한다. 추정 통과로 채우지 않는다 |

## 현재 상태 확인(읽기만 함)

- `git status --short`: 미추적 보류 4건만 있다(`docs/reviews/g09a-readiness-cross-review.md`, `docs/reviews/g09a-readiness-review.md`, `docs/testing/g10-export-split-cases.md`, `docs/testing/g14-retention-diagnostics-cases.md`). 이 4건은 건드리지 않았다.
- HEAD `cf1e561f8972f19c72f1417590fca8e69cdb6cde`, 브랜치 `main`, staged 0. 이 파일을 쓰기 전 `build/d06-onboarding/`에는 `send_onboarding.py`와 `sent.jsonl`만 있었고, 두 파일은 열지 않았다.
- 현재 단위 두 개는 보고서와 산출물 목록만 읽었다.
  - **G04-F3-HOLD-U2-FIX-R15**: PENDING. 작성자 rcy-claude04(root, D05 직접 작성)이다. R14 대비 변경은 `tests/unit/test_library_db_lanes.py` 1개(+260/−0)이고 제품 src 변경은 0이다. 정확 23 QA는 31323 PASS / 5 FAIL이다. 5 FAIL은 `test_device_policy_ui.py` S fixture의 감사 영수증 수명(30 s) 잠복 결함으로 분류됐다. 남은 일: TEST-G16S-AUDIT-01을 포함한 정확 23+1 재QA, 비작성자 제품 재확인(R12/R13 query-only 구현, R14/R15 시험 적응, U2P-PERF-01 `_DatabaseIdentity.read` 비용 관찰), 문서 4 갱신, 공개, CI.
  - **TEST-G16S-AUDIT-01**: 작성자 rcy-claude04(root)이다. 변경은 `tests/ui/test_device_policy_ui.py`(+14)와 `docs/testing/g16-device-policy-cases.md`(+1)다. `qa-exact1-r1/qa.json` 요약은 `all_exit_zero: true`, tree `2239303c…`, QA commit `60dc8905…`, `shared_repo_writes: 0`, pytest `31239 passed`다. 비작성자 검토가 남아 있다.

## 미검증 사항

- 두 단위 모두 검토하거나 재실행하지 않았다. 위 수치는 작성자 보고서와 QA 산출물을 옮겨 적은 것이며 내 판정이 아니다.
- 시험, 정적 검사, coverage, mutation, wheel 실행 0. 이번 지시의 범위가 아니다.
- herdr 명령(`--skill`, `--help`, pane 목록) 미실행. 다른 pane 입력이 금지됐고 이번 지시에 필요하지 않다. Herdr 제어를 배정받으면 먼저 읽는다.
- 온보딩 5단계의 "배정 관련 `docs/reviews/` 전문가 검토"는 배정이 없어서 읽지 않았다.
- 실음성 캡처, 모델 다운로드, 유료·외부 네트워크 호출 0.

## 확인이 필요한 사항(오케스트레이터)

1. **TEST-G16S-AUDIT-01 보고서가 갱신되지 않음.** `build/test-g16s-audit-01/report.md` 첫 줄은 아직 "작성자 게이트 진행 중(… QA 실행 중)"이고, 39행도 "실행 중"이다. 그런데 `qa-exact1-r1/qa.json`과 `orchestrator-current.json`에는 완료(ALL PASS)로 기록되어 있다. 비작성자 검토를 맡게 되면 어느 판의 보고서가 검토 기준인지 지정해 주기 바란다.
2. **좌석 단위 독립성.** 배정표상 이전 pB(Codex)는 G09a-D27 구현 작성자였고 G04-F3-HOLD-U2 plan 검토자였다. 나는 다른 세션이지만 같은 pane이다. D27 관련 코드 검토나 U2 plan 승계 판단을 맡기는 경우, 이것을 독립으로 볼지 결정해 주기 바란다.
3. **D06 예외의 한계.** 작성자(root)와 검토자(나)가 모두 Claude다. quality-system에 따라 같은 모델의 검토는 인간 전문가나 하드웨어 시험을 대체하지 않는다. 검토 기록에 D06 예외로 명시할 예정이다.
4. **공유 자동 메모리.** 이 세션에는 프로젝트 자동 메모리(root 관점, "rcy-claude04 w5:pC 오케스트레이터")가 로드됐다. 나는 이번 지시의 pB 역할을 따르며 메모리에 쓰지 않았다.

## 읽은 문서

1. `AGENTS.md`
2. `docs/collaboration/onboarding.md`
3. `docs/design-input-v1.md`
4. `docs/architecture-v1.md`
5. `docs/collaboration/workflow.md`
6. `docs/collaboration/assignments.md`: 머리말, H04 절 전체, H03 머리말, 상단 최근 행(G09a-D26/D27, QA-TOOL-V2, D04-D27-ROLE-CHANGE, G04-F3-HOLD-U1-U2-PROGRESS, V1-NEXT-SURVEY 등), 절 목록. 369 KB 전문은 읽지 않았다
7. `docs/validation-plan.md`
8. `docs/quality-system.md`
9. `docs/implementation/product-contracts.md`
10. `docs/implementation/product-results.md`
11. `docs/implementation/p0-results.md`
12. `docs/implementation/p0-contracts.md`
13. `docs/testing/case-space.md`
14. `docs/collaboration/push-units.md`
15. `D:/project/Maestryn/directives/D06-2026-12-22-all-claude-sessions.md`
16. `build/orchestrator-current.json`의 `directive_D06`(그리고 맥락 확인용으로 `in_progress`, `waiting`, `next`, `uncommitted`)
17. `build/g04-f3-hold-u2-implementation/fix-r15/report.md`
18. `build/test-g16s-audit-01/report.md`, `qa-exact1-r1/qa.json` 요약, `pytest.stdout.log` 끝 3줄

## 이해한 금지 규칙

**Git과 소유권**
- `git add`, commit, push, merge, reset, clean, stash, checkout을 하지 않는다. 다른 세션의 변경도 취소하지 않는다. Git 인덱스와 브랜치는 root만 다룬다.
- 배정된 파일만 쓴다. 다른 파일의 문제는 경로와 수정 제안으로 보고한다. 공용 계약 변경은 영향과 대안을 먼저 보고하고 재배정을 받는다. 미추적 보류 4건은 건드리지 않는다.
- commit trailer와 자동 attribution은 금지다. commit은 root 몫이지만 내 산출물에도 넣지 않는다.

**세션과 도구**
- 승인 대화상자에 대신 답하지 않는다. pane, 탭, 세션, 서버를 만들거나 끄지 않는다. 다른 작업자 pane에 입력하지 않는다. 질문은 산출물과 화면 요약에 적는다.
- 하위 에이전트와 새 세션 재위임은 명시 배정이 있을 때만 한다.
- Claude 사용 한도 화면이 나오면 멈추고 그 사실만 남긴다.

**외부 효과**
- 실음성 캡처, 모델 다운로드, 유료 호출, 외부 네트워크 호출을 하지 않는다. 비밀은 SQLite, 설정, 로그, 내보내기에 넣지 않는다. 민감 녹음은 Git에 올리지 않는다.

**검토와 QA**
- 자기 결과를 최종 승인하지 않는다. 작성 세션과 검토 세션은 달라야 한다. 한 세션이 여러 페르소나를 맡아도 검토자 1명으로 센다.
- 검토는 요구사항과 명세를 먼저 읽고 반례를 만든다. 자체 검증 로그를 복사해 승인하지 않는다. 고위험 변경은 핵심 재현을 따로 실행한다.
- 분모와 제약의 누락이나 과도한 제외, oracle가 구현에 종속됐는지, mutant가 실제 assertion으로 잡혔는지 확인한다. line/branch 수치만으로 충분성을 승인하지 않는다.
- mutation은 임시 사본에서 한 번에 하나씩 적용한다. workspace, 인덱스, 사용자 데이터는 바꾸지 않는다. import·수집 실패, 권한 오류, timeout은 kill로 세지 않는다.
- QA는 정확 tree의 고유 임시 clone에서 실행한다(CRLF, `qa_crlf_tree_v2`, 공유 저장소 쓰기 0). dirty workspace나 부분 stage 상태의 전체 실행을 commit 결과로 기록하지 않는다.
- 실패를 rerun 성공으로 덮지 않는다. skip이나 xfail로 숨기지 않는다. 로그가 없으면 통과로 기록하지 않는다. 환경 실패, 기대 실패, 제품 실패를 구분한다.
- 심각도는 S0~S3, 상태는 OPEN→FIXED→RECHECKED→CLOSED다. 열린 S0/S1은 통과와 push를 막는다.

**제품 불변식**
- 녹음 저장은 STT·LLM과 독립한다. 마이크와 시스템 원본 트랙은 분리 보존하고 파생물은 따로 둔다.
- 기본은 네트워크 차단이다. 제공업체·데이터 종류별 동의와 명시적 모델 다운로드를 구분한다.
- 손실, 복구, 성능, 호환성은 시험 없이 보장하지 않는다. 파일 저장 완료와 전원 장애 내구성을 구분한다.
- VoiceLocal 소스가 없으므로 분석이나 이관 완료를 주장하지 않는다.
- 설계 완성, 구현 완료, Windows 실장비 검증을 구분한다.

**보고**
- 모든 보고는 한국어로 한다.

배정 수신 전까지 읽기 전용으로 대기한다.
