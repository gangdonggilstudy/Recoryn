**PENDING — G04-F3-HOLD-U2-FIX-R15 / 작성자 게이트 중 정적·coverage 7종·wheel PASS, 전체 suite 5 FAIL은 BASE 잠복 fixture 결함으로 분류(U2 정확성 회귀 아님). 의존 단위 TEST-G16S-AUDIT-01의 2파일(시험·사례 문서)을 더한 정확 25 재QA(`qa-exact25-r1`, 2026-12-22 시작)로 닫는다**

작성 rcy-claude04(root, D05로 직접 작성) / 비작성자 검토 미정(D06 2026-12-22: 작성자가 아닌 Claude 세션 w5:pB가 맡을 예정, D06 예외로 기록) / 자기 최종 승인 0. 출발점은 FIX-R14 후보(`fix-r14/candidate`, report `fix-r14/report.md`)다. BASE cf1e561, 정확 23(runtime 7 + 시험 12 + 문서 4).

## 변경 범위

제품 src 변경 0. R14 대비 바뀐 파일은 시험 1개뿐이다(나머지 18 후보와 문서 4는 bytes 그대로).

|파일|LF bytes|LF SHA256|R14 대비|
|---|---:|---|---|
|`tests/unit/test_library_db_lanes.py`|201195|`d844954836f8448875bdfb3f4c71ee74fd2acaf5ff8c57d2a8b176f995f4a2ac`|+260/−0|

diff는 `delta-test_library_db_lanes.py.diff`(2d1a0d1c…)에 있다. 편집 스크립트는 정확히 1회 치환을 assert한다: `apply_r15_cov.py`(aaa2f7f0…), `apply_r15_cov2.py`(7cd483fc…), `apply_r15_cov3.py`(697aafc5…).

## 바꾼 내용과 사유

FIX-R14 QA에서 storage branch coverage가 89.10%(1741/1954)로 18개 부족했다. R12/R13의 query-only 분기(오류, 경합, page 경로)를 손 oracle로 덮는 부분 경로를 기존 L21 노드 안에 더했다. `_r13_query_only_case` 반복 뒤에 `_r15_query_only_branches(tmp_path, monkeypatch)`를 부른다. 새 ID는 없고 분모(신규 89 = 기능 86 + 감사 3)도 바뀌지 않는다.

oracle은 두 Library를 비교한다. 하나는 fence가 없는 "plain"(차등 oracle)이고, 다른 하나는 명시적 `fences.add`로 fence를 건 "library"다. 둘 다 "old"와 "other"를 손으로 CREATED/0으로 만들고 chunk는 두지 않는다.

|#|부분 경로|손 oracle|
|---|---|---|
|1|잘못된 id 123으로 get_session, chunks 호출|plain과 같은 결과|
|2|`sessions_page(expected_catalog_version=catalog+1)`|STALE_SESSION_VERSION|
|3|fence가 걸린 미존재 "ghost"|get_session, chunks 모두 KeyError|
|4|2번째 cut에서 clock을 1001로 옮김|busy, cut 정확히 2회|
|5|첫 cut에서 fence를 지움|원 읽기 결과로 수렴(손 결과)|
|6|`_get_session_query`, `_chunks_query`를 4가지 방식으로 교란: query 뒤 fence 추가, conflict 뒤 fence 추가, conflict(같은 객체 재발생), 그 밖의 오류|방식마다 정해 둔 결과 또는 원 예외|
|7|`_require_history`가 fence를 한 번 더함|page 증명 [("old","CREATED",0),("other","CREATED",0)], 같은 catalog_version, next None|
|7b|`_missing_deletion_history=True`|ValidationError DELETION_HISTORY_UNAVAILABLE|
|7c|2번째 cut에서 instance가 바뀜|DELETION_HISTORY_UNAVAILABLE|
|7d|2번째 cut에서 fence 추가와 clock 1001이 `real_cut`보다 먼저 일어남|busy, stamp가 이전보다 큼|
|7e|tick clock(1000→1001)과 `_reconcile_entry_target` 시도 관측|`pending_deletions() == []`, 엄격 시도 0, stamp 불변|
|8|native `user_version=2`|"Unsupported library schema", 끝나면 1로 복원|
|9|storage_catalog_meta 행 삭제|page가 unavailable로 실패, 끝나면 행 복원|
|10|deleted_sessions('old',1,'R15')|session은 unavailable, page는 "Unsupported deletion status", 끝나면 행 삭제|

끝에서는 stamp가 유지되고, 상태가 손 결과와 같고, fence를 풀었는지 확인한다. 증거 JSON은 `L21-R15-query-only-branches.json`이다. 엄격 제어와 쓰기의 기대는 약화하지 않았고, R13HAND01 조항(986ef0c0…)을 그대로 따른다.

## 실행 결과

|실행|조건|수집|PASS|FAIL|wall(s)|
|---|---|---:|---:|---:|---:|
|l21-lf-r1/r2/r3|LF, L21 단독|1|1|0|16.5/16.6/16.3|
|new89-lf-r1|LF|89|89|0|147.7|
|new89-crlf-r1|CRLF(.py)|89|89|0|147.8|

L21 단독 coverage로 늘어난 storage branch는 r1 17개, r2 19개, r3 21개였다(필요 18개).

정확 23 QA는 `qa_crlf_tree_v2`로 돌렸다.

- spec `spec-exact23-r15.json`(c154fca8…), tree 00665b74a1730fb762564b7a5bfff8226628ca0a, QA commit 5eaf637e52985e97a0a8d831c0d7db0f474c74c9, 공유 저장소 쓰기 0
- 정적 3종(ruff check, ruff format 243 files, mypy 101 files): PASS
- 전체 suite(coverage 포함): **31323 PASS / 5 FAIL**, 4471.6 s. 실패 위치는 `tests/ui/test_device_policy_ui.py::test_a_saved_choice_reaches_only_new_snapshots[G16-S-176..180]`
- coverage 7종 모두 PASS. storage는 line 95.71%, **branch 90.12%(1761/1954)**. all은 line 93.95%, branch 87.61%
- offline wheel: PASS(recoryn-0.2.0.dev2)
- 증거 hash: qa.json ab83a7c6…, junit.xml 1be3a2e0…, coverage.json cfaeb4be…

## UI 실패 분류(R14의 17 FAIL과 R15의 5 FAIL은 같은 원인)

결론: 시험 fixture에 BASE부터 있던 잠복 결함이다. U2 정확성 회귀가 아니다. U2가 이 경로를 약 2.5배 느리게 만들어 드러났다.

1. **기제.** 모듈 범위 fixture `senv`는 `window.timer.stop()`으로 앱 타이머를 멈춘다. 이 타이머의 tick은 창의 `HistoryAuditCoordinator`에 5초 주기(REQUEST_INTERVAL_NS) 삭제 이력 감사를 요청하는 일도 한다. 그래서 fixture 안에서는 Library 초기화 때 만든 영수증(LIFETIME_NS 30 s) 하나만 남는다. 30초가 지나면 `job_authority`가 HISTORY_UNAVAILABLE을 돌려주고, claim, block_pending, 명시 계속(resume)이 거부된다(fail은 acknowledgement 경로라 진행한다. TEST-G16S-AUDIT-01 검토 AUD-R1-01에 따른 정정). prepare와 queued case는 authority를 보지 않아서 통과한다.
2. **시점 일치.** junit의 S 구간 누적 시간에서 첫 실패는 R14가 29.93 s(S-156), R15가 29.92 s(S-176)였다.
3. **수명 단축 기제 시험.** 시험 전용 plugin `build/test-g16s-audit-01/short_lifetime.py`는 영수증 기본 수명만 줄인다. 5초 요청 주기와 다른 명시적 수명 인자는 그대로 둔다. 감사 호출 지점은 `trace_audits.py`로 기록했다.

   |수명|tree|시험|결과|job_authority|감사 호출|
   |---|---|---|---|---|---|
   |6 s|BASE|원 시험|**26 FAIL**|VALID 124, HISTORY_UNAVAILABLE 26|초기화 fresh 1회뿐|
   |6 s|BASE|수정|180 PASS|VALID 164|초기화 1 + 창 coordinator 1|
   |6 s|U2(정확 23)|수정|180 PASS|VALID 164|초기화 1 + 창 coordinator 4|
   |8 s|BASE|원 시험|180 PASS(구간이 8 s보다 짧음)|VALID 164|초기화 1회뿐|
   |8 s|U2|원 시험|**78 FAIL**|VALID 46, HISTORY_UNAVAILABLE 78|초기화 1회뿐|

   BASE에도 같은 결함이 있다. 실패 여부는 실행 시간에만 달려 있다. 갱신 경로의 차이는 없다(두 tree 모두 감사는 초기화 때 1회뿐이다).
4. **U2 감속(비작성자 검토의 관찰 항목 U2P-PERF-01).** 과거 전체 실행 junit에서 S 구간 누적 시간은 다음과 같았다.
   - U2 이전 exact8 QA 11회: 7.0~11.9 s
   - U2 R1~R11(exact19, fix-r6~r11): 20.6~22.7 s
   - R14/R15: 32.4/30.2 s. 같은 실행에서 무관한 모듈도 느려졌으므로 기계 부하가 섞여 있다. 비교 기준인 U 구간 대비 S 비율은 R11 5.0, R14 5.5, R15 5.6이다.
   - 모듈 단독 cProfile(S 180 case, 수정 시험): BASE는 11.8 s, U2는 34.9 s였다.
   - U2 쪽 최대 항목은 U2에서 새로 생긴 `_library_db._DatabaseIdentity.read`(DATABASE_REPLACED 확인)다. 30,424회 호출에 누적 16.3 s이고, 호출마다 `check_path`, `resolve(strict=True)`(`nt._getfinalpathname` 60,928회, 5.2 s), `stat`을 한다.
   - 그 밖에 sqlite execute가 64k회 0.84 s에서 87k회 5.6 s로, `sqlite3.connect`가 4,576회로 늘었다.
   - 정확성 문제는 아니다. 다만 lane 진입마다 DB 동일성을 다시 확인하는 비용을 제품 수준에서 받아들일지는 비작성자 검토와 PM이 판단할 항목이다.
5. **조치.** 시험 파일 하나만 고치는 독립 단위 TEST-G16S-AUDIT-01(`build/test-g16s-audit-01/`)을 따로 만들었다.
   - S case가 시작할 때마다 창이 쓰는 `_request_history()`를 그대로 불러 coordinator의 5초 주기 판단을 따른다. 감사가 시작됐으면 응답이 전달될 때까지 기다린 뒤 `deletion_history_status() == READY`를 단언한다. 정책과 Job 동작은 건드리지 않는다.
   - 이 단위는 BASE 위에서 검증하고 먼저 공개할 수 있다. U2(R15)는 이 파일을 포함한 tree로 전체 suite를 다시 돌려 작성자 게이트를 닫는다.

## 미검증·동결

REVIEW_READY가 아니다. 다음이 아직 남아 있다.

- TEST-G16S-AUDIT-01의 전체 QA
- 정확 25 재QA(U2 23 + TEST-G16S-AUDIT-01 2)
- 비작성자 제품 재확인(R12/R13 query-only 구현 + R14/R15 시험 적응 + U2P-PERF-01)
- 문서 4의 갱신(p9 final은 fix-r5 기준), QA-R2, 공개, CI

mutation 실행은 0이다. 실음성, 모델, 유료 호출도 0이다. R14와 그 이전 봉인과 결과는 수정하지 않았다.
