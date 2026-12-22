**CHANGES_REQUESTED — OPEN: S0 0 / S1 0 / S2 1 / S3 3. U2P-R-07·08·09·10과 U2P-PERF-01은 CLOSED(재확인). 새 발견은 U2P-R-11~14다.**

G04-F3-HOLD-U2-PRODUCT-RECHECK-R8의 비작성자 재확인이다. 검토자는 rcy-claude-pb(w5:pB)다. FIX-R16 작성자 rcy-claude-pa(w5:pA)와는 다른 세션이다. 둘 다 Claude이므로 이 검토는 **D06 예외**이고, 인간 전문가나 실장비 검증을 대체하지 않는다. 이번 재확인에는 하위 에이전트를 쓰지 않았다. 자기 결과를 최종 승인하지 않으며, 최종 인수와 공개는 root 소관이다.

## 고정 입력

- **BASE:** `fb6c500`. 대상은 정확 23이고, spec은 `fix-r16/spec-exact23-r16-b.json`(`99b37185…`)이다.
  - 23개 출처 bytes는 모두 spec의 LF hash와 일치했다.
  - BASE blob 470개는 `git ls-tree -r fb6c500`의 blob id와 누락·추가·불일치 없이 같았다(`prepare.py`가 실행마다 대조).
- **작성자 보고:** `fix-r16/report.md`(`a886ca0a…`), `case-space.md`(`00f11870…`).
  - diff: `library.py.diff`(`c20d24b9…`), `test_library_db_lanes.py.diff`(`e4efd184…`), `test_management_commit_isolation.py.diff`(`011c2a41…`)
  - 변이: `mutants/results-m1-summary.json`(`56837e32…`)
  - 하위 보고: `prop-timeout/report.md`(`6ec3e458…`)
- **판정 입력:** root 판정 `decision-r16-recheck-r7.json`(`75a575c6…`), 직전 `recheck-r7.md`(`92c082d4…`).
- 전체 hash는 `recheck-r8-evidence/inputs.json`과 `final-inputs.json`에 있다.

R15→R16에서 바뀐 runtime은 `src/recoryn/storage/library.py` 하나다(LF `f4eb9a66…`). 다른 runtime 6개는 R15와 bytes가 같다. 아래 줄 번호는 이 후보 `library.py`와 `_library_db.py`의 LF 기준이다.

## 판정 요약

|ID|심각도|상태|요지|
|---|---|---|---|
|U2P-R-07|S2|**CLOSED**|capture scope 안의 조회가 R11처럼 단회 capture 재조정을 한다. r7 capture probe 3/3이 LF·CRLF 모두 PASS(R15에서는 0/3). 독립 M05 변이도 R16-M05-B가 잡았다|
|U2P-R-08|S3|**CLOSED**|두 번째 proof가 None이면 같은 1 s 예산 안에서 일반 조회를 정확히 1회 다시 한다. r7 race probe 2/2 PASS. 재fence와 예산 소진 경계 probe 4/4 PASS|
|U2P-R-09|S3|**CLOSED**|원래 지적한 2상태(user_version2, 손상 status)를 포함해 단일 7상태 × 4조회가 fence 유무와 관계없이 같다(r7 D 7/7, r8 E 28/28). 결합 상태 잔여는 U2P-R-11로 분리했다|
|U2P-R-10|S3|**CLOSED**|작성자 변이 묶음 23/23 KILLED. M05는 독립 변이로도 KILLED다. T10-M05/M05a의 실패 형태(helper AttributeError)도 KILLED로 인정한다(아래 §5)|
|U2P-PERF-01|S2|**CLOSED**(root 판정 범위 P1·P2)|목록 비용이 page 수에 묶였다. N=8,000 생성자 직후 `list_sessions` 0.693 s 성공(R15는 11.2 s 뒤 거부). DATABASE_REPLACED 탐지 약화 없음(아래 §2)|
|**U2P-R-11**|S3|OPEN|결합 상태(journal `.tmp-` 이름 + `user_version=2`)에서 page·list의 공개 literal이 fence 유무에 따라 다르다. R15도 같아서 회귀는 아니고 R09의 잔여다|
|**U2P-R-12**|**S2**|OPEN(root CI로 확정)|원격 CI의 `G05-TRACE-depth-4` 속성 시험 시간 초과는 U2 전체의 읽기당 R 연결 비용 때문이다. R16의 P1·P2는 이 node에 영향이 0이다. 공개 gate를 막는 문제다|
|**U2P-R-13**|S3|OPEN|I10 수정은 '관측이 hold 안'이라는 전제를 강제 순서로 만들었다. 그러나 hold가 관측을 기다리며 늘어난 만큼 Δ에 들어간다. 그래서 관측이 늦으면 같은 시간 의존이 `PERFORMANCE_DELTA_EXCEEDS_1_5`로 나타난다. 여유는 늘었지만 시간 의존이 Δ 판정으로 옮겨 갔다|
|**U2P-R-14**|S3|OPEN|R16-OBS-D08: 기대값 `INTERRUPTED/2`가 sealer의 `_mark_interrupted`와 선행 fence 사이의 순서에 달려 있다. 계측 20회에서는 재현되지 않았고 원인은 확정하지 못했다|

U2P-R-01~06은 이전 재확인의 CLOSED 상태를 유지한다. 이번 범위에서 다시 열 근거를 찾지 못했다.

## 1. 조항별 종결 근거

### U2P-R-07 · CLOSED

- **코드.** `_sql_section`의 진입 재조정 생략 조건이 `(not query_only or capture_scope is not None or sql_capture is not None)`로 바뀌었다(`library.py:5934–5956`). capture scope나 sql_capture가 있으면 query-only 조회도 진입 재조정을 하고, `retry_contention=capture_scope is None and sql_capture is None`(5955)이므로 capture 문맥에서는 R11처럼 단회다.
- **실행.** r7 capture probe(`test_review_r7_capture.py`)를 바이트 그대로 R16에서 실행했다. 3/3 PASS(LF·CRLF). 기대값은 R11 library 결과다(scope 안 get_session RECORDING/1, chunks `[]`, `recover_session(capture_control)` 성공). R15에서는 같은 probe가 0/3이었다.
- **변이(독립).** `retry_contention=True`(capture에서도 경합 재시도, r7 M05와 같은 의미)로 바꾼 사본에서 L21이 FAIL했다(KILLED). 같은 선택의 대조 사본(L01, L21)은 2/2 PASS다. 잡은 곳은 `_r16_m05_recover_session`(`test_library_db_lanes.py:5900`)이다.

### U2P-R-08 · CLOSED

- **코드.** get_session(`library.py:2287–2311`)과 chunks(2913–2933)는 진입 때 1 s 예산을 잡는다. 두 번째 proof가 None이면 `_query_only_retry`(2159–2170)가 참일 때만 일반 조회를 1회 다시 한다. 조건은 문자열 id, proof 적격, fence 없음, 예산 남음이다. 재시도의 결과가 그대로 답이다(2306, 2930). 반복 루프는 없다. `_sql_fenced` 조회는 `_TargetFences`의 RAM lock 안에서 한다(6329–6331).
- **실행.**
  - r7 race probe(일반 조회 직전 fence 발행 → 거부 → 같은 stamp 정리 → 두 번째 proof): 2/2 PASS. get_session RECORDING/1, chunks `[]`. R15에서는 0/2였다.
  - r8 F probe(`test_review_r8.py`, 4/4 PASS, LF·CRLF):
    - **재fence:** 재시도 직전에 새 fence(stamp 2)를 발행하면 `SESSION_OPERATION_IN_PROGRESS`로 거부된다. 일반 조회는 정확히 2회다. 새 fence(2)는 남는다.
    - **예산 소진:** 첫 거부 시점에 `_entry_clock`을 +5 s 옮기면 재시도하지 않는다(일반 조회 1회). 원 거부를 그대로 던지고 fence는 0이다.

### U2P-R-09 · CLOSED(결합 상태 잔여는 U2P-R-11)

- **코드.**
  - 비page proof의 `ValidationError`와 `_LaneError`→`ValidationError` 매핑은 `_query_only_unavailable`(2146–2157)로 간다. 이 함수는 같은 관측 cut이면 `_invalidate_same_history_observation`을 하고 `DELETION_HISTORY_UNAVAILABLE`을 던진다. 일반 경로 `_live`(1559–1577)와 같은 일이다.
  - `ValueError("Library is closed")`, `StateConflict`, `KeyError`는 이 경로를 타지 않는다. `ValidationError`와 `StateConflict`는 모두 `ValueError`의 하위 클래스이지만, except 절이 `ValidationError`만 잡는다(2124–2137).
  - page proof는 page 행만 검증하고(2006–2018), after-cut 안에서 일반 page의 필터 순서를 따른다: 권한 → 예약 → 행 검증(2066–2081).
- **실행.**
  - r7 D probe 7상태 × 4조회: 7/7 PASS(LF·CRLF). r7에서 불일치였던 user_version2와 corrupt_row가 모두 일치한다.
  - r8 E probe는 (상태, 조회)마다 새 Library 쌍을 만들어, 앞 조회의 부작용이 뒤 조회를 결정하지 못하게 했다. 단일 7상태 × 4조회 28/28 일치, stamp도 유지됐다.
  - 작성자의 R15 손 oracle #8·#10은 plain Library와의 차등으로 바뀌었다(작성자 diff 확인).

### U2P-R-10 · CLOSED

- 작성자 변이 묶음(root 승인 HEAVY 1건)의 요약 파일을 직접 대조했다. KILLED 23, SURVIVED 0, INVALID 0이고 CONTROL 5/5가 PASS(=SURVIVED)다. 각 변이의 실패 frame은 지정 R16-T*, R16-M05-* 단언 줄과 맞는다.
- M05는 위 독립 변이로 다시 확인했다.
- 경로 8(1934–1935 도달)과 경로 10(완전 복원)은 작성자 변이 T10-M-P8, T10-M-P10S/P10P의 KILLED로 확인했다. 나는 따로 재현하지 않았다.

### U2P-PERF-01 · CLOSED(P1·P2)

- **코드.**
  - P1: 일반 `sessions_page`는 `_db_intents`(1164–1190)로 page당 `IN` 1문장을 쓴다(2471–2485). 검증은 page 순서대로 하고, 첫 잘못된 행에서 거부한다. 행별 `_db_intent`(1152–1162)와 같은 검사다.
  - P2: 감사 4문장은 `fetchall()` 1회씩이다(559–604).
- **실행(독립 측정, 같은 스크립트, R16 src만 담은 사본).** `perf/list-r16.json`, `perf/listfail-r16-8000.json`에 있다.

  |측정|BASE(r7)|R15(r7)|R16(r8)|
  |---|---|---|---|
  |`list_sessions` N=1,000|0.217 s|2.93 s, identity 4,096, connect 1,024|**0.086 s**, identity 128, connect 32|
  |`list_sessions` N=8,000|—|—|0.711 s, identity 1,008, connect 252|
  |N=8,000 생성자 직후 첫 `list_sessions`|1.72 s 성공|11.2 s 뒤 `DELETION_HISTORY_UNAVAILABLE`|**0.693 s 성공**(8,000건), 감사 0.065 s, 재목록 0.664 s|

  - identity·connect가 page 수(1,000 → 8 page, 8,000 → 63 page)에 비례한다. page당 16/4로, 작성자 N01과 같다.
  - r7 측정은 부하 상태였으므로 절대값보다 비율과 호출 수를 본다.

## 2. DATABASE_REPLACED 탐지: 약화 없음

- **코드.** identity 확인은 loan의 모든 `execute`/`fetchone`/`fetchall`/행 `__next__` 앞에서 돈다(`_library_db.py:536–538, 580–590`).
  - P2 뒤 감사는 문장마다 실행 전과 fetch 전에 확인한다. 마지막 fetch 뒤에는 `connection.rollback()`(`library.py:605` → `_library_db.py:616–617`)이 다시 확인한다.
  - 행 순회 시절에 있던 'StopIteration 직전 확인'은 rollback 확인으로 대체된다. 따라서 결과를 받아들이기 전 마지막 확인은 그대로 있다.
  - page proof는 loan 뒤에 명시적 `before.owner.identity.check()`(2049)가 있다.
  - P1의 `_db_intents`는 `_SQLAccess.execute`(1090–1098)로 새 R 대출에서 실행 전에 확인한다. BASE의 행별 `_db_intent`와 같은 형태다.
- **실행(r8 G probe, LF·CRLF 5/5 PASS).**
  - 방법: 깨끗한 1회 호출의 identity 확인 수 n을 센다. 그다음 k=1..n마다 새 Library에서 k번째와 그 뒤 확인이 `_LaneError("DATABASE_REPLACED")`를 내게 한다(실제 교체처럼 지속).

    |호출|n|결과(모든 k)|
    |---|---:|---|
    |fence 없는 `list_sessions`|16|16/16 `ValidationError(DELETION_HISTORY_UNAVAILABLE)`|
    |fence 있는 `list_sessions`(page proof)|15|15/15 같은 거부|
    |fence 있는 get_session|13|13/13 같은 거부|
    |fence 있는 chunks|15|15/15 같은 거부|
    |`verify_deletion_history(fresh=True)`|22|22/22 실패: k=1–3과 17–22는 `ValidationError` 예외, k=4–16은 `{"status":"UNAVAILABLE"}`|

  - 어느 k에서도 값이나 READY가 나오지 않았다. 모든 확인이 실제로 결과를 막는다(load-bearing).
  - 감사의 실패 형태(예외 또는 dict)는 탐지 지점에 따라 갈린다. 이것은 `verify_deletion_history`의 기존 예외 처리(442–457) 형태이고, R16이 바꾸지 않았다. 둘 다 fail-closed이므로 관찰로만 적는다.

## 3. U2P-R-13 · S3 OPEN — I10 수정의 시간 의존이 Δ 판정으로 옮겨 감

**수정의 내용.** R16 I10은 주입 M1 hold를 '요청 1.0 s 이상, 그리고 시험이 PCM 관측을 마칠 때까지'로 바꿨다(`test_management_commit_isolation.py:1237–1241`). 관측 시점에는 두 등록이 grant되지 않았음을 구조적으로 단언한다(1338–1342). 이것으로 '관측이 hold 안'이라는 전제는 강제 순서가 됐다.

**남은 의존.**
- Δ는 `leading_M[0][2] - entry["enqueue"]`, 곧 등록이 M1 뒤에서 기다린 시간이다(1385–1391). 판정 `assert independent_delta_ok`(Δ ≤ 1.5)는 그대로다(1447).
- hold가 관측을 기다리며 늘어난 만큼 Δ도 늘어난다. 관측이 늦어지면 제품이 같아도 `PERFORMANCE_DELTA_EXCEEDS_1_5`로 실패한다. 결국 시험 자신의 지연이 제품 성능 실패로 보고된다.

**실행(진단 plugin `probes/i10_delay.py`).** plugin은 시험 모듈의 `until(..., "actual PCM while capture registration is pending")` 첫 호출 앞에 지연을 넣는다. 제품과 후보 시험은 그대로다.

|사본|관측 지연|결과|hold|Δ(w0, w1)|
|---|---:|---|---:|---|
|R16|0|PASS|1.001 s|0.388, 0.368|
|R16|0.6 s|PASS|1.274 s|0.634, 0.616|
|R16|2.0 s|**FAIL** `PERFORMANCE_DELTA_EXCEEDS_1_5`(1447)|2.648 s|2.018, 2.014|
|R15 시험 + R16 제품|0.6 s|FAIL `assert "inject_end" not in injection`(1330)|—|—|
|R15 시험 + R16 제품|2.0 s|같은 FAIL(1330)|—|—|

**판단.**
- 여유는 R15의 약 0.6 s 미만에서 R16의 약 1.1 s(=1.5 − 0.39)로 늘었다.
- 시간 상한을 직접 올린 수정은 아니지만, 시간 의존을 없앤 구조적 수정도 아니다. coverage나 CI 부하로 관측이 약 1.1 s 이상 늦으면 다시 실패하고, 그때 원인이 제품 성능으로 잘못 표시된다.
- 원본 손실 위험과는 무관한 시험 신뢰도 문제이므로 S3다.

**제안(제안만).**
- Δ 판정에서 시험이 연장한 hold(`hold_seconds − requested_hold`)를 제품 몫과 분리한다. 예: 연장분을 뺀 Δ로 1.5를 판정하고, 연장분은 증거로 기록한다.
- 또는 PCM 관측을 등록 enqueue 전에 끝나도록 순서를 다시 짠다.
- 어느 쪽이든 판정을 약하게 만들지 않는지 root 확인이 필요하다.

## 4. U2P-R-14 · S3 OPEN — R16-OBS-D08

**작성자 실패 실행 대조**(`runs/b-new89-r1-crlf`와 통과 `runs/c-new89-r1-crlf`의 `D08-public-fence-subtraces.json`):
- 실패 실행은 subtrace의 첫 health fence가 stamp 1→2였다. 곧 subtrace 전에 이미 fence(stamp 1)가 있었다.
- 그 상태에서 get_session은 committed RECORDING/1을 돌려줬다. 통과 실행은 0→1이고 INTERRUPTED/2였다.

**D08 계측 반복**(`probes/test_review_r8_d08.py`, CRLF, 20회). 작성자 시험 함수를 그대로 부르고, `_TargetFences.add("capture")`의 stack과 `_mark_interrupted` 결과만 기록했다.
- 20/20 PASS다. 모든 회차에서 선행 fence는 0이었다. fence 발행 140건(회차당 7)은 모두 시험의 health fence(`publish`)에서 나왔다.
- `_mark_interrupted`는 18회에서 sealer가 2번 불렀다. 2회에서는 writer와 sealer가 겹쳐 3번 불렸다. 그중 1번은 `cannot transition INTERRUPTED to INTERRUPTED at version 1`로 거부되고 삼켜졌다(무해한 경합).
- 실패 실행의 선행 fence는 제품 경로에서 나왔다(시험 fence보다 먼저). 그러나 어느 경로인지는 재현되지 않아 확정하지 못했다.

**판단.**
- 작성자 분석의 기제는 코드와 맞는다. 선행 fence가 있으면 sealer의 `_mark_interrupted`(`recording.py:294–299`, 호출 827)가 proof로 RECORDING/1을 읽는다. 이어 엄격 `transition`이 drained ACK 부족으로 거부되고, 예외는 삼켜진다(828–829).
- 시험의 기대 `INTERRUPTED/2`는 이 순서를 강제하지 않는다. 따라서 gate 시험이 간헐 실패할 수 있다(작성자 실행 11회 중 1회).
- 제품 쪽으로는 저장 실패 뒤 INTERRUPTED 표시가 늦어질 수 있다는 뜻이다. 원본은 보존되고 녹음은 다시 시작되지 않는다. 그래서 손실 위험은 찾지 못했다.

**제안.** 선행 fence 출처를 확정하는 계측(위 harness)을 원격 CI나 부하 상태에서 돌린다. 그 뒤 시험이 순서를 강제할지, 제품이 표시를 재시도할지를 root가 정한다.

## 5. T10-M05/M05a 실패 형태

- 변이(capture scope에서 `retry_contention=True`)에서는 `recover_session(capture_control)`이 거부되지 않고 dict를 반환한다.
- `_r16t_outcome`은 반환값을 try 밖에서 `_r16t_shown`으로 그린다(`test_library_db_lanes.py:5344–5360`). dict에는 `session_id`가 없으므로 AttributeError(5352)가 난다. 내 독립 M05 사본에서도 같은 형태였다.
- 기준 코드에서 이 호출은 항상 거부로 끝나고, 바로 뒤에서 `("RAISE","StateConflict",BUSY)`를 단언한다(5903). 그래서 AttributeError는 제품이 성공을 반환할 때만 난다. 거짓 kill이 될 수 없으므로 **KILLED로 인정한다.**
- 남는 것은 진단성이다. `_r16t_shown`이 dict를 그리면 같은 회귀가 단언 diff로 보인다. 다만 이 때문에 L21과 변이를 다시 돌릴 필요는 없다(비차단, 발견 ID 없음).

## 6. U2P-R-12 · S2 OPEN — CI 속성 시험 시간 초과(root CI로 확정)

**pA `prop-timeout/` 원시 근거 대조.**
- `logs/connect-*.json`의 21 trace 계측에서 trace당 `sqlite3.connect`는 BASE 3.14(66/21), R15·R16 84.3(1,770/21)이다. 문장 수는 BASE 218, R15·R16 644다.
- `logs/count-r1{5,6}.json`(151 trace)의 SQL 문장 수는 R15와 R16이 같다(90,144).
- 로컬 node 시간(coverage 없음, worker 4)은 R15 410.0/342.9 s, R16 342.9/369.9 s, BASE 107.2 s다.
- CI(3.13.17, 자식까지 branch coverage)에서는 worker 0이 `process.wait(600)`을 넘었다.
- 따라서 원인은 U2의 읽기마다 R 연결을 새로 여는 구조(연결 설정 PRAGMA 5개 포함)다. R16의 P1·P2는 이 node에서 할 일이 없다. 작성자 결론에 동의한다.

**판단.**
- 정확성 결함은 아니다. 하지만 U2가 들여온 비용 때문에 기존 gate 시험이 CI 한도를 넘는다. CI가 빨갛게 되므로 공개를 막는다. 그래서 S2다.
- root 판정이 P5(R 연결 재사용)와 P3/P4를 별도 단위로 미뤘는데, 이 node는 그 영역이다.

**root 결정이 필요한 것.**
- 공개 전에 P5를 안전 검토와 함께 앞당길지 정해야 한다.
- 시험 예산(600 s, worker 수)을 바꾸는 쪽을 택한다면, 그것은 시간 상한을 올리는 일이므로 별도 근거가 필요하다.
- root의 원격 CI(정확 tree `2e38575`)가 이 node를 통과하면, 여유 부족 관찰(S3)로 낮출 것을 제안한다. 그 경우에도 BASE 대비 3.2~3.8배 느린 점은 남는다.
- 나는 이 node를 다시 실행하지 않았다.

## 7. U2P-R-11 · S3 OPEN — 결합 상태의 page literal(R09 잔여)

**현상.** r8 E probe의 결합 상태 `tmp_uv2`(journal에 `.tmp-` 이름 + `PRAGMA user_version=2`)에서 page와 list가 다르다. fence 없는 쪽은 `ValidationError("Unsupported library schema")`, fence 있는 쪽은 `ValidationError("DELETION_HISTORY_UNAVAILABLE")`이다. LF·CRLF에서 같다. 같은 상태의 get_session과 chunks, 그리고 다른 결합 상태 4개(`tmp_corrupt`, `corrupt_uv2`, `touch`, `touch_corrupt`)는 일치한다.

**원인(코드).**
- 일반 page는 `_check_version()`을 맨 먼저 한다(2444). 그다음 `_require_history()`(2445)다.
- page proof는 journal 이름의 `.tmp-` 검사와 존재 확인(1956–1966)을 loan의 version 검사(1972–1975)보다 먼저 한다. 이 검사의 `ValidationError("Incomplete deletion intent")`는 같은 블록의 `except (OSError, ValueError)`에서 `DELETION_HISTORY_UNAVAILABLE`로 바뀐다.
- R16은 `_require_history`만 version 뒤로 미뤘다(1941–1946, 1976–1977). journal 이름 검사는 그대로 앞에 있다.

**회귀 여부.** R15 library로 바꾼 사본에서도 같은 2건이 불일치했다(`r15lib-tmp-uv2`, 2/4). 그래서 회귀가 아니다. R16 경우의 수 문서의 R09 분할은 단일 7상태뿐이었다(`case-space.md:89–94`).

**영향.** 두 결과 모두 fail-closed이고 stamp가 유지된다. schema 버전 손상과 미완 journal이 동시에 있어야 생기므로 드물다. root 판정 R09의 '같은 committed 상태에서 같은 literal' 조항에 남은 틈이다.

**제안.** page proof에서 journal 이름·존재 확인의 오류도 `history_error`처럼 version 검사 뒤로 미룬다. 또는 R09 분할에 결합 상태를 넣는다.

## 8. 실행 결과

**실행 방식.**
- 모든 실행이 새 사본, 선택 1회, 자동 retry 0이다.
- 부모는 product를 import하지 않고, physical interpreter를 직접 자식으로 띄웠다(PPID 단일 hop).
- cwd, rootdir, inipath, recoryn import 출처는 모두 각 사본이다. 실행 전후 선언 파일 raw는 같았다.
- `-I -B`, offscreen, `ResourceWarning` error, 소켓 audit 차단, no:cacheprovider를 썼다.
- TEMP와 basetemp는 `C:\Users\gangd\AppData\Local\Temp\recoryn-pb-r8\` 아래에 두었다. CRLF 사본은 `.py`만 바꿨다.
- runner는 r7 실행기에 두 가지만 더했다: 메모리 gate(RAM 8 GB 이상, 커밋 여유 3 GB 이상일 때 시작, 각 실행의 `memory-gate.json`)와 진단 plugin용 flag·env.

|실행|수집|PASS|FAIL|부모 wall(s)|비고|
|---|---:|---:|---:|---:|---|
|probes18 LF / CRLF|18 / 18|18 / 18|0 / 0|9.10 / 8.66|r7 D 7, C 1, r7b 5(S, Q1×3, Q2), capture 3, race 2|
|r8probes LF / CRLF|57 / 57|55 / 55|2 / 2|27.7 / 29.9|E 48(실패 2건 = U2P-R-11), F 4, G 5|
|r15lib-tmp-uv2|4|2|2|5.28|R15 library 대조. 같은 2건 불일치|
|gs02-eight-1/2/3(CRLF)|8 / 8 / 8|8 / 8 / 8|0|109.5 / 104.2 / 95.8|원 harness(`7f23da58…`). 24행 모두 `error=None`, `_fail` 0, `writer_error=None`(`retained/gs02/`)|
|m05-control / m05-mutant|2 / 2|2 / 1|0 / 1|28.7 / 30.7|L01 대조 PASS. 변이 L21 FAIL(KILLED)|
|i10 지연 5종|1씩|2|3|6.9~12.5|§3 표|
|d08-repeat-crlf|20|20|0|269.9|§4|
|new89 CRLF|89|89|0|167.1|phase 267 PASS. D08도 PASS(이번 표본에서 미재현)|
|perf(스크립트, pytest 아님)|—|—|—|—|§1 PERF 표|

**무효 처리.** 무효 실행은 없다.

## 미실행·한계

- 전체 suite, coverage, wheel, 속성 시험 depth-4는 실행하지 않았다(root 원격 CI 소관, 결과 대기).
- 신규 89 LF, 정적 3종, 작성자 변이 묶음의 재실행도 하지 않았다. 작성자 실행 산출을 대조했다.
- D08 실패 원인은 확정하지 못했다(20회 미재현).
- U2P-R-13 제안의 판정 동치성은 검토하지 않았다.
- 실 3.11, 원격 CI, 실장비, 음성, 모델, vault는 다루지 않았다.

**쓰기 범위.** 이 문서, `recheck-r8-evidence/`, C: TEMP뿐이다.
- 끝난 실행의 사본 tree와 pytest-temp는 지웠다. spec, 로그, results.xml, phases.jsonl, audit.json, 관측 JSON(`retained/`)은 남겼다.
- 각 사본은 `prepare.py`로 BASE와 overlay hash에서 다시 만들 수 있다.
- Git, 공유 src·tests·docs, FIX-R16 산출물, 배정표, 자동 메모리에는 쓰지 않았다.
