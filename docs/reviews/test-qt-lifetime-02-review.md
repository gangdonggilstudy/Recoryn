# TEST-QT-LIFETIME-02 Qt 모듈 끝 숨은 최상위 위젯 삭제 검토

이 문서는 비작성자 검토 여섯 개를 바이트 그대로 싣는다(여섯 원문 모두 LF). 실린 검토는 모두 같은 모델 세션(D06)의 비작성자 검토이고, 어느 것도 최종 승인이 아니다. 앞의 셋은 설계 검토다. 설계 r1 검토(pB)와 설계 r2·r3 재확인(p9)은 검토자가 직접 쓴 파일이다(`build/test-qt-lifetime-02/review-pb-r1/report.md`, `build/test-qt-lifetime-02/review-p9-r2/report.md`, `build/test-qt-lifetime-02/review-p9-r3/report.md`). 뒤의 셋은 구현 코드 검토 r1과 재확인 r2·r3이고, 같은 root 하위 검토자(이 단위의 작성자가 아닌 subagent)가 했다. 이 셋은 검토자가 쓴 파일이 아니라 root가 저장한 사본이다(`build/test-qt-lifetime-02/review-root-r1/report.md`, `build/test-qt-lifetime-02/review-root-r2/report.md`, `build/test-qt-lifetime-02/review-root-r3/report.md`). 하네스가 하위 검토자의 .md 쓰기를 막아 root가 반환 본문을 저장했고, 각 원문 셋째 줄의 'root 저장 메모'가 이를 밝힌다. 판정·지적·수치는 반환 본문 그대로이고 §1의 서술은 요지만 옮겼다. 그래서 구현 검토의 검토자 작성 원문은 이 문서에 없다. 실린 bytes는 root 판정 r1~r6이 입력으로 적은 sha(`411cb629…`, `73186835…`, `daed6140…`, `fbb46a61…`, `be9beada…`, `bd8c73da…`)와 같고, 판정 뒤에 고치지 않았다. 원문이 가리키는 증거(`runs/`, `tools/`, `probe/`, `base42/` 등)는 각 검토 폴더의 작업 기록이며 저장소에 없다.

TEST-QT-LIFETIME-01(`5a18f79`)의 conftest는 Qt 시험마다 지연 삭제를 배달하고 GUI thread에서 수거하며, Qt 모듈 끝에 닫힌 MainWindow를 지운다. 그 단위의 HEAVY 기록(실행 뒤 관측 P-3, `docs/testing/qt-test-lifetime-cases.md`)은 MainWindow 없이 따로 만든 PrivacyPanel·ModelPanel과 시험용 최상위 위젯이 모듈 끝에 숨은 채 살아 남는 것을 보였다. TEST-QT-LIFETIME-01 판정 r3(`build/test-qt-lifetime-01/decisions-r3.json`)는 이를 그 단위 밖의 후속 TEST-QT-LIFETIME-02로 두었다. 할 일은 모듈 끝 삭제를 숨은 최상위로 넓히고, H-2를 다시 돌리고, worker thread가 마지막 참조를 놓는 경우를 확인하는 것이다. 이 단위는 시험 하네스만 바꾼다. 제품 bytes는 0이다.

`tests/conftest.py`의 모듈 끝 블록은 이제 닫힌 MainWindow 다음에 숨은 최상위 위젯을 GUI thread에서 지운다(`deleteLater()` 뒤 배달, 그 뒤 `gc.collect()`). 대상은 ① 보이지 않고 ② 부모가 없고 ③ Python이 만들었고(`shiboken6.createdByPython`) ④ 보호 집합에 없고 ⑤ `recoryn.ui.main.MainWindow`가 아닌 위젯이다. 보호 집합은 Qt 모듈 첫 시험 전(freeze 갈래)에 찍은 최상위 집합과, session·package 범위 fixture가 자기 setup 동안 만든 최상위 집합이다. 뒤의 것은 `pytest_configure`가 등록하는 plugin 객체 `_FixtureOwner`의 `pytest_fixture_setup` hookwrapper가 모은다. conftest의 hook으로 두지 않은 까닭은, pytest 9.2가 session 범위 fixture의 setup hook을 Session 노드의 hook proxy로 부르고, 그 proxy가 rootdir의 조상이 아닌 conftest(`tests/conftest.py`)를 빼기 때문이다(설계 r3 재확인 S3-1, 판정 r3). 이 생성기가 venv의 pytest 9.2.0 소스에서 그 proxy 줄을 확인했다. 지우기 전에 규칙 G가 주 thread가 아닌 thread의 frame 사슬에 `recoryn/ui`·`recoryn/security` 아래 코드가 있는지 본다. 있으면 5 s(`_BUSY_WAIT_S`)까지 0.05 s 간격으로 다시 보고, 끝까지 있으면 그 모듈 끝에는 하나도 지우지 않는다. UI worker가 그 위젯을 아직 쥐고 있을 수 있기 때문이다. 규칙 Q1은 자식 `QThreadPool`이 활성인 후보를 모듈 끝 예산 10 s(`_END_BUDGET_S`, G의 대기 포함) 안에서 `waitForDone`으로 기다리고, 그래도 활성이면 그 후보만 남긴다. conftest는 Qt를 스스로 import하지 않고 `sys.modules`만 본다(TEST-QT-LIFETIME-01과 같은 원칙). 모듈 안에서 만들어 stash나 전역으로 모듈을 건너 쥔 위젯은 그 모듈 끝에 지워진다(설계가 밝힌 한계, conftest docstring). 이 생성기가 AST로 다시 보면, conftest의 최상위 이름 가운데 부모와 같은 것이 14개, 바뀐 것은 `pytest_runtest_protocol` 하나, 더한 것이 14개다. 그 protocol에서 더한 문장 넷(시작 집합 대입, 넓힌 삭제 호출, `_last_module_end` 기록 둘)을 빼면 부모의 protocol과 AST가 같다.

suite 안 guard `tests/ui/test_qt_lifetime_guard_ui.py`는 TEST-QT-LIFETIME-01의 3행을 그대로 두고 `test_qtl2_guard_*` 10행을 더한다. 02는 손으로 만든 위젯 여덟((a)~(h), 숨은 열린 MainWindow와 작업이 막힌 자식 pool 포함)에 helper를 직접 불러, 반환 `(2, [("pool", "qtl2-f")])`와 유효·무효 집합을 손 literal로 단언한다. 02c는 Qt가 만든 부모 없는 `QTipLabel`이 후보가 아님(③)과 행 뒤 label 0개를 본다. 03a·03b는 바쁜 thread가 남으면 지우지 않고 풀리면 지우는 것을 본다. 03c는 접두 상수를 패키지 경로에서 따로 계산해 비교한다. 03d는 `compile()`로 이름만 `recoryn/ui`·`recoryn/security`·`recoryn/app` 아래인 함수(파일은 만들지 않음)를 이름 있는 thread에서 막고, 실제 접두가 ui·security만 보는지(app은 음성 대조) 본다. 03e는 예산 두 값 `(10.0, 5.0)`을 본다. 04는 conftest AST에서 모듈 끝 호출 순서, 첫 인자, keyword 셋, 그 뒤의 `gc.collect()`, freeze 갈래의 시작 집합 대입, plugin 등록을 고정한다. 05a·05b는 이 모듈의 session fixture 위젯이 실제 저장소 배치에서 소유 집합에 들고 보호되는 것을 본다. 이 생성기가 AST로 다시 보면 TEST-QT-LIFETIME-01 정의 14개는 부모와 같고, 부모의 단언 7개는 후보 34개 안에 같은 순서로 남는다.

설계는 pA가 썼다(`design.md` → r2 → r3). 설계 r1 검토(pB)는 S3 넷을 냈다. 보호 대상 정의의 모순, MQ2-2 동치, 넓힌 삭제의 suite 안 guard 없음, 실제 PrivacyPanel + 진행 중 W1 작업과 Q1 시간 초과 행 없음이다. 설계 r2 재확인(p9)은 S3 둘을 냈다. session·package fixture는 모듈 시작 집합을 찍은 뒤에 만들어지고, `recoryn-key` executor가 worker 목록에서 빠졌다는 것이다. 설계 r3 재확인(p9)은 S3 하나를 냈다. fixture 소유 hook(D-1b)이 실제 저장소 배치에서 불리지 않는다는 것이다. 판정 r3는 설계 r3를 구현 기준으로 받되 D-1b를 `pytest_configure`에서 등록하는 plugin 객체로 묶어 바꾸고, 실제 배치 행을 봉인에 넣게 했다. 구현은 p9가 했다(r1은 두 파일, r2·r3는 guard만). 구현 검토 r1은 CHANGES_REQUESTED S3 셋이었다. 04가 keyword를 고정하지 않아 G를 끄는 배선 회귀가 통과하고, 실제 접두로 `_busy_threads`를 도는 행이 없고, 보고의 수를 바로잡아야 했다. 판정 r4에 따라 r2가 고쳤다. 재확인 r2는 CHANGES_REQUESTED S3 하나(02c가 자기 tooltip label을 남김)였고, 판정 r5에 따라 r3가 고쳤다. 재확인 r3는 ACCEPTABLE S3 0이다. 판정 r6은 conftest r1 후보 `377864d6`과 guard r3 `fb049177`을 받았다(제품 bytes 0). 공개 자리는 처음에 CI-TIMING-06-FIX -r2(`f04acb9`) 위였으나, DEF-G15-R1 판정 r7(`build/def-g15-r1-contract/decisions-r7.json`)이 R1을 `f04acb9` 위에 먼저 공개하고 이 commit을 R1 위로 옮겼다. 이 commit의 conftest 변경이 R1을 붙잡지 않게 하려는 것이다.

결과(작성자, 이 PC Python 3.13.1·pytest 9.2.0·PySide6 6.12.0, 한 번에 하나). 경우의 수는 conftest·guard를 바꾸기 전에 봉인했다(`case-space.md`, 2026-12-24T14:35:55Z). r1은 `b14bf09` tree에서 guard 10/10(LF·CRLF)이었고, main conftest에 후보 guard만 얹으면 새 7행이 실패하고 TEST-QT-LIFETIME-01 3행은 통과했다. probe 주 묶음 20행은 실제 배치(rootdir = `pyproject.toml`, conftest = `tests/conftest.py`)에서 후보 LF·CRLF와 BASE 기대 모두 47/47(행 20 + probe 모듈 27)이었다. worker thread가 위젯을 쥔 위험 묶음 Q2-07·08a는 후보 6/6이고 파괴는 주 thread였으며, BASE는 따로 된 프로세스에서 기록만 남겼다. `test_privacy_ui.py`·`test_consent_scope_ui.py`와 함께 돈 회귀는 310 passed다. 변이 15개는 모두 KILLED다(봉인 §5에 대응시킨 probe 행이나 guard 행이 실패). 그 가운데 Q1을 뺀 MQ2-6과 예산을 넘겨도 지우는 MQ2-12는 Q2-15에서 멈췄다(faulthandler 20 s). 막힌 작업을 쥔 자식 pool의 소멸자 대기, 곧 설계가 Q1을 둔 이유가 재현된 것이다. r3 최종 bytes(`42e23f4` tree)는 guard 13/13(LF·CRLF)이고, guard 뒤에 다음 모듈 탐침을 붙이면 14 passed(남은 `QTipLabel` 0), guard + `test_live_ui.py` + `test_cost_cap_ui.py`는 79 passed다. main conftest에 r3 guard만 얹으면 새 10행이 실패하고 TEST-QT-LIFETIME-01 3행은 통과한다. 변이 9개(R-M1~R-M5, MQ2-1·9·13·14)는 각각 기대한 guard 행만 실패시켰다. 이 생성기가 r1·r2·r3 실행 기록의 summary(기준 tree, 얹은 파일 hash, 반환 코드, 끝 줄)를 확인했다.

HEAVY H-2는 r1 bytes(conftest는 이 commit과 같고, guard는 r1 10행)로 `b14bf09` tree의 Qt 시험 모듈 59개를 네 묶음(통합 12, property·unit 8, UI 앞 17, UI 나머지 22)으로 돌렸다. 후보 4묶음 뒤 BASE 4묶음을 한 번에 하나씩 돌렸고(2026-12-24T14:55:20Z~2026-12-24T15:21:27Z), 시작 직전 여유 RAM 11.54~14.70 GB, commit 6.45~9.79 GB, 다른 pytest 0이었다. 두 쪽 모두 census 계측 `probe/census_x3.py` 아래였다. 후보는 2,859·1,567·3,243·1,124 passed(합 8,793), BASE는 2,859·1,567·3,243·1,117 passed(합 8,786, 차이 7은 새 guard 행)이고, 모두 Fatal 0, `pytest_unconfigure` 때 freeze 0이다. 후보에서는 59모듈 모두의 끝에 건너뜀, 바쁜 ui·security thread, 보이는 최상위, 닫힌·열린 유효 창, 설치된 필터, 활성 타이머, 주 thread 밖 `destroyed`가 0이다. 규칙 B 후보로 남은 것은 guard 모듈의 session fixture 위젯 `qtl2-session` 1개뿐이고, 이것은 fixture 소유로 보호된 것이다. 정리 전 후보 886개의 `destroyed`가 모두 관측됐고 모두 주 thread였다. conftest가 센 삭제는 876개이고, 차이 10은 이미 걸려 있던 `deleteLater` 9개(BASE도 같은 수, 시험이 건 것인지 Qt가 건 것인지 census로 구분 못 함, 재확인 r2)와 session 끝에 지워지는 `qtl2-session` 1개다(구현 검토 r1 S3-3, r2 보고, 재확인 r2). BASE는 11모듈 끝에 규칙 B 후보 876개를 남겼다(`test_consent_scope_ui.py` 348, `test_gsp01a_consent_status_ui.py` 276, `test_secret_lifetime_ui.py` 129, `test_cost_cap_ui.py` 53, `test_cost_cap.py` 39, `test_privacy_ui.py` 18, 그 밖 5모듈 13). r2·r3는 conftest를 바꾸지 않아 H-2를 다시 돌리지 않았다. 이 생성기가 8묶음의 summary와 census, `h2-verdict.json`을 다시 대조했다.

- CI 시간: root가 이 공개를 맡기며 적은 CI 3.11 core job의 남은 시간 여유는 약 9분이다(이 생성기는 CI 기록으로 따로 확인하지 않았다). 보고가 잰 시간은 모두 이 PC(3.13.1, coverage 없음)의 것이다. H-2 묶음의 pytest 시간은 후보 / BASE가 a 200.31 / 199.00 s, b 27.37 / 30.46 s, c 363.03 / 389.61 s, d 151.13 / 151.40 s이고, 합은 741.84 s / 770.47 s다(두 쪽 모두 census 계측 아래, 후보 d에 r1 guard 새 7행 포함). 최종 guard 모듈만은 13행 5.28 s(LF)·5.27 s(CRLF)였고, 같은 모듈의 BASE(TEST-QT-LIFETIME-01 3행) 시간은 따로 재지 않았다. guard + `test_live_ui.py` + `test_cost_cap_ui.py`는 79행 19.94 s다(BASE 대조 없음). 넓힌 삭제가 기다리는 것은 모듈 끝에 `recoryn/ui`·`recoryn/security` 코드를 도는 다른 thread가 있거나 후보의 자식 pool이 활성일 때뿐이고, 그때 모듈 끝마다 최대 약 10 s(G의 5 s 포함)다. H-2의 conftest 기록과 census에는 건너뜀과 바쁜 thread가 없었고, 묶음 시간 합도 늘지 않았다(a만 1.31 s 길었다). 다만 정리 안에서 기다린 시간은 따로 기록되지 않았다. 느린 CI runner에서 그런 모듈 끝이 생기면 모듈마다 최대 약 10 s가 더해지고, 부모의 Qt 모듈 59개 모두에서 생기는 극단이면 약 9.8분이다(계산값, 관측 아님). coverage 아래 배수와 CI runner의 실제 시간은 이 commit의 CI가 처음 보인다.
- Python 3.11과 CI: 작성자와 검토자의 실행은 모두 이 PC의 Python 3.13.1이다. 3.11, CI runner, 실제 GUI는 확인하지 않았다(r1 보고 §5). 증명은 이 commit의 정확 CI다. core job은 3.11·3.13에서 `-W error::ResourceWarning`과 coverage로 돈다(부모 `.github/workflows/core.yml`). probe 행 Q2-09의 사건 순서는 PySide6 6.12의 동작에 기댄다(설계 §8).
- 부모 대조: 부모 `39a50de`(제목 'fix: write health checkpoints on their own thread')는 CI-TIMING-06-FIX -r2 `f04acb9` 위의 commit 1개 가운데 마지막이다. `f04acb9`에서 부모까지 바뀐 경로는 11개이고, 모두 DEF-G15-R1 후보 파일이거나 `docs/` 아래다(R1 판정 r7이 정한 자리와 맞다). r2·r3 실행의 기준 main `42e23f4`에서 부모까지 commit 7개(`22efcfb`(C4-DOCS -r2) → `76f5c1d`(AM-3) → `10820e2`(G-P09a a-1) → `1872e6c`(C4-LOCK r5.1) → `204a880`(DEF-G15-R3 -r2) → `f04acb9`(CI-TIMING-06-FIX -r2) → `39a50de`(subject: fix: write health checkpoints on their own thread))가 있다. 두 시험 파일의 부모 blob은 `42e23f4`·`b14bf09`·`5a18f79`(TEST-QT-LIFETIME-01)의 blob과 같고(`conftest.py` `49324b6ebd`, LF SHA256 `ee860aa6…`, `test_qt_lifetime_guard_ui.py` `73e885ee2e`, LF SHA256 `e3db9cb7…`), `5a18f79` 뒤에 이 commit의 네 경로를 바꾼 commit은 없다. 사례 문서의 부모 blob도 `5a18f79`의 것과 같고, 이 검토 문서는 부모에 없다. r3 `candidate.diff`(`881598e0`)는 부모 blob 두 개에 엄격히 적용되어 후보 두 파일을 낸다(r1·r2의 diff도 각 기준 blob에서 각 후보를 낸다). 부모 대비 줄 수는 `tests/conftest.py` +154/−1, `tests/ui/test_qt_lifetime_guard_ui.py` +324/−2(합 +478/−3)다. 셈은 `git diff --no-index --numstat`에 부모 blob을 stdin으로 준 값이고, LF로 나눈 줄의 difflib 셈과 같다. `42e23f4` 위에서 바뀐 제품 경로는 `app/desktop.py`(DEF-G15-R3 -r2), `app/recording.py`(DEF-G15-R3 -r2·`39a50de`), `app/status.py`(DEF-G15-R3 -r2), `schema.py`(G-P09a a-1), `storage/library.py`(`39a50de`)이고, H-2 tree `b14bf09`에서 부모까지 규칙 G의 접두인 `src/recoryn/ui`·`src/recoryn/security` 아래는 바뀌지 않았다. 이 commit에는 제품 경로가 없다.
- 실행 tree와 부모: H-2와 r1 실행은 `b14bf09` tree, r2·r3 실행과 구현 검토의 재실행은 `42e23f4` tree 위였다. 이 생성기가 conftest의 판별 함수만 떼어 정적으로 평가하면, 부모 + 후보의 시험 모듈 175개 가운데 Qt 모듈은 59개이고, H-2가 돈 59모듈과 같은 집합이다. `b14bf09` 뒤에 생긴 시험 모듈은 `tests/integration/test_health_checkpoint_thread.py`(Qt 모듈 아님), `tests/integration/test_seal_backpressure.py`(Qt 모듈 아님)이다. `b14bf09` 뒤 bytes가 바뀐 Qt 모듈은 `tests/ui/test_capture_start_ui.py`(DEF-G15-R3 -r2가 바꿈)이고, 그 bytes는 이 conftest와 함께 돈 적이 없다. guard G-01의 누락은 두 tree 모두 0이다. 이것은 정적 평가이고 실행이 아니다. 부모의 정확한 tree 위 실행은 없으며, 이 commit의 CI가 처음이다.
- 함께 쌓이는 단위: 판정 r6은 이 commit과 DEF-G15-R3·CI-TIMING-06-FIX·DEF-G15-R1·DEF-DESKTOP-RETRY-SPIN·CI-TIMING-07-SWEEP·CI-TIMING-07B-SWEEP 사이에 공유 파일이 없음을 생성기가 확인하게 했다. 이 생성기는 `42e23f4`에서 부모까지 바뀐 경로(DEF-G15-R3 -r2 `204a880`, CI-TIMING-06-FIX -r2 `f04acb9` 포함), 그리고 DEF-G15-R1(`build/def-g15-r1/seq-top/r4/candidate-full` 외 2), DEF-DESKTOP-RETRY-SPIN(`build/def-desktop-retry-spin/impl/r2/candidate` 외 1), CI-TIMING-07-SWEEP(`build/ci-timing-07-sweep/candidate`), CI-TIMING-07B-SWEEP(`build/ci-timing-07b-sweep/candidate`)의 후보 파일에 이 commit의 네 경로가 없고, 그 후보들에 `conftest.py`나 이 영역 이름의 파일이 없음을 확인했다.
- 사례 문서: `docs/testing/qt-test-lifetime-cases.md`는 TEST-QT-LIFETIME-01이 만든 문서다. 이 commit은 그 끝에 TEST-QT-LIFETIME-02 절을 덧붙인다(앞 bytes는 그대로, +344줄). 절에는 짧은 머리말과, 작성자의 경우의 수 기록 5개(봉인, 봉인 뒤 관측 기록 1, 부록 r2·r3·r3b)를 봉인 순서대로 바이트 그대로 실었다. 같은 두 시험 파일의 사례를 한 문서에 두려고 새 문서 대신 덧붙였다. 검토자는 이 이은 문서가 아니라 원본 파일을 보았다.
- 실행 범위: 작성자의 가벼운 실행과 변이, HEAVY H-2 8묶음, 검토자의 재실행은 모두 한 번에 pytest 하나씩이었다. 로컬 전체 suite·coverage 실행은 없다. probe 22행과 그 plugin은 scratch tree에만 있었고 저장소에 들어가지 않는다.
- 검토자와 작성자: 설계 작성자는 pA, 구현 작성자는 p9다. 설계 r1 검토자 pB와 설계 r2·r3 재확인자 p9는 pA 설계의 비작성자다. p9는 그 뒤 구현의 작성자가 되었고 구현은 검토하지 않았다. 구현 검토 r1·r2·r3는 이 단위의 어느 작성자도 아닌 같은 root 하위 검토자가 했다. 모두 같은 모델의 세션이므로 D06 예외이고, 어느 검토도 최종 승인이 아니다.
- 미검증: Python 3.11, CI runner와 coverage 아래의 시간, 부모의 정확한 tree, 실제 GUI, Windows 실장비. 설계가 밝힌 한계도 그대로다. setup 뒤에 fixture 객체로 나중에 만든 위젯과, stash·전역으로 모듈을 건너 쥔 위젯은 그 모듈 끝에 지워진다(지금 tree에는 0, H-2에서 깨진 시험 0). G가 건너뛴 모듈의 위젯을 worker가 마지막으로 놓는 경우는 BASE와 같은 위험이다(H-2 후보 건너뜀 0). 대기열에만 있고 아직 시작하지 않은 작업과, G가 본 뒤 배달 전에 시작한 작업은 G가 보지 못한다(구현 검토 r1의 잔여 위험). 봉인 뒤 관측 P-1(bound method 연결은 위젯을 살리지 않음)에서, 실제 PrivacyPanel을 살리는 연결이 어느 것인지는 재지 않았다.

- 설계 검토 r1(pB, root 배정 r233, CHANGES_REQUESTED S3 4, 검토자가 쓴 파일): `build/test-qt-lifetime-02/review-pb-r1/report.md` SHA256 `411cb629dc36d011adc1c77d2ec25888520dbd08412f98fc822aac557940f704`.
- 설계 r2 재확인(p9, root 배정 r238, CHANGES_REQUESTED S3 2, 검토자가 쓴 파일): `build/test-qt-lifetime-02/review-p9-r2/report.md` SHA256 `7318683598522fa336ba0275528df70fe1465b7f677c1d2af7d941720d9b1910`.
- 설계 r3 재확인(p9, root 배정 r247·r251, CHANGES_REQUESTED S3 1, 검토자가 쓴 파일): `build/test-qt-lifetime-02/review-p9-r3/report.md` SHA256 `daed6140baa8163cc38711e4504000f6b6e8cef8cc9313b7c173bdc09f6fdef9`.
- 구현 코드 검토 r1(root 하위 검토자, CHANGES_REQUESTED S3 3, root가 저장한 사본): `build/test-qt-lifetime-02/review-root-r1/report.md` SHA256 `fbb46a6166154f09166f8cd961d54ec9a7fbeff494de1b7024eaca743a7a62c7`.
- 구현 r2 재확인(같은 root 하위 검토자, CHANGES_REQUESTED S3 1, root가 저장한 사본): `build/test-qt-lifetime-02/review-root-r2/report.md` SHA256 `be9beadaae02317f657a8ef0098c54b7df127b8672c2b030758d0c36cb3243be`.
- 구현 r3 짧은 재확인(같은 root 하위 검토자, ACCEPTABLE S3 0, root가 저장한 사본): `build/test-qt-lifetime-02/review-root-r3/report.md` SHA256 `bd8c73da66452afa52fc9cb3f5e7ab7cbdf55f3daec3f5a98c96a0fb27bf794f`.
- 설계, 작성자 증거와 판정: `build/test-qt-lifetime-01/decisions-r3.json` `c18392573fa823163d55374e34242e5f87f8501adec9e7efbec358945971ae7c`, `build/test-qt-lifetime-02/design.md` `21ee3cc16882d7aa0b8cdd135b09ad28e906318041accd3553d4536ec02aaa5a`, `build/test-qt-lifetime-02/design-r2.md` `a471f84ecc800023ffc08d480fd4634d7935712c091a4006dd7c783735013a08`, `build/test-qt-lifetime-02/design-r3.md` `986e4236ca03417b58509219f0417ed3da8b1e35487e28ba145cb98737df4410`, `build/test-qt-lifetime-02/decisions-r1.json` `69e17ffaeb2083d11878cb08f5e32172d0d5f3ab4be2983748efa72c5e565288`, `build/test-qt-lifetime-02/decisions-r2.json` `5d140b7c49ff2a74d4151c48b54f313d880e8b96c72bb747cd87a36f26498859`, `build/test-qt-lifetime-02/decisions-r3.json` `29d3e7cd41af1c34f4cef484243c61743495e52476cbe07065dc4e2dd1f34a1b`, `build/test-qt-lifetime-02/decisions-r4.json` `9932e3098a4063ef3c960b932fb3946435205c3b16421f75e765c678adc12232`, `build/test-qt-lifetime-02/decisions-r5.json` `047086daba8f49c9e96b7726616e40ee732c62b4768a1cf758d9c47872a1f8fe`, `build/test-qt-lifetime-02/decisions-r6.json` `14c234b129d216cb335b44f53dd763f47a0304da0383c5c76b7279246067b364`, `build/test-qt-lifetime-02/impl/report.md` `9b4cb4dd6434a51671e9d7be7c1cde7df628d54eacea46d216197a83b419000a`, `build/test-qt-lifetime-02/impl/r2/report.md` `98900ad6ac1e069c95f506b6e4bab26d50599f5846bce244183dd671b56d9453`, `build/test-qt-lifetime-02/impl/r3/report.md` `41723b9bfd0d545f9c85dc12b1727c4d22e1960ca7940d76cdd3405b76dd04f1`, `build/test-qt-lifetime-02/impl/case-space-seal.txt` `4720e287623972564414c86039efe77a2b0d8d147b655c44d36cefbb5ebdd56a`, `build/test-qt-lifetime-02/impl/r2/case-space-addendum-r2-seal.txt` `73f410949a28e79bf7ba9c8d5d6ad1eab7d6cbaa12ccb6c9c876043b454323b2`, `build/test-qt-lifetime-02/impl/r3/case-space-addendum-r3-seal.txt` `142e28e7aeb71510fd6d3e9a9609a58fee137adc1f1c450dde27f632869ec382`, `build/test-qt-lifetime-02/impl/r3/case-space-addendum-r3b-seal.txt` `152ea8fccaaa62bfb916cfd45f56bc47fa17fca4697ef156f18b1f53fcf4a4a2`, `build/test-qt-lifetime-02/impl/pre-seal/qt-modules-b14bf09a.txt` `3050b21562ca5fd8f0a6a0c56c750f93f92f6595dceb3e84584903b52a24bcf7`, `build/test-qt-lifetime-02/impl/pre-seal/k4_probe.py` `e03687690d49f84ce7e8224eccfa87bafb4af57c709f5f53b3fe852e73c9ade4`, `build/test-qt-lifetime-02/impl/candidate.diff` `961eabf3d0fe74c164ca80c9dc90fe19e4caf8dd0c242c3a6f0675f8f61c8581`, `build/test-qt-lifetime-02/impl/r2/candidate.diff` `512bdbe8bd2a57399b600886122d157368ba7fe8418e10dee7c9fe1593fbd75e`, `build/test-qt-lifetime-02/impl/r3/candidate.diff` `881598e093181cce43f795a96692546f2d6402d1612adbfb7e38a92786bf03d4`, `build/test-qt-lifetime-02/impl/check.json` `3501c8bfdc09f1bcf28c3998d1e0b0e4aedbc6f422b6f6eb62980dbcf0e19c27`, `build/test-qt-lifetime-02/impl/r2/check.json` `d908989fec98434310736811d3af527d2737ad973a7dcd99c4173bf6bdbdbd36`, `build/test-qt-lifetime-02/impl/r3/check.json` `2f67b705c71a4ec3921f1d13d7acbcf0b8c0f45d81250008240bcd3a11ba520d`, `build/test-qt-lifetime-02/impl/mutants-summary.json` `2f530bffff5e6bf6133cc8a65f7856902854ef0852dac334cb12c60ecf95be26`, `build/test-qt-lifetime-02/impl/h2-verdict.json` `e6d03264bce8d980fd3e1e3f7d7303ef09640431fe3c2da96fa4aa6af9316880`, `build/test-qt-lifetime-02/impl/heavy/heavy-log.txt` `4740f98f123a4d368d3cc57037665958c83a4ff2a48e16da7a2a65c032548ad3`, `build/test-qt-lifetime-02/impl/r2/runs.log` `75103739aa27731dbab97de7809447ec67751322f454dcdd129b03b9f6dadabd`, `build/test-qt-lifetime-02/impl/r3/runs.log` `971bc57076c17f6e18c182f3498c95664b98ef149618efe8ac32159e74c6ec07`, `build/def-g15-r1-contract/decisions-r7.json` `2255e880c7c864138056f5bfbddbe579f4bef0989edb5d596bc5b10c0f86db96`.
- 공개 파일(이 commit, LF SHA256):
  - tests/conftest.py `377864d669da0ff32f7a3f7ee25ecaa087121359aab1a66c9525ca975ec698d1`
  - tests/ui/test_qt_lifetime_guard_ui.py `fb049177bae8ecc00b74e6491e3c53dc0b27d43a24bebc28598270acebb330ac`
  - docs/testing/qt-test-lifetime-cases.md `0fbba834061e79b7e054df1b12b4330a72912a1067ed39bd6edace4f895b65b3`

## 설계 검토 r1(pB, root 배정 r233, CHANGES_REQUESTED S3 4, 검토자가 쓴 파일) 원문

CHANGES_REQUESTED — OPEN S0 0 · S1 0 · S2 0 · S3 4. TEST-QT-LIFETIME-02 설계 비작성자 검토(rcy-claude-pb, root 배정 r233, 작성 pA, 대상 `build/test-qt-lifetime-02/design.md` `21ee3cc1`).
- **설계의 큰 줄기는 맞다.**
  - 권고 안 B(숨김 ∧ 부모 없음 ∧ Python이 만듦 ∧ 모듈 시작에 없던 것)는 P-3의 일곱 종류를 모두 덮는다.
  - 판독한 worker 경로(W1 privacy executor, W2 위젯 자식 QThreadPool, W3 부모 파괴 중 pool 대기)와 GUI thread 선삭제 + Q1의 논리는 성립한다.
  - H-2 재실행 계획도 판정 r3의 요구를 담는다.
- **고칠 것:**
  - **PB-QTL2-01:** Q2-05의 기대가 규칙 ④와 Q2-06에 모순된다. 그 결과 ④의 보호 대상과 MQ2-3의 대응이 정의되지 않는다.
  - **PB-QTL2-02:** MQ2-2의 대응 행이 틀렸다. popup은 C++가 만들어 ③이 이미 막으므로 동치다. ②를 판별할 행이 없다.
  - **PB-QTL2-03:** 넓힌 삭제의 suite 안 guard가 없다. TQL-01 S3-6과 같은 빈 곳이다.
  - **PB-QTL2-04:** 실제 PrivacyPanel + 진행 중 W1 작업(h1 × W1)과 Q1 시간 초과 갈래에 행·변이가 없다. Q2 판단 기준도 한 번의 census 표본에 기댄다.
- **관찰 O-1:** BASE H-2의 확장 census 비용이 h2-c 묶음을 10분 넘게 늘릴 수 있다. 가벼운 실행으로 먼저 재기를 권한다.
- 검토자 판정이며 최종 승인 아님

# TEST-QT-LIFETIME-02 설계 검토 r1(pB)

## 0. 입력과 방법

| 항목 | 값 |
|---|---|
| 대상 | `design.md` `21ee3cc16882d7aa`(코드 없음) |
| 근거 | P-3 `build/test-qt-lifetime-01/case-space-post-3.md` `26e801cf`, 판정 `decisions-r3.json` `c1839257` |
| 함께 본 기록 | TQL-01 H-2 census `heavy/h2-{a,b,c,d}/census.json`(모듈별 `top_level_widgets`·`top_level_kinds`), r2 HEAVY census(`visible_top_level_widgets`), TQL-01 r3 conftest |
| 제품·시험 판독 | `c8b9833`: `git grep`으로 UI·app의 thread·pool 생성, 시험의 session·package 범위 fixture, `src/recoryn/ui`의 모듈 수준 캐시, `main.py` `closed()`·`models.py`·`ai_bridge.py`의 pool 대기 |
| 실행 | 없음(배정대로 설계 판독. census는 기존 파일 읽기) |

## 1. 지정 항목

| 항목 | 판단 | 근거 |
|---|---|---|
| 선택지·권고가 P-3 위젯을 모두 덮는가 | **덮는다** | census 원본에서 최상위 수가 바뀐 모듈은 11개다. 설계 표와 같고, P-3 기록에 빠진 `test_content_deletion_slots_ui.py` 3,048 → 3,050도 설계에는 있다. 종류는 PrivacyPanel, ModelPanel, QFrame, QListWidget, QTabWidget, Window, Root 일곱이다 |
| | | 안 B 규칙과 대조하면 앞의 여섯은 시험·제품 Python 코드가 부모 없이 만든 최상위다(②③ 참). QFrame은 QComboBox의 popup container다. C++ 안에서 combo를 부모로 하는 `Qt::Popup` 창이라 `topLevelWidgets()`에는 들지만 ② 부모 있음·③ C++가 만듦으로 직접 대상이 아니고, 부모 패널과 함께 지워진다 |
| | | 안 A는 Window·Root·QListWidget·QTabWidget(h2-c 누계의 큰 몫)을 남기므로 B 권고가 맞다 |
| | | ① 숨김: r2 census에서 h2-a·h2-c 상당 묶음은 보이는 최상위가 0이었다. h2-d 두 모듈은 `p3-privacy`로 0이다. h2-b 셋은 재지 않았다. CAND H-2 census가 0 단언으로 확인한다(계획에 있음) |
| 제품 객체를 시험이 지워 다른 행을 깨뜨릴 위험 | **지금 tree에서는 낮다. 규칙 수준의 빈 곳은 PB-QTL2-01** | `c8b9833` 판독 결과는 다음과 같다(설계 §8과 같음). 그래서 B가 지우는 것은 그 모듈 안에서 만들어지고 그 모듈 밖에서 쓰이지 않는 위젯뿐이다 |
| | | 시험의 session 범위 fixture 6개(`test_management_wire_case_space.py:93`, `test_provider_facts_case_space.py:26`, `test_secret_lifetime_case_space.py:111`, `test_management_wire_api.py:105·505`, `test_schema_catalog.py:353`)는 모두 감사 기록기·자료다. 위젯을 만들지 않는다. package 범위 0 |
| | | `src/recoryn/ui`에 모듈 수준 위젯 캐시(`_x = None` 전역, `lru_cache` 등)는 0이다 |
| | | MainWindow 안의 패널은 부모가 있어 대상이 아니다 |
| | | 남는 규칙 수준 위험: 한 모듈에서 만들어 모듈을 건너 쥔 위젯(`config.stash`, 다른 모듈이 import하는 전역)은 B가 그 모듈 끝에 지운다. 뒤 모듈에서는 `RuntimeError`로 크게 드러난다(조용한 손상은 아님) |
| worker thread가 마지막 참조를 놓는 경우의 판독 | **대체로 맞음. 빈 곳은 PB-QTL2-04** | UI의 worker는 `privacy.py:240` ThreadPoolExecutor와 QThreadPool 다섯(`models.py:134`, `main.py:216·239·263`, `ai_bridge.py:367`, 마지막은 `QThreadPool(window)`라 MainWindow의 자식)이다. 설계 W1·W2와 같다. app의 thread(recording writer·sealer, inference parent-watch)는 위젯을 쥐지 않는다(판독) |
| | | 기존 닫힌 MainWindow 삭제에 W3가 없다는 설계 함의도 맞다. `closed()`가 `_inventory_pool`·`_policy_pool`을 `waitForDone`하고(`main.py:1808-1809`), `ai_bridge.close`가 자기 pool을 5 s 기다린다(`:1682`). `_closing is True` 조건이 그 뒤만 고른다 |
| | | GUI thread 선삭제가 "worker thread에서의 파괴"를 닫는다는 논리는 맞다. 그러나 Q1은 자식 QThreadPool만 기다리고 W1(Python executor)은 기다리지 않는다. 그래서 진행 중 W1 작업이 있으면 설계 §2의 "남는 경쟁"이 실제 패널에서 열린다 |
| 경우의 수(입력 분할·조합 분모·독립 oracle) | **틀은 좋다. 행·대응 오류 둘(01·02), 빠진 쌍(04)** | 축 6개, 480칸, 덮기 기준(축 값 전부, (H×T)·(K×V) 성립 쌍)이 명시돼 있다. oracle은 손 literal(무효 수, 주 thread id, 사건 순서, 예외형)과 probe 독립 계산이다. BASE 위험 경로를 subprocess로 도는 것도 적절하다. 다만 쌍 대응표가 "봉인본에 둔다"로 미뤄져 있어 이 검토가 쌍 전부를 확인하지 못했다. 그 표를 봉인 전에 두기를 요청한다 |
| 변이 | **9개 중 2개 대응이 틀렸거나 정의되지 않음(01·02), 빠진 갈래 있음(04)** | MQ2-1·4·5·6·7·8은 대응 행과 기제가 맞다. MQ2-9는 k4 실례가 없으면 동치로 기록한다는 처리가 맞다 |
| H-2 재실행 계획 | **대체로 맞음(관찰 O-1)** | 모듈 집합을 TQL-01 공개 commit에서 다시 세는 것, CAND·BASE 각 4묶음, 묶음 직전 RAM·commit ≥ 6 GB, HEAVY 한 번에 하나, 판정·기록 항목이 판정 r3("full H-2 re-run, worker-thread last-reference case")를 담는다 |

## 2. 발견

### PB-QTL2-01 (S3) — Q2-05의 기대가 규칙 ④·Q2-06과 모순된다

- **사실:**
  - D-1·D-2의 ④는 "그 모듈 **시작** 때 `topLevelWidgets()`에 없던 것"만 후보로 한다.
  - Q2-05는 "앞 모듈에서 만들어 `config.stash`에 둠"이고, 기대는 "앞 모듈 끝에도, 뒤 모듈 끝에도 유효(D-1 집합에 있었음)"다.
  - 그러나 그 위젯은 앞 모듈 **시작** 집합에 없다. 앞 모듈 안에서 만들어졌기 때문이다. 앞 모듈 끝에는 숨김·부모 없음·Python 생성이므로 B의 후보가 되어 지워진다. 그래서 뒤 모듈의 메서드 호출이 `RuntimeError`가 된다.
  - 같은 모양(앞 모듈에서 만들어 뒤 모듈이 씀)인 Q2-06은 반대로 "모듈 끝 뒤 무효, 다음 모듈 접근은 `RuntimeError`"를 기대한다.
- **결과:**
  - Q2-05는 CAND에서 실패할 행이다.
  - MQ2-3(④ 제거)이 Q2-05로 죽는다는 대응도 성립하지 않는다. CAND와 변이가 같은 결과를 낸다.
  - ④가 실제로 지키는 경우(모듈 시작 전부터 있던 숨은 위젯)는 행이 없다.
- **고칠 것(제안):**
  - Q2-05를 ④가 지키는 경우로 바꾼다. 예를 들면 다음 둘이다. 기대는 유효(삭제 0)이고, MQ2-3이 이 행을 죽인다.
    - 수집·import 때 만든 숨은 위젯
    - 앞 모듈에서는 보여서 남았다가 이 모듈에서 숨겨진 위젯
  - 모듈을 건너 쥔 위젯(`config.stash`·전역 import)은 "그 모듈 끝에 지워지고 뒤에서 `RuntimeError`"를 B의 명시적 한계로 적는다. Q2-06이 그 행이다.
  - 지금 tree에 그런 사용이 0이라는 판독(session fixture 6개 모두 감사용)을 근거로 남긴다.

### PB-QTL2-02 (S3) — MQ2-2(② 부모 조건 제거)의 대응 행이 틀렸고, ②를 판별할 행이 없다

- **사실:**
  - MQ2-2는 Q2-04(보이는 창의 popup)가 잡는다고 적었다.
  - 그러나 QComboBox popup container는 C++(`QComboBox` 내부)가 만든다. 그래서 `createdByPython` 거짓이고, ③이 이미 후보에서 뺀다.
  - 따라서 ②를 빼도 popup은 직접 지워지지 않는다. Q2-04와 Q2-03의 "popup 직접 삭제 0회"는 MQ2-2에서도 그대로 통과한다(동치).
- **고칠 것(제안):**
  - ②만으로 걸러지는 대상, 곧 **Python이 만든, 숨은, 부모 있는 최상위 창**을 행으로 둔다.
  - 예: 보이는(또는 모듈 시작부터 있던) 창을 부모로 한 `QDialog(parent)`를 Python에서 만들고 숨긴다.
  - 기대는 유효이고 부모와 함께만 지워진다. MQ2-2는 이것을 직접 지워 행이 실패한다.
  - Q2-03의 popup 문장에는 "③으로도 빠진다"를 적는다.

### PB-QTL2-03 (S3) — 넓힌 삭제에 suite 안 guard가 없다(D-5)

- **사실:**
  - D-5는 영구 회귀를 H-2 census와 scratch probe로만 본다. TQL-01 guard는 판별만 본다.
  - 그래서 넓힌 삭제가 회귀해도(MQ2-1·2·4·5, 예: 규칙이 다시 MainWindow만 지움) CI는 초록이다. P-3 잔여는 시험 실패가 아니기 때문이다.
  - 이것은 TQL-01 r1 검토 S3-6과 판정 r1 S3-6("a regression of the conftest is visible in CI")이 지적한 빈 곳과 같은 모양이다.
- **이유(D-5)의 반박:** "한 시험 파일 안에서 자기 모듈 끝을 관측할 수 없다"는 hook 배선 전체에는 맞다. 그러나 규칙 자체는 한 시험 안에서 볼 수 있다.
- **고칠 것(제안):**
  - 삭제 규칙을 이름 있는 helper(예: `_delete_hidden_top_levels(start_set)`)로 두고, guard 모듈에 행을 더한다.
    - 한 시험이 합성 위젯 다섯을 만든다: 숨은 부모 없는 Python 위젯, 보이는 위젯, Python이 만든 부모 있는 숨은 dialog, 시작 집합에 넣은 숨은 위젯, 자식 pool이 한가한 위젯.
    - helper를 직접 부르고 배달한 뒤, 손 literal로 결과를 단언한다(무효 1·유효 4).
  - hook이 그 helper를 모듈 끝에서 부르는지는 G-01처럼 conftest를 보고 단언한다(이름·호출 존재).
  - 그러면 MQ2-1·2·3·4·5가 CI에서 실패한다.

### PB-QTL2-04 (S3) — 실제 PrivacyPanel + 진행 중 W1 작업과 Q1 시간 초과 갈래가 비어 있다

- **사실 1(h1 × W1 쌍):**
  - P-3의 실제 모양은 자기 연결로 살아 있는(h1) PrivacyPanel(k1)이다. 이 패널이 W1 executor에 일을 맡긴 채 모듈이 끝날 수 있다.
  - 행 집합에는 이 쌍이 없다. Q2-07은 자기 연결 **없는** k2 위젯에 h3다.
  - Q1은 자식 QThreadPool만 기다린다. W1(Python `ThreadPoolExecutor`)은 기다리지 않는다.
  - 그래서 이 경우 CAND(B + Q1)는 진행 중 작업이 있는 패널을 주 thread에서 지운다. 설계 §2가 스스로 적은 "남는 경쟁"(작업이 `emit` 검사를 지난 순간의 삭제)이 바로 이 경우다.
  - 설계는 Q2를 "H-2 census가 한 번이라도 진행 중을 보면" 더한다. 이는 시점에 따른 단일 표본에 기댄 판단이다.
- **사실 2(시간 초과 갈래):**
  - D-2 4는 "`waitForDone(5000)` 시간 초과면 그 후보는 지우지 않고 남긴다"이다.
  - 이 갈래를 보는 행도, "초과해도 지움" 변이도 없다. Q2-09는 200 ms 작업이라 늘 제한 안이다.
- **고칠 것(제안):**
  - 행 추가 하나: k1 실제 PrivacyPanel(h1)이 막힌 backend 작업(Event)을 쥔 채 모듈이 끝나고, 다음 모듈에서 작업을 푼다.
    - CAND 기대를 손으로 적는다: 파괴는 주 thread, 풀린 작업의 `emit`은 `RuntimeError`이고 `privacy.py:297`이 잡음, Qt thread 경고 0
    - BASE는 subprocess다.
  - 행·변이 추가 하나: 자식 pool 작업이 제한보다 오래 막힌 위젯
    - CAND 기대: 유효, 삭제 0, census가 셈
    - 변이 "초과해도 지움"은 subprocess에서 W3 모양을 낸다.
  - Q2 판단 기준을 "BASE·CAND H-2 둘 다 진행 중 0"처럼 두 번 이상의 관측으로 적는다. 또는 제품 지식 없이 "모듈 끝에 주 thread 밖의 `recoryn.ui` 코드가 도는 thread가 있으면 그 모듈의 넓힌 삭제를 건너뛰고 기록" 같은 일반 규칙을 검토한다.

## 3. 관찰(차단 아님)

- **O-1 H-2 BASE 묶음 시간:**
  - BASE는 최상위 위젯이 누적된다(h2-c 끝 6,340).
  - 확장 census가 모듈 끝마다 후보 전체에 `findChildren(QThreadPool)`·활성 수·thread 이름을 재면, TQL-01 실측(h2-c 406 s)에 비용이 더해진다.
  - 설계의 "BASE 4묶음 약 14분" 추정에는 이 비용이 없다. 가벼운 실행(예: BASE `test_consent_scope_ui.py` 단독 + 확장 census)으로 먼저 재고, 넘치면 h2-c를 둘로 나누기를 권한다(L35 묶음 약 10분).
- **O-2 시작 집합의 포인터 재사용:** ④가 C++ 포인터 집합이면, 모듈 안에서 지워진 위젯의 주소를 새 위젯이 다시 쓸 때 그 새 위젯이 후보에서 빠질 수 있다(남김 쪽 오류, census가 셈). wrapper weakref나 생성 순번을 함께 쓰면 닫힌다.
- **O-3 P-3 기록과 설계 표:** 설계 표가 census와 맞는다. P-3 문서의 h2-c 줄에는 `test_content_deletion_slots_ui.py`가 빠져 있다(설계가 더 정확함).
- **O-4 ①의 근거:** h2-b 세 모듈은 보이는 수를 재지 않았다. CAND H-2의 "보이는 최상위 0" 단언이 이를 메운다(계획에 있음).

## 4. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0, 실행 0(읽기와 `git grep`·`git show`만)
- 쓰기는 이 보고서뿐이다.

## 설계 r2 재확인(p9, root 배정 r238, CHANGES_REQUESTED S3 2, 검토자가 쓴 파일) 원문

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 2 — TEST-QT-LIFETIME-02 설계 r2 비작성자 재확인(rcy-claude-p9, root 배정 r238). 작성은 rcy-claude-pa이고, 대상은 `design-r2.md` `a471f84ecc800023`이다. 이 재확인은 최종 승인이 아니다.
- **pB 지적 넷:**
  - PB-QTL2-02(MQ2-2 동치)·03(suite 안 guard)·04(실제 패널 + W1, Q1 시간 초과, Q2 기준)는 닫혔다.
  - PB-QTL2-01(④의 보호 대상)은 Q2-05b·Q2-06·MQ2-3 대응으로 모순이 풀렸다. 다만 보호 대상 정의 하나가 사실과 다르다(**S3-1**).
- **S3-1:** §3.2는 "session·package 범위 fixture"를 ④가 보호하는 경우로 둔다. 그러나 pytest는 그런 fixture를 처음 요청한 시험의 setup에서 만든다. 그 시점은 모듈 시작 집합을 찍은 **뒤**다.
  - 그래서 Qt 모듈이 처음 요청한 session 범위 위젯 fixture는 그 모듈 끝에 B가 지우고, 뒤 모듈은 `RuntimeError`를 받는다.
  - 내 scratch 모형에서 그대로 재현됐다: Qt 모듈만이면 1 failed(`RuntimeError`), 비Qt 모듈이 먼저 요청하면 3 passed.
  - Q2-05a("session 범위 probe fixture가 첫 모듈 전에 만듦")는 만드는 자리를 정하지 않아, 보통의 session fixture로 만들면 CAND에서 실패할 행이다.
- **S3-2:** 설계의 worker 목록에 제품 thread 하나가 빠졌다. §2, §8의 "지금 UI의 thread는 W1 executor와 자식 pool 다섯뿐"이 사실과 다르다.
  - 빠진 것은 `PrivacyBackend`가 만드는 `CredentialService`의 `recoryn-key` executor(`credentials.py:426`)다. 실제 패널의 `key_done` closure(`privacy.py:1717`)를 쥔다.
  - 그 frame은 `recoryn/security` 아래라 규칙 G가 보지 못한다. census의 "privacy 진행 중"(`backend._active`)도 이 작업을 세지 않는다.
  - 판독으로는 안전하다: 주 thread 선삭제 뒤 늦은 `done`의 `RuntimeError`를 `credentials.py:482-483`이 삼킨다. 그러나 행도 측정도 없다.
- **규칙 ①~④·G·Q1과 변이 대응:**
  - 변이 12개 모두 대응하는 probe 행이나 guard 행이 있다. 서로 모순되는 대응은 없다. MQ2-7·8은 probe 행만, MQ2-9는 동치 처리다.
  - 행 셋의 전제를 Qt 사실로 확인했다(PySide6 6.12.0).
    - Q2-09: MQ2-6에서 `destroyed`가 작업 끝보다 앞선다(0.006 s 대 0.302 s).
    - Q2-13: `QDialog(parent)`가 최상위 목록에 들고, ②만이 그것을 거른다.
    - O-2: WeakSet이 wrapper 동일성으로 판정한다.
- **나머지 지정 항목:**
  - 넓힌 삭제의 guard G-02~04는 그 변이들을 CI에서 잡는다.
  - 진행 중 W1 행(Q2-14a·14b)과 Q1 시간 초과 행(Q2-15)은 정의가 맞다.
  - O-1 측정값은 census 파일과 같다.
  - H-2 계획은 L35 묶음 한도 안이다.
- **TQL-01 conftest(내가 쓴 기준)에 대한 사실 진술:** 아홉 항목 모두 맞다(§1.6).

# TEST-QT-LIFETIME-02 설계 r2 재확인(p9)

## 0. 입력(bytes 확인)

| 항목 | sha256 앞 16 | 확인 |
| --- | --- | --- |
| 대상 `design-r2.md` | `a471f84ecc800023` | 배정값과 같음. r1 `design.md` `21ee3cc1…`은 그대로다 |
| pB 검토 `review-pb-r1/report.md` | `411cb629dc36d011` | 배정값과 같음 |
| 판정 `decisions-r1.json` | `69e17ffa…` | design_r2의 다섯 요구(PB-QTL2-01~04, O-1) |
| 기준 conftest(TQL-01 r3 후보) | `ee860aa67eef87b8` | O-1 세 실행의 overlay와 같음. guard `e3db9cb7` |
| pA 도구 | `tools/run.py`(내 TQL-01 runner와 경로 세 줄과 후보 위치만 다름), `probe/census_x.py` | 판독 |
| 제품 판독 | `c8b9833`의 `src/recoryn/ui/{privacy,tasks,models,main,ai_bridge}.py`, `src/recoryn/security/credentials.py` | `git show` |

## 1. 확인 항목

### 1.1 pB 지적 넷과 O-1

| 지적 | 판단 | 근거 |
| --- | --- | --- |
| PB-QTL2-01 ④·Q2-05·Q2-06 모순 | **모순은 풀림. 정의 하나가 틀림(S3-1)** | ④의 보호 대상을 "모듈 시작 때 이미 있던 최상위"로 정의했다(§3.2). Q2-05b(앞 모듈에서 보여서 남고 이 모듈에서 숨김)는 ①·④가 차례로 지키는 행이다. MQ2-3과 MQ2-4가 각각 이 행을 죽인다(판독). Q2-06은 B의 명시적 한계다. 모듈을 건너 쥔 위젯은 지워지고 뒤에서 `RuntimeError`다. 다만 §3.2 보호 1과 Q2-05a는 S3-1 |
| PB-QTL2-02 MQ2-2 동치 | **닫힘** | Q2-13(k5 `QDialog(parent)`)과 G-02 (c)를 더했다. 내 F2: `QDialog(parent)`는 `topLevelWidgets()`에 들고, `parent()`가 있고, `createdByPython`이 참이다. 그래서 ①③④는 통과하고 ②만 거른다. popup 2,699/2,699 "23"은 `o1-ext2` census와 같다 |
| PB-QTL2-03 suite 안 guard | **닫힘** | 이름 있는 helper 둘(D-5)과 guard G-02(규칙 여섯 위젯)·G-03(바쁨 두 갈래)·G-04(배선 AST)를 둔다. G 열 대응은 §1.2와 같고 모순이 없다 |
| PB-QTL2-04 실제 패널 + W1, Q1 초과, Q2 기준 | **닫힘. 빠진 제품 worker 하나(S3-2)** | Q2-14a·14b(실제 `PrivacyBackend.submit`, `reply=panel.work_ready.emit`)·Q2-15·MQ2-10~12를 더했다. Q2는 구조 규칙 G와 57 × 2 기록으로 대신했다. 단일 표본 의존이 없어졌다 |
| O-1 BASE census 비용 | **닫힘** | §1.4 |

### 1.2 규칙 ①~④·G·Q1과 변이 대응

- **D-2 순서는 TQL-01 위에 겹침 없이 끼운 것이다:**
  - 1·2·7·8단계는 TQL-01 r3의 배달, 닫힌 창 삭제, 배달, 수거다.
  - 3~6단계(G → 후보 → Q1 → `deleteLater`)는 닫힌 창 삭제와 둘째 배달 사이에 들어간다.
  - G-04의 순서 단언(`_delete_closed_windows` → `_delete_hidden_top_levels` → `_deliver_deferred_deletes` → `gc.collect`)과 같다.
- **변이와 행의 대응(판독, 일부는 §1.3 사실로 확인):**

  | 변이 | probe 행 | guard | 판단 |
  | --- | --- | --- | --- |
  | MQ2-1 넓힌 삭제 제거 | BASE FAIL 행 8개 | G-04 | 맞음 |
  | MQ2-2 ② 제거 | Q2-13 | G-02 (c) | 맞음(F2) |
  | MQ2-3 ④ 제거 | Q2-05a·05b | G-02 (d) | 맞음. 05a는 S3-1의 구성 조건 아래서만 |
  | MQ2-4 ① 제거 | Q2-04·05b·13(보이는 부모가 지워져 dialog도 지워짐) | G-02 (b) | 맞음 |
  | MQ2-5 뒤 배달 제거 | Q2-01(바깥 hook 시점에 아직 유효) | G-04 | 맞음 |
  | MQ2-6 Q1 제거 | Q2-09 `task_end < destroyed` | G-02 (f) | 맞음. F1: Q1이 없으면 `destroyed`(0.0060 s)가 작업 끝(0.3016 s)보다 앞이고, 주 thread는 소멸자 안에서 0.30 s 기다린다. Q1이 있으면 작업 끝 0.6065 ≤ `destroyed` 0.6074 |
  | MQ2-7 시험마다 / MQ2-8 fixture 정리 전 | Q2-11 | — | 맞음 |
  | MQ2-9 ③ 제거 | Q2-10 또는 동치 기록 | — | 맞음(R-6) |
  | MQ2-10 G 제거 | Q2-14b·08b | G-03 (a) | 맞음 |
  | MQ2-11 G가 기다리지 않음 | Q2-14a | G-03 (b) | 맞음 |
  | MQ2-12 Q1 초과해도 지움 | Q2-15(subprocess 멈춤) | G-02 (f) | 맞음(R-3) |

- **G의 전제(F4):**
  - 막힌 QThreadPool thread의 Python frame(`run`)이 `sys._current_frames()`에 보인다.
  - 한가한 `ThreadPoolExecutor` thread는 `concurrent/futures/thread.py:_worker`와 `threading` frame뿐이다.
  - 제품 W1 `work`는 `privacy.py:279`에, W2 `Task.run`은 `tasks.py:69`에 정의돼 있다. 둘 다 `recoryn/ui` 아래다.
- **G와 Q1의 관계(R-1):** G(3단계)가 Q1(5단계)보다 앞이다.
  - 그래서 `recoryn/ui` 코드를 도는 제품 runnable은 늘 G가 먼저 잡는다. Q1이 홀로 지키는 것은 대기열에 있고 아직 시작하지 않은 runnable과 G 밖 runnable뿐이다.
  - Q2-09·Q2-15의 runnable은 probe 파일(`recoryn/ui` 밖)에 있어야 Q1 행이 된다. "k1 모양"으로 읽히지만 적혀 있지는 않다.

### 1.3 S3-1의 재현과 Qt 사실(가벼움)

- **`runs/qt-facts.json`(`tools/qt_facts.py`, pytest 없음, 제품 코드 없음, PySide6 6.12.0, Python 3.13.1):** F1~F4는 §1.2에 적었다.
  - F3: `WeakSet(app.topLevelWidgets())`에서 지운 위젯의 항목은 사라진다. 새 위젯 64개 가운데 집합에 든 것은 0이다.
  - 다만 같은 주소의 재사용은 이번에 0회라, O-2 장면 자체는 재현하지 못했다. `==`가 동일성이라 재사용돼도 집합에 들지 않는다.
- **`tools/fixture_probe/`(내 모형):** D-1의 시작 집합 시점(TQL-01 freeze 갈래, 시험 setup 전)과 D-2의 규칙 B만 옮겼다. pA 코드는 아직 없다.
  - session 범위 fixture `shared`는 숨은 부모 없는 `QWidget`이다.

  | 실행(`runs/`) | 순서 | 결과 |
  | --- | --- | --- |
  | `fixture-qt-only.log` | Qt 모듈 A → B | **1 failed**: B에서 `RuntimeError: Internal C++ object … already deleted`. A 끝 삭제 1 |
  | `fixture-plain-first.log` | 비Qt 모듈 → A → B | 3 passed. A·B 끝 삭제 0(④ 보호) |

- 두 실행 모두 TEMP의 따로 된 tree에서 빈 `pytest.ini`와 `-p no:cacheprovider`로 돌렸다. tree는 지웠다.

### 1.4 O-1 측정값과 H-2 계획

- **O-1(census 파일과 대조):**

  | 실행 | 내가 읽은 값 | 설계 |
  | --- | --- | --- |
  | `o1-plain` | consent_scope 끝 최상위 3,033, census 0.0608 s | 같음 |
  | `o1-ext` | 확장 0.0606 s, 후보 348 | 같음 |
  | `o1-ext2` | basis_a11y 끝 후보 1(Window), 제외 `23:QFrame` 14. consent_scope 끝 최상위 3,048, 후보 348(PrivacyPanel·QListWidget·QTabWidget), 제외 `23:QFrame` 2,699와 `4:Window` 1, 시작 보호 1. pool 활성·privacy 진행·바쁜 UI thread·다른 thread 모두 0, 확장 0.066 s | 같음 |

  - h2-c 끝 최상위 6,340(TQL-01 `heavy/h2-c/census.json`)에서 확장 비용은 3,048일 때의 두 배쯤일 수 있다. 17모듈이면 약 2.4 s다. 결론(나눌 필요 없음)은 같다.
- **H-2 계획:** L35를 지킨다.
  - 묶음 시간 225 / 33 / 406 / 155 s는 내 TQL-01 HEAVY 기록(`report-addendum-heavy.md`)과 같다. 묶음마다 10분 아래이고, CAND·BASE 각 4묶음, 한 번에 하나다.
  - 모듈 집합은 다시 센다(`c8b9833`에서 57).
  - 판정 항목에 "건너뜀 0"과 "바쁜 UI thread 0"을 더했다.
  - 빠진 기록 하나가 있다: `recoryn-key` 대기 작업(`credentials._pending` 또는 `backend.idle`). S3-2와 같은 뿌리다.

### 1.5 진행 중 W1 작업·Q1 시간 초과 행

- **Q2-14a(W1 짧게):** G가 `work` frame을 보고 기다린 뒤 지운다.
  - 패널은 h1이고, 자식 QThreadPool이 없어 Q1과 무관하다.
  - 작업이 보낸 queued `work_ready`는 패널 파괴 때 Qt가 지운다(판독).
  - BASE FAIL(유효), MQ2-11 → 유효, MQ2-10 → `destroyed < job_end`
- **Q2-14b(W1 길게):** 건너뜀 뒤 다음 모듈 시작 집합에 들어 ④가 보호한다. 풀린 `emit`은 살아 있는 패널에 닿는다. §3.2 대가와 맞다.
- **Q2-15(자식 pool 길게):** 후보마다 건너뛴다. MQ2-12는 소멸자가 다음 모듈까지 막힌 작업을 기다려 멈춘다. 행 정의는 맞다. 시간 제한은 R-3이다.

### 1.6 TQL-01 conftest(r3 `ee860aa6`)에 대한 사실 진술

| 설계의 진술 | 판단 |
| --- | --- |
| 모듈 끝에 닫힌 `MainWindow`만 지운다(§1) | 맞음. `_delete_closed_windows`는 `_closing is True`일 때만 지운다 |
| 시작 집합은 freeze 갈래 `_unfrozen[0] != item.path`에서 찍는다(D-1) | 맞음. 그 갈래는 hookwrapper의 `yield` 앞, 곧 첫 시험의 setup 전이다. 모듈 범위 fixture는 그 뒤에 생기므로 Q2-11이 성립한다. 같은 이유로 S3-1이 생긴다 |
| Qt를 import하지 않는다(`sys.modules`만 봄) | 맞음 |
| 모듈 끝 블록은 모듈 fixture 정리가 끝난 자리다(D-2) | 맞음. `nextitem`이 다른 파일이면 pytest teardown이 그 모듈의 fixture를 먼저 정리한다 |
| 1·2·7·8단계가 지금 conftest의 순서다 | 맞음(배달 → 닫힌 창 삭제 → 배달 → `_unfrozen` 해제 → 수거) |
| 모두 `_watched` 안이다 | 맞음. 한도는 `pyproject.toml:47` `faulthandler_timeout = 600`이다. `exit_on_timeout`은 설정이 없어 dump만 한다(R-3) |
| 바꾸지 않는 것: 판별·시험마다 배달·수거·freeze·session 끝 처리(D-4) | 맞음 |
| G-04는 G-01과 같은 AST 방식이다 | 맞음. G-01은 guard 안에서 따로 AST를 걷는다 |
| runner는 TQL-01 runner의 사본, H-2 시간은 TQL-01 실측이다(§6) | 맞음(§0, §1.4) |

## 2. 발견

### S3-1 — ④의 보호 대상 "session·package 범위 fixture"가 pytest의 지연 생성과 맞지 않는다

- **사실:**
  - D-1은 시작 집합을 그 모듈 첫 시험의 setup **전**에 찍는다.
  - pytest는 session·package 범위 fixture를 그것을 처음 요청한 시험의 setup에서 만든다.
  - 그래서 Qt 모듈 안에서 처음 요청된 session 범위 위젯 fixture는 그 모듈의 시작 집합에 없다. 숨김·부모 없음·Python 생성이면 그 모듈 끝에 지워진다. 같은 fixture를 쓰는 뒤 모듈은 무효 wrapper를 받는다.
  - 내 모형에서 그대로 재현됐다(§1.3): Qt만이면 1 failed(`RuntimeError`), 비Qt 모듈이 먼저 요청하면 3 passed.
- **결과:**
  - §3.2 보호 1은 "모듈 전에 만든 것"이라는 단서가 붙어 글자로는 맞다. 그러나 보통의 session fixture는 그 경우가 아니다. 그런 fixture는 B의 한계(Q2-06 무리)인데 한계 목록에는 `config.stash`·전역만 있다.
  - Q2-05a는 fixture를 만드는 자리를 정하지 않았다. probe 모듈 셋이 보통의 session fixture를 요청하면, CAND에서 첫 모듈 끝에 지워져 행이 실패한다. MQ2-3 대응도 그 경우 성립하지 않는다.
- **고칠 것(제안):**
  1. Q2-05a의 구성을 적는다. 예를 들면 다음 가운데 하나다. 그러면 05a는 ④가 실제로 지키는 경우가 된다.
     - plugin hook(`pytest_collection_finish` 등)이 만든 위젯
     - 첫 Qt 모듈보다 앞선 비Qt 모듈이 먼저 요청한 session fixture
  2. "Qt 모듈 안에서 처음 요청된 session·package 범위 위젯 fixture"를 §3.2 B의 명시적 한계에 더한다.
     - 기대는 그 모듈 끝에 지워지고 뒤 모듈에서 `RuntimeError`다. 원하면 행(Q2-06b)으로 고정한다.
     - 지금 tree에는 그런 fixture가 0이다(session 범위 fixture 6개는 모두 property·unit의 감사 자료, pB 판독, 내 `git grep` 같음).

### S3-2 — worker 목록에서 제품 `recoryn-key` executor가 빠졌다

- **사실:**
  - `PrivacyBackend.__init__`가 `CredentialService(vault, consents=consents)`를 만든다(`privacy.py:236`). key 저장·삭제 명령은 그 서비스의 `ThreadPoolExecutor(thread_name_prefix="recoryn-key")`(`credentials.py:426`)에서 돈다.
  - 패널은 `done=key_done`을 넘긴다. `key_done`(`privacy.py:1717`)은 `self`(패널)를 쥐고 `self.work_ready.emit(...)`을 부른다. 명령이 대기열(`_KeyCommand`)과 실행 중 지역 변수에 있는 동안 이 thread가 패널 closure를 쥔다.
  - 실행 중 frame은 `recoryn/security/credentials.py`의 `_run_target`과 vault 호출이다. `recoryn/ui` frame은 `done`을 부르는 순간에만 생긴다. 그래서 G는 이 작업을 "바쁨"으로 보지 못한다.
  - census의 `privacy_active`(`backend._active`)도 key 명령(`credentials._pending`)을 세지 않는다.
  - 설계 §8의 "지금 UI의 thread는 W1 executor와 자식 pool 다섯뿐이다(판독)"와 §2 W 표는 이 thread를 빠뜨렸다. pB 판독에도 없다.
- **판독상 결과:**
  - CAND에서는 모듈 끝에 진행 중 key 명령이 있어도 패널을 주 thread에서 먼저 지운다. 늦은 `done`의 `RuntimeError`는 `credentials.py:482-483`(`except Exception: pass`)이 삼킨다.
  - 그래서 W1(`privacy.py:296-297`)처럼 G 밖 선삭제 경로로 닫힌다고 읽힌다.
  - 그러나 이것은 제품 worker인데도 행·변이·H-2 기록이 없다. 설계가 실제 UI worker를 덮는다고 한 범위(Q2-14·08b)에 들지 않는다.
- **고칠 것(제안):**
  - §2에 W4(`recoryn-key`)를 더하고, 위 판독(G 밖, 선삭제, `:482` 삼킴)을 적는다. §8 문장을 고친다.
  - 둘 가운데 하나를 고른다.
    - (a) G 밖 제품 경로로 두고 행을 하나 더한다. 실제 PrivacyPanel이 막히는 가짜 vault로 key 변경을 맡긴 채 모듈이 끝나고, 다음 모듈에서 푼다. CAND 기대는 `destroyed` 주 thread, 늦은 `done` 오류는 삼켜짐, Qt thread 경고 0, 파괴 thread는 주 thread다.
    - (b) G의 바쁨 판단에 이 thread를 넣는다(예: `recoryn/security/credentials.py` frame이나 `recoryn-key` 이름).
  - H-2 기록에 `credentials._pending`(또는 `backend.idle`)을 더한다.

## 3. 기록(심각도 없음)

- **R-1(G와 Q1):** §1.2. Q2-09·Q2-15의 runnable이 `recoryn/ui` 밖(probe 파일)이라는 조건을 행에 적으면 좋다.
- **R-2(F1 근거):** PySide6 6.12에서 QWidget은 자식을 지우기 **전에** `destroyed`를 낸다. 그래서 Q2-09의 사건 순서 oracle은 MQ2-6을 판별한다. 다른 Qt 판에서는 순서가 다를 수 있다. 봉인에 판을 적으면 좋다.
- **R-3(대기 한도):**
  - Q1은 후보마다 5 s, G는 모듈마다 5 s다. 합의 상한이 없고 `_watched` 한도는 600 s(dump만)다. 모듈 끝 대기의 합 상한을 두거나 근거를 적으면 좋다.
  - MQ2-12 subprocess는 짧은 `-o faulthandler_timeout`과 `faulthandler_exit_on_timeout`이 있어야 L35 묶음(약 10분) 안에 끝난다.
- **R-4(G-03 접두):** G-03은 접두를 "이 시험 파일의 디렉터리(`tests/ui`)"로 둔다.
  - 전체 suite에서는 다른 `tests/ui` 시험이 남긴 thread가 같은 접두로 잡힐 수 있다. 그러면 (a)의 건너뜀 목록이 늘거나 (b)가 건너뛰어 행이 흔들린다.
  - 접두를 guard 파일 경로로 두면 닫힌다.
  - 경로 비교는 `os.path.normcase` 등으로 정규화하면 좋다.
- **R-5(MainWindow):**
  - 닫힌 MainWindow도 B 후보 조건을 모두 맞춘다. `deleteLater`가 두 번 걸리지만 해는 없다.
  - 닫히지 않은 숨은 MainWindow는 `closed()` 정리 없이 B가 지운다. 지금은 모듈 끝에 0이다(TQL-01 H-2 "열린 유효 창" 0).
  - B에서 MainWindow를 빼거나 H-2 단언에 기댄다고 적으면 좋다.
- **R-6(④는 ③에 기댄다):** C++가 만든 위젯의 wrapper는 부를 때마다 새로 생길 수 있다. 그래서 WeakSet으로는 보호되지 않는다. ③이 그것을 먼저 빼므로 지금은 문제가 없다. MQ2-9의 동치 판단 때 함께 적으면 좋다.
- **R-7(D-1 앱 없음):** 모듈 시작에 앱이 없으면 시작 집합을 빈 집합으로 다시 둔다고 적으면 좋다. 그러지 않으면 앞 모듈의 집합이 남는다.
- **R-8(§5.2 주의 참조):** "G가 건너뛴 위젯을 worker가 마지막으로 놓는 경우는 BASE와 같은 위험(§8)"이라고 하지만 §8에는 그 항목이 없다. §8에 더하면 좋다.
- **R-9(O-1 추적):**
  - `o1-ext` census에는 `rule_b_excluded`가 없다. summary가 22:04:39로 `census_x.py` 파일 시각 22:05:10보다 앞이라, 지금 파일 이전 판으로 돈 것이다.
  - 설계 결론은 지금 판으로 돈 `o1-ext2`에 기댄다. 결론은 같다.
- **R-10(행정):** 머리말 5행은 "재확인은 pB"다. 배정 r238로 p9가 맡았다.

## 4. 실행(가벼움, 한 번에 하나, 시작 직전 RAM 12.0 / 12.1 GB · commit 7.5 / 7.2 GB)

| 실행 | 내용 | 결과 |
| --- | --- | --- |
| `qt-facts` | `tools/qt_facts.py` `42eae86b`, 결과 `runs/qt-facts.json` `d9d35a26` | rc 0, F1~F4 |
| `fixture-qt-only` / `fixture-plain-first` | `tools/fixture_probe/` | 1 failed(`RuntimeError`) / 3 passed |

- suite 실행은 하지 않았다. pA O-1 세 실행은 산출 파일을 읽었다.
- 제품 판독용 임시 파일과 TEMP tree는 지웠다.

## 5. 운영

- **쓰기:** `build/test-qt-lifetime-02/review-p9-r2/` 안에만 썼다: 이 보고, `tools/`, `runs/`
  - pA 설계·도구·실행 산출, pB 검토, TQL-01 후보는 읽기만 했다.
- 하위 에이전트 0, Git 쓰기 0, 자동 메모리 쓰기 0, HEAVY 0
- `git status --short`는 시작 때와 같다(미추적 보류 4건만).

## 설계 r3 재확인(p9, root 배정 r247·r251, CHANGES_REQUESTED S3 1, 검토자가 쓴 파일) 원문

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 1 — TEST-QT-LIFETIME-02 설계 r3 비작성자 재확인(rcy-claude-p9, root 배정 r247·r251). 작성은 rcy-claude-pa이고, 대상은 `design-r3.md` `986e4236ca03417b`이다. 이 재확인은 최종 승인이 아니다.
- **내 r2 지적 S3-2(`recoryn-key`):** 닫혔다. W4 판독, G 접두 `recoryn/security`, census 필드, 행 Q2-16a·16b, 변이 MQ2-13, BASE 측정이 판정 r2 요구를 모두 담는다.
- **내 r2 지적 S3-1(session·package fixture):** 방향(fixture 소유 집합)은 맞다. 그러나 D-1b의 자리에서는 실제 저장소 배치에서 hook이 불리지 않는다(**새 S3-1**).
  - D-1b는 `tests/conftest.py`의 `pytest_fixture_setup` hookwrapper다. pytest 9.2는 session 범위 fixture의 setup hook을 `Session` 노드의 hook proxy로 부른다. 그 proxy는 rootdir(저장소 root, `pyproject.toml`)의 조상이 아닌 conftest를 뺀다. 그래서 `tests/conftest.py`의 그 hook은 session 범위 fixture에 불리지 않는다.
  - pA의 확인 실행(`fm-qt-only.log` 2 passed)은 conftest를 rootdir에 둔 평평한 배치였다. 내 r2 모형도 같은 배치라 이 차이를 드러내지 못했다.
  - pA conftest 그대로 실제 배치(rootdir = root `pyproject.toml`, conftest = `tests/conftest.py`)로 옮기면 **1 failed(`RuntimeError`)**다. 고치기 전과 같다.
  - 같은 hook을 `pytest_configure`에서 등록한 plugin 객체로 두면 2 passed다.
- **r2 기록 R-1~R-10:** 모두 처리됐다(§1.2).
- **나머지 정의와 대응:** 규칙 ①~⑤, 예산 10 s, 행 22개, 변이 15개(8 + 7 묶음)의 대응에서 모순을 찾지 못했다. 분모 3,024는 계산이 맞다.
- **사실 진술:** TQL-01 conftest·guard는 main `5a18f79`에서 `ee860aa6`·`e3db9cb7`로 설계 기준과 같다. 인용한 제품 6파일도 `c8b9833`과 main이 같다.

# TEST-QT-LIFETIME-02 설계 r3 재확인(p9)

## 0. 입력(bytes 확인)

| 항목 | sha256 앞 16 | 확인 |
| --- | --- | --- |
| 대상 `design-r3.md` | `986e4236ca03417b` | 배정값과 같음. r2 `a471f84e…`, r1 `21ee3cc1…`은 그대로다 |
| 판정 `decisions-r2.json` | 읽음 | S3-1: ④가 session·package 위젯 fixture를 명시적으로 지키고, Q2-05a 생성 자리를 정하고, 검토자 모형(Qt 모듈만 요청)으로 보인다. S3-2: W4를 worker 목록·G·census에, 행 또는 측정 |
| 내 r2 재확인 | `7318683598522fa3` | 근거 |
| pA 모형 `probe/fixture_model/conftest.py` | `be15993c44facb7c` | 시험 셋은 내 r2 `fixture_probe/` 그대로다(hash 같음) |
| pA 측정 `runs/r3-keys` | census 판독 | 설계 §6.1 표와 같음(§1.3) |
| 기준 | main `5a18f79`: `tests/conftest.py` `ee860aa67eef87b8`, guard `e3db9cb7fd2b9209` | 설계 §0의 TQL-01 r3 후보와 bytes가 같다 |
| 제품 판독 | main `5a18f79` | `ui/{privacy,tasks,models,main,ai_bridge}.py`, `security/credentials.py`의 blob이 `c8b9833`과 같다. 설계 인용 줄은 그대로 유효하다 |

## 1. 확인 항목

### 1.1 내 r2 S3-1·S3-2

| 지적 | 판단 | 근거 |
| --- | --- | --- |
| S3-1 fixture 지연 생성 | **방향은 맞음. 자리 오류(새 S3-1)** | fixture 소유 집합(§3.2)과 B의 남은 한계(setup 뒤 fixture 객체로 나중에 만든 위젯)는 맞게 정의됐다. Q2-05a의 생성 자리("Qt probe 모듈 A가 처음 요청하는 session fixture")와 Q2-05c(plugin)도 정했다. MQ2-3a·3b는 둘로 나뉘었다. 그러나 D-1b hook이 실제 배치에서 불리지 않는다(§2) |
| S3-2 `recoryn-key` | **닫힘** | §1.3 |

### 1.2 r2 기록 R-1~R-10

| 기록 | r3 처리 | 판단 |
| --- | --- | --- |
| R-1 Q2-09·15 runnable 위치 | 행과 §5.2 주에 "probe 파일 안, G 밖, Q1이 지킴" | 맞음 |
| R-2 Qt 판 | §0·§8에 PySide6 6.12.0 | 맞음 |
| R-3 대기 합 | 모듈 끝 예산 10 s(G ≤ 5 s, Q1은 남은 몫, 다하면 활성 pool 후보만 건너뜀). MQ2-12는 `faulthandler_timeout=20`·`exit_on_timeout`. TQL-01 `_watched`가 두 ini를 읽으므로 `-o`가 듣는다 | 맞음 |
| R-4 G-03 접두 | guard 파일 경로 자체(`normcase`) | 맞음 |
| R-5 숨은 열린 MainWindow | ⑤로 B에서 뺀다. Q2-17, MQ2-14, G-02 (h). 닫힌 창의 이중 `deleteLater`도 함께 없어진다 | 맞음(기록 R-5) |
| R-6 ④는 ③에 기댐 | §3.2 | 맞음 |
| R-7 앱 없는 모듈 시작 | D-1 빈 `WeakSet()` | 맞음 |
| R-8 §8 참조 | §8에 더함 | 맞음 |
| R-9 `o1-ext` 판 | §6.1 | 맞음 |
| R-10 재확인자 | 머리말 | 맞음 |

### 1.3 S3-2 닫힘의 근거

- **W4 판독(main 판독과 대조):**
  - executor `credentials.py:425-427`, 생성 `privacy.py:236`, `key_done` `privacy.py:1717`, `_run_target` `:434-483`
  - `_pending -= 1`은 `:473`이다. `done` 호출(`:479`) 앞이다.
  - 따라서 "`_pending == 0`이어도 `done`이 돌 수 있다. 그 구간은 `key_done` frame이라 G가 본다"는 설계 §2·§8 진술이 맞다.
- **G 접두:** `recoryn/security` 아래 thread를 만드는 곳은 `credentials.py:425` 하나다(main `git grep`). 한가한 executor thread는 `concurrent/futures` frame뿐이다(내 r2 F4). 그래서 거짓 양성 원천이 새로 생기지 않는다.
- **행·변이:**
  - Q2-16a(300 ms, G가 기다린 뒤 지움, `key_end < destroyed`)·Q2-16b(다음 모듈까지, 건너뜀 `("busy-ui", "recoryn-key…", "security")`)
  - MQ2-13(접두에서 security 제거)은 16b에서 건너뜀·유효 기대를 깨고, 16a에서 순서 기대를 깬다(판독).
  - 늦은 `done`의 `RuntimeError`는 `:482-483`이 삼킨다. 둘째 안전 장치로 적혀 있다.
- **측정 `r3-keys`:** census를 직접 읽었다.
  - 206 passed, 세 모듈 끝 모두 `recoryn-key` thread 0, `_pending`·`_reads`·`_requests` 0, 패키지별 바쁜 thread 없음, 확장 0.006~0.027 s
  - 세 모듈은 실제로 key 변경 경로를 쓴다(`try_enqueue_key_change`·`"save"` 등 grep 2·13·15건).

### 1.4 정의·대응의 일관성

- **분모:** 6 × 2 × 3 × 6 × 7 × 2 = 3,024칸이다. 행 22개(r2 18 + 05c·16a·16b·17)와 변이 15개를 셌다.
  - 변이 묶음 8 + 7은 각각 L35 묶음 10 이하다.
- **H × T 표:** h6은 실제 패널이라 늘 h1과 함께 나온다(16a·16b). h6만 있는 모양은 §8의 "G가 건너뛴 위젯을 worker가 마지막으로 놓음"이다. W2의 08b와 같은 처리로, CAND에서 만들지 않는다. 일관된다.
- **G-02 여덟 위젯:** 지운 수 2, 무효 {a, e}, 유효 {b, c, d, f, g, h}는 규칙 ①~⑤와 Q1 예산 0.05 s에서 나오는 값이다(판독).
- **변이와 guard:**
  - MQ2-3b는 G-02 (g)·G-05로 CI에서 잡는다.
  - MQ2-14는 G-02 (h)로 잡는다.
  - MQ2-13은 G-03 (c), 곧 상수 단언으로 잡는다.

## 2. 발견

### S3-1 — D-1b(`tests/conftest.py`의 `pytest_fixture_setup`)는 session 범위 fixture에 불리지 않는다

- **사실(pytest 9.2.0 소스, 이 PC venv):**
  - `FixtureDef.execute`는 `ihook = request.node.ihook`으로 `pytest_fixture_setup`을 부른다(`_pytest/fixtures.py:1297`).
  - session 범위면 `request.node`는 `node.getparent(Session)`이다(`:183-184`).
  - `Session.ihook`은 `gethookproxy(session.path)`다. 그 경로의 conftest 목록에 없는 conftest 모듈을 빼는 `FSHookProxy`를 쓴다(`_pytest/main.py:734-748`).
  - 저장소의 rootdir는 root(`pyproject.toml`의 `[tool.pytest.ini_options]`)다. conftest는 `tests/conftest.py`(와 하위 셋)뿐이고 root `conftest.py`는 없다. 그래서 `tests/conftest.py`의 `pytest_fixture_setup`은 session 범위 fixture의 setup에 불리지 않는다.
  - 저장소에는 `tests/**/__init__.py`도 없다. package 범위도 Package 노드가 없어 같은 처지로 읽힌다(판독, 실행 안 함).
- **재현(내 scratch, pA conftest `be15993c` 그대로, 시험 셋 같음):**

  | 실행(`runs/`) | 배치 | 결과 |
  | --- | --- | --- |
  | `layout-pa-layout.log` | pA와 같음: rootdir에 `pytest.ini`와 conftest | 2 passed, `shared(session) owns 1` |
  | `layout-real-layout.log` | 저장소와 같음: root `pyproject.toml`, `tests/conftest.py`, `tests/test_qt_*.py` | **1 failed**: B에서 `RuntimeError: libshiboken: Internal C++ object … already deleted`. `owns` 줄 없음(hook 안 불림), A 끝 삭제 1 |
  | `layout-real-layout-registered.log` | 저장소와 같음, 같은 hook을 `pytest_configure`에서 `config.pluginmanager.register(...)`한 객체로 둠(`tools/layout_probe/conftest_registered.py` `04a4f35a`) | 2 passed, `owns 1` |

- **결과:**
  - 설계대로 구현하면 fixture 소유 집합이 늘 빈다. Qt 모듈이 처음 요청한 session 범위 위젯 fixture는 r2와 똑같이 지워진다.
  - Q2-05a(CAND 기대 유효)는 실제 배치의 probe tree에서 실패한다.
  - G-05(실제 hook으로 등록 단언)는 이것을 CI에서 드러낸다. 그러나 G-04의 AST 단언("hookwrapper가 있고 더한다")은 hook이 불리지 않아도 통과한다.
  - 지금 tree에는 그런 fixture가 0이라 실제 손상은 없다. 그래서 심각도는 S3다.
- **고칠 것(제안):**
  - fixture 소유 등록을 경로에 매이지 않는 plugin 객체로 둔다. 예를 들면 `tests/conftest.py`의 `pytest_configure`에서 `config.pluginmanager.register(_FixtureOwner(), "tql02-fixture-owner")`(위 셋째 실행)다.
  - 다른 방법은 시험 단위 `pytest_runtest_setup` hookwrapper(경로 의존 없음)에서 setup 전후 차이를 잡고, 범위로 나누는 것이다.
  - Q2-05a·G-05 확인은 저장소와 같은 배치(rootdir = root, conftest = `tests/conftest.py`)에서 돌린다. §6.1의 모형 결과는 배치를 적어 다시 낸다.
  - G-04에 등록 호출의 존재를 더한다.

## 3. 기록(심각도 없음)

- **R-1(D-1b 조건 시점):** "`sys.modules`에 `PySide6.QtWidgets`가 있으면 setup 전에 찍는다"는 setup 전에 판단한다.
  - 그래서 fixture 본문이 처음 Qt를 import하는 경우에는 등록이 빠진다.
  - pA 모형처럼 조건 없이 찍고(없으면 빈 집합) yield 뒤에 판단하면 닫힌다. 지금 tree는 Qt 시험 모듈이 수집 때 Qt를 import하므로 영향이 없다.
- **R-2(worker 목록의 "넷"):** §2는 "지금 UI가 만드는 worker thread는 넷"이라고 한다. 그러나 `ai_bridge._service`(`ai_bridge.py:494`)가 만드는 `AIService`의 `BoundedRunner` thread `recoryn-ai-*`(`app/ai.py:142`, `jobs/runner.py:135`)가 빠졌다. 그 서비스의 `ResourceScheduler` reaper(`models/resources.py:985`)도 빠졌다.
  - 둘 다 MainWindow의 ai_bridge 소유다. ⑤가 MainWindow를 빼고, 닫힌 창은 `closed()` → `ai_bridge.close()`가 정리한다. 그래서 넓힌 삭제와 새로 얽히지 않는다(판독).
  - 문장만 고치면 된다.
- **R-3(§0 기준 줄):** BASE를 "tree `c8b9833`"로 적는다. 구현 기준은 main `5a18f79`(TQL-01 공개)다. 인용 파일은 둘 사이에 같아(§0) 판독은 그대로다.
- **R-4(G-02 (h)):** ⑤는 `recoryn.ui.main.MainWindow` isinstance다. 그래서 guard 시험이 실제 MainWindow를 만들어야 한다(Library 등 준비, 시험 끝 `close()`). 준비 비용과 정리 경로를 봉인 때 적으면 좋다.
- **R-5(Q2-16b 수신):** "다음 모듈에서 `done`이 살아 있는 패널에 닿음(`work_ready` 수신 1)"은 worker thread에서 보낸 queued 신호다. 그래서 주 thread가 그 모듈에서 event를 처리해야 보인다. probe가 처리 자리를 정하면 좋다.

## 4. 실행(가벼움, 한 번에 하나)

| 실행 | 결과 | 시작 직전 RAM / commit |
| --- | --- | --- |
| `layout-pa-layout` | 2 passed(0.51 s) | **7.30 / 2.39 GB** |
| `layout-real-layout` | 1 failed(0.39 s) | 같은 묶음 |
| `layout-real-layout-registered` | 2 passed(0.32 s) | 같은 묶음 |

- **L35 이탈:** 세 실행은 한 명령으로 돌았다. 시작 직전 값을 출력했지만, commit 2.39 GB가 배정의 6 GB 기준 아래인데도 막지 않았다(L34 2 GB는 넘음).
  - 각 실행은 시험 둘~셋, 1초 미만이었다. 그 뒤로는 실행하지 않았다.
- 각 실행은 TEMP의 따로 된 tree에서 `-p no:cacheprovider`, offscreen으로 돌렸다. tree는 지웠다.
- 도구는 `tools/layout_probe/`에 있다.
  - `conftest_pa.py`는 pA 모형 사본이다(`be15993c`).
  - `conftest_registered.py`(`04a4f35a`)는 pA 모형에서 `pytest_fixture_setup` 정의만 등록 plugin으로 감싼 것이다.
  - 시험 셋은 내 r2와 같다.
- suite 실행은 없었다.

## 5. 운영

- **쓰기:** `build/test-qt-lifetime-02/review-p9-r3/` 안에만 썼다: 이 보고, `tools/layout_probe/`, `runs/layout-*.log`
  - pA 설계·probe·모형·실행 산출은 읽기만 했다.
- 하위 에이전트 0, Git 쓰기 0, 자동 메모리 쓰기 0, HEAVY 0

## 구현 코드 검토 r1(root 하위 검토자, CHANGES_REQUESTED S3 3, root가 저장한 사본) 원문

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 3

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·지적·수치는 반환 본문 그대로이고 §1 판독 서술은 요지만 옮겼다. 증거는 같은 폴더의 `runs/`, `tools/`, `base42/`다. root 판정은 `build/test-qt-lifetime-02/decisions-r4.json`이다.

# TEST-QT-LIFETIME-02 구현 코드 검토 r1(D06 비작성자, 작성 rcy-claude-p9, 최종 승인 아님)

## 0. 입력

- 후보 `tests/conftest.py` `377864d669da0ff3`, `tests/ui/test_qt_lifetime_guard_ui.py` `a5be8ec1126eb928`, `candidate.diff` `961eabf3d0fe74c1`(+386/−3), 제품 bytes 0. main `42e23f41`의 두 파일은 작성 기준 `b14bf09a`와 blob이 같다. 설계 `design-r3.md` `986e4236`, 봉인 `case-space.md` `87debbc7`. Python 3.13.1, pytest 9.2.0, PySide6 6.12.0.

## 1. 확인

- **규칙 B·Q1·G·fixture 소유:** 설계 r3와 판정 r3대로 구현됐다. 삭제는 주 thread에서 일어나고(H-2 destroyed 886 모두 주 thread), Q1 예산 상한은 약 10 s + poll 한 번, `waitForDone(-1)`은 나올 수 없다. session fixture 위젯은 plugin이 보호한다. 진행 중 W1 작업(Q2-14a·14b)과 W4 `recoryn-key` executor(Q2-16a·16b, MQ2-13)를 G가 본다.
- **잔여 위험(결함 아님):** 대기열에만 있고 아직 시작하지 않은 작업, G가 본 뒤 배달 전에 시작한 작업은 G가 못 본다. BASE H-2 census 59 모듈 끝에서 관련 계수는 모두 0. Q1은 QThreadPool만 보고 실행 중 `QThread` 자식은 `src`·`tests`에 0.
- **plugin hook:** pytest 9.2.0 source상 Session의 `gethookproxy`가 rootdir 조상이 아닌 conftest 모듈 hook을 빼고, `register`한 객체는 빠지지 않는다. 축소 배치 모형에서 conftest hook은 module fixture만, plugin은 session fixture 둘을 모두 보았다. 실제 배치에서 05a 통과.
- **행·변이:** p-main 47/47 ×3, p-risk 6/6 ×2, 변이 15 판정이 junit과 하나하나 같다. MQ2-6은 Q2-09 혼자서도 죽인다(검토자 보강 실행).
- **TQL-01 보존:** conftest 최상위 27 중 24, guard 27 중 24가 `ast.dump`까지 같고 protocol의 main 문장 11개가 후보 안에서 같은 순서 부분열. TQL-01 3행 LF·CRLF 통과.
- **H-2:** 후보 8,793, BASE 8,786(차이 7은 새 guard 행), 조건(시작 직전 RAM·commit, 다른 pytest 0) 충족, census 59/59, Fatal 0.

## 2. 재실행(main 42e23f41 + 후보 두 파일, 출처 단언 INSIDE=True)

| 실행 | 결과 |
|---|---|
| guard + consent_scope + privacy LF | 320 passed, 67.9 s |
| guard CRLF | 10 passed |
| 후보 + R-M1 / R-M2 | 각 10 passed(빈칸 확인) |
| Q2-09 후보 / MQ2-6 | 2 passed / 1 failed |
| 축소 배치 모형 | 2 passed |

## 3. 지적

- **S3-1:** G-04가 모듈 끝 호출의 keyword 인자(`busy=`·`budget_s=`·`busy_wait_s=`)를 고정하지 않아 G를 끄는 배선 회귀 `busy=lambda: []`(R-M1)가 guard 10/10을 통과한다. 04에서 keyword들을 손 literal로 단언한다.
- **S3-2:** 실제 디렉터리 접두로 `_busy_threads`를 도는 suite 행이 없어 `startswith` 분기를 지운 회귀(R-M2)가 통과한다. `compile(...)`로 `recoryn/ui`·`recoryn/security` 경로 이름을 가진 합성 함수를 이름 있는 thread에서 막고 `_busy_threads` 결과를 단언한다(파일 생성 없음).
- **S3-3:** 보고 §4의 destroyed−삭제 차이 10은 "9 + guard session 위젯 1"이다(기록 수정).
- 참고: N-1 MQ2-9에 `QTipLabel` 행 추가는 싸다. N-2 MQ2-14에서 `finally`의 `window.close()` RuntimeError가 assert diff를 가린다. N-3 02_rule의 1 s Timer는 `release.cancel()`로 줄일 수 있다.

## 4. 운영

- 저장소·Git 쓰기 0, `build/` 재귀 grep 0, 쓰기는 이 폴더뿐(scratch tree 지움).

## 구현 r2 재확인(같은 root 하위 검토자, CHANGES_REQUESTED S3 1, root가 저장한 사본) 원문

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 1

> root 저장 메모: 하위 재확인자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·지적·수치는 반환 본문 그대로이고 §1 서술은 요지만 옮겼다. 증거는 같은 폴더의 `tools/`(ast_cmp `dc5923bb`, rrun `69a1c86c`, driver `819dac1d`), `probe/`, `runs/`다. root 판정은 `build/test-qt-lifetime-02/decisions-r5.json`이다.

# TEST-QT-LIFETIME-02 구현 r2 재확인(D06, 작성 rcy-claude-p9, 최종 승인 아님)

## 0. 입력

- `impl/r2/report.md` `98900ad6`, guard r2 `d8cdddaf`(r1 `a5be8ec1`), conftest `377864d6`(r1과 같음), `candidate.diff` `512bdbe8`, 부록 r2 `2d59c6a5`(봉인 07:54:02Z), r1 검토 `fbb46a61`. 기준 main `42e23f41`. Python 3.13.1, pytest 9.2.0, PySide6 6.12.0.

## 1. 확인

- S3-1 닫힘: 04가 keyword 전체를 손 literal로 고정. R-M1 직접 적용 → 04만 실패(KILLED). 검토자 변이 `xm-wait0` → 04만 실패.
- S3-2 닫힘: R-M2 직접 적용 → 03d만 실패(KILLED). oracle 독립(기대 손 literal, 합성 경로는 `recoryn.__file__`에서, 시험 대상 입력은 `_BUSY_PREFIXES`뿐). 음성 대조 실효(`xm-pkgroot` → 03d만 실패), `xm-topframe` → 03a·03d 실패. 파일 생성 0. CI 방식 coverage 경고 0.
- S3-3 사실: census 재계산으로 10 = 9(이미 걸린 deleteLater, BASE에서도 같은 수) + 1(`qtl2-session`, session finalizer). 9개가 시험이 건 것인지 Qt가 건 것인지는 census로 구분 불가.
- N-1~N-3 반영(MQ2-9 → 02c만, MQ2-14 → 02만 실패, 메시지는 단언 diff).
- 약화 0: 정의 26 같음(02_rule·04_wiring 바뀜, 02c·03d 더함, 삭제 0), r1 단언 26개가 r2 32개 안에 같은 순서로 부분열, TQL-01 정의 14개 main과 같음, conftest r1과 같음, CR 0, ruff 통과, diff 왕복 같음.

## 2. 재실행(L34, 합계 124 s)

| 실행 | 결과 |
|---|---|
| guard LF / CRLF | 12 passed / 12 passed |
| smoke LF(live_ui 10 + cost_cap_ui 56 + guard 12) | 78 passed |
| R-M1 / R-M2 / MQ2-9 / MQ2-14 | 04 / 03d / 02c / 02만 실패 |
| 검토자 변이 xm-wait0 / xm-topframe / xm-pkgroot | 04 / 03a+03d / 03d만 실패 |

## 3. 지적

- **S3-R2-1(새):** 02c가 자기 tooltip label을 시험 뒤에도 남긴다. 봉인 부록 02c 기대는 "시험 끝에 label 정리"인데 행이 `tip.hide()`로 먼저 숨겨 `finally`의 `QToolTip.hideText()`가 효과가 없다(probe: 다음 모듈에서도 `qtl2-02c` 생존, `deleteLater()` + 배달이면 0). 영향 낮음(규칙 ③ 제외, 다른 시험 tooltip 사용 0, QTipLabel은 앱 전역 event filter라 다른 시험 시점에 닫힘). 수정: `finally`에서 `if shiboken6.isValid(tip): tip.deleteLater()` 뒤 `deliver()`, 가능하면 끝난 뒤 QTipLabel 0개 단언, 행 기대는 그대로.
- N-R2-1(기록): P-1 원인 서술("label 재사용")은 근거가 없다(guard 앞 행과 main src·tests의 QToolTip 사용 0). 지워진 MainWindow 대기 콜백(`main.py:826`, `:1398`)이 새 label의 전역 filter에 닿았다는 읽기가 더 맞다(추정). 기록·주석 정정 권고.
- N-R2-2(선택): `_END_BUDGET_S = 10.0`, `_BUSY_WAIT_S = 5.0` 값을 고정하는 행이 없다(손 literal 2줄).
- N-R2-3(정보): 디렉터리 source coverage에서만 합성 파일 경고 3개(CI 방식 영향 없음).
- N-R2-4(기록): `runs.log`·`runs.sh`에 최종 실행(`g2b-*`, `mu2b-*`)이 빠졌다.

## 4. 운영

- 쓰기는 `review-root-r2/` 안뿐, tree·TEMP 삭제. 실수: 읽기 전용 `git status --short --ignored`가 `build/`를 약 120 s 훑어 중지(쓰기 0).

## 구현 r3 짧은 재확인(같은 root 하위 검토자, ACCEPTABLE S3 0, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 재확인자(R1·R2와 같은 검토자)의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·수치는 반환 본문 그대로이고 §1 서술은 요지만 옮겼다. 증거는 같은 폴더의 `tools/`(rrun `1012fd4d`, ast_cmp `98efcd18`, driver `819dac1d`), `probe/`, `runs/`다. root 판정은 `build/test-qt-lifetime-02/decisions-r6.json`이다.

# TEST-QT-LIFETIME-02 구현 r3 짧은 재확인(D06, 작성 rcy-claude-p9, 최종 승인 아님)

## 0. 입력

- `impl/r3/report.md` `41723b9b`, guard `fb049177`(r2 `d8cdddaf`), conftest `377864d6`(r1 후보와 같음), `candidate.diff` `881598e0`, 부록 r3 `03ee2309`(09:17:17Z)·r3b `ca7057eb`(09:18:41Z), 판정 r5, 기준 main `42e23f41`.

## 1. 확인

- S3-R2-1 닫힘: 02c `finally`가 자기 label을 `isValid` → `deleteLater` → `deliver`로 지우고 `assert left == []`. 행 기대(`(0, [])`, `isValid(tip)`)는 글자 그대로. 검토자 tip probe가 다음 모듈에서 `QTL2R-TIPS=[]`(r2에서는 1개 남음). 작성자 R-M5(삭제 두 줄 제거)는 02c와 다음 모듈 탐침이 잡는다.
- N-R2-1 반영(주석·기록 정정, 대기 콜백 원인은 추정으로 표시).
- N-R2-2 반영: 03e가 `(10.0, 5.0)` 손 literal 고정, 검토자 값 변이 `xm3-budget`(10.5)·`xm3-wait`(9.0) 모두 03e만 실패(KILLED).
- N-R2-4 완결: runs.sh 14 명령, runs.log 14줄, 폴더 14개 집합 같음.
- 약화 없음: 정의 같음 29·바뀜 1(02c)·더함 1(03e)·삭제 0, 단언 32 → 34(r2 전체가 같은 순서로 부분열), TQL-01 14개 main과 같음, conftest r1과 같음, CR 0, ruff 통과, diff 왕복 같음.

## 2. 재실행(L34, 약 32 s)

| 실행 | 결과 |
|---|---|
| guard LF / CRLF | 13 passed / 13 passed |
| tip probe | 14 passed, 남은 label 0 |
| cleanup probe | 1 passed |
| 값 변이 둘 | 각각 03e만 실패 |

## 3. 운영

- 쓰기는 `review-root-r3/` 안뿐. 모든 git 명령에 `--no-optional-locks`, `--ignored` 미사용, `.git/index.lock` 없음(두 번 확인).
