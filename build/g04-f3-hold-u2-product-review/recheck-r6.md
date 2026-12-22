**CHANGES_REQUESTED — OPEN: S0 0 / S1 0 / S2 1 / S3 0.**

G04-F3-HOLD-U2-PRODUCT-RECHECK-R6 비작성자 재확인이다. BASE `cf1e561f8972f19c72f1417590fca8e69cdb6cde`, FIX-R11 정확23(source19+문서4), 작성자 report `10a74d7c…`를 고정했다. 후보·공유 source/tests/docs/배정표/Git·원 보고를 고치지 않았다. 작성자 전체 성공은 읽기 증거이며 최종 통합·공개 승인은 root 소관이다.

U2P-R-01~04는 CLOSED를 유지한다. 원 native-debt probe2도 바이트 그대로 재실행해 PASS했다. **U2P-R-05의 stale names→writer 중단 원인 정정은 확인**했다. 실제 directory mtime 경쟁을 만든 손 대조가 진행됐고, 원 GS0224회에서 `_fail` 호출·`_writer_error`가0이었다. 다만 GS02 원 프로그램 전체 수락은 아래 새 조회 실패 때문에 종결할 수 없다. 기존 실패·원본·이력·MASKED/INVALID는 그대로 보존한다.

U2P-R-06 · **S2 OPEN — GS02 tick의 비등록 조회 거부와 원 시험 계약 불일치.** 원 harness/관찰자를 CRLF bytes 그대로 새 사본3개에서 실행했다. 첫8과 둘째8은 PASS, 셋째8은7 PASS/1 FAIL이었다. 실패는 `test_review_gs02.py::test_review_gs02_repeat[GS02-owned-0-2]`(3번째 사본, repeat0,2트랙), 원 `tests/integration/test_index_failure.py:445`의 `not thread.is_alive() and errors == []`다. 실제 오류 목록은 `StateConflict('SESSION_OPERATION_IN_PROGRESS')`1개였다. setup/teardown은 PASS다.

tick에서 `_journal_prefetch`/관리 consume 뒤 `library.chunks('rec')`를 호출한다. shared `consume`은 StateConflict를 잡아 DELETED로 반환하므로 그 지점이 원인이면 tick의 첫 비교는 AssertionError가 된다. 관측된 **StateConflict는 뒤의 chunks 호출에서 나온 것**으로 소스상 구별된다. 내부의 정확한 raise 지점/fence·gate 상태는 이 원 harness가 저장하지 않아 미확정이다. 이는 이전 writer ValidationError·SEALER_FAILED·stop 거부와 다른 cut이며, 새 RetryWriteObservation의 공개 유출로 오표기하지 않는다.

이 행의 관찰에는 `_fail`0, `_writer_error=None`, `storage_failed=False`가 남았다. stop·PCM 검증에 도달하기 전에 조회 단언이 실패했으므로 해당 행의 FINALIZED/전량 PCM/3ACK를 성공으로 계산하지 않는다. 다른23행의 성공으로1 FAIL을 소거하지 않았다. 그 뒤 별도 영향3068은 모두 PASS였지만 이 반복 실패를 재시도해 통과시킨 근거로 사용하지 않는다.

최소 후속은 chunks 진입의 동일 오류 traceback/cause·purpose·target fence stamp·실제 S/H/K/owner/ACK 상태를 한정 관찰해 원인을 고정하는 것이다. 소스 경로는 `library.py:2454`의 chunks→`_sql_section`→get_session/_live이며 target 재조정·허용된 경합 거부 등 여러 지점에서 같은 공용 code를 낼 수 있다. **정당한 일시 거부라서 원 시험의 내부 가정이 틀린 것인지, 원 GS02의 healthy lookup 계약을 깨는 제품 동작인지 root 판정이 필요**하다. 전자여도 기대 적응은 계약 결정/별도 배정 뒤 해야 한다. 조회 오류를 무조건 무시하거나 fence를 건너뛰고 성공을 주거나 deadline을 늘리는 정정은 권고하지 않는다. 이번에는 제품·입력·손 기대를 바꾸지 않았다. S2 한 건으로 추적하고 GS02 전체 인수는 보류한다.

원칙별 독립 대조는 다음과 같다.

|경계|실제 확인|
|---|---|
|capture 상한/target fallback|실제 `_list_journal` 반환 뒤 directory mtime를1ms씩 바꿨다. clear/무관 malformed body는 최대3 names 뒤 actual target R로 진행하고 continuation도 통과했다. 10ms가 먼저 끝나면 names가3보다 적을 수 있다. 새 receipt/epoch 갱신0.|
|삭제·손상·hint|실제 committed target 삭제 row, target journal entry는 거부했다. unknown `.tmp-*`, 손상 generation row는 ValidationError로 거부했다. hint는 names-only negative이고 다른 session body를 열거나 positive authority를 만들지 않는다.|
|register 단일 deadline|admission churn과 최종 guard churn 성공 시 actual chunk1/INSERT1/guard1이었다. body를 재실행하지 않았다. deadline은 실제 clock 출발값에서5초 원 예산, 첫 관측 중6초를 넘겨 permit OperationalError/code5/origin=permit, chunk0/INSERT0을 확인했다. native BUSY 실측이라고 세지 않는다.|
|최종 guard와 child|guard의 target 확인 중 실제 parent transaction·tx_depth1·같은 parent object와 native debt가 유지됐다. 별도 child는 committed7을 읽고 parent의 pending8을 보지 않았다. parent 복원 뒤8을 읽고 COMMIT 후 독립 연결에서8을 확인했다.|
|child 오류·close|실제 child의 없는 table OperationalError가 같은 객체로 전파됐고 parent/active/debt를 복원했다. 열린 child barrier에서 owner CLOSING·active1·close 미완료를 확인한 뒤 반환 후 실제 CLOSED/active0으로 끝났다. 일반 mismatched nested-lane 거부를 없애지 않았다.|
|root·권위·비등록|target SQL helper는 root 밖에서 실행된다. 관리/health/read의 처리와 register/read kind를 명시 분기하고 purpose 문자열로 추론하지 않는다. 관리의 기존 names-publication 거부 기대도 신규89에서 유지됐다. 단 위 R06 때문에 모든 비등록 조회 동작이 수락됐다고 주장하지 않는다.|

capture의 총3회/10ms budget은 fence 소유이고 read helper가 내부3배 retry를 보태지 않는다. register는 admission/final guard×각2 read cut=4 cut, cut마다≤3회/10ms이고 같은 원 deadline을 추가 상한으로 쓴다. OS/native I/O 자체나 names hint의 directory 규모 비용을 hard realtime 상한으로 세지 않는다. target proof는 provider/해당 entry/해당 RAM negative cut을 묶고 다른 session stamp/global epoch를 전체 권위로 사용하지 않는다. positive history receipt와 저장·복원 가능한 운영 권위를 발급하지 않는다.

45개 호출점의 파일·행·caller/callee가 실제 AST와 모두 일치했다. 이 대조는 해당 표의 구문 결속이며 모든 미래 callback/예외 interleaving의 완전 증명은 아니다. source는 R9 대비 runtime3(_coordination/_library_db/library)+lane 시험에 집중됐다. public register/등록 body/최종 guard·기존 transaction/debt cleanup의 핵심 메서드와 BASE DDL literal은 AST/값 동일을 확인했다. 기존 formal parameter/ID·89 분모와 src의 ambient sys.exc_info/sys.exception0도 유지됐다.

실행 결과(각 사본 선택1회, 자동 retry0, 부모 wall 초):

|선택|수집|PASS|FAIL|초|
|---|---:|---:|---:|---:|
|독립 손12+원 native-debt2|14|14|0|4.628|
|원 GS02 첫8|8|8|0|67.924|
|원 GS02 둘째8|8|8|0|65.249|
|원 GS02 셋째8|8|7|1|62.069|
|신규89 LF|89|89|0|98.614|
|신규89 CRLF|89|89|0|99.926|
|지정 영향14모듈 CRLF|3068|3068|0|384.103|

모든 XML은 완결·node 중복0·고정 선택 일치, setup/teardown PASS, ERROR/SKIP0이다. GS02는8개의 같은 입력을3사본에서 실행한24회이며 새로운 semantic24행 분모가 아니다. 전체 pipeline launcher exit0은 증거 생성 완료이고, 각 process/XML의 FAIL을 PASS로 바꾸지 않는다. 정적3은 새 cache에서 exit0(Ruff/format/mypy 0.280/0.172/5.450초)이다.

|영향 모듈|실행수|
|---|---:|
|`tests/integration/test_append_durability_crash.py`|120|
|`tests/integration/test_append_fencing.py`|173|
|`tests/integration/test_commit_publish_races.py`|25|
|`tests/integration/test_deletion_history_authority.py`|298|
|`tests/integration/test_index_failure.py`|76|
|`tests/integration/test_management_commit_isolation.py`|27|
|`tests/integration/test_track_health.py`|383|
|`tests/property/test_append_durability_model.py`|860|
|`tests/property/test_track_health_case_space.py`|168|
|`tests/unit/test_append_durability.py`|52|
|`tests/unit/test_index_failure.py`|272|
|`tests/unit/test_library_db_lanes.py`|37|
|`tests/unit/test_seal_phases.py`|49|
|`tests/unit/test_track_health.py`|528|

부모 product import0, physical interpreter direct spawn/PPID 단일 hop, 실제 cwd/rootdir/설정/PYTHONPATH·recoryn import는 각 사본 src였다. raw BASE archive469+정확23 overlay, Python만 CRLF 변환·원 -text bytes 보존, 전체 선언 파일 raw 사후 동일을 확인했다. 원 GS02 harness의 실제 CRLF bytes는 R5 파일과3사본 모두 같다. no:cacheprovider/-I/-B/offscreen/ResourceWarning error/offline guard를 유지했고 cache/TEMP/basetemp는 `recheck-r6-evidence/` 안이다. 공유 Git/원 후보 쓰기0이다.

변이는 최대5에서 멈췄다. 단일 연속 span/새 사본/control L01→target 순서, 정역 patch의 원 raw 완전 복구·예측 mutant SHA 일치를 확인했다. control5 PASS다. **4 KILLED/1 MASKED, SURVIVED·INVALID·감사만 검출0**이며 KILLED의 구체 목표를 구별한다.

|변이|실제 결과|분류|
|---|---|---|
|M01 stale names를 ValidationError로 복귀|capture clear 진행 oracle가 actual ValidationError로 실패(`test_review_r6.py:55`)|KILLED|
|M02 stale-exception 경로의 재관측 상한 제거|names4가 실제 도달해 CAPTURE_NAMES_BOUND_MAX3 실패, 뒤의 positive 실패(:55)|KILLED, hang/timeout 검출로 세지 않음|
|M03 target verdict의 journal entry 무시|실제 target entry가 있는데 fence body가 진입, ACTUAL_TARGET_OR_CORRUPTION_MUST_REFUSE(:58)|KILLED|
|M04 외부 register permit adapter를 private Retry로 교체|control/target 모두PASS. 내부 `_register_chunk`(:2405) adapter가 먼저 OperationalError/code5/origin=permit로 정규화|MASKED, 바꾼 외부 branch 미도달. 외부 adapter 감도/kill 미입증|
|M05 child 반환 parent 복원 삭제|실제 current=None 대 원 parent 불일치, CHILD_MUST_RESTORE_EXACT_REAL_PARENT(:134)|KILLED|

M05의 test-finally는 원 assertion FAIL을 남긴 뒤 실제 원 parent object를 cleanup에만 복원해 고아 loan/timeout이 원 실패를 가리지 않게 했다. 정상 실행에 fake TLS/view/권위를 주입한 것이 아니며 mutant를 성공으로 고친 것도 아니다. M04를 독립 보호에 가린 것으로 보존하고 추가 site·수정 mutant를 실행하지 않았다.

고정 입력 raw SHA256은 다음과 같다.

- `build/g04-f3-hold-u2-implementation/report.md`: `10a74d7c362483cd76650d286bf2870600103a196f5e87674af7db59513e001e`
- `build/g04-f3-hold-u2-implementation/seal.json`: `ddac1adad7efe1b880ddb6c3b45c14c86b30f99e298de89b4a4522618685024c`
- `build/g04-f3-hold-u2-implementation/final.json`: `645654813d9e55213d927e266f5d6b123e0d5b03594e30edc81ba37b3f5d638e`
- `build/g04-f3-hold-u2-implementation/fix-r11/spec-exact23-final-r2.json`: `0ee2a8a30dc8c33b067fb14ef8e1bacdbee3e15e9d451992f90e425b21b1a50e`
- `build/g04-f3-hold-u2-implementation/fix-r11/retry-call-audit.md`: `7ee1e771636d2556bb294ab10bce54dd28d927cebf02e07d1a5a36f08ad287f9`
- `build/g04-f3-hold-u2-implementation/fix-r11/retry-call-audit.json`: `b779983bfbc61b4eb38245516a3fbdc5be96a0f46cdd28bb9f43d5d132f70f40`
- `build/g04-f3-hold-u2-implementation/fix-r11/plan-clarifications.md`: `a646458b9f01adb331a8f2d73c06edab1a80ec3efcb6eb701a9023f139527e3e`
- `build/g04-f3-hold-u2-product-review/recheck-r5.md`: `5fbec3790863bc5ec9ee98a6fb5fa95831d9419f649dafdc3d58c2cf81a1931a`
- `build/g04-f3-hold-u2-product-review/recheck-r5-evidence/seal.json`: `aa0c5483a5e85aabaea7c5f7cea099ad85c8081e5f60adb6b99d635bd775ffee`

|R11 핵심 변경 후보|raw=LF SHA256|
|---|---|
|`src/recoryn/storage/_coordination.py`|`cf235ba8a6cdea0c0796acf294b33b6be0a6177d2a70180d6ec7ce114f6ec003`|
|`src/recoryn/storage/_library_db.py`|`b5c9e8a6ac922612d9a61180c66410bb736386d9140fe75c98a4f3d28996dd67`|
|`src/recoryn/storage/library.py`|`a6e05842c4c7f2e66b03dc630a997526507dfd721649609926d1862efdabbec3`|
|`tests/unit/test_library_db_lanes.py`|`bbaa6a4df2a8075e9f6334dc9a574f4e7ecc95978eb2767016a927ca2a7408b7`|

정확23 전체 hash/path는 `recheck-r6-evidence/inputs.json`, 실행 입력/원 GS02 bytes 결속은 `execution-pins.json`·각 spec/newline-map, 결과/첫 실패는 `result-audit.json`·각 XML/phases/log다. `residual-analysis.json`은 R06의 source상 deduction과 미확정 지점을 구별한다. 호출점/AST·원 판정은 `static-review.json`·`root-verdict-snapshot.json`, 원 자료·후보 불변과 관측 사본은 `final-check.json`·`retained-observations/`, 신규 봉인은 `seal.json`에 있다. build 경로는 버전 문서로 존재하는 링크라고 표시하지 않았다.

미실행: 전체 suite/coverage/wheel 재실행, 실3.11·원격CI·실장비/음성/모델/vault, 비협조 외부 actor의 무제한 변경·I/O hard deadline, R06의 내부 raise 지점 결정적 추적과 수정 후 종결, 모든 관리 API의 churn 중 성공. 작성자 전체31326 PASS/skip2와 coverage7/wheel은 읽기 감사 자료이며 내 전체 성공으로 옮기지 않았다. 문서4는 hash 고정만 했고 의미·최종 공개를 자기 승인하지 않는다. root/p9 QA-R2와 최종 인수 전에 R06의 제품/시험 계약을 판정해야 한다.
