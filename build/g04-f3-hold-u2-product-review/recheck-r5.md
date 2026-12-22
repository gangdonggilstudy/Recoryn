**CHANGES_REQUESTED — OPEN: S0 0 / S1 0 / S2 1 / S3 0.**

G04-F3-HOLD-U2-PRODUCT-RECHECK-R5 비작성자 재확인이다. BASE `cf1e561f8972f19c72f1417590fca8e69cdb6cde`, 입력은 작성자 report `071a881b…`의 정확23(source19=runtime7+시험12, 문서4)이다. 원 U2P-R-01~04는 CLOSED를 유지한다. 특히 원 native-debt 반례2를 바이트 그대로 재실행해 PASS했고, 새89의 원 primary/cleanup·실 ACK 단언도 통과했다. 이전 보고·봉인·실패·MASKED·INVALID는 변경하지 않았다.

U2P-R-05 · **S2 OPEN — 기존 GS02의 현재 후보 재현**이다. 별도 결함을 중복해2건으로 세지 않는다. 영향 모듈 CRLF 실행의 `tests/integration/test_index_failure.py::test_external_corruption_is_read_once_during_unsettled_recording[GS02-F1-PCM-01]`이 원 `:451`의 stop 호출에서 `src/recoryn/app/recording.py:1007`의 `RecordingError('STOP_REQUIRES_ACTIVE_SESSION')`로 실패했다. setup/teardown은 PASS다. 원 R7은2트랙, 이번에는1트랙에서 같은 종료 실패 계열이 재현됐으며 원인이 같다고 단정하지 않는다.

실패한 합성 DB는 원본에 SQLite open을 하지 않고 DB 파일을 별도 복사한 뒤 readonly로 읽었다. 원 DB hash는 읽기 전후 동일했다. 상태는 **INTERRUPTED/v2/g3, catalog chunk0**, staging에는 audio PCM **192000바이트**가 있다. 파일 크기 존재만 확인했으며 accepted 전체의 byte 일치·완전 복구·전원 내구성을 입증한 것이 아니다. 원 사용자 DB나 실장비는 사용하지 않았다.

원 GS02 함수·env·입력/stop/PCM/오류 기대를 그대로 부르는 별도8행(tracks1/2×4)의 한정 재현 시도도 **7 PASS/1 FAIL**이었다. 실패한 repeat1/track1에서 투명 `_fail` 관찰은 첫 `ValidationError('Cannot verify writer deletion intent')`, 뒤의 `RecordingError('SEALER_FAILED')`를 기록했고, 저장된 첫 `_writer_error` 타입은 ValidationError였다. 마지막에는 같은 STOP_REQUIRES_ACTIVE_SESSION이었다. 이는 현재 입력에서 미재현 상태를 유지할 근거가 아니라 **재현됨/원인 미확정**으로 기록할 근거다. 관찰자 유무가 다른 두 실행을 같은 interleaving 증명으로 합치지 않았다.

정적 연결은 `recording.py:199`의 첫 오류 보존·입력 차단, 소비자 `_loop`의 오류 처리·`_mark_interrupted`, `_seal_loop`(:794)에서 seal/등록 오류 후 중단·남은 writer abort, `stop`(:990)의 active-state 검사다. 이 경로는 INTERRUPTED·chunk0·종료 거부를 설명한다. capture의 삭제 검증에서 같은 문구로 합치는 여러 분기가 있어, 관찰된 메시지만으로 readonly SQLite 오류·names의 off-root 관측 경쟁 등 정확한 최초 분기를 확정하지 않는다. R7의 누락된 primary도 이번 것으로 발명하지 않는다.

최소 후속은 GS02를 S2 OPEN으로 두고 최초 예외의 traceback/cause와 실제 capture/receipt/version/stamp cut을 분기별로 보존하는 결정적 시험을 작성하는 것이다. 특히 `_writer_names`의 실제 off-root names 읽기 후 version/stamp 변경과 `_append_check`의 R 반환 cut을 구별할 필요가 있다. 옛 names 관측·실제 새 READY·옛 관측 반환을 barrier로 고정하고, **실제 target 삭제는 거부하되 무관 관리 검증 실패나 오래된 관측이 녹음을 중단시키지 않는** 손 oracle를 유지할 것을 권고한다. 특정 예외를 일괄 무시하거나 deadline·허용 손실·원 기대를 완화하지 않는다. 원인 정정과 같은 입력의 성공·부정 대조 전에는 전체 인수를 권고하지 않는다. 후보를 수정하지 않았다.

나머지 제품 정정에 대한 독립 의견은 다음과 같다.

|정정/결정|대조와 의견|
|---|---|
|`:memory:` 수명|JobStore가 native 연결1개를 유지하고 physical path coordinator를 만들지 않아 BASE 의미를 복원한다. 두 memory store의 독립성과 native 동작을 직접 확인했다.|
|시계·Job lock|재조정의 `_entry_clock`과 등록 시계를 명시 결속해 fixture의 전역 time 교체와 분리했다. `_ensure_open`은 해당 진입에서 actual RLock 아래 관측됐고 본문의 재검사도 유지한다. 공개 예외/새 만료를 늘리지 않는다.|
|AM3P-01 `_stage_intent`|prepare I/O 앞 reserve와 publish 앞 D 소유를 구별한다. 생산 source의 `_publish_intent` 호출은 `_stage_intent`의1곳이고 publish 때 실제 loan/request를 확인했다. 단순 root mutex를 D 대신 쓰지 않는다.|
|names·append|names 열거를 root 밖에서 하고 version/stamp를 재검사한다. valid/current/unfenced capture index는 R0, 불명·fence·authority 무효 때 R fallback이라는 AM3 원칙은 타당하다. seal_phases는 BASE bytes 그대로이며 전체49행이 실행됐다. 다만 GS02의 실제 실패는 이 정상 계약 전체가 아직 닫히지 않았음을 보여준다.|
|오류 채널·receipt|FileNotFoundError 등 기존 ValueError/OSError 계열을 기존 ValidationError 채널로 복원하는 방향은 타당하다. capture-index stale과 관리 receipt 수명을 분리하고, 옛 cut은 version/epoch/stamp/receipt identity가 같은 경우에만 무효화한다. actual 새 READY를 만든 독립 손 대조에서 보존됐다.|
|AM2 F4→5|명시적 root 범위 변경이며 단순 시험 관측 적응이 아니다. Δ≤1.5·FIFO 식·r 무클램프는 유지한다. 추가 pending writer1, 마지막 payload≤16MiB·handle≤2는 선언/설계 상한으로 구별하며 RSS/OS peak 실측으로 세지 않는다. 정상 profile89 PASS가 모든 부하의 무손실 증명은 아니다.|
|R7-DEAD-01|미사용 private2 helper와 None arm 삭제를 확인했다. source/tests/scripts/packaging의 텍스트·AST 참조0, 남은 호출은 observation을 공급한다. BASE DDL literal은 그대로다. 삭제로 줄어든 coverage 분모와 새 시험의 실제 도달을 구별하는 결정이 타당하다.|

AM3·AM4 외부4파일은 BASE의 test 함수·parameter decorator·ID가 모두 동일했다. blocked_reason은 private actor를 실제 D 예약에 맞추고 pending token을 관측한다. publication4행은 실제 rival D pending→grant 뒤 BEGIN을 보며 원 OLD/NEW/CAS 단언을 유지한다. track_health는 실제 health CAS 접점으로 barrier를 옮기고 Path.iterdir/os.scandir/os.listdir의 실제 outside 양성·inside0 감시를 보존한다. deletion_history_authority는 UI의 실제 비동기 close ACK를 bounded wait하고 단언하며, 입력/기능 기대/START census나 UI source를 바꾸지 않는다. source19 밖 시험을 추가 수정하지 않았다.

소유 시험의 추가 subtrace는 formal89/ID를 늘리지 않았다. 표본의 실제 post-COMMIT fence, native rollback 거부 뒤 primary·reopen row, valid health CAS8행의 저장 version/event 보존, 잘못된 receipt SQL0 등의 단언은 줄 통과만을 위한 호출보다 강하다. 모든 새 helper를 독립 완전 명세로 승인한 것은 아니다. FIX3-OBS01의 INTERRUPTED/v2는 BASE 전이 근거이고, R8HAND01은 일관되지 않은 event/track epoch의 선행 검증을 구별한다. R9HAND02는 BASE와 동일한 `domain/capture_health.py:133`의 EXACT_SOURCE 규칙에 따라 **21−10=11≠lost10**이라 CAS 전에 HEALTH_UNREADABLE이다. end와 lost를 함께 바꾼 별도 유효8행이 CAS StateConflict를 확인하므로 두 경계를 혼동하지 않는다. 제품 반환값으로 기대를 역생성하지 않았다.

직접 실행 결과는 다음과 같다. 시간은 부모 wall 초다. 모든 XML은 완결, 고유 node/선택 일치, ERROR/SKIP0이며 setup/teardown PASS다. 각 선택은 자동 retry 없이 한 번이다.

|선택|수집|PASS|FAIL|초|
|---|---:|---:|---:|---:|
|독립 손6+원 native-debt2|8|8|0|4.027|
|신규89 LF|89|89|0|97.385|
|신규89 CRLF|89|89|0|97.709|
|지정 영향13모듈 CRLF|4385|4384|1|709.679|
|GS02 한정 반복8|8|7|1|63.410|

정적3은 새 cache에서 모두 exit0(Ruff/format/mypy 0.296/0.166/5.430초)였다. 영향 모듈은 다음과 같고 누락/추가0이다.

|모듈|실행수|
|---|---:|
|`tests/integration/test_blocked_reason_flow.py`|357|
|`tests/integration/test_deletion_history_authority.py`|298|
|`tests/integration/test_index_failure.py`|76|
|`tests/integration/test_job_publication.py`|3|
|`tests/integration/test_seal_mutex.py`|102|
|`tests/integration/test_track_health.py`|383|
|`tests/property/test_job_case_space.py`|1433|
|`tests/property/test_publication_case_space.py`|637|
|`tests/property/test_track_health_case_space.py`|168|
|`tests/unit/test_index_failure.py`|272|
|`tests/unit/test_jobs.py`|79|
|`tests/unit/test_seal_phases.py`|49|
|`tests/unit/test_track_health.py`|528|

부모 product import0, child는 physical base interpreter 직접 spawn으로 PPID 단일 hop을 확인했다. cwd/rootdir/설정/PYTHONPATH·실제 recoryn 출처는 각각의 BASE archive+정확23 overlay 사본 src였다. LF/CRLF raw를 따로 고정하고 사후 전 파일 raw 동일을 확인했다. `-I -B`, offscreen, no:cacheprovider, ResourceWarning error, offline guard를 유지했다. 모든 cache/TEMP/basetemp는 `build/g04-f3-hold-u2-product-review/recheck-r5-evidence/` 아래이며 공유 Git 쓰기0이다.

변이는 최대6으로 마쳤다. 각각 새 사본·단일 연속 span, 무관 L01 control→손 target 순서, forward/reverse raw 복구·예측 SHA 일치다. control6 PASS, target6 call FAIL이다. 6 KILLED, MASKED/감사만 검출/SURVIVED/INVALID는0이다. 실제 검출 형태를 구별한다.

|변이|첫 실제 실패|분류/한계|
|---|---|---|
|M01 Job 초기 `_ensure_open` lock 밖|손 `test_review_guards.py:14`, JOB_ENSURE_OPEN_REQUIRES_LOCK|runtime lock 불변식 KILLED. 이것만으로 모든 close 경쟁을 증명하지 않음|
|M02 memory를 physical owner로 결속|memory 정상 생성 call에서 WinError123 OSError, pathlib stat|KILLED: 유효 memory 입력의 constructor 실패. setup/import/선택 오류나 assertion kill로 오표기0|
|M03 정상 append index를 R fallback으로|손 :41, NORMAL_APPEND_ZERO_SQLITE_READ_CONNECTIONS|실제 R1 대 기대0, KILLED|
|M04 capture stale에서 authority 전역무효화|손 :50, CAPTURE_STALE_IS_NOT_MANAGEMENT_REVOCATION|실제 receipt/epoch/valid 보존 불일치, KILLED|
|M05 old-cut 동일 비교 제거|손 :60, OLD_OBSERVATION_CANNOT_CANCEL_NEW_READY|실제 새 READY receipt를 취소, KILLED|
|M06 stage publish의 write 예약 생략|손 :68, INTENT_PUBLISH_REQUIRES_REAL_D_RESERVATION|actual current loan=None, KILLED|

변이의 성공은 정상 후보 GS02 실패를 덮지 않는다. 원 R3/R4의 MASKED/INVALID를 바꾸거나 같은 숫자로 합산하지 않았다.

고정 입력 raw SHA256은 다음과 같다. read-snapshots는 읽은 당시의 원문을 보존한다.

- `build/g04-f3-hold-u2-implementation/report.md`: `071a881b14f9e87b8db52917f5245f2a3eacf3407f68c47132e93e8a17e49a36`
- `build/g04-f3-hold-u2-implementation/seal.json`: `0acdd3926972b843693292a52c8b3b81251f034d0b4f62923961557a2cf8e931`
- `build/g04-f3-hold-u2-implementation/final.json`: `9045c29544e6f74d29da966c31fa52a2b9e7bb2cf1f52d4192b423f5f1110f10`
- `build/g04-f3-hold-u2-scope/amendment-am2.json`: `bc49535cecc22c84ca1ee49112f44c2113c19c69880387e0b54ed15326adcb44`
- `build/g04-f3-hold-u2-scope/amendment-am3.json`: `61f38e0b2cf706ee33b5ccd934ae32f98bc90d095ae25e12b598cfb9cf9e8886`
- `build/g04-f3-hold-u2-scope/amendment-am4.json`: `e6564d4825226cdd4d8455940ce44bc9b7c7b7512565c75cc16fd971f5b7316d`
- `build/g04-f3-hold-u2-scope/decision-r7-dead-01.json`: `ecf079c4eb05ff6179413fcf1beab4709a3c90d9d1abba99f267370fd4cf1b4a`
- `build/g04-f3-hold-u2-product-review/recheck-r4.md`: `e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49`
- `build/g04-f3-hold-u2-product-review/recheck-r4-evidence/seal.json`: `56241fd7c1a3d29b19d64490f7913a64b83308f4fc5842677e8f48ee69bc6d50`
- `build/g04-f3-hold-u2-qa/report-r1.md`: `2878875155f57a3b5b91ae84f8046973e29055aec19aa06d61735be704f16f28`

|source19 상대 path|raw=LF SHA256|
|---|---|
|`src/recoryn/app/recording.py`|`d2895f8b3338d87994c7592121d258e4391a774b3ba1cac7f16dbb9400092b0d`|
|`src/recoryn/content/store.py`|`2a862aeb69e9dbd51b6976d4038ed0f824872b61bac3ec8c528315aee50c8451`|
|`src/recoryn/jobs/__init__.py`|`80fb17bdc05d7eea6b0b4abff689937a85e9a6c5141eb33ef3254b9a4fe66251`|
|`src/recoryn/storage/_coordination.py`|`9512c9d107f50cf6a3f1c1ffc1be81d027595298df077f4ed410aace9d463724`|
|`src/recoryn/storage/_library_db.py`|`80bcf8299e435a134b44e9363ae6699a41757423a762fcf6afb2a560f6b83559`|
|`src/recoryn/storage/chunks.py`|`788472e725625952c17077657ca0f6bb6736419f9d05370647df7ffd9cd9c844`|
|`src/recoryn/storage/library.py`|`79914279e89fa023b3876bf5a70609b53e48ca3f9a83adaa4209e0c941dd47e3`|
|`tests/integration/test_append_fencing.py`|`74c247cfb660de0a0844382de1167d17ff84bf0e02ff17371e050f2459bf5665`|
|`tests/integration/test_commit_publish_races.py`|`884f27e5a2b2b09c1d8a3eeaafb6cb7ae243cd2b28f7618ab6970fe6caaf45b0`|
|`tests/integration/test_management_commit_isolation.py`|`48567baa2cc3760c681c37b74dd194018e2312be7947204188443776ebefc837`|
|`tests/integration/test_pending_deletion_restart.py`|`e3cececdb01d41441c46bf986d2e9bfd452836877392ac1b92311bef51f0f20c`|
|`tests/integration/test_unfinished_recovery.py`|`6d8744c1b2f6f70f85db8b8643a2d5534cc5de8ce840201907e419b5d22f336b`|
|`tests/unit/test_deletion_history_index.py`|`2d905a18bb2ff9b0c84e071e1d6264ffc9375bbd217c51bf4e84d025bcfe573b`|
|`tests/unit/test_library_db_lanes.py`|`16c635bc5aad9af9972f0629cc7af61fd85b2fc813f6f7a6511ff6d930db9dd1`|
|`tests/unit/test_storage.py`|`8918ec57721427ef83a2a77035c775c1b4979cf0be2e63300b161d37655ca6ca`|
|`tests/integration/test_blocked_reason_flow.py`|`6f316141d98a53abe167e992b4c0bf5c8d9bd5ed86c48340cb3f42d93f933fa3`|
|`tests/property/test_publication_case_space.py`|`ce8f6a8943c65b742ed3bc58f3d958313e000c297c67158fc967ada0b43e3a39`|
|`tests/integration/test_track_health.py`|`37420926e89e27dbcaf7c61541f375fa410739bbd624847bd6158496d6df05cc`|
|`tests/integration/test_deletion_history_authority.py`|`3feca6ed4bdc5a14a6a93aab6f2ae448776126e5bf2e1a677db273a33861cbad`|

정확23의 문서4는 입력 hash를 고정했지만 이번 제품 검토에서 그 의미를 최종 승인하지 않는다. 작성자 전체31328/coverage7/wheel/QA tree ce7488d의 성공은 읽기 증거다. 이를 내 독립 전체 성공으로 옮기지 않았다. 내4385에서 발생한 FAIL을 작성자 전체 PASS로 소거할 수 없다.

실행/첫 실패/출처는 `recheck-r5-evidence/result-audit.json`·각 XML/phases/log, GS02 원자료는 `gs02-first-failure-forensic/result.json`·`gs02-attempt8/`·`retained-observations/`에 있다. source/계약/손 검토는 `static-review.json`, `hand-scope-audit.json`, `external4-BASE.patch`, `fix5-to-final.patch`, root 판정 snapshot에 남겼다. 입력·원1~4 봉인 보존과 신규 자료는 `final-check.json`·`seal.json`으로 결속한다.

미실시: 전체 suite 재실행, coverage/wheel 재실행, 실3.11·원격CI·실장비/음성/모델/vault/서비스, GS02 최초 내부 분기의 결정적 재현·수정 후 종결, recovery로 accepted PCM 전량 복구 입증. root/p9 QA-R2는 별도이며 이번 S2 OPEN을 먼저 다뤄야 한다. 공유 source/tests/docs/배정표/원 후보/Git 수정, 다른 pane 조작·위임0, 자기 최종 승인0이다.
