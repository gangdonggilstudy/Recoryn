DIAGNOSIS — A: register_chunk의 단일 5초 deadline이 COMMIT이 반환된 뒤의 root 재획득까지 포함하고, 그 만료가 `_sql_call`에서 DELETION_HISTORY_UNAVAILABLE로 잘못 분류된다. 그래서 이미 커밋된 청크 등록이 실패로 처리되고 녹음이 중단된다(U2 회귀, main은 root를 무기한 기다린다) / severity S1; B: 러너 지연(작업 시간 약 2배) 때문에 G17 actor가 30초 안에 ready.json을 쓰지 못했다. 실패할 때 공유 checkpoint 디렉터리를 정리하거나 캐시하지 않는 하네스 결함이 077/078로 연쇄됐다(U2 기여는 국소 측정 약 +0.2초로 무관)

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 증거 hash를 대조했다: `probes/probe_a_permit.py` 9234e5b3…, `logs/probeA-r22-V4.json` 7428c64c…, `logs/probeA-main-V4.json` d37961e0…, `logs/probeA2-r22.json` 996e6ba2…. 진단·판정·선택지는 반환 본문 그대로다. root 판정은 `build/g04-f3-hold-u2-scope/decision-r23.json`이다.

# G04-F3-HOLD-U2 CI R21/R22 실패 독립 진단 (root용)

- 진단자: 비작성 독립 진단 세션(작성자 rcy-claude-pa 아님). 저장소 편집, git 쓰기, herdr, 네트워크는 사용하지 않았다.
- 대상 tree: R22 9135500514371eeb4c3fe3d0952631eaff2c33b1, R21 18f9ca0204717d00c0da17ba08d4e95248a672d6, R20 101b1eac2dc728cc610d1351cd2fc5ca081b681d, main 8a11ecf. 세 커밋 모두 로컬에 있다(git cat-file -t = commit).
- R20, R21, R22의 src/는 동일하다(`git diff --quiet <R20|R21> R22 -- src` 통과). 세 tree의 차이는 tests/integration/test_append_durability_crash.py와 tests/unit/test_library_db_lanes.py뿐이다. 따라서 (A)는 R21/R22 시험 변경으로 생긴 것이 아니다. R20부터 있던 잠재 결함이고, R20 CI는 우연히 통과했다.
- 방법: git archive로 R22와 main의 src/tests를 analysis-root 아래 임시 tree로 풀고, product hook만으로 결함을 주입하는 probe를 실행했다. product 소스는 수정하지 않았다. 임시 tree와 작업 디렉터리는 끝난 뒤 삭제했다.
- 환경: 로컬 Python 3.13.1, .venv, coverage 없음. CI는 3.13.17과 3.11.9에 coverage branch와 patch=["subprocess"]를 쓴다. 측정하는 동안 다른 작업자의 mutant 배치로 CPU 부하가 약 87%였다. 메모리는 매 실행 전 확인했다(RAM 10.7–15 GB, commit 7.5–10.3 GB). 시험 process는 한 번에 하나만 돌렸다.
- 로그 sha256: core313-9135500.log = 233002e4daa17689f9c2ed355b8a8f91801f3d0950c0143a3f8c4fdf907cad16, core311-18f9ca0.log = d857ced6d4c81c3576fbeb0c8b205e214134d833c269d8a972f0191c93b7c0a6.

## 1. (A) R22 core 3.13 — GS06-W-020 STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED

### 1.1 관측(CI 로그 727–1024행)
- 노드: test_packet_split.py::test_source_desktop_storage_keeps_whole_packets_and_epoch_boundaries[GS06-W-020], count=2, cut='at', tracks=2, resume=True.
- 예외 사슬: sealer `_seal_loop` → `library.register_chunk(capability)`(recording.py:818) → `_register_chunk` → `attempt()` → `_transaction` → `connection.commit()`(library.py:980) → `_SQLAccess.commit`(_library_db.py:1270) → `Library._sql_call` → `with self._without_root():`(library.py:5822)의 `__exit__` → `_without_root` finally → `_acquire_sql_root(state)`(5805) → `raise self._defer_sql_bound()`(5767) = `_PermitExpired('PERMIT_EXPIRED')` → `_sql_call`의 `except _sql._LaneError`가 `ValidationError('DELETION_HISTORY_UNAVAILABLE')`로 바꿈(5831) → `_fail()` → `desktop.close()→stop()→_drain()` → `RecordingError('STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED')`(recording.py:960).
- 실패 frame의 상태는 `_SQLBound(kind='register', deadline=876.023503, frames=[], failed=True)`였다.
- 이 job의 전체 소요는 43:17로 정상 범위다(31385 pass, 1 fail). 러너 전체가 느렸다기보다 한 등록 호출 안에서 국소적으로 수 초가 정체된 것이다.

### 1.2 permit/deadline 수명과 부여 주체
- 생성(library.py:2740): `deadline = _registration_clock() + owner.original_timeout_ms/1000`. `_registration_clock` = `time.monotonic`이고 `original_timeout_ms`는 연결의 원래 busy_timeout이다(_library_db.py:812 기본 5000, Library 연결은 library.py:306의 timeout=5). 즉 register_chunk 진입 시각 + 5.0초이며, 한 번만 계산한다.
- 전파(2742–2746): 같은 값이 세 곳에 들어간다. ① thread-local `_SQLBound('register', deadline)` ② `bounded_sealed_reads(deadline)`(coordination read bound) ③ `queue.request(..., deadline=deadline)`(coordinator D permit 요청).
- 부여: `_WriteCoordinator.try_acquire`(_library_db.py:303–325) arbiter가 D permit을 준다(capture 우선, capture끼리는 FIFO). `now >= request.deadline`이면 EXPIRED 상태로 바꾸고 `_PermitExpired`를 던진다.
- 갱신: 없다. 설계 문서 g04-management-commit-boundary.md:21이 "retry마다 시간을 새로 주지 않는다"고 명시한다.
- root 재획득(5757–5767): register bound 안에서는 root RLock을 먼저 try로 얻는다. 실패하면 `remaining = deadline - now`만큼 timed acquire를 한다. `remaining <= 0`이거나 timed acquire가 실패하면 `_defer_sql_bound()` → `_PermitExpired`이다. 이 PERMIT_EXPIRED라는 이름은 D permit 만료뿐 아니라 register bound의 모든 deadline 만료에 쓰인다.
- 적용 범위: 신원 확인 read, capture proof, D/H/K/C 획득, 모든 SQL 문, COMMIT, 그리고 각 SQL 문이 끝날 때마다의 root 재획득이 모두 같은 deadline 안에 든다.

### 1.3 CI에서 정확히 왜 만료됐나
1. CI traceback의 `contextlib.py:148 __exit__ → next(self.gen)`은 `typ is None` 분기다(3.13 contextlib에서 확인). `_without_root`의 body인 native COMMIT이 예외 없이 반환됐다는 뜻이다. 따라서 `commit_returned=True`와 `coordinator.committed()`가 이미 실행됐고, CI에서도 청크 행은 이미 커밋돼 있었다.
2. 그다음 `_without_root` finally가 호출자의 root 깊이를 되돌리려고 `_acquire_sql_root`를 불렀다. 5767행에 도달하려면 두 조건이 모두 필요하다. (a) 다른 스레드가 그 순간 root RLock을 잡고 있었다. (b) `remaining <= 0`이었거나, 남은 시간 동안 timed acquire가 실패했다. 어느 경우든 예외 시점에는 register_chunk 진입 뒤 5.0초 이상이 지나 있었다.
3. 5초를 어느 단계가 소비했는지는 로그로 확정할 수 없다. 시간 계측이 없기 때문이다. 후보는 다음과 같다.
   - FULL 동기 COMMIT의 fsync 정체(Windows 러너의 Temp 디스크)
   - 선행 관리 D가 반환될 때까지의 대기. 이번 단계의 pause/resume/stop 경로에는 health/transition commit이 있다.
   - W/R 연결 open, journal listing, readonly snapshot open
   - GIL/CPU 경합
   - root timed wait 자체
4. 결론: 이 결함이 드러나려면 "한 등록이 5초 예산을 소진"과 "그 직후 root가 순간적으로 점유됨"이 겹쳐야 한다. 두 번째 조건은 100 ms짜리 RAM 구간이면 충분하다(probe V2/V4). 느린 러너는 첫 번째 조건을 만들 뿐이다.

### 1.4 U2 계약상 의도된 동작인가
- 의도된 부분: 등록이 "준비·D/H/K/C 획득·native BUSY 재시도·dispatch"를 하나의 원래 deadline 안에 끝내야 한다는 것(boundary.md:21, case 문서 §19 D행 1210행). 그리고 commit 성공 뒤 RAM 게시가 실패하면 fence를 남기고 원래 호출을 성공으로 바꾸지 않는다는 것(boundary.md:47).
- 위반 1(분류): 계약은 "Library의 register 경계에서만 permit-origin 만료를 SQLite BUSY code5로 사상"하라고 한다. 시험 test_library_db_lanes.py:3600–3640도 deadline 모드에 OperationalError('database is locked'), code 5, note origin=permit를 기대한다. 그러나 SQL 문 뒤의 재획득에서 생긴 만료는 `_sql_call`(5824–5831)이 `ValidationError(DELETION_HISTORY_UNAVAILABLE)`로 바꾼다. 그래서 `_register_chunk`(2852, 2892)와 `register_chunk`(2747)의 BUSY 사상에 도달하지 못한다. 시간 초과가 삭제 이력/권위 실패로 접히므로 boundary.md:21의 원칙과 반대된다. 이 재획득 지점을 다루는 시험은 R22 tree에 없다(PERMIT_EXPIRED 관련 시험 8곳은 모두 COMMIT 전 지점만 다룬다).
- 위반 2(정책): 계약의 deadline 목록에는 COMMIT이 반환된 뒤의 root 재획득이 없다(prepare/D/H/K/C만 있다). 이 재획득을 deadline에 넣으면, 지속 효과가 이미 생긴 뒤에 순수 RAM 잠금 타이밍만으로 등록이 실패한다. 그 결과 session fence가 생기고(6090–6093 commit_attempted) 녹음이 중단된다. U2의 목표("관리 commit이 녹음 writer를 막지 않는다")와도 충돌한다.
- 제품 불변식: 무관한 스레드가 root를 100 ms 점유한 것만으로 녹음 입력 수락이 멈춘다(`_fail` → `_accepting=False`, recording.py:199–207). 그 뒤의 음성은 저장되지 않는다. 로컬 STT/LLM 추론으로 CPU가 포화되면 sealer가 5초 이상 늘어질 수 있으므로 AI 부하가 간접적으로 녹음을 멈추는 경로가 생긴다. 이 마지막 연결은 추론이며 실측하지 않았다.

### 1.5 main 8a11ecf 비교
- main register_chunk(library.py:1651–1676)는 `with self._mutex:`로 root를 무기한 blocking 획득한다. attempt와 COMMIT 전체를 root 아래에서 실행한다. deadline은 native SQLITE_BUSY/LOCKED 재시도에만 적용된다(1673행). 그래서 root 경합이나 느린 COMMIT은 대기만 늘릴 뿐 실패를 만들지 않는다. 그 대신 다른 writer를 막는데, 이것이 U2가 고치려던 문제다.
- main은 full verify 뒤에 deadline을 계산한다(1654행). U2는 verify 전에 계산한다(2740행). 복구 adoption에서는 bundle 전체 검증 시간이 예산에 들어간다. 기본 청크는 2초라 영향은 작다. 참고 사항이다.
- probe V4: 같은 주입에서 main은 PASS(8 chunks, FINALIZED)이고 U2는 CI와 동일한 사슬로 FAIL이다.

### 1.6 결정적 재현(probes/probe_a_permit.py)
probe는 tree 자신의 GS06-W-020 시험 함수를 그대로 호출한다. 주입은 product hook `Library._db.set_trace_callback`으로 하며, 처음 실행되는 sealer COMMIT에만 적용한다.
- V0(주입 없음): R22 PASS(chunk 8, FINALIZED), main PASS(chunk 8, FINALIZED).
- V1(COMMIT 5.2 s 지연만): R22에서 등록은 성공했다. 다만 pause의 `_join_workers(5.0)`가 WRITER_ACK_PENDING을 냈다(두 tree 공통 시험 타이밍). chunk 4, FINALIZED.
- V2(COMMIT 5.2 s + 반환 직전부터 다른 스레드가 root 0.1 s 점유): R22 FAIL `STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED` ← `ValidationError(DELETION_HISTORY_UNAVAILABLE)` ← `_PermitExpired`. sealer 실패 t=5.30 s, chunk_rows=1(이미 커밋됨), INTERRUPTED. main에서는 pause join 5 s 때문에 WRITER_ACK_PENDING만 났고 저장 실패는 없었다(chunk 4, FINALIZED).
- V3(예산 안의 root 1.0 s 점유): R22 PASS(timed wait 성공).
- V4(library 모듈 `_registration_clock` +6 s로 예산 소진을 모델링, COMMIT 0.2 s, 다른 스레드 root 0.1 s): R22는 CI와 같은 사슬로 0.29 s 만에 FAIL(chunk_rows=1, INTERRUPTED). main은 PASS(chunk 8, FINALIZED).
- 재현하려면 `git archive --format=tar 9135500… src tests pyproject.toml | tar -x -C <dir>`로 tree를 푼 뒤 `.venv/Scripts/python.exe -I probes/probe_a_permit.py <dir> V4 <work>`를 실행한다.

### 1.7 심각도: S1
- S1인 이유(quality-system.md:112 "핵심 기능 실패"):
  - 무관한 root 경합과 국소 정체가 겹치면 녹음이 저장 실패로 끝나고 입력 수락이 멈춘다.
  - 원인이 DELETION_HISTORY_UNAVAILABLE로 잘못 보고된다.
  - 커밋된 등록이 실패로 보고되어 fence와 INTERRUPTED가 남는다.
  - CI에서 실제로 발생했고, 주입하면 100% 재현된다.
  - main 대비 회귀다.
- S0가 아닌 이유: 이미 받은 음성은 보존된다. 커밋된 청크와 staging은 recovery 대상으로 남고, 손실은 실패 이후 구간이다. 실패는 사용자에게 STORAGE_FAILED로 표시된다. 발생하려면 한 등록 안에서 5초 이상 정체가 있어야 한다.
- 열린 S1이므로 단계 통과와 push를 막는다.

### 1.8 수정 선택지와 위험
- F1 분류 정정(필수, 소형): `_sql_call`에서 register bound의 `_PermitExpired`는 변환하지 않고 다시 던진다. 그러면 register 경계가 BUSY code5 origin=permit로 사상한다. 계약 의미와 recovery 오분류(Q3 P2)가 회복된다. 위험은 낮지만 녹음 중단 자체는 막지 못한다. COMMIT 전 SELECT 뒤와 COMMIT 뒤 지점별 시험이 필요하다.
- F2 COMMIT 반환 뒤에는 만료하지 않음(권장): commit_returned 이후 register/health bound의 root 재획득은 등록 deadline을 쓰지 않는다. blocking 또는 긴 안전 상한(30–60 s, 진단 기록)을 쓰고, 게시를 완료한 뒤 성공을 반환한다. 거짓 실패와 fence가 사라지고 main의 대기 의미가 돌아온다.
  - 위험(중간): root 보유자가 sealer의 D/H/K/C/loan, `_sql_gates_lock`, ChunkWriter 잠금을 기다리지 않는다는 lock-order 감사가 필요하다. 현재 `_sql_outside` ROOT_SQL_REENTRY가 root를 잡은 채 D를 기다리는 것을 막고 있다. 무기한이면 hang이 녹음 정체로 보일 수 있어 상한이나 watchdog이 필요하다.
- F3 sealer 재시도: `_seal_loop`에서 BUSY(permit/native)를 FIFO 여유 예산 안에서 같은 capability로 재호출한다(같은 descriptor 행이 있으면 성공을 반환하는 멱등성 이용). 위험은 중상이다. F1이 먼저 필요하고, 커밋 뒤 실패로 생긴 `_sql_fenced`를 bound 밖 재조정으로 풀어야 하며, E_max 예산을 다시 판정해야 한다.
- F4 구조 변경: 등록 COMMIT 뒤 RAM 게시를 root 없이 하거나 try-only + 지연 적용으로 바꾼다. 위험이 높다(authority/publication 재설계).
- F5 예산만 확대: 임계값만 옮긴다. "원 단조 등록 deadline 유지" 계약과 E_max/F 예산에 반하므로 단독으로는 비권장이다.
- 권장: F1 + F2(상한과 진단 포함). probe V4, COMMIT 전 SELECT 지점 변형, recovery 경로를 회귀 시험으로 고정한다. F3는 후속 선택이다.

## 2. (B) R21 core 3.11 — G17-C-076 actor 미준비, 077/078 FileExistsError

### 2.1 관측(로그 727–860, 952–955)
- 076 (tracks=2, stage=13, kill): `checkpoint_image`가 30 s 안에 ready.json을 읽지 못해 `AssertionError((command,''))`가 났다. actor.log가 비어 있었다. stage 13에는 정상 출력이 없으므로 그 시점에 child는 아직 실행 중이었다고 보는 것이 타당하다. traceback이 있었다면 stderr가 line-buffered이므로 로그에 남았을 것이다.
- 077/078: 같은 key의 tracks2-C13 디렉터리가 이미 있어 `mkdir()`가 FileExistsError를 냈다.
- 작업 전체는 1:26:44였다(31379 pass/3 fail). 구간 속도를 R22 3.13과 비교하면 0→10%가 12:47 대 5:55, 10→20%가 33:55 대 16:54, 60→70%가 17:55 대 8:56로 전 구간이 고르게 약 2배 느렸다.

### 2.2 U2 관련성(probes/probe_b_actor.py, tree 자신의 checkpoint_image 호출, coverage 없음, CPU 약 87%)
- (2,13) 25회: R22 median 0.734 s / max 2.424 s, main median 0.506 s / max 1.255 s. 모두 READY.
- 3회 측정: R22는 (2,13) 0.60–0.89, (1,13) 0.52–0.61, (2,1) 0.50–0.61 s. main은 0.47–0.50, 0.42–0.44, 0.40–0.45 s.
- child import만: R22 약 0.39–0.42 s, main 약 0.30–0.35 s.
- U2는 준비 시간을 약 +0.1–0.2 s(+30–45%) 늘린다. 모듈이 커지고 lane 연결과 신원 확인이 추가되기 때문이다. 이는 30 s의 1% 미만이다. 30 s를 넘기려면 로컬보다 약 40–50배 느려야 한다.
- 같은 src인 R20의 3.11 CI는 통과했다. R19의 067–069는 다른 원인(T1 oracle)이다.
- 판정: U2 결함으로 볼 근거는 없다. 원인은 러너 지연(2배)과 3.11 coverage subprocess 추적 비용이 겹친 것이다.
- 한계: 빈 로그만으로는 느린 시작과 hang을 구별할 수 없다. 로컬 28회 동안 hang은 없었다. (A)형 실패가 child에서 나면 traceback이 출력되고 child가 종료되므로 빈 로그와 맞지 않는다.

### 2.3 하네스 결함
1. 연쇄: `checkpoint_image`는 성공했을 때만 `cache[key]`를 채우고, 실패하면 artifact를 정리하지 않는다. 그래서 같은 key의 다음 행이 `mkdir(exist_ok=False)`에서 무관한 FileExistsError로 실패한다. 실패 1건이 3건으로 보고되고 원인 정보도 가려진다.
2. 기한 불일치: stage 13 child는 내부에서 `service.stop(timeout=30)`을 쓰는데, 부모의 총 기한도 시작 시간을 포함해 30 s다. 따라서 drain이 느릴 때 child 자신의 진단보다 부모의 빈 로그 timeout이 먼저 난다.
3. 진단 부재: timeout 시 child 스택이나 경과 시간을 남기지 않는다.

### 2.4 최소 시험 측 수정(분모와 기대는 바꾸지 않음)
- 시도마다 고유 디렉터리를 쓴다: `artifact = Path(tempfile.mkdtemp(dir=directory, prefix=f"tracks{tracks}-C{stage:02}-"))`. 실패하면 rmtree로 정리한다. 다음 행은 자기 시도로 판정되고 첫 행의 FAIL은 그대로 남는다. 다른 방법은 실패를 `cache[key]`에 기록해 두고 다음 행에서 "앞 행의 같은 checkpoint 실패"로 명시해 다시 던지는 것이다.
- 기한을 시작과 작업 단계로 나눈다. child가 import 직후 started 표지를 쓰게 하고, 시작에 120 s, 그 뒤 작업에 child 내부 30 s보다 큰 60 s를 준다. 근거:
  - 이 기한은 liveness guard이고 oracle이 아니다.
  - 로컬 median은 0.5–0.7 s다.
  - CI 3.11은 2배 느리고 coverage subprocess를 쓴다.
  - faulthandler_timeout=600 안에 있다.
  - product timeout은 바꾸지 않는다.
- child에 PYTHONUNBUFFERED=1과 `faulthandler.dump_traceback_later(기한-5, file=log)`를 넣는다. 부모 assertion에는 경과 시간과 `process.poll()`을 포함한다.

## 3. (Q3) PERMIT_EXPIRED가 녹음·consumer·sealer로 들어가는 다른 U2 지점
PERMIT_EXPIRED는 register bound에서만 생긴다. register bound는 `Library.register_chunk`만 연다(2743). health bound는 `_HealthDeferred`, read bound는 `RetryWriteObservation`을 쓰며 둘 다 `_LaneError`가 아니다. Job/Content 요청은 deadline이 없어 해당하지 않는다.
- P1a, sealer → register_chunk: 각 SQL 문(SELECT/INSERT/UPDATE/COMMIT) 뒤 `_sql_call` 안의 `_without_root` 재획득(5822/5805/5767)에서 만료되면 `ValidationError(DELETION_HISTORY_UNAVAILABLE)`로 오분류된다. COMMIT 뒤라면 이미 커밋된 행, fence, INTERRUPTED가 남고 녹음이 중단된다(CI 사례, V2/V4).
- P1b, 같은 경로: coordinator D permit 만료(_library_db.py:312–314)는 `_sql_reservation`(5884–5888)을 거쳐 계약대로 BUSY code5 origin=permit가 되고, 녹음이 중단된다(main은 native BUSY에서만 중단).
- P1c, 같은 경로: `_sql_gate` 잠금 timeout(5846–5853), `_sql_section`의 `_sql_root()` 진입, `_sql_capture_valid`/capture proof의 root 진입은 BUSY가 되고 녹음이 중단된다.
- P1d, 같은 경로: `_writer_observation_deadline`(1301–1306)과 `_writer_names`/`_target_writer_intent`의 `_without_root` 종료(`_sql_call` 밖)는 BUSY가 되고 녹음이 중단된다.
- P1e: `_sql_call` 첫머리의 `bound.failed` 재발생(5814–5816)은 앞선 만료가 전파된 것이다.
- P2, `recover_session` adoption(4562 bundle, 4598 staging): 호출원은 RecordingService.stop의 health pending 분기(recording.py:1040), UI(ui/main.py:873), CLI(cli.py:438)다. P1a와 같은 오분류된 ValidationError가 `except (ValueError, OSError)`에 잡혀 INVALID_BUNDLE/INVALID_STAGING(격리)으로 보고된다.
  - probe A2에서 실증했다. 주입하자 staging 1건이 INVALID(quarantined=1)로 보고됐다. 실제로는 salvage와 게시까지 됐고 catalog만 빠졌다. 주입 없이 다시 실행하자 ADOPTED로 회복됐다.
  - UI에는 "손상되어 원본에 넣지 않은 저장 묶음"이라는 거짓 무결성 판정이 표시된다.
  - 그 결과를 믿고 확정하면 해당 bundle이 FINALIZED_ORPHAN으로 원본 목록에서 영구 제외될 수 있다. 이는 코드 판독 추론이며 확정까지 probe하지는 않았다.
  - 올바른 BUSY였다면 `recover_session`이 실패하고 stop은 DEFERRED가 되어 main과 같다. F1이 이 경로를 해소한다.
- P3, `write_fence` read-bound 검사(_coordination.py:270–272): 현재 호출 그래프에서는 도달 경로가 없다. 잠재 지점으로만 기록한다.
- consumer(writer) 스레드는 health bound만 쓰므로 PERMIT_EXPIRED와 무관하다.

## 4. 미검증과 한계
- CI에서 5초를 소비한 구체 단계는 계측이 없어 미확정이다.
- 로컬 3.13.1에서만 재현했다. 3.11과 CI 3.13.17, coverage 조건에서는 재현하지 않았다.
- F2의 lock-order 안전성은 감사가 필요하며 아직 검증하지 않았다.
- P2의 확정 후 영구 제외는 추론이다.
- 절전/재개 때 monotonic 경과로 진행 중인 등록이 만료되는 실사용 유발 가능성도 추론이며 미검증이다.
- (B)의 hang 가능성은 빈 로그만으로 완전히 배제할 수 없다.
- 실장비 음성, 모델, 전원 장애 검증은 범위 밖이다.

## 5. 증거 파일(build/g04-f3-hold-u2-ci-r22/analysis-root/, sha256; 같은 목록이 sha256.txt에 있다)
9234e5b3c725ddb17eb09ead4a613a00c8cc5a37e3e442ca2d2214626ef35656 probes/probe_a_permit.py
463d2d21173b51a521e6d11ca7f4e564c29b185fcc610fb5201dc5699afa228e probes/probe_a2_recovery.py
9d50772d886fff105c89b8ff4dcc8d038272d015d43880424f5ca4ec2de69fa6 probes/probe_b_actor.py
60a2d8b5f095e3126636875850fa18f495e52bb2416fb1328f005f49a50804ba logs/probeA-r22-V0.json
d20c32cae7d92aa08120126a2fc61207368adf605e91717572d629e0a5d48a00 logs/probeA-r22-V1.json
9e3275ba3255fb85e2ea4f523c36b2ed681d0096620d5e4b33a23d36801ca738 logs/probeA-r22-V2.json
73ffe20905629aa93eb425273fdc3688b8ea51696e561965ede8fd6a809068a7 logs/probeA-r22-V3.json
7428c64c138c2cc83001a9955a714de8a90a25a526109617da9c50b0b8777d20 logs/probeA-r22-V4.json
9ceb54715365eef1e1a7d6825349508cd35b180e8fa170c109380580a348db6f logs/probeA-main-V0.json
ca2e5a8dc516356debfaa377c244e948b422f0c911c5e7b518f3b53956658e05 logs/probeA-main-V2.json
d37961e0493d53ed4af44173aeae420050e693b215fe41025f85ca1d39b6aebc logs/probeA-main-V4.json
996e6ba2fbb1044f953a569fe251aefaeb546455160511de8d9714f1a3cc05e4 logs/probeA2-r22.json
98e89fde4374336de4be5cd889e73d3d4792264b5d1155ee8344adb9df7e29e3 logs/probeB-r22.json
9fe26b54dab6a2b6a722996aa9cd76ebdc0098bdd0ed5af31d121f12af96be02 logs/probeB-main.json
6b94559998bb9fd0a191c21536b49a300572d884e22ad8d29b0e22d2deb0353b logs/probeB-r22-rep25.json
41216f3f5feff396d8df1d633517dbd9d5f5b4ab7bf2df2638f68564482a9e68 logs/probeB-main-rep25.json
모든 stderr는 비어 있어 삭제했다. 임시 tree(tree-r22, tree-main), work/, __pycache__도 삭제했다. 다시 실행하려면 1.6의 git archive 명령으로 tree를 다시 풀어야 한다.
