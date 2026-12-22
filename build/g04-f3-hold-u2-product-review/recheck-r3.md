**CHANGES_REQUESTED — OPEN: S0 0 / S1 1 / S2 0 / S3 0.**

G04-F3-HOLD-U2-PRODUCT-RECHECK-R3 비작성자 독립 재확인이다. BASE는 `cf1e561f8972f19c72f1417590fca8e69cdb6cde`, 대상은 작성자 `fix-r4/candidate/` 정확 15파일이다. 이전 report와 recheck-r2 및 실패 이력은 변경하지 않았다. 제품 후보를 고치지 않았으며 최종 채택은 오케스트레이터 소관이다.

U2P-R-01(CRLF 해시), U2P-R-02(cursor primary 보존), U2P-R-03(외부 handled exception을 local primary로 오인)은 이번 입력에서 CLOSED다. LF·CRLF 신규 89건, 원 bootstrap 반례와 scalar/cursor/cleanup·독립 Job/Library 표본 12건이 모두 PASS했다. 원 R2의 outer-handled bootstrap FAIL은 이번 동일 반례에서 PASS다. 소유 source 전체 AST의 `sys.exc_info`·`sys.exception` 호출은 0개다. M06은 아래와 같이 검증용 recipe 자체가 무효이므로 이 종결 근거에 더하지 않았다.

U2P-R-04 · **S1 OPEN — 실패한 native rollback의 transaction이 다음 새 요청으로 넘어가 미저장 성공을 반환한다.** 근거는 후보 `src/recoryn/storage/_library_db.py:652`의 loan 반환, `:670`의 실패 rollback 처리, `:793`의 새 loan 수락과 `src/recoryn/storage/library.py:933`의 `nested = connection.in_transaction`이다. transaction 잔존과 정당한 같은 요청의 중첩을 구별하지 않는다. 오류는 notes/cleanup_errors에 남지만 M slot은 다음 요청에서 재사용된다.

독립 합성 DB 실험 `recheck-r3-evidence/native-debt/`에서 실제 native Connection의 commit·rollback을 두고, 선택한 M connection에만 두 호출의 **native effect 전 OSError**를 명시 주입했다. 정상 control은 반환한 세션과 독립 readonly R 행이 일치한다. 장애 입력의 순서는 다음과 같다.

1. `old`를 생성하고 별도 native readonly 연결에서 `CREATED/0`을 확인했다.
2. transition의 COMMIT과 뒤따르는 두 rollback 시도를 effect 전에 실패시켰다. 원 COMMIT primary 객체는 그대로 전파됐고, M의 `in_transaction=True` 및 target fence가 남았다.
3. 주입을 해제한 다음 `get_session('old')`는 별도 R의 committed `CREATED/0`으로 재조정해 fence를 해제했다. **M의 native transaction은 여전히 True였다.**
4. `create_session('later')`는 오류 없이 `Session(CREATED,0)`을 반환했으나 별도 native readonly R에는 `later` 행이 없었다. 그 뒤 M transaction은 False가 됐다. 원 작업뿐 아니라 새 작업도 rollback된다는 소스 흐름과 일치한다.

첫 실패는 독립 probe `test_review_native_debt.py:53`의 `RETURNED_SESSION_MUST_HAVE_COMMITTED_ROW`다. 후보는 정상 1 PASS / 장애 1 FAIL, ERROR·SKIP 0이다. 순수 BASE archive에 같은 전제·주입·공개 호출을 적용한 counterpart는 2 PASS다. BASE 장애 경로는 다음 쓰기를 `OperationalError`로 거부하고 행도 없으므로 거짓 성공을 내지 않았다. BASE에서 이전 조회가 미커밋 상태를 보이는 별도 한계도 관측 파일에 보존했으며 이를 후보의 장점이나 새 발견으로 바꾸어 세지 않았다. 이는 **현재 U2 후보 대 공개 BASE의 회귀**이고, FIX-R3/R4가 처음 도입했다는 bisect 결론은 아니다. 실디스크 장애·사용자 DB·실제 녹음 손실을 관측한 실험도 아니다.

최소 정정은 target의 논리 fence와 native transaction/cleanup 부채를 분리하는 것이다. 새 loan/새 request에서 이전 transaction을 중첩으로 인정하지 말고 **업무 SQL 전** 해당 쓰기 연결을 안전하게 정리·격리하거나 거부해야 한다. 정리에 실패하면 원 오류와 부채를 유지해야 한다. 동일 loan·동일 token의 정상 중첩은 보존한다. 모든 전역 진단을 다시 엄격 fence로 막는 방식은 이 소유 문제의 해법이 아니다. 기존 P12의 실제 native rollback 완료 뒤 예외 주입과 이번 effect 전 실패를 구별해, 후속 새 요청의 성공이면 독립 committed 행이 반드시 있어야 한다는 손 oracle를 고정할 것을 권고한다. 코드 수정은 하지 않았다.

계약 판단: FIX3-CONT의 “후속 명시 호출이 별도 R committed snapshot으로 확인한 뒤 진행, 미확정이면 원 거부”와 FIX-R4의 target별 fence 원칙은 채택 설계·BASE 공개 조회 의도와 양립한다. 원 실패 COMMIT의 반환을 성공으로 고치는 동작은 아니다. 다만 R이 확인한 논리 상태가 native 쓰기 연결의 정리 완료를 증명하지는 않으므로 U2P-R-04를 닫기 전 전체 수락은 불가하다.

`_reconcile_entry_target`(:1489), `_sql_section`(:5200), `_reconcile_sql_target`(:5444)을 읽었다. 재조정 R SQL은 root 밖이며 write permit을 받지 않고, R busy timeout은 0이다. root·target S는 try-only, 단조시계 1초 예산을 공유하고 자동 retry는 없다. owner/run/등록된 ACK와 capture binding, instance/epoch·삭제 우선 검사를 진입 전후에 적용하고, 마지막 `discard_when`(:5539)은 캡처한 동일 stamp와 대조한다. capture/full-history 권위를 generic loan으로 대체하지 않는다. 이 예산은 native I/O를 선점 취소하는 hard timeout 보장이 아니다. profile의 관리 기여 Δ 수락과도 별도다.

전역 정책은 9함수·16지점으로 일치했다. none 11지점은 `deletion_history_status` 1, `invalidate_deletion_history` 1, `_verify_deletion_history_impl` 7, `check_local_catalog` 1, `check_management_history` 1이다. best_effort 5지점은 `sessions_page` 1, `pending_deletions` 2, `_inventory` 1, private `_transaction` compatibility 진입 1이다. strict target 진입은 이 선택과 별개로 유지된다. `_reconcile_global_targets`는 Exception만 격리하고 BaseException은 전파한다. 목록의 durable state/version 등은 실제 SQL 결과를 사용하며 실패한 optional repair를 RAM tuple로 대체하지 않는다. live/claim과 같은 기존 transient 표시를 durable 사실로 계산하지 않았다. 기존 `_live` AST와 12호출 및 DDL literal은 fix-r1 대비 그대로다.

fix-r1 이후 변경은 15파일 중 6개(jobs, _library_db, library, publish-race 시험, isolation 시험, lane 시험)이고 나머지 9개는 raw 동일하다. 6곳 local-primary 정정, OBS01/02의 `sqlite3.Row`를 tuple로 관측하는 정정, BASE `_seal_loop`/`_mark_interrupted`에 따른 INTERRUPTED/v2 손 기대 정정, P10/P13/P14의 채택된 계약 적응, P11 read-error 부정 보존, 전역 정책 추가를 각 중간 diff와 root 판정 스냅샷에 연결했다. P10의 stamp 경쟁은 실제 peer COMMIT 후 명시 오류로 새 fence를 만드는 입력이며 단순 set 삽입으로 대신하지 않았다. 새 사용자 동작 변경을 별도로 수락하지 않았다.

독립 실행은 다음과 같다. 시간은 부모 physical child 완료까지의 wall 초이며, 각 선택은 자동 retry 없이 한 번이다. ERROR·SKIP는 모든 표 행에서 0이다.

|선택|수집|PASS|FAIL|초|
|---|---:|---:|---:|---:|
|신규89 LF|89|89|0|106.744|
|신규89 CRLF|89|89|0|107.858|
|회귀2338 CRLF|2338|2302|36|536.187|
|fence 민감4모듈 CRLF 추가1회|288|288|0|381.909|
|원반례·cleanup·local 표본|12|12|0|3.997|
|독립 native-debt 후보|2|1|1|4.144|
|동일 장애 순수 BASE counterpart|2|2|0|4.172|

회귀 36 FAIL은 기존 독립 순수 BASE 2282선택의 36 FAIL과 **ID 집합·최종 실패 assertion 위치·E 문구가 전부 동일**했다. 이를 PASS로 바꾸지 않았다. BASE 기록의 2246 PASS와 후보의 2302 PASS 차이는 이 선택에 포함된 새 56건이다. 신규89와 회귀2338의 교집합56, 고유 합집합2371이며 별도 288 반복은 추가 의미행 분모가 아니다. Ruff check·format --check·mypy는 모두 exit0(0.875/0.170/7.859초), mypy는 새 cache를 썼다.

archive 고정 사본+정확15 overlay를 사용했다. LF와 CRLF raw는 각 newline-map에 따로 기록했고 실행 후 모든 선언 파일 raw가 입력과 같았다. 부모의 product import는 0, child는 physical base interpreter로 직접 spawn해 PPID를 부모 PID와 동일하게 단언했다. cwd/rootdir/pytest 설정·PYTHONPATH와 실제 recoryn import가 해당 사본 src에 속함을 확인했다. `-I -B`, `-p no:cacheprovider`, `-W error::ResourceWarning`, offscreen, owned TEMP/basetemp/cache 및 네트워크 거부 guard를 사용했다. 모든 XML은 완결, node 중복0·정확 선택 일치, 실패는 call 단계이고 setup/teardown PASS다. 실험 파일 DB는 전부 소유 build 사본 안의 합성 DB다.

I09/I10은 enqueue/grant/return 원시 event에서 interval을 다시 만들고, Δ·앞선 capture Γ·자기 서비스·잔여 r을 clamp 없이 재합산했다. 두 sealer의 앞선 미완료 등록 상한1을 사용한 `E_max=1.5+s_cap+s_own+r` 및 `b+ceil(λE_max)`를 독립 재계산했다. 모든 실행에서 capture pending 동안 관리 추월은 0이었다.

|선택|I09 Δ / E_max / 필요F|I10 Δ / E_max / 필요F|실제F|
|---|---|---|---|
|lf89|0.662114 / 1.847725 / 2|0.644011 / 1.867239 / 4|4|
|crlf89|0.667095 / 1.857256 / 2|0.653384 / 1.854481 / 4|4|
|crlf2338|0.658993 / 1.852817 / 2|0.676620 / 1.853580 / 4|4|
|crlf-sensitive288|0.671410 / 1.841538 / 2|0.675581 / 1.849635 / 4|4|

Δ는 독립 gate 1.5초 이하, FIFO는 2/4·4/4로 이전의 약0.67초·약1.85초와 일치한다. 이 컴퓨터의 유한 관측이며 native I/O 전체 최대시간이나 구현 전체의 무손실 보장이 아니다. I11의 4초 한계 실험을 정상 보장에 쓰지 않았다.

새 코드의 단일 span 변이는 최대6으로 마쳤다. 무관 control L01은 6건 모두 PASS이고 정역 patch로 원 raw 완전 복구를 확인했다. 결과에 맞추어 실행을 다시 만들지 않았다.

|변이|실제 target과 첫 실패|분류|
|---|---|---|
|M01 target 공개 입장 repair 생략|P10 call FAIL, `test_commit_publish_races.py:131`의 peer wait 실패 집계. 앞선 negative의 R 도달 barrier가 성립하지 않아 뒤의 의도한 positive assertion 미도달|MASKED(node FAIL을 목표 kill에 합산0)|
|M02 global none을 strict로|D08, `test_management_commit_isolation.py:495`, error열 index0이 StateConflict|KILLED|
|M03 best_effort repair 실패 재송출|D08, 같은 :495, error열 index2가 StateConflict|KILLED|
|M04 captured stamp를 최신stamp로 교체|P10, `test_commit_publish_races.py:573`, `DID NOT RAISE StateConflict`|KILLED(pytest의 거부 oracle 실패)|
|M05 마지막 publication deadline 비교 제거|P10 PASS. R 반환 후 시계 초과를 독립 `_reconciliation_root(deadline)` guard가 먼저 거부|MASKED(최종 비교 단독 검출 미입증)|
|M06 ambient exception으로 되돌리는 recipe|원 bootstrap 반례 PASS. 내 patch가 미사용 `primary`에 대입하고 실제 소비하는 `cleanup_primary`를 바꾸지 않았음|INVALID(검증자 recipe 오류, SURVIVED/kill 모두0)|

3 KILLED·2 MASKED·1 INVALID다. runtime은 target4 FAIL/2 PASS, control6 PASS로 분류와 node FAIL 수를 구별했다. M06은 source 실파일을 고치지 않고 무효 patch·로그·XML을 보존했다. 추가 site·정정 recipe 재실행은0이며 이 변이로 원03의 감도를 새로 주장하지 않는다. 준비 중 PowerShell 인용·불재 경로 읽기 오류도 metadata-read-errors에 남겼으며 제품 실험 INVALID에 섞지 않았다.

고정 입력(raw SHA256, LF 후보는 raw=LF)은 다음과 같다.

- `build/g04-f3-hold-u2-implementation/report.md`: `9d5442bfc6cd4961c560db6fcec91efef386edf9dcdf81ac7bde41e1c0dccb86`
- `build/g04-f3-hold-u2-implementation/seal.json`: `6cddb68e1c84a4a8366d435ec01d05d931ac01b23063451f714f0b4c3e8c6167`
- `build/g04-f3-hold-u2-implementation/fix-r4/explicit-policies.json`: `447d2b6c448ee90108d15e8cef13a383d7b09d8eeaaf644190d34d42a8744faf`
- `build/g04-f3-hold-u2-implementation/fix-r4/candidate.diff`: `585efc5a55e869185188f81d693bdc28805183c9a7b708e193e222ce5b6609bd`
- `build/g04-f3-hold-u2-implementation/fix-r4/source-table.json`: `5b500bfc3f92bb158d4e8a2cf790e7930f4000f9e16eb80df0900028fb1f4130`
- `build/g04-f3-hold-u2-implementation/fix-r4/source-table-BASE-alias.json`: `0f2052ec97c1f0c20a4d3d11ec47152d7933432b79b9c26bdff448533159b56e`
- `build/g04-f3-hold-u2-product-review/recheck-r2.md`: `ced07782888e8e48401ade182446ef78cd73a999f1058a4f3b7ce24b66a8d821`
- `build/g04-f3-hold-u2-product-review/recheck-r2-evidence/seal.json`: `8a498a1450b03ddc68cf558e8ac3a0ef7ec9d59ce6fce3bfcf54b6317a778ec3`
- `build/g04-f3-hold-u2-product-review/recheck-r3-plan.md`: `713a3a75291f37a2245c474679e790a967db1fa6559e981e9b955b57c7d4c31a`

|候補path|raw SHA256|
|---|---|
|`src/recoryn/app/recording.py`|`773a1de7f00f8b742dcd7765ab7661fe23c78cd0bddce6ab061375491911e150`|
|`src/recoryn/content/store.py`|`2a862aeb69e9dbd51b6976d4038ed0f824872b61bac3ec8c528315aee50c8451`|
|`src/recoryn/jobs/__init__.py`|`5e9597e4e504341d998f2e869fce86dcd2ad53d8403db22ebf585518b31e6b7b`|
|`src/recoryn/storage/_coordination.py`|`9512c9d107f50cf6a3f1c1ffc1be81d027595298df077f4ed410aace9d463724`|
|`src/recoryn/storage/_library_db.py`|`138a834538a336c1afc9abc864cc9d179e71cc20a4e9d3e34fe33bfc8d7cedc6`|
|`src/recoryn/storage/chunks.py`|`788472e725625952c17077657ca0f6bb6736419f9d05370647df7ffd9cd9c844`|
|`src/recoryn/storage/library.py`|`1e4c716dd7005a6de5edd08b56d0358503fd5b689090933686d027a6d013f6f9`|
|`tests/integration/test_append_fencing.py`|`74c247cfb660de0a0844382de1167d17ff84bf0e02ff17371e050f2459bf5665`|
|`tests/integration/test_commit_publish_races.py`|`0adcd72d91d9216a9007d60a18b3d6cdd98c65fd91a6913ae5ecbeaaade7032f`|
|`tests/integration/test_management_commit_isolation.py`|`fae88bcd39772f5ff470dc19f1747ecd4f546cabca4dcef24c22c6e24f10cdb7`|
|`tests/integration/test_pending_deletion_restart.py`|`e3cececdb01d41441c46bf986d2e9bfd452836877392ac1b92311bef51f0f20c`|
|`tests/integration/test_unfinished_recovery.py`|`fc2734c10120a6ae0c09d8e9b3725fbe0ab1945bfa0aca7293b6ce8854121e54`|
|`tests/unit/test_deletion_history_index.py`|`2d905a18bb2ff9b0c84e071e1d6264ffc9375bbd217c51bf4e84d025bcfe573b`|
|`tests/unit/test_library_db_lanes.py`|`fdceaf5e9d12117bb2e6876e6f1eae090236d9deba5f9a350182ff6038e7bedb`|
|`tests/unit/test_storage.py`|`8918ec57721427ef83a2a77035c775c1b4979cf0be2e63300b161d37655ca6ca`|

원자료·root 판정의 읽은 시점은 `recheck-r3-evidence/inputs.json`, `root-verdict-snapshot.json`, `static-review.json`에 고정했다. 선택·출처·XML·실패 대조는 `normal-audit.json`, 변이 정역 patch와 첫 실패는 `mutation-audit.json`, profile은 `independent-profile-arithmetic.json`에 남겼다. 관측 JSON도 `retained-observations/`에 복사했다. 원 R1/R2 봉인 자료와 후보15·작성자 입력의 최종 일치는 `final-input-check.json`, 이번 신규 자료는 `seal.json`으로 결속한다.

미실시: 전체 suite, coverage/wheel, 실제 Python3.11, 원격 CI, 실장비 음성·실제 vault·외부 서비스, 비협조 OS 장애의 전수 검증, native I/O의 hard preemption, 수정 후 S1 종결. R1/R2 당시 전체 결과를 이번 성공으로 옮기지 않았다. 공유 source/unit/계약/배정표/Git 쓰기, 다른 pane 조작, 위임은 0이다. 이번 제품 판정은 U2P-R-04 때문에 CHANGES_REQUESTED이며 자기 최종 승인이 아니다.
