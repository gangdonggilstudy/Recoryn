# R13HAND01 — 새 query-only 계약과 기존 P read 단언

root R13은 비capture read의 fence 삭제를 금지하고 시험 기대 적응도 금지한다. 원 P10/P13/P14가 호출하는 `assert_public_reconciled`는 `library.get_session('old')` 뒤 `_sql_fenced.version('old') == 0`을 요구한다. 이 기대는 앞선 FIX3-ADAPT의 read-triggered strict 재조정 계약에서 나온 것이다. query-only read가 stamp를 유지하면 이 단언과 동시에 만족할 수 없다.

원문은 `fix-r12/candidate/tests/integration/test_commit_publish_races.py`의 `assert_public_reconciled`와 그 호출점이며 수정하지 않는다. 원 P10 budget/stamp 부정 프로그램도 기존 strict 재조정의 cut이라는 점을 구분한다.

최소 후속 제안: GS02·입력·ID·분모·기존 committed tuple을 그대로 두고, P10/P13/P14의 **읽기 stamp만 유지로 적응**할지 명시 판정한다. 뒤 실제 제어/쓰기 재조정에서만 원 stamp0 단언을 유지할 수 있다. 새로운 test program/oracle를 임의로 채택하지 않는다. 비capture query-only proof와 제어·쓰기 guard의 구현·독립 대조는 계속 진행한다.

## 같은 기존 단언의 추가 정적 목록

- unit `_native_debt_subtrace`의 repair/refuse: 실제 R로 old committed 상태를 읽은 직후 `version('old') == 0`과 JSON `logical_fence_after_R=0`을 요구한다. native 부채 분리의 핵심 성공/거부 oracle는 보존하되 읽기 stamp 부분의 새 계약 결속이 필요하다.
- integration D08 `_public_fence_subtraces`: chunks/get/list 읽기를 포함한 모든 entry의 `stamp_after_entry == 0`을 요구하고, 다음 실제 health fence를 같은 session에서 준비한다. 읽기의 stamp 유지에 맞춘 관측·후속 준비 결속을 root가 명시해야 한다. create_session 같은 쓰기 entry의 엄격 재조정과 stamp0은 그대로다.
- P10 `reconciliation_negative_subtraces`의 단일 동시 stamp 변경: 즉시 거부·R1회 기대이며, 새 query-only 재관측과 cut 횟수가 다를 수 있다. 원 budget 초과 부정 조건과 실제 미확정 거부는 보존한다.
- R12 P10 `_r12_entry_wait_case`는 public chunks가 S를 요구하고 성공 뒤 stamp0이 된다고 가정한다. 새 query-only read는 제어 S 없이도 committed R 값으로 진행할 수 있으므로, 원 strict-entry 경합 대조를 명시적인 엄격 재조정 경로에 둘지 또는 query-only 손 프로그램으로 나눌지 판정이 필요하다.

직접 `_reconcile_entry_target`, write_manifest, finalize, capture control/session operation 뒤의 stamp0 단언은 엄격 제어·쓰기 경로이므로 변경 대상이 아니다. 원 GS02 기대·입력·ID는 모두 그대로다. 이 목록은 source 정적 대조이며 실제 새 정상89 실패 수로 미리 세지 않는다.

## 현재 정확 후보의 실제 결과

LF/CRLF 신규89는 모두 84 PASS/5 FAIL/error·skip0이다. 동일한 첫 실패는 L14 `test_library_db_lanes.py:1013`(read 뒤 stamp1 대 기대0), P10 `test_commit_publish_races.py:575`(단일 동시 stamp 뒤 새 stable cut 성공 대 즉시 거부 기대), P13/P14 같은 파일:458(read 뒤 stamp1 대 기대0), D08 `test_management_commit_isolation.py:388`(읽기/쓰기 전부 stamp0 기대)이다.

P10은 첫 budget 초과 분기의 모든 단언을 통과한 뒤 stamp 분기로 넘어가서 실패했다. 이를 P10 노드 전체 PASS로 세지 않는다. 현재 후보는 한 번 stamp가 바뀌면 새 cut에서 R을 다시 읽고, 같은 전후 stamp가 확인되면 성공한다. 지속 변경/1초 소진은 새 L21 대조에서 원 거부·stamp 유지다. root가 단일 변경 뒤에도 반드시 거부를 원한 것인지, fresh stable cut의 성공을 허용하고 옛 즉시 거부 기대를 분리할 것인지 명시해야 한다.

D08은 후속 준비 자체의 실패가 아니라 마지막 all-stamp0 단언에서 실패했다. 읽기/제어 kind별 stamp 의미를 나누는 관측 정정이 최소안이다. L14의 committed 값은 CREATED/v0으로 올바르게 반환됐고 native 부채는 query로 해결하지 않았다. 그러나 원 read-stamp0 단언 뒤의 새 쓰기 부채 oracle들은 이 실행에서 미도달이다.

현재 source의 정적3은 PASS, L21 신규 query-only6 named subtrace PASS, 원 active-fence 반례의 동일 프로그램 PASS, 원 pB GS02 raw8의 현재 source3사본은24 PASS이다. 원 P/D08/L14 기대는 한 글자도 바꾸지 않았다. 기존 제어·쓰기 stamp0은 유지해야 하며, 위 읽기·재관측 의미에 한정한 시험 결속 승인을 요청한다. 전체/coverage7/wheel은 NOT_RUN이며 원 실패를 소급 지우지 않는다.
