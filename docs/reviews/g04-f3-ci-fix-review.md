# G04-F3-CI-FIX 제품 독립 검토

이 문서는 비작성자 w5:pA의 원문을 아래부터 byte 그대로 수록한다. 시험 수정 작성은 w5:p9, 문서 검토는 w5:p8, 최종 인수·공개는 rcy-claude04다(D04). 머리말은 제품 body 전체 재승인이나 S2 해결·정확 tree QA/CI 완료 판정이 아니다.

- 진단 `build/g04-f3-ci-d24-diagnosis/diagnosis.md` raw SHA `178942df19d0f4b7fa1cc44d4fd61079471f4f9c5f2596a6b10a52b3a9b379ce`: D24 CI46829485506 core3.13의 관리 root3.54초 FAIL, root 안 SQLite commit 지연이 다른 녹음 writer를 막는 기전의 격리 재현을 구분했다. CI의 실제 native I/O/선점 원인은 미확정이다.
- root 판정 raw SHA `a9847b02b60a4a4bb1838265155739331af083265561d8987b282a45f544a191`: 상한 확대 C안 기각, B안 시험 수정 채택. 제품 경계 재설계 A안은 G04-F3-HOLD(S2 OPEN)로 별도 추적하며 B안으로 해결했다고 하지 않는다.
- BASE `2688a04a442fbcaa872fd3cec24214f93113ef0e`, 후보 시험1파일 LF72731B/SHA `1faa2ee02a342380995171d3361ce1d2b0de70c354d7fb5c3ddcab6bc8c17ede`. p9 report `e35a17ae4d36e43699341ea7d5607d1aee34a4a07efc50a92f4ba691413faee2`, seal `5a5814dfd5a5968d0ca1b21f3f58db80c91bcdc1cc7f2b7cadf46689d7e25185`.
- 검토 판정 r1 `build/g04-f3-ci-fix-product-review/report.md` raw SHA `ba537449f38bd5682e4bef6c9934ad7b9fcefb87f9fd25f4a2e347b185e51ff3`: ACCEPTABLE·새 OPEN0, LF/CRLF 각63 PASS, private probe4 PASS, KILLED6(구조5+산술1). 게시 원문은 pA의 r2 `report-r2.md` raw SHA `e3a88acdda86b80a4d472ace34f5ea19dffb50a009d404664c79d73bcba8a3fc`다. 링크4개를 inline code 경로로만 바꾼 형식 정정이며 판정·수치·문장은 동일하고 r1은 보존한다. M6는 private 손 산술 검출이며 PERF 시간 단언의 검출로 확대하지 않는다.
- S는 실제 SQLite 호출 wall이며 CPU/선점·향후 Python callback도 포함할 수 있다. 현재 Library 등록 부재와 UDF 한계 probe를 구분한다. 원 CI/작성자 fault는 재실행한 것이 아니고, 정상 drop0 관측을 유실0 보장으로 확대하지 않는다.

기존 위험의 책임은 root, 설계는 Codex 별도 배정, 기한은 G3 성능 예산 게이트·v1 release candidate 전, 해소 조건은 경계 재설계와 독립 검토다. build/TEMP는 로컬 근거 위치이며 원문은 수정하지 않는다.

<!-- R1 원문 시작 -->

**ACCEPTABLE — 이 단위 새 OPEN: S0 0 / S1 0 / S2 0 / S3 0. 기존 G04-F3-HOLD(S2)는 미해결.**

# G04-F3-CI-FIX-PRODUCT-REVIEW-R1

검토 w5:pA, 작성 w5:p9, 최종 인수 root. 이번 진단·B안 수정의 비작성자로 delta를 검토했다. 기존 제품 body 전체 재승인·S2 경계 수정·D25 공개 승인이 아니다. 새 발견/정정 요청은 없으므로 G04F3P-NN 결함 ID는 생성하지 않았다. D04/소유 범위를 지켰으며 원 후보·공유 src/tests/docs/배정표·Git·다른 pane 입력·위임·네트워크/실장비/모델/Vault 호출0이다.

## 범위·계측 판정

- **B안만이다.** BASE2688a04a442fbcaa872fd3cec24214f93113ef0e의 원 test AST와 대조했다. 달라진 기존 선언은 RootHoldMeter와 PERF 함수, 새 helper는 SQLiteCallMeter/watch_management_work뿐이다. 다른 기존 함수/클래스·PERF decorator/3 ID·inventory7200/finalize900·86400000frame/recover900·상한0.5·safety300·기존 정상 결과 단언은 보존됐다. 바뀐 옛 assertion은 management_holds의0.5 판정 한 곳이며 A=T−S로 대체됐다(`build/g04-f3-ci-fix-product-review/scope-audit.json`). 정상 후보 제품 src 의미 변경0이다. 주석/보고는 G04-F3-HOLD를 해결했다고 주장하지 않는다.
- **S는 실제 호출 wall의 합집합이다.** 후보 `test_unfinished_recovery.py:235~252,308~336`은 먼저 인자/주변 Python을 실행한 뒤 실제 callable 구간만 타이밍하며 finally에서 예외 때도 기록한다. SQL-depth로 중첩을 한 번만 세고 최외곽 hold마다 누계를 초기화한다. 독립 손 clock T1.0/S0.5/A0.5 및 다음 T0.2/S0/A0.2가 PASS했다. 모든 실제 hold에서0≤S≤T, T−S=A, SQL 호출별 seconds 합=S도 재대조했다. 실제 memory SQLite의 execute/executemany/executescript/cursor self 반환/iteration/fetch/commit/rollback/close·DB 상태와 native 예외 객체 identity도 PASS다. 범용 connection 프록시 전체 API가 아니라 이 PERF 경로의 메서드 전달을 검증한 것이다.
- **Python callback 한계를 분리했다.** archive src 전체7개 sqlite3.connect 경로에 factory/detect_types override가 없다. Python UDF/aggregate/window/collation/trace/progress·global adapter/converter 등록도 없다. Library 연결은 `storage/library.py:284~286`의 표준 연결+C 구현 sqlite3.Row다. 유일한 callback 등록은 `jobs/__init__.py:742,747`의 별도 JobStore `_db` authorizer이며 Library._connection과 다른 연결이다. 다른 row_factory는 Row 또는 None이고 text_factory 변경도 없다(`build/g04-f3-ci-fix-product-review/callback-audit.json`). 합성 연결의 실제 Python UDF를 실행하고 fake clock0.6을 증가시키면 S0.6/A0이 되는 것도 직접 확인했다. 이는 callback이 생기면 그 시간도 S로 빠진다는 사실이며 현재 Library의 등록 부재와 구분한다. 향후 callback/factory/custom adapter를 도입하면 이 분류를 재검토해야 한다. 현재는 주변 관리 Python을 S에 포함할 호출 경로를 찾지 못했다. S는 native fsync/CPU 전용 시간이 아니라 SQLite 호출 wall이며 그 안 선점/SQLite CPU도 포함한다.
- **다른 connection은 보수적으로 남는다.** `storage/_coordination.py:126`, `library.py:460` 등의 별도 read 연결은 감싼 `_connection`이 아니므로 S에 포함되지 않는다. root 안에서 쓰면 그 wall이 A에 남는다. JobStore/ContentStore/security 연결도 별도다.
- **구조 감시는 SQL timer와 독립이다.** 후보339~400행은 verify_bundle/scan_prefix/inspect·media open과 iterdir/scandir/listdir를 모두 감시한다. 원 code bytes를 고정한 `_list_journal`의 직접 caller code identity와 정확 deletion-journal 경로를 함께 확인해 os.scandir만 예외로 둔다(후보370~378, BASE library.py927~935). 실제 원 메서드/정확 경로 허용1, 같은 경로의 다른 caller 거부1, 원 code지만 다른 경로 거부1이 PASS했다. 정상 PERF의 allowed0을 허용 분기 실행 증거로 바꾸지 않았다.
- **양성·출력도 유효하다.** PERF 각 입력은 실제 media/폴더 작업을 수행하고 root 밖 media>0·walk>0을 따로 단언한다(후보560~569). inventory는 inspect7203·iterdir/scandir10씩, finalize는 inspect1800/verify3600/scan3600·walk12씩, recover는 inspect900/verify1800/scan1800·walk8씩이 LF에서 관측됐다. 중첩 감시의 건수를 고유 I/O로 합산하지 않는다. listdir의 정상 밖 count0은 별도 inside 변이로 검출했다. 후보533~571에서 T/S/A·SQL 호출명/count/seconds·drop을 JSON 출력하고 T≥50ms의 stack을 남긴다. 다음 assertion 실패 때 pytest captured stdout에도 남는다. 통과한 CI의 captured 출력까지 별도 artifact로 게시되는지는 이번 검증 범위가 아니다.

## 실제 독립 실행

각 case는 새 archive 사본이며 후보1만 overlay했다. LF는 text LF, CRLF는 text CRLF 체크아웃 조건이고 `.gitattributes`의 license/golden3 `-text`는 raw 보존했다. 각 체크아웃의465 tracked 입력 map과 실행 후 bytes가 같고 정상 비후보464파일을 보존했다. CRLF candidate의 LF 정규화 SHA도 원1faa2ee0…와 같다. 모든 mutant는 별도 사본/단일site이며 정역 patch와 원 bytes 복구를 확인했다(`build/g04-f3-ci-fix-product-review/mutation-reverse-audit.json`).

| 실행 | 수집/PASS/FAIL/error/skip | phase | pytest / child wall |
| --- | --- | ---: | ---: |
| LF 모듈 | 63/63/0/0/0 |189 PASS|122.132s /125.930s|
| CRLF 모듈 |63/63/0/0/0|189 PASS|119.219s /122.828s|
| 독립 private probe4 |4/4/0/0/0|12 PASS|별도 process3.473s|

LF/CRLF node 집합은 동일한 원63이며 xfail0·각 setup/call/teardown1이다. 새 영구 node/제품 분모 증가0이고 probe4는 build 검증이다. LF 정상3행을 변이1~5의 공유 선행 control로, probe의 union PASS를 M6 control로 명시 결속했다. control을 변이마다 새로 반복했다는 뜻이 아니다. parent/직접 base child PPID·actual library import/globals·cwd/rootdir/config/PYTHONPATH를 case별 확인했다. Python3.13.1, -B/ResourceWarning error/cacheprovider0/offscreen/offline·socket 연결/DNS 차단이다. 실제 nested crash child도 같은 사본 PYTHONPATH를 상속하는 원 모듈 시험을 그대로 실행했다. full/coverage/wheel/실3.11·CI3.13.17 동일 환경 검증은 아니다.

아래 T/S/A는 **같은 최장 T hold**의 값이며 Amax는 별도 최댓값이다. 모든 정상 구조 inside0·media/walk 양성>0·drop0이었다. 이 drop0 관측을 저장 계층 유실0 보장으로 확대하지 않는다.

| 조건/행 | T | 같은 S | 같은 A | Amax |
| --- | ---: | ---: | ---: | ---: |
| LF inventory |0.001038|0.000100|0.000939|0.000939|
| LF finalize |0.004012|0.001503|0.002509|0.002593|
| LF recover |0.002866|0.000987|0.001879|0.001879|
| CRLF inventory |0.001067|0.000101|0.000966|0.000966|
| CRLF finalize |0.003692|0.001421|0.002271|0.002271|
| CRLF recover |0.002720|0.000827|0.001893|0.001893|

원 XML/log/측정/phase/출처는 `build/g04-f3-ci-fix-product-review/{LF,CRLF,PROBES}/`다. 자세한 집계는 `build/g04-f3-ci-fix-product-review/final.json`에 있다.

## 단일 변이6

모두 정상 control PASS 뒤 실제 call assertion FAIL, setup/teardown PASS·error/skip0이다. M1~M5는 원 PERF node의 구조 단언, M6는 **실제 helper를 부르는 private 손 산술 probe**다. M6까지 PERF0.5 단언이 잡았다고 부르지 않는다.

| label | 한 site/목표 | control | 실제 첫 실패·분류 | child wall |
| --- | --- | --- | --- | ---: |
| M1 | unfinished_inventory body를 root 안으로/inventory7200 | LF inventory | 후보560 inside0, KILLED. Amax3.239482/inside7215 |15.004s|
| M2 | finalize_unfinished body를 root 안으로/finalize900 | LF finalize | 후보560 inside0, KILLED. Amax10.965464/verify·scan 각각3600 |40.232s|
| M3 | recover_session body를 root 안으로/recover900 | LF recover | 후보560 inside0, KILLED. Amax5.579714/verify·scan 각각1800 |33.340s|
| M4 | _inventory 입구 root 안 실제 sessions scandir1 | LF inventory | 후보560 walk.scandir1, KILLED. Amax0.000812<0.5 |15.158s|
| M5 | 같은 곳 root 안 실제 sessions listdir1 | LF inventory | 후보560 walk.listdir1, KILLED. Amax0.000795<0.5 |15.087s|
| M6 | S를 SQL 합 대신 전체 elapsed로 오분류 | 정상 union probe | review_probes.py35 손 S0.5 assertion, KILLED |2.862s|

KILLED6(구조5+산술1), MASKED0/SURVIVED0/CONTROL_BROKEN0/실행 INVALID0이다. M1~3은 시간도0.5보다 컸지만 실제 첫 실패는 구조 단언이다. M4/5는 시간만으로 잡지 못할 빠른 우회를 구조로 검출했다. M1~3 drop은33600/404160/144960으로 원 측정에 보존했다. 이것은 의도적으로 되돌린 heavy-work 변이의 값이며 정상 제품의 native commit 위험 종결 근거가 아니다. mutation은 최대6 그대로·반복0이며 원 작성자의 제안/실행과 구분했다.

## 고정 입력·실패 이력·미검증

| 원 입력 | raw SHA256 |
| --- | --- |
| p9 report | e35a17ae4d36e43699341ea7d5607d1aee34a4a07efc50a92f4ba691413faee2 |
| p9 seal | 5a5814dfd5a5968d0ca1b21f3f58db80c91bcdc1cc7f2b7cadf46689d7e25185 |
| p9 plan | d929e112922709d0b7a27a15f151a42153e0d2cd69bfcd85e6aa721098ab8c4f |
| candidate.patch | ef006a138980705185896d02db218111016992005584a192492671b2b52f1d4e |
| p9 results | 1f98450cd2eb2330f6596657066fce81190b72500c76e5da07ce5ae6ad6c2bd1 |
| candidate 72731 LF B | 1faa2ee02a342380995171d3361ce1d2b0de70c354d7fb5c3ddcab6bc8c17ede |
| root verdict | a9847b02b60a4a4bb1838265155739331af083265561d8987b282a45f544a191 |
| 독립 execution-input | 088481564a6fed18d8cab5afd23c5f1d907a311eec2d59c9dd324f30b53b3329 |

원 작성자 봉인44개는 전후 불변이다. 원 CI46829485506의3.54초 FAIL과 p9 진단178942df…·commit4/outside06 증거를 읽었고 **재실행하지 않았다**. 원 FAIL을 PASS로 소급하지 않는다. 독립 실행 예상 밖 FAIL/수집 오류/timeout/skip0·자동 재시도0이다. read-only seal 감사의 최초 상대 경로 FileNotFoundError1은 `static-read-invalid1.json`에 보존하고 Path.resolve로 정정했다(제품/시험 호출·재실행0). 이는 mutation INVALID나 제품 결함이 아니다. 분류 정정은 없었다. 기존 global ignore 권한 경고도 설정 변경 없이 보존했다.

남은 것: p9 문서 초안/비작성자 문서 검토, 정확 tree QA/full/coverage/wheel/지원 Python/새CI·원격, G04-F3-HOLD의 실제 제품 경계 재설계와 CI3.54초 직접 원인 판별. 이번 B안 PASS는 물리 root 보유0.5초/저장 유실0·S2 해결을 뜻하지 않는다. Codex 한도 화면은 나타나지 않았다. 본 보고/증거를 동결하고 root 인수를 기다린다.
