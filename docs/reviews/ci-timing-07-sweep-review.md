# CI-TIMING-07-SWEEP 시험의 기본 5초 `stop()` 38곳 시간 제한 검토

이 문서는 비작성자 검토 둘을 바이트 그대로 싣는다(두 원문 모두 LF). 둘 다 root가 띄운 하위 검토자의 반환 본문을 root가 저장한 사본이다. 하나는 검토 r1(`build/ci-timing-07-sweep/review-root-r1/report.md`)이고, 다른 하나는 같은 검토자가 CI-TIMING-07과 07B의 재정렬을 확인하고 사슬 맨 위 병합을 준비한 확인(`build/ci-timing-07-sweep/review-root-reseq/report.md`)이다. 하네스가 하위 검토자의 .md 쓰기를 막아 root가 반환 본문을 저장했고, 두 원문 각각의 셋째 줄 'root 저장 메모'가 이를 밝힌다. 그 머리는 고치지 않았다. 판정·지적·수치는 반환 본문 그대로이고, 일부 근거 서술은 요지만 옮겼다(범위는 각 메모가 적는다). 검토자가 직접 쓴 검토 원문 파일은 없다. 이 단위의 작성자는 rcy-claude-p8이고, 검토자는 작성자가 아니다(판정의 'root non-author'). 실린 bytes는 판정 r2와 r3가 입력으로 적은 sha(`8d59e88de59a9436`, `d974fc71b80bdc02`)와 같다. 원문이 가리키는 `build/…` 경로와 그 안의 상대 경로(`tools/…`, `runs/…`, `merge/…`)는 작업 기록이며 저장소에 없다. 모든 세션이 Claude라서 교차 모델 검토 대신 같은 모델의 비작성자 검토를 쓴다(D06). 어느 검토도 최종 승인이 아니다. 재정렬 확인은 다음 commit(CI-TIMING-07B-SWEEP)의 검토 문서에도 같은 bytes로 실린다.

계기: CI-TIMING-06-FIX 검토의 S3-1(`build/ci-timing-06-fix/review-root-r1/report.md` `da52a67c`)이 기본 5초 `RecordingService.stop()`이 시험에 약 30곳 남는다고 적었고, 06-FIX 판정 r1(`7e04be01`)이 이를 후속 CI-TIMING-07-SWEEP으로 열었다. GT-P02(`21a58bf`) 선례처럼 block 하나짜리 녹음도 느린 runner에서 5초 worker join을 넘길 수 있다. 그러면 `stop()`이 `WRITER_ACK_PENDING`을 낸다. 부모의 `RecordingService.stop`은 `timeout: float | None = 5.0`을 받아 `_drain(timeout)`에 넘긴다. 이 값은 `_join_workers`(부모 `recording.py` 1365~1373행)가 writer·health·sealer thread를 한 기한 안에서 차례로 join하는 데만 쓰인다. 기한 안에 끝나면 값은 결과를 바꾸지 않고, 넘기면 저장 소유를 지킨 채 `WRITER_ACK_PENDING`을 낸다. 이 단위는 시험만 바꾼다. 제품 bytes는 0이다.

고침: 작성자는 후보를 만들기 전에 경우의 수를 봉인했다(`case-space.md`, 2026-12-25T06:08:01Z). 범위는 `tests/integration`·`tests/e2e`의 기본 5초 `RecordingService.stop()` 38호출이다. 시험 코드 37곳과 `tests/integration/test_unfinished_recovery.py` 자식 스크립트 문자열(`_CHILD`) 안 1곳이다. 지연을 검사하는 행(O)은 0이다. 같은 모듈의 지연 검사는 이미 명시 timeout(0 / 0.01 / 0.05)을 쓰고, 그 행들은 바뀌지 않는다. 38곳 모두 `timeout=60`(시험의 관례)을 받는다. A1(호출 때 worker가 살아 있음)과 A0(이미 join됨)을 나누지만 편집 규칙은 같다. 이 생성기가 부모와 이 commit의 파일을 다시 비교했다. 11파일 모두 바뀐 줄은 `.stop(`에 `timeout=60` 하나를 더한 한 줄 바꿈뿐이다. 그 정수 60 키워드를 지우면(자식 스크립트는 문자열 안 코드를 parse해서) 모듈 AST가 부모와 같고, `assert` 수도 같다(모두 1181개). 파일별로는 `tests/e2e/test_ai_workflow.py` 1곳(288행, 단언 61); `tests/e2e/test_recording_control.py` 8곳(91·108·142·162·178·179·193·213행, 단언 46); `tests/integration/test_ai_independent.py` 1곳(70행, 단언 136); `tests/integration/test_app_service.py` 8곳(62·112·146·165·209·229·319·343행, 단언 79); `tests/integration/test_desktop_independent.py` 3곳(234·433·815행, 단언 113); `tests/integration/test_gsp09b_body_fields.py` 2곳(146·170행, 단언 125); `tests/integration/test_gsp09b_export.py` 1곳(123행, 단언 42); `tests/integration/test_live_scope_follow.py` 4곳(182·489·505·515행, 단언 60); `tests/integration/test_management_commit_isolation.py` 5곳(1346·1775·1778·1881·2021행, 단언 235); `tests/integration/test_selection_version_cas.py` 1곳(469행, 단언 111); `tests/integration/test_unfinished_recovery.py` 4곳(930·1247·1253·1503행, 단언 173)이다.

작성자 실행(`dd16430` 기준, 원래 보고 `61954979`): 수집 445 = 445였다. 후보는 LF(census 감싸기 켬)와 CRLF에서 445 passed였다. census는 봉인한 자리에서 145회를 보았고 모두 timeout 60이었다. 시험이 직접 부른 기본 5.0은 0이었다. stop 진행 중 `ChunkWriter.seal`을 7초 늦춘 probe에서 P2~P5 네 행은 기준이 `WRITER_ACK_PENDING`으로 실패하고 후보가 7.43~7.65 s에 통과했다. writer 종료를 7초 늦춘 probe의 X3도 같은 판별(기준 실패, 후보 7.38 s 통과)을 했다. P1·P6은 stop 앞에서 도우미의 `pause()`가 이미 join해 비판별이었다(A0). A0 대조 C1은 두 판 모두 통과했다. 정적 검사는 AST oracle 11/11·38곳, oracle 변이 6/6 거부, ruff 통과였다. 추록 A-3의 실행 분류(진입 때 `worker_alive`)가 손 분류 A1 31 / A0 7을 A1 25 / A0 13으로 바로잡았다. e2e 288행에 붙였던 'CI `WRITER_ACK_PENDING` 기록 행'이라는 근거도 틀렸다(CI 기록은 GT-P02가 이미 고친 `recording()` 44행). 편집은 바뀌지 않았다.

검토 r1(ACCEPTABLE, OPEN S3 7, `dd16430` 위): 분류, 완전성(빠진 기본 5초 `RecordingService.stop()` 0), AST oracle, 증거를 다시 보았다. recording_control·app_service·live_scope_follow를 다시 돌렸고(7 / 14 / 19 passed), 독립 probe(`register_chunk` 7초 지연)에서 app_service 62행은 기준 실패, 후보 14.48초 통과였다. 판정 r2가 재정렬에 넘긴 지적의 처리는 이렇다. S3-1(겹침 기록이 낡음, lane_map_audit을 흡수하지 않음): 06-FIX가 준 `recorder.stop(timeout=60.0)`은 부모 isolation 2237행에 있고, 이 commit은 그 줄을 건드리지 않는다(이 생성기가 확인). S3-2(R1이 health thread를 같은 기한에 넣었으니 최종 tree에서 다시 실행): 아래 재정렬처럼 R1이 든 B에서 다시 돌았다. 이 commit의 정확한 tree가 아닌 점은 아래 '실행 tree'에 적는다. S3-3(좌표 종류): 재정렬 보고와 `candidate-changed-lines.txt`는 새 파일 줄 번호 한 종류만 쓴다. 이 문서의 줄 번호도 따로 적지 않으면 이 commit 파일 기준이다. S3-4(07B 분모): 07B가 D1 12호출·10파일로 받았다. S3-5는 아래 '실효 대기', S3-6은 아래 '후속'에 적는다. S3-7(CRLF tree 기록): 재정렬의 `runs/crlf-tree-t07.txt`가 덮은 파일마다 LF sha, CRLF sha, CRLF를 LF로 되돌린 sha, CR 수를 적는다. 이 생성기가 11파일의 LF sha와 CR 수(= 줄 수)를 확인했다.

재정렬(보고 `cbae55c6`, 판정 r3 수락): 기준 B는 `0014f64`(GC-P03)에 DEF-DESKTOP-RETRY-SPIN r2 후보(`desktop.py`, `test_desktop_stop_retry.py`, g15 사례 문서)를 얹은 tree다. DEF-G15-R1(`39a50de`)이 들어 있어 `_join_workers`가 health thread까지 한 기한으로 join한다. 11파일 가운데 10파일은 `dd16430`과 B에서 bytes가 같아 07 후보 bytes를 그대로 쓴다. isolation만 B에서 바뀌어(06-FIX -r2와 R1) 3-way 병합(ours B, base `dd16430`, theirs 07 후보)을 했다. 충돌 0이고 양방향 결과가 같다(이 생성기가 다시 병합해 확인). 봉인 좌표 다섯이 옮겨졌다(isolation 1313·1738·1741·1836·1976행이 1346·1775·1778·1881·2021행). 재정렬 `candidate.diff`(`caf8b5b2`, 35 hunk)는 B blob에 엄격히 적용되어 재정렬 후보를 낸다(이 생성기가 확인). B 위에서 LF(census·alive 켬) 445 passed, CRLF 445 passed였고 rc는 모두 0, import 출처는 모두 그 tree의 `src`였다(`runs/batch.out` 11:23~11:35Z, 시작 RAM 18.40~18.97 GB, commit 여유 9.07~9.63 GB). census 수는 원래 07과 같다. 173호출, 봉인 자리 145회 모두 60, 시험 직접 기본 5.0은 0, 제품 경유 13회는 모두 `desktop.py:380`의 5.0이다. 실행 분류가 봉인 분류와 다른 행은 0이다. 재정렬 확인(ACCEPTABLE, OPEN S3 3)은 이 충실성을 다시 계산했다. 07 LF·CRLF 445/445, census 봉인 적중 145 모두 60이다.

실행 tree와 이 commit(재정렬 확인 S3-1, 판정 r3 S3-1): 위 실행 증거는 이 commit의 정확한 tree가 아니라 B(R1 포함) 위에서 나왔다. B의 제품·시험 bytes는 `5bf2dd2`(DEF-DESKTOP-RETRY-SPIN)와 같고, 다른 것은 문서 둘뿐이다(이 생성기가 확인). 이 commit의 부모 `24bde6d`(GS-P11b)는 그 위에 16경로를 더 바꿨다. 제품 3경로(`src/recoryn/app/library_view.py`, `src/recoryn/cli.py`, `src/recoryn/ui/main.py`), 시험 9경로(`tests/integration/test_desktop_independent.py` 포함), 문서 4경로다. `24bde6d`을 바탕으로 돈 실행은 재정렬 확인의 가벼운 실행 둘뿐이다. `24bde6d`에 07B 11파일, 07 3파일, 병합 파일을 얹은 tree에서 desktop_independent LF 29 passed, e2e recording_control LF 7 passed였다. 그 tree에는 07B가 들어 있어 이 commit의 tree와도 다르다. 이 commit의 정확한 tree로 돈 로컬 실행은 없다. 재정렬 확인 S3-1은 병합 commit의 정확한 tree에서 14모듈 LF·CRLF를 게시 게이트로 다시 돌리길 권했다. 판정 r3 S3-1은 로컬 14모듈 게이트를 더하지 않기로 했다. 이 commit의 정확한 commit CI가 Python 3.11과 3.13에서 전체 suite를 돌리고, 그것이 이 commit의 증거다.

`tests/integration/test_desktop_independent.py` 병합(재정렬 확인 S3-2, 판정 r3): 재정렬 후보의 이 파일은 B 기준이라 부모에 통째로 덮으면 GS-P11b가 더한 16줄이 사라진다. 그래서 이 생성기가 `git merge-file -p`로 3-way 병합한다. base는 B blob `cf2a776f`(= `204a880` blob), ours는 부모 blob `368fc373`, theirs는 07 재정렬 파일 `44bcc726`이다. 충돌 0이고 반대 방향 결과도 같다. 결과는 SHA256 `2cf5c7df1e03d7d2`이다. 부모 대비 바뀐 줄은 233·432·800행(B 기준)이 옮겨 간 234·433·815행 셋뿐이고, 재정렬 파일 대비 차이는 GS-P11b의 16줄뿐이다. 다음 commit은 base를 이 재정렬 파일, ours를 이 결과, theirs를 07B 재정렬 파일로 다시 병합하고, 그 결과는 재정렬 확인이 낸 `438bdfe46ab8a9fd`과 같아야 한다. 이 생성기가 그 병합도 미리 해 같음을 확인했다.

첫 배치 기록(재정렬 확인 S3-3, 판정 r3 S3-3): 07 재정렬의 첫 배치(10:53Z)는 census와 alive 감싸기를 한 실행에 함께 얹었다. 그러자 둘째 래퍼가 첫 래퍼의 `(*args, **kwargs)` 서명에 묶여 `KeyError: 'timeout'`이 났다(`tools/c07_census.py:42`). ai_workflow가 6 failed · 3 passed였고, 실패한 시험이 stop을 끝까지 부르지 못해 non-daemon thread가 남아 pytest가 약 28분 멈췄다. 작성자는 남은 프로세스를 끝내고, 그 실패 실행의 산출(`lf-test_ai_workflow.*`, 중간에 시작된 `lf-test_recording_control.*`)을 재정렬 보고 §5에 원인을 적은 뒤 지웠다. 그래서 그 log·xml은 남아 있지 않다. 도구 결함이고 제품 실패가 아니다. 한 래퍼가 census 행과 alive 행을 함께 쓰도록 고친 `tools/c07r_stop.py`로 확인 실행(9 passed)을 한 뒤 전체 배치를 다시 돌렸다(`runs/batch.out`, 11:23:01Z 시작). 판정 r3는 이 일을 공개 문서에 적고, 다음에는 실패한 실행의 산출을 지우지 말고 옮겨 남기라고 정했다.

실효 대기(07 판정 r2 S3-5, 07B 판정 r2 S3-2): 기본 5초가 60초로 길어지는 것은 실패 경로뿐이다. 정상 경로는 worker가 끝나는 즉시 돌아온다. stop이나 pause 한 번의 최대 대기는 writer·health·sealer join을 합해 60초다(R1 뒤 한 기한). worker가 영구히 멈추면 60초 뒤 `WRITER_ACK_PENDING`으로 끝나므로 유한하다. 정리 호출(`tests/integration/test_desktop_independent.py` 815행, `tests/integration/test_live_scope_follow.py` 182·505행)도 실패 경로에서만 최대 60초를 기다린다. `tests/integration/test_unfinished_recovery.py` 930행의 자식 스크립트 stop은 부모가 marker를 20초만 기다리므로(997행 `deadline = time.monotonic() + 20`) 실제로 버티는 시간이 약 20초다. 다음 commit의 D2, 곧 `tests/integration/test_health_crash.py` 자식 스크립트 안 pause 4곳은 부모가 marker를 15초만 기다리고(170행) 넘으면 자식을 끝내므로 실효 약 13~15초다.

07B의 07 의존(07B 판정 r2 S3-3): 다음 commit의 `tests/e2e/test_recording_control.py` 두 hunk(`@@ -137`, `@@ -174`)는 문맥 3줄에 이 commit이 바꾼 줄(142, 178·179행)을 품는다. 변경 줄 자체는 겹치지 않지만, 07B 재정렬 diff의 그 파일 부분은 이 commit 없이는 적용되지 않는다. 이 생성기가 그 부분이 B blob에는 맞지 않고 이 commit의 파일에는 맞아 07B 후보를 냄을 확인했다. 이 commit을 다시 자르거나 빼면 07B의 recording_control 부분(140·177행)을 다시 만든다. 다음 commit의 `test_desktop_independent.py`도 이 commit의 병합 결과를 ours로 쓴다.

후속(07 판정 r2 S3-6): `tests/integration/test_unfinished_recovery.py` 1252~1253행(`_storage_failure`)의 `with pytest.raises(RecordingError): service.stop(timeout=60)`은 match가 없어 오류 코드를 가리지 않는다. 그래서 저장 실패 대신 `WRITER_ACK_PENDING`이 나도 그 `raises`는 통과한다. 판정 r2는 이를 후속 후보로 적었고, 이 commit과 다음 commit은 다루지 않는다.

- 경우의 수: `docs/testing/ci-timing-07-sweep-cases.md`(새 파일, +201줄)가 봉인과 추록 A-1~A-3을 봉인 순서대로 바이트 그대로 싣는다.
- 부모 대조: 부모는 `24bde6d`(GS-P11b)이고, `204a880`부터 `f04acb9`(CI-TIMING-06-FIX -r2) → `39a50de`(DEF-G15-R1) → `1822c69`(TEST-QT-LIFETIME-02) → `0014f64`(GC-P03) → `5bf2dd2`(DEF-DESKTOP-RETRY-SPIN) → `24bde6d`(GS-P11b)의 사슬이다. `tests/integration/test_desktop_independent.py`를 뺀 10파일의 부모 blob은 B blob(= `0014f64` = `5bf2dd2` blob)과 같고, 이 commit은 그 10파일에 재정렬 후보 bytes를 그대로 쓴다. `tests/integration/test_desktop_independent.py`는 위 병합 결과다. 부모 대비 시험은 11파일 +38/−38줄이다. 셈은 `git diff --no-index --numstat`에 부모 blob을 stdin으로 준 값이고, LF로 나눈 줄의 difflib 셈과 같다. 이 commit에는 제품 경로가 없다. 사례 문서와 이 검토 문서는 부모에 없는 새 파일이다.
- 검토자와 작성자: 실린 두 검토의 검토자는 root 하위 검토자(같은 검토자)이고 이 단위의 작성자가 아니다. 작성자 p8은 이 판을 검토하지 않았다. 모두 Claude이므로 D06 예외다.
- 미검증: 이 commit의 정확한 tree(이 commit의 CI가 처음이다), Python 3.11 로컬(이 PC는 3.13.1), 실제 느린 runner의 분포, isolation 1775행(case 11 저장 실패 분기, census 미관측)과 자식 스크립트 930행(별도 프로세스)의 실행 분류, Windows 실장비. `DesktopRecorder` 경로의 기본 5초(제품이 65·120초까지 재시도)와 unit·ui의 기본 stop은 범위 밖이다. 기본 5초 `pause()`는 다음 commit이 다룬다.

- 비작성자 검토 r1(root 하위 검토자, ACCEPTABLE S3 7, root가 저장한 사본): `build/ci-timing-07-sweep/review-root-r1/report.md` SHA256 `8d59e88de59a94368dfc694b88c8929bfb7b8badbf3dbcbb9b04272c0cfd6571`.
- 07·07B 재정렬 비작성자 확인(root 하위 검토자, r1과 같은 검토자, ACCEPTABLE S3 3, root가 저장한 사본): `build/ci-timing-07-sweep/review-root-reseq/report.md` SHA256 `d974fc71b80bdc02f92c7d710ab1ad6f9c42b5ef153ab234c6cf4fa0d1534ea1`.
- 작성자·재정렬·검토 증거와 판정: `build/ci-timing-06-fix/review-root-r1/report.md` `da52a67c96dd44218a435f707b555a47a162cc4e1ac3543c9db7850b8c8399ba`, `build/ci-timing-06-fix/decisions-r1.json` `7e04be0140fb49edf4ae52e730ffe9fcab21b3aa6194ea67f989e720ba9162d6`, `build/ci-timing-07-sweep/report.md` `61954979f4a4827e64931648815f0bce8ad08c4c9f170153c89183d09a7e7910`, `build/ci-timing-07-sweep/case-space.md` `83844e46eea4c91faafa38a1a14994127195e7bb8bf3aefd8d6cc9e723c4e24d`, `build/ci-timing-07-sweep/seal.txt` `4b430e3c3d93a75e6a81146bb64824d484f8a2880ae3309acd5ad0c8b2beb3d2`, `build/ci-timing-07-sweep/case-space-addendum-a1.md` `c2e84731fd0df6bbc09c91f56ec1ac004c869ef0f3fff1e800bae466181c4cde`, `build/ci-timing-07-sweep/seal-a1.txt` `280459af54b6f535cc9936924115a8afbf089594b63072eefdae4d5e5163fd8c`, `build/ci-timing-07-sweep/case-space-addendum-a2.md` `b6e5ca30c0cdb22b2d11abe6b3c4a03152b60adecaeee4538864f9f046c0fae5`, `build/ci-timing-07-sweep/seal-a2.txt` `185c2fe5e0394f9a30410a355a2f31261580eb15c4787f675decdbfd08dacfac`, `build/ci-timing-07-sweep/case-space-addendum-a3.md` `b296fe26f551160f405982d0a45c6e892951a84a4f3a24a75d4121f32fda5d84`, `build/ci-timing-07-sweep/seal-a3.txt` `84fb4d38a5e6f6e982169b6943217447de626982f32d6a3c30ae2901a75d98cf`, `build/ci-timing-07-sweep/candidate.diff` `e21c4378ab23d8ba97a88d41c8cf2c700d03658c1c248ca84b13ff4bc90593fa`, `build/ci-timing-07-sweep/scan/classification.json` `1404123796fb6c2d99c76f3bf28e77bba823e237ff8955524854bbed302105cd`, `build/ci-timing-07-sweep/scan/classification-a3.json` `1e50b1535cc8058b0d95cc42fd0e1f91a4314fd806f35ab4b3e8b743e5662840`, `build/ci-timing-07-sweep/scan/census-judge.json` `37c352a749278b31754010855a34094cfd4fb4dea5c69d173a3e4f917981b31a`, `build/ci-timing-07-sweep/scan/ast-oracle.jsonl` `d070a76d632ead0fb2ddd82d29c0b524c1af9e395dca99ca92cb796c7ac5438b`, `build/ci-timing-07-sweep/scan/oracle-mutants.txt` `522ddd80d27a6ee1472bdb9f26fc6927539d3fc7d579e933ef559fb93f30441e`, `build/ci-timing-07-sweep/decisions-r1.json` `db824aeef8e72073c6c3a9163496300db86d539ce72e25353c24e777bdc88755`, `build/ci-timing-07-sweep/decisions-r2.json` `cdd2ca7630248d0f4f3e3b1751a6e275e1d5b5868e7a5760744a97467a9e5e67`, `build/ci-timing-07-sweep/decisions-r3.json` `5f59307e6c54ba8da3019e51b7012714eb954089e3a6d97b540ef78983ffbf62`, `build/ci-timing-07-sweep/reseq/report.md` `cbae55c6ea3d307ece5443dd4b94e71a6d7aa05f019760c604eff690cecac6b0`, `build/ci-timing-07-sweep/reseq/candidate.diff` `caf8b5b248b377b1d9c7b879072d553a3d5efbaf03fc09aaca030638d7a32db5`, `build/ci-timing-07-sweep/reseq/candidate-changed-lines.txt` `30d00b6f658129b41ece809ae685986813e9933b45b805a90ee470806d196514`, `build/ci-timing-07-sweep/reseq/classification-moved.json` `535819cc8ae460577f735bc51c9cb7afdf1da513e590d76ca0bff96874565e16`, `build/ci-timing-07-sweep/reseq/reseq-check.json` `e4129c411a9688966166fce4a5d2c99fb41465bc466dcd94155d37396a492f10`, `build/ci-timing-07-sweep/reseq/census-judge.json` `eacc8eb848bc70d8d4188b941bc301613398c0fe45c41b582b48186559aa1cf3`, `build/ci-timing-07-sweep/reseq/runs/batch.out` `2c7e4d7851b72b7fe297a93a0a7f90b89a3184c9ceab98dec103606429910dab`, `build/ci-timing-07-sweep/reseq/runs/crlf-tree-t07.txt` `b70bce6d525da97fc24328a165bf1b4aa004b62016bd6295a2ba675bb1562181`, `build/ci-timing-07-sweep/reseq/tools/make_reseq.py` `2cf13f5f595a61da641efa7040f55767dd88e56929c8d691593a8743e194bcb8`, `build/ci-timing-07-sweep/reseq/tools/c07r_stop.py` `cdb6faff161ec8da04c3f93a88ca1b97ef39df6cc11e46f41b574d10b272bf10`, `build/ci-timing-07-sweep/review-root-reseq/merge/sha256.txt` `70d277e469320dfb70b606831e6c297bfedd45ec6845b1b5dd6646083cc03569`, `build/ci-timing-07-sweep/review-root-reseq/merge/result` `438bdfe46ab8a9fd6f3efc488dff2d2b3cf6acecd6af2e03c3779510efc097f9`, `build/ci-timing-07b-sweep/decisions-r2.json` `a6974670cac965aa74c27114d0f5a038874242be768925ae6ed583054612407d`, `build/ci-timing-07b-sweep/decisions-r3.json` `0f8b564090caa35574c95af3a9119df2c1ebc03bbbadfe1837be1434f1e32e79`, `build/ci-timing-07b-sweep/reseq/candidate.diff` `2cf18ec64e4238291b5a780af35d58a49c1264b4b00d52b18597241868d7854e`.
- 공개 파일(이 commit, LF SHA256):
  - tests/e2e/test_ai_workflow.py `484a77a47d08e34d332778b7dec4f7b0c6946b34341585e217d63193c513d451`
  - tests/e2e/test_recording_control.py `7cf01214b252b4e389f3d0b709c9119bcab9c33fdddf19ea8210200a91f8ff46`
  - tests/integration/test_ai_independent.py `643470023168f89c3c451af4ff29136b953f73e3d9e43ae761c61a50d0917e05`
  - tests/integration/test_app_service.py `ac6ac1da4035a6045d7a9ad9d4d8ac1d56c26548e12a1d7a94907b9d463f58ec`
  - tests/integration/test_desktop_independent.py `2cf5c7df1e03d7d2e2d486d6e43e20741bee81b5139099ba1936194cbf80c30e`
  - tests/integration/test_gsp09b_body_fields.py `571480c12f2915104f1b1e515ee80deb4d475c56aa466ff159af4ba7cfab6fc0`
  - tests/integration/test_gsp09b_export.py `0ec1a4752edd9ec66668d2d1aa97aeba9e02880941d9edde237e31a68396358a`
  - tests/integration/test_live_scope_follow.py `1b26fa39b24625cc842221988dca100f11f4d8d8141e65e024db06c4b34b8e1d`
  - tests/integration/test_management_commit_isolation.py `ed0912045ae1b88b149ea59780ef846f648802efa09eed8d36d3b32f8f7d0b20`
  - tests/integration/test_selection_version_cas.py `658ea8153a0b5e1c01d6e20401a8b362ca6fa9c2f477ec574e0a87723eb02235`
  - tests/integration/test_unfinished_recovery.py `b20787321c5d69bd9d1b139c2f5b51a862d0ef1a271cccb5766768f8cc70dda1`
  - docs/testing/ci-timing-07-sweep-cases.md `7e0f33b54866c79b3f553235ae6166716a822660e054d999709c1c4539666caa`

## 비작성자 검토 r1(root 하위 검토자, ACCEPTABLE S3 7, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 7

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·지적·수치는 반환 본문 그대로이고 §1·§2·§4 근거 서술은 요지만 옮겼다. 증거는 같은 폴더의 `tools/`(rv_scan, rv_ast, rv_hunks, rv_probe, rv_pytest, rv_run.sh)와 `runs/`다. root 판정은 `build/ci-timing-07-sweep/decisions-r2.json`이다.

# CI-TIMING-07-SWEEP 비작성자 검토(D06, 작성 rcy-claude-p8, 최종 승인 아님)

- 대상 `report.md` `61954979f4a4827e`, `candidate.diff` `e21c4378ab23d8ba`. 기준 `dd16430c`가 코드 공개 사슬의 맨 위임을 확인했고, diff의 index 11쌍과 후보 sha256이 맞다.

## 1. 분류(38행)

- `stop(timeout)`은 writer·sealer join 기한으로만 쓰이므로 지연 검사 행은 5초 기한이 결과를 정하는 행뿐이다. 38행 모두 해당하지 않는다(`STORAGE_FAILED` match 행은 `WRITER_ACK_PENDING`이 나오면 오히려 실패).
- timeout·ack를 직접 검사하는 행(isolation `stop(timeout=0.05)` 1809, e2e `pause(timeout=0)`, app_service `pause(timeout=0.01)`, desktop_independent ack 행, 06-FIX `lane_map_audit` 2192)은 바뀌지 않았다. A-3의 A1 25 / A0 13과 288의 CI 근거 정정이 맞다.

## 2. 완전성

- 독립 AST 훑기 수가 p8과 같다. integration·e2e의 timeout 없는 stop 116 가운데 RecordingService 직접 37 + 자식 스크립트 1 = 38이 모두 후보에 있고, 빠진 기본 5초 `RecordingService.stop()`은 0이다.
- DesktopRecorder 경로 14곳은 범위 밖이다(`DesktopRecorder.stop()`에 timeout 인자가 없고 제품이 5초로 부른 뒤 65/120초까지 재시도, seal_backpressure의 desk 행은 R3 재시도 지연 자체를 검사). 다른 단위가 새로 들이는 기본 stop은 0이다.

## 3. AST 오라클

- p8 오라클 재실행 결과가 기록과 바이트까지 같고 변이 6/6 거부. 독립 오라클(텍스트·AST·자리)이 38곳과 정확히 맞고 추가 변이 R1~R5를 거부한다.

## 4. 증거 대조

- 수집 445 = 445(node id 같음), LF·CRLF 445 passed, census 봉인 자리 145회 모두 60(시험 직접 기본 5.0은 0), probe P2~P5 기준 `WRITER_ACK_PENDING` 실패·후보 통과. 가장 긴 시험(60.43초)은 바뀐 자리를 부르지 않는다.

## 5. 재실행(dd16430c + 후보 11파일, pytest 안에서 출처 단언)

| 실행 | 결과 |
|---|---|
| e2e recording_control / app_service / live_scope_follow LF | 7 / 14 / 19 passed |
| 독립 probe(`register_chunk` 7초 지연) app_service 62 | 기준 실패, 후보 14.48초 통과 |
| 독립 probe live_scope 515, e2e 288 기준 | 통과(지연 등록 0, A0) |

## 6. 겹침(재정렬용)

| 단위 | 07과 같이 고치는 파일 | 그 위에서 07 변경 줄 |
|---|---|---|
| DEF-G15-R3 r5(`r5/candidate.diff` `6720119a`) | isolation | 1313, 1742·1745, 1848, 1988 |
| DEF-G15-R1 seq-top r3(`bc737acc`) | isolation | 1343, 1768·1771, 1866, 2006 |
| R3 r5 + R1 r3 | isolation | 1343, 1772·1775, 1878, 2018 |
| DEF-DESKTOP-RETRY-SPIN | 없음 | — |

## 7. 발견(모두 S3)

- S3-1 겹침 기록이 낡았다: R3 r5 `candidate.diff`가 이미 있다. r5 isolation은 06-FIX 앞 상태라 `lane_map_audit` stop이 기본값이고, 06-FIX를 다시 자르면 60.0이 된다(07이 흡수하면 안 됨).
- S3-2 R1이 `_join_workers`·`worker_alive`에 `_health_thread`를 더해 같은 stop 기한이 health thread join까지 덮는다. 편집 규칙은 그대로 맞지만 A-3 수와 E6~E8 증거는 dd16430에서만 성립하므로 최종 쌓은 tree에서 11모듈 LF·CRLF, census를 다시 돌린다.
- S3-3 보고 §6의 좌표 종류가 섞였다(r2는 변경 줄, r3는 hunk 시작 줄).
- S3-4 07B 분모가 틀렸다: "기본 `pause()` 16호출(12파일)"에 `DesktopRecorder.pause()` 4곳(timeout 인자 없음)이 들어 있다. RecordingService만 세면 12호출·10파일이고, 그중 recording_control 177은 CREATED 상태(`PAUSE_REQUIRES_RECORDING` 기대)다.
- S3-5 실제로 버티는 시간: 930은 부모가 marker를 20초만 기다리고, 정리 행은 writer 영구 정체 시 60초 뒤 끝난다(실패 경로에서만, 유한). 위험 절에 적는다.
- S3-6(범위 밖) unfinished_recovery 1253의 match 없는 `pytest.raises(RecordingError)` — 후속 후보.
- S3-7 CRLF tree의 파일별 해시·CR 수 기록이 `runs/`에 없다.

## 8. 미검증

- CI, Python 3.11, 실제 느린 runner 분포, 재정렬된 최종 tree 실행, 11모듈 전체 재실행.

## 07·07B 재정렬 비작성자 확인(root 하위 검토자, r1과 같은 검토자, ACCEPTABLE S3 3, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 3

> root 저장 메모: 하위 확인자(07·07B 검토와 같은 검토자)의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·지적·수치는 반환 본문 그대로이고 §1~§4 서술은 요지만 옮겼다. 증거는 같은 폴더의 `merge/`(병합 결과 `result` sha256 `438bdfe46ab8a9fd6f3efc488dff2d2b3cf6acecd6af2e03c3779510efc097f9`, git blob `f630ce42aa4d8772f3a236585eeca94cb4977481`, `sha256.txt`), `runs/`, `tools/`다. root 판정은 `build/ci-timing-07-sweep/decisions-r3.json`·`build/ci-timing-07b-sweep/decisions-r3.json`이다.

# CI-TIMING-07 / 07B 재정렬 비작성자 확인과 사슬 맨 위 병합 준비(D06, 작성 rcy-claude-p8, 최종 승인 아님)

- 대상: 07 재정렬 `cbae55c6`(`candidate.diff` `caf8b5b2`), 07B 재정렬 `05106f58`(`candidate.diff` `2cf18ec6`). B = `0014f646` + DESKTOP r2 후보(desktop.py·시험 = `5bf2dd2b` blob, g15 문서만 다름 — 시험이 읽지 않음). B에 R1이 있다(`_join_workers`가 writer·health·sealer를 한 기한으로 join).

## 1. 재정렬 충실성

- 07 후보 11파일 중 isolation만 바뀜(`64a61c90` → `ed091204`), 07B 11파일은 그대로. isolation 3-way(ours B, base dd16430, theirs 07)를 다시 해도 충돌 0·바이트 같음·반대 방향 같음.
- 좌표 이동 5곳(1313→1346, 1738→1775, 1741→1778, 1836→1881, 1976→2021)은 같은 함수의 같은 문장, 앞 join 조건 그대로.
- 독립 AST 오라클: 07 38/38, 07B 16/16 정확 일치. diff 되돌림 07 11/11(35 hunk), 07B 11/11(13 hunk) fuzz 0.
- 실행 재계산: 07 LF·CRLF 445/445(rc 22회 0), census 봉인 적중 145 모두 60·직접 5.0 0, alive 재분류 불일치 0(A1 25 / A0 13). 07B LF·CRLF 624/624, D1 적중 81 모두 60.
- decisions-r2 재정렬 항목(07 S3-1·2·3·5·7, 07B S3-1~4) 모두 충족(07 S3-2·07B 재실행은 B에서, 사슬 맨 위 24bde6da에서는 아님 — S3-1).

## 2. 24bde6da 위 3-way 병합

- 14파일 중 24bde6da와 B가 다른 것은 `tests/integration/test_desktop_independent.py` 하나(B `cf2a776f` = 204a880f, 24bde6da `368fc373`). 나머지 13파일은 재정렬 후보를 그대로 쓸 수 있다.
- GS-P11b hunk(B 좌표): 6줄 뒤 +1(import time), 538줄 뒤 +13(page_loaded), 679줄 뒤 +1, 838줄 뒤 +1. sweep 변경 줄 B → 병합: 07 233→234·432→433·800→815, 07B 414→415·760→775. 최소 거리 38줄.
- `git --no-optional-locks merge-file`(base B, ours 24bde6da, theirs 07+07B on B `15b3a45d`) 충돌 0, 반대 방향 같음, CR 0. ours→result 차이 정확히 5줄, theirs→result 차이는 GS-P11b 16줄뿐, timeout 키워드 5개를 걷어내면 24bde6da와 AST 같음(assert 113 = 113).
- 가벼운 실행(24bde6da + 07B 11파일 + 07 3파일 + 병합 파일, 출처 단언): desktop_independent LF 29 passed, e2e recording_control LF 7 passed.

## 3. 다른 겹침

- 1822c692 TEST-QT-02(conftest 등), 0014f646 GC-P03, 5bf2dd2b DESKTOP, 24bde6da의 다른 파일과 14파일 겹침 0. 사슬 맨 위 tree의 integration·e2e에 남은 기본 5초 `RecordingService.stop()`·`pause()` 0.

## 4. 발견(모두 S3)

- S3-1: 실행 증거가 B 위에 있다. GS-P11b가 cli.py·ui/main.py·library_view.py를 바꿨으므로 병합 commit의 정확한 tree에서 14모듈 LF·CRLF를 게시 게이트로 다시 돌리길 권한다(census 선택).
- S3-2: 재정렬 후보의 desktop_independent는 B 기준이라 24bde6da에 통째로 덮으면 GS-P11b 16줄이 사라진다. 병합 결과(`438bdfe4`)나 3-way를 쓴다.
- S3-3: 07 재정렬 첫 배치(플러그인 두 개를 겹친 KeyError, 약 28분 멈춤)의 log·xml을 지웠다(원인은 보고에 있음, 제품 실패 아님). 다음에는 옮겨 남긴다.

## 5. 미검증

- 24bde6da + 07 + 07B tree의 나머지 12모듈과 CRLF, CI, Python 3.11.
