**RECHECKED_ACCEPTABLE — OPEN: S0 0 / S1 0 / S2 0 / S3 0.**

G04-F3-HOLD-U2-PRODUCT-RECHECK-R4 비작성자 재확인이다. BASE `cf1e561f8972f19c72f1417590fca8e69cdb6cde`, 대상은 `fix-r5/candidate/` 정확15다. U2P-R-04는 이번 입력에서 CLOSED이고 새 제품 발견은 없다. 원 R3의 S1 FAIL과 R1/R2/MASKED/INVALID를 보존한다. 이 판정은 이번 정정 범위이며 정확 tree 전체 QA·최종 통합 승인은 root의 별도 gate다.

변경은 `_library_db.py`, `library.py`, `test_library_db_lanes.py` 세 파일뿐이며 다른12는 R4 raw와 같다. Library의 기존 메서드 중 변경은 `_transaction` 하나, 추가는 `_transaction_depth` 하나이고 다른168 메서드는 AST 동일하다. lane의 변경은 `_Slot.native_debt`, 알려진 private 오류 두 값, loan/frame/borrow/release/close의 지정 경계다. unit은 L14에서 새 subtrace를 부르는 한 줄과 그 helper append를 되돌리면 R4 bytes가 완전히 복구된다. 기존 DDL literal·권위/삭제/재조정 코드·Job/Content source는 불변이다. source 전체의 ambient `sys.exc_info/sys.exception` 호출은0이다.

U2P-R-04 종결 근거: 원 독립 probe `recheck-r3-evidence/native-debt/tree/test_review_native_debt.py`를 **bytes 그대로** 새 사본에 복사했다. 원 기대 “성공 반환이면 별도 native readonly R에 CREATED/0 행 존재”와 실제 native effect 전 COMMIT/rollback 주입을 유지했다. 정상 control과 장애→R 재조정→새 create 두 행이 모두 PASS했다. R이 논리 fence를 없앤 뒤에도 M의 transaction이 남는 cut을 그대로 지나지만, 새 요청이 먼저 실제 rollback을 완료하고 새 BEGIN/COMMIT한 뒤에만 성공한다. 이전 원 FAIL을 새 결과로 덮지 않았다. 주입은 명시 합성 오류이며 실제 디스크 장애 실측이 아니다.

독립 추가 표본은 Library M / Job L / Content L × rollback 예외·정상반환/no-effect의6행이다. 실제 native Connection에 BEGIN하여 transaction을 남기고 해당 rollback만 명시 주입했다. 모두 loan body 진입0·업무 SQL0으로 거부했다. 예외는 같은 OSError 객체, no-effect는 정확 `_LaneError('TRANSACTION_CLEANUP_PENDING')`였다. 실제 `in_transaction=True`·부채True를 확인했고, 주입 해제 뒤 **실제 정리 후** 같은 slot을 정상 transaction으로 재사용했다. 이는 각 실제 owner의 공통 진입에 대한 직접 실행이다. Job/Content 공개 callback 전체를 이6행으로 대체 검증했다고 주장하지 않는다. 두 공개 경로가 같은 owner.borrow(L, request)와 loan.transaction을 사용하고 실제 native connection을 공급하는 것은 source로 별도 대조했다.

동일 loan/thread/current/request token의 frame은 깊이1→2→1→0을 유지했다. 다른 실제 thread는 SQL 전에 SQL_LOAN_OWNER_INVALID로, 다른 실제 pending request identity는 TRANSACTION_OWNER_MISMATCH로 거부했고 기존 frame/token을 복구했다. Library legacy bookkeeping은 같은 connection이면 중첩, 다른 실제 connection이면 거부, 종료 후 threadlocal None임을 확인했다. unpublished constructor의 `_bootstrap_write` 본문은 AST 불변이며 실패 연결을 caller에 공급하지 않는다. constructor의 모든 실패 조합을 새로 실행한 것은 아니다.

검증자 harness 이력은 별도다. 처음 frame 표본은 root 아래에서 coordinator.request를 만들어 기존 ROOT_SQL_REENTRY에 막혔다. 원 실행은 **9 PASS/1 call FAIL(harness INVALID1)**로 보존했다. 요청 생성·finish만 `_without_root()`로 옮긴 새 사본에서 같은 frame 소유 단언을 단독1회 실행해 PASS했다. 입력·손 기대·source를 바꾼 것이 아니며, 원 실행을10PASS로 소급하지 않는다. 자동 retry는0이고 올바른 선행조건의 새 표본1회로 구분한다.

안전성 읽기 근거는 후보 `src/recoryn/storage/_library_db.py:623`(frame), `:646`(transaction), `:676`(release), `:823`(fresh loan), `:926`(실제 close)와 `src/recoryn/storage/library.py:923`(명시 depth), `:943`(BEGIN/COMMIT)다. fresh M/W/L은 C·slot을 소유한 뒤 native 상태를 검사하고 rollback 후 다시 검사한 다음에만 `_local.current`를 공개한다. native_debt bool만을 허가 증거로 쓰지 않는다. 정리가 실패하면 slot은 부채를 유지하고 실패한 취득의 C/active를 회수한다. 다음 요청도 같은 검사를 거치므로 부채를 지운 척한 재사용이 없다. 정상 반환한 rollback의 no-effect도 재확인으로 거부한다. release는 원 primary와 cleanup-only 오류 우선순위를 유지하며 실제 close 성공 때만 해당 쓰기 slot을 해소한다. 논리 target fence 해제는 native cleanup ACK가 아니다. 전역 none/best_effort나 capture 우선·원 Δ gate를 바꾸지 않았다.

실행 수치(각 선택1회, 부모 wall 초)는 다음과 같다. 모든 XML은 완결·고유 선택 일치이며 ERROR/SKIP0, setup/teardown PASS다.

|선택|수집|PASS|call FAIL|구분|초|
|---|---:|---:|---:|---|---:|
|신규89 LF|89|89|0|제품FAIL0|106.228|
|신규89 CRLF|89|89|0|제품FAIL0|107.212|
|원반례2+추가8|10|9|1|harness INVALID1 포함|3.812|
|올바른 frame 선행조건 단독|1|1|0|제품FAIL0|3.617|

정적3은 새 cache로 Ruff check·format --check·mypy 모두 exit0이다. 시간은 0.301/0.179/5.641초다.

부모 product import0, child는 physical base interpreter 직접 spawn·PPID 단일 hop이다. cwd/rootdir/설정/PYTHONPATH·실제 recoryn 출처는 각각의 archive+overlay 사본 src이며, 모든 선언 파일의 실행 전후 raw 동일을 확인했다. LF/CRLF는 별도 raw와 LF map으로 대조했다. `-I -B`, `-p no:cacheprovider`, offscreen, `-W error::ResourceWarning`, 네트워크 거부 guard를 유지했다. cache/TEMP/basetemp는 모두 `build/g04-f3-hold-u2-product-review/recheck-r4-evidence/` 아래다. 사본은 기존 봉인 raw BASE archive에서 만들었고 Git 쓰기0이다.

변이는 단일 연속span·한사본한site이며 control L01→target 순서다. 전4 control PASS, target은 아래 첫 실제 call assertion FAIL이다. 정역 patch로 원 raw 복구·예측 mutant SHA 일치를 직접 확인했다. 4 KILLED, MASKED/감사만 검출/SURVIVED/변이INVALID는 모두0이다. 위 harness INVALID1과 변이 분류를 섞지 않는다.

|변이|target·첫 assertion|판정|
|---|---|---|
|M01 공개 target entry repair 생략|D08 `test_management_commit_isolation.py:350`, 첫 chunks error가 None 대신 SESSION_OPERATION_IN_PROGRESS|KILLED|
|M02 fresh-loan actual rollback 생략, 뒤 재확인 유지|L14 `test_library_db_lanes.py:1018`, transient fault 해제 후 repair 양성의 error None·outcome 존재 불일치|KILLED(안전한 거부지만 필요한 회복 양성을 잃음)|
|M03 rollback 뒤 native 재확인 제거|독립 library/noop `test_review_debt_r4.py:44`, CLEANUP_BEFORE_LOAN_BODY|KILLED|
|M04 fresh write-loan debt guard 전체생략|같은 독립 library/noop :44, CLEANUP_BEFORE_LOAN_BODY|KILLED|

M01은 pA 주장과 같은 source 문장 제거·D08 oracle를 독립 실행해 직접 확인했다. 내 pass 주석은 pA의 주석과 달라 mutant raw SHA를 별도로 남겼다(실행문·목표는 같다). R3 M01/P10의 앞선 barrier MASKED를 이 D08 kill로 고쳐 쓰지 않았다. M03/M04는 rollback이 정상 반환했지만 native transaction이 남는 경우를 구별하므로 단순 OSError 거부만으로 통과하지 않는다.

고정 입력 raw SHA256은 다음과 같다. 후보 LF bytes는 raw=LF다.

- `build/g04-f3-hold-u2-implementation/report.md`: `f706ed4ec4235bd3fa3358f9d0cd31c6daefaadfaf2047f0a544403ffa1bd080`
- `build/g04-f3-hold-u2-implementation/seal.json`: `04a2707276a97c25c033eaed96da598ce9af486895fb0646b87e7691afaa20a9`
- `build/g04-f3-hold-u2-implementation/fix-r5/candidate.diff`: `896253fcec9ca6b3680baff8a71ceb9d61e0a76a52c1e7a26854e99b7b5ab2b8`
- `build/g04-f3-hold-u2-implementation/fix-r5/plan.md`: `308c19b0cf555d43374fa70253b5783b7b04880501e5fd3bf2c78d7c5a60bb6f`
- `build/g04-f3-hold-u2-product-review/recheck-r3.md`: `8122358fe1caea7a89da517f81932feb8ab6016eb2083fc4455b26a4fe28bb3a`
- `build/g04-f3-hold-u2-product-review/recheck-r3-evidence/seal.json`: `4d2ceeb4450983f58daaa96f46ab108419fd05496df867c26ca48e113d43da69`
- `build/g04-f3-hold-u2-product-review/recheck-r4-plan.md`: `d113355ef7de3d96ab1b01f82dbba306dc4cba61311a33cfc45c6ccd7d389395`

|후보 path|raw SHA256|
|---|---|
|`src/recoryn/app/recording.py`|`773a1de7f00f8b742dcd7765ab7661fe23c78cd0bddce6ab061375491911e150`|
|`src/recoryn/content/store.py`|`2a862aeb69e9dbd51b6976d4038ed0f824872b61bac3ec8c528315aee50c8451`|
|`src/recoryn/jobs/__init__.py`|`5e9597e4e504341d998f2e869fce86dcd2ad53d8403db22ebf585518b31e6b7b`|
|`src/recoryn/storage/_coordination.py`|`9512c9d107f50cf6a3f1c1ffc1be81d027595298df077f4ed410aace9d463724`|
|`src/recoryn/storage/_library_db.py`|`8d9b4879337c2ef46907d324186a24f867f610c6e38bcda382fa22709dbcaff4`|
|`src/recoryn/storage/chunks.py`|`788472e725625952c17077657ca0f6bb6736419f9d05370647df7ffd9cd9c844`|
|`src/recoryn/storage/library.py`|`96568f5492db410450f01220b75356715e717a818074c357515464533f92a320`|
|`tests/integration/test_append_fencing.py`|`74c247cfb660de0a0844382de1167d17ff84bf0e02ff17371e050f2459bf5665`|
|`tests/integration/test_commit_publish_races.py`|`0adcd72d91d9216a9007d60a18b3d6cdd98c65fd91a6913ae5ecbeaaade7032f`|
|`tests/integration/test_management_commit_isolation.py`|`fae88bcd39772f5ff470dc19f1747ecd4f546cabca4dcef24c22c6e24f10cdb7`|
|`tests/integration/test_pending_deletion_restart.py`|`e3cececdb01d41441c46bf986d2e9bfd452836877392ac1b92311bef51f0f20c`|
|`tests/integration/test_unfinished_recovery.py`|`fc2734c10120a6ae0c09d8e9b3725fbe0ab1945bfa0aca7293b6ce8854121e54`|
|`tests/unit/test_deletion_history_index.py`|`2d905a18bb2ff9b0c84e071e1d6264ffc9375bbd217c51bf4e84d025bcfe573b`|
|`tests/unit/test_library_db_lanes.py`|`ba37d5ba19262e5e3000ca39f0451f6450a21e3c9c44cbb3b7a2b23193280da7`|
|`tests/unit/test_storage.py`|`8918ec57721427ef83a2a77035c775c1b4979cf0be2e63300b161d37655ca6ca`|

계획은 `recheck-r4-plan.md`, 정확 입력은 `recheck-r4-evidence/inputs.json`·`probe-inputs.json`, 독립 delta·AST는 `delta.patch`·`static-review.json`, 실행·변이 첫 실패는 `result-audit.json`과 각 XML/phase/log에 있다. 원/정정 probe bytes는 `hand-probes/`, 판정에 필요한 합성 관측은 `retained-observations/`에 복사했다. 원 R1/R2/R3 봉인 자료·후보15·입력 불변 확인은 `final-check.json`, 신규 자료의 hash 결속은 `seal.json`이다.

미실행: 회귀2338·288 반복·전체 suite·coverage/wheel·실제3.11·원격CI·실장비/음성/모델/vault·native I/O hard timeout·모든 rollback/close 장애의 전수 검증. 이전2302/36을 이번 후보의 실행 수치로 옮기지 않았다. 원 R1~03 종결은 유지되지만 그 전체 증거를 새로 반복하지 않았다. 제품/시험/공유문서/배정표/Git 수정·다른 pane 조작·위임0. 본 보고는 원 결함 정정의 독립 재확인이고 최종 공개 승인이나 설계 전체 보장이 아니다.
