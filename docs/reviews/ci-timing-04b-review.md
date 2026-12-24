# CI-TIMING-04b 건강 쓰기가 유예된 stage-13 actor의 신호와 G17 NS·DF 행 검토

이 문서는 비작성자 검토 다섯 개를 바이트 그대로 싣는다(원문 모두 LF). 검토자가 직접 쓴 파일은 셋이다. rcy-claude-pa의 검토 R1(`build/ci-timing-04b/review-pa-r1/report.md`), rcy-claude-pb의 r2 재확인(`build/ci-timing-04b/review-pb-r2/report.md`)과 r3 재확인(`build/ci-timing-04b/review-pb-r3/report.md`)이며, 셋에는 'root 저장 메모'가 없다. root가 저장한 사본은 둘이다. root 하위 검토자의 r4 재확인(`build/ci-timing-04b/review-root-r4/report.md`)과 r5 재확인(`build/ci-timing-04b/review-root-r5/report.md`)이다. 하네스가 하위 검토자의 .md 쓰기를 막아 root가 반환 본문을 저장했다. r4 사본은 판정·발견·수치를, r5 사본은 판정·수치·관찰을 반환 본문 그대로 두었다. r4 사본은 §0·§1 세부 서술을, r5 사본은 §0·§1의 실행 방법과 판독 서술을 요지만 옮겼다(각 원문 머리의 'root 저장 메모'). pB는 r2·r3을 검토한 뒤 r4·r5의 작성자가 되었다. 그래서 r4·r5는 p9도 pB도 아닌 root 하위 검토자가 재확인했고, r4와 r5의 재확인자는 같다. 실린 bytes는 판정 r1~r5가 입력으로 적은 sha(`d0f3d90a…`, `7b3c47c2…`, `7dca2b7f…`, `66954148…`, `61279579…`)와 같고, 판정 뒤에 고치지 않았다.

G17 crash 행의 stage-13 actor는 `library.finish_capture_health` hook에서만 checkpoint를 냈다. recorder가 건강 쓰기를 유예하면 finish는 오지 않는다. U2에서는 `_drain`이 finish를 건너뛰고, G-P08b에서는 B3(`_resolve_closing`)가 finish 없이 닫는다. 그래서 `ef31494`의 core3.11(run 51498965392)에서 G17-C-076·077·078이 stop 뒤 신호를 받지 못하고 60.5 s에 실패했다. CI-TIMING-04-FIX(`0c79d80`)는 이 경우를 빨리 `HARNESS_NO_SIGNAL`로 진단할 뿐이었다. 그 fail-fast 뒤 core3.11에서는 실제 유예로 행이 실패했다. `46ce863`에서는 주입 없는 대조 G17-NS-03이 `[recorder health deferral observed]`로 실패했고, GS-P09b의 같은 tree 재실행 `c3cc072`에서는 G17-C-076(`HarnessNoSignal`)과 G17-NS-05(`assert (True, 1, 0) == (False, 1, 0)`)가 실패했다. 이 단위는 시험 하네스와 사례 문서만 바꾼다. 제품 bytes는 0이다.

r1~r3은 rcy-claude-p9가 썼다. r1은 CHILD가 감싼 `service._join_workers`의 반환 직후에 recorder의 건강 부채(§25.1 관측식)가 있으면, 그 자리에서 stage-13 checkpoint를 낸다(ready 값 `via` `deferral`, finish hook은 `finish`). 정상 경로에서 join과 finish 사이에는 DB 쓰기가 없으므로, 그 이미지는 정상 stage-13 이미지와 같은 시점(worker 정지, 모든 writer 봉인·카탈로그, 건강 확정 쓰기 직전)의 것이다. 부채가 없으면 신호를 내지 않으므로, 보류 없이 finish만 빠진 회귀는 그대로 `HARNESS_NO_SIGNAL`이다. 그래서 G17-NS-01·02·06은 `HARNESS_NO_SIGNAL` 대신 deferral 갈래의 READY를 기대한다. C 행 본문은 `_assert_crash_recovery` helper로 옮겼고(문장 7개 AST 같음), 새 DF-01~06이 유예 경로 이미지에 같은 복구 단언을 건다. 새 NS-07은 trigger 없는 04-FIX actor의 진단이 그대로임을 본다. r2는 부채가 worker join 도중에 생기는 NS-08~10을 더했다. r3은 ready 값에 관측 부채 `debt`를 싣고, NS-03·NS-05가 부채를 관측했을 때만 deferral 갈래를 받게 했다. NS-03은 `(via, debt)`가 (finish, False)나 (deferral, True)여야 하고, NS-05는 신호 없음(진단 (False, 1, 0))이거나 READY (deferral, True)여야 한다. 강제 유예 행 NS-03b·05b가 deferral 갈래를 결정적으로 만든다.

r4·r5는 rcy-claude-pb가 p9 대신 썼다. G-P08b 제품에서는 try-only 쓰기 거절 `_HealthDeferred`가 해소 가능해서, 자발 유예가 B1(`_try_resolve_open`, join 전·도중)이나 B3(stop)로 닫힐 수 있다. r4는 진단과 ready 값에 해소 수의 시점 `resolved_at`(`join`, `row`)을 싣는다. NS-05 신호 없음 갈래는 `(False, 1)`과 `deferral_resolved == resolved_at['join']`을 단언한다. 주입 행(NS-01·02, DF-01~06, NS-07)의 부채는 `ROW_DEFERRAL`(`_defer_health(OSError('G17 row deferral'))`)로 바꿨다. 이 주입은 run을 관측 불명으로 만들어 B1·B3가 닫지 않으며, 시험은 `row == join`(NS-07 계열은 `deferral_resolved`까지 같음)을 단언한다. 새 행 NS-03c·05c는 제품 B1이 join 전에 닫은 해소 가능 유예를, NS-01c·02c·07c·DF-01c는 해소 가능 유예에 행의 부채가 합쳐진 뒤의 B1 기회를 만든다. r5는 CHILD가 `_try_resolve_open`을 감싸 진행 중 B1을 세게 했다. `ROW_DEFERRAL`은 관측 불명 표시 뒤 그 수가 0이 될 때까지(`b1_settled()`, 최대 10 s) 기다렸다가 `row`를 적는다. NS-06의 `WRITE_DEFERRAL`은 B1 막기(`_next_resolve_attempt` inf)와 `b1_settled()`를 막기가 남을 때까지 되풀이한 뒤 `_HealthDeferred`를 주입한다. 끝난 B1의 `_resolved`가 막기를 0.0으로 되돌리기 때문이다. 모듈은 부모의 134 node에서 152 node(기존 128 + NS 17 + DF 7)가 된다.

- CI 근거: `build/ci-evidence/g17-ef31494-core311.log`(3 failed, G17-C-076·077·078), `build/ci-evidence/gs-p09b-46ce863-core311.log`(1 failed, G17-NS-03), `build/ci-evidence/gs-p09b-c3cc072-core311.log`(2 failed, G17-C-076·G17-NS-05). 판정 `decision-chain-top-r1`이 이 단위를 p9의 다음 일로 올렸고, `decision-ci-flake-r2`는 `46ce863` 실패를 CI-TIMING-OBS-04 재발로 분류했다. `decision-ci-flake-r4`는 실제 유예 아래 NS-03 실패를 이 단위의 목표로 적었다. `decision-ci-flake-r5`는 G-P08b 아래의 recorder가 자발 건강 유예를 해소하지 못해, 느린 runner에서 `0c79d80`의 fail-fast 행(G17-C-076, NS-03, NS-05)이 실패한다고 읽었다.
- 경우의 수 봉인과 추록: p9가 코드보다 먼저 `build/ci-timing-04b/case-space.md`(`a93801e9…`, 2026-12-24T05:05:55Z, 코드 0줄)를 봉인했다. A-1~A-3(`case-space-addenda.md`)은 실행 뒤 관측이다(A-1: 봉인이 말한 BASE는 이전 actor, 곧 변이 MB-1). 그 뒤 판마다 시험 변경 전에 추록을 썼다. A-4(r2, 06:06:54Z), A-5(r3, 06:32:50Z), A-6(r4, 08:14:08Z 고정, 후보 파일 0), A-7(r5, 09:23:28Z 고정, 후보 파일 0)이다. r3의 실행 뒤 기록 P-1(06:35:51Z)은 갈래 기록 방법만 `record_property`에서 `request.node.user_properties`로 바꿨다.
- 작성자: r1~r3은 rcy-claude-p9다(root 배정 r202, r2 알림 r208, r3 배정 r212). 판정 r3에 따라 r4·r5는 rcy-claude-pb가 p9 대신 썼다(배정 r215·r217). 그때 p9는 FINALIZE r2 재확인과 TEST-QT-LIFETIME-01에 있었다.
- 검토 R1(pA, root 배정 r205, r1 대상): CHANGES_REQUESTED S3 1 / S4 2다. CT04B-PA-01은 'join 직후 관측'을 고정하는 행이 없어서, 부채를 join 전에 재는 검토 변이 MR-PRE가 봉인 NS·DF 13행, 모듈 141행, 느린 probe를 모두 통과한다는 것이다. 검토자 탐침 PA-J1~J3(부채가 join 도중에 생김)은 MR-PRE 아래에서 셋 다 실패했고, 봉인 13행은 통과했다. PA-02는 `c8b9833`이 붙인 g17 §26과 절 번호가 겹친다는 것이고, PA-03은 이전 run의 `_deferred_health_runs`도 관측식에 들어간다는 기록이다. 판정 r1(`9972e517`): join 직후 관측을 고정하는 행을 더하고 MR-PRE를 잡으며, S4는 문구로 고친다.
- r2(p9, 판정 r1): NS-08~10(pA 탐침 모양, 08·09는 `_defer_health()`, 10은 쓰기 보류)을 더해 MR-PRE가 그 셋에서만 죽는다. 절은 §27로 옮겨 `c8b9833`의 G-P08b §26 뒤에 붙였다. `c8b9833` tree 위 모듈 LF·CRLF 144/144다.
- 재확인 r2(pB, root 배정 r210, pA 대신): CHANGES_REQUESTED S3 1이다. CT04B-PA-01~03은 닫혔다. PB-CT04B-01은 NS-03·NS-05가 '그 실행에서 recorder가 스스로 유예하지 않는다'를 전제하므로, `46ce863`의 NS-03 실패가 이 단위 뒤에도 메시지만 바뀌어 남는다는 것이다. 검토자는 유예를 강제한 probe로 NS-03 `'deferral' == 'finish'`와 NS-05 `DID NOT RAISE HarnessNoSignal`을 결정적으로 재현했다. 판정 r2(`18958ccb`): 부채가 관측될 때만 deferral을 허용하고, 검토자의 강제 유예 모양으로 두 갈래를 결정적으로 만드는 행을 더한다. 제품 bytes는 0이다.
- r3(p9, 판정 r2): ready 값 `debt`, 판정 함수 `_control_branch`·`_skipped_finish_branch`, 강제 유예 행 NS-03b·05b를 넣었다. 검토자 probe 아래에서 r2 시험은 NS-03·NS-05가 실패하고 r3는 18/18이다. 모듈 LF·CRLF 146/146, 변이 9가 모두 지정 행에서 죽었다.
- 재확인 r3(pB, root 배정 r214): CHANGES_REQUESTED S3 2다. PB-CT04B-01은 join까지 남는 부채 모양에서 닫혔다. G-P08b 제품(`c8b9833`)에서는 `_HealthDeferred`가 해소 가능해서 자발 유예가 B1이나 B3로 닫힐 수 있고, `46ce863`에는 B1·B3가 없어 이 경로가 CI에 나타나지 않았다. PB-CT04B-02는 NS-05 신호 없음 갈래가 `deferral_resolved == 0`을 요구해, B1이 join 전에 닫은 자발 유예에서 `(False, 1, 1)`로 실패한다는 것이다(4/4). PB-CT04B-03은 `_defer_health()`를 주입하는 NS-01·02, DF-01~06, NS-07의 부채가 먼저 있던 해소 가능 유예에 합쳐져 B1·B3로 닫힌다는 것이다(`'finish' == 'deferral'`, NS-07 `(True, 0, 1)`). 판정 r3(`64dc14e7`): 둘 다 수락하고 문서 문구를 고치며, 기준 제품은 `c8b9833`이다. r4 작성자는 pB이고, 재확인은 비작성자 root 하위 검토자가 한다.
- r4(pB, 판정 r3): 위의 `resolved_at`, NS-05 해소 수 단언, `ROW_DEFERRAL`과 항목 단언, 새 행 NS-01c·02c·03c·05c·07c·DF-01c를 넣었다. 모듈 LF·CRLF 152/152이고, NS·DF 24 × 주입 없음 3회와 probe 9회가 모두 0 failed이며, 변이 10이 예상 행을 죽였다.
- 재확인 r4(root 하위 검토자, r4 대상): CHANGES_REQUESTED S3 2다. PB-CT04B-02는 닫혔고, PB-CT04B-03은 정의된 모양에서 닫혔다. RR-CT04B-01은 `_resolvable_run`을 이미 지난 B1이 행 주입 뒤에 끝나면 `join = row + 1`이 되어 `row == join`이 실패한다는 것이다. 증폭 probe `rr_inflight_probe.py`(해소 호출 앞 0.3 s)에서 NS-01·02·DF-01 `assert 0 == 1`, NS-07 `(T,1,1)`로 4/4 실패했다. O-2는 NS-06도 같은 기제로 실패할 수 있다는 판독이고, RR-CT04B-02는 §27.3 끝 문장의 c행 설명이 부정확하다는 것이다. 판정 r4(`ffcc0836`): r5에서 진행 중 B1을 세고 관측 불명 표시 뒤 그 수가 0이 되면 `row`를 적는다. O-2는 같은 기제면 포함하고, 그 문장과 별표 겹침(N-3)을 고친다. 재확인은 같은 root 하위 검토자다.
- r5(pB, 판정 r4): 위의 진행 중 B1 셈·`b1_settled()`와 `WRITE_DEFERRAL` loop를 넣고, §27.3 끝 문장을 검토자 제안 문장으로 바꿨다. 작성자 실행(`c8b9833` tree): 모듈 LF·CRLF 152/152, NS·DF 24 × 주입 없음 3회·`f2f7e687`·`blocked`·`resolved-early`·`once` 2회가 모두 24 passed다. root 증폭 probe는 r4 시험 8 failed에서 r5 시험 LF 3회·CRLF 1회 모두 24 passed가 되었고, NS-06 증폭 probe(`pb_inflight_ns06_probe.py`)는 r4 NS-06 실패에서 r5 4회 모두 24 passed가 되었다. 변이 5는 MS-ROW 8, MS-W 1, MI-R3 4, MR-J 2, MB-1 19 failed다.
- 재확인 r5(같은 root 하위 검토자, r5 대상): ACCEPTABLE S3 0이다. RR-CT04B-01과 O-2가 닫혔다. 검토자 재현은 `rr_inflight_probe.py` LF·CRLF 24/24(대상 9행 모두 `row` 1, `join` 1), 변이 RR-MS-ROW에서 그 9행 실패, 독립 NS-06 probe `rr5_ns06_probe.py`(r4 실패, r5 24 passed), 모듈 LF·CRLF 152/152, RR-MB1 19행 실패다. 판정 r5(`ef8e49f9`): r5를 받고 RR-CT04B-01, O-2(NS-06), RR-CT04B-02, N-3을 닫았다. 공개는 G-P08b r4 -r2 공개 commit `28fd955` 위다.
- 새 기준 실행: pB(`r5/r4-base-check.md`, root 알림 r220)와 r5 재확인자(검토 §5)가 `c8b9833` tree에 G-P08b r4 세 파일(`library.py` `85ba5ef2`, `test_append_fencing.py`, `test_health_deferral_resolution.py`)을 얹고 r5 시험을 돌렸다. pB 실행은 모듈 LF·CRLF 152/152, NS·DF 24 × 주입 없음 2회·증폭 probe 둘(각 LF·CRLF)·이전 probe 넷이 모두 24 passed, 변이 MS-ROW 8·MS-W 1 failed였다. 검토자 실행은 주입 없음과 진행 중 B1 probe 24 passed, NS-06 probe 통과였다.
- 부모 대조: 부모 `28fd955`는 G-P08b r4 -r2 공개 commit이고, `c8b9833` 뒤 부모까지 commit 4개(`9793644`, `bb1192a`, `97a584f`, `28fd955`)가 있다. 판정 stack r1은 GS-P09a-FU를 `d1b0ffa`로 적지만, 그 commit은 검토 문서 한 줄 정정을 위해 `97a584f`로 다시 잘렸다(두 tree의 차이는 `docs/reviews/gs-p09a-fu-review.md`뿐). 이 시험 파일의 부모 blob은 `c8b9833`·`0c79d80`의 blob(`25119a75b5`, LF SHA256 `3d02bb65…`, CI-TIMING-04-FIX r2 bytes, 134 node)과 같고, `0c79d80` 뒤 이 파일을 바꾼 commit은 없다. 부모의 `app/recording.py`는 `c8b9833`과 같은 blob(SHA256 `6509473d…`)이고 `storage/library.py`는 G-P08b r4 bytes(SHA256 `85ba5ef2…`)라서, 두 제품 파일은 위 새 기준 실행 tree와 같다. 이 검토 문서는 부모에 없다. 부모 대비 시험은 +338/−63줄(hunk 20)이다. 작성자 `candidate.diff`(`785df4b7`)의 시험 부분은 부모 blob에 그대로 적용되어 r5 bytes를 낸다. r4 → r5 차이는 최상위 이름 `CHILD`·`ROW_DEFERRAL`·`WRITE_DEFERRAL` 셋이고, 나머지 62개는 AST가 같다(이 생성기 계산). 제품 경로는 이 commit에 없다. 부모 `28fd955`의 정확한 tree 위 실행은 없으며, 이 commit의 CI가 처음이다.
- 사례 문서 합성: 작성자 r5 문서(`c74eaba1…`, 167 511 B)는 `c8b9833` 문서 bytes(`f06a4eec…`, 153 062 B) 뒤에 §27을 붙인 순수 추가다. 붙인 부분(tail)은 14 449 B, 129줄이고 `\n## 27.`로 시작한다. 부모 문서(`1854f7a6…`)도 `c8b9833` 문서 bytes로 시작하고, 그 뒤에 G-P08b r4가 `### 26.1 r4` 절(5 801 B)을 붙였다. 사례 문서는 덧붙이기만 하므로(판정 stack r1), 이 commit의 문서는 부모 문서 bytes 전체 뒤에 r5 tail을 그대로 붙인 것이다(`b84e518f…`, 173 312 B). 부모 대비 차이는 끝의 129줄 추가뿐이고 지운 줄은 0이다. 절 순서는 §26 → §26.1 → §27이고, tail은 §26.1을 가리키지 않는다. 검토자들은 각자 대상 판의 이 절을 앞 문서 뒤의 덧붙임으로 보았다(pA는 r1의 §26, pB와 root 하위 검토자는 `c8b9833` 문서 뒤의 §27). 이렇게 이은 문서 전체는 보지 않았다. 예외는 r5 재확인자로, 같은 합성을 계산해 `b84e518f`를 얻었다(검토 §6). 작성자 pB도 `r5/r4-base-check.md`에 같은 값을 적었다. 시험은 이 문서를 읽지 않는다.
- 공개 순서: 판정 stack r1의 순서는 `… -> G-P08b r4 -> CI-TIMING-04b r5 -> CI-TIMING-05-FIX -> …`이다. 같은 사례 문서에 덧붙이는 단위는 생성기에서 부모 bytes 위의 순수 덧붙임으로 잇는다(g17: G-P08b r4 다음 CI-TIMING-04b). 판정 `decision-ci-flake-r5`는 G-P08b r4 + CI-TIMING-04b + CI-TIMING-05-FIX보다 아래의 commit이 모두 green이기를 기대하지 않는다. G04-HU2-D08 fence-first 간헐 실패는 CI-TIMING-05-FIX 몫이다(`decision-ci-flake-r4`). main은 chain-top 규칙으로, 그 셋을 담은 commit 이상에서 첫 all-green commit으로 간다.
- 실행 범위: 위 실행은 모두 이 모듈 하나(또는 그 일부)의 가벼운 실행이었고, 한 번에 pytest 하나씩 L34를 확인하며 돌렸다. 로컬 전체 suite·coverage는 돌리지 않았다(L35, 정확 commit CI가 맡는다).
- 기록(판정 r5와 보고): §27.1의 `row` 정의 줄은 여전히 '행이 자기 부채를 주입한 직후'라고 적는다. 같은 절의 '진행 중 B1(r5)' 항목이 정확한 설명이다. r5 보고가 적은 실행기 hash `ce843623`은 지금 `r5/tools/run.py`(`13e33741`, 뒤에 `--p08b-r4` 선택지를 더한 판)와 다르다. NS-03b docstring의 'the CI 3.11 condition'은 AST를 바꾸지 않으려고 그대로 두었다(r4 보고 §4). 이 commit은 이 셋을 고치지 않는다.
- 검토자와 작성자: 실린 검토자는 모두 대상 판의 작성자가 아니다. pB는 r2·r3을 검토할 때 작성자가 아니었고, r4·r5를 쓴 뒤에는 그 판을 검토하지 않았다. 모두 Claude이므로 D06 예외다.
- 미검증: 실제 Python 3.11 CI runner에서 건강 쓰기 유예와 B1 해소가 일어나는 빈도와 시점(작성자와 검토자 모두 재지 않았다). 증폭 probe는 sleep으로 그 창을 넓힌 모형이다. CI에서 NS-03c·05c가 어느 갈래로 가는지도 강제하지 않았다(B1이 3 s 내내 거절되면 deferral 갈래이고, 판정은 두 갈래를 다 받으며 junit property `branch`로만 보인다). `b1_settled()`의 10 s 한도가 CI에서 충분한지, 부모 `28fd955`의 정확한 tree 위 실행(이 commit의 CI가 처음이다), Windows 실장비도 검증하지 않았다. actor 안 단언과 감싸기는 제품 내부 이름(`_observation_unknown_runs`, `_capture_run_id`, `_try_resolve_open`)에 기댄다.

- 비작성자 검토 R1(rcy-claude-pa, r1 대상, CHANGES_REQUESTED S3 1·S4 2, 검토자가 쓴 파일): `build/ci-timing-04b/review-pa-r1/report.md` SHA256 `d0f3d90a597c68d541c85a92ef776622aea392e27e810ac56229dbedfd1e8d4c`.
- 재확인 r2(rcy-claude-pb, 작성자가 되기 전, r2 대상, CHANGES_REQUESTED S3 1, 검토자가 쓴 파일): `build/ci-timing-04b/review-pb-r2/report.md` SHA256 `7b3c47c2c4849c5d37ffc91296efb20b27c8730791d7751c7f28b10d23f7f273`.
- 재확인 r3(rcy-claude-pb, 작성자가 되기 전, r3 대상, CHANGES_REQUESTED S3 2, 검토자가 쓴 파일): `build/ci-timing-04b/review-pb-r3/report.md` SHA256 `7dca2b7f6e0cbba1d293b166a14a0b9599afb5be283a007d8197669dfb2d540a`.
- 재확인 r4(root 하위 검토자, r4 대상, CHANGES_REQUESTED S3 2, root 저장 사본): `build/ci-timing-04b/review-root-r4/report.md` SHA256 `66954148326cce02fcbd9a857192ddf55d52e7b792505ae2e5355b895b79a8e7`.
- 재확인 r5(같은 root 하위 검토자, r5 대상, ACCEPTABLE, root 저장 사본): `build/ci-timing-04b/review-root-r5/report.md` SHA256 `61279579406bc8a65e9e61e7c349d0d42fc4bc8fbe597f8588ff802af1ac8da0`.
- 작성자 증거와 판정: `build/ci-evidence/g17-ef31494-core311.log` `99de68084b99a4bcfd7b09da8563305d3e91d2861d9018dbc26015a19ff4283d`, `build/orchestrator-resource/decision-chain-top-r1.json` `9a87aeb3d7804bf4972dd58ffef44baa5b0665365a0e2782caf5a87cc8a33487`, `build/ci-timing-04b/case-space.md` `a93801e95d1f38e7f917a2f918ad7ef272a397ae3ba3cd995b5b45779fa6dc40`, `build/ci-timing-04b/case-space-seal.txt` `e537336659fa0d7b620c98a72e7d4e63ad929d6c6697188982289ac2ccb8c2fd`, `build/ci-timing-04b/case-space-addenda.md` `84a0eb779c814936cdfc0963f202733e6ec0a927f1b092da1593d804bab738dc`, `build/ci-timing-04b/report.md` `90f3d3d83e4dc6aeae8aadb8ffe8d0449276023b18ff6c17fbfdf78cd2396891`, `build/ci-timing-04b/decisions-r1.json` `9972e517a2e9f23bfcc591de7582123056bdadc607a95c9e771497d939c0279f`, `build/ci-timing-04b/r2/case-space-addendum-a4.md` `40347fc37695c095e4ca8a6496463c8ef1ceb863a275ceebe951ed428e863f76`, `build/ci-timing-04b/r2/report.md` `5542f8ff445c239adc29bd735baeeac3cf7cd22d0ecaaeb3e0236697d323eb2b`, `build/ci-evidence/gs-p09b-46ce863-core311.log` `e234fbfd4a388168ad7e8e09dfb42009c9b23a3ff86a9bfc9c19556741d31bb9`, `build/orchestrator-resource/decision-ci-flake-r2.json` `e9f565ca0acb0caa0ec51e32092d12ff3ffe36a685f74202bc4aa5ddb843d014`, `build/ci-timing-04b/decisions-r2.json` `18958ccbc698fa4fa2d89a38d611e96a37d458d18bf590e13f41688dd486a727`, `build/ci-timing-04b/r3/case-space-addendum-a5.md` `be75dda390062ccb6de9d7262b24dd0667f5f3afb402d008e9d6b2089feb6b90`, `build/ci-timing-04b/r3/case-space-addendum-a5-post.md` `f4374244800402bd8e643fc0ca3c077f4ae1ddd127ba4b4831930f83c3c3f28e`, `build/ci-timing-04b/r3/report.md` `638a93065980b3cda7e1c65ca68db01f38f7f85e3acf8376cdae1b3e7a2bdad8`, `build/ci-timing-04b/decisions-r3.json` `64dc14e7b6d3226e001c5f6b4868644107b64711a1d7547ade037005431fc12a`, `build/ci-timing-04b/r4/case-space-addendum-a6.md` `b7bce50ac5bbb136e77a349e010c54ca0b405f6772a0898f3c3ff9f8963ea8a7`, `build/ci-timing-04b/r4/addendum-a6.txt` `503cf67f1791f773594475b2cdd281e9df65600f5e2fc0548c84324457f1e050`, `build/ci-timing-04b/r4/report.md` `2603d58615bcc6cb60e0e5b3b9681884f8f509035121a3187302278085807da0`, `build/ci-evidence/gs-p09b-c3cc072-core311.log` `5fbcd3a0d1f1de012dcfc7d3ed121e9d9ef3184c831f918a6ad916fa5377994d`, `build/orchestrator-resource/decision-ci-flake-r4.json` `fe7268fbda87afc23ed18bef9c1b33ff92d205539596afc620b354e783d12d83`, `build/orchestrator-resource/decision-ci-flake-r5.json` `d5e5ae686f16be42f06b4878d1d4ab2fcd16bd5c9eb671430ce471f2313e8406`, `build/ci-timing-04b/decisions-r4.json` `ffcc08368a0d7eeb7c3cb433793c8b79488c4170d3814c97a70419875ccb2458`, `build/orchestrator-resource/decision-stack-r1.json` `dfed43a27b7234a4d1d080ccc4875b88afec5cd398529643ae0e0615a08aabba`, `build/ci-timing-04b/r5/case-space-addendum-a7.md` `a929d6d1cedca61344c7ec052a30e80f0e859fbade5ff3a59e8e1ac51a409136`, `build/ci-timing-04b/r5/addendum-a7.txt` `3ec97c5a7d31d4198fd22a47d3826b6de942b02cb5677d736abf30b00a7990a3`, `build/ci-timing-04b/r5/report.md` `9fa5baf42c950738d7973238e43591608bf5c73db85506b1b60365958aac825f`, `build/ci-timing-04b/r5/candidate.diff` `785df4b7b9136e6ada4b32a45bc6ee7d7d07a159529cc6473335fb0cedca520b`, `build/ci-timing-04b/r5/ast-check.json` `32c6639956745ee1f8fb8c505e2a846f5ed84e68a27e384a3ac0858155b90c38`, `build/ci-timing-04b/r5/r4-base-check.md` `53b2ad307803682bb7705a2b26127fb5c0e87820f3b29422b79b5f1bd64bdc73`, `build/ci-timing-04b/decisions-r5.json` `ef8e49f9d89cf22a3f49b2202d0d3fe53f74cc6748a6cb17c57f2a56efa55e08`.
- 공개 파일(이 commit, LF SHA256):
  - tests/integration/test_append_durability_crash.py `a677aa5c241615ae3275616e13e74d1ae018ebf73a5b73d2c1fc49b47f59dc0b`
  - docs/testing/g17-append-durability-cases.md `b84e518f14e9d63c486596e5db051ae51e78b1669dedd02caba87fc2b0607d68`

## 비작성자 검토 R1(rcy-claude-pa, r1 대상, CHANGES_REQUESTED S3 1·S4 2, 검토자가 쓴 파일) 원문

CHANGES_REQUESTED — S3 1(CT04B-PA-01), S4 2. CI-TIMING-04b 비작성자 검토 R1(rcy-claude-pa, U2 건강 유예 경로 작성자, root 배정 r205, 작성 p9). 자기 최종 승인 아님.

# CI-TIMING-04b 비작성자 검토 R1(pA)

## 0. 대상

| 항목 | sha256 앞 16 |
|---|---|
| 보고 `build/ci-timing-04b/report.md` | `90f3d3d83e4dc6ae`(배정 값과 같음) |
| 봉인 `case-space.md` / 추록 `case-space-addenda.md` | `a93801e95d1f38e7` / `84a0eb779c814936` |
| 후보 시험 `test_append_durability_crash.py` | `2d4ddf801ff5985e` |
| 후보 사례 문서 `g17-append-durability-cases.md` | `f18d8742b6819b31` |
| p9 느린 환경 probe `tools/ct04b_slow_probe.py` | `ddabcb78329f0907` |

- **제품 bytes 0:** 후보 폴더의 파일은 위 두 파일뿐이다(`find candidate -type f`). `src/`는 없다.

## 1. 판정 요약

| ID | 심각도 | 요지 |
|---|---|---|
| CT04B-PA-01 | S3 | "join **직후** 관측"을 고정하는 행이 없다. 부채를 join **전에** 재는 변이 MR-PRE가 봉인 NS·DF 13행, 모듈 141행, 느린 probe를 모두 통과한다. CI 모양인 "drain 중 writer의 try-only 쓰기 거절"(부채가 join 도중에 생김)이 행에 없다 |
| CT04B-PA-02 | S4 | `c8b9833`(G-P08b 공개 commit)도 g17 사례 문서 끝에 **§26**("G-P08b — G17-R-01·02 판정 정정")을 붙였다. 후보 문서의 §26 append와 번호·자리가 겹친다. 공개 순서에 따라 절 번호를 다시 매긴다(시험 파일은 `0c79d80`과 `c8b9833` 사이에 바뀌지 않아 그대로 얹힌다) |
| CT04B-PA-03 | S4(기록) | `debt()`에는 이전 run의 `_deferred_health_runs`도 들어간다. 그래서 finish가 올 경우에도 join에서 `via: deferral`로 찍을 수 있다. 이미지는 여전히 finish 전 상태이고, 이 actor는 run이 하나라 닿지 않는다. 고칠 필요는 없다 |

## 2. 판독: 유예된 stage-13 actor가 join 직후 같은 신호를 내는가(U2 작성자 관점)

**U2(`0c79d80` `recording.py` `d2895f8b`):**
- `stop()`은 `_drain`을 한 번 부른다(quiesce 또는 직접). `_drain`의 `self._join_workers(timeout)`이 stop 안의 첫 join이다. 나머지 join은 `join_writer` 하나뿐이고, stop 뒤에 온다.
- **join 뒤 finish 판정까지:**
  - `_health_deferred`를 False에서 True로 바꾸는 곳이 없다.
  - `_defer_marker_pending` 블록의 `_defer_health()`는 이미 `_health_deferred`일 때만 불린다. 둘을 따로 세우는 곳도 없다(모든 대입이 `self._health_deferred = self._defer_marker_pending = True`).
  - 그래서 join 직후의 `_health_deferred` 값이 finish 분기(`not self._health_deferred`)를 정한다.
- **부채가 생기는 곳:** writer thread의 `_checkpoint_health()`(빈 대기 0.1 s마다, 블록마다, 쓰기는 1 s throttle)와 `_observe_block`·이벤트 예외다. join은 그 thread가 끝나기를 기다리므로, join 직후에는 worker 쪽 부채가 확정되어 있다.
- **결론:** join 직후 관측은 "finish가 오지 않음"과 맞는다. 다만 부채는 **join 도중**에도 생길 수 있다. drain이 queue를 닫은 뒤 남은 블록을 처리하며 마지막 throttle 쓰기가 거절되는 경우다. 그때도 join 직후에 재는 후보 식은 맞다(PA-01은 시험 공백이지 후보 결함이 아니다).

**G-P08b(`c8b9833` `recording.py` `6509473d` = p9 overlay와 같은 bytes, `library.py`는 `b1bb00cc`로 overlay `7e02adb2`와 다름):**
- join 뒤 `_resolve_closing`(B3)은 `_resolvable_run()`이 None이면(쓰기 유예 run 없음) False를 반환하고 상태를 바꾸지 않는다.
- 그래서 부채가 없으면 finish로 가고, 있으면 B3가 finish 없이 닫는다. 후보 trigger는 B3보다 먼저 난다.

**HARNESS_NO_SIGNAL은 신호가 정말 없을 때만인가:**
- 새 trigger 아래에서 신호 없이 stop이 반환되려면 두 조건이 함께 필요하다: stop 안의 모든 join 직후 부채가 거짓이고, finish가 오지 않는다. 그 대표가 NS-05이고, 그때는 04-FIX 진단이 그대로다.
- join이 `WRITER_ACK_PENDING`으로 끝나면 trigger에 닿지 않는다. 이것은 실제 멈춤이다.
- MB-2가 NS-05(와 NS-03)를 잡으므로, 부채 조건이 진단을 가리지 않게 하는 장치도 고정되어 있다.
- `stage==13` 조건은 이 actor에서 중복이다. stop(과 join)은 stage 13에서만 부른다. 빼는 변이는 등가로 판독했다.

## 3. CT04B-PA-01 근거

- **검토 변이 MR-PRE:** `pre=debt()`를 `original_join` 앞에서 재고, 그 값을 `debt_seen`에 넣는다. trigger의 자리(join 뒤)와 조건은 그대로다.
- **검토 탐침**(`probe/test_pa_ct04b_join_debt.py` `76d2070792f64243`, scratch tree에만 넣음):
  - `service.start()` 앞에서 writer thread 함수를 감싼다. `armed`이면 thread가 끝나기 직전에 제품 자신의 유예를 부른다. 그래서 부채가 stop의 join 도중에만 생긴다.
  - PA-J1·J2(tracks 2·1): `service._defer_health()`
  - PA-J3(tracks 2): 모듈의 `WRITE_DEFERRAL`. G-P08b면 `_HealthDeferred('HEALTH_WRITE_DEFERRED')`, U2면 직접 표시다. CI 모양이다.
  - 기대: READY, `via` deferral(`_signal_via`의 손 literal: stage 13, `worker_alive` False, 진단 파일 없음, 20 s 안)

| 실행(`runs/`) | 기준 | 결과 |
|---|---|---|
| `j-cand`(후보, NS·DF 13 + PA 3) | `0c79d80` | 16 passed |
| `j-mrpre`(MR-PRE) | `0c79d80` | **3 failed**(PA-J1·J2·J3만), NS·DF 13 passed |
| `j-mb1`(MB-1 = 04-FIX actor) | `0c79d80` | 13 failed(NS-01·02·06·07, DF-01~06, PA 3), 3 passed |
| `s2-mrpre-1`(MR-PRE + 느린 probe) | `0c79d80` | 6 passed. probe는 첫 쓰기부터 거절하므로 부채가 stop 전에 생긴다 |
| `c8-mrpre`(MR-PRE) | `c8b9833` | **3 failed**(PA 3만), NS·DF 13 passed |

- **요청:**
  - PA-J1~J3 모양 행(join 도중에 생기는 부채)을 봉인 추록과 함께 정식 행으로 더한다.
  - MR-PRE를 그 행의 지정 변이로 둔다.
  - 행 이름과 문구는 작성자가 정한다. 탐침 bytes는 그대로 옮겨도 된다.

## 4. 재현(가볍게, 한 번에 하나, 실행마다 L34/L35 확인)

- **실행기:** p9 `tools/run.py`의 사본 `tools/run.py` `a88408e0206939ff`
  - 바꾼 것: `--base-commit`, 변이 MR-PRE, 출력 `review-pa-r1/runs/`, TEMP 이름
  - `c8b9833` 기준에서는 사례 문서 overlay를 뺀다. PA-02 때문이다.
  - blob 확인, import 출처 단언, `-W error::ResourceWarning`, TEMP 삭제(잔여 0)

| 실행 | 결과 | p9 보고와 대조 |
|---|---|---|
| `mod-lf`(후보 모듈, `0c79d80`) | 141 passed | 같음 |
| `s2-cand-1..3`(느린 probe LF) | 각 6 passed. 이미지 2/회 모두 `via` deferral, `worker_alive` False | 같음(11회 → 3회 재현) |
| `s2-cand-crlf-1` | 6 passed, 같은 이미지 기록 | 새로 봄(CRLF) |
| `s2-base-1`(BASE 시험 + probe) | 6 failed, 6건 모두 `HarnessNoSignal` | 같음 |
| `c8-mod`(`c8b9833` + 후보 시험 + 탐침) | 144 passed(141 + PA 3) | G-P08b 공개 bytes 위에서도 통과 |
| `c8-slow-1·2` | 각 6 passed, `via` deferral, `worker_alive` False | 새로 봄 |

- **변이 MB-1~4:** p9 결과(10·3·9·10 failed)를 보고와 `runs/mut-MB-*`로 판독했다. MB-1은 `j-mb1`로 재현했다(NS·DF 10 + PA 3).
- **결정성 판단:**
  - 느린 probe는 `_write_health_checkpoint`를 무조건 `OSError`로 바꾼다. 그래서 첫 `_checkpoint_health` 호출(첫 블록 또는 첫 빈 대기)에서 부채가 생긴다. 시점은 stop 전이고, 시간과 무관하다.
  - trigger는 join 반환 뒤에 판정하고, 그때 worker는 끝나 있다. 그래서 결과는 실행 순서에 기대지 않는다. 후보 LF 3회·CRLF 1회·`c8b9833` 2회 모두 같은 기록이었다.
  - 이 probe는 CI의 "유예" 원인은 재현하지만, CI에서 그 유예가 생기는 시점(drain 중일 수 있음)은 재현하지 않는다. 그 공백이 PA-01이다.
- **무효 실행(인자 순서 실수, 판정에 쓰지 않음):**
  - `slow-cand-1..3`, `slow-base-1`: eol 인자가 빠져 pytest usage error 4로 끝났다.
  - `slow-mrpre-1`·`runs/slow/`: 변이가 적용되지 않았다.
  - 지우려 했으나 안전 검사가 삭제를 막아 그대로 두었다. 유효 실행은 `s2-*`·`slow2/`·`c8-*`·`j-*`·`mod-lf`다.

## 5. 문제없음으로 본 항목

- **C 행 helper 이동:** diff(`base-to-candidate-test.diff`)에서 C 행 함수는 첫 문장 뒤에 helper 호출과 `def _assert_crash_recovery` 머리만 더해졌다. 본문 줄은 문맥 그대로다. p9 AST 증거(`ast-proof.json`)와 맞는다.
- **ready 값 `via`:** 부모의 `value[...]` 사용처는 key 집합을 단언하지 않는다(판독). 그래서 기존 128행은 영향이 없다. 모듈 141 통과와 맞는다.
- **NS-07:** 04-FIX actor 진단(`HarnessNoSignal`, (True, 1, 0), 조각 observed)이 그대로인 것을 고정한다. trigger 줄이 정확히 한 번 있다는 전제 단언도 둔다.
- **oracle:** `via`, stage, `worker_alive`, 진단 key·조각은 손 literal이다. 유예 주입은 제품 메서드와 표시 상태다(sleep 순서 없음).

## 6. 미검증

- 실제 3.11 runner의 유예 빈도와 시점
- `c8b9833` 위 모듈 CRLF와 변이 MB-2~4(가벼운 재확인 범위 밖)
- 실제 CI 실행

## 7. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 쓰기는 `build/ci-timing-04b/review-pa-r1/`과 scratchpad뿐이다. p9 산출과 미추적 보류 4건은 건드리지 않았다.

## 재확인 r2(rcy-claude-pb, 작성자가 되기 전, r2 대상, CHANGES_REQUESTED S3 1, 검토자가 쓴 파일) 원문

CHANGES_REQUESTED — CI-TIMING-04b r2 재확인(rcy-claude-pb, CI-TIMING-04-FIX R1·R2 검토자, root 배정 r210, pA 대신) / OPEN S0 0 · S1 0 · S2 0 · S3 1. CT04B-PA-01·PA-02·PA-03은 닫혔다.
- **지정 항목은 성립:**
  - 부채가 join **도중**에 생기는 행 NS-08~10이 들어갔고, MR-PRE는 그 셋에서만 죽는다.
  - S4 문구 둘이 반영됐다.
  - 기존 141행은 bytes 그대로다.
  - 모듈 144/144다. 느린 환경 probe 아래 C 행 6개는 결정적으로 `via` deferral로 통과한다.
- **고칠 것(PB-CT04B-01):** 이 단위가 닫으려는 CI 틈(46ce863 core3.11의 유일한 실패 G17-NS-03)이 **NS-03에서는 닫히지 않는다.**
  - NS-03은 `via == "finish"`를 단언한다. 그래서 주입 없는 대조 행에서 CI 부하로 실제 유예가 생기면, 이제 `'deferral' == 'finish'`로 실패한다.
  - NS-05도 같은 전제("자발 유예 없음")에 기대어 `DID NOT RAISE HarnessNoSignal`로 실패한다.
  - 유예를 모든 stage-13 CHILD에 강제한 검토 probe로 두 행을 결정적으로 재현했다.
  - 판정을 "관측된 부채가 있을 때만 deferral 허용"으로 바꾸고 그 모양의 행을 더하면 된다. 제품 변경은 없다.
- 검토자 판정이며 최종 승인 아님

# CI-TIMING-04b r2 재확인(pB)

## 0. 입력

| 항목 | 내용 |
|---|---|
| 배정 | root r210(pA가 R3로 바빠 pB가 맡음). root 참고: GS-P09b 후보 `46ce863`의 3.11 CI가 NS-03에서 `HARNESS_NO_SIGNAL`(유예 관측)로 실패했고, 이 단위가 그 틈을 닫는다 |
| 근거 | pA R1 `review-pa-r1/report.md` `d0f3d90a`(CT04B-PA-01 S3, PA-02·03 S4), 판정 `decisions-r1.json` `9972e517` |
| 대상 | `r2/report.md` `5542f8ff`, 추록 `r2/case-space-addendum-a4.md` `40347fc3`, 시험 `ecbc47e5`, 사례 문서 `fa4ffd07`, `r1-to-r2-test.diff` `60a3c712`, `r2/tools/r2_rows.py` `486309c7` |
| 기준 | G-P08b 공개 후보 `c8b9833`. 이 시험 파일은 `c8b9833`에서 `3d02bb65`(= CI-TIMING-04-FIX r2, `0c79d80`과 같음)다 |
| CI 증거 | `build/ci-evidence/gs-p09b-46ce863-core311.log` `e234fbfd`: `1 failed, 32731 passed`. 실패는 `test_g17_ns_03_control_still_reaches_the_checkpoint`, `HARNESS_NO_SIGNAL … [recorder health deferral observed] (exit 3, 1.9 s)`, `health_deferred: true, stop_recovered: 1, deferral_resolved: 0`. core3.13은 32,732 passed다 |
| 실행기 | 내가 따로 썼다: `review-pb-r2/tools/run.py`(`git archive c8b9833` + r2 시험·문서, 접두 단언, import 출처, `-B`, `-W error::ResourceWarning`) |

## 1. 지정 항목

| 항목 | 판단 | 근거 |
|---|---|---|
| 부채를 worker join 직후에 본다는 행 | **성립** | NS-08·09·10은 `service.start()` 앞에서 `service._consume`을 감싼다. writer가 반환한 뒤 `armed`이면 제품 자신의 유예를 부른다(08·09 `_defer_health()`, 10 `WRITE_DEFERRAL` = G-P08b `_HealthDeferred` + B1 막음, CI 모양). 그래서 부채가 stop의 join **도중**에만 생기고, join 직후에만 보인다. pA 탐침과 같은 모양이다 |
| 검토 변이 MR-PRE | **NS-08~10만 KILLED** | `mut-MR-PRE`(pA 정의 그대로: `pre=debt()`를 join 전에 재서 넣음): 3 failed(NS-08·09·10), 13 passed |
| S4 문구 | **반영** | PA-02: 사례 문서가 `c8b9833` 판 bytes 그대로(§26 G-P08b까지) + §27 append다(prefix 확인, CR 0). PA-03: §27.1에 "이전 run의 `_deferred_health_runs`도 관측식에 들어가며, 이 actor는 run이 하나라 닿지 않는다" 한계 문단이 있다 |
| 기존 141행 불변 | **성립** | `r1-to-r2-test.diff`가 지운 줄 0, 더한 줄 23이다(`START_ANCHOR`, `_writer_exit`, NS-08~10 parametrize 한 함수). 모듈은 141 + 3 = 144다 |
| 추록이 시험보다 먼저 | **성립(파일 시각)** | A-4 15:06:54, `r2_rows.py` 15:07:10, 시험 15:07:11(KST) |
| 느린 환경 probe 결정성 | **C 행은 결정적. 그러나 범위가 기본 CHILD뿐(§2)** | p9 probe `ct04b_slow_probe.py`는 `_write_health_checkpoint`를 무조건 `OSError`로 바꿔 첫 checkpoint부터 부채를 만든다. 시간과 무관하다. 내 실행 `slow-ns03`에서 C-037~039·C-076~078은 6 passed였고, probe 기록 3건이 모두 `via` deferral, `worker_alive` false였다. 그러나 이 probe는 `child is crash.CHILD`일 때만 강제하므로, CHILD를 바꿔 쓰는 행과 대조 행의 CI 모양은 보지 않았다 |

## 2. 발견

### PB-CT04B-01 (S3, 이 단위 목적에 직접 걸림) — 자발 유예가 생기면 NS-03·NS-05가 여전히 CI에서 실패한다

- **사실(코드):**
  - `test_g17_ns_03_control_still_reaches_the_checkpoint`는 주입 없이 `_checkpoint_attempt(…, 2, 13)`을 부르고 `value["via"] == "finish"`를 단언한다.
  - `test_g17_ns_05_…`는 finish hook을 no-op으로 바꾸고 `pytest.raises(HarnessNoSignal)`와 진단 (False, 1, 0)을 단언한다.
  - 두 행 모두 "그 실행에서 recorder가 스스로 유예하지 않는다"는 전제 위에 있다.
  - 그런데 CI 3.11은 바로 그 전제를 깼다. 46ce863 NS-03에서 `health_deferred: true`, `stop_recovered: 1`이었다.
- **재현(이 PC, 결정적):**

  | 실행(`review-pb-r2/runs/`) | probe | 결과 |
  |---|---|---|
  | `slow-ns03` | p9 `ct04b_slow_probe.py`(기본 CHILD만 강제) × NS-03 + C 6 | **1 failed: NS-03 `AssertionError: assert 'deferral' == 'finish'`**. C 6 passed |
  | `slow-any` | 검토 probe `tools/pb_any_child_slow_probe.py`(같은 강제를 모든 stage-13 CHILD에) × NS·DF 16 | **2 failed: NS-03(위와 같음), NS-05 `Failed: DID NOT RAISE HarnessNoSignal`**. NS-01·02·04·06~10, DF 6은 통과 |

- **기제:**
  - 04b trigger는 join 직후 부채가 참이면 READY `via` deferral을 낸다. 이것은 의도한 동작이고, C 행과 DF 행은 그 덕에 CI 모양에서 통과한다.
  - 그러나 NS-03·NS-05의 판정은 그 경로를 "틀림"으로 본다.
  - 04-FIX 때도 같은 전제였다. 그때는 NS-03이 `HarnessNoSignal`로 실패했다(CI 증거 그대로). NS-05는 진단 튜플이 (True, …)가 되어 실패했을 것이다.
  - 그래서 46ce863의 실패는 이 단위 뒤에도 메시지만 바뀌어 남는다.
- **고칠 것(제품 변경 없음, 제안):**
  - (가) ready 값(와 `no-checkpoint.json`)에 관측된 부채 `debt = any(debt_seen)`를 싣는다.
    - NS-03: "`via == "finish"`, 또는 `via == "deferral"`이면서 `debt is True`"
    - NS-05: "부채가 없으면 지금처럼 `HarnessNoSignal`·조각 NO·(False, 1, 0). 부채가 생겼으면 READY `via` deferral이면서 `debt is True`"
    - 이렇게 하면 MB-2(부채 조건 없음)는 부채 거짓인데 deferral이 되므로 두 행에서 계속 죽는다.
  - (나) 위 강제 모양(모든 stage-13 CHILD의 try-only 쓰기 거절)을 정식 행으로 더한다. 예: NS-03b(대조 + 자발 유예), NS-05b(finish 누락 + 자발 유예). 지금 r2에서는 실패하고 고친 판에서 통과해야 한다.
  - (다) 추록 A-5를 시험 변경 전에 쓴다. 느린 환경 probe 증거의 범위를 "모든 stage-13 행"으로 넓힌다.
- **내 이전 검토와의 관계:** 이 노출은 CI-TIMING-04-FIX r2 때부터 있었다. 나는 그 단위의 R1·R2 검토자였고(R2 `build/ci-timing-04-fix/review-pb-r2/report.md` `8f8967c1`, ACCEPTABLE), 자발 유예 아래의 대조 행 판정을 보지 않았다. 이번에 바로잡는다.

## 3. 실행 요약(이 PC, 한 번에 하나, 실행마다 L34: RAM 8.4 GB·커밋 4.7 GB 근처)

| 실행 | 결과 |
|---|---|
| `mod-lf`(모듈 전체) | 144 passed(51 s) |
| `mut-MR-PRE` × NS·DF 16 | 3 failed(NS-08·09·10) / 13 passed |
| `slow-ns03`(p9 probe) × NS-03 + C 6 | 1 failed(NS-03) / 6 passed |
| `slow-any`(검토 probe) × NS·DF 16 | 2 failed(NS-03, NS-05) / 14 passed |

- CRLF·MB-1~4는 작성자 결과(`r2/runs/`)를 읽었다(MB-1 13, MB-2 3, MB-3 12, MB-4 13 failed, CRLF 144). 다시 돌리지 않았다.

## 4. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0, L35 HEAVY 0
- **쓰기:** `build/ci-timing-04b/review-pb-r2/`(보고서, checkpoint, `tools/run.py`, `tools/pb_any_child_slow_probe.py`, `runs/` 4)와 scratchpad(끝나고 지움)뿐이다. p9·pA 산출은 읽기만 했다.

## 재확인 r3(rcy-claude-pb, 작성자가 되기 전, r3 대상, CHANGES_REQUESTED S3 2, 검토자가 쓴 파일) 원문

CHANGES_REQUESTED — CI-TIMING-04b r3 재확인(rcy-claude-pb, root 배정 r214) / OPEN S0 0 · S1 0 · S2 0 · S3 2. PB-CT04B-01은 그 모양(join까지 남는 부채)에서 닫혔다.
- **지정 항목은 성립:**
  - NS-03·NS-05는 진단에 부채가 관측될 때만 deferral 갈래를 허용한다(`VIA_DEBT`, `_skipped_finish_branch`).
  - 내 강제 유예 probe(`f2f7e687`) 아래 r3는 18/18이고, NS-03·NS-05 갈래는 deferral이다. 주입이 없으면 finish / no-signal이다. NS-03b·05b는 늘 deferral이다.
  - 실제 CI 오류 종류(`_HealthDeferred`, B1 꺼짐)로 다시 해도 r3의 NS-03·NS-05는 통과하고, r2 시험은 둘 다 실패한다.
  - 기존 행은 AST가 같다(38개, 바뀐 것은 CHILD의 `debt` 키 한 줄과 함수 넷). 옮긴 단언 11개는 순서까지 같다. 모듈은 146/146(LF·CRLF)이고, 제품 bytes는 0이다.
- **고칠 것(새 probe로 찾음):** G-P08b 제품(`c8b9833`)에서는 try-only 쓰기 거절 `_HealthDeferred`가 **해소 가능**하다. 그래서 자발 유예가 join 전·도중에는 B1으로, stop에서는 B3로 닫힐 수 있다. 46ce863에는 B1·B3가 없어 이 경로가 CI에 나타나지 않았다.
  - **PB-CT04B-02(S3, 판정 r2 범위):** NS-05의 신호 없음 갈래가 r2의 `deferral_resolved == 0`을 그대로 요구한다. 자발 유예가 B1으로 join 전에 닫히면 `(False, 1, 1)`로 실패한다(4/4 결정적).
  - **PB-CT04B-03(S3, r3가 바꾸지 않은 행):** `service._defer_health()`를 주입하는 NS-01·02, DF-01~06, NS-07은 먼저 있던 해소 가능한 유예에 그 부채가 합쳐진다. 그러면 B1·B3가 닫아 `'finish' == 'deferral'`, NS-07 `(True, 0, 1)`로 실패한다.
- 검토자 판정이며 최종 승인 아님

# CI-TIMING-04b r3 재확인(pB)

## 0. 입력

| 항목 | 내용 |
|---|---|
| 배정 | root r214. 근거: 내 r2 재확인 `review-pb-r2/report.md` `7b3c47c2`(PB-CT04B-01), 판정 `decisions-r2.json` `18958ccb` |
| 대상 | `r3/report.md` `638a9306`. 추록 A-5 `be75dda3`(06:32:50Z), P-1 `f4374244`. 시험 `4a1b1ca5`, 문서 `c69ebc1a`. `r2-to-r3-test.diff` `594427ed`, `ast-proof.json` `a512e48a` |
| 기준 | G-P08b 공개 후보 `c8b9833`(`recording.py` `6509473d`, `library.py` `b1bb00cc`) |
| 실행기·도구(내 것, p9 도구와 따로) | `tools/run.py` `7233556a`: `git archive c8b9833` + r3 또는 r2 후보, 접두 단언, CR 0, import 출처, `-B`, `-W error::ResourceWarning`, 실행마다 L34 |
| | `tools/pb_resolvable_probe.py` `57a05784`: 방식 `once` / `blocked` / `resolved-early` / `once-trace` |
| | `tools/ast_check.py` `ec5c3932` → `ast-check.json` `d4be1694` |
| | r2 검토 probe `../review-pb-r2/tools/pb_any_child_slow_probe.py` `f2f7e687`(읽기만, 실행 tree에 복사) |

## 1. 지정 항목

| 항목 | 판단 | 근거 |
|---|---|---|
| NS-03·NS-05가 부채가 관측될 때만 deferral을 허용 | **성립** | NS-03 `_control_branch`: `(via, debt)` ∈ {`("finish", False)`, `("deferral", True)`}. NS-05 `_skipped_finish_branch`: READY이면 `("deferral", True)`만 받는다. 신호 없음이면 r2 단언 그대로다(진단 `health_deferred` False 포함). `debt = any(debt_seen)`는 `no-checkpoint.json`의 `health_deferred`와 같은 식이다 |
| 판정이 살아 있음 | **성립(p9 실행 기록 대조)** | 변이 9개 정의(`r3/tools/run.py` MUTANTS)와 `r3/runs/mut-*` 실패 행이 보고서 §2와 같다. MB-2 → NS-03·05·07, MD-T → NS-03, MD-F → NS-03b·05b, MO-03 → NS-03b, MO-05 → NS-05b. 변이 없는 CHILD에서는 trigger가 `debt_seen[-1]`일 때만 deferral을 내고 stage-13 join이 한 번뿐이다. 그래서 (deferral, False)·(finish, True)는 변이에서만 나온다. 판정은 trigger와 관측의 일관성 oracle이다 |
| 강제 유예 probe로 두 갈래가 결정적 | **성립** | `osany-r3`(내 probe `f2f7e687` × NS·DF 18): 18 passed. junit `branch`는 NS-03 deferral, NS-05 deferral. `plain-r3`(주입 없음): 18 passed, NS-03 finish, NS-05 no-signal. NS-03b·05b는 모든 실행에서 deferral로 통과했다 |
| 실제 CI 오류 종류에서도 PB-CT04B-01이 닫힘 | **성립** | `blocked-r3`(모든 try-only 쓰기 `_HealthDeferred`, B1 꺼짐 = 46ce863 NS-03 모양, 부채가 join까지): NS-03·NS-05는 deferral 갈래로 통과했다. `blocked-r2`(같은 probe, r2 시험): NS-03 `'deferral' == 'finish'`, NS-05 `DID NOT RAISE HarnessNoSignal`. 나머지 실패 NS-07은 PB-CT04B-03 |
| 기존 행 불변 | **성립** | `ast-check.json`: 같은 최상위 이름 38개. 바뀐 것은 `CHILD`(ready 값에 `'debt':any(debt_seen)`와 주석 한 줄뿐), `_no_signal`, `_signal_via`, NS-03, NS-05다. 지운 이름은 0이다. r2 `_no_signal`+`_signal_via`의 단언 11개와 r3 `_stage13`의 단언 11개는 AST가 소스 순서로 같다(p9 `ast-proof.json`과 같은 결론). 두 helper가 받는 결과는 r2와 같다(판독) |
| 모듈 | **146 / 146 passed**(`mod-lf` 58 s, `mod-crlf` 58 s). 경고 0 |
| 제품 bytes 0 | **성립** | `r3/candidate/`는 시험과 문서 2파일뿐이다. 실행 tree의 `recording.py`·`library.py`가 `c8b9833` blob(`6509473d`, `b1bb00cc`)과 같다 |
| 사례 문서 | **성립(문구 하나는 아래)** | `c8b9833` 판(§26까지) bytes로 시작하고 CR 0이다. §27은 r3 판정·행·변이·실행과 맞다. "부채 없는 갈래는 제품 대역 없이 강제할 수 없다"는 한계 문장과 NS-03b·05b를 "`46ce863` 모양"이라 부른 것은 PB-CT04B-02에서 함께 고친다 |
| 추록이 시험보다 먼저 | **성립(파일 시각)** | A-5 15:32:50, 후보 폴더 15:34:12, 시험 15:35:40(KST). P-1은 기록 방법만 바꿨다(`record_property` → `user_properties`) |

## 2. 발견

- **두 발견의 공통 기제(`c8b9833` `recording.py` 판독, probe trace `hd-once-trace-r3`):**
  - try-only 건강 쓰기가 bound에 거절되면 `_HealthDeferred`다. `_defer_health(error)`는 이를 **해소 가능**(`_write_deferred_runs`)으로 둔다.
  - 이때 consumer의 다음 `_checkpoint_health` 기회(다음 block이나 0.1 s idle)에서 B1 `_try_resolve_open`이 try-only 해소를 시도한다. 성공하면 `resolve_capture_health_deferral`이 불려 `resolved_calls`가 1이 되고 부채가 사라진다. 실패하면 1 s 동안 다시 시도하지 않는다.
  - 오류 없는 `_defer_health()`는 해소 가능한 쓰기 유예가 이미 있으면 관측 불명으로 바뀌지 않는다. 그래서 같은 해소 가능 부채에 합쳐진다.
  - stop의 B3 `_resolve_closing`(force)는 join **뒤에** 그 부채를 닫는다. trigger는 join 직후라 B3보다 먼저다.
  - 46ce863(GS-P09b 후보)는 `c8b9833`의 자손이 아니고, `recording.py`에 `_try_resolve_open`·`_resolve_closing`이 없다. CI 증거의 `deferral_resolved: 0`은 해소 경로가 없었기 때문이다. 이 단위의 공개 기준인 G-P08b 위에서는 B1·B3 경로가 새로 열린다.
- **내 probe와의 관계:** r2 검토 probe는 `OSError`를 던진다. 이것은 해소 불가(관측 불명)라 부채가 늘 join까지 간다. 그래서 r2 검토에서 이 종류를 보지 못했다. 이번에 해소 가능한 종류로 넓혔다.

### PB-CT04B-02 (S3, 판정 r2의 NS-05 범위) — B1이 join 전에 닫은 자발 유예에서 NS-05가 실패한다

- **사실:** `_skipped_finish_branch`의 신호 없음 갈래는 `(health_deferred, stop_recovered, deferral_resolved) == (False, 1, 0)`을 요구한다.
  - 자발 유예가 생겼다가 B1으로 join 전에 해소되면, join에서 부채가 관측되지 않는다. 그래서 finish 대역이 불리고 신호 없음으로 끝난다.
  - 진단은 `(False, 1, 1)`이다. 부채 관측은 없고 해소 기록만 남는다.
  - 판정 r2는 "NS-05 must not assume 'no spontaneous deferral'"이다. 그런데 이 갈래는 r2 판정을 그대로 두어 "해소된 자발 유예 없음"을 여전히 전제한다.
- **재현(결정적):** `resolved-early` 방식은 `service.start()` 직후 main thread에서 `service._defer_health(_HealthDeferred('HEALTH_WRITE_DEFERRED'))`를 부르고, 이어 제품 자신의 B1 `service._try_resolve_open()`을 부른다. 앞의 것은 이 시험의 `WRITE_DEFERRAL`에서 B1 막기를 뺀 것이다. B1은 17/17 actor에서 `True`를 돌려줬다(`.actor` 기록).

  | 실행 | 결과 |
  |---|---|
  | `early-r3`(× NS·DF 18) | 2 failed: **NS-05 `assert (False, 1, 1) == (False, 1, 0)`**, NS-07(PB-CT04B-03). NS-03은 `("finish", False)`로 통과 |
  | `early-rep1~3`(× NS-03·03b·05·05b·07) | 3회 모두 같은 2 failed |
  | `early-r2`(r2 시험) | 같은 2 failed. r2부터 있던 노출이고 r3가 만든 것은 아니다 |

- **CI 도달성:** 이 모양은 느린 actor가 1 s 문턱을 넘겨 실제 try-only 쓰기가 거절되고, 다음 기회의 B1이 성공하면 생긴다. 2트랙에서는 첫 B1이 sealer 등록과 부딪혀 거절되는 일이 이 PC에서 잦았다(`hd-once-trace-r3`: `resolve … raise _HealthDeferred`, 그 뒤 1 s 대기). 그러면 부채가 join까지 가서 deferral 갈래가 된다. 그래서 빈도는 NS-03 원래 실패보다 낮다고 본다. 재지는 않았다.
- **고칠 것(제안, 제품 변경 없음):**
  - (가) NS-05의 신호 없음 갈래는 `deferral_resolved`를 0으로 묶지 않는다.
    - join에서 부채가 없으면 B3(`_resolvable_run`)는 돌지 않는다. 그래서 이 갈래의 해소는 모두 join 전 B1이다. NS-05의 목적(부채 없는 stop에서 finish 누락을 NO로 진단)은 `(health_deferred, stop_recovered) == (False, 1)`과 조각 NO로 지켜진다.
    - 더 좁히려면 CHILD가 join 때의 `len(resolved_calls)`를 진단에 싣고 "stop 안 해소 0"을 단언한다. 그 경우 `NO_SIGNAL_KEYS`가 바뀐다.
  - (나) 위 `resolved-early` 모양을 정식 행으로 더한다.
    - NS-05c: 신호 없음 갈래, `(False, 1, 1)`
    - NS-03c: `("finish", False)` 갈래
    - 이 둘은 "실제 유예가 있었는데도 부채 없는 갈래"를 제품 대역 없이 결정적으로 보인다. 그러면 사례 문서 §27의 한계 문장("부채 없는 갈래는 제품 경로 대역 없이 강제할 수 없다")도 고칠 수 있다.
  - (다) r3 NS-05 판정(`deferral_resolved == 0`)을 변이로 두고 NS-05c에서 죽는지 본다.
  - 판정 r2의 "otherwise keep"(부채 없으면 r2 결과 유지)과 (가)가 한 성분에서 다르다. 범위는 root가 정한다.

### PB-CT04B-03 (S3, r3가 바꾸지 않은 이 단위의 행) — 주입한 부채가 자발 유예에 합쳐져 B1·B3로 닫힌다

- **사실:** NS-01·02와 DF-01~06은 stop 직전에 `service._defer_health()`를, NS-07은 trigger 없이 같은 주입을 쓴다. 해소 가능한 자발 유예가 먼저 있으면 주입한 부채가 그 유예에 합쳐진다(위 기제).
  - **NS-01·02, DF-01~06:** B1이 join **도중**(consumer가 block 1을 drain하며) 닫으면, join 직후 부채가 없어 finish 갈래가 된다. 이때 `assert value["via"] == "deferral"`이 실패한다.
  - **NS-07:** B3가 stop에서 닫으면 `(True, 0, 1)`, B1이 join 전에 닫으면 `(True, 1, 1)`이다. 둘 다 `(True, 1, 0)` 단언에 실패한다.
  - 이 행들은 r1·r2에서 이 단위가 넣었고, r3에서 bytes가 같다. 따라서 회귀가 아니라 원래 있던 노출이다.
- **재현:**

  | 실행(방식) | r3 결과 | r2 결과 |
  |---|---|---|
  | `once`(첫 쓰기만 `_HealthDeferred`, B1 자유) × NS·DF 18 | `hd-once-r3`·`rep2`: 4 failed(**NS-02, DF-01·02·03** `'finish' == 'deferral'`). `rep3`: 5 failed(같은 넷 + **NS-07 `(True, 0, 1)`**). 1트랙 행은 3/3 같다 | `hd-once-r2`: 6 failed(NS-02, NS-07, DF-02·03, 그리고 PB-CT04B-01 모양의 NS-03·NS-05) |
  | `blocked`(모든 쓰기 `_HealthDeferred`, B1 꺼짐) | `blocked-r3`: 1 failed(**NS-07 `(True, 0, 1)`**, B3가 닫음) | `blocked-r2`: NS-07 + NS-03·NS-05 |
  | `resolved-early` | NS-07 `(True, 1, 1)`(4/4) | 같음 |

  - trace(`hd-once-trace-r3`, 1트랙): `defer _HealthDeferred` → 주입 `defer None`(이미 `_write_deferred_runs`에 있음) → `join-enter` → `resolve … returned True`. join 도중에 부채가 닫혔다.
- **CI 도달성:** 자발 유예가 주입보다 먼저 있어야 한다. 그 점이 46ce863 NS-03 조건보다 하나 더 걸린다. NS-07은 B3가 force(bound 밖)라 그 조건만 맞으면 거의 언제나 닫힌다.
- **고칠 것(제안, 제품 변경 없음):**
  - 주입한 부채가 자발 유예 상태와 무관하게 해소 불가가 되게 한다. 예: `service._defer_health(OSError('row'))`. `_resolvable`이 거짓이라 관측 불명이 되고 B1·B3가 닫지 않는다. 자발 유예가 없을 때의 상태는 지금 `_defer_health()`와 같다(관측 불명 + 부채).
  - 고친 뒤 `once`·`blocked`·`resolved-early` 세 probe × NS·DF 18이 0 failed여야 한다.
  - 이 단위(r4)에서 고칠지 후속으로 돌릴지는 root가 정한다. 나는 이 단위를 권한다. 행을 이 단위가 넣었고, 목적이 CI 시점 견고성이기 때문이다.

## 3. 실행 요약(이 PC, 한 번에 하나, 실행마다 L34: RAM 10.9~11.9 GB·커밋 7.1~7.4 GB)

| 실행(`runs/`) | 시험 | probe(방식) | 결과 |
|---|---|---|---|
| `mod-lf` / `mod-crlf` | r3 | 없음 | 146 / 146 passed |
| `plain-r3` | r3 | 없음 × NS·DF 18 | 18 passed(NS-03 finish, NS-05 no-signal) |
| `osany-r3` | r3 | `f2f7e687`(OSError) | 18 passed(NS-03·NS-05 deferral) |
| `blocked-r3` / `blocked-r2` | r3 / r2 | `blocked` | 1 failed(NS-07) / 3 failed(NS-03, NS-05, NS-07) |
| `hd-once-r3`·`rep2`·`rep3` / `hd-once-r2` | r3 / r2 | `once` | 4·4·5 failed / 6 failed(위 표) |
| `hd-once-trace-r3` | r3 | `once-trace` × NS-02·03·05 | 1 failed(NS-02). trace 기록 |
| `early-r3`, `early-rep1~3` / `early-r2` | r3 / r2 | `resolved-early` | 매회 NS-05·NS-07 2 failed / 같음 |

- **probe 판:** `hd-once-r3`는 probe 첫 판 `de910c9a`(once·blocked만), `hd-once-trace-r3`는 둘째 판 `9b9f09ba`로 돌렸다. 나머지는 최종 판 `57a05784`다. 뒤 판은 방식을 덧붙이기만 했다. `once` bytes는 같고, `rep2`·`rep3`가 같은 결과를 냈다.
- **실행 규모:** 실행은 모두 1분 이하다. 내가 돌린 변이는 0이다(p9 변이 9개는 기록을 대조했다). L35 HEAVY 0.

## 4. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0, L35 HEAVY 0
- **쓰기:** `build/ci-timing-04b/review-pb-r3/`(보고서, checkpoint, `tools/` 3, `ast-check.json`, `runs/` 16)와 scratchpad의 실행 tree(실행마다 지웠고 폴더도 지움)뿐이다. p9·pA 산출과 내 r2 검토 산출은 읽기만 했다.

## 재확인 r4(root 하위 검토자, r4 대상, CHANGES_REQUESTED S3 2, root 저장 사본) 원문

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 2

> root 저장 메모: 하위 재확인자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·발견·수치는 반환 본문 그대로이고 §0·§1 세부 서술은 요지만 옮겼다. 증거는 같은 폴더의 `checkpoint.md`, `ast-recheck.json` `f7ee0425`, `tools/`(6), `runs/`(13)다. root 판정은 `build/ci-timing-04b/decisions-r4.json`이다.

# CI-TIMING-04b r4 재확인(root 하위 비작성자, D06) — 최종 승인 아님

## 0. 입력

- 대상 `r4/report.md` `2603d586`(작성 rcy-claude-pb), 시험 `a49f8540`, 문서 `4dfa7025`, `candidate.diff` `16f685f5`, `r3-to-r4-test.diff` `3a854eaa`, `r3-to-r4-doc.diff` `28b251ca`, `ast-check.json` `3c86434d`, 추록 A-6 `b7bce50a`.
- 근거 pB r3 재확인 `7dca2b7f`, 판정 `decisions-r2.json`·`decisions-r3.json` `64dc14e7`. 기준 `c8b9833`(`recording.py` `6509473d`, `library.py` `b1bb00cc`).
- 실행: 실행마다 `c8b9833` archive를 새로 풀고 제품 blob 대조 뒤 r4 시험을 덮었다. 13회 모두 `recoryn.__file__`가 scratch tree 안. `-W error::ResourceWarning`, 한 번에 하나, RAM·커밋 ≥ 6 GB 단언(4회 HOLD 뒤 재실행).

## 1. 지정 항목

- **PB-CT04B-02 — 닫힘.** NS-05 신호 없음 갈래의 `deferral_resolved == resolved_at['join']`은 제품 불변식이다(부채 없는 join에서 B3 :436/:415는 None, stop 나머지 경로에 해소 호출 없음). NS-03c·05c는 제품 B1이 join 전에 닫은 실제 유예를 결정적으로 만든다. RR-MO5(r3의 `== 0`으로 되돌림)는 NS-05c만 죽인다.
- **PB-CT04B-03 — 정의된 모양에서 닫힘.** `ROW_DEFERRAL`(OSError)은 :286에서 run을 unknown으로 만들어 그 뒤 B1·B3가 새로 시도하지 않는다. 주입 없음·once·blocked·resolved-early·f2f7e687·P·P+once에서 24/24. c행 4개가 합쳐짐 모양을 실제로 만들고 RR-MI가 정확히 그 4행만 죽인다. 남는 끼어듦 하나는 RR-CT04B-01.
- **약화 없음.** AST: 바뀐 6, 더한 12, 지운 0, 같은 66(pB 방식 47). 바뀐 단언은 판정 r3가 허용한 같거나 더 엄격한 관계식이다. fail-fast harness는 살아 있다(RR-MB1 19 failed / 23.8 s, pB MB-1과 같은 행). 제품 bytes 0. r3에 diff 적용 결과와 `make_r4.py` 재생성 결과가 r4 bytes와 같다(+135/−21).
- **결정성.** 모듈 152/152(LF·CRLF). 갈래와 진단 수가 pB 기록과 같다. DEF-G15-R1의 P 술어를 `c8b9833`에 겹쳐도 결정적이다(관측). 다만 해소 가능한 자발 유예가 늘면 RR-CT04B-01의 창이 더 자주 열린다.
- **hash·수.** 모두 일치. 작은 어긋남: N-1 문서 시각 17:29:53 → 실제 17:30:25(내용은 맞음), N-2 pB 실행 두 회가 커밋 5.92·5.93 GB에서 시작(결과 영향 없음), N-3 `****152 / 152 passed****` 별표 겹침.
- **사례 문서 §27.** `c8b9833` bytes(153 062 B, CR 0)에 순수 추가. 판정 r3의 두 문구 수정은 정확하다.

## 2. 발견

### RR-CT04B-01 (S3) — 진행 중이던 B1이 행 주입 뒤에 끝나면 `row == join`이 실패한다

- B1(`_try_resolve_open` → `_resolvable_run`(잠금 없이 읽음) → `_resolve_attempt` → library 호출 → `resolved_calls += 1` → `_resolved`)이 `_resolvable_run`을 지난 뒤 main이 `ROW_DEFERRAL`(unknown 표시 → `row` 기록)을 마치고, 그 뒤 B1이 끝날 수 있다. 부채와 `via` deferral은 그대로지만 `join = row + 1`이 되어 `_row_item_kept`가 실패한다.
- 증폭 probe(`rr_inflight_probe.py` `8de05f60`, 해소 호출 앞 0.3 s, `armed` 직전 해소 가능 유예 + 0.15 s): NS-01·02·DF-01 `assert 0 == 1`, NS-07 `(T,1,1)`, 4/4.
- 범위: NS-01·02·07, DF-01~06, 판독상 c행 4개. NS-03c·05c는 해당 없음.
- 회귀는 아니다(r3에서도 같은 끼어듦은 finish로 실패). 실제 창은 B1의 SQL 시간(수 ms)이며 확률은 매우 낮다고 보나 재지 않았다.
- 제안(제품 변경 없음): CHILD가 `service._try_resolve_open`을 감싸 진행 중인 B1 수를 세고, `ROW_DEFERRAL`은 unknown 표시 뒤 그 수가 0이 되면 `row`를 적는다. 관측 probe가 통과하면 고쳐진 것이다.
- O-2(r4 변경 밖, 판독만): NS-06(`WRITE_DEFERRAL`)도 같은 기제로 finish가 되어 `via == "deferral"`이 실패할 수 있다.

### RR-CT04B-02 (S3, 문서) — §27.3 끝 문장의 c행 설명이 부정확하다

- 현재 "NS-03c·05c·01c·02c·07c·DF-01c는 … B1·B3로 닫히는 모양을 … 만든다". 실제로 NS-01c·02c·07c·DF-01c는 run이 unknown이라 아무것도 닫히지 않고, 어느 행도 B3가 닫는 모양을 만들지 않는다.
- 고칠 문장(예): "NS-03c·05c는 해소 가능 유예가 join 전 B1로 닫히는 모양을, NS-01c·02c·07c·DF-01c는 그 유예에 행의 해소 불가 부채가 합쳐져 B1 기회에도 닫히지 않는 모양을 이 PC에서 결정적으로 만든다." `section27-r4.md` 수정 뒤 `make_doc.py`·`make_diffs.py` 재실행.

## 3. 운영

- 13회 약 6.4분. 쓰기는 이 폴더와 scratch tree뿐이고 tree는 지웠다. 저장소 수정, Git 쓰기, herdr, 네트워크, 자동 메모리, Workflow, 하위 에이전트 0.

## 재확인 r5(같은 root 하위 검토자, r5 대상, ACCEPTABLE, root 저장 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 재확인자(r4와 같은 검토자)의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·수치·관찰은 반환 본문 그대로이고 §0·§1의 실행 방법과 판독 서술은 요지만 옮겼다. 증거는 같은 폴더의 `checkpoint.md`, `ast-recheck-r4-r5.json`, `tools/`(4), `runs/`(17)다. root 판정은 `build/ci-timing-04b/decisions-r5.json`이다.

# CI-TIMING-04b r5 재확인(root 하위 비작성자, 같은 검토자) — 최종 승인 아님

## 0. 입력

- 대상 `r5/report.md` `9fa5baf4`(작성 rcy-claude-pb), 추록 A-7 `a929d6d1`(고정 `addendum-a7.txt` `3ec97c5a`, 09:23:28Z), 시험 `a677aa5c`, 문서 `c74eaba1`, `candidate.diff` `785df4b7`, `r4-to-r5-test.diff` `5df0ca30`, `r4-to-r5-doc.diff` `6768eb49`, `ast-check.json` `32c66399`.
- 판정 `decisions-r4.json` `ffcc0836`, `g-p08b-contract/decisions-r7.json` `b2d25168`, `decision-stack-r1.json` `dfed43a2`.
- 실행: 실행마다 `c8b9833` archive를 새로 풀고 제품 blob을 단언한 뒤 후보 시험(필요 시 G-P08b r4 세 파일)을 얹었다. 17회 모두 `origin_in_tree` 참. diff 왕복(r4 + r4→r5 diff = r5 bytes, 새 archive + `candidate.diff` 2/2, `make_r5.py` 재생성)이 모두 같다.

## 1. RR-CT04B-01 — 닫힘

- B1의 유일한 진입 `_checkpoint_health`의 `self._try_resolve_open()`을 CHILD 감싸개가 `start()` 전부터 센다. main은 unknown 표시 뒤 count를 읽고 B1은 count를 올린 뒤 unknown을 읽으므로, count 0을 본 뒤 시작한 B1은 None을 내고, count > 0이면 main이 기다려 그 해소가 `row`에 들어간다. 대기 중 잠금을 잡지 않아 교착이 없다.
- `rr_inflight_probe.py`(`8de05f60`) × NS·DF 24: LF·CRLF 24 / 24 passed, 대상 9행 모두 `{'row': 1, 'join': 1}`. 변이 RR-MS-ROW(`b1_settled()` 줄만 지움): 정확히 그 9행이 `{'row': 0, 'join': 1}`로 실패.

## 2. O-2(NS-06) — pB가 고쳤고 독립 증폭으로 확인

- `WRITE_DEFERRAL`은 B1 막기를 다시 세우는 loop(`while True: inf; b1_settled(); if inf: break`) 뒤에 `_defer_health(_HealthDeferred)`를 부른다(진행 중 B1의 `_resolved`·실패가 막기를 덮어쓰기 때문).
- 독립 probe `rr5_ns06_probe.py` `9f28a85a`: r4는 NS-06 `'finish' == 'deferral'`로 실패, r5는 24 passed. 변이 RR-MS-W1(다시 세우기만 지움)은 막기가 풀려 실패. NS-10은 영향 없음.

## 3. RR-CT04B-02, N-3, 문서

- §27.3 끝 문장은 제안 문장 그대로, `****` 0개. r5 문서(167 511 B, CR 0)는 `c8b9833` 판(`f06a4eec`)으로 시작하고 바뀐 hunk는 모두 §27 안이다.
- 작은 사항(발견 아님): §27.1의 `row` 정의 줄이 "주입 직후"로 남아 있다(같은 절의 "진행 중 B1(r5)" 항목이 정확히 설명). 보고서의 실행기 hash `ce843623`은 지금 파일 `13e33741`과 다르다(뒤에 `--p08b-r4`를 더한 판). pB 실행 중 커밋 5.4 GB에서 시작한 회가 있다(L34 기준).

## 4. r4→r5 약화 없음

- AST: 바뀐 것 `CHILD`(줄 추가만), `ROW_DEFERRAL`, `WRITE_DEFERRAL` 셋, 더한 것·지운 것 0, 함수 62개 같음. 손 oracle은 그대로다.
- 제품 bytes 0. 모듈 152/152(LF·CRLF). fail-fast: RR-MB1이 r4와 같은 19행에서 실패. `rr5-plain` 24, `rr5-blocked`·`rr5-once` 24 / 24.

## 5. 새 기준(`c8b9833` + G-P08b r4 세 파일, library `85ba5ef2`)

- `rr5-p4-plain` 24 passed, `rr5-p4-inflight` 24 passed, `rr5-p4-ns06` 통과. 이 library는 공개 commit `28fd955`의 것과 같고, `28fd955`의 `test_append_durability_crash.py`는 `c8b9833` 판 그대로다.

## 6. g17 문서 합성 — 공개 생성기가 합성해야 한다

- 04b tail = r5 문서 − `c8b9833` bytes = 14 449 B(`\n## 27.`로 시작). r4 문서 `1854f7a6`(= `28fd955`) + tail = `b84e518f`(CR 0, 절 순서 §26 → §26.1 → §27, 서로 참조하지 않음).
- 04b 후보 문서를 그대로 복사하면 §26.1이 빠지고, `candidate.diff`의 문서 hunk는 r4 문서에 `git apply`가 거부한다. 공개 g17 = PARENT g17 bytes + tail.

## 7. 운영

- 17회 약 5.6분, 한 번에 하나, 시작 RAM 10.83~11.92 GB·커밋 6.12~7.27 GB. 쓰기는 `review-root-r5/`뿐(scratchpad 0). 검토자가 만든 `__pycache__` 셋(`r4/tools`, `r5/tools`, `review-root-r5/tools`)은 지웠다. Git 쓰기·repo 수정·herdr·네트워크·자동 메모리·Workflow·하위 에이전트 0.
