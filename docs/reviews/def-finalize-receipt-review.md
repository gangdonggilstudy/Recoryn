# DEF-FINALIZE-RECEIPT 관리 작업의 삭제 이력 수신증 갱신 검토

이 문서는 비작성자 검토 두 개를 바이트 그대로 싣는다(두 원문 모두 LF). 첫째(제품 diff 검토 R1, `build/def-finalize-receipt/review-root-r1/report.md`)는 root가 저장한 사본이다. 하네스가 하위 검토자의 .md 쓰기를 막아 root가 반환 본문을 저장했고, 판정·발견·권고는 반환 본문 그대로이며 §2 점검 결과의 세부 서술은 요지만 옮겼다(원문 머리의 'root 저장 메모'). 둘째(r2 재확인, `build/def-finalize-receipt/review-p9-r2/report.md`)는 rcy-claude-p9가 자기 검토 폴더에 직접 쓴 파일이고 'root 저장 메모'가 없다. 실린 bytes는 판정 r6·r7이 입력으로 적은 sha(`7d200601…`, `3c1c8bc4…`)와 같다. 이 단위의 다른 비작성자 검토 여섯(계약 검토 p8 R1, 계약 재확인 p9 r2, 봉인 확인 p9, 구현 가벼운 재확인 p9 R1, 재정렬 확인 pB, seq-r4 재정렬 확인)은 싣지 않는다. 그중 seq-r4 재정렬 확인(`build/def-finalize-receipt/seq-r4-check-root/report.md`)은 root 하위 확인자의 반환 본문을 root가 저장한 사본이다. 아래 경위에 요지를, 증거 목록에 sha를 적는다.

관리 작업(recover와 finalize)의 건강 복구와 확정 commit은 30초짜리 삭제 이력 수신증을 요구한다. 앱의 5초 주기 감사가 없는 경로(CLI `finalize`·`recover` 등)에서는 recover가 수신증 없이 하는 매체 검증·salvage가 길어질 수 있다. 그러면 건강 복구에 닿을 때 수신증이 이미 만료돼 `health_recovery`가 DEFERRED가 됐고, 새 수신증으로 시작한 재시도(CLI는 명령마다 새로 연다)도 같았다. 재검증 helper `_refresh_finalization_history`는 그 뒤의 두 지점(`finalize_unfinished`, `_finalize_session`의 확정 전)에서만 불렸고, 만료된 수신증만 갱신했다. 그래서 아직 유효하지만 다음 구간보다 짧게 남은 수신증은 그 구간 도중 만료돼, 확정 commit이 `ValidationError(DELETION_HISTORY_UNAVAILABLE)`로 거부되기도 했다(봉인 §1.1 BASE 실측). 이 단위는 `storage/library.py`에 이름 붙은 상수 `MANAGEMENT_RENEW_MARGIN_NS`(15 s)를 두고, helper의 갱신 조건을 '만료됨'에서 '남은 수명 < 15 s'(`LIFETIME_NS - elapsed < MANAGEMENT_RENEW_MARGIN_NS`, 정확히 15 s면 갱신하지 않음)로 바꾼다. 이 문턱은 helper의 세 호출 지점에 모두 적용된다(판정 D-6). 새 지점은 recover의 건강 복구 바로 앞이다. `_recover_session`이 새 메서드 `_renewed_capture_health`를 부르고, 이 메서드가 helper 뒤에 `_recover_capture_health`를 이어 부른다(helper가 돌려준 binding은 버린다). 나머지 둘은 기존 `finalize_unfinished` 지점과 `_finalize_session`의 확정 전 지점이고, 코드 변경 없이 새 문턱을 따른다. 새 지점에서 갱신이 실패하면 DEFERRED 판정이 된다. code는 `ValidationError`면 `DELETION_HISTORY_UNAVAILABLE`, `StateConflict`면 그 code(`DELETE_PENDING`·`DELETION_HISTORY_UNAVAILABLE`·`HEALTH_RECOVERY_PENDING`일 때) 또는 `HEALTH_RECOVERY_PENDING`, `OSError`·`sqlite3.Error`면 `HEALTH_RECOVERY_PENDING`이다. 이때 건강 복구는 건너뛰고 manifest 단계는 이어 간다. stall 세 가지(`_PublicationStalled`, `_AdmissionStalled`, `_HealthDeferred`)는 첫 except 갈래에서 그대로 다시 던지고(r2), 어느 갈래도 잡지 않는 예외와 함께 manifest 단계 없이 전파된다. capture scope(녹음 정지의 recover), 수신증 없음, `needs_fresh`, 다른 instance에서는 갱신하지 않는다. 그래서 녹음 정지의 recover는 전과 같은 건강 복구로 간다. 시계 연속성 검사, `can_publish` 바인딩, 만료 수신증으로 관리 작업에 바로 들어올 때의 admission 거부, 기존 두 지점의 binding 사용은 그대로다. `recover_session`(CLI `recover`, UI 복구)도 같은 `_recover_session`을 지나므로 같이 바뀐다. 더한 제품 줄에 SQL 문·네트워크·파일 쓰기·로그는 없다. 시험은 새 `tests/integration/test_finalize_receipt.py`(25행 28 node, 실제 Library와 SQLite, 주입한 이력 시계)이고, 사례는 `docs/testing/g04-unfinished-session-cases.md` §20에 덧붙인다(D-3: CLI `recover`·`finalize`의 종료 코드 2는 실제 거부에만 남는다). 공개 `library.py`는 이 변경을 G-P08b r4 판 위로 다시 정렬한 병합본이다(seq-r4, 판정 r8).

- 계약: rcy-claude-pa가 계약 r1·r2를 썼다. p8 검토 R1(`7e3c8dce`, ACCEPTABLE S3 6) 뒤 판정 r1(`f26717d2`)이 다음을 정했다. '만료 때만' 문턱 대신 측정한 건강 단계 길이에서 안전 계수와 하한으로 도출한 여유 M을 둔다. `recover_session`에도 적용한다. CLI 감사 thread는 두지 않는다. `library.py` 직렬 순서는 U2 → STG-TORN-01 → G-P08b → 이 단위 → DEF-G15-R1이다. 계약 r2(M = 15 s, D-6 요청) 뒤 판정 r2(`93b80cac`)는 M을 helper의 세 호출 지점에 모두 적용하게 했다(D-6). p9 계약 재확인(`4e02c39f`, CHANGES_REQUESTED S3 4) 뒤 판정 r3(`426eb802`)은 DFR2-01~04를 봉인에서 닫게 했다.
- 경우의 수 봉인: pA가 코드·시험보다 먼저 `build/def-finalize-receipt/case-space.md`(`dcb44218…`, 23행, 변이 14)를 봉인했다. `seal.txt` 14항목의 hash는 지금 파일과 같다. 수신증 의존 창을 나눠 재니 가장 긴 창이 1.67 s였다. 식 max(10 s, 2.5 × w_max)대로면 10 s지만, 데이터 비례 증가와 느린 runner, 비용 비대칭, 수명의 절반이라는 이유로 15 s를 유지했다. p9 봉인 확인(`148d4d69`, CHANGES_REQUESTED S3 1)의 DFS-01은 FR-4가 BASE와 후보를 가르지 못하고 MR-5 검출이 보이지 않는다는 것이다. 판정 r4(`bed20b9f`)에 따라 부록 r2(`722a667e`)가 (나)안을 적었다(FR-4 결과 하나 고정, 새 FR-4b, 남는 위험 기록). 부록 r1(`39fcb743`)은 FR-4 code·관찰 채널·seam을, 부록 r3(`155a2614`)은 변이 HEAVY에서 찾은 MR-4 출력 등가를 FR-3 구조 단언으로 고쳤다.
- 구현 r1(pA): STG 판 `library.py`(`158b48a4`) 위 제품 `6cae12eb`와 시험 `61b2a815`(24행 25 node)다. 후보 LF·CRLF 25/25, BASE(`813f35b` + STG 제품 + 새 시험) 15 실패 / 10 통과, 변이 HEAVY `hdfr4`는 대조 20 passed와 14/14 KILLED다(그때의 MR-13은 r2에서 정의를 고쳤다). p9 가벼운 재확인 R1(`c77d46b4`, ACCEPTABLE S3 0)은 부록 r2·r3을 받았고, 25 passed와 MR-4 × FR-3 실패, MR-5 × FR-4b 실패를 재현했다. 판정 r5(`c9383206`)는 구현을 받고, `library.py`를 G-P08b 공개 후보 `c8b9833` 위로 재정렬하게 했다.
- 재정렬(p9 기계 병합, `build/def-finalize-receipt/seq/`): `git merge-file`로 base STG `158b48a4`, ours G-P08b `b1bb00cc`, theirs pA `6cae12eb`를 병합해 충돌 0, 결과 `efaaa203`이다. 병합본으로 FINALIZE 25/25(LF·CRLF), 4모듈 177 passed, 관련 6모듈 1,076 passed, 정적 검사 통과였다. pB 재정렬 확인(`e305e63f`, ACCEPTABLE S3 0)은 독립 `git merge-file`로 같은 bytes를 얻었다. 세 변경(STG 16줄, G-P08b 294줄, FINALIZE 41줄)이 줄 내용까지 보존되고, 바뀐 메서드의 교집합은 0이다. 재현은 112 passed, 전체 mypy 103 source files다.
- 제품 diff 검토 R1(root가 띄운 하위 검토자, pA 제품 diff와 병합본 대상): ACCEPTABLE S3 3이다. 제품은 봉인과 맞고(상수 1, 문턱 문 1, 새 wrapper 1, 호출 1), fail-closed 분류는 약해지지 않았으며, 새 호출의 잠금 맥락은 기존 두 지점과 같다. 독립 재병합이 `efaaa203`과 같았고, 병합본 25 passed를 재현했다. DFR-R1-01은 stall 세 가지가 `StateConflict`의 하위 클래스라 새 wrapper가 이들을 DEFERRED로 바꿔, '전파한다'고 적은 봉인 표와 어긋난다는 것(지금 경로에서는 닿지 않음)과 docstring 세 문장이다. DFR-R1-02는 실행된 MR-13이 실제로 MR-11과 같았다는 증거 결함과 FR-16·17의 전제 단언 부재다. DFR-R1-03은 FR-13 기제(무효화가 아니라 만료)다. 기록으로, D-6 때문에 기존 갱신 지점(R1의 `:5124`)의 binding이 남은 수명 15 s 미만일 때마다 생기고, 그 뒤 epoch가 바뀌면 확정이 `ValidationError`로 거부된다(fail-closed 방향).
- 판정 r6(`e9c25f4c`): (a)안으로 세 stall을 `except StateConflict` 앞에서 다시 던지고 docstring 세 문장을 고친다. MR-13 판별을 호출 stack 탐색으로 고쳐 다시 돌리고, FR-16·17에 전제 단언(0.5 < left < 1.5)을 둔다. FR-13 기제를 만료로 고친다. 사례 문서 절을 쓴다. 판정은 r2 작성을 p9, 재확인을 pB로 적었지만, root 배정 r212로 pB가 p9 대신 r2를 썼고 p9가 재확인했다(r214).
- r2(rcy-claude-pb): 부록 r4(`2ed309d5`)를 제품·시험·문서 변경 전에 고정했다(2026-12-24T06:32:14Z). 제품은 병합본 대비 +9/−4줄이다. 새 코드는 첫 except 갈래와 `raise` 두 줄이고 나머지는 docstring이며, `r2/seq-to-r2-product.diff`(`6fb9eecd`)와 같다. 이 생성기는 docstring을 뺀 AST가 그 갈래 하나만 다르다는 것도 확인했다. 시험은 머리말 행 수, FR-13 주석, FR-16·17 전제 단언, 새 FR-18b(3 node)를 바꾸거나 더해 25행 28 node가 됐다(+49/−2줄, `seq-to-r2-test.diff`). 사례 문서에는 §20을 덧붙였다. 실행(`git archive c8b9833` + r2 파일): 후보 LF·CRLF 28/28, BASE 18 실패 / 10 통과(부록 예상과 같음)다. r1 제품 위의 r2 시험은 FR-18b 3 node만 실패한다. 정정 MR-13 × FR-14·15b·16·17은 FR-16·17만 실패하고, 옛 MR-13 정의와 MR-11은 같은 넷이 모두 실패하며, MR-15 × FR-18b는 3 실패다. 관련 3모듈(`test_unfinished_recovery` 63, STG 29, G-P08b 58)은 150 passed, ruff check·format(2파일)·mypy(103)는 통과다.
- r2 재확인(rcy-claude-p9): ACCEPTABLE S3 0, 기록 4다. DFR-R1-01~03이 닫혔음을 AST·변이·판독으로 확인했다. 재현은 후보 28/28(LF·CRLF), 정정 MR-13 2 실패(FR-16·17) / 2 통과, MR-15 3 실패, 자기 변이 X-HD(`_HealthDeferred`만 빼기) 1 실패(FR-18b-health)다. 전제 probe에서 지점 진입 때 남은 수명은 0.99957 / 0.99996 / 0.99997 s였다. 느린 runner 모양(진입 때 이미 만료)에서 MR-11은 전제가 있으면 그 단언에서 죽고, 없으면 거짓으로 산다. `candidate.diff` 왕복은 3/3이고, 기존 변이 14의 span이 r2 bytes에서 1회씩 맞는다. mypy는 다시 돌리지 않았다. §20이 앞부분 bytes를 그대로 두고 덧붙이기만 했고, D-3 문장이 한 번 있음도 확인했다.
- 판정 r7(`c607b6e8`): r2를 받고 DFR-R1-01~03을 닫았다. R-1(wrapper docstring 표현)은 다음에 이 함수를 고칠 때 다듬는다(차단 아님). R-2(느린 runner에서 거짓 통과 대신 빨간 실패)는 받았다. R-3: 기존 변이 14를 r2 bytes에서 모두 다시 돌리지는 않았고(HEAVY), span 확인과 판독을 받으며, 행은 정확 commit CI가 돌린다. R-4: G04-F3-HOLD 종결 뒤에 공개하고, 사례 문서는 종결 bytes에 §20을 순수 덧붙임으로 잇는다. R-4는 `library.py` 기준을 G-P08b `b1bb00cc`로 적고 G-P08b r4가 이 파일을 바꾸지 않는다고 했지만, 그 뒤 G-P08b r4가 이 파일을 바꿨다. 그래서 아래 seq-r4로 다시 정렬했다(판정 r8).
- 재정렬 seq-r4(rcy-claude-p8, root r219): G-P08b r4가 `library.py`를 바꿨다(hunk 3개, +13/−0줄, 바뀐 정의 `_health_authority`, `_health_bound`, `_writer_intent`). 그래서 부모 판은 `85ba5ef2`다. p8이 base `b1bb00cc`, ours G-P08b r4 `85ba5ef2`, theirs FINALIZE r2 `c051a60d`를 `git merge-file`로 병합했다. 충돌 0, 결과 `c93781a3`이고, 대칭·재생 일치·겹침 0이다. 시험과 사례 문서는 r2 bytes 그대로다. 병합본 실행(`c8b9833` + G-P08b r4 다섯 파일 + 이 단위 파일)은 LF·CRLF 모두 `test_finalize_receipt` 28, `test_health_deferral_resolution` 64, `test_append_fencing` 183 passed이고, ruff check·format(276파일)·mypy(103)는 통과다. root 하위 비작성자 확인(`9e2cca36`, root 저장 사본, ACCEPTABLE S3 1)은 독립 `git merge-file`로 같은 bytes를 얻었고, 양쪽 변경이 bytes 그대로 남음을 확인했다. r4 때문에 FINALIZE wrapper에 `_HealthDeferred`가 새로 닿는 경로는 없고, 두 변경은 서로의 fail-closed 분류를 바꾸지 않는다고 판단했다. 같은 세 모듈을 LF·CRLF로 다시 돌려 같은 수를 얻었다(ruff 통과, mypy는 다시 돌리지 않음). SQ4C-01(S3)은 p8 보고의 r4 위치 표기 둘이 틀렸다는 것이고, bytes와 병합에는 영향이 없다.
- 판정 r8(`2dba6180`): seq-r4를 받고, 공개 `library.py`를 병합본 `c93781a3`로 정했다. SQ4C-01의 위치 수치는 이 문서에 옮기지 않는다(p8 보고는 내부 기록이라 고치지 않는다). 이 생성기도 병합을 다시 했다. 부모 `library.py`, `b1bb00cc`, r2로 `git merge-file`을 돌리면 양쪽 순서 모두 rc 0이고 병합본과 bytes가 같다. 부모 대비 병합본의 바뀐 줄은 `b1bb00cc` 대비 r2의 바뀐 줄과 같고, r2 대비 병합본의 바뀐 줄은 `b1bb00cc` 대비 G-P08b r4의 바뀐 줄과 같다. 정의 단위로도 r4가 바꾼 정의와 FINALIZE가 바꾼 정의(`_recover_session`, `_refresh_finalization_history`, `_renewed_capture_health`)는 겹치지 않고, 병합본의 각 정의는 바꾼 쪽의 것과 같다.
- 검토자와 작성자: 실린 두 검토자는 각자 본 변경의 작성자가 아니다. root 하위 검토자는 pA 제품과 p9 병합본을, p9는 pB의 r2를 봤다. p9의 기계 병합은 pB와 root 하위 검토자가 따로 다시 병합해 확인했다. pB는 병합 확인 뒤 r2 작성자가 됐다. seq-r4 병합은 p8이 했고, root 하위 확인자가 따로 다시 병합해 확인했다(싣지 않음). 모두 Claude이므로 D06 예외다.
- 부모 대조: 부모의 `library.py`는 G-P08b r4 bytes `85ba5ef2…`(blob `c9fcc6ec63`)이고, 부모에서 이 파일을 마지막으로 바꾼 commit은 `28fd955`(fix: keep a health bound's own deferral resolvable)다. 공개 `library.py`는 seq-r4 병합본 `c93781a3…`다. 부모 대비 차이는 FINALIZE r2의 +41/−5줄, hunk 5개뿐이다(pA의 41줄 변경 +36/−5에 r2의 +9/−4를 더한 것). 새 시험과 이 검토 문서는 부모에 없다. r2 실행은 `c8b9833` tree(`library.py` `b1bb00cc`) 위였고, 병합본 실행은 `c8b9833` + G-P08b r4 다섯 파일 tree 위였다. 그 병합본 실행 tree와 부모를 비교하면 제품 tree(`src/`)는 `src/recoryn/app/ai.py`, `src/recoryn/ui/a11y.py`, `src/recoryn/ui/content.py`가 다르다(새 모듈이 직접 import하는 `recoryn.storage`·`recoryn.domain`·`recoryn.app.recording`·`recoryn.cli`는 같다). 부모에서 bytes가 다른 시험 경로는 `tests/conftest.py`(TEST-QT-LIFETIME-01 `5a18f797`이 새로 더한 루트 conftest), `tests/integration/test_append_durability_crash.py`, `tests/integration/test_deletion_history_authority.py`, `tests/integration/test_live_scope_follow.py`, `tests/integration/test_management_commit_isolation.py`, `tests/integration/test_stg_torn_01_recovery.py`(r2 관련 실행은 `c8b9833` 판으로 돌았다), `tests/integration/test_unfinished_recovery.py`(r2 관련 실행은 `c8b9833` 판으로 돌았다), `tests/ui/test_desktop_ui.py`, `tests/ui/test_gsp03a_transcript_export_ui.py`, `tests/ui/test_gsp09a_fu_announce_ui.py`, `tests/ui/test_live_scope_ui.py`, `tests/ui/test_qt_lifetime_guard_ui.py`다. 이 정확 tree에서는 세 모듈만 한 번(LF) 돌았고(다음 '정확 tree 실행' 항목), 나머지 시험의 정확 tree 실행은 이 commit의 CI가 처음이다. `28fd955` 뒤 부모까지의 commit 4개는 다음과 같다(오래된 것부터). 모두 `library.py`, 새 시험, 이 검토 문서를 바꾸지 않는다.
  - `4bac3b4` test: take the stage-13 crash image on a deferred health write
  - `600d831` test: pin the D08 fence-first order with an event
  - `5a18f79` test: collect Qt test leftovers on the GUI thread after each test
  - `5f90435` fix: let the live view follow a settings change during recording
- 정확 tree 실행(root 요청, 공개 생성기 작성 하위 에이전트): tree는 부모 `5f90435`(tree `f80fabbb76`)의 `git -c core.autocrlf=false archive`를 풀고, 공개 세 파일(병합본 `library.py` `c93781a3`, 새 시험 `95c4ef8e`, 이은 사례 문서 `b4bcad24`)을 sha 확인 뒤 얹은 것이다. pytest 한 process, LF, `-B`, `-W error::ResourceWarning`이고, 시작 때 여유 RAM·commit이 각각 6 GB 이상이었다(11.75 GB·6.91 GB). 결과는 `test_finalize_receipt.py` 28 passed, `test_health_deferral_resolution.py` 64 passed, `test_append_fencing.py` 183 passed(합 275, 실패·오류·건너뜀 0, 113.9 s)다. `recoryn`과 `recoryn.storage.library`가 tree 안에서 왔고 library bytes가 병합본과 같으며, 실행 중 읽은 `recoryn`·시험 모듈이 모두 tree 안에서 왔음을 process 안에서 단언했다. 실행 뒤 tree는 지웠다. 부모의 루트 `tests/conftest.py`(TEST-QT-LIFETIME-01 `5a18f797`)가 이 실행에 들었다. 실행기 `run_exact_tree.py` `680b4ad2ef8ce950`, driver `exact_driver.py` `74d09bcf696c66ac`, 요약 `exact-run/summary.json` `93d06fa4bbaf3289`다(모두 `build/def-finalize-receipt/publish/`). 이 실행은 검토가 아니라 공개 전 확인이다.
- 사례 문서 잇기: 작성자 r2 문서(`225bfd4d…`)는 `c8b9833` 문서 bytes(`9d6117b4…`) 뒤에 §20(88줄)을 붙인 것이다. 부모 문서(`019e9a15…`)는 G04-F3-HOLD 종결 산출 bytes와 같고, 부모에서 이 문서를 마지막으로 바꾼 commit은 `bb1192a`(docs: record the G04-F3-HOLD closure)다. 그 앞부분 문서(`9d6117b4…`)와 부모 문서의 차이는 마지막 절 §19 안의 줄뿐이다(+5/−5줄, 절 머리와 새 절 없음). 사례 문서는 덧붙이기만 하므로(판정 r7 R-4), 이 commit의 문서는 부모 문서 bytes 전체 뒤에 r2의 §20 bytes를 그대로 붙인 것이다. 부모 대비 차이는 끝에 붙인 88줄뿐이고 지운 줄은 없다. §20 bytes는 r2 작성자가 쓰고 p9가 본 그대로이고 바뀌지 않았다. 이렇게 이은 문서 전체는 어느 검토자도 보지 않았다. 제품·시험 코드에서 이 문서 이름은 다른 시험 모듈 docstring 2곳에만 나오고, 새 시험과 `library.py`에는 없다.
- 실행 범위: 위 실행은 모두 같은 PC에서 한 번씩 돌렸고, CRLF는 새 모듈(seq-r4에서는 세 모듈)만 돌렸다. 공개 bytes(병합본 `c93781a3`) 위에서는 `test_finalize_receipt` 28, `test_health_deferral_resolution` 64, `test_append_fencing` 183만 LF·CRLF로 돌았다(p8과 root 확인 각각). 같은 세 모듈은 부모 정확 tree 위에서도 LF로 한 번 돌았다(위 정확 tree 실행). r2의 관련 3모듈 150 passed와 p9 병합본의 4모듈 177·관련 6모듈 1,076 passed는 G-P08b r4 전의 `library.py`에서 돈 것이다. 변이 14 전체는 pA r1 bytes(STG 위)의 `hdfr4`에서만 돌았고, r2 bytes에서는 MR-11·MR-13(두 정의)·MR-15만 돌았으며(나머지 12는 span 확인만), 병합본에서는 변이를 돌리지 않았다. 로컬 전체 suite·coverage는 돌리지 않았다(L35).
- 미검증: 실장비, 느린 디스크, 실제 CLI 장시간 실행, Python 3.11 runner, 병합본 위의 관련 회귀 모듈. 상세 사건이 이 PC 기준 약 5만 이상이거나 삭제 이력이 수만이면 갱신 지점 뒤 창이 15 s보다 길어 그 안에서 만료될 수 있다(측정 외삽). FR-4는 '검증 도중 생긴 새 삭제 의도를 갱신된 수신증이 본다'를 실제 journal로 고정하지 못했다(FR-4b는 주입한 판정만 본다). MR-4는 출력 등가라 구조 관측으로만 고정된다. stall 세 가지는 지금 관리 경로에서 닿지 않고(판독), FR-18b가 helper 경계에서 고정한다.

- 제품 diff 검토 R1(root 하위 검토자, pA 제품과 p9 병합본 대상, ACCEPTABLE S3 3, root 저장 사본): `build/def-finalize-receipt/review-root-r1/report.md` SHA256 `7d200601912527d4d9c548d588a8687c483c5ea535b9dc570c722cce42413274`.
- r2 재확인(rcy-claude-p9, pB r2 대상, ACCEPTABLE S3 0·기록 4, 검토자가 쓴 파일): `build/def-finalize-receipt/review-p9-r2/report.md` SHA256 `3c1c8bc42b37ff94e9e294c466a578184ea30bab2f634d2f19ce6d3c86fa877a`.
- 작성자 증거, 싣지 않은 검토, 판정: `build/def-finalize-receipt-contract/r2/contract.md` `9b7f5976ffb0ceff3547e361db055131dccf74bcc994cb50add886f009c487df`, `build/def-finalize-receipt-contract/r2/cases-plan.md` `559f6f0e8b3cb7035738d226160ff2c4294b6f35b942f6e1b8e8b1a851736710`, `build/def-finalize-receipt-contract/r2/report.md` `7682ee6bf36f69068eae644f003f30532c1232c70c262580b7cb249b796c1bf8`, `build/def-finalize-receipt-contract/review-p8-r1/report.md` `7e3c8dcee93c3e046b5b96b02aa154f2070a003b4ac67cb5d5cbdda29bee720a`, `build/def-finalize-receipt-contract/review-p9-r2/report.md` `4e02c39f07c2756c301ef89d795543991085994eb25c86e4afffb923f686251a`, `build/def-finalize-receipt/case-space.md` `dcb44218007c60126a6d2f9ebe6eb2f40ea44ea09fb3b18a2df824e77412ed09`, `build/def-finalize-receipt/seal.txt` `582fe49200e3e7c64dc8051a85c248dcacad06843a8048f13ac6f8a60131c92c`, `build/def-finalize-receipt/review-p9-seal/report.md` `148d4d696be7e3076af483f3b458e9627494df3e7f2daba103e210efb44a475f`, `build/def-finalize-receipt/case-space-addendum-r1.md` `39fcb743816f130849b80efd0f7df1dfb0c7487e76112a618117d3bd627b4b73`, `build/def-finalize-receipt/case-space-addendum-r2.md` `722a667e8dbba1e3b23e40c0f669b74fbb1fceb0cc1655b6392391bee9c5ce9e`, `build/def-finalize-receipt/case-space-addendum-r3.md` `155a261413b252a062f0cee93624d84570e3741d5cca1589a2aa42efce8f5020`, `build/def-finalize-receipt/report.md` `565ca6d3f2e4c10146a2c323129d68efcd8424a4e4b6374d6feb2f94851bc75b`, `build/def-finalize-receipt/mutants-hdfr4.json` `4cda6b44d98f52aa0b3bc01adf46229921e92afd8517eae249de5ebb6c592df3`, `build/def-finalize-receipt/review-p9-r1/report.md` `c77d46b4a5322bb8655e6e5512d5643f939f8de00720f974b63b1f7697b888a7`, `build/def-finalize-receipt/seq/report.md` `08289bf940d8caf81d05565928cf4d3550853abb8fecdb8319cb5d330dee279b`, `build/def-finalize-receipt/seq/merge-proof.json` `b4ad5d4a05fd395c939fae1ca8fa2ba5e2a59f3a9cad6b46122e432915b85bcc`, `build/def-finalize-receipt/seq/spec-exact2-def-finalize-receipt.json` `70f0556d0549b00bffa9acebeead86467dac3b0542c592756156704e89f31a25`, `build/def-finalize-receipt/review-pb-seq/report.md` `e305e63f70a9b69e4f9f0843ffbf299a3fd3f60315d18319b5182ea043538d77`, `build/def-finalize-receipt/r2/case-space-addendum-r4.md` `2ed309d55981a86a28ed8ae8fdecb74c81606775a82e135ab1b5b8b95a758311`, `build/def-finalize-receipt/r2/addendum-r4.txt` `e90e212497ec2b1eb6c30800dbf976959d60d223469548373e7cdd885bc8ea61`, `build/def-finalize-receipt/r2/report.md` `a18738a3cc0c277f956cf59d947a151b6241e458d28f574d3d4bb3ac3db8ca10`, `build/def-finalize-receipt/r2/seq-to-r2-product.diff` `6fb9eecd9f5188b240f9fc55e3735e0838990805c8a8cf38384faa36257dd6f4`, `build/def-finalize-receipt/r2/seq-to-r2-test.diff` `a7dcf6aca5b77ddbd6da2bf50860824ed3ac1b38ac44e21d414900208b69bb6a`, `build/def-finalize-receipt/r2/candidate.diff` `be0ecb822d7a5e0097bfc3482294e2f2f8c476a164fb768db3c0de1741d1af55`, `build/def-finalize-receipt/r2/spec-exact3-def-finalize-receipt.json` `24206a0c8a9dae7b062648c70ccb392986f33bc67ff8dc05765e3372871ad438`, `build/def-finalize-receipt/review-p9-r2/check.json` `0c566c94c8e7b3e309069ba625748a0c968e419838c34dc751ac2faf5f020c83`, `build/def-finalize-receipt/seq-r4/report.md` `c467a6745934eaf07e1c9bd7e8132cd3476e4f1085814332e8bc21d47c57aa30`, `build/def-finalize-receipt/seq-r4/merge-proof.json` `b48a26b0ef5134c1d5198ddbc944ccb81cc28b4d0c8a7618d85e998e99cd2b72`, `build/def-finalize-receipt/seq-r4/sha256.txt` `33c9adbb7193f9f9bdd9979da68b4e2dbf38cf222c58e60225b70ae4a92ba601`, `build/def-finalize-receipt/seq-r4/candidate.diff` `04ebf6885bcedbf8fe46c56273ef2baa546591011716e5940fe75427ca8297e3`, `build/def-finalize-receipt/seq-r4-check-root/report.md` `9e2cca36fe8570f5460965192e8d47b2186156a3ede8afcc9a66e2f38eca8fc2`, `build/def-finalize-receipt/seq-r4-check-root/merge-check.json` `f230d0e0153cce5b46f751d8a11a3491de66edf570c18fb9b50b9d6f1623f379`, `build/def-finalize-receipt-contract/decisions-r1.json` `f26717d2a8c25027c0e28b39b615c5efbdcd620488d0d505fcf74fb85e9f7b4b`, `build/def-finalize-receipt-contract/decisions-r2.json` `93b80cacc5ee222825b5c6f16c42db6787a82584dd1b21a5fd56b8dee54082b7`, `build/def-finalize-receipt-contract/decisions-r3.json` `426eb80256d6ceae2a5622a3ca0772a04c4c9bcafc5ae58c076545051900ed66`, `build/def-finalize-receipt-contract/decisions-r4.json` `bed20b9f14cf88f8f92547f0b0710ebefefb3a37b275b440671d626f03875c3e`, `build/def-finalize-receipt-contract/decisions-r5.json` `c9383206cc6308f601edadb29c96d5565a94322d080b99e12d6cfaa8d7c9d14c`, `build/def-finalize-receipt-contract/decisions-r6.json` `e9c25f4cd3dfd0437ddc2cd1e34f706630ed7d3f9b330cf28fd791e85c466a5a`, `build/def-finalize-receipt-contract/decisions-r7.json` `c607b6e8eab9cd4acca82f11ed00d054db71c8265eb8a8fb6f7dae7449b7abc8`, `build/def-finalize-receipt-contract/decisions-r8.json` `2dba61809b188f816a03750c364d6f0beeb41232c8609667d52843528f1a244a`, `build/def-finalize-receipt/publish/run_exact_tree.py` `680b4ad2ef8ce950776d3236bd0e1d7f4c3ca3d0d39b0004409ea2317dd0df66`, `build/def-finalize-receipt/publish/exact_driver.py` `74d09bcf696c66acc979884a1e87f5d9b6b8bad4964723ff3ba99f86ee7c6eb4`, `build/def-finalize-receipt/publish/exact-run/summary.json` `93d06fa4bbaf3289961db81fde6c9c50f37403917b458b4c8ffc797642486726`, `build/def-finalize-receipt/publish/exact-run/junit.xml` `4ecd4c51b29b18ff8af0c409792740cd823863c27e1a2d0483730401709504bf`.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/storage/library.py `c93781a37aae7d84da95f6ac9f1f193ca54e445234cf3fd0f0781bd0f18c0be1`
  - tests/integration/test_finalize_receipt.py `95c4ef8ee34050673970d7ca0dd1d6f580dd96c1acafc7b0ac31931e9b077e2e`
  - docs/testing/g04-unfinished-session-cases.md `b4bcad24b0d757421ab00244a5a3b65ded976d66df9707dfa8b37c9d4e0a5909`

## 제품 diff 검토 R1(root 하위 검토자, pA 제품과 p9 병합본 대상, ACCEPTABLE S3 3, root 저장 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 3

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·발견·권고는 반환 본문 그대로이고, §2 점검 결과의 세부 서술은 요지만 옮겼다. root 판정은 `build/def-finalize-receipt-contract/decisions-r6.json`이다.

# DEF-FINALIZE-RECEIPT 제품 diff 비작성자 검토(root 하위 검토자 r1)

- 작성자: rcy-claude-pa. 이 검토는 그 결과를 따로 읽은 것이고, 최종 승인이 아니다.
- **결론:** 제품 변경은 봉인과 맞다. 상수 1개, 문턱 문 1곳, 새 wrapper 1개, 호출 1곳이다. fail-closed 분류는 약해지지 않았고, 잠금 맥락은 기존 두 지점과 같으며, 녹음 경로와 네트워크는 바뀌지 않았고, 병합본은 FINALIZE의 바뀐 줄을 그대로 갖는다. 열린 것은 S3 3건이다.

## 0. 입력(bytes 확인)

| 항목 | sha256 앞 16 | 확인 |
|---|---|---|
| 작성자 보고 `build/def-finalize-receipt/report.md` | `565ca6d3f2e4c101` | 지정값과 같음 |
| 봉인 `case-space.md` | `dcb44218007c6012` | `seal.txt`의 14개 항목이 모두 OK |
| 부록 r1 / r2 / r3 | `39fcb743` / `722a667e` / `155a2614` | 작성자 보고와 같음 |
| FINALIZE 후보 `candidate/.../library.py` | `6cae12eb7383acc8` | 지정값과 같음 |
| STG 후보 `build/stg-torn-01/candidate/.../library.py` | `158b48a4c7233748` | `ebed3fb`의 `library.py`와 같음 |
| 시험 `test_finalize_receipt.py`(후보, seq 모두) | `61b2a8155541fe00` | 두 사본이 같음 |
| 병합본 `seq/candidate/.../library.py` | `efaaa20364caa379` | `seq/merge/merged.py`와 같음 |
| G-P08b `c8b9833:src/recoryn/storage/library.py` | `b1bb00cc3d63f33b` | `seq/merge/ours.py`와 같음 |

## 1. FINALIZE 제품 diff(STG 후보 → FINALIZE 후보)

- hunk 5개, 바뀐 줄 41줄: 상수 `MANAGEMENT_RENEW_MARGIN_NS = 15_000_000_000`과 근거 주석, 새 `_renewed_capture_health`, helper docstring, helper 문턱, `_recover_session`의 호출 한 줄. 그 밖의 바이트 차이는 없다.

## 2. 점검 결과(요지)

1. **문턱·M·분류·예외 사상:** 문턱은 `LIFETIME_NS - elapsed < M`(정확히 15 s에서는 갱신하지 않음, 옛 만료 조건의 상위 집합, 시계 역행 안전). M = 15 s 근거는 봉인 §1.1과 같다. capture scope·수신증 없음·`needs_fresh`·instance 불일치·시계 예외에서 None, `can_publish`는 `(instance, epoch)` 동일과 `not needs_fresh`를 요구한다. 갱신 실패는 오히려 수신증을 None으로 만들어 더 엄격하다. 예외 사상은 봉인 §1.4와 같다(어긋남 하나: DFR-R1-01). manifest 처리는 지금과 같다.
2. **잠금 순서와 SQL:** 새 호출 지점은 `_session_operation` 본문 안, section 밖, root 미보유로 기존 두 지점과 같은 맥락이다. helper는 root를 상태 표본 동안만 잡고 푼 뒤 verify를 부른다. G-P08b의 leaf 잠금은 이 지점에서 쥐지 않는다. diff에 SQL 문 0개. FR-9가 verify 시점의 root 미보유를 단언한다.
3. **녹음 경로와 네트워크:** 녹음 정지는 `capture_control`을 넘겨 helper가 첫 줄에서 None을 반환한다(FR-5, MR-3 KILLED). 네트워크 경로 0.
4. **binding과 commit guard:** 새 지점은 반환값을 버린다(계약 r2 §3.3). 기존 두 지점 코드 변경 없음. epoch는 `invalidate()`에서만 바뀌어 binding이 깨지지 않는다. FR-16b·MR-14 KILLED.
5. **시험 oracle과 D-6:** 기대값은 손으로 정한 독립 값이다. FR-16·17은 각각 한 지점을 고정한다(판독). 다만 MR-13 실행 증거에 결함이 있다(DFR-R1-02).
6. **병합본:** 독립 재병합(`git merge-file`, `diff3`)이 충돌 0으로 `efaaa203`과 같고, FINALIZE의 바뀐 41줄이 바이트까지 같다.

## 3. 발견

### DFR-R1-01 (S3): 봉인 §1.4 "그 밖" 줄과 코드·docstring의 어긋남

- 봉인은 `_PublicationStalled`·`_AdmissionStalled`를 "전파한다. manifest 처리는 하지 않는다"라고 적었다. 그런데 두 클래스와 `_HealthDeferred`는 `StateConflict`의 하위 클래스라, `_renewed_capture_health`의 `except StateConflict`가 이들을 잡아 `HEALTH_RECOVERY_PENDING` DEFERRED로 바꾸고 manifest 단계로 간다. `_recover_session` 본문과 `_session_operation`은 S3-b로 stall을 따로 다시 던지는데 새 wrapper만 그렇지 않다.
- 지금은 도달하지 않는다(판독): 세 stall은 `_SQLBound` 안에서만 나고, helper는 capture scope에서 None을 반환하며, 관리 경로 호출은 bound 밖이다.
- docstring: "The except order matters …"는 `except ValueError` 갈래가 없어 맞지 않고, "anything else propagates"는 stall에 맞지 않으며, helper의 "a window after it never starts with a receipt shorter than the window"는 창이 M보다 짧을 때만 성립한다.
- 권고: (a) `except (_PublicationStalled, _AdmissionStalled, _HealthDeferred): raise`를 `except StateConflict` 앞에 둔다(봉인 표와 S3-b에 맞춤), 또는 (b) 부록에서 봉인 표를 코드에 맞게 고치고 도달하지 않는 근거를 적는다. 어느 쪽이든 docstring을 고친다.

### DFR-R1-02 (S3): D-6 변이 증거의 충실도(MR-13, FR-16·17 전제)

- `mutants/MR-13.json`은 `sys._getframe(1).f_code.co_name == "_renewed_capture_health"`로 지점을 가리는데, 모든 `lab` 행에서 Probe가 helper를 감싸 frame(1)이 늘 `helper`다. 그래서 실행된 MR-13은 MR-11과 같다. D-6 고정 자체는 행 구조로 성립하지만 증거 서술이 실제보다 과하다.
- FR-16·17은 FR-14와 달리 그 지점 진입 때의 남은 수명을 단언하지 않는다. 느린 runner에서 `set_left(1.0)` 뒤 1 s를 넘기면 BASE·MR-11·MR-13도 갱신해 거짓으로 살아남을 수 있다(후보 PASS에는 영향 없음).
- 권고: MR-13 판별을 호출 stack 탐색으로 고치고 FR-14·15b·16·17에 다시 돌려 {16, 17} KILLED·{14, 15b} PASS를 보이거나, 부록에 "MR-11과 등가"로 기록한다. FR-16·17에 `probe.sites`의 `left`로 전제 단언(예: 0.5 < left < 1.5)을 둔다.

### DFR-R1-03 (S3): FR-13 "다음 관리 호출은 admission 거부"의 기제

- FR-13은 `_verify_deletion_history_impl` 앞에서 raw `sqlite3.OperationalError`를 던진다. `verify_deletion_history`는 `_LaneError`와 `ValueError`만 잡으므로 authority는 무효화되지 않고, 다음 호출이 거부되는 이유는 +35 s 만료다. 단언은 참이고 제품 사상도 맞지만 봉인이 말한 기제를 고정하지 않는다.
- 권고: 시험 주석이나 부록에서 기제를 "만료"로 정정하거나, 알려진 `_LaneError`로 무효화를 보이는 확인을 따로 둔다.

## 4. 기록(심각도 없음)

- D-6의 부수 효과(계약 범위 안): `:5124`의 binding이 이제 남은 수명이 15 s보다 짧을 때마다 생겨, 그 뒤 epoch가 바뀌면 확정이 `ValidationError`로 거부된다(fail-closed 방향, 앱은 5 s 감사로 해당 없음).
- 남은 일: 계약 §7의 세 번째 파일 `docs/testing/g04-unfinished-session-cases.md`의 절(D-3 종료 코드 문장)이 아직 없다.

## 5. 가벼운 재현

- 자원: RAM 8.2 GB, 커밋 여유 4.4 GB. `c8b9833` archive에 seq 병합본 `library.py`(`efaaa203`)와 시험을 덮고, 한 프로세스(`-I -B -X utf8`), import 출처와 `library.py` sha256 단언, `-W error::ResourceWarning`: **25 passed in 6.79 s**. scratch는 지웠다.

## 6. 운영

- 저장소 수정·Git 쓰기·herdr·네트워크·자동 메모리·Workflow 0. `git status --short`는 시작 때와 같다.

## r2 재확인(rcy-claude-p9, pB r2 대상, ACCEPTABLE S3 0·기록 4, 검토자가 쓴 파일) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0(기록 4) — DEF-FINALIZE-RECEIPT r2 비작성자 재확인(rcy-claude-p9, root 배정 r214). 작성은 rcy-claude-pb이고, 이 재확인은 최종 승인이 아니다.
- **DFR-R1-01:** 새 wrapper의 첫 갈래가 stall 세 클래스를 다시 던진다. 나머지 갈래와 `else`는 r1과 AST가 같다. FR-18b가 이 갈래를 고정한다.
  - MR-15를 다시 돌렸더니 3 node가 KILLED였다.
  - 내 변이 X-HD(`_HealthDeferred`만 뺌)는 FR-18b-health만 죽였다.
- **DFR-R1-02:**
  - 정정된 MR-13을 다시 돌렸더니 {16, 17} KILLED, {14, 15b} PASS였다.
  - FR-16·17 전제 단언은 진입 때 남은 수명 ≈ 1.0 s에서 통과한다.
  - 느린 runner 모양(진입 때 이미 만료)에서는 전제 없이 MR-11이 거짓으로 살아남고, 전제가 있으면 그 단언에서 죽는다.
- **DFR-R1-03:** FR-13은 seq와 AST가 같다(주석만 바뀜). 기제 "만료"는 코드 판독과 맞다.
- **사례 문서 §20:** `c8b9833` 판 bytes 위에 덧붙이기만 했다. D-3 문장이 정확히 한 번 있고, 근거 문구(R35, 1.67 s)와 예외 표가 원본·코드와 맞다.
- **같은 PC 재현:** 후보 28/28(LF·CRLF). 왕복 diff 3/3이 같고, 기존 변이 14의 span은 r2 bytes에서 모두 1회씩 맞는다.

# DEF-FINALIZE-RECEIPT r2 비작성자 재확인(p9)

## 0. 입력(bytes 확인, `check.json` `0c566c94…`)

| 항목 | sha256 앞 16 | 확인 |
| --- | --- | --- |
| 대상 보고 `r2/report.md` | `a18738a3cc0c277f` | 배정값과 같음 |
| 근거 검토 `review-root-r1/report.md` | `7d200601912527d4` | 배정값과 같음 |
| 판정 `build/def-finalize-receipt-contract/decisions-r6.json` | `e9c25f4cd3dfd043` | 보고 인용과 같음 |
| 봉인 `case-space.md` | `dcb44218007c6012` | 보고 인용과 같음 |
| 부록 r4 / 고정 기록 | `2ed309d5…` / `e90e2124…` | 고정 기록이 부록 hash를 담는다 |
| r2 `library.py` / 시험 / 사례 문서 | `c051a60d…` / `95c4ef8e…` / `225bfd4d…` | spec `24206a0c…`의 LF hash 3개와 같고, CR 0 |
| seq `library.py` / 시험(비교 기준) | `efaaa203…` / `61b2a815…` | 내 재정렬 산출과 같음 |
| `candidate.diff` | `be0ecb82…` | 새 `c8b9833` archive에 적용하면 3/3 hash가 같다 |

- **고정 순서:**
  - 고정 기록에는 06:32:14Z가 적혀 있다.
  - 파일 시각은 부록(15:32:14 KST) → `library.py`(15:32:47) → 시험(15:33:34) → 문서(15:42:32) 순이다.
  - 시각 자체는 약한 근거지만, 부록이 코드보다 먼저라는 기록과 맞다.

## 1. 판정 r6 대조

### 1.1 DFR-R1-01: stall 재던짐과 docstring

- **코드(AST, `check.json`):**

  | 확인 | 결과 |
  | --- | --- |
  | wrapper의 handler 순서 | `(_PublicationStalled, _AdmissionStalled, _HealthDeferred)` → `ValidationError` → `StateConflict` → `(OSError, sqlite3.Error)` |
  | 첫 갈래의 본문 | `raise` 하나 |
  | 나머지 handler 셋과 `else` | seq와 AST가 같다 |
  | `_refresh_finalization_history` | docstring을 빼면 seq와 AST가 같다 |
  | 제품의 새 코드 줄 | 둘뿐이다(`except …` 줄과 `raise` 줄) |
  | 바뀐 정의 | `Library._renewed_capture_health`와 `Library._refresh_finalization_history` 둘뿐이다 |

- **자리:**
  - 세 클래스의 base는 `StateConflict`이고, `ValidationError`·`StateConflict`의 base는 `ValueError`다(`recoryn.domain`, `c8b9833`과 작업 tree가 같음).
  - 그래서 첫 갈래로 두어도 "`except StateConflict` 앞"과 사상이 같다. 판정 (a)와 맞다.
- **FR-18b의 seam 판독:**
  - recover의 bundle (1, 3)은 그 recover의 마지막 bundle이다(`unfinished(…, chunks=3)`). 그 뒤 첫 helper 호출이 recover 지점이다.
  - BASE 로그가 이를 뒷받침한다. BASE의 FR-18b 3 node는 `write_manifests` 1 == 0에서 실패한다. recover 지점이 없으니 stall이 recover의 manifest 단계 뒤(`finalize_unfinished` 지점)에서야 났다는 뜻이다.
  - r1 제품에서는 `DID NOT RAISE`다. `StateConflict` 갈래가 DEFERRED로 바꾼다.
  - 같은 class가 `_session_operation`을 지나는 것도 맞다.
    - 두 registration stall은 그곳의 S3-b 갈래로 다시 던져진다.
    - `_HealthDeferred`는 `except StateConflict` 갈래를 지난다. 그 갈래는 삭제 의도가 없으면 그대로 다시 던진다. FR-18b에는 삭제 의도가 없다.
- **변이(내 재현):**

  | 변이 | 결과 |
  | --- | --- |
  | MR-15(첫 갈래 삭제) | 3 failed(`DID NOT RAISE` ×3) |
  | **X-HD**(내 변이: 기존 패턴처럼 두 registration stall만 다시 던짐) | 1 failed: FR-18b-health만. 세 param이 각자 자기 class를 고정한다 |

- **docstring 세 문장:**
  - wrapper의 두 문장은 "순서가 중요한 실제 이유(stall이 `StateConflict` 갈래보다 먼저)"와 "전파 목록"으로 고쳐졌다.
  - helper의 문장에는 "창이 M보다 짧을 때"가 들어갔다.
  - 판독으로는 셋 다 맞다.
    - helper 문장은 시계 연속성 실패 갈래에서도 성립한다. 그 갈래는 갱신하지 않고 None을 돌려주지만, 사용 시점의 수신증 검사(`deletion_history.py:280`의 `within`)가 같은 연속성 조건으로 그 수신증을 거부한다.
  - 남은 표현 하나는 기록 R-1이다.

### 1.2 DFR-R1-02: MR-13 stack 탐색과 FR-16·17 전제

- **MR-13 정의(`r2/mutants/MR-13.json` `bbfaef08…`):**
  - helper 안에서 `sys._getframe(1)`부터 `f_back`을 따라가며 `_renewed_capture_health` frame을 찾는다.
  - Probe의 `renewed` 감싸기는 진짜 `_renewed_capture_health`를 부르므로 그 frame이 stack에 있다. 기존 두 지점(`_finalize_session`, `finalize_unfinished`)은 그 frame 아래에서 불리지 않는다(판독).
  - 그래서 판별이 맞다.
  - 내 실행의 변이 `library.py` hash(`d07bda00…`)는 pB 실행 기록과 같다.
- **내 재현(`mut-MR-13`):**
  - FR-16·FR-17 KILLED. 사유는 `ValidationError` / `StateConflict: DELETION_HISTORY_UNAVAILABLE`이고, 전제 단언 줄에 닿기 전이다.
  - FR-14·FR-15b PASS. 판정 r6 기대와 같다.
- **전제 단언:**
  - FR-16·17의 시험 본문에 문 2개(`left = …`, `assert …`)가 끼워졌을 뿐이다(AST 대조). 다른 문은 그대로다.
- **전제의 여유(`probe-premise`, 출력만 더한 probe):**
  - 진입 때 남은 수명은 FR-14 0.99957 s, FR-16 0.99996 s, FR-17 0.99997 s였다.
  - `set_left(1.0)`과 지점 진입 사이 간격은 약 40 µs다. 하한까지 약 0.5 s가 남는다.
- **느린 runner 모양(DFR-R1-02가 말한 경우, 내 probe):**
  - FR-16·17의 `set_left(1.0)`을 `set_left(-0.5)`로 바꿨다. 즉 지점에 들어갈 때 이미 만료다.
  - 제품은 MR-11(만료 때만 갱신)이다.

  | 실행 | 결과 |
  | --- | --- |
  | `slow-MR11-nopremise`(전제 단언 2줄을 뺌 = r1 시험 모양) | **2 passed**. 거짓 생존이 재현된다 |
  | `slow-MR11-premise`(r2 시험) | **2 failed**, 둘 다 전제 단언(`0.5 < -0.50004`)에서 |

  - 그래서 전제 단언은 검토가 지적한 경우를 정확히 막는다.
  - 자리도 맞다. 호출이 실패하면 전제에 닿지 않지만, 그때는 이미 KILLED다. 호출이 거짓으로 성공할 때만 전제가 평가된다. pB §3의 설명과 같다.
- **옛 MR-13 = MR-11:** pB의 `mut-MR-13-r1def`와 `mut-MR-11`의 junit은 같은 4 node, 같은 실패 사유다. 증거 정정(부록 r4 R4-2)이 맞다.

### 1.3 DFR-R1-03: FR-13 기제

- FR-13 함수는 seq와 AST가 같다. 주석만 바뀌었고 단언은 그대로다.
- **판독:**
  - `arm`은 +35 s를 옮긴 뒤 무장한다.
  - 주입한 `sqlite3.OperationalError`는 `verify_deletion_history`가 잡는 `_LaneError`·`ValueError`가 아니다. 그래서 authority는 무효화되지 않는다.
  - 다음 `finalize_unfinished`는 만료 수신증으로 admission에서 거부된다(FR-01c와 같은 경로).
  - 주석 "refused at admission because the receipt expired"가 맞다.

### 1.4 사례 문서 §20(계약 r2 §7, D-3)

- **bytes:**
  - 앞부분은 `c8b9833` 판(`9d6117b4…`, `d11b5ae` 판과 같음) 그대로다.
  - 덧붙인 것은 `\n## 20. DEF-FINALIZE-RECEIPT …`부터 88줄이다.
- **D-3 문장:** "CLI `recover`·`finalize`의 종료 코드 2는 실제 거부(무효화, journal 실패, 삭제 의도, 건강 판독 실패)에만 남는다"가 §20.1에 정확히 한 번 있다. 계약 §3.4 문구와 같다.
- **대조:**
  - 근거 "결정 R35(R-29 S3 분류 A, DEF-FINALIZE-RECEIPT)"는 배정표 R35 행과 맞다.
  - "갱신 지점 뒤 창 최대 1.67 s"는 봉인 §1.1(w_max = 1.67 s)과 맞다.
  - 예외 표 순서 0~3은 코드 handler 순서와 같다.
  - 분모(25행 28 node)와 BASE(행 FAIL 14 / PASS 7 / 기록 4, node 18 / 10)는 부록 r4 R4-5와 맞다.
  - 결과표는 pB 실행 junit과 맞다.

## 2. 재현(이 PC, `tools/run.py` `7d5717fa…`)

- **실행 조건:**
  - `git archive c8b9833`(blob 확인) 위에 pB r2 후보 `library.py`·시험을 bytes 확인 뒤 얹었다.
  - 편집 JSON은 정확한 횟수로 적용했다.
  - import 출처 단언, `-W error::ResourceWarning`, 한 번에 하나, 실행마다 L34(RAM 11.9~12.0 GB, 커밋 7.2~7.5 GB)

| 실행(`runs/`) | 대상 | 결과 |
| --- | --- | --- |
| `cand-lf` / `cand-crlf` | 모듈 28 | **28 passed / 28 passed** |
| `mut-MR-13` | FR-14·15b·16·17 | 2 failed(FR-16·17), 2 passed(FR-14·15b) |
| `mut-MR-15` | FR-18b ×3 | 3 failed |
| `mut-X-HD`(`edits/X-HD.json`) | FR-18b ×3 | 1 failed(health), 2 passed |
| `probe-premise`(`edits/P-PRINT.json`, 출력만) | FR-14·16·17 | 3 passed. 남은 수명 0.99957 / 0.99996 / 0.99997 s |
| `slow-MR11-premise`(MR-11 + `S-EXPIRED`) | FR-16·17 | 2 failed(전제 단언) |
| `slow-MR11-nopremise`(+ `S-NOPREMISE`) | FR-16·17 | 2 passed(거짓 생존) |

- 변이·probe 실행은 다섯 번이다. L35의 "10회를 넘는 묶음"에 들지 않는다.

## 3. 정적 확인(`tools/check.py` `e4019017…` → `check.json`)

| 항목 | 결과 |
| --- | --- |
| 왕복 diff | `candidate.diff`가 새 archive에 rc 0으로 적용되고 3/3 hash가 같다 |
| 기존 변이 14(MR-1~14)의 span | r2 bytes에서 모두 1회씩 맞는다(seq bytes에서도 1회) |
| r2 변이(MR-11·13·15) | 1회씩 맞는다 |
| `R1-PRODUCT` | r2 bytes에 적용하면 seq `efaaa203…`와 같다(pB `r1prod-lf`의 근거) |
| ruff check·format --check(r2 후보 2파일) | 통과. `c8b9833`과 main의 `pyproject.toml`은 같다 |

- 왕복 diff는 처음에 3/3이 달랐다. 원인은 내 도구였다. 시스템 gitconfig가 `core.autocrlf=true`라서 `git apply`가 CRLF로 썼다. `-c core.autocrlf=false`로 고친 뒤 3/3이 같다.
- mypy는 다시 돌리지 않았다. 제품의 새 코드는 `except`와 `raise` 두 줄이다. pB 기록은 mypy 103파일 통과다.

## 4. 기록(심각도 없음)

- **R-1(docstring 표현):**
  - wrapper docstring의 "(like `_recover_session`'s own re-raise)"가 가리키는 기존 재던짐 3곳(`:2709`, `:4839`, `:4886`)은 두 registration stall만 다시 던진다. `_HealthDeferred`는 wrapper 밖에서 `_session_operation`의 `except StateConflict` 갈래를 지나고, 삭제 의도가 있으면 `DELETE_PENDING`으로 바뀐다.
  - 또 "propagate as an unexpected verifier failure"는 stall을 검증기 실패와 한데 묶는다. S3-b는 stall을 "닫힌 stall code"로 다룬다.
  - 동작은 판정대로이고 FR-18b·MR-15·X-HD가 고정한다. 다음에 이 함수를 고칠 때 표현을 다듬을지는 root가 정한다. 공개를 막지 않는다.
- **R-2(전제의 대가):**
  - 지점 진입 전 간격이 0.5 s를 넘는 runner라면 후보도 FR-16·17 전제에서 실패한다. 거짓 통과 대신 빨간 실패가 되는 것이다.
  - FR-14와 같은 설계이고, 이 PC의 간격은 약 40 µs다.
- **R-3(기존 변이 14 재실행):**
  - HEAVY라 돌리지 않았다(pB와 같음). span은 내가 따로 확인했다.
  - 판독상 새 갈래는 세 stall class만 잡는다. 그 행들은 stall을 던지지 않으므로 결과가 바뀌지 않는다.
- **R-4(공개 순서):** G04-F3-HOLD 종결 단위가 같은 문서의 §19를 고친다. 이 단위의 §20 덧붙임과의 순서는 root가 정한다(pB §4와 같음).
- **미검증:** 실장비, 느린 디스크, 실제 CLI 장시간 실행, 3.11 runner

## 5. 운영

- **쓰기:**
  - `build/def-finalize-receipt/review-p9-r2/` 안에만 썼다: 이 보고, `check.json`, `checkpoint.md`, `tools/`(check, make_edits, run), `edits/` 4, `runs/` 8
  - C: TEMP(`rcy-p9-dfr2rv-*`)도 썼다. 실행마다 지웠고 남은 것은 0이다.
  - pB의 `r2/`와 다른 산출은 읽기만 했다.
- **runner 수정 한 번:**
  - 첫 변이 묶음은 편집 적용 뒤 기록용 경로 계산(`relative_to`)에서 멈췄다. pytest 전이라 결과가 없다.
  - 그 줄을 `as_posix()`로 고친 뒤 같은 묶음을 다시 돌렸다. 남은 임시 tree 6개는 지웠다.
  - 후보 두 실행은 고치기 전 판으로 돌았다. 편집이 없어 그 줄에 닿지 않았다.
- 하위 에이전트 0, Git 쓰기 0, 자동 메모리 쓰기 0, L35 HEAVY 0
- `git status --short`는 시작 때와 같다(읽기 전용 문서 4개만 untracked).
