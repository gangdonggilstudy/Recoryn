**BLOCKED — G04-F3-HOLD-U2-FIX-R13 / R13HAND01 기존 시험 계약 결속 판정 필요**

작성 pA / 비작성자 제품 검토 pB / 최종 인수 rcy-claude04. root decision-r12-ack01.json(460dd1b7…)을 구현했다. BASE cf1e561, 정확23(runtime7+시험12+p9 문서4), 기능86+감사3=89·formal ID/분모 불변. R12 원713 봉인·보고·실패는 보존하며 공유/Git/배정표/다른 pane/위임/네트워크 쓰기0이다. 자기 최종 승인0.

## 완료된 query-only 구현

outer 비capture get_session/chunks/sessions_page와 이를 쓰는 list_sessions에 query-only read를 결속했다. 실제 owner/run registration/instance/epoch·fence stamp를 전후 대조하고, 같은 readonly R transaction의 session/chunk/page·삭제 rows에서 반환한다. 미commit 값이나 fenced RAM-only 값을 반환하지 않는다. 실제 target journal/DB 삭제와 RAM negative는 거부/제외하며 page의 기존 history·cursor 계약을 유지한다.

query-only proof는 fence를 삭제하지 않고 drain ACK를 만들지 않는다. 별도 immutable private cut/result는 write/control API에 공급하지 않는다. 기존 _live, 엄격 제어/쓰기의 owner/run/실 ACK·instance/epoch·삭제·동일 stamp 규칙은 유지한다. nested SQL/capture bound/control/registration에는 이 proof가 진입하지 않는다. 초기 fast check 뒤 fence가 생긴 경우도 별도 R proof로 재검증한다.

경합·변경은 원1초 안, 최대1000회 추가·1ms 간격으로 root 밖에서 재관측한다. 실제 R 오류와 공개 원 오류 채널을 임의로 무시하지 않는다. 이미 시작된 OS/native I/O를 강제 중단하는 hard realtime 보장은 하지 않는다. BASE의 unidentified .tmp negative hint는 비권위로만 보존하며 전체 names 안정성을 positive authority로 사용하지 않는다.

기존 L21에6 named subtrace를 추가했다: 실제 active health COMMIT 뒤 root 경합 fence에서 committed RECORDING/v1 읽기 대 미commit PAUSED/v2 배제(get/chunks/page/list), fence 유지와 drain 전 쓰기/제어2거부, stamp 한 번 변경 뒤 새 stable R cut, 지속 stamp 변경/결정적1초 소진 거부, 실제 DB target 삭제 거부, incomplete publication/손상 행의 기존 공개 오류 literal 유지다. stamp 입력은 실제 negative add의 명시 주입이며 native COMMIT/ACK 주입이라고 주장하지 않는다. 각 서비스는 실제 stop/join·close 뒤 True3 ACK·worker0으로 끝났다.

## 판정이 필요한 원 기대 5곳

신규89 LF/CRLF 각각84 PASS/5 FAIL/error·skip0이다. 첫 실패 위치도 같다. 기존 P/D08 기대를 한 글자도 바꾸지 않았다. 원 GS02 기대·input·raw bytes 역시 그대로다.

|ID|실제 첫 실패|기존 계약과 새 판정의 충돌|
|---|---|---|
|L14|unit test_library_db_lanes.py:1013, stamp1 != 0|committed CREATED/v0은 맞지만 읽기 뒤 논리 fence 삭제를 요구함. 그 뒤 native-debt 쓰기 oracle는 이 실행에서 미도달|
|P10|test_commit_publish_races.py:575, DID NOT RAISE|원 budget 초과 분기는 모든 단언 통과. 단일 새 stamp 뒤 새 stable R cut으로 성공하는 현재 후보와 옛 즉시 거부 기대가 다름|
|P13/P14|같은 파일:458, stamp1 != 0|실제 R FINALIZED/v4 반환·native 분리 단언은 통과했지만 read 후 fence0을 요구함. 뒤 restart/control 일부는 미도달|
|D08|test_management_commit_isolation.py:388, all stamp0 false|모든 조회/쓰기 entry의 결과·오류는 원 기대와 맞고 마지막 stamp 관측만 read/write 미분리|

최소 요청: 위 읽기 stamp 관측을 유지로 결속하고, 엄격 제어/쓰기의 stamp0은 보존할 명시 승인이 필요하다. P10의 단일 stamp 변경은 새 stable cut 성공을 허용할지, 원 거부를 유지할지 별도 명확화가 필요하다. R12의 strict-entry 경합6 subtrace도 query-only와 제어 경로를 구분해 결속해야 하며 아직 원 프로그램을 적응하지 않았다. 범위·입력·ID·분모·GS02를 바꾸는 제안이 아니다. 상세는 decision-required.md이다.

## 실제 검증

|실행|수집|PASS|FAIL|ERROR|SKIP|parent wall(s)|
|---|---:|---:|---:|---:|---:|---:|
|after-active-r1|1|1|0|0|0|3.994|
|query-hand-r1|1|1|0|0|0|9.661|
|query-hand-r2|1|1|0|0|0|10.671|
|gs02-eight-1|8|8|0|0|0|68.234|
|gs02-eight-2|8|8|0|0|0|63.107|
|gs02-eight-3|8|8|0|0|0|63.280|
|new89-lf-r1|89|84|5|0|0|96.418|
|new89-crlf-r1|89|84|5|0|0|96.309|
|gs02-final-1|8|8|0|0|0|62.729|
|gs02-final-2|8|8|0|0|0|63.416|
|gs02-final-3|8|8|0|0|0|64.842|
|after-active-final|1|1|0|0|0|3.847|

현재 후보 정적3종 Ruff check·format check·mypy(src/recoryn scripts packaging) PASS다. 초기 source typing/실제 _list_journal tuple API 오류는 제품 import 전에 정정했고 원 static FAIL/source를 보존했다. R13SOURCE02는 새 query 검증의 ValueError/OS 오류를 BASE _live의 원 공개 DELETION_HISTORY_UNAVAILABLE로 좁게 정규화한 사전 감사 정정이다. native session/chunk fetch primary는 접지 않았다.

원 before-active-fence 프로그램은 동일 raw af7d3e0e…로 현재 exact19에서 PASS다. 실제 health COMMIT·fence1 뒤 active 읽기가 성공하고 stamp1이 유지됐으며, 이후 실제 stop 제어만 ACK 뒤 fence를 정리했다. 원 R12의 FAIL은 그대로 보존한다.

원 pB GS02 raw 7f23da58…를 현재 exact19의 독립3사본에서8행씩24회 실행해 모두 PASS/error·skip0, _fail0·writer_error0을 확인했다. 앞선 보정 전24회도 별도 이력이며 최종 결과로 소급하지 않는다. 실제 source/구성·부모/child 출처·exact node·phase/XML·비overlay454 raw는 각 audit/input에 있다.

신규89 두 실행은267 phase가 완결됐고 setup/teardown은 모두 PASS다. call만84 PASS/5 FAIL이며 추가 xfail/skip0이다. 정상 I09/I10 profile은 함수 자체로 PASS지만 89 전체 성공으로 확대하지 않는다. P10 노드 전체를 PASS라 부르지 않으며, 원 budget 분기 통과는 다음 stamp 분기에 도달한 실제 제어 흐름 근거다.

## 후보23 raw=LF SHA256

|파일|LF bytes|LF SHA256|
|---|---:|---|
|`src/recoryn/app/recording.py`|45376|`d2895f8b3338d87994c7592121d258e4391a774b3ba1cac7f16dbb9400092b0d`|
|`src/recoryn/content/store.py`|50320|`2a862aeb69e9dbd51b6976d4038ed0f824872b61bac3ec8c528315aee50c8451`|
|`src/recoryn/jobs/__init__.py`|44882|`80fb17bdc05d7eea6b0b4abff689937a85e9a6c5141eb33ef3254b9a4fe66251`|
|`src/recoryn/storage/_coordination.py`|13137|`cf235ba8a6cdea0c0796acf294b33b6be0a6177d2a70180d6ec7ce114f6ec003`|
|`src/recoryn/storage/_library_db.py`|42403|`b5c9e8a6ac922612d9a61180c66410bb736386d9140fe75c98a4f3d28996dd67`|
|`src/recoryn/storage/chunks.py`|26948|`788472e725625952c17077657ca0f6bb6736419f9d05370647df7ffd9cd9c844`|
|`src/recoryn/storage/library.py`|284242|`c04e5ce0463a13200fee8bab0c941d5fcc970746bb71f173518892f3248624f0`|
|`tests/integration/test_append_fencing.py`|45649|`74c247cfb660de0a0844382de1167d17ff84bf0e02ff17371e050f2459bf5665`|
|`tests/integration/test_commit_publish_races.py`|45639|`1a12f783760f8ae7244306da015b4cb1074950ab497a153f17beffc3e84abfe9`|
|`tests/integration/test_management_commit_isolation.py`|244267|`57d9bbc953dfd696f77b3a3f1f65b0e2c26363179ed14ce125021f2627a34d85`|
|`tests/integration/test_pending_deletion_restart.py`|56341|`e3cececdb01d41441c46bf986d2e9bfd452836877392ac1b92311bef51f0f20c`|
|`tests/integration/test_unfinished_recovery.py`|77668|`6d8744c1b2f6f70f85db8b8643a2d5534cc5de8ce840201907e419b5d22f336b`|
|`tests/unit/test_deletion_history_index.py`|33311|`2d905a18bb2ff9b0c84e071e1d6264ffc9375bbd217c51bf4e84d025bcfe573b`|
|`tests/unit/test_library_db_lanes.py`|187904|`48ebe8ca797aefb3cbbce0ff1c6177f3c1f396b480d514269ab2ebd65c08e5ff`|
|`tests/unit/test_storage.py`|40400|`8918ec57721427ef83a2a77035c775c1b4979cf0be2e63300b161d37655ca6ca`|
|`docs/implementation/g04-management-commit-boundary.md`|16754|`6091912a7ed79c8a6a5f8e965ccdd64dfd42da1cee047d58a886e3f49eeea0bf`|
|`docs/testing/g04-unfinished-session-cases.md`|155504|`3cfbe1c80bc1384a622c15ff3319fa84e59367b7f0f1f1542e830485e36a2dad`|
|`docs/reviews/g04-f3-hold-review.md`|52421|`93ec81296c5e8de634cd8e491136ea66e06762bb2a73b55b9a2f50798f087977`|
|`docs/collaboration/assignments.md`|373398|`3c22c9326f6a0c70349d8fc40304f96286092fa55e5c8820fe91505e4657ab8c`|
|`tests/integration/test_blocked_reason_flow.py`|41672|`6f316141d98a53abe167e992b4c0bf5c8d9bd5ed86c48340cb3f42d93f933fa3`|
|`tests/property/test_publication_case_space.py`|23531|`ce8f6a8943c65b742ed3bc58f3d958313e000c297c67158fc967ada0b43e3a39`|
|`tests/integration/test_track_health.py`|79974|`37420926e89e27dbcaf7c61541f375fa410739bbd624847bd6158496d6df05cc`|
|`tests/integration/test_deletion_history_authority.py`|30585|`3feca6ed4bdc5a14a6a93aab6f2ae448776126e5bf2e1a677db273a33861cbad`|

R12 대비 library.py와 L21 시험2개만 바뀌었다. 다른17 후보·P/loader·p9 문서4는 bytes 그대로이며 문서 의미를 재승인하지 않는다. public Library 서명·생성자 DDL literal bytes도 보존했다. exact23-input.json과 candidate-pin-final.json 및 각 실제 run input이 입력이다.

## 미검증·동결

현재 전체 CRLF suite·coverage7·offline wheel은 NOT_RUN이다. 89의 원 계약 충돌이 열린 상태에서 대규모 실행이나 REVIEW_READY를 주장하지 않는다. R11 전체/coverage/wheel, R12 89 성공을 현재 후보로 소급하지 않는다. 제품 독립 재확인·root 최종 인수/통합·정확 tree·새 CI·실3.11·실장비/음성/모델/vault/전원차단·운영 권위·RSS/OS handle peak·무제한 외부 actor와 hard I/O deadline은 별도다. mutation 실행0이다.

원 R12 inventory713은 root report/final2개만 prior-submission 사본에 매핑해 나머지711 원 경로와 끝에도 대조한다. 이전 R11 inventory1379도 원 history map으로 재대조한다. 원 실패·부분 revision·자료를 지우지 않고, 판정용 JSON/XML/log를 같은 build에 봉인한 뒤 다음 명시 판정을 기다린다.
