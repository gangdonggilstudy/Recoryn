**CHANGES_REQUESTED — OPEN: S0 0 / S1 0 / S2 2 / S3 3. U2P-R-06은 CLOSED(재확인).**

G04-F3-HOLD-U2-PRODUCT-RECHECK-R7 비작성자 재확인이다. 검토자 rcy-claude-pb(w5:pB)는 **같은 pane, 다른 세션**이다. 이전 pB(Codex)의 산출물을 작성한 세션이 아니며 R12~R15 작성자(root rcy-claude04)와도 다른 세션이다. 작성자와 검토자가 모두 Claude이므로 이 검토는 **D06 예외**이고, 인간 전문가나 실장비 검증을 대체하지 않는다. D07에 따라 하위 에이전트 2개(perf, test-adapt)를 이 세션의 일부로 썼다. 그 결론은 내가 산출물로 확인한 것만 넣었고, 확인하지 못한 것은 추정으로 표시했다. 자기 결과를 최종 승인하지 않으며 최종 인수·공개는 root 소관이다.

## 고정 입력

BASE `cf1e561`이다. 대상은 정확 23개이고, spec은 `fix-r15/spec-exact23-r15.json`(`c154fca8…`)이다. 23개 출처 bytes는 모두 spec의 LF hash와 일치했다. `base.tar`의 469개 member는 `git ls-tree -r cf1e561`의 blob과 누락·추가·불일치 없이 같았다. 판정 R12-ACK01 `460dd1b7…`, R13HAND01 `986ef0c0…`, 작성자 보고 R12 `0c25954c…`·R13 `e2594b7b…`·R14 `f5351779…`·R15 `63b7af5f…`, 직전 `recheck-r6.md` `381ee677…`도 고정했다. 전체 hash는 `recheck-r7-evidence/inputs.json`에 있다.

R11→R15 사이 제품 변경은 직접 diff로 확인했다. 바뀐 파일은 `src/recoryn/storage/library.py` 하나뿐이고(`a6e05842…`→`c04e5ce0…`), R13→R15 제품 diff는 0이다. 다른 runtime 6개는 R11과 bytes가 같다. diff는 `recheck-r7-evidence/diffs/`에 있다.

## 판정 요약

|ID|심각도|상태|요지|
|---|---|---|---|
|U2P-R-06|S2|**CLOSED(재확인)**|원 GS02 harness를 새 CRLF 사본 3개에서 24행 실행해 모두 PASS했다. GS02 tick의 chunks가 fence 상태에서 query-only proof로 committed 값을 읽는다|
|U2P-R-07|**S2**|OPEN|capture scope 안의 최상위 get_session/chunks가 더 이상 capture 문맥으로 재조정하지 않는다. R11 대비 동작이 바뀌었고(성공→거부), ACK01의 "Capture paths unchanged"와 어긋난다|
|U2P-R-08|S3|OPEN|일반 조회가 거부된 직후 fence가 지워지면 두 번째 proof가 None을 돌려주고 원 거부를 다시 던진다. committed 상태이고 fence도 없는데 조회가 실패한다(R11 대비 회귀는 아님)|
|U2P-R-09|S3|OPEN|같은 committed 상태에서 fence 유무에 따라 공개 오류 literal이 2곳 다르다. R15 손 oracle #8·#10은 fence 쪽 literal을 기대값으로 고정했다|
|U2P-R-10|S3|OPEN|시험 충분성 공백이다. M05가 생존했고, R15 부분 경로 일부(1·5·6a·7·8)는 분기를 판별하지 못하며, #10의 복원이 불완전하다|
|U2P-PERF-01|**S2**|OPEN|정확성 결함은 아니지만 U2가 들여온 사용자 관측 성능 회귀다. 세션 수에 비례하는 GUI 목록 경로와 5 s 감사가 10~70배 느려지고, 8,000 세션에서는 영수증(30 s) 만료로 `list_sessions`가 실패해 UI에 빈 목록이 뜬다. 후속 단위가 필요하다. 지원 규모에 따라 S1로 올릴 수 있다|

U2P-R-01~05는 이전 재확인의 CLOSED 상태를 유지한다. 이번 범위에서 다시 열 근거를 찾지 못했다.

## (1) R12/R13 제품 변경 검토

**구조.** R12는 `_reconcile_entry_target`에 경합 재시도를 넣었다. 재시도 대상은 root 또는 S의 try 획득 실패로 표시된 attempt뿐이고, 1 s 안에서 최대 1000회, 1 ms 간격으로 root 밖에서 한다. R13은 `_query_only_read`/`_query_only_cut`을 추가했다. get_session·chunks·sessions_page(list_sessions 포함)에 붙어서, fence가 있으면 별도 readonly R snapshot(`readonly_snapshot`)으로 committed 값을 읽는다. 이 경로는 fence를 지우거나 ACK를 만들지 않는다. 같은 세 조회의 일반 경로는 `_sql_section(query_only=True)`로 진입 재조정을 건너뛴다.

|조항|코드 근거|독립 확인|
|---|---|---|
|ACK01 값은 R committed snapshot에서만|`_query_only_read`가 반환하는 session row·descriptors·page rows는 모두 `readonly_snapshot()` loan transaction에서 읽은 값이다. 결과 타입 `_QueryOnlyResult`의 사용처는 세 공개 조회뿐이다(grep)|C probe(sanity): 외부 연결에 미commit PAUSED/v2를 열어 둔 채 fence 상태로 읽으면 RECORDING/1, stamp 유지|
|ACK01 owner/run/instance/epoch·삭제·stamp 전후 동일, 아니면 1 s 재시도 뒤 원 거부|`_QueryOnlyCut`(owner, instance, epoch, history_version, stamps, controllers=(registration, controller, run))을 R 읽기 전후로 비교한다. owner나 instance가 바뀌면 HISTORY_UNAVAILABLE로 즉시 거부하므로 조항보다 엄격하다. 그 밖의 변화는 재시도하고, 기한이 지나면 `SESSION_OPERATION_IN_PROGRESS`|Q1: 1회 stamp 변경 뒤 R cut 2번째에 성공하고 stamp는 새 값(2)을 유지(session/chunks/page). Q2: 매 cut마다 변경하면 1.002 s·116 cut 뒤 원 거부, committed RECORDING/1 불변|
|ACK01 ACK 위조·쓰기 fence 우회 없음|`_query_only_cut`은 ACK를 읽기만 하고 False도 그대로 둔다. proof가 write/control에 공급되는 경로가 없다. `_query_only_eligible`은 root, loan, bound, capture scope, sql_capture, owner local 안에서는 proof를 막는다|S probe와 M01/M03 kill(아래)|
|ACK01 capture 경로 불변|`_sql_section`은 capture scope나 sql_capture가 있으면 `retry_contention=False`로 원 단회 재조정을 유지한다. **다만 query_only 세 조회는 capture scope 안에서도 재조정을 건너뛴다** → U2P-R-07|capture-r15/capture-r11lib 차등|
|HAND01 (1) 읽기 뒤 stamp 유지|성공 경로에 `_sql_fenced` 변경이 없다|D probe 7상태×4조회 모두 stamp 전후 동일|
|HAND01 (2) stamp 0은 엄격 재조정 뒤에만|`_reconcile_sql_target` 끝의 `discard_when(session_id, fence_stamp)`만 fence를 지운다|S: 공개 `transition` 재시도 뒤 stamp 0, PAUSED/2 committed|
|HAND01 (3) 옛 snapshot은 새 fence를 지우지 못함|첫 root cut에서 `fence_stamp`를 읽고, R 읽기 뒤 두 번째 root cut에서 같은 stamp일 때만 지운다. `_TargetFences.add`는 전역 serial을 증가시키므로 새 fence의 stamp는 항상 더 크다|S: 엄격 R 읽기 직후 새 fence(2)를 발행하면 공개 `transition`은 `SESSION_OPERATION_IN_PROGRESS`로 거부되고 fence 2 유지, committed RECORDING/1 불변. M03(현재 stamp로 삭제)은 작성자 P10과 S가 모두 잡음|

S probe는 공개 쓰기 메서드를 거쳐 이 불변식을 관측한다. 작성자 P10은 사적 `_reconcile_entry_target(…, retry_contention=True)`를 직접 부르므로(TA-05), S가 공개 경로 결속을 보완한다.

**R12 재시도의 안전성.** 재시도는 경합 표시가 있는 `SESSION_OPERATION_IN_PROGRESS`에만 한다. 매 attempt마다 ACK, 권한, 삭제, stamp를 처음부터 다시 검사하므로 재시도가 엄격 판정을 완화하지 않는다. 비용은 지연뿐이다(최대 1 s). capture scope와 sql_capture에서는 재시도하지 않는다. 다만 이 분기를 지키는 시험 kill 근거가 없다(M05, U2P-R-10).

**삭제 판정 동치.** proof의 `.tmp-` 이름 검사, journal entry 존재, DB 삭제 행, reserved/known 검사는 BASE `_live`→`_writer_intent`와 같은 사실을 본다. D probe에서 db_row_only, journal_tmp, public_deleted, missing 상태의 결과가 fence 유무와 관계없이 같았다. 단 `_live`가 실패할 때 하는 `_invalidate_same_history_observation`을 proof는 하지 않는다. 이후 엄격 경로가 같은 오류를 만나 무효화하므로 안전성 영향은 찾지 못했다(관찰만 기록).

**controller 즉시 거부 조건.** `_query_only_cut`은 등록 controller가 `_live_owners`와 맞지 않거나 상태 tuple이 잘못되면 즉시 거부한다. `register_capture_controller`는 `_live_owners`를 먼저 넣고, 두 표 모두 살아 있는 객체를 지우지 않는다. `capture_control_state()[0]`은 항상 str이다(`recording.py:100, 331`). 따라서 이 조건이 정상 녹음 중에 우연히 성립할 경로는 찾지 못했다.

### U2P-R-07 · S2 OPEN — capture scope 안의 최상위 조회가 재조정을 잃음

R11의 get_session/chunks는 일반 `_sql_section` 진입에서 `_reconcile_entry_target`을 불렀다. capture scope가 있으면 그 문맥(실제 drained ACK)으로 fence를 정리한 뒤 읽었다. R15에서는 두 조건이 겹친다. `_query_only_eligible()`은 capture scope에서 False이므로(`library.py:1833`) proof를 쓰지 않는다. `_sql_section(query_only=True)`는 capture scope와 무관하게 진입 재조정을 건너뛴다(`library.py:5812–5832`). 결과적으로 이 위치의 조회는 proof도 재조정도 없이 `_live`에서 fence를 만나 거부된다.

같은 probe bytes(`probes/test_review_r7_capture.py`)를 R15 사본과 R11 library 사본(library.py만 R11 `a6e05842…`로 교체)에서 실행했다. 설정: 등록된 drained controller, capture scope 진입 뒤 새 fence 발행.

|조회|R15|R11 library|
|---|---|---|
|capture scope 안 get_session|`StateConflict('SESSION_OPERATION_IN_PROGRESS')`, stamp 1 유지|RECORDING/1, stamp 0|
|capture scope 안 chunks|같은 거부|`[]`, stamp 0|
|`recover_session(capture_control=ctx)`, 엄격 section 직후 새 fence|`StateConflict('SESSION_OPERATION_IN_PROGRESS')`|성공(previous RECORDING → INTERRUPTED)|

실제 호출 위치는 `_recover_session`의 엄격 section 뒤 `get_session`(4315)과 `chunks`(4334)다. `RecordingService` stop 경로는 `recover_session(capture_control=…)`의 예외를 잡아 `DEFERRED`로 처리한다. 그래서 원본 손실은 없고, fail-closed 거부와 복구 지연으로 나타난다. 전제 조건(scope 재조정 뒤 새 fence 발행)이 좁아서 자연 발생 재현은 관측하지 못했다. 그래도 R11 대비 결정적인 동작 변경이고 root 판정 조건에 어긋나므로 S2로 둔다.

수정 제안(제품은 고치지 않음): `_sql_section`이 진입 재조정을 건너뛰는 조건을 "query_only이고 capture scope와 sql_capture가 모두 없을 때"로 좁힌다. 그러면 capture scope 안에서는 R11과 같은 원 단회 capture 재조정이 유지된다. 또는 root가 이 거부를 계약 변경으로 받아들이고 문서와 시험에 명시한다.

### U2P-R-08 · S3 OPEN — 두 번째 proof의 fence 소멸 창

get_session/chunks의 순서는 proof(None) → 일반 조회 → `StateConflict` → proof다. 두 번째 proof 시점에 fence가 이미 지워져 있으면 None이 되고, 원 거부를 그대로 다시 던진다(`library.py:2196–2199, 2807–2809`). 결정적 순서 probe(`probes/test_review_r7_race.py`)로 재현했다: 일반 조회 직전에 fence 발행 → `_live` 거부 → 같은 stamp를 `discard_when`으로 정리 → 두 번째 proof. 결정 시점의 세션은 committed RECORDING/1이고 fence가 없는데 get_session과 chunks 모두 `SESSION_OPERATION_IN_PROGRESS`였다. 같은 Library에서 바로 다시 조회하면 성공한다. R11에도 같은 순서의 거부가 있으므로 회귀는 아니다. 다만 GS02 healthy lookup 계약의 남은 틈이다. 제안: 두 번째 proof가 None이면 같은 1 s 예산 안에서 일반 조회를 한 번 더 한다.

### U2P-R-09 · S3 OPEN — fence 유무에 따른 공개 오류 literal 차이

D 차등 probe(`probes/test_review_r7.py`, LF·CRLF 동일)는 같은 committed 상태의 두 Library에서 fence 없음과 명시 fence 있음을 비교했다. 7상태 중 5상태는 4조회 모두 같았다. 두 상태가 다르다.

|상태|조회|fence 없음|fence 있음|
|---|---|---|---|
|`PRAGMA user_version=2`|get_session, chunks|ValidationError `DELETION_HISTORY_UNAVAILABLE`|ValidationError `Unsupported library schema`|
|deleted_sessions 손상 status|sessions_page, list_sessions|ValidationError `DELETION_HISTORY_UNAVAILABLE`|ValidationError `Unsupported deletion status`|

두 경우 모두 fail-closed이고 stamp는 유지된다. 그러나 R13 보고의 "손상 행의 기존 공개 오류 literal 유지" 주장과 맞지 않는다. R15 손 oracle #8과 #10은 fence 쪽 literal을 기대값으로 고정했다. #8의 literal은 proof 내부 schema 검사(1934–1935, 기본 설정에서 도달 불가)가 아니라 R lane 열기의 `DATABASE_VERSION_INVALID`→`_raise_sql_failure` 매핑에서 나온다(TA-02. 작성자 coverage 3회 모두 1935 MISS를 직접 확인). 제안: proof의 공개 오류를 일반 경로 literal로 정규화한다. #8·#10의 기대 변경은 root 판정 뒤에만 한다.

## (2) U2P-R-06 종결 확인

원 GS02 harness는 canonical `c2cb6ee1…`를 CRLF로 바꾼 것이고, 실제 bytes는 `7f23da58…`로 r6 execution-pins와 같다. 이것을 정확 23 CRLF 새 사본 3개에서 사본마다 8행씩 1회 실행했다(자동 retry 0).

|사본|수집|PASS|FAIL|부모 wall(s)|
|---|---:|---:|---:|---:|
|gs02-eight-1|8|8|0|123.709|
|gs02-eight-2|8|8|0|97.144|
|gs02-eight-3|8|8|0|104.123|

24행 관찰 JSON 모두 `error=None`, `_fail` 0, `writer_error=None`, `storage_failed=False`였다(`retained-observations/`). r6 실패의 원인 지점은 활성 녹음 중 fence 상태에서 chunks 진입 재조정이 drained ACK를 요구한 것이었다(R12 진단). 지금은 그 지점이 query-only proof로 committed 값을 읽는다. 따라서 **U2P-R-06을 CLOSED(재확인)로 본다**. 다만 24행 통과가 경쟁 부재를 증명하지는 않는다. 남은 좁은 창은 U2P-R-08로 따로 추적한다. wall이 r6(62~68 s)보다 긴 것은 root 정확25 QA와 시간이 겹쳤기 때문으로 보이며, 시간 측정 자료로 쓰지 않는다.

## (3) R14/R15 시험 적응

test-adapt 하위 에이전트의 정적 검토 보고를 `recheck-r7-evidence/test-adapt/report.md`에 저장했다. 내가 직접 확인한 것은 다음과 같다.
- delta 4개의 본문이 실제 후보 파일 간 `diff -u` 본문과 같다.
- TA-02의 coverage 근거와 R lane 버전 검증 코드.
- TA-03의 삭제 트리거(366–370).
- TA-01 경로 1의 비판별성(코드 읽기).

결론:
- **엄격 oracle 약화 없음.** L14는 stamp 0 확인을 실제로 fence를 지우는 엄격 진입 뒤로 옮겼다. P10/13/14의 읽기 뒤 기대는 0에서 '유지'로 바뀌었다. P10은 strict/query 4분할이고, strict 분기에서 '옛 snapshot이 새 fence를 지우지 못한다'를 유지한다. D08은 `query_page_repair_attempts == [0]`과 하한 3→2(R11 증거상 page 1 + pending 1 + inventory 1의 재분배)이고, execute hook은 관측만 한다. ID·분모(89 = 기능 86 + 감사 3)와 capture·GS02 기대도 그대로다.
- **R15 손 oracle은 구현을 복제하지 않는다.** 기대값을 제품 함수나 상수로 계산하지 않는다. 다만 시험 충분성에 공백이 있다 → U2P-R-10.

### U2P-R-10 · S3 OPEN — 시험 충분성 공백

1. **M05 생존.** `_sql_section`이 capture scope에서 `retry_contention=False`로 두는 분기를 `True`로 바꿔도, 선택한 작성자 6노드와 내 probe가 모두 통과했다. 작성자 capture-default subtrace는 `_reconcile_entry_target("old")`를 직접 불러 이 분기를 지나지 않는다(`test_commit_publish_races.py:1149–1151`). 더 넓은 모듈은 실행하지 않았다.
2. **R15 부분 경로 비판별(TA-01).** 경로 1은 정수 id가 fence 집합에 없으므로, 목표 분기를 지워도 결과가 같다(코드로 확인). 경로 5·6a·7은 같은 성격이라는 하위 에이전트의 정적 추정이며, 내가 변이로 확인하지는 않았다. storage branch 여유가 2 branch(1761/1954, 필요 1759)뿐이라 coverage 수치만으로 충분성을 승인할 수 없다.
3. **경로 8 미도달(TA-02).** 의도한 1934–1935 분기에 닿지 않는다.
4. **경로 10 복원 불완전(TA-03).** INSERT 트리거가 visible·pending 행을 바꾸는데 DELETE가 되돌리지 않는다. "restored after" 주석이 사실과 다르다. 마지막 경로라 현재 결과에는 영향이 없다.
5. **문서 줄 수(TA-04).** R14 보고의 줄 수(P +77, D +32)가 실측(+80, +33)과 다르다.

## (4) U2P-PERF-01

perf 하위 에이전트의 보고를 `recheck-r7-evidence/perf/report.md`에 저장했다. 스크립트, 원시 JSON, profile은 같은 폴더에 있다. 측정은 root QA와 다른 세션이 동시에 돌던 부하 상태(CPU 약 50%)에서 순차 1프로세스로 했으므로 절대값보다 비율을 본다.

**U2P-PERF-01 · S2 OPEN — 결함이다(정확성이 아니라 성능 회귀). 받아들이기 어렵고 후속 단위가 필요하다.**

**원인.** 내가 원문으로 확인했다.
- `_DatabaseIdentity.check`(check_path + `resolve(strict=True)` + stat)는 BASE에 없다.
- 이 확인은 "lane 진입마다"가 아니라 `_ConnectionLoan._check`를 통해 **문장·fetch·커서 행(`__next__`)마다** 돈다(`_library_db.py:547–549, 586`).
- loan 없는 읽기 구간의 `_SQLAccess.execute`는 **문장마다 새 R 연결**을 빌린다(`_library_db.py:1090–1097`).
- 따라서 행마다 `_db_intent`를 부르는 `sessions_page`와 행 순회하는 삭제 이력 감사의 비용이 세션 수 N에 선형으로 커진다.
- 작성자 보고의 "lane 진입마다"와 "약 2.5배"는 실제보다 작게 기술됐고, N 확장성은 빠져 있다.

**측정.** 산출 JSON으로 직접 대조한 값이다.

|연산|N|BASE|U2|
|---|---:|---:|---:|
|`list_sessions`|1,000|0.217 s|2.93 s(identity 4,096, connect 1,024)|
|`verify_deletion_history`(감사)|20,000|0.12 s|8.9~9.2 s(identity 20,022)|
|생성자 직후 `list_sessions`|8,000|1.72 s 성공|11.2 s 뒤 `DELETION_HISTORY_UNAVAILABLE`(`_require_history`), 재감사 3.5 s 뒤 재시도 24.4 s|

- S 모듈(수정 시험 180 case)은 BASE 대비 약 3.2배이고, `_DatabaseIdentity.read` 30,509회, connect 4,579회였다. 이 호출 수는 작성자 주장(30,424/4,576)과 맞는다.
- UI는 `refresh_sessions`에서 GUI 스레드로 `list_sessions()`를 부르고, 예외가 나면 `sessions = []`와 안내 문구를 표시한다(`ui/main.py:600–616, 700–705`).

**판단.**
- **결함인가.** 원본·게시·동의에는 영향이 없다(fail-closed). 하지만 1,000 세션에서 이미 목록 갱신 1회당 수 초의 GUI 정지가 생기고, 큰 N에서는 목록 기능이 거부된다. 그래서 S2(우회 가능한 기능·품질 문제)로 둔다.
- **S1 상향 조건.** 하위 에이전트는 지원 세션 규모가 약 8,000 이상이면 S1(핵심 기능 실패)로 올릴 것을 제안했다. 이 임계는 부하 상태의 1회 재현과 추정에 기대므로, 지원 규모를 정하는 PM과 root의 판단에 맡긴다.
- **녹음 저장 경로.** `register_chunk`가 약 2.8배 느렸지만(n이 작음) 쓰기 스레드 점유가 작아 녹음 손실 위험의 근거는 찾지 못했다.
- **처리.** U2를 공개하기 전에 최소 수정을 넣을지, 후속 단위로 넘길지는 root와 PM이 결정해야 한다.

**수정 제안(제안만).** 탐지 약화가 없는 순서로 다음을 권한다. 모두 기존 DATABASE_REPLACED 시험을 통과해야 하며, 시간 측정 대신 계수 단언 회귀 시험을 권한다.
- **P2.** 감사 행 순회를 `fetchall()` 1회로 바꾼다. identity 확인이 22+N에서 상수가 된다.
- **P1.** `sessions_page`의 행별 `_db_intent`를 페이지당 1문장(JOIN/IN)으로 바꾼다. R 연결이 O(N)에서 O(N/128)로 준다.
- **P3·P4.** resolve 생략, 대출 단위 확인은 탐지 시점이나 링크 처리에 영향이 있다. 그래서 독립 안전 검토를 붙인다.
- **P5.** R 연결 재사용은 root 비보유 불변식과 충돌할 수 있어 별도 설계 단위로 한다.
- 시간창 캐시는 권하지 않는다.

**미확인.** 실제 Qt 앱에서 N=8,000 반복 실패, 느린 저장장치나 백신, 실장비는 재현하지 않았다. 원 UI 5 FAIL 재현도 하지 않았다(작성자 자료만 읽음).

## (5) 실행 결과

각 사본 선택 1회, 자동 retry 0이다. 부모 product import 0이고, physical interpreter를 직접 자식으로 띄웠다(PPID 단일 hop). cwd/rootdir/inipath/recoryn import 출처는 모두 각 사본이고, 실행 전후 선언 파일 raw는 같았다. `-I -B`, offscreen, `ResourceWarning` error, 소켓 audit 차단, no:cacheprovider를 썼다. TEMP와 basetemp는 `C:\Users\gangd\AppData\Local\Temp\recoryn-pb-r7\` 아래에 두었다. CRLF 사본은 `.py`만 바꿨다(library.py 6307줄 모두 CRLF).

|실행|수집|PASS|FAIL|부모 wall(s)|비고|
|---|---:|---:|---:|---:|---|
|신규89 LF|89|89|0|189.265|phase 267 PASS|
|신규89 CRLF|89|89|0|184.680|phase 267 PASS|
|원 GS02 ×3|24|24|0|위 표||
|probes r1 LF/CRLF|13/13|6/6|7/7|8.377/8.740|D 2건은 U2P-R-09. **5건은 harness 오류로 무효**(아래)|
|probes2(r7b) LF/CRLF|5/5|5/5|0/0|8.381/7.640|S·Q1×3·Q2|
|capture-r15 / capture-r11lib|3/3|0/3|3/0|5.441/5.584|U2P-R-07|
|race-r15|2|0|2|5.066|U2P-R-08|
|정적 3종(정확 23 LF 사본, 새 cache)|—|—|—|1.05/0.26/14.54|ruff check PASS, format 243 files PASS, mypy 101 files PASS|

**무효 처리.** r1 S/Q probe 5건(LF·CRLF 각각)은 내 harness 오류다. callable 인스턴스를 클래스 속성으로 넣어서 `identity`가 바인딩되지 않았고, 제품 코드 전에 TypeError가 났다. 제품 결과로 세지 않았고 원 로그는 보존했다. 오류를 고친 r7b(같은 oracle)를 새 label로 실행했다.

**변이**(최대 5, 사본 하나에 span 하나, 정역 patch 확인, control L01이 모두 PASS). import·수집 실패나 timeout은 없었다. 1차 사본의 r1 S/Q 행은 무효이므로 같은 변이를 r7b probe로 다시 실행했다(M0xb).

|변이|결과|잡은 단언|
|---|---|---|
|M01 query-only 성공 시 fence 삭제(비page)|KILLED|작성자 L14:1017, L21:4237, P10:617, P13/P14:470, D08:394. 내 D[normal/missing], C, S:108, Q1[session/chunks]:139|
|M02 query-only가 stamp 변화를 무시|KILLED|작성자 L21:4305, P10:621(R cut 1). 내 Q1×3:138, Q2:158(거부 대신 값)|
|M03 엄격 discard가 현재 stamp 사용|KILLED|작성자 P10 DID NOT RAISE. 내 S:104(공개 transition이 새 fence를 지우고 PAUSED/2 성공)|
|M04 비page 삭제 거부 제거|KILLED|작성자 L21 DID NOT RAISE. 내 D[db_row_only](fence 쪽이 값을 반환)|
|M05 capture scope에서도 경합 재시도|SURVIVED(선택 범위)|없음 → U2P-R-10|

분류 근거는 `mutation-classification.json`, 각 사본의 `patch.json`, `mutant-manifest.json`에 있다. 정상본에서 실패하는 D[corrupt_row]와 D[user_version2]는 kill 집계에서 뺐다.

## 미실행·한계

- 전체 suite, 전체 coverage, wheel은 실행하지 않았다(root 정확25 QA 완료 알림 전). M05의 넓은 모듈 실행도 하지 않았다.
- 실 3.11, 원격 CI, 실장비·음성·모델·vault는 하지 않았다.
- U2P-R-07의 자연 발생 재현과, 경쟁 부재의 증명(GS02 24행은 표본이다)은 하지 못했다.
- TA-01의 경로 5·6a·7은 정적 추정 그대로다.
- 작성자의 전체 suite 수치(R15 31323 PASS/5 FAIL)와 coverage 7종은 읽기 자료이며 내 결과로 옮기지 않았다. 문서 4는 hash 고정만 했고 의미를 재승인하지 않는다.

공유 Git, 후보, 원 보고서, 배정표, 자동 메모리에 쓴 것은 0이다. 네트워크·실음성·모델 사용도 0이다. 쓰기는 이 보고서와 `recheck-r7-evidence/`, C: TEMP뿐이다. 실행 근거는 `result-audit.json`·`result-audit-base.json`과 각 사본의 spec·launch·child-origin·audit·phases·XML·log에, 입력 결속은 `inputs.json`에, 봉인은 `seal.json`·`final-check.json`에 있다.
