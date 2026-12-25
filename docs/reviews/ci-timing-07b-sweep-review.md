# CI-TIMING-07B-SWEEP 시험의 기본 5초 `pause()` 16곳 시간 제한 검토

이 문서는 비작성자 검토 둘을 바이트 그대로 싣는다(두 원문 모두 LF). 둘 다 root가 띄운 하위 검토자의 반환 본문을 root가 저장한 사본이다. 하나는 07B 검토 r1(`build/ci-timing-07b-sweep/review-root-r1/report.md`)이고, 다른 하나는 같은 검토자가 CI-TIMING-07과 07B의 재정렬을 확인하고 사슬 맨 위 병합을 준비한 확인(`build/ci-timing-07-sweep/review-root-reseq/report.md`)이다. 재정렬 확인은 앞 commit(CI-TIMING-07-SWEEP)의 검토 문서에도 같은 bytes로 실려 있다. 하네스가 하위 검토자의 .md 쓰기를 막아 root가 반환 본문을 저장했고, 두 원문 각각의 셋째 줄 'root 저장 메모'가 이를 밝힌다. 그 머리는 고치지 않았다. 판정·지적·수치는 반환 본문 그대로이고, 일부 근거 서술은 요지만 옮겼다(범위는 각 메모가 적는다). 검토자가 직접 쓴 검토 원문 파일은 없다. 이 단위의 작성자는 rcy-claude-p8이고, 검토자는 작성자가 아니다(판정의 'root non-author'). 실린 bytes는 판정 r2와 r3가 입력으로 적은 sha(`28d626fb40eb59ef`, `d974fc71b80bdc02`)와 같다. 원문이 가리키는 `build/…` 경로와 그 안의 상대 경로(`tools/…`, `runs/…`, `merge/…`)는 작업 기록이며 저장소에 없다. 모든 세션이 Claude라서 교차 모델 검토 대신 같은 모델의 비작성자 검토를 쓴다(D06). 어느 검토도 최종 승인이 아니다.

계기: CI-TIMING-07-SWEEP 작성자 보고 §5-1(`build/ci-timing-07-sweep/report.md` `61954979`)이 기본 5초 `pause()`가 같은 위험을 남긴다고 적었다. 07의 추록 A-3이 stop 여섯 곳을 A0으로 고친 까닭이 그 앞의 `pause()`가 이미 worker를 join했기 때문이다. 곧 그 행들의 실제 join은 pause에서 일어난다. 07 판정 r1이 같은 방법의 후속 단위로 이 일을 열었고, 07 판정 r2 S3-4가 분모를 `RecordingService.pause()` 12호출·10파일로 정했다. timeout 인자가 없는 `DesktopRecorder.pause()` 4곳은 뺐다. 부모의 `RecordingService.pause`(`recording.py` 1504행)는 `timeout: float | None = 5.0`을 받는다. RECORDING일 때만 `_drain(timeout)`으로 stop과 같은 `_join_workers`를 거치고, 그 밖의 상태는 drain 전에 `PAUSE_REQUIRES_RECORDING`으로 거부한다. 그래서 값은 writer·health·sealer join 기한으로만 쓰인다. `DesktopRecorder.pause()`는 제품 안에서 `recording.pause`를 기본값으로 부르고(부모 `desktop.py` 345행, `_open_sources`의 299행), stop과 달리 재시도가 없다. 07B 판정 r1은 이를 제품 분석 DEF-DESKTOP-PAUSE-ACK로 열었다. 이 단위는 시험만 바꾼다. 제품 bytes는 0이다.

고침: 작성자는 후보를 만들기 전에 경우의 수를 봉인했다(`case-space.md`, 2026-12-25T07:17:28Z). 범위는 D1(모듈 코드 12호출·10파일)과 D2(`test_health_crash.py` 자식 스크립트 문자열 `CHILD` 안 4호출)다. 07B 판정 r1이 07의 자식 스크립트 930과 맞추려고 D2를 넣은 11파일 판을 골랐다. 지연을 검사하는 행(O)은 0이다. 같은 모듈의 pause 지연 검사는 명시 timeout(0, 0.01, 30 등)을 쓰고, 그 행들은 바뀌지 않는다. 16곳 모두 `timeout=60`을 받는다. D1은 A1 10·A0 2(e2e recording_control 177은 CREATED 상태에서 `PAUSE_REQUIRES_RECORDING`을 기대, track_health 1022는 시험이 `_join_workers`를 바꿈)이고, D2는 A1 3·A0 1(128)이다. 이 생성기가 부모와 이 commit의 파일을 다시 비교했다. 11파일 모두 바뀐 줄은 `.pause(`에 `timeout=60` 하나를 더한 한 줄 바꿈뿐이고, 앞 commit의 `stop(timeout=60)` 줄은 그대로다. 그 정수 60 키워드를 지우면(자식 스크립트는 문자열 안 코드를 parse해서) 모듈 AST가 부모와 같고, `assert`는 순서와 AST dump까지 같다(모두 1005개). 파일별로는 `tests/e2e/test_ai_workflow.py` 1곳(237행, 단언 61); `tests/e2e/test_recording_control.py` 2곳(140·177행, 단언 46); `tests/integration/test_ai_independent.py` 1곳(578행, 단언 136); `tests/integration/test_app_service.py` 1곳(50행, 단언 79); `tests/integration/test_desktop_independent.py` 2곳(415·775행, 단언 113); `tests/integration/test_gsp09b_export.py` 1곳(420행, 단언 42); `tests/integration/test_gsp09b_inheritance.py` 1곳(153행, 단언 58); `tests/integration/test_health_crash.py` 4곳(128·131·138·140행, 단언 15); `tests/integration/test_live_scope_follow.py` 1곳(109행, 단언 60); `tests/integration/test_track_health.py` 1곳(1022행, 단언 222); `tests/integration/test_unfinished_recovery.py` 1곳(1562행, 단언 173)이다.

작성자 실행(`dd16430` + 07 후보 기준, 원래 보고 `814dc986`): 수집 624 = 624였다. 후보는 LF(census 감싸기 켬)와 CRLF에서 624 passed였다. census는 `RecordingService.pause` 195회를 보았다. 봉인한 D1 자리의 81회는 모두 timeout 60이었고, 시험이 직접 부른 기본 5.0은 0이었다. 제품을 거친 5회는 `desktop.py`의 기본 5.0이다. D1 12곳이 모두 관측됐고 실행 분류(진입 때 `worker_alive`)가 손 분류와 같았다. D2는 자식 프로세스라 census로 볼 수 없다. pause 진행 중 writer의 `_consume` 반환 뒤 7초를 늦춘 probe에서 B1~B4 네 행은 기준이 `WRITER_ACK_PENDING`으로 실패하고 후보가 통과했다(7.58~15.04 s, B4는 pause 2회). A0 대조 BC는 두 판 모두 통과했다. B4(e2e 237행)는 07이 A0으로 고친 e2e 288행 stop의 실제 join 지점이다. 정적 검사는 AST oracle 11/11·16곳, oracle 변이 6/6 거부, ruff 통과였다. B1의 node 이름은 봉인 문서의 추정과 달라, 봉인이 허용한 대로 수집으로 확인한 실제 이름을 썼다.

검토 r1(ACCEPTABLE, OPEN S3 4, `dd16430` + 07 위): 분류, 완전성(빠진 기본 5초 `RecordingService.pause()` 0, `DesktopRecorder.pause()` 4곳은 범위 밖), AST oracle, 증거를 다시 보았다. recording_control 7, health_crash 42(D2 자식 16회 포함), gsp09b_inheritance 12 passed였고, 독립 probe에서 desktop_independent 414행은 07만 얹은 기준에서 실패, 후보에서 7.58초 통과였다. 판정 r2가 재정렬에 넘긴 지적의 처리는 이렇다. S3-1(값이 쓰이지 않는 행): track_health 1022(D1)와 health_crash 128(D2 자식 stage 6)은 `_join_workers`를 인자를 버리는 함수로 바꿔 `timeout=60`이 동작에 영향이 없다. 규칙 통일로 두고, 재정렬 보고 §5가 분류표에 그렇게 적었다(이 생성기가 두 줄과 그 앞의 바꿔 끼움을 확인). S3-2는 아래 '실효 대기', S3-3은 아래 '07 의존'에 적는다. S3-4(CRLF tree 기록): CRLF tree 생성 스크립트는 07 재정렬의 `tools/make_trees.sh`이고, 07B 재정렬의 `runs/crlf-tree-tf.txt`가 파일마다 LF sha, CRLF sha, CRLF를 LF로 되돌린 sha, CR 수를 적는다. 이 생성기가 11파일의 LF sha와 CR 수(= 줄 수)를 확인했다.

재정렬(보고 `05106f58`, 판정 r3 수락): 새 기준은 B에 07 재정렬 후보를 얹은 tree다. B는 `0014f64`(GC-P03)에 DEF-DESKTOP-RETRY-SPIN r2 후보를 얹은 tree이고 DEF-G15-R1(`39a50de`)을 품는다. 11파일 모두 옛 기준(`dd16430` + 07 후보)과 새 기준에서 bytes가 같아 07B 후보 bytes를 그대로 쓰고, 좌표 이동도 0이다(이 생성기가 확인). 재정렬 `candidate.diff`(`2cf18ec6`, 13 hunk)는 원래 07B diff와 같은 bytes이고, 새 기준 blob에 엄격히 적용되어 후보를 낸다. 새 기준 위에서 LF(census 켬) 624 passed, CRLF 624 passed였고 rc는 모두 0, import 출처는 모두 그 tree의 `src`였다(07 재정렬 `runs/batch.out` 11:35~11:46Z, 시작 RAM 18.38~19.15 GB, commit 여유 8.61~9.48 GB). census 수는 원래 07B와 같다. 195호출, 봉인 D1 자리 81회 모두 60, 시험 직접 기본 5.0은 0, 제품 경유 5회는 `desktop.py:345` 4회와 `:299` 1회의 5.0이다. 실행 분류가 봉인과 다른 행은 0이다. 재정렬 확인(ACCEPTABLE, OPEN S3 3)은 07B LF·CRLF 624/624, D1 적중 81 모두 60을 다시 계산했다.

실행 tree와 이 commit(재정렬 확인 S3-1, 판정 r3 S3-1): 위 실행 증거는 이 commit의 정확한 tree가 아니라 B(R1 포함)에 07 재정렬을 얹은 tree 위에서 나왔다. B의 제품·시험 bytes는 `5bf2dd2`(DEF-DESKTOP-RETRY-SPIN)와 같고, 다른 것은 문서 둘뿐이다(이 생성기가 확인). 이 commit의 조부모 `24bde6d`(GS-P11b)는 그 위에 16경로를 더 바꿨다. 제품 3경로(`src/recoryn/app/library_view.py`, `src/recoryn/cli.py`, `src/recoryn/ui/main.py`), 시험 9경로(`tests/integration/test_desktop_independent.py` 포함), 문서 4경로다. `24bde6d`을 바탕으로 돈 실행은 재정렬 확인의 가벼운 실행 둘뿐이다. `24bde6d`에 07B 11파일, 07 3파일, 병합 파일을 얹은 tree에서 desktop_independent LF 29 passed, e2e recording_control LF 7 passed였다. 원문이 적은 구성대로라면 그 tree의 시험 14파일은 이 commit의 것과 같다. 그러나 그 tree는 남아 있지 않아 이 생성기가 bytes를 대조하지 못했고, 두 모듈 LF뿐이다. 이 commit의 정확한 tree로 돈 로컬 실행은 없다. 재정렬 확인 S3-1은 병합 commit의 정확한 tree에서 14모듈 LF·CRLF를 게시 게이트로 다시 돌리길 권했다. 판정 r3 S3-1은 로컬 14모듈 게이트를 더하지 않기로 했다. 이 commit의 정확한 commit CI가 Python 3.11과 3.13에서 전체 suite를 돌리고, 그것이 이 commit의 증거다.

`tests/integration/test_desktop_independent.py` 병합(재정렬 확인 S3-2, 판정 r3): 07B 재정렬 파일도 B 기준이라 부모에 통째로 덮으면 GS-P11b가 더한 16줄이 사라진다. 그래서 이 생성기가 `git merge-file -p`로 3-way 병합한다. base는 07 재정렬 파일 `44bcc726`(B + 07), ours는 앞 commit의 병합 파일 `2cf5c7df`, theirs는 07B 재정렬 파일 `15b3a45d`이다. 충돌 0이고 반대 방향 결과도 같다. 결과는 SHA256 `438bdfe46ab8a9fd6f3efc488dff2d2b3cf6acecd6af2e03c3779510efc097f9`(git blob `f630ce42`)이고, 판정 r3가 정한 대로 재정렬 확인이 B·`24bde6d`·07+07B로 한 번에 낸 병합 결과와 같다. 부모 대비 바뀐 줄은 414·760행(B 기준)이 옮겨 간 415·775행 둘뿐이고, 07B 재정렬 파일 대비 차이는 GS-P11b의 16줄뿐이다.

첫 배치 기록(재정렬 확인 S3-3, 판정 r3 S3-3): 07 재정렬의 첫 배치(10:53Z)는 census와 alive 감싸기를 한 실행에 함께 얹어 `KeyError: 'timeout'`이 났다(`tools/c07_census.py:42`). ai_workflow가 6 failed · 3 passed였고, 남은 non-daemon thread 때문에 pytest가 약 28분 멈췄다. 작성자는 그 실패 실행의 산출(`lf-test_ai_workflow.*`, 중간에 시작된 `lf-test_recording_control.*`)을 07 재정렬 보고 §5에 원인을 적은 뒤 지웠다. 그래서 그 log·xml은 남아 있지 않다. 도구 결함이고 제품 실패가 아니다. 07B 실행은 래퍼를 고친 뒤(`tools/c07r_stop.py`) 다시 돈 배치 안에서 돌았고, 07B 재정렬 보고는 이 결함이 07B 실행에 영향이 없다고 적는다. 판정 r3는 이 일을 공개 문서에 적고, 다음에는 실패한 실행의 산출을 지우지 말고 옮겨 남기라고 정했다.

실효 대기(07B 판정 r2 S3-2, 07 판정 r2 S3-5): 기본 5초가 60초로 길어지는 것은 실패 경로뿐이다. 정상 경로는 worker가 끝나는 즉시 돌아온다. pause 한 번의 최대 대기는 writer·health·sealer join을 합해 60초다(부모 `recording.py` 1365행부터, R1 뒤 한 기한). worker가 영구히 멈추면 60초 뒤 `WRITER_ACK_PENDING`으로 끝나므로 유한하다. D2(`tests/integration/test_health_crash.py` 128·131·138·140행)는 부모가 marker를 15초만 기다리고(170행 `deadline = time.monotonic() + 15`), 넘으면 자식을 끝낸다(175행 `child.kill()`). 그래서 자식 안 `timeout=60`의 실효 대기는 약 13~15초다. 앞 commit의 자식 스크립트 stop(`tests/integration/test_unfinished_recovery.py` 930행, 부모 marker 20초)과 같은 성격이다.

07 의존(07B 판정 r2 S3-3): 이 commit의 `tests/e2e/test_recording_control.py` 두 hunk(`@@ -137`, `@@ -174`)는 문맥 3줄에 앞 commit이 바꾼 줄(142, 178·179행)을 품는다. 변경 줄 자체는 겹치지 않지만, 07B 재정렬 diff의 그 파일 부분은 앞 commit 없이는 적용되지 않는다(이 생성기가 B blob에서 확인). 함께 바꾸는 나머지 7파일의 hunk는 07 없이도 문맥이 맞는다. 이 commit은 bytes로 공개하므로 앞 commit 위에서만 뜻이 있다. 앞 commit을 다시 자르거나 빼면 이 commit의 recording_control 부분(140·177행)과 `test_desktop_independent.py` 병합을 다시 만든다.

후속(07 판정 r2 S3-6): `tests/integration/test_unfinished_recovery.py` 1252~1253행(`_storage_failure`)의 `with pytest.raises(RecordingError): service.stop(timeout=60)`은 match가 없어 오류 코드를 가리지 않는다. 그래서 저장 실패 대신 `WRITER_ACK_PENDING`이 나도 그 `raises`는 통과한다. 판정 r2는 이를 후속 후보로 적었고, 이 commit은 그 줄을 건드리지 않는다.

- 경우의 수: `docs/testing/ci-timing-07b-sweep-cases.md`(새 파일, +126줄)가 봉인과 추록 A-1을 봉인 순서대로 바이트 그대로 싣는다.
- 부모 대조: 부모는 CI-TIMING-07-SWEEP 공개 commit이고(이 문서는 그 commit id를 적지 않는다), 그 부모는 `24bde6d`(GS-P11b)다. `tests/integration/test_desktop_independent.py`를 뺀 10파일의 부모 blob은 재정렬 기준(B + 07) blob과 같다. 07도 바꾼 7파일은 07 재정렬 파일, 나머지 3파일은 B(= `24bde6d`) blob이다. 이 commit은 그 10파일에 07B 재정렬 후보 bytes를 그대로 쓴다. `tests/integration/test_desktop_independent.py`는 위 병합 결과다. 부모 대비 시험은 11파일 +16/−16줄이다. 셈은 `git diff --no-index --numstat`에 부모 blob을 stdin으로 준 값이고, LF로 나눈 줄의 difflib 셈과 같다. 이 commit에는 제품 경로가 없다. 사례 문서와 이 검토 문서는 부모에 없는 새 파일이다.
- 검토자와 작성자: 실린 두 검토의 검토자는 root 하위 검토자(07 검토와 같은 검토자)이고 이 단위의 작성자가 아니다. 작성자 p8은 이 판을 검토하지 않았다. 모두 Claude이므로 D06 예외다.
- 미검증: 이 commit의 정확한 tree(이 commit의 CI가 처음이다), Python 3.11 로컬(이 PC는 3.13.1), 실제 느린 runner의 분포, D2의 실행 분류(자식 프로세스), Windows 실장비. `DesktopRecorder.pause()` 경로의 기본 5초(재시도 없음, DEF-DESKTOP-PAUSE-ACK)와 unit 1·ui 2의 기본 pause는 범위 밖이다.

- 비작성자 검토 r1(root 하위 검토자, 07 검토와 같은 검토자, ACCEPTABLE S3 4, root가 저장한 사본): `build/ci-timing-07b-sweep/review-root-r1/report.md` SHA256 `28d626fb40eb59eff11e893c4ecb4bbe599cfd6b00b0b86beb1648f31c6fb295`.
- 07·07B 재정렬 비작성자 확인(root 하위 검토자, r1과 같은 검토자, ACCEPTABLE S3 3, root가 저장한 사본): `build/ci-timing-07-sweep/review-root-reseq/report.md` SHA256 `d974fc71b80bdc02f92c7d710ab1ad6f9c42b5ef153ab234c6cf4fa0d1534ea1`.
- 작성자·재정렬·검토 증거와 판정: `build/ci-timing-07-sweep/report.md` `61954979f4a4827e64931648815f0bce8ad08c4c9f170153c89183d09a7e7910`, `build/ci-timing-07-sweep/decisions-r1.json` `db824aeef8e72073c6c3a9163496300db86d539ce72e25353c24e777bdc88755`, `build/ci-timing-07-sweep/decisions-r2.json` `cdd2ca7630248d0f4f3e3b1751a6e275e1d5b5868e7a5760744a97467a9e5e67`, `build/ci-timing-07-sweep/decisions-r3.json` `5f59307e6c54ba8da3019e51b7012714eb954089e3a6d97b540ef78983ffbf62`, `build/ci-timing-07b-sweep/report.md` `814dc9865145a948a685a2ce2832b7936921a3a66ec3330679a1564400d5e362`, `build/ci-timing-07b-sweep/case-space.md` `0ac4b4d21f96b4f76a3dec68380a43cadf5d3c716cf8ee1baf1a7e047af11390`, `build/ci-timing-07b-sweep/seal.txt` `92e07cab783e2864fdd3c101a27da7889e276fbf6f7f99b77b4294c31565de42`, `build/ci-timing-07b-sweep/seal-tools.txt` `b9c32a6bd4a8cb02905062c63ecee50ee45fd3bef01416268ec3e5a10a5c7c6c`, `build/ci-timing-07b-sweep/case-space-addendum-a1.md` `3e4094af2c235a9144471e20d3a5480599bccdafb4b8087489a5250ae362d885`, `build/ci-timing-07b-sweep/seal-a1.txt` `8a95d1a46d1cc3e9557d0ce0baf18c3b4ed0a79a0cee58d74e4ef0a2d8d42c99`, `build/ci-timing-07b-sweep/candidate.diff` `2cf18ec64e4238291b5a780af35d58a49c1264b4b00d52b18597241868d7854e`, `build/ci-timing-07b-sweep/candidate-d1.diff` `f342593b862a74333cc1370540dfd1d6803df98385a0ca1402a2bb188ef474f7`, `build/ci-timing-07b-sweep/scan/classification.json` `55d124ddb98ed2a9e0be5efaedf68c73343648ee59f8f4a3558575a2d3487714`, `build/ci-timing-07b-sweep/scan/census-judge.json` `00c571037b5abc5e36f8a36075946ab9fa0a740752884aa31835a7deebf4febb`, `build/ci-timing-07b-sweep/scan/ast-oracle.jsonl` `ca257c2ffaef0e06751d50cd24208dfb438914a4cbd0eaa048ca3d9866f4f059`, `build/ci-timing-07b-sweep/scan/oracle-mutants.txt` `137886578a15b0a378f399caab853b6f2a88a6849d9759045e287d5dd291e99c`, `build/ci-timing-07b-sweep/decisions-r1.json` `7da48406dcde3485c22343d08588c24615f8002a0cdab9033ee0950d9a06fc02`, `build/ci-timing-07b-sweep/decisions-r2.json` `a6974670cac965aa74c27114d0f5a038874242be768925ae6ed583054612407d`, `build/ci-timing-07b-sweep/decisions-r3.json` `0f8b564090caa35574c95af3a9119df2c1ebc03bbbadfe1837be1434f1e32e79`, `build/ci-timing-07b-sweep/reseq/report.md` `05106f58e691b533103ff88c06272a687af9746f5fb029ecff7415dc880a15e9`, `build/ci-timing-07b-sweep/reseq/candidate.diff` `2cf18ec64e4238291b5a780af35d58a49c1264b4b00d52b18597241868d7854e`, `build/ci-timing-07b-sweep/reseq/candidate-changed-lines.txt` `78e08565853268894a931387f42f2cb1ef7beb337cbdc3b13cc2f0728f9dc6f9`, `build/ci-timing-07b-sweep/reseq/classification-moved.json` `0a7b7d5af3b3ae9c280a6f48883fc984bf84090e09df3dcce02e72d2832a459f`, `build/ci-timing-07b-sweep/reseq/census-judge.json` `6a2cb7fbfa44420f3519cc3e02c8cce7c4a4bd9b840875c0942f8c1bf480d37f`, `build/ci-timing-07b-sweep/reseq/runs/crlf-tree-tf.txt` `f7b944b620e26582b6d448dc8b841365a5dcec6a5f1a2a06cf4c79ece5ea6cef`, `build/ci-timing-07-sweep/reseq/report.md` `cbae55c6ea3d307ece5443dd4b94e71a6d7aa05f019760c604eff690cecac6b0`, `build/ci-timing-07-sweep/reseq/candidate.diff` `caf8b5b248b377b1d9c7b879072d553a3d5efbaf03fc09aaca030638d7a32db5`, `build/ci-timing-07-sweep/reseq/runs/batch.out` `2c7e4d7851b72b7fe297a93a0a7f90b89a3184c9ceab98dec103606429910dab`, `build/ci-timing-07-sweep/reseq/tools/make_reseq.py` `2cf13f5f595a61da641efa7040f55767dd88e56929c8d691593a8743e194bcb8`, `build/ci-timing-07-sweep/reseq/tools/make_trees.sh` `88dcf091f30ca6b704538c444b1610cadd950179462ff66722aea883f925ee5d`, `build/ci-timing-07-sweep/reseq/tools/c07r_stop.py` `cdb6faff161ec8da04c3f93a88ca1b97ef39df6cc11e46f41b574d10b272bf10`, `build/ci-timing-07-sweep/review-root-reseq/merge/sha256.txt` `70d277e469320dfb70b606831e6c297bfedd45ec6845b1b5dd6646083cc03569`, `build/ci-timing-07-sweep/review-root-reseq/merge/result` `438bdfe46ab8a9fd6f3efc488dff2d2b3cf6acecd6af2e03c3779510efc097f9`.
- 공개 파일(이 commit, LF SHA256):
  - tests/e2e/test_ai_workflow.py `45ddbc386965f07ab4bbe4462369add3039406794e1bdb0d7f381b0f5c24000e`
  - tests/e2e/test_recording_control.py `81ecd8b38033c44adbbe441634657e6e48287d03d4527b2988d43c798f031fac`
  - tests/integration/test_ai_independent.py `1f02f6ea77959ed0bcd116d70b0353fcc0492a057c2d62827976388061d2550e`
  - tests/integration/test_app_service.py `42dcbb5e78f334ce8c24344447b7239d346d8ef112496a68b4aa22cfb61b1206`
  - tests/integration/test_desktop_independent.py `438bdfe46ab8a9fd6f3efc488dff2d2b3cf6acecd6af2e03c3779510efc097f9`
  - tests/integration/test_gsp09b_export.py `d8bddb446b94f6204035c6f9f7fce4cc7bdb515032f7dc4a4e4f7b7c1ef4a8dc`
  - tests/integration/test_gsp09b_inheritance.py `0ad508544f3da9143d9e0776d34c197a286be6f6b3dcc0898001133ddcff09b6`
  - tests/integration/test_health_crash.py `8b70febd1591ec5a761dee2278e36511dd3fc12bd67c88e6092065fb5919bb03`
  - tests/integration/test_live_scope_follow.py `9f6d4d1dadeb3edd68741b2ac762a963e1e6db738367357a1a95c2a754b64937`
  - tests/integration/test_track_health.py `dd7eca1b4ce78c12ff294847e2444f4813e4597e1e8b78c005b9d7ddd9e04bb2`
  - tests/integration/test_unfinished_recovery.py `8b4b543f42feb1d64bc0feec19219437f8de82f24ed16e404a03323c7c0cf9a8`
  - docs/testing/ci-timing-07b-sweep-cases.md `47e274d6e7f1d6cbce2d8683ed6dd42e9b6c4f555d7f9c82c1840cc3f9332539`

## 비작성자 검토 r1(root 하위 검토자, 07 검토와 같은 검토자, ACCEPTABLE S3 4, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 4

> root 저장 메모: 하위 검토자(07 검토와 같은 검토자)의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·지적·수치는 반환 본문 그대로이고 §1·§2·§4 근거 서술은 요지만 옮겼다. 증거는 같은 폴더의 `tools/`(rv_scan, rv_ast2, rv_hunks, rv_probe, rv_pytest, rv_run.sh)와 `runs/`다. root 판정은 `build/ci-timing-07b-sweep/decisions-r2.json`이다.

# CI-TIMING-07B-SWEEP 비작성자 검토(D06, 작성 rcy-claude-p8, 최종 승인 아님)

- 대상 `report.md` `814dc9865145a948`, `candidate.diff` `2cf18ec64e423829`(D1+D2, 11파일, decisions-r1 판), 참고 `candidate-d1.diff` `f342593b`. diff index 11쌍(8파일은 07 후보, 3파일은 dd16430c 기준)과 후보 sha256이 맞다. 봉인 07:17:28Z → 후보 07:17:46Z, 추록 A-1(D1/D2 분할)은 보고용이라 실행 기대 불변.

## 1. 분류(16곳)

- `pause(timeout)`은 RECORDING일 때 `_drain` → `_join_workers` 기한으로만 쓰이고 그 밖의 상태는 drain 전에 거부된다. 지연 검사 행은 0이다.
- D1 A1 10곳(ai_workflow 237 = 07의 288 stop이 A0이 된 실제 join 지점, recording_control 140, ai_independent 578, app_service 50, desktop_independent 414·760, gsp09b_export 420, gsp09b_inheritance 153, live_scope 109, unfinished_recovery 1562), D1 A0 2곳(recording_control 177 CREATED 무해, track_health 1022 `_join_workers` 람다라 값 미사용). 지연 검사 행(`pause(timeout=0)`, `(0.01)`, track_health `(timeout=30)`)은 건드리지 않았다.
- D2(health_crash 128·131·138·140): 128은 `_join_workers=lambda _:park()`라 A0, 나머지 A1. 부모가 marker를 15초 기다리므로(health_crash.py:170) 자식의 60초는 실효 약 13~15초로 끊기고 유한하다. 어긋남 없음.

## 2. 완전성

- 독립 훑기 `.pause` 64 = 모듈 60 + 문자열 4, p8과 같다. integration·e2e의 timeout 없는 pause 20 = 봉인 16 + DesktopRecorder.pause 4. 빠진 기본 5초 `RecordingService.pause()`는 0. DesktopRecorder 경로(desktop.py:340·:294, 재시도 없음)는 범위 밖(DEF-DESKTOP-PAUSE-ACK).

## 3. AST 오라클

- p8 오라클 재실행 결과가 기록과 바이트까지 같고 변이 6/6 거부. 독립 오라클(텍스트·AST·자리)이 16곳과 정확히 맞고 07의 stop 호출은 하나도 바뀌지 않았다. 추가 변이 5/5 거부(키워드 순서만 바꾼 의미 동등 변이는 p8 오라클 통과가 맞음).

## 4. 증거 대조

- 수집 624 = 624(node id 같음), LF·CRLF 624 passed, census 195회 중 D1 자리 81회 모두 60(시험 직접 5.0은 0), B1~B4 기준 `WRITER_ACK_PENDING` 실패·후보 통과(B4 15.04초, pause 2회 지연), 대조 BC 양쪽 통과.

## 5. 재실행(dd16430c + 07 + 07B, sha 확인, 출처 단언, 약 1분)

| 실행 | 결과 |
|---|---|
| e2e recording_control LF | 7 passed |
| health_crash LF | 42 passed(D2 자식 16회 포함) |
| gsp09b_inheritance LF | 12 passed |
| 독립 probe desktop_independent 414 base07 / cand | 실패 / 통과(7.58초) |
| 독립 probe recording_control 177 base07 | 통과, 지연 0회 |

## 6. 겹침(재정렬용)

- 13 hunk가 dd16430+07 위에서 모두 offset 0, fuzz 0, 유일 일치. 07과 8파일을 함께 고치며 recording_control의 hunk 두 개(@137, @174)는 07이 바꾼 줄(142, 178·179)을 맥락에 품어 07 없이 적용되지 않는다. R3 r5, R1 r3, DESKTOP과 함께 고치는 파일은 0이다.
- R1이 `_join_workers`에 `_health_thread`를 더하므로 07 판정 r2의 S3-2(최종 tree에서 11모듈 LF·CRLF와 census 재실행)가 07B에도 적용된다.

## 7. 발견(모두 S3)

- S3-1: track_health 1022와 health_crash 128은 `_join_workers` 람다가 인자를 버려 `timeout=60`이 동작에 영향이 없다. 규칙 통일로 둘 수 있으나 분류표에 "timeout 값이 쓰이지 않는 행"이라고 적는다.
- S3-2: D2의 실효 대기(부모 15초 marker 한도, 약 13~15초)를 위험 절에 적는다(07 S3-5와 같은 항목).
- S3-3: 겹침 기록에 hunk 위치와 07 의존이 없다. 07을 다시 자르거나 빼면 07B의 recording_control 부분을 다시 만들어야 한다고 기록한다.
- S3-4: 07B CRLF tree 생성 스크립트와 파일별 해시·CR 수가 남지 않았다(07 S3-7과 같은 항목).

## 8. 미검증

- CI, Python 3.11, 실제 느린 runner, 재정렬된 최종 tree, D2의 실행 분류(자식 프로세스), CRLF 재실행.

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
