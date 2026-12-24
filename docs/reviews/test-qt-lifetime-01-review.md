# TEST-QT-LIFETIME-01 시험이 남긴 Qt 객체의 GUI thread 정리 검토

이 문서는 비작성자 검토 세 개를 바이트 그대로 싣는다(세 원문 모두 LF). 셋 모두 검토자가 직접 쓴 파일이고, root가 저장한 사본은 없다(셋 모두 'root 저장 메모'가 없다). 첫째는 root 하위 검토자(이 단위의 작성자가 아닌 subagent)가 쓴 r1 검토 `build/test-qt-lifetime-01/review-root-r1/review.md`이다. 둘째와 셋째는 rcy-claude-pb가 쓴 r2·r3 재확인 `build/test-qt-lifetime-01/review-pb-r2/report.md`, `build/test-qt-lifetime-01/review-pb-r3/report.md`다. 실린 bytes는 판정 r1·r2·r4가 입력으로 적은 sha(`b5408293…`, `90b3378f…`, `918199d4…`)와 같고, 판정 뒤에 고치지 않았다. 배경 분석 `build/def-privacy-gc-abort/report.md`는 root가 하위 분석가의 반환 본문을 저장한 사본이라 첫머리에 그 메모가 있다. 이 문서는 분석을 싣지 않고 아래 증거 목록에 sha로만 적는다.

CI core job의 native abort(판정 `build/def-privacy-gc-abort/decision-r1.json`이 적은 `c8b9833` Python 3.11 abort)를 root 분석은 시험 하네스의 Qt 객체 수명 문제로 읽었다. 시험이 Python 소유 Qt 위젯 트리를 순환 참조 안에 남긴다(예: gsp03a TR 행의 `env.dialog.during = lambda: env…`). teardown의 `deleteLater()`는 최상위 `processEvents()`에서 처리되지 않아 C++ 트리가 남는다. 나중의 할당이 부른 순환 GC가 그 트리를 뒤 시험의 임의 시점에, 때로는 GUI가 아닌 thread에서 파괴하는 순간 process가 abort한다. 분석의 재현(`7795855` 사본, gsp03a 단독)은 `gc.set_threshold(50,2,2)`에서 7회 중 1회 CI와 같은 서명으로 abort했다. 분석 판정은 이를 S3 시험 하네스 Qt 객체 수명 문제로 분류했다. 제품 결함은 찾지 못했고 공개 차단이 아니다. 이 단위는 시험만 바꾼다. 제품 bytes는 0이다.

작성은 rcy-claude-p9다(root 배정 r214 2번, r2 r221, r3 r224). 새 root `tests/conftest.py`의 `pytest_runtest_protocol` hookwrapper가 Qt 모듈의 시험에만 작동한다. Qt 모듈은 소스의 구문 트리에 `PySide6`·`shiboken6`·`recoryn.ui`(하위 포함)의 import 문, `from recoryn import ui`, 또는 그런 이름의 `importorskip`·`import_module`·`__import__` 호출이 있는 시험 모듈이다. r2가 검토 S3-1에 따라 정규식을 AST로 바꿨다. 문자열 안의 import는 import가 아니고, parse 실패는 Qt로 본다. hook은 Qt를 스스로 import하지 않고 `sys.modules`만 본다. Qt 시험의 protocol(teardown 포함)이 끝날 때마다 hook은 세 가지를 한다. 첫째, 지연 삭제를 배달한다(`sendPostedEvents(None, DeferredDelete)`). 둘째, 모듈의 마지막 시험이면 `_closing`이 참인 닫힌 MainWindow마다 `deleteLater()`를 부르고 다시 배달한다. C++ 신호 연결이 창 자신의 closure를 쥐어, 닫힌 창과 그 PrivacyPanel 타이머가 끝까지 살기 때문이다. 셋째, 이 thread(GUI thread)에서 `gc.collect()`를 한다. 수거 비용은 Qt 모듈마다 첫 시험 전에 `gc.collect()`와 `gc.freeze()`를 해, 수거가 그 모듈의 객체만 보게 해서 줄였다. freeze는 첫 Qt 모듈부터 session 끝까지 이어지므로, 그 뒤의 비Qt 시험도 얼린 heap 위에서 돈다. 첫 Qt 모듈 전의 시험만 그대로다(검토 S3-3, conftest docstring). 정리 구간과 모듈 시작의 수거는 ini `faulthandler_timeout`(부모 `pyproject.toml` 600)으로 `faulthandler.dump_traceback_later`를 걸어 감싼다. pytest 자신의 faulthandler wrapper가 가장 안쪽이라 hook 정리가 그 시한 밖에서 돌았기 때문이다(검토 S3-5). session 끝(`pytest_sessionfinish`)에는 얼린 것이 있으면 unfreeze, 배달, 수거를 한 뒤 `collect_unraisable(session.config)`를 부른다. 그래서 그 수거의 finalizer 경고가 pytest 요약 전에 warnings summary로 간다(검토 S3-4, 시험 귀속은 없다). 경고가 오류일 때(`-W error`) 그 호출이 던지는 예외는 hook 안에 가둔다. pytest 요약 안의 'TEST-QT-LIFETIME-01: session-end finalizer errors' 절에 traceback으로 찍고(terminal reporter가 없으면 `pytest_unconfigure`에서 `sys.__stderr__`로), 통과였던 종료 상태를 `TESTS_FAILED`로 바꾼다. r2는 이 예외를 hook 밖으로 내보내 pytest 요약 전체와 무관한 실패의 내용을 잃었다(재확인 r2 PB-QTL-R2-02, r3가 고침). CI 플래그(`-W error::ResourceWarning`)에서는 이 갈래가 생기지 않는다.

시험 편집 셋은 r1 bytes 그대로다. T-1(`test_gsp03a_transcript_export_ui.py`)은 `Env.close()`와 `real` fixture의 `finally`에서 `dialog.during = None`으로 알려진 순환을 끊는다. T-2(`test_desktop_ui.py`)는 QT-S3 행에 `request.addfinalizer`를 더해, monkeypatch 전에 잡은 `real_remove`로 그 창의 전원 필터를 제거한다. 종료가 실패한 채 파괴된 창(QT-S3-07·08)이 필터를 남겼기 때문이다. T-3(`test_deletion_history_authority.py`, 추록 A-1)은 GS11-X-POWER의 `finally`에서 `window._closing`까지 10 s 상한으로 기다린 뒤 `assert window._closing`을 둔다. 닫기 완료가 다음 모듈의 시험 도중에 배달되던 모양(L5, 실행 뒤 관측 P-1)이다. 기존 단언은 그대로다. 이 생성기가 AST로 다시 세면 gsp03a 54개와 desktop 30개는 순서와 dump가 같고, deletion-history는 91개가 순서대로 남고 `assert window._closing` 하나가 늘었다. suite 안 guard `tests/ui/test_qt_lifetime_guard_ui.py` 3행이 conftest의 회귀를 CI에서 드러낸다(검토 S3-6, 재확인 r2 PB-QTL-R2-01). G-01은 `tests/` 아래 모든 `test_*.py` 가운데 코드(문자열 제외)에 Qt 이름 15개 중 하나가 있거나, guard가 따로 쓴 AST walk로 Qt 패키지나 `recoryn.ui`를 어떤 형태로든 import하는 모듈이 conftest 판별에서 참인지 단언한다. G-02a는 자기 참조 dict 순환 안의 `QWidget`과 배달되지 않은 `deleteLater()`의 `QObject`를 남기고, 바로 다음 G-02b는 weakref가 죽었고 `shiboken6.isValid`가 거짓이며 `gc.get_freeze_count() > 0`임을 단언한다.

결과(작성자, 이 PC Python 3.13.1, 실행 tree `c8b9833` + 후보, 한 번에 하나). e2는 분석 조건 그대로(분석 계측 `run_tree2.py` `22d27c74…`, GC 임계 50·2·2, gsp03a 단독, r1 bytes)다. BASE 20회에서 앞 시험이 만든 Qt 객체가 다른 시험의 setup·call·teardown 도중 GC로 해제된 것이 매회 44건, 합 880건이었고, 후보 30회는 0건이었다(**880 → 0**). NON-MAIN 해제와 Fatal은 양쪽 모두 0이다. BASE 20회도 abort하지 않았으므로 crash 수로는 대조가 서지 않는다. 대조는 분석이 abort 원인으로 지목한 기제(남의 시험 도중의 GC 해제)다. 이 생성기가 50개 `run.diag`를 추록 A-2의 식으로 다시 세어 같은 값을 얻었고, r1 검토자의 독립 재계수도 같다. 시간 QTL-T(전체 suite를 수집한 heap 위의 3모듈 1,863행, r1 bytes)는 BASE 174.23 s → 후보 188.39 s, **1.08배**다(기대 ≤ 1.25, 수집 시간을 빼면 약 1.09배, r1 검토). 봉인 전 측정에서 분석안(Qt 시험마다 전체 수거)은 같은 조건에서 4.63배였고, freeze를 뺀 변이 MQ-3은 device-policy 332행에서 3.24배였다. r2의 R2-T(device-policy 332행)는 1.087배다. HEAVY는 판정 `heavy-decision-r1.json`대로 r1 bytes로, 묶음마다 시작 직전 RAM ≥ 6 GB·commit ≥ 6 GB에서 한 번에 하나씩 돌렸다. H-1(분석의 UI 앞 묶음 25모듈 5,143행)은 BASE·후보 모두 통과, Fatal 0이고, 남의 시험 도중 해제는 93 → 0, pytest 시간은 514.83 s → 519.81 s(+1.0%)다. H-2(`c8b9833`에서 r1 판별이 잡은 57모듈 8,785행, 4묶음 13·8·17·19모듈)는 2,877·1,567·3,243·1,098 passed다. census로 모든 모듈 끝에서 닫힌·열린 유효 창, 설치된 필터, 활성 QTimer가 0이고, `pytest_unconfigure` 때 freeze 수가 0이다. r2는 판별이 바뀐 통합 13모듈 묶음(2,877 passed)과 guard + UI 17모듈 묶음(3,246 passed)을 다시 돌렸고 census도 같은 0이다. r3는 conftest의 판별과 시험마다 정리가 r2와 AST가 같아 HEAVY를 다시 돌리지 않았다(이 생성기가 r2 → r3 AST를 다시 비교했다). r3 가벼운 실행에서 바뀐 모듈은 364/364(LF·CRLF)이고, 변이 8개 가운데 MP-A와 MG-1~5는 suite 자체가 rc 1, MW-2·MW-3은 `-W error` probe에서 죽었다.

검토 r1(root 하위 검토자)은 ACCEPTABLE, S3 6이다. 판정 r1이 S3-1~6을 r2로 고치게 했다(AST 판별, CI 영향 8,785행 정정, freeze 범위 서술, session 끝 경고의 노출 자리, 정리의 faulthandler 시한, suite 안 guard). 재확인 r2(pB)는 CHANGES_REQUESTED, S3 2다. PB-QTL-R2-01은 `recoryn.ui` 뿌리가 판별에서 빠지는 회귀(7모듈)를 guard가 잡지 못한다는 것이고, PB-QTL-R2-02는 `-W error`에서 session 끝 경고가 요약 전체를 지운다는 것이다. 판정 r2에 따라 r3가 둘을 고쳤다. 재확인 r3(pB)는 ACCEPTABLE, S3 0이다. 판정 r4는 r3를 받고 CI-TIMING-05-FIX `600d831c` 위에 공개하게 했다.

- P-3은 판정 r3에 따라 이 단위 밖이다. H-2 census에서 MainWindow 없이 따로 만든 PrivacyPanel·ModelPanel과 시험용 최상위 위젯이 모듈 끝에 남았다(묶음 끝 390·82·6,340·1,470). 판정 r3는 그 위젯들이 살아 있고(GC가 거둘 수 없음) 보이지 않으며 활성 타이머와 다른 thread가 0이라, 이 단위가 없앤 시험 사이 GC 파괴 모양(880 → 0)이 아니라고 보았다. 보이는 최상위 위젯 0과 다른 thread 0은 r2 HEAVY census의 31모듈과 r2 `p3-privacy`의 두 모듈에서 기록되었고, H-2의 나머지 묶음(h2-b와 h2-d의 다른 모듈)에서는 재지 않았다. 후속 TEST-QT-LIFETIME-02가 모듈 끝 삭제를 숨은 최상위 위젯이나 알려진 패널 클래스로 넓히고, H-2 전체를 다시 돌리고, worker thread가 마지막 참조를 놓는 경우를 확인한다. 두 단위가 `tests/conftest.py`를 바꾸므로 이 단위의 공개 뒤에 시작한다.
- 사적 pytest API: session 끝은 `_pytest.unraisableexception.collect_unraisable`에, 시한의 출력 fd는 `_pytest.faulthandler.fault_handler_stderr_fd_key`에 기댄다. 부모의 `requirements-dev.txt`는 pytest를 `9.2.0`으로 고정한다(`pyproject.toml`의 범위는 `>=8,<10`). 이 생성기가 도는 venv의 pytest 9.2.0에 두 이름이 있다. 둘 다 ImportError를 삼킨다. `collect_unraisable`이 없으면 session 끝 경고는 r1처럼 stderr에만 나오고, `fault_handler_stderr_fd_key`가 없으면 시한은 그대로 걸리되 출력이 `sys.__stderr__`로 간다. `-W error`에서의 종료 상태 변경은 pytest가 `pytest_sessionfinish` 뒤에 `session.exitstatus`를 돌려주는 동작(9.2.0 `_pytest/main.py`)에 기댄다. r3 probe `w0-r3-Werror`가 rc 1, 변이 MW-3이 rc 0이었다.
- Python 3.11: 로컬 3.11에는 PySide6가 없어 돌리지 않았다(봉인 §8, r1~r3 보고). e2는 3.13에서 GC를 앞당겨 CI 3.11의 조건을 흉내 낸 것이다. 판정 `heavy-decision-r1.json`은 로컬 전체 suite(H-3)를 두지 않고, 공개 commit의 정확 CI와 그 3.11 job이 맡게 했다. CI core job은 3.11·3.13에서 `-W error::ResourceWarning`과 coverage로 돈다(부모 `.github/workflows/core.yml`).
- CI 시간(r2 보고 §5, 검토 S3-2 정정): 영향 행은 `c8b9833`에서 r2·r3 판별로 8,770행이고, 부모에서는 새 UI 시험의 행이 더해진다. 이 PC의 행당 추가 시간 실측 셋(+1.0 ~ +10.4 ms)으로 약 +9 s ~ +91 s, 3.11 runner가 이 PC보다 약 2.1배 느렸던 기록을 곱해 core job마다 약 +0.3 ~ +3.2분으로 추정했다. coverage의 영향은 재지 않았다. 보고는 공개 commit의 정확 CI에서 'Offline core tests' 단계 시간을 같은 부모의 BASE CI와 비교하길 권했다.
- 부모 대조: 부모 `600d831`는 CI-TIMING-05-FIX 공개 commit이고, `c8b9833` 뒤 부모까지 commit 6개(`9793644`, `bb1192a`, `97a584f`, `28fd955`, `4bac3b4`, `600d831`)가 있다. 바꾸는 세 시험 파일의 부모 blob은 `c8b9833` blob과 같고(`test_deletion_history_authority.py` `b65a0b346a`, LF SHA256 `3feca6ed…`, `test_desktop_ui.py` `9988662582`, LF SHA256 `36d37b17…`, `test_gsp03a_transcript_export_ui.py` `2b39f42d06`, LF SHA256 `09ecef36…`), `c8b9833` 뒤 다섯 경로 어느 것도 바꾼 commit이 없다. 새 두 파일은 부모와 `c8b9833`에 없다. 이 검토 문서와 사례 문서도 부모에 없다. `c8b9833` 위에서 바뀐 제품 경로는 `storage/library.py`, `ui/a11y.py`, `ui/content.py`이고, 이 commit에는 제품 경로가 없다. r3 `candidate.diff`(`606e8a40`)는 부모 blob 셋 위에 그대로 적용되어 후보 다섯 파일을 낸다. 부모 대비 줄 수는 `tests/conftest.py` +192/−0, `tests/integration/test_deletion_history_authority.py` +7/−1, `tests/ui/test_desktop_ui.py` +5/−1, `tests/ui/test_gsp03a_transcript_export_ui.py` +3/−0, `tests/ui/test_qt_lifetime_guard_ui.py` +140/−0(합 +347/−2)다. 셈은 `git diff --no-index --numstat`에 부모 blob(새 파일은 빈 입력)을 stdin으로 준 값이고, LF로 나눈 줄의 difflib 셈과 같다.
- 실행 tree와 부모의 차이: 작성자와 세 검토의 실행은 모두 `c8b9833` tree 위였다. 부모에는 그 위에 GS-P09a-FU(`97a584f`)가 있다. GS-P09a-FU는 `ui/a11y.py`·`ui/content.py`에 알림 종류 `NEW_MACHINE_RESULT`와 그 기록을 더했고, PySide6를 import하는 새 UI 시험 `tests/ui/test_gsp09a_fu_announce_ui.py`를 더했다. 이 단위의 conftest와 그 시험 모듈이 함께 돈 실행은 없다. 이 생성기는 conftest의 판별 함수와 guard G-01의 두 판별 함수만 떼어 정적으로 평가했다. `c8b9833` + 후보에서 시험 모듈 169개 가운데 Qt 57개, G-01 누락 0이다(pB r3 `static-r3.json`의 169·57과 같음). 부모 + 후보에서는 170개 가운데 Qt 58개(새 UI 시험 포함), G-01 누락 0이다. 판별에서 `recoryn.ui`를 뺀 변이 MP-A 모양이면 두 tree 모두 G-01이 같은 7모듈을 누락으로 낸다. 이것은 정적 평가이고 실행이 아니다. 부모 `600d831`의 정확한 tree 위 실행은 없으며, 이 commit의 CI가 처음이다.
- 사례 문서: `docs/testing/qt-test-lifetime-cases.md`는 새 파일이다. 작성자의 경우의 수 기록 8개(봉인, 실행 뒤 관측 P-1~P-3, 추록 A-1~A-4)를 봉인·고정 순서대로 바이트 그대로 잇고, 짧은 머리말과 각 원문 앞의 `## … 원문` 제목만 더했다(+481줄). 검토자는 이렇게 이은 문서가 아니라 원본 파일을 보았다. A-2는 QTL-X 결과를 본 뒤 판정식을 고쳤다(P-2). r1 검토 §4는 원래 식에 BASE에도 있는 session 끝 해제가 섞여 있었다며 받아들일 만하다고 했고, e2 30회는 A-2 고정 뒤에 돌았다.
- 공개 순서: 판정 `decision-stack-r1`의 순서는 `… -> CI-TIMING-05-FIX -> TEST-QT-LIFETIME-01 r2 -> DEF-G13B-LIVESEL -> …`이고, 판정 r4가 r3를 받아 같은 자리(CI-TIMING-05-FIX 위)에 둔다. 판정 `heavy-decision-r1.json`의 stack 항목은 이 단위가 CI native abort flake를 없애므로 CI-TIMING-05-FIX 바로 뒤에 공개한다고 적었다.
- 실행 범위: 작성자의 가벼운 실행과 HEAVY 묶음, 세 검토의 실행은 모두 한 번에 pytest 하나씩이었다. 로컬 전체 suite·coverage 실행은 없다(L35, 정확 commit CI가 맡는다).
- 검토자와 작성자: 실린 세 검토의 검토자(root 하위 검토자, rcy-claude-pb)는 이 단위의 작성자가 아니고, 작성자 p9는 이 판을 검토하지 않았다. 모두 Claude이므로 D06 예외다.
- 미검증: Python 3.11 실행, 실제 CI의 시간 비용, 부모의 정확한 tree(GS-P09a-FU 포함), 로컬 전체 suite. BASE에서 abort가 재현되지 않아 crash 감소는 보이지 않았고 기제만 대조했다. session 끝 수거는 pytest-cov가 멈춘 뒤에 돌아, 얼린 객체의 finalizer에서만 실행되는 줄은 coverage에서 빠질 수 있다(재확인 r2 O-1, 미미). 같은 시험 안에서 생긴 순환이 그 시험 도중에 GC되는 경우는 BASE와 같다(봉인 §8). P-3의 최상위 위젯 잔여는 TEST-QT-LIFETIME-02다. Windows 실장비 검증도 하지 않았다.

- 비작성자 검토 r1(root 하위 검토자, ACCEPTABLE S3 6, 검토자가 쓴 파일): `build/test-qt-lifetime-01/review-root-r1/review.md` SHA256 `b5408293f009a161f0a838f7f04895948365c441ad6a4553c2e35a54139130fa`.
- 비작성자 재확인 r2(rcy-claude-pb, root 배정 r223, CHANGES_REQUESTED S3 2, 검토자가 쓴 파일): `build/test-qt-lifetime-01/review-pb-r2/report.md` SHA256 `90b3378f04c3eeb4cc3ac48fd5642ed61dba708e7154ed4c3eae877b3022c276`.
- 비작성자 재확인 r3(rcy-claude-pb, root 배정 r226, ACCEPTABLE S3 0, 검토자가 쓴 파일): `build/test-qt-lifetime-01/review-pb-r3/report.md` SHA256 `918199d474d91cbbfb2162a44dfbdc57a09014ec5a45426847be0ae9e6976836`.
- 작성자 증거와 판정: `build/def-privacy-gc-abort/report.md` `e5ae5d12b933da71e25a4ddac1829f3eec67234da905542f53f0a2ec6a3d0f63`, `build/def-privacy-gc-abort/decision-r1.json` `70afa6b1df1b7eb95c554ee3be04d809d9eaa2f25f6958ee4599a21b719111f5`, `build/def-privacy-gc-abort/tools/run_tree2.py` `22d27c748b624cffb531f1c3fffe516610b6c262e2b34547e773470cb9045712`, `build/test-qt-lifetime-01/report.md` `156baa26e9c4445bd3ce810699c940b3a135d7462e61b30228fdc85a166afaf4`, `build/test-qt-lifetime-01/report-addendum-heavy.md` `1fd4d12baf78f2ba947a5c6005939ad48058902bde10fd5c65760b41917caea7`, `build/test-qt-lifetime-01/r2/report.md` `b718af3b9237949a2992bd0189303f18f2e1bb2a6e452c749a6e89222252fd4c`, `build/test-qt-lifetime-01/r3/report.md` `ee349256d30e45e89b5a6fb30b9602f699a2164b97cbb368785a01b7dc02f031`, `build/test-qt-lifetime-01/r3/candidate.diff` `606e8a40adaedb8568280dbf1c927aa9ed2983790fd84ebd501bca9ca97fde5a`, `build/test-qt-lifetime-01/r3/spec-exact5-test-qt-lifetime-01-r3.json` `0761628da71bb5c38bca4ed7f786b95f51071d906446e33b135b8e6ee2a0013a`, `build/test-qt-lifetime-01/r3/conftest-ast.json` `941b97ddaf2b5b3baf7780c93956665ed723634c80a77781fcc09a7ab649ae45`, `build/test-qt-lifetime-01/r3/light.log` `dcc74b29f222bb2a1725fd2ed29385435a3a9a022d7857022d50defb66302a79`, `build/test-qt-lifetime-01/heavy/heavy-log.txt` `ac2a72ea24ef5c46e7b49eebd0abfc16860f9c4088c7a2b3466f4b9dba44b992`, `build/test-qt-lifetime-01/heavy/qt-modules-c8b9833.txt` `216754df5e034b91e240a71821858f69f4f2b2d20e1324ff0ef56d01778d436a`, `build/test-qt-lifetime-01/r2/heavy/heavy-log.txt` `ee4f9ea1b923d1782f198a06206b90b3af5b8fe9d8e2400f74fee5d5b44e9eeb`, `build/test-qt-lifetime-01/review-root-r1/recount-e2-base.jsonl` `7a32d717538a40f4e0257ea475c04a9a007adbf452cf0c925aa78f1d58659bac`, `build/test-qt-lifetime-01/review-root-r1/recount-e2-cand.jsonl` `77a4f6219afe4f80cef7a90d50f26adf4ad4fc79daedcba67b9afc949bfd7ecb`, `build/test-qt-lifetime-01/review-pb-r3/static-r3.json` `a8a0965230783e211553db0d743c2853ee28b7a588ee8fdb188f26808466edea`, `build/test-qt-lifetime-01/heavy-decision-r1.json` `c6d3a4f387b0463c6a48898dea855e3f03f7006d8f890e4dc6ac43ecd257ea04`, `build/test-qt-lifetime-01/decisions-r1.json` `de68216c621772874b16418af3c880f79a55a097b4e88b8a9156ec934530ae33`, `build/test-qt-lifetime-01/decisions-r2.json` `69e067c974067ee5fb9abddd975bd0b3d66acf4a863206038eea9c5717b0bee4`, `build/test-qt-lifetime-01/decisions-r3.json` `c18392573fa823163d55374e34242e5f87f8501adec9e7efbec358945971ae7c`, `build/test-qt-lifetime-01/decisions-r4.json` `932fd8ad28b6cc4439e75ee6806fb9067a3040782c823a2fac8b2085c2b7a50b`, `build/orchestrator-resource/decision-stack-r1.json` `dfed43a27b7234a4d1d080ccc4875b88afec5cd398529643ae0e0615a08aabba`.
- 공개 파일(이 commit, LF SHA256):
  - tests/conftest.py `ee860aa67eef87b88982f8acd03e048c654f188774ec6388b9b94ede4d46885c`
  - tests/integration/test_deletion_history_authority.py `8c4b6785da31966654fc50e1dc9cb79cfbc2f2d0f82ef4afc25f4b0807996adb`
  - tests/ui/test_desktop_ui.py `5562d3d1bdb763ad2023494abf0fcf1dc90fc6d8978e67f4ac98edb8b8319572`
  - tests/ui/test_gsp03a_transcript_export_ui.py `b696d30ecf474887fcf3fd3dd34008b4a37138aa7fde2276ff87a21e83b32355`
  - tests/ui/test_qt_lifetime_guard_ui.py `e3db9cb7fd2b9209105c3d64fda1c2679196f08afa71027660be86593a278470`
  - docs/testing/qt-test-lifetime-cases.md `5970880dacfa91efaadaebb5dae137cb157a68568a4c063aeba9ecf522b50ce4`

## 비작성자 검토 r1(root 하위 검토자, ACCEPTABLE S3 6, 검토자가 쓴 파일) 원문

# TEST-QT-LIFETIME-01 비작성자 검토 r1(root 하위 검토자, D06)

**판정: ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 6.** 최종 승인이 아니다. HEAVY(H-1·H-2)와 CI(H-3 대체)는 root가 정한 대로 남는다.

## 0. 대상과 확인한 고정값

| 항목 | 결과 |
| --- | --- |
| 보고서 `report.md` | `156baa26…`(heavy-decision 입력과 같음) |
| 봉인 `case-space.md` | `ca9e2346…`. `seal.txt`와 같다. 시각 17:34:45(KST). `candidate/tests/conftest.py` mtime은 17:34:57로 봉인 뒤다 |
| 추록 A-1 / A-2 | `d74a4587…` / `d021c5d9…`. P-1 `8dc8976c…`, P-2 `02f2cad5…` |
| 후보 4파일 | sha256이 spec `81a3196e…`의 `lf_sha256`과 모두 같다. BASE sha 3개는 `c8b9833`의 blob과 같다. `tests/conftest.py`는 BASE에 없다 |
| `candidate.diff` | `defa4195…` |
| 분석 도구 `run_tree2.py` | `22d27c74…`. 보고와 같다. 실행 전 sha를 단언했다 |
| 변이 8개 | 실행 summary의 `edits` sha가 mutant 파일과 같다. 변이 뒤 파일 hash 8개를 내가 독립적으로 다시 계산했고 8/8 같다 |

## 1. 질문별 결론

### Q1 hook이 기제를 없애는가

- **기제 제거: 예.** 분석 계측(`run_tree2.py`)의 위험 모양을 기준으로 봤다. 위험 모양은 "남의 시험 setup·call·teardown 도중의 GC 해제"와 NON-MAIN 해제다.
- **독립 재계수(`diag_recount.py`, p9 도구 미사용):**

  | 실행 | 남의 시험 도중 | NON-MAIN |
  | --- | --- | --- |
  | e2 BASE 20회 | 880(20/20회) | 0 |
  | e2 후보 30회 | 0 | 0 |
  | x-base | 55 | — |
  | x-cand | 0 | — |
  | m-MQ-2 | 6 | — |

  - x-cand의 teardown 뒤 해제는 모두 모듈 끝(39건) 또는 session 끝(3,852건)이다. "그 밖" 0이다. 보고 수치와 모두 같다.
  - 같은 시험이 만든 것을 그 시험 도중에 해제한 경우도 x-cand·e2-cand·x-base에서 0이다.
- **나의 재실행(e2: GC 50·2·2, gsp03a 단독, 도구 sha 확인):**
  - 후보 6/6회: Fatal 0, exit 0, 남의 시험 도중 0, NON-MAIN 0
  - BASE 2/2회: 남의 시험 도중 해제가 매회 44건이다(TR 행의 KeyActivation 36, ContentPanel 4, Announcer 4)
  - 기제 대조가 재현됐다.
- **fixture teardown과의 순서:**
  - hook의 yield 뒤 코드는 내부 `runtestprotocol` 전체가 끝난 뒤에 돈다. 그 안에는 teardown과 `teardown_exact(nextitem)`, 그리고 logreport가 들어 있다.
  - 그래서 모듈의 마지막 시험에서는 module fixture가 이미 정리된 뒤 창을 삭제하고 수거한다. session의 마지막 시험에서는 session fixture도 이미 정리돼 있다.
  - warnings plugin의 wrapper는 `tryfirst`라 가장 바깥이다. 그래서 hook의 수거는 `-W` 필터 안에서 돈다.
  - faulthandler wrapper는 `trylast`라 가장 안쪽이다. 그래서 hook의 정리는 시간 제한 감시 밖에서 돈다(S3-5).
- **판별 범위:**
  - c8b9833에서 정규식이 잡는 모듈은 **57개**다. 보고의 56개와 다르다(S3-1).
    - 하나는 오탐이다. `tests/integration/test_management_codec_no_io.py` 49행의 `    import PySide6.QtCore`는 subprocess용 문자열 안에 있다. 해는 없고 비용만 조금 든다.
  - AST와 표지 이름(QApplication·QWidget·MainWindow·ContentPanel·Announcer 등)으로 168모듈을 대조했다(`qt_scope.py`, `qt-scope.json`).
    - Qt 이름을 쓰면서 정규식에 빠지는 모듈은 **0개**다.
    - 정적으로 Qt에 닿지만 정규식에 빠진 모듈은 25개다. 그런데 경로는 두 가지뿐이다.
      - `recoryn.cli`의 `gui` 명령 안 지연 import. in-process로 `gui`를 부르는 시험은 없다.
      - Qt 시험 모듈의 ID·manifest·helper만 가져다 쓰는 import. 가져오는 이름에 Qt 객체를 만드는 것은 없다(`widget_for_world`는 가져가지 않는다).
    - `tests/ui`의 36모듈은 모두 잡힌다.
  - 그래서 **지금 tree에서 빠져나가는 Qt 사용 시험은 없다.** 다만 판별이 소스 정규식이라 앞으로 생길 형태는 조용히 빠진다(S3-6).
- **gc.freeze와 `-W error::ResourceWarning`(중요 항목):**
  - **실험(`runs` 밖 scratch, 지움):** 앞 모듈의 순환에 닫지 않은 파일을 둔 채 Qt 모듈로 넘어가고, 거기서 순환을 쓰레기로 만든 뒤 `gc.collect()`를 했다.
    - BASE: 그 시험 안에서 `PytestUnraisableExceptionWarning`이 났다. rc 0, warnings summary 2건이다.
    - 후보: 얼려 있어 시험 안의 collect가 거두지 못했다. session 끝(`pytest_sessionfinish` 수거 → `pytest_unconfigure`에서 보고)에 stderr로만 찍혔다. rc 0, summary 1건이다.
  - **결론: exit code gate는 약해지지 않는다.**
    - pytest 9.2.0에서 finalizer가 낸 ResourceWarning은 `error` 필터에서도 unraisable이 된다. 그다음 `PytestUnraisableExceptionWarning`(UserWarning 계열)으로 바뀌므로 CI 플래그로는 BASE에서도 실패가 되지 않는다(`_pytest/unraisableexception.py` 판독과 실험).
    - 바뀌는 것은 보이는 자리뿐이다. 요약에서 빠지고, 시험 귀속이 사라진다(S3-4).
  - **누수 은닉:**
    - 시험 안의 `gc.collect()` 세 곳(`tests/integration/test_cost_cap.py:2008`, `tests/unit/test_cost_cap.py:625`, `tests/unit/test_unfinished_sessions.py:675`)은 모두 시험 안에서 만든 객체를 본다(판독).
    - 시험 안에 `gc.get_objects`·`get_referrers`(얼린 세대를 보지 않는다)를 쓰는 곳은 0이다.
    - 그래서 지금 가려지는 단언은 없다.
    - 다만 freeze는 첫 Qt 모듈부터 session 끝까지 이어진다. Qt가 아닌 뒤 시험도 얼린 heap 위에서 돈다(S3-3).

### Q2 기존 3파일 변경은 최소이고 약해지지 않았는가

- **독립 AST 대조(`ast_review.py`, `ast-review.json`):**
  - `test_gsp03a…`: 단언 54 = 54, 같은 순서·같은 dump다. 넣은 것은 `dialog.during = None` 대입 2문뿐이다.
  - `test_desktop_ui.py`: 단언 30 = 30이다. 인자 `request`가 하나 늘고, `request.addfinalizer(lambda: real_remove(...))` 1문이 들어갔다.
    - finalizer는 LIFO라 monkeypatch 되돌림보다 먼저 돈다. 그래도 미리 잡은 `real_remove`를 부르므로 `removed` 계수에 닿지 않는다.
  - `test_deletion_history_authority.py`: 단언 91개가 순서대로 그대로다. `assert window._closing` 1개가 늘었다(강화).
    - `_closing`은 `closed()`에서 종료가 끝난 뒤 True가 된다(main.py 판독). 기다리는 대상이 맞다.
    - `time`은 함수 안에서 import한다. 같은 모듈의 이웃 시험도 같은 10 s 모양이다.
- **수집 ID:** 3모듈 343개가 BASE와 후보에서 같다(`runs/ids-*.txt`).
- **lint:** ruff check·format이 LF·CRLF 모두 통과했다.

### Q3 시간 1.08배

- **타당하다. 방법도 대체로 맞다.**
  - 전체 suite를 수집한 heap 위에서 `-k`로 3모듈을 고른 것은 CI heap을 흉내 내는 합리적인 방법이다.
  - 한계는 다음과 같다.
    - 팔마다 1회뿐이다. BASE끼리 166.8 s(x1-off)와 174.2 s(t-base)로 약 4%가 흔들린다.
    - 보고 시간에 전체 수집 약 17.8 s가 들어 있다. 이를 빼면 (188.4 − 17.8) / (174.2 − 17.8) ≈ **1.09**다.
    - 봉인 전 x1-hm도 1.14였다.
  - 어느 쪽이든 ≤ 1.25에 여유가 있다. MQ-3의 3.24배와는 확연히 갈린다.
- **CI 영향 추정은 낮게 잡혔다(S3-2).** Qt 판별 모듈의 행은 "약 6천"이 아니라 **8,785행**이다(`runs/collect-qt57.txt`). `test_cost_cap.py` 890행, `test_manual_models.py` 837행 같은 비위젯 모듈도 시험마다 수거한다. 이런 모듈의 시간은 재지 않았다.

### Q4 변이 8개

- **모두 KILLED가 맞다.** 실행 기록(census.json·run.diag·summary)으로 확인했다.

  | 변이 | 기록상 근거 |
  | --- | --- |
  | MQ-1 | device-policy 끝 닫힌 유효 창 76 / 타이머 128 |
  | MQ-2 | 남의 시험 도중 6(독립 재계수) |
  | MQ-3 | 142.84 / 44.07 = 3.24 |
  | MQ-4 | 닫힌 창 3 / 타이머 4 |
  | MQ-5 | 닫힌 창 3 / 76, freeze 0 |
  | MQ-6 | unconfigure 때 freeze 54,082 |
  | MT-2 | 필터 2 |
  | MT-3 | 열린 창 1, 필터 1 |

- **재실행:** MT-2와 MQ-4는 census로 다시 돌렸다. 후보 0/0/0, MT-2는 필터 2, MQ-4는 닫힌 창 3·타이머 4로 재현됐다(`runs/cens-*`).
- **겨냥:** 각 변이가 hook의 동작 하나씩, 그리고 시험 편집 둘을 겨냥한다. 적절하다.
- **한계:**
  - 모든 변이가 **suite 자체로는 통과(rc 0)**한다. probe로만 죽는다. 그래서 회귀하면 CI가 알지 못한다(S3-6).
  - MQ-6의 oracle은 구현 수준(freeze 수)이다.
  - 다음은 변이가 없다(정보).
    - MT-1(T-1 되돌림). 봉인이 밝힌 대로다.
    - freeze 전 `gc.collect()` 제거
    - `_closing is True` 조건 제거

### Q5 새 root conftest

- **충돌:**
  - 기존 conftest 셋(ui·integration·release)은 fixture와 `sys.path` 조정뿐이고 같은 hook이 없다.
  - `--import-mode=importlib`에서 `tests.conftest`로 들어간다.
  - 다른 시험 모듈을 import하는 시험(`from tests.unit.test_manual_models …`)도 통과했다(`r2-*`의 `test_g13b_guard_identity`).
- **Qt가 아닌 시험:**
  - import 부작용은 없다. stdlib과 pytest만 쓰고, Qt를 import하지 않는다.
  - 수집 비용도 없다. hook은 실행 때 경로마다 파일을 한 번 읽는다.
  - GC 상태는 바뀐다(S3-3).
- **CI pickup:**
  - rootdir은 `pyproject.toml`이 있는 checkout root다. confcutdir도 그 아래다.
  - core job(`testpaths=tests`)과 optional job(`tests/contract …`) 모두 부모 사슬로 `tests/conftest.py`를 읽는다.
  - 나의 LF·CRLF 실행에서 plugin이 "root conftest loaded = True"를 보였다. Qt 3모듈은 freeze가 0보다 컸고, Qt가 아닌 모듈(`test_g13b_guard_identity`)은 0이었다.
- **CRLF:** CRLF에서도 정규식 판별이 같다. GitHub Windows runner checkout은 CRLF다.

## 2. 재실행(가벼움, 한 번에 하나, 시작 직전 RAM ≥ 6 GB · commit ≥ 6 GB)

| 실행 | tree | 결과 |
| --- | --- | --- |
| e2-cand-1~6 | 후보 LF | 6/6: 29 passed, Fatal 0, 남의 시험 도중 0, NON-MAIN 0 |
| e2-base-1~2 | BASE LF | 2/2: 29 passed, Fatal 0, 남의 시험 도중 44/회 |
| r-lf / r-crlf | 후보 LF / CRLF | 343 passed / 343 passed |
| r2-lf / r2-crlf | 후보 LF / CRLF(비Qt 1 + 바뀐 3) | 345 passed / 345 passed. conftest 적재와 freeze 동작 확인 |
| cens-cand / MT-2 / MQ-4 | 후보 / 변이 | 0 / 필터 2 / 닫힌 창 3·타이머 4 |
| collect-qt57, ids-base/cand | — | 8,785항목. 3모듈 ID 동일 |

- **scratch tree:**
  - `git -c core.autocrlf=false archive c8b9833 | tar -x`로 만들었다.
  - 후보 4파일은 sha를 확인한 뒤 덮었다. `diff -rq` 결과 4경로만 다르다.
  - `recoryn.__file__`이 scratch 안인지 실행 process 안에서 단언했다.
- **정리와 쓰기:**
  - 실행 합계는 약 4분이다. 끝난 뒤 `s/`(scratch tree·실험)를 지웠다.
  - 저장소 쓰기 0, Git 쓰기 0이다. `git status --short`는 시작 때와 같다.

## 3. 열린 지적(S3, 공개 비차단)

- **S3-1 Qt 모듈 수:**
  - c8b9833에서 정규식이 잡는 모듈은 57개(main `7795855`는 55개)다. 오탐 1개(`test_management_codec_no_io.py`)가 들어 있다.
  - 보고·봉인·HEAVY 판정이 "56"이라고 적었다.
  - H-2 묶음은 후보 conftest의 정규식으로 그 tree에서 다시 뽑은 57개 목록(`qt-modules-57.txt`)을 써야 한다.
- **S3-2 CI 시간 추정:**
  - 영향 행은 8,785행이다. 이 PC 기준 약 +1.1분(7.6 ms/행)이고, CI 3.11·coverage에서는 더 클 수 있다.
  - 비위젯 Qt 모듈의 시험마다 수거 비용은 재지 않았다.
  - H-2에서 모듈별 wall을 남기고, 공개 commit의 CI 시간을 BASE CI와 비교할 것을 권한다.
- **S3-3 "Other tests are untouched" 서술이 부정확하다:**
  - freeze는 첫 Qt 모듈에서 session 끝까지 이어진다. 그래서 뒤의 비Qt 시험에서도 다음이 달라진다.
    - 시험 안의 `gc.collect()`는 마지막 Qt 모듈 시작 때 살아 있던 것을 거두지 않는다.
    - `gc.get_objects()`·`get_referrers()`는 그것들을 보지 못한다.
    - 자동 GC의 시점도 달라진다.
  - 지금 이에 기대는 시험은 0이다(판독).
  - 또 session 끝 수거는 pytest-cov가 멈춘 뒤에 돈다. 얼린 객체의 finalizer에서만 실행되는 줄은 coverage에서 빠질 수 있다(미미함, CI 예산에서 드러남).
  - docstring과 보고에 이 범위를 적을 것을 권한다.
- **S3-4 finalizer 경고의 노출 자리:**
  - exit code gate는 약해지지 않는다(§1 Q1 실험). pytest 9.2.0과 CI 플래그에서는 finalizer ResourceWarning이 BASE에서도 실패가 아니다.
  - 다만 Qt 모듈 시작 때 살아 있다가 뒤에 순환 쓰레기가 된 객체가 있다. 그 경고는 warnings summary에서 빠지고, 시험 귀속 없이 `pytest_unconfigure` 때 stderr로만 나온다.
  - 보고 §6·§8은 "session 끝으로 미뤄진다"까지만 적었다. gate 영향 분석을 보탤 것을 권한다.
  - 참고로, 이 단위 밖의 사실이 하나 있다. CI의 `-W error::ResourceWarning`은 finalizer 경로를 원래부터 실패로 만들지 않는다. root가 알아 둘 만하다.
- **S3-5 정리가 faulthandler 시간 제한 밖에서 돈다:**
  - pytest faulthandler wrapper는 `trylast`라 안쪽이다. hook의 yield 뒤(지연 삭제 배달, 닫힌 창 소멸자, `gc.collect()`)는 `dump_traceback_later`가 해제된 뒤에 돈다.
  - 그 사이에 hang이 나면 traceback 없이 job 제한(120분)까지 기다린다. 실패가 가려지지는 않는다.
  - 대안은 둘이다. 정리를 `pytest_runtest_teardown` wrapper의 yield 뒤로 옮기거나, 정리 구간을 `faulthandler.dump_traceback_later`로 감싸는 것이다.
- **S3-6 판별의 취약성과 suite 안 guard 부재:**
  - 지금은 빠지는 모듈이 0이다. 그러나 다음 형태는 앞으로 조용히 빠진다.
    - `from recoryn import ui`
    - `pytest.importorskip("PySide6…")`
    - `import os, PySide6`
    - 위젯을 만드는 `tests/` 안의 비시험 helper
    - 다른 모듈로 다시 내보낸 시험 함수
  - 변이 8개도 모두 probe로만 죽는다. 그래서 conftest가 회귀해도 CI는 초록이다.
  - 가벼운 guard를 권한다. 예를 들면 다음 셋 가운데 하나다.
    - 모듈 끝에서 유효 최상위 위젯이나 닫힌 MainWindow가 남으면 경고 또는 실패로 만든다.
    - Qt가 아닌 모듈에서 Qt wrapper가 생기면 알린다.
    - 판별에 module globals 검사를 더한다.

## 4. 참고(판정에 넣지 않음)

- **A-2 판정식 변경:**
  - QTL-X 결과를 본 뒤 고쳤다. 그러나 원래 식에는 BASE에도 있는 session 끝 해제 3,852건과, 설계 D-2가 밝힌 모듈 끝 해제가 함께 섞여 있었다. 그래서 원래 식은 오류였다.
  - 새 식은 위험 모양을 더 정확히 겨냥한다. 원래 수치도 공개했다.
  - QTL-E2 30회는 A-2 고정(17:56:00) 뒤(17:56:29~18:02)에 돌았다.
  - 받아들일 만하다.
- **남는 위험(봉인 §8에 있음):** 같은 시험 안에서 생긴 순환이 그 시험 도중에 worker thread의 GC로 해제되는 경우는 BASE와 같다. 계측에서는 0건이다.
- **사소한 순서 두 가지:** 실재 위험은 낮다(제품 UI에 소멸 경로의 `deleteLater`가 없다).
  - 시험마다 정리는 배달 → 수거 순서다. 수거 중에 생긴 지연 삭제는 다음 정리 때 배달된다.
  - session 끝은 unfreeze → 배달 → 수거 순서다. 그 짧은 틈에 worker thread에서 자동 GC가 돌 수 있다.
- **HEAVY:** H-2 census는 L8 밖 49모듈의 닫힌 창·열린 창·필터·타이머가 0인지 확인해야 한다.
- **runner L34 문턱:** `tools/run.py`는 commit ≥ 2 GB만 단언한다. 그래도 기록된 가벼운 실행의 시작 commit은 모두 6.2 GB 이상이었다. HEAVY는 판정대로 6 GB를 지켜야 한다.

## 5. 산출물(이 폴더)

| 파일 | 내용 |
| --- | --- |
| `ast_review.py`, `ast-review.json` | 독립 AST 대조 |
| `qt_scope.py`, `qt-scope.json`, `qt-modules-57.txt` | 판별 범위 분석 |
| `diag_recount.py`, `recount-e2-*.jsonl` | p9 e2 50회의 독립 재계수 |
| `run.sh`, `origin_plugin.py`, `runs/` | 나의 재실행 기록 |

## 비작성자 재확인 r2(rcy-claude-pb, root 배정 r223, CHANGES_REQUESTED S3 2, 검토자가 쓴 파일) 원문

CHANGES_REQUESTED — OPEN S0 0 · S1 0 · S2 0 · S3 2. TEST-QT-LIFETIME-01 r2 비작성자 재확인(rcy-claude-pb, root 배정 r223, 작성 p9).
- **S3-1~6:** S3-1·S3-2·S3-3·S3-5는 닫혔다. S3-4·S3-6은 지시한 형태로 들어갔지만 각각 틈이 하나씩 남는다.
- **확인한 것:**
  - H-1·H-2 기록과 수치가 원본(summary·census·run.diag 독립 재계수)과 같다.
  - 기존 단언은 그대로다.
  - 제품 bytes는 0이다.
  - e2 재현: 후보 4/4에서 남의 시험 도중 해제 0, BASE 2/2에서 44건
  - 바뀐 모듈 364 LF·CRLF
- **고칠 것:**
  - **PB-QTL-R2-01(S3-6 잔여):** 판별에서 `recoryn.ui` 뿌리가 빠지는 conftest 회귀를 guard가 잡지 못한다. 그러면 7모듈(`WindowsPowerFilter`·`SinkPlayback`·`DesktopAI`를 만드는 모듈 포함)의 시험마다 정리가 사라지는데도 suite가 초록이다.
  - **PB-QTL-R2-02(S3-4 잔여):** `-W error`에서 session 끝 finalizer 경고가 conftest의 `pytest_sessionfinish` 밖으로 나가, 터미널 요약 전체가 사라진다. 같은 실행의 무관한 실패 내용도 함께 사라진다. CI 플래그에서는 생기지 않는다.
- 검토자 판정이며 최종 승인 아님

# TEST-QT-LIFETIME-01 r2 재확인(pB)

## 0. 입력

| 항목 | 값 |
|---|---|
| 대상 | `r2/report.md` `b718af3b`, 추록 A-3 `e27e0010`(09:57:51Z 고정), `r2/candidate/`(5), `r2/candidate.diff` `8e003f2f`, `r1-to-r2.diff` `57ce7f50`, spec `556948b1`, `detect-diff.json` `81f528fc`, `r2/heavy/`, `../heavy/`, `../report-addendum-heavy.md` |
| 근거 | root 검토 r1 `../review-root-r1/review.md` `b5408293`(ACCEPTABLE S3 6), 판정 `../decisions-r1.json` `de68216c`, `../heavy-decision-r1.json` `c6d3a4f3`, 분석 `build/def-privacy-gc-abort/report.md` `e5ae5d12` |
| 기준 | `c8b9833` |
| 내 도구 | `tools/static_check.py` `1156c363`, `tools/run.py` `4002d37f`, probe `probe/qtl_pb_stall.py` `f365614e`·`probe/tests/integration/test_qtlpb_w{1,2,3}_*.py` |
| 재사용(읽기만, sha 단언) | 분석 계측 `run_tree2.py` `22d27c74`, root r1 재계수 `diag_recount.py` `db46d422` |

## 1. 지정 항목

| 항목 | 판단 | 근거 |
|---|---|---|
| 후보·diff·제품 bytes 0 | **성립** | 5파일 hash가 spec과 같고 CR 0이다. `candidate.diff`를 새 archive에 적용하면 5/5 bytes가 같다. 후보에 제품 파일은 0이다. 모든 실행 tree의 `src/**/*.py`는 `c8b9833` blob과 같았다(meta `product_equal_to_base` True ×27) |
| 기존 단언 불변 | **성립** | T-1~T-3 세 파일은 r1 bytes 그대로다(`5562d3d1`, `b696d30e`, `8c4b6785`). 기준 단언 30 / 54 / 91이 후보에 순서 그대로 있고, 하나가 늘었다(91 → 92, `assert window._closing`). 바뀐 정의는 r1 검토가 본 것과 같다(`assert-check.json`) |
| S3-1 AST 판별 | **닫힘** | 169모듈 중 57이 참이고, 내가 따로 쓴 판별기와 차이 0이다. r1 정규식과 다른 것은 `test_management_codec_no_io.py`(참 → 거짓, 문자열 안 import) 하나다. 합성 18가지가 모두 기대대로다(`from recoryn import ui`·`as u`, `import os, PySide6`, `importorskip`·`import_module`·`__import__`, 함수 안·`TYPE_CHECKING` 안 import, 문자열 안 import는 아님, 상대 import, `recoryn.uiutil`). 근거는 `static-check.json` |
| S3-2 CI 영향 | **닫힘** | 수집만으로 57모듈 **8,770행**이다(r1 8,785 − codec 18 + guard 3). 행당 범위(+1.0~+10.4 ms)와 추정(+9~+91 s, CI 약 2.1배)의 산수가 맞다. 내 재현 `t-base`·`t-cand` 두 쌍(device-policy 332행, 전체 수집 heap): 43.02·42.63 s 대 44.16·44.99 s, 비율 약 1.04, 행당 약 +5 ms로 범위 안이다 |
| S3-3 문구 | **닫힘** | conftest docstring이 freeze 범위를 정확히 적는다. 첫 Qt 모듈부터 session 끝까지이고, 뒤 비Qt 시험의 `gc.collect`·`get_objects`·자동 GC가 달라지며, 첫 Qt 모듈 전만 그대로다(관찰 O-1) |
| S3-4 freeze 경고 | **CI 플래그에서 성립, `-W error`에서 틈(PB-QTL-R2-02)** | 얼린 순환 probe(비Qt 모듈이 닫지 않은 파일을 품은 순환을 남김 → Qt 모듈이 얼림 → 다음 비Qt 모듈이 놓음): 후보 "3 passed, 1 warning", rc 0, warnings summary에 `PytestUnraisableExceptionWarning`. MP-W(호출 제거)·BASE는 summary 0, stderr에만(`w-*`) |
| S3-5 시한 | **닫힘** | 내 probe(수집 뒤 conftest의 `_deliver_deferred_deletes`를 한 번 3 s 멈춤, conftest bytes는 그대로), `-o faulthandler_timeout=1`: 후보 LF·CRLF 모두 `Timeout (0:00:01)!`. traceback이 `tests/conftest.py` 144행 `pytest_runtest_protocol`을 가리킨다. MP-G(감싸기 제거)는 dump 0이다(`h-*`). pytest 9.2.0 판독: `fault_handler_stderr_fd_key`는 int fd이고 pytest도 같은 fd를 쓴다. 시한 감시는 pytest의 감시와 겹치지 않는다(trylast wrapper가 해제한 뒤 arm) |
| S3-6 guard | **부분(PB-QTL-R2-01)** | 내 변이(r2 conftest 위, 정확히 한 번 편집) × guard 모듈 3행: MP-C(freeze 없음) `get_freeze_count() > 0` 실패, MP-D(수거를 모듈 끝으로만) weakref 생존, MP-E(배달을 모듈 끝으로만) `isValid` 참. 셋 다 **suite rc 1**이다. 그러나 MP-A(판별에서 `recoryn.ui` 뿌리 제거)는 rc 0이다. MP-B(호출 판별 제거)는 지금 tree에서 동치다(`importorskip` 등을 쓰는 모듈 0). guard는 CI core job에서 돈다(`testpaths=tests`, `-m` 거름 없음) |
| H-1·H-2 기록 | **수치 일치** | summary 8묶음의 rc 0, wall, tail, 시작 RAM·commit(모두 ≥ 6 GB)이 추록·보고와 같다. census 6묶음의 모든 모듈 끝은 닫힌·열린 유효 창 0, 설치 필터 목록 빔, 활성 타이머 0, unconfigure 때 freeze 0이다. 최상위 위젯 최댓값 390 / 82 / 6,340 / 1,470과 r2 390 / 6,340도 같다. H-1 run.diag 독립 재계수: BASE 남의 시험 도중 **93**, 정리 단계 4,587, 후보 **0**, 4,626(모듈 끝 39 + session 끝 4,587), 모두 MainThread, Fatal 0. pytest 시간 514.83 → 519.81 s(+1.0%) |
| 재현(분석 e2) | **성립** | `run_tree2.py`, GC 50·2·2, gsp03a 단독. 후보 4/4: 29 passed, Fatal 0, 남의 시험 도중 0, 정리 안 해제 39, NON-MAIN 0. BASE 2/2: 남의 시험 도중 44/회(TR 행의 KeyActivation 36 등, r1 검토와 같음), 이번에는 abort 없음 |
| 바뀐 모듈 LF·CRLF | **364 / 364 passed** | guard + T-1~T-3 + codec(`mod-lf` 42.4 s, `mod-crlf` 40.8 s) |

## 2. 발견

### PB-QTL-R2-01 (S3) — guard가 `recoryn.ui` 경로의 판별 회귀를 보지 못한다

- **사실:**
  - `recoryn.ui`로만 Qt에 닿는(PySide6·shiboken6를 직접 import하지 않는) 시험 모듈이 7개 있다.
    - `tests/integration/test_gsp07_derived_failures.py`, `test_model_bundle.py`
    - `tests/property/test_secret_lifetime_case_space.py`
    - `tests/unit/test_claim_basis.py`, `test_manual_models.py`, `test_pcm_playback.py`, `test_power.py`
  - G-01의 oracle `names_qt`는 코드의 Qt 이름 15개(QApplication·QWidget·MainWindow 등)만 본다. 이 7모듈은 그 이름을 쓰지 않는다.
  - 그래서 conftest 판별이 이 경로를 잃어도 G-01은 통과한다.
  - 이 모듈들은 Qt 객체를 실제로 만든다.
    - `test_power.py`가 `WindowsPowerFilter(QAbstractNativeEventFilter)`를 만든다. 분석 계측이 해제 thread를 추적한 클래스다.
    - `test_pcm_playback.py`는 `SinkPlayback`·`DesktopAI`를, `test_gsp07_derived_failures.py`는 `DesktopAI`를 만든다.
- **재현:** `g-MP-A`(`_QT_ROOTS`에서 `"recoryn.ui"` 제거)는 3 passed, rc 0이다. 같은 변이에서 판별이 빠지는 모듈은 위 7개다(정적 대조).
- **위험:** 이 회귀가 생기면 7모듈의 시험마다 배달·수거가 사라진다. 이 단위가 없앤 기제(남의 시험 도중 GC 해제)가 그 모듈에 돌아오는데 CI는 알지 못한다. 지금 tree에는 이 회귀가 없다. guard가 회귀를 드러내야 한다는 S3-6의 목적에 빈 곳이 남는다.
- **고칠 것(제안):** G-01의 oracle이 자기 AST walk로 "PySide6·shiboken6·`recoryn.ui`를 import하는(어떤 형태든) 모듈"도 Qt 모듈로 센다. 이름 집합과 합집합이다. 그러면 MP-A가 G-01에서 7모듈 누락으로 죽는다. 판별 구현은 conftest와 따로 쓴 것이어야 한다(지금의 `names_qt`처럼).

### PB-QTL-R2-02 (S3) — `-W error`에서 session 끝 경고가 터미널 요약 전체를 없앤다

- **사실:**
  - `pytest_sessionfinish`가 unfreeze → 배달 → 수거 → `collect_unraisable(session.config)` 순으로 돈다.
  - 모든 경고가 오류이면(`-W error`) `collect_unraisable`이 `PytestUnraisableExceptionWarning`을 던진다(pytest 9.2.0 `unraisableexception.py`:63-72).
  - 그 예외가 hook 밖으로 나가면, pytest `wrap_session`은 sessionfinish 호출에서 exit 예외만 잡는다(`main.py`:364-371). 그래서 터미널 요약(terminalreporter의 sessionfinish wrapper 뒤)과 `_ensure_unconfigure()`가 건너뛰어진다.
- **재현(얼린 순환 probe + 무관한 실패 시험 하나, `wf-*`):**

  | 실행 | stdout 끝 | 실패 내용 |
  |---|---|---|
  | `wf-cand-Werror`(후보, `-W error`) | `..F.`(진행 줄만) | 없음. "the failure the summary must report" 0회, short summary 없음. rc 1 |
  | `wf-base-Werror`(BASE, `-W error`) | `1 failed, 3 passed` | 있음. 경고는 요약 뒤 pytest 정리(`gc_collect_harder`)에서 traceback |
  | `wf-cand`(후보, CI 플래그) | `1 failed, 3 passed, 1 warning` | 있음 |

  - traceback의 conftest 틀은 `tests/conftest.py` 156행 `pytest_sessionfinish`다.
- **범위:**
  - CI(`-W error::ResourceWarning`)에서는 생기지 않는다. finalizer의 ResourceWarning은 unraisable을 거쳐 UserWarning 계열로 바뀌기 때문이다.
  - 저장소의 scripts·docs/collaboration·workflow·pyproject에 `-W error` 사용처는 없다.
  - 로컬 엄격 실행이나 `-W error::pytest.PytestUnraisableExceptionWarning`에서는 실패 보고가 통째로 사라진다. 원래는 요약 뒤에 나던 오류다.
- **고칠 것(제안):** `collect_unraisable`의 예외가 요약을 건너뛰지 않게 한다. 예를 들면 다음 두 가지다.
  - 예외를 잡아 두었다가 요약 뒤(`pytest_unconfigure` 등)에 다시 던지거나 exit status를 실패로 둔다.
  - 경고가 오류로 설정된 때는 pytest 자신의 정리에 맡긴다(r1 동작).
  - 고친 뒤 `wf-cand-Werror`가 실패 내용과 요약을 보이고 rc ≠ 0이어야 한다.

## 3. 관찰(차단 아님)

- **O-1:** session 끝 수거는 pytest-cov가 멈춘 뒤에 돈다(r1 검토 S3-3의 덧말). 얼린 객체의 finalizer에서만 실행되는 줄은 coverage에서 빠질 수 있다. docstring·보고에는 이 줄이 없다. 미미하다.
- **O-2:** G-02b는 G-02a에 기댄다. 단독 선택이면 skip이라 거짓 실패는 없다. 둘이 다른 순서로 돌면(무작위화 plugin) skip된다. 이 저장소는 그런 plugin을 쓰지 않는다.
- **O-3:** heavy-log의 "동시 실행(가벼움)" 가운데 CI-TIMING-05-FIX probe 반복은 내 실행이었다. HEAVY 한 번에 하나 규칙과 충돌하지 않는다(그 실행은 가벼움).
- **O-4:** P-3(최상위 위젯 잔여)는 r1과 같은 값이다. 판단은 root 몫이다.

## 4. 실행(이 PC, 한 번에 하나, 시작 직전 RAM ≥ 6 GB · commit ≥ 6 GB 단언, 31회: RAM 10.6~11.9 GB, commit 6.1~7.0 GB)

| 실행(`runs/`) | 결과 |
|---|---|
| `e2-cand`(4) / `e2-base`(2) | 29 passed ×6, Fatal 0. 재계수는 §1 |
| `mod-lf` / `mod-crlf` | 364 / 364 passed |
| `g-cand`, `g-MP-A`~`g-MP-E` | 3 passed / MP-A 3 passed / MP-B 3 passed / MP-C·D·E 1 failed(G-02b) |
| `h-cand`, `h-cand-crlf`, `h-MP-G` | dump 1 / 1 / 0, 모두 1 passed |
| `w-cand`, `w-MP-W`, `w-base` | 1 warning(summary) / summary 0, stderr / summary 0, stderr. 모두 rc 0 |
| `w-*-Werror`, `wf-*` | §2 PB-QTL-R2-02 |
| `t-base`, `t-cand`, `t-base-2`, `t-cand-2` | 43.02 / 44.16 / 42.63 / 44.99 s(332 passed) |
| `collect-qt` | 57모듈 8,770 |

- **운영:**
  - 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0, HEAVY 0
  - 쓰기는 이 폴더와 scratch(실행 tree, 실행마다 지움, 잔여 0)뿐이다. p9 산출과 root r1 산출은 읽기만 했다.

## 비작성자 재확인 r3(rcy-claude-pb, root 배정 r226, ACCEPTABLE S3 0, 검토자가 쓴 파일) 원문

ACCEPTABLE — OPEN S0 0 · S1 0 · S2 0 · S3 0. TEST-QT-LIFETIME-01 r3 비작성자 재확인(rcy-claude-pb, root 배정 r226, 작성 p9).
- **PB-QTL-R2-01 닫힘:** 내 변이 MP-A(판별에서 `recoryn.ui` 뿌리 제거)가 이제 guard G-01에서 7모듈 누락으로 suite rc 1이다. MP-C·D·E(freeze·수거·배달 회귀)도 그대로 G-02b에서 잡힌다.
- **PB-QTL-R2-02 닫힘:** `-W error`에서 session 끝 finalizer 경고가 생겨도 다음이 지켜진다.
  - 무관한 실패의 내용과 short summary가 남는다.
  - 경고는 요약 안 conftest 절로 나오고, rc는 1이다.
  - 실패 시험이 없어도 rc 1이다.
  - CI 플래그에서는 r2와 같이 warnings summary에 들어간다.
  - r2 동작으로 되돌린 변이(MP-X)에서는 요약이 다시 사라진다.
- **약화 없음:**
  - conftest는 r2와 같은 정의 11개(판별·시험마다 정리·시한)를 그대로 두고 `pytest_sessionfinish`만 바꿨다.
  - guard는 G-01 판별 조건만 넓혔다(합집합). 단언과 G-02a·b는 같다.
- **제품 bytes 0**, 바뀐 모듈 364(LF·CRLF)
- P-3은 판정 r3에 따라 이 단위 밖(TEST-QT-LIFETIME-02)이다.
- 검토자 판정이며 최종 승인 아님

# TEST-QT-LIFETIME-01 r3 재확인(pB)

## 0. 입력

| 항목 | 값 |
|---|---|
| 대상 | `r3/report.md` `ee349256`, 추록 A-4 `d43f4842`(11:38:05Z), `r3/candidate/`(5), `r3/candidate.diff` `606e8a40`, `r2-to-r3.diff` `889bdff4`, spec `0761628d`, `conftest-ast.json` `941b97dd` |
| 근거 | 내 r2 재확인 `../review-pb-r2/report.md` `90b3378f`(PB-QTL-R2-01·02), 판정 `../decisions-r3.json` `c1839257`(P-3 제외) |
| 기준 | `c8b9833` |
| 내 도구 | `tools/run.py` `3d34c005`(r2 검토 실행기를 r3 후보로 바꾸고 변이 MP-X·MP-Y를 더함), `tools/static_r3.py` `470f36ea` → `static-r3.json` `a8a09652` |
| 다시 쓴 probe(읽기만) | `../review-pb-r2/probe/` 멈춤 plugin `f365614e`, 얼린 순환·실패 시험 3개 |

## 1. 지정 항목

| 항목 | 판단 | 근거 |
|---|---|---|
| PB-QTL-R2-01: guard가 `recoryn.ui` 뿌리가 빠지는 회귀를 잡는가 | **닫힘** | `g-MP-A`: 1 failed(G-01), `Left contains 7 more items, first extra item: 'integration/test_gsp07_derived_failures.py'`, suite rc 1(r2에서는 rc 0) |
| | | `g-MP-C`·`D`·`E`: G-02b 실패(`0 > 0`, weakref 생존, `isValid` 참)로 r2와 같다. `g-MP-B`(호출 판별 제거)는 r2처럼 지금 tree에서 동치다(그 형태의 모듈 0) |
| | | 판별 자체: r3 conftest의 판별은 169모듈 중 57이 참이고, 내 판별기와 차이 0이다 |
| PB-QTL-R2-02: `-W error`에서 session 끝 경고가 요약을 지우지 않는가 | **닫힘** | 아래 표 |
| r2→r3 약화 없음 | **성립** | conftest는 바뀐 정의가 `pytest_sessionfinish` 하나다. 더한 것은 `_session_errors`·`pytest_terminal_summary`·`pytest_unconfigure`이고, 같은 것은 11개다(`_imports_qt`·`_module_uses_qt`·`pytest_runtest_protocol`·`_watched` 포함). sessionfinish는 unfreeze → 배달 → 수거 → `collect_unraisable` 순서가 그대로이고 그 호출만 `try`로 감쌌다. guard는 바뀐 정의가 G-01 하나다. 그 단언 3개는 AST가 같고, 누락 집합의 조건만 `names_qt or imports_qt`(합집합, 더 엄격)다. G-02a·b를 포함한 9개는 같다. T-1~T-3 3파일은 r2 bytes 그대로다 |
| 제품 bytes 0 | **성립** | 후보는 시험 5파일뿐이다. `candidate.diff`가 새 `c8b9833` archive에서 5/5 bytes로 왕복하고, CR 0이다. 모든 실행 tree의 `src/**/*.py`가 `c8b9833` blob과 같다(17/17) |
| 그 밖 | **유지** | 시한 probe `h-r3`: `Timeout (0:00:01)!` 1회(S3-5 그대로). e2 `e2-r3`: 29 passed, 남의 시험 도중 해제 0, 정리 안 39, 모두 MainThread. ruff check·format 5파일 통과 |

- **PB-QTL-R2-02 probe**(`review-pb-r2/probe`의 순환 보유 → Qt 한 행이 얼림 → 무관한 실패 → 순환을 놓음. `w0`은 실패 시험을 뺀 판):

  | 실행 | rc | 실패 문구 | short summary | conftest 절 | warnings summary | stderr traceback | 마지막 줄 |
  |---|---|---|---|---|---|---|---|
  | `wf-r3-Werror` | 1 | 있음 | 있음 | **있음** | — | 0 | `1 failed, 3 passed` |
  | `wf-r3`(CI 플래그) | 1 | 있음 | 있음 | — | 있음 | 0 | `1 failed, 3 passed, 1 warning` |
  | `w0-r3-Werror` | **1** | — | — | **있음** | — | 0 | `3 passed` |
  | `w0-r3`(CI 플래그) | 0 | — | — | — | 있음 | 0 | `3 passed, 1 warning` |
  | `wf-MP-X-Werror`(가둔 예외를 다시 던짐 = r2) | 1 | **없음** | **없음** | — | — | 2 | `..F.`(진행 줄) |
  | `wf-MP-Y-Werror`(요약 절을 쓰지 않음) | 1 | 있음 | 있음 | 없음 | — | 2(unconfigure 대체 출력) | `1 failed, 3 passed` |
  | `w0-MP-W`(CI 플래그, `collect_unraisable` 호출 제거) | 0 | — | — | — | **없음** | 1 | `3 passed` |

  - r2 재확인의 `wf-cand-Werror`(r2: 진행 줄만, 실패 문구 0)와 비교하면 r3는 요약을 지킨다.
  - MP-X는 그 갈래가 요약을 지키는 유일한 이유임을 보인다. MP-Y는 요약이 없을 때의 unconfigure 대체 출력이 동작함을 보인다. MP-W는 CI 플래그의 S3-4 동작이 그 호출에 걸려 있음을 보인다.

## 2. 관찰(차단 아님)

- **O-1:** `-W error`이고 실패 시험이 없는 실행(`w0-r3-Werror`)은 마지막 줄이 `3 passed`인데 rc 1이다. 이유는 그 위 붉은 conftest 절에 있다. BASE도 같은 조건에서 rc 1이다(r3 보고 `w0-base-Werror`).
- **O-2:** guard docstring 한 줄이 100자를 넘는다. ruff는 통과한다(docstring은 format 대상이 아니고, lint 선택 규칙 밖).
- **O-3:** P-3과 pytest-cov 관찰(r2 O-1)은 r3 보고 §4에 남는 것으로 적혀 있다. 판정 r3에 따라 P-3은 TEST-QT-LIFETIME-02다.

## 3. 실행(이 PC, 한 번에 하나, 시작 직전 RAM ≥ 6 GB · commit ≥ 6 GB 단언, 17회: RAM 11.3~11.9 GB, commit 6.4~7.1 GB, HEAVY 0)

| 실행(`runs/`) | 결과 |
|---|---|
| `g-r3`, `g-MP-A`~`g-MP-E` | 3 passed / MP-A G-01 실패 / MP-B 3 passed / MP-C·D·E G-02b 실패 |
| `wf-*`, `w0-*` | §1 표 |
| `h-r3` | dump 1, 1 passed |
| `e2-r3` | 29 passed, 재계수 §1 |
| `mod-lf` / `mod-crlf` | **364 / 364 passed**(guard + T-1~T-3 + codec) |

- **운영:**
  - 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0
  - 쓰기는 이 폴더와 scratch(실행 tree, 실행마다 지움, 잔여 0)뿐이다. p9 산출과 내 r2 검토 산출은 읽기만 했다.
