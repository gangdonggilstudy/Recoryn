**BLOCKED — G04-F3-HOLD-U2-FIX-R12 / R12-ACK01 추가 판정 필요**

작성자 w5:pA, 제품 검토 w5:pB, 최종 인수 rcy-claude04. R11 원1379 봉인·원 보고/실패는 보존했다. 공유/Git/배정표/다른 pane/위임/네트워크 쓰기0. 정확23(runtime7+시험12+p9 문서4)·기능86+감사3=89·formal ID/분모 불변이다. 제품 자기 최종 승인0.

## 확인한 원인과 판정 지점

원 R11 bytes의 실제 health COMMIT 반환 뒤 peer root 경합이 실제 _HealthDeferred를 만들고 fence stamp1을 남겼다. peer 반납·join 뒤 chunks의 root 획득은 성공하지만 활성 controller ACK가 False3이므로 R 조회 전 기존 ACK 검사에서 거부됐다. 정정 전 library.py:1739, 현재 _reconcile_entry_attempt:1786의 StateConflict(SESSION_OPERATION_IN_PROGRESS), context=StateConflict(SESSION_LIVE)다. writer_error=None, S 미생성, H/K writer=None·readers0, D active=None, owner active0이다.

동일 공개 조회의 충분 반례이지, traceback이 없던 pB 자연 발생 GS02의 내부 raise와 동일하다고 소급 확정하지 않는다. 실제 동일성은 미검증이다. 상세 요구는 decision-required.md, 실제 원 trace·cause·purpose·stamp·ACK는 observations/와 두 진단 XML/log에 있다.

현재 후보에서 별도 실제 readonly R transaction으로 관측한 facts는 version1 / committed RECORDING,v1,g2 / 삭제 행 없음이다. 원 공개 조회의 거부는 여전히 FAIL이며 fence·ACK는 바꾸지 않았다. 이 사실은 제품 출력에서 손 기대를 만든 것이 아니라 R 자체가 읽지 못한 경우와 drain 권한 선행 거부를 구분한 진단이다. 실제 cleanup은 stop/join·close로 끝났고 worker0·ACK True3·보조 오류0이다.

최소 후속: 비capture의 committed 조회 확인과 drain을 요구하는 제어/쓰기 재조정을 분리할지 root가 판정해야 한다. 같은 owner/run/instance/epoch·target 삭제·동일 stamp는 보존하며, query-only proof일지 fence 자체를 정리할지 결정이 필요하다. ACK 위조·검사 삭제·fence 우회·시험 기대 적응은 구현하지 않았다.

## 독립적으로 완료한 승인 범위

noncapture target entry에만 실제 root/S try 획득 실패를 표시하는 attempt-local marker를 전달한다. 그 실패만 root 밖에서 최대1ms 간격·추가1000회, 원 단일1초 안에서 재시도한다. actual R 오류·권위·동시 stamp 등은 marker가 없으므로 재시도로 바꾸지 않는다. root 반환 뒤에도 S를 반납한 뒤 기다리며 capture default는 원 단회 그대로다. 메시지/purpose 문자열만 보고 경합을 추론하지 않고 새 공개 예외·새 deadline을 만들지 않는다.

기존 P10 안에 root 전·R 반환 뒤 root·S 경합, 예산 소진, 실제 R execute 뒤 명시 read fault, capture default 단회를 named subtrace로 추가했다. 기존 P10의 예산 초과/동시 stamp 부정 경로도 유지하고 통과했다. P11 등 기존 손 기대·입력·ID는 그대로다. P 파일이 바뀌어 isolation loader의 LF canonical 길이·SHA와 설명만 재결속했고 CR0·실제 raw 출처 기록을 유지했다.

before-contention-r1의4 FAIL은 root/S/root-after-R의 실제 StateConflict3과, 예산 행이 기존 즉시 거부여서 wait0인 관측 단언1이다. 이4건을 같은 제품 결함4개나 mutation kill로 세지 않는다. after-contention-r1은6 PASS이며 부분 revision이다. 최종 정확 후보의 P10 안6 subtrace는 LF/CRLF 89 실행에 다시 결속해 모두 통과했다.

|실행|수집|PASS|FAIL|ERROR|SKIP|parent wall(s)|
|---|---:|---:|---:|---:|---:|---:|
|before-active-fence-r1|1|0|1|0|0|4.377|
|before-contention-r1|6|2|4|0|0|4.768|
|after-contention-r1|6|6|0|0|0|4.619|
|after-active-fence-r1|1|0|1|0|0|4.058|
|new89-lf-r2|89|89|0|0|0|99.012|
|new89-crlf-r1|89|89|0|0|0|100.969|

정적3종 ruff check·format check·mypy(src/recoryn scripts packaging)는 현재 후보에서 PASS다. 첫 import I001은 별칭 import 순서만 정정했고 원 FAIL 로그를 보존했다. strict 전사 도구가 길이39200의 comment/assert2회를 만나 거부한 준비 오류도 보존했으며, 각 전체 span을 정확1회씩 결속했다. 이 둘은 제품 import 전 준비/정적 오류다.

신규89 LF/CRLF는 각각89 PASS·phase267 PASS·error/skip/xfail0, exact selection·rootpath/inipath·부모/실spawn·각 사본 source473/비overlay454 raw 불변을 대조했다. family별60초는 각 result-audit.json에 기록했다. 이 성공은 활성 controller 조회 반례의 성공이나 전체 제품 승인으로 확대하지 않는다.

## 현재 후보23 raw=LF SHA256

|파일|LF bytes|LF SHA256|
|---|---:|---|
|`src/recoryn/app/recording.py`|45376|`d2895f8b3338d87994c7592121d258e4391a774b3ba1cac7f16dbb9400092b0d`|
|`src/recoryn/content/store.py`|50320|`2a862aeb69e9dbd51b6976d4038ed0f824872b61bac3ec8c528315aee50c8451`|
|`src/recoryn/jobs/__init__.py`|44882|`80fb17bdc05d7eea6b0b4abff689937a85e9a6c5141eb33ef3254b9a4fe66251`|
|`src/recoryn/storage/_coordination.py`|13137|`cf235ba8a6cdea0c0796acf294b33b6be0a6177d2a70180d6ec7ce114f6ec003`|
|`src/recoryn/storage/_library_db.py`|42403|`b5c9e8a6ac922612d9a61180c66410bb736386d9140fe75c98a4f3d28996dd67`|
|`src/recoryn/storage/chunks.py`|26948|`788472e725625952c17077657ca0f6bb6736419f9d05370647df7ffd9cd9c844`|
|`src/recoryn/storage/library.py`|268773|`245d6fc0a5201b19b036f785320d0a3f4713836be78afeef8cb3fe33184f3d73`|
|`tests/integration/test_append_fencing.py`|45649|`74c247cfb660de0a0844382de1167d17ff84bf0e02ff17371e050f2459bf5665`|
|`tests/integration/test_commit_publish_races.py`|45639|`1a12f783760f8ae7244306da015b4cb1074950ab497a153f17beffc3e84abfe9`|
|`tests/integration/test_management_commit_isolation.py`|244267|`57d9bbc953dfd696f77b3a3f1f65b0e2c26363179ed14ce125021f2627a34d85`|
|`tests/integration/test_pending_deletion_restart.py`|56341|`e3cececdb01d41441c46bf986d2e9bfd452836877392ac1b92311bef51f0f20c`|
|`tests/integration/test_unfinished_recovery.py`|77668|`6d8744c1b2f6f70f85db8b8643a2d5534cc5de8ce840201907e419b5d22f336b`|
|`tests/unit/test_deletion_history_index.py`|33311|`2d905a18bb2ff9b0c84e071e1d6264ffc9375bbd217c51bf4e84d025bcfe573b`|
|`tests/unit/test_library_db_lanes.py`|175338|`bbaa6a4df2a8075e9f6334dc9a574f4e7ecc95978eb2767016a927ca2a7408b7`|
|`tests/unit/test_storage.py`|40400|`8918ec57721427ef83a2a77035c775c1b4979cf0be2e63300b161d37655ca6ca`|
|`docs/implementation/g04-management-commit-boundary.md`|16754|`6091912a7ed79c8a6a5f8e965ccdd64dfd42da1cee047d58a886e3f49eeea0bf`|
|`docs/testing/g04-unfinished-session-cases.md`|155504|`3cfbe1c80bc1384a622c15ff3319fa84e59367b7f0f1f1542e830485e36a2dad`|
|`docs/reviews/g04-f3-hold-review.md`|52421|`93ec81296c5e8de634cd8e491136ea66e06762bb2a73b55b9a2f50798f087977`|
|`docs/collaboration/assignments.md`|373398|`3c22c9326f6a0c70349d8fc40304f96286092fa55e5c8820fe91505e4657ab8c`|
|`tests/integration/test_blocked_reason_flow.py`|41672|`6f316141d98a53abe167e992b4c0bf5c8d9bd5ed86c48340cb3f42d93f933fa3`|
|`tests/property/test_publication_case_space.py`|23531|`ce8f6a8943c65b742ed3bc58f3d958313e000c297c67158fc967ada0b43e3a39`|
|`tests/integration/test_track_health.py`|79974|`37420926e89e27dbcaf7c61541f375fa410739bbd624847bd6158496d6df05cc`|
|`tests/integration/test_deletion_history_authority.py`|30585|`3feca6ed4bdc5a14a6a93aab6f2ae448776126e5bf2e1a677db273a33861cbad`|

R11 대비 변경은 library.py·test_commit_publish_races.py·isolation loader3이다. 다른16 후보와 p9 문서4는 bytes 불변이며 문서 의미를 재승인하지 않는다. current exact23-input.json과 candidate-final-pin-r2.json 및 각 run input이 실제 입력이다.

## 미실행과 다음 gate

수정 뒤 원 GS02 3사본×8행, 현재 CRLF 전체 suite·coverage7·offline wheel은 NOT_RUN이다. 알려진 결정적 공개 조회 실패와 ACK 정책 판정이 남아 있어, 현재 후보를 REVIEW_READY로 내거나 R11의 전체31326 PASS/coverage7/wheel을 소급하지 않는다. 실3.11·새 CI·실장비/음성·운영 권위·전원차단·무제한 외부 actor·I/O hard deadline·RSS/handle peak도 미검증이다. 원 GS02 기대와 기존 ID/분모·deadline은 유지했다.

원 R11 inventory1379는 root report/final2개만 prior-submission 사본으로 매핑하고 나머지1377은 원 경로에서 끝에도 대조한다. 원 FAIL/입력/로그는 그대로다. 다음 root 명시 판정을 기다린다.
