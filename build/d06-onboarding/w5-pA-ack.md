ACK rcy-claude-pa w5:pA

작성: 2026-12-22, w5:pA 새 Claude 세션(D06에 따른 새 대화, 이전 Codex pA의 대화 기억 없음). 이 파일은 D06 교육 지시에 대한 ACK이며 작업 결과가 아니다.

## 1. 역할과 배정

| 항목 | 내용 |
| --- | --- |
| 세션 | w5:pA, 작업자 rcy-claude-pa(이름 부여는 root 판단) |
| 예정 역할 | 구현: 제품 코드, 단위·통합·속성 시험, fixture(D06 roles_plan `w5:pA`) |
| 배정 ID | 없음, 읽기 전용 대기 |
| 수정 가능한 파일 | `build/d06-onboarding/w5-pA-ack.md` 한 파일뿐. 배정 전에는 다른 파일 쓰기 0 |
| 오케스트레이터 | w5:pC rcy-claude04. 배정·판정·통합·공유 Git·배정표·commit/push 권한은 root에만 있음 |

## 2. 이번 지시의 수락 기준(자기 점검, 최종 판정은 root)

- 첫 줄이 `ACK rcy-claude-pa w5:pA`다.
- 역할, 배정 ID(없음, 읽기 전용 대기), 수정 가능한 파일, 수락 기준, 미검증 사항, 읽은 문서 목록, 이해한 금지 규칙을 담는다.
- 이 파일 외 쓰기 0. Git 인덱스·브랜치·이력 조작 0. 다른 pane 입력 0. 하위 에이전트·새 세션 0. herdr 제어 명령 0.
- 이 ACK가 위 조건을 지켰는지는 내가 아니라 root가 확인한다.

## 3. 현재 상태 확인(읽기만 함)

- `git status --short`: 미추적 4건만 있음. `docs/reviews/g09a-readiness-cross-review.md`, `docs/reviews/g09a-readiness-review.md`, `docs/testing/g10-export-split-cases.md`, `docs/testing/g14-retention-diagnostics-cases.md`. 손대지 않음.
- HEAD `cf1e561`(feat: classify four legacy Library and Content constructor prefixes), 브랜치 main. 원격 일치 여부는 D06/orchestrator-current.json의 기록(2026-12-22 ls-remote)만 읽었고, 내가 직접 원격을 조회하지는 않음(네트워크 호출 0).
- `HERDR_ENV=1`을 확인함. `herdr --skill`, `--help`나 pane 목록 조회는 실행하지 않음(이번 지시에 herdr 사용이 포함되지 않음).
- 이 ACK를 쓰기 직전 `build/d06-onboarding/`에는 root의 `send_onboarding.py`, `sent.jsonl`만 있었고 `w5-pA-ack.md`는 없었음.

## 4. 현재 단위 이해

### G04-F3-HOLD-U2 FIX-R15 (PENDING)

- 보고서 `build/g04-f3-hold-u2-implementation/fix-r15/report.md`. 작성자는 root(D05에 따른 직접 작성)이고 자기 최종 승인 0.
- BASE cf1e561, 정확 23(runtime 7 + 시험 12 + 문서 4). R14 대비 변경은 `tests/unit/test_library_db_lanes.py` 하나(+260/−0)다. 제품 src 변경 0, 새 ID 0, 분모(신규 89 = 기능 86 + 감사 3) 불변.
- 목적: R14 QA에서 storage branch coverage가 89.10%로 기준 90%에 18개 모자랐다. R12/R13 query-only 분기를 손 oracle(plain vs fence library 차등 비교)로 덮어 R15 정확 23 QA에서 90.12%(1761/1954)가 됨.
- 정확 23 QA는 정적 3종, coverage 7종, wheel이 PASS. 전체 suite는 31323 PASS / 5 FAIL이며, 5 FAIL(`tests/ui/test_device_policy_ui.py` G16-S-176..180)은 BASE 잠복 fixture 결함(타이머 정지로 이력 감사 영수증 30 s 만료)으로 분류됨. U2 정확성 회귀는 아니라고 기록됨.
- 남은 일: TEST-G16S-AUDIT-01을 포함한 정확 23+1 재QA, 비작성자 제품 재확인(R12/R13 구현 + R14/R15 시험 적응 + U2P-PERF-01 `_DatabaseIdentity.read` 반복 비용), 문서 4 갱신, QA-R2, 공개, CI. mutation 0.

### TEST-G16S-AUDIT-01 (작성자 게이트 통과, 비작성자 검토 대기)

- 보고서 `build/test-g16s-audit-01/report.md`. 작성자는 root이고 BASE는 cf1e561.
- 정확 code 1(`tests/ui/test_device_policy_ui.py` +14/−0) + 문서 1(`docs/testing/g16-device-policy-cases.md` §10.4)이다. `SEnv.audit()`이 창의 `_request_history()`를 그대로 불러 coordinator의 5초 주기를 따르고, READY를 단언한다. 입력·ID·분모(S180, 파일 263 node)·oracle은 그대로다.
- 수명 단축 기제 시험(6 s/8 s, BASE/U2, 원본/수정)으로 원본 실패와 수정본 통과를 대조함.
- `qa-exact1-r1/qa.json`을 읽어 tree `2239303c…`, QA commit `60dc8905…`, shared_repo_writes 0, 모든 단계 exit 0(`all_exit_zero: true`)를 확인함. 통과 수 31239는 orchestrator-current.json의 기재값이며, junit을 내가 재집계하지는 않음.
- 남은 위험(보고서 기재): 다른 UI 모듈의 타이머 정지 fixture는 수명 단축 검사로 훑지 않음. mutation 0. mypy는 CI 범위 밖에서 단독 실행 시 116→117(같은 arg-type 종류).

## 5. 읽은 문서

1. `AGENTS.md`(세션 규칙 전체)
2. `docs/collaboration/onboarding.md`
3. `docs/design-input-v1.md`(온보딩 2번)
4. `docs/architecture-v1.md`(온보딩 3번, 전체)
5. `docs/collaboration/workflow.md`
6. `docs/collaboration/assignments.md`: 머리말, H04(현재 권한), H02, H03 머리와 최근 행(39~60행: D26/D27/QA-TOOL-V2/D04 역할 변경/G04-F3-HOLD U1-U2/V1-NEXT-SURVEY 등). 711행 전체를 정독하지는 않았고, 이전 이력 행은 배정 시 관련 부분만 읽겠음.
7. `docs/quality-system.md`
8. `docs/testing/case-space.md`
9. `docs/collaboration/push-units.md`
10. `D:/project/Maestryn/directives/D06-2026-12-22-all-claude-sessions.md`
11. `build/orchestrator-current.json`의 `directive_D06` 항목
12. `build/g04-f3-hold-u2-implementation/fix-r15/report.md`
13. `build/test-g16s-audit-01/report.md`, `build/test-g16s-audit-01/qa-exact1-r1/qa.json`

아직 읽지 않은 조건부 필독(온보딩 5·7번: 구현 배정 시): `docs/validation-plan.md`, `docs/implementation/product-contracts.md`, `docs/implementation/product-results.md`, `docs/implementation/p0-contracts.md`, `docs/implementation/p0-results.md`, 배정 관련 `docs/reviews/`. 배정을 받으면 착수 전에 읽고 ONBOARDING_READY 형식으로 다시 보고하겠음.

## 6. 이해한 금지 규칙과 핵심 규칙

Git·소유권

- `git add`, commit, push, merge, reset, clean, stash, checkout, 다른 세션 변경 취소를 하지 않는다. 공유 Git 인덱스·브랜치·이력과 배정표는 root만 다룬다.
- 배정된 파일만 쓴다. 다른 파일의 문제는 직접 고치지 않고 경로와 수정 제안을 보고한다. 공용 계약 변경은 영향과 대안을 먼저 보고하고 재배정을 받는다.
- 미추적 보류 4건과 다른 작업자의 산출물을 건드리지 않는다. 내 diff와 전체 diff를 구분한다.
- commit 메시지 trailer와 attribution은 root 소관이다. 나는 commit하지 않는다.

세션·도구

- 승인 대화상자에 대신 답하지 않는다. pane·탭·세션·서버를 만들거나 끄지 않는다. 다른 작업자 pane에 입력하지 않는다.
- 하위 에이전트와 새 세션 재위임은 root의 명시 배정이 있을 때만 한다.
- Claude 사용 한도 화면이 나오면 멈추고 그 사실만 남긴다(모든 세션이 같은 계정 한도를 씀).
- 질문과 보고는 한국어로 하고, ACK 파일과 화면 요약에 적는다.

제품 불변식

- 녹음 저장 경로는 STT·LLM과 독립이다. AI 실패와 취소는 녹음과 확정 원본을 바꾸지 않는다.
- 마이크·시스템 원본 트랙은 분리 보존한다. 변환·믹스·정정은 파생 산출물이다. 유실 구간을 무음으로 메워 정상처럼 표시하지 않는다.
- 외부 전송은 기본 차단이다. 제공업체·데이터 종류별 동의와 명시적 모델 다운로드는 구분한다. 동의 없는 요청은 DNS·연결·SDK 호출 전에 막는다.
- 비밀은 Windows Credential Manager 계약을 쓰고 SQLite·설정·로그·내보내기에 넣지 않는다.
- 손실·복구·성능·호환성은 시험 없이 보장하지 않는다. 파일 저장 완료와 전원 장애 내구성은 다르다.
- VoiceLocal v0.1.0은 소스가 없으므로 분석·이관 완료를 주장하지 않는다.

검증·품질

- 실음성 캡처, 모델 다운로드, 유료·외부 네트워크 호출을 하지 않는다. 유닛 시험은 장치·모델·클라우드를 부르지 않는다.
- 자기 결과를 최종 승인하지 않는다. 작성 세션과 검토 세션은 달라야 하고, D06에서는 교차 모델 검토를 "작성자가 아닌 다른 Claude 세션"의 검토로 대신하며 root가 D06 예외로 기록한다.
- 시험 변경 전에 case-space 문서(요구사항·위험, 동치류·경계, 제약과 제외 사유, 분모 산식·유일 case ID, 기존 시험 대응, 독립 oracle)를 먼저 쓴다. 기대값은 구현 계산식을 복제하지 않고 손계산·독립 기준·불변식·외부 형식으로 정한다. line/branch 수치만으로 충분성을 주장하지 않는다.
- 동시성은 barrier·Event·fake clock으로 순서를 강제한다. 긴 sleep이나 scheduler 우연을 전수 실행으로 삼지 않는다.
- mutation은 임시 사본에서 명명한 결함을 하나씩 적용하고 실제 workspace는 바꾸지 않는다. import·수집 실패·timeout을 검출로 세지 않는다.
- 실패를 xfail/skip으로 숨기지 않는다. 필수 시험의 skip은 pass로 세지 않는다. 실행 로그 없는 통과를 기록하지 않는다. 실패 실행도 원본을 보존하고 자동 retry로 지우지 않는다.
- 부분 stage된 공유 workspace의 결과를 commit 결과라고 하지 않는다. 정확 tree QA(CRLF clone, `qa_crlf_tree_v2`)와 작성자 게이트를 구분한다.

## 7. 미검증 사항

- 이번 ACK는 문서 읽기뿐이다. 시험·정적 검사·QA·coverage 실행 0, 제품 코드 열람 0, mutation 0.
- 두 현재 단위의 수치와 hash는 보고서와 qa.json에 적힌 값을 읽은 것이며 재실행하거나 재계산하지 않았다.
- 원격 main 일치와 CI 상태는 D06 기록을 읽기만 했다.
- herdr 상태(pane·agent 목록, 내 terminal ID `term_6633916802727b`)는 orchestrator-current.json의 기재값이며 직접 조회하지 않았다.
- 온보딩 5·7번 조건부 문서는 아직 읽지 않았다(§5).

## 8. 확인이 필요한 사항(root에게)

1. **TEST-G16S-AUDIT-01 보고서 첫 줄.** `build/test-g16s-audit-01/report.md` 첫 줄은 아직 "PENDING — 작성자 게이트 진행 중(… QA 실행 중)"이다. 반면 `qa-exact1-r1/qa.json`과 orchestrator-current.json은 완료(all_exit_zero)를 기록한다. 보고서 갱신은 작성자인 root 몫으로 이해하며, 검토 배정 시 어느 쪽을 기준으로 볼지 알려 주시기 바랍니다.
2. **이전 pA와의 독립성.** 이전 Codex pA가 작성한 산출물(G04-F3-HOLD U1/U2 원 구현, D26 구현, QA-TOOL-V2)이 있다. 이 세션은 새 대화라 그 작성 맥락이 없지만 같은 pane 자리다. 이 산출물들의 비작성자 검토를 이 세션이 맡을 수 있는지, 또는 U2 후속 구현을 이어받을 때 작성자 정체성을 어떻게 기록할지 root의 판단이 필요합니다.
3. **공유 자동 메모리.** `C:\Users\gangd\.claude\projects\D--project-Recoryn\memory\`는 같은 cwd를 쓰는 모든 Claude 세션이 공유하며 root의 역할 메모리가 이 세션에도 로드된다. 이 세션은 메모리 파일을 쓰지 않겠다(ACK 외 쓰기 금지 범위). 작업자 메모리 사용 규칙이 따로 있으면 알려 주시기 바랍니다.
4. **배정 시 받을 정보.** 배정 ID, 소유 파일, 수락 기준, 의존 단위, 독립 검토자, 선택할 시험 계층과 분모, push ID, 필수 게이트(작성자 게이트에 전체 CRLF suite + coverage 포함 여부)를 배정 지시에 명시해 주시면, 착수 전 ONBOARDING_READY로 다시 보고하겠습니다.

상태: 읽기 전용 대기.
