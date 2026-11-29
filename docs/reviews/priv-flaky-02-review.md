# PRIV-FLAKY-02 CI 불안정 시험 동기화 수정 검토

T-P01(`3ef592a`) CI run 46205297272의 core(3.13)에서 `tests/ui/test_local_server_notice_ui.py::test_server_notice_and_facts[GS04-L-003]`이 1건 실패했다(1 failed / 30846 passed). `inject()` 직후의 `settle_privacy`가 5초 제한을 넘겼다. core(3.11)과 optional-runtime은 성공했고 제품 코드는 T-P01과 같다. 수정자는 w5:p9, 비작성자 검토자는 w5:pB, 배정과 인수는 오케스트레이터 rcy-claude04다.

root 진단(가설 H1): T-P01의 `settle_privacy`는 첫 호출에서야 receipt observer를 `work_ready`에 연결한다. backend가 그 전에 이미 emit한 view 응답은 panel 자신의 slot에만 전달된다. 그러면 그 kind는 현재 요청의 receipt를 얻지 못하고, 새 요청도 생기지 않는다. 결정적 탐침에서 미전달 응답은 시간 초과(TIMEOUT), 전달한 대조군은 완료(SETTLED)로 H1이 실재함을 보였다. 같은 모듈의 동시 10개×6회 스트레스는 60/60 PASS로 자연 재현이 없었다. 그래서 CI 실패가 정확히 H1 경로였다고 단정하지 않는다.

수정은 시험 helper의 첫 연결 전 bounded 대기 1개(backend idle·view pending 0)와 결정적 회귀 6행(pending kind 부분집합 3 × 전달 전/후 2)이다. 제품 source 변경은 0이다.

이 문서는 pB의 검토 보고를 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다.

- R1 원문: 원 파일 `build/priv-flaky-02-review/report.md` raw SHA256 `9f6cfcd68d698ad5e26a6943ea1811aa5f1546fe9285c7e644481d278a86a5f1`. H1 원 실패의 독립 재현과 후보 해소, command/stale/timer/CHECKING 경계, T-P01의 scope·정산·weakref·닫힘 보장을 확인해 ACCEPTABLE, 신규 OPEN 0이다.
- 작성자 증거: `build/priv-flaky-02/report.md` raw SHA256 `0cef240e448674d79377568fde4c876afb2d337fad0e67d8f9f16caebcdf81c8`, 후보 LF SHA256 `859555b9f0f07cb7d86cd60de26d15d41cdfa5e68516fc39a0e13b68a3e2ae96`, settle_privacy 사용 11모듈 2330 PASS.
- root 진단: `build/priv-flaky-02-probe/diagnosis.md`.

보고에 나오는 `ui/main.py` 종료 callback의 삭제된 QTimer RuntimeError(비단언 stderr)는 HEAD helper에서도 나는 기존 현상이다. 이 수정의 회귀가 아니며, 자연 발생 원인은 미확정인 후속 S3 관측으로 남긴다. build·TEMP 경로는 Git 정본이 아닌 로컬 증거 위치다. 이 검토는 시험 동기화 결함에 한정되며 모든 thread interleaving의 안전을 증명한 것이 아니다.

<!-- R1 원문 시작 -->

# PRIV-FLAKY-02-R1 독립 검토

**ACCEPTABLE / 신규 OPEN0.** 작성자 w5:p9, 독립 검토 w5:pB, 최종 종결·공개 권한 rcy-claude04. 후보 helper가 H1의 실제 유실 경로를 닫고 기존 T-P01 보장을 유지함을 작은 독립 실행으로 확인했다. 기존 QTimer 종료 오류는 아래 한계와 함께 별도 관측으로 남긴다.

기준은 T-P01 `3ef592ad671508015d59b1193501babf3d8845d4`다. 후보는 `tests/ui/test_secret_lifetime_ui.py` 40248B/raw=LF SHA256 `859555b9f0f07cb7d86cd60de26d15d41cdfa5e68516fc39a0e13b68a3e2ae96`. 작성자 report `0cef240e…`/seal `8c17872a…`의57파일 raw/size를 확인했다. HEAD helper LF9d226bc0와 archive의 CRLF raw는 구분했다.

## H1과 남은 연결 창

추가 코드는 첫 receipt 연결 **전**의 bounded idle/pending0 대기 한 개다. 그 호출을 AST에서 제거하면 HEAD helper와 정확히 같다. 기존 함수·Assert AST80개·timeout 인자·receipt/weakref/닫힌 panel 분기는 동일하고 신규 함수는 유한 회귀1개(6행)다. 제품 source 변경0이다.

pre-connection view는 emit 후에도 GUI가 적용하기 전까지 pending을 유지한다. 새 drain은 원 slot이 응답을 적용할 때까지 기다린다. observer 연결과 bootstrap 사이에는 main-thread event dispatch가 없고, bootstrap의 새 응답은 연결 후 emit된다. 따라서 이전 emit의 미관측 receipt를 새 bootstrap이 건너뛰는 H1을 막는다.

command 응답은 receipt 대상 view가 아니며, 그 GUI callback이 나중에 만드는 view는 연결 후 관측된다. stale view가 재요청하면 pending을 다시 세우므로 drain 또는 연결 후 receipt 단계가 기다린다. retry timer가 이미 due인 경우와 첫 CHECKING 결과가 재조회되는 경우도 같은 순서로 확인했다. 모든 interleaving의 증명이나 CI 당시 타이밍 복원은 아니다.

별도 harness는 최초 helper를 호출하지 않고 actual panel을 준비한 뒤 DirectConnection Event와 backend Condition으로 emit/worker 완료를 고정했다. sleep 경쟁·결과 stub·기대 수선은 없다.

| 직접 실행 | 결과 |
| --- | --- |
| HEAD 독립 H1 | 기존 emit만 완료한 view에서 bounded timeout·STT receipt 누락 재현(예상 확인 PASS) |
| 후보 독립5경로 | view/queued command/stale 재요청/due timer/CHECKING 모두 실제 현재 receipt2로 완료 |
| 신규6행 HEAD | target3 call FAIL/control3 PASS, setup/teardown PASS·error/skip0 |
| 동일6행 후보 | 6 PASS |
| 기존 T-P01 독립 대조 | 원231행·다른 kind CHECKING의 거부 scope 반례·panel lifecycle 모두 PASS |
| 좁은 영향 회귀 | GS04-L-003, 기존 scope 회귀, G12-F-098, 정산 관련3건 모두 PASS |

신규6행은 현재 두 kind의 nonempty pending subset3 × 전달 전/후2다. 모두 구성 가능하며 비어 있는 subset은 이 H1 분할 밖의 기존 quiescent 경로다. HEAD/후보의 신규 회귀 AST와 oracle는 같고 HEAD helper AST만 원본이다. 원 실패는 helper의 bounded call AssertionError이며 setup/import 오류가 아니다. 형식 분모나 기존 제품 기능 분모를 늘려 승인하지 않는다.

## T-P01 보장과 출처

후보 독립 실행9 PASS와 좁은 제품 시험12 PASS에서 완결 XML·phase63 PASS·error/skip0을 확인했다. warm helper6회 실제 조회0·양쪽 confirm_actual 보존·panel별 receipt 분리·패널당 weakref callback1개·닫힌 panel 조회0도 동일한 동결 probe로 확인했다. 최초 bootstrap/기존 CHECKING retry의 명시 조회와 정상 이후 호출의 불필요한 강제 조회를 구분한다. QObject의 모든 cycle과 최종 GC 시점을 보장하지 않는다.

모든 실행·TEMP/TMP·pytest 임시는 `build/priv-flaky-02-review/` 아래다. BASE458파일 사본4개에서 대상 파일만 overlay했고 비소유457 raw는 종료에도 같았다. 실제 base interpreter 직접 spawn·PPID 단일 hop·명시 venv pytest 경로·helper import/code/globals SHA·copy cwd/rootdir/config/PYTHONPATH를 기록했다. socket/subprocess 금지 이벤트0, 자동 retry0이다. 사본 준비 포함 경과는 HEAD 독립4.640초/후보 독립4.855초/HEAD6행7.247초/후보 좁은12행6.287초다.

11모듈 전체를 다시 실행하지 않았다. 작성자2330 고유 node·6990 phase PASS·error/skip0은 봉인 XML/JSON의 읽기 감사로 분리했다. 작성자 Ruff/format/mypy 결과도 재실행으로 소급하지 않았다. 기존2324+신규6이라는 산술과 사용처11모듈은 일치한다.

## 비단언 QTimer stderr

작성자 전체 log에는 실제 `ui/main.py:468 success → :1482 closed → timer.stop()`의 삭제된 QTimer RuntimeError가 있다. XML PASS와 stderr 무오류를 같은 뜻으로 취급하지 않았다.

작은 대조에서는 HEAD와 후보 사본의 **실제 MainWindow.closeEvent/operation 및 실제 Task finished Qt signal**을 사용했다. fixture receiver와 정지 pool로 shutdown body 실행을 보류하고 실제 QTimer를 삭제한 뒤 finished를 전달했다. 두 사본 모두 같은 success468/closed1482의 실제 RuntimeError를 관측했다. 함수·제품 raw도 같다. 따라서 후보 helper가 없어도 존재하는 종료 경계의 결함이며 helper 수정의 신규 regression 근거는 아니다.

이 대조는 실제 MainWindow 전체 생성/파괴의 자연 타이밍을 재현한 것이 아니다. 실제 shutdown body를 실행하거나 다른 세션/서버를 종료하지 않았다. 전체 log에서 왜 그 timer가 먼저 삭제됐는지는 **미확정**이다. 기존 S3 후속 관측으로 넘기며 본 후보의 신규 OPEN으로 세지 않는다. 제품 수정은 하지 않았다.

## 결론

H1의 결정적 원 실패와 후보 성공, command/stale/timer/CHECKING 경계, T-P01의 scope·정산·weakref/닫힘 보장을 확인해 **ACCEPTABLE**로 보고한다. 새 S0~S3 OPEN은 없다. 기존 Qt 종료 오류의 자연 원인, 실3.11/full/coverage/wheel/새CI·원격·실장비·실서비스는 미검증이다. 공유 tests/src/docs·배정표·Git쓰기·다른 pane 입력0이며, 최종 인수까지 산출물을 동결한다.
