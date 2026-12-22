**BLOCKED — G04-F3-HOLD-U2-FIX-R14 / 작성자 게이트 미충족(storage branch coverage 89.10% < 90%, 전체 suite UI 17 FAIL 미분류)**

작성 rcy-claude04(root, D05로 직접 작성; w5:pA는 이 배정을 시작하지 않았고 다시 보내지 않는다) / 비작성자 검토 미정(Codex 한도 해제 뒤 pB 예정) / 자기 최종 승인 0. 판정 근거 R13HAND01 `build/g04-f3-hold-u2-scope/decision-r13-hand01.json` raw 986ef0c0…. BASE cf1e561, 정확 23(runtime 7 + 시험 12 + 문서 4). 출발점은 FIX-R13 후보(`fix-r13/candidate`, report e2594b7b…)다.

## 변경 범위

제품 src 변경 0. R13 대비 바뀐 파일은 시험 3개뿐이다(나머지 16 후보와 문서 4는 bytes 그대로).

|파일|LF bytes|LF SHA256|R13 대비|
|---|---:|---|---|
|`tests/unit/test_library_db_lanes.py`|188892|`e2ae084e800a868341e982874d41baeb554a49edbbceaf26890d9c20a810b237`|+18/−2|
|`tests/integration/test_commit_publish_races.py`|48690|`7ab6a6c4373b9379caae370b2315698ddef4b7def9b1341379379c6dedce713d`|+77/−22|
|`tests/integration/test_management_commit_isolation.py`|245620|`0cde37abaf1b6d9dd604971e9727e0a2bb2fce13c16a12b0dbdaceb624effe76`|+32/−5|

diff: `delta-*.diff`. 편집 스크립트: `apply_r14.py`, `apply_r14_d08b.py`, `apply_r14_d08c.py`, `repin_p.py`(정확 1회 치환 assert).

## 바꾼 기대와 사유(모두 R13HAND01)

|ID|위치|변경|조항|
|---|---|---|---|
|L14|`_native_debt_case` repair/refuse|get_session 뒤 `version('old') == 0` → `== stamp`(읽기 전 값, >0). JSON `logical_fence_after_R` = stamp|(1)|
|L14|refuse|capture_health("old") 뒤 stamp 0 단언 추가(capture_health는 query-only 4종 밖의 엄격 진입)|(2)|
|L14|repair/refuse 끝|native-debt oracle 전부 통과 뒤 `transition("old", RECORDING, 0)`으로 엄격 쓰기를 실행하고 stamp 0과 committed RECORDING/1을 단언. 그 전 fence는 repair=읽기 전 stamp, refuse=0|(2)|
|P10/13/14|`assert_public_reconciled`|읽기 뒤 `== 0` → `== stamp`. JSON `stamp_after` = stamp, `query_only: true`|(1)|
|P10|`reconciliation_negative_subtraces`|(query, budget)·(query, stamp)·(strict, budget)·(strict, stamp) 4개로 분리. query·stamp: 단일 새 stamp 뒤 새 stable R cut으로 성공(FINALIZED/4, R cut 2, stamp는 새 값 유지). strict: `_reconcile_entry_target("old", retry_contention=True)`(바깥 쓰기·제어 `_sql_section`이 부르는 바로 그 엄격 진입)에서 원 oracle 그대로(budget 거부·stamp 불변, stamp 즉시 거부·R 1회·옛 snapshot이 새 fence를 지우지 못함)|(3)(4)|
|P10|case 10 본류|엄격 finalize 전 fence > 0, 뒤 stamp 0 단언 추가|(2)|
|P10|`_r12_entry_wait_case`|mode마다 strict/query 2변형. strict는 원 R12 기대 전부 유지(원 폴더명 `r12-<mode>`), 성공 3모드는 재조정 뒤 공개 chunks가 [CHUNK]임을 추가 확인. query는 `r12-query-<mode>`: 결과 [CHUNK], stamp 유지, S 경합에서는 wait 0(query-only는 S 불필요), root 경합은 wait 1, root-after-R은 R 2회, budget·uncertain은 원 거부·원 오류 그대로. capture-default는 strict만|(1)(4)|
|P13|ram_error_case|읽기 뒤 같은 instance의 엄격 finalize → FINALIZED, stamp 0, pending 0 추가|(2)|
|D08|`_public_fence_subtraces`|`stamp_before_entry` 기록. create_session만 stamp 0, chunks·get_session·list_sessions는 `== stamp_before_entry > 0`|(1)(2)|
|D08|`_global_fence_subtraces` lists|sessions_page가 query-only가 되어 엄격 재조정을 시도하지 않음: `query_page_repair_attempts == [0]` 추가, 전체 시도 하한 3 → 2(pending_deletions·unfinished_inventory). query-only page의 R SQL은 loan으로 읽으므로 `_ConnectionLoan.execute` 관측 hook 추가(R lane·request None·root 밖 단언)|(1)|
|D08|`_load_publish_hand`|P 파일 고정값을 새 P 파일로 재결속: 45639/1a12f783… → 48690/7ab6a6c4…(P 변경의 기계적 결과)|(1)–(4)|

입력·ID·분모(신규 89 = 기능 86 + 감사 3)는 그대로다. 엄격 제어·쓰기 기대를 약화하지 않았고 capture와 GS02 계약도 바꾸지 않았다.

## 실행 결과

|실행|조건|수집|PASS|FAIL|ERROR|wall(s)|
|---|---|---:|---:|---:|---:|---:|
|five-lf-r1|LF, 5노드|—|—|—|수집 1(P 고정값)|2.4|
|five-lf-r2|LF, 5노드|5|4|1(D08 lists 시도 수)|0|12.0|
|d08-lf-r3|LF|1|0|1(lists R SQL 관측)|0|7.4|
|d08-lf-r4|LF|1|1|0|0|13.3|
|new89-lf-r1|LF|89|89|0|0|126.3|
|new89-crlf-r1|CRLF(.py)|89|89|0|0|126.4|
|gs02-r14-1/2/3|CRLF, pB GS02 raw 7f23da58…, `-W error::ResourceWarning`|8×3|24|0|0|78.3/71.9/83.8|

중간 실패 3건은 원 결과(`runs/`)를 그대로 두고 정정 뒤 새 label로 실행했다.

정확 23 QA(`qa_crlf_tree_v2`, spec `spec-exact23-r14.json` ad68db9b…, tree 958beea0611da76dd598c4412188acc10470afca, QA commit 00519720…, 공유 저장소 쓰기 0):

- 정적 3종(ruff check, ruff format, mypy 101 files): PASS
- 전체 suite(coverage 포함): **31311 PASS / 17 FAIL**, 4805.9 s
- coverage 묶음: domain, capture, jobs, security, content, all은 PASS. **storage branch 89.10%(1741/1954) FAIL**, line 95.20%
- offline wheel: PASS(recoryn-0.2.0.dev2)
- 증거 hash: qa.json b71365a6…, junit.xml 82fc3d13…, coverage.json 9137e293…

## 남은 문제와 분류

1. **storage branch coverage −18.** R11 최종(fix-r11/q2)은 1674/1856 = 90.19%였다. R12/R13에서 storage branch가 98개 늘었는데 그중 67개만 덮여 18개가 부족하다. 누락이 가장 많은 함수는 `_query_only_read` 13, `_register_chunk` 12, `_reconcile_sql_target` 9, `get_session`·`chunks` 각 4, `_query_only_cut` 3이다. 새 query-only 분기(오류·경합·page 경로)에 손 oracle 시험을 더하는 FIX-R15가 필요하다. 새 ID나 분모 변경이 따르므로 root 판정 대상이다.
2. **UI 17 FAIL(미분류, U2 귀속 미확정).** `tests/ui/test_device_policy_ui.py::test_a_saved_choice_reaches_only_new_snapshots[G16-S-156..160, 169..180]`에서 모두 `block_pending`·`fail` → `JobStore._session_transaction` → `Library.job_authority`가 HISTORY_UNAVAILABLE → `StateConflict: DELETION_HISTORY_UNAVAILABLE`이었다.
   - 모듈 범위 fixture를 함께 쓰는 연속 구간이다(161–168은 prepare/queued라 authority를 보지 않음). 실패 케이스는 각 0.04–0.16 s였고, 구간 전체가 약 2.5 s다. 이는 `_STAMP_SETTLE_NS = 2.5 s`(deletion-journal 폴더 mtime 변화 뒤 authority 무효화와 재감사 정착 시간)와 맞는다.
   - 같은 clone에서 재현되지 않았다: 해당 함수만 180 PASS, 모듈 전체 263 PASS, 모듈 전체 + coverage 263 PASS. build 안의 이전 전체 실행 기록에도 이 실패는 없다.
   - `_journal_stamp`·`_observe_history_stamp`는 BASE와 같다. 반면 `job_authority`는 U2에서 `_sql_reservation`·`_sql_section` 안으로 옮겨졌다. 그래서 U2 귀속을 배제하지 않는다.
   - 진행 중: tests/ui 전체 + coverage 재실행. 결론이 나기 전에는 flaky로 낮추지 않는다.

## 미검증·동결

REVIEW_READY가 아니다. 비작성자 제품 재확인(R12/R13 query-only 구현 + 이 시험 적응), 문서 4의 갱신(p9 final은 fix-r5 기준), QA-R2, 공개, CI는 별도다. mutation 실행 0. 실음성·모델·유료 호출 0. 원 R13 봉인과 결과는 수정하지 않았다.
