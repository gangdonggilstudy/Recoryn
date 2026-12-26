# DEF-TPOST-OBS 검토 기록

- 단위: 건강 스레드가 section COMMIT 뒤 root를 다시 잡을 때의 대기(T_post)를 관측한다. bound마다 COMMIT 뒤 재획득 차례를 세어(첫째 `commit`, 둘째부터 `restore`, section view마다 다시 셈) 0.1 s 이상 기다렸거나 stall이면 `_publication_waits` 고리에 `phase="health_post_commit"` 항목을 남기고, stall이면 `HEALTH_POST_COMMIT_WAIT` 경고 한 줄을 낸다. 제품 동작(T_post 만료 뒤 연기·fence)은 바꾸지 않는다. 작성 rcy-claude-pb, 공개 root rcy-claude04.
- 주요 판정(r1~r5): 설계 v3 수락과 RV3-A1 안 (b)(view마다 계수 재시작, 두-COMMIT unit 행), probe가 바꾼 봉인 행(O5' 사실 행, O8' feed 0, O8'-0 삭제), p9 재확인의 I5 문장 정정(봉인 정정 r3).
- 시험: 봉인 §22.6(unit U1~U8, 통합 O 행, 변이 T1~T19). HEAVY(작성자, 기준 `3c9440a4` + r3 5파일): unit 8, R1 모듈 LF·CRLF 53·53, `test_append_fencing` LF·CRLF 185·185, 영향 모듈 넷 통과, 변이 19/19 KILLED.
- 부모: `f73b4a8a`. `3c9440a4`와 부모 사이 commit(f9f99cf5, f2c5057e, c2059556, f73b4a8a) 가운데 이 경로를 바꾼 것은 `library.py`, `test_health_checkpoint_thread.py`이고, 3-way 병합(충돌 0)으로 합쳤다. 병합본은 HEAVY 기준 tree와 다르므로 이 정확 tree의 실행은 문서 검토자의 단일 모듈 실행과 이 commit의 CI가 처음이다.
- 미검증: 실장비에서 대기·stall이 얼마나 생기는지(남는 위험 TPO-R1). 고리는 시험·디버거용 RAM이고 경고는 stderr가 있는 실행에서만 보인다.
- 근거:
  - `build/def-tpost-obs/decisions-r1.json` `62f0e9d6278d4333`
  - `build/def-tpost-obs/decisions-r2.json` `f02941a4924bc493`
  - `build/def-tpost-obs/decisions-r3.json` `1349c055973913a4`
  - `build/def-tpost-obs/decisions-r4.json` `8285dfaab07e6df9`
  - `build/def-tpost-obs/decisions-r5.json` `4738bcd35b54120b`
  - `build/def-tpost-obs/design-v3.md` `c840a1e7f6669ff0`
  - `build/def-tpost-obs/impl/seal/section-22-6.md` `19cf971e901a1527`
  - `build/def-tpost-obs/impl/r3/seal/correction-r3.md` `347a87417d45cf7c`
  - `build/def-tpost-obs/impl/probe/report.md` `955cba00915b8707`
  - `build/def-tpost-obs/impl/r3/report.md` `6b6f40125943a8fb`
  - `build/def-tpost-obs/impl/r3/candidate-sha256.txt` `f151773f182e7b1a`
  - 공개 `docs/testing/g15-seal-mutex-cases.md` `cc11ceadcc2f1c27`
  - 공개 `src/recoryn/storage/library.py` `cf13d4992be0cb87` (병합)
  - 공개 `tests/integration/test_append_fencing.py` `65ff6da0e950a716`
  - 공개 `tests/integration/test_health_checkpoint_thread.py` `f6b6fe02108760f6` (병합)
  - 공개 `tests/unit/test_health_post_commit_record.py` `5448f4733e76273e`

## 설계 검토 r1(CHANGES_REQUESTED S2 1·S3 7, root 하위 검토자, root 저장 사본, 요약)

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 1 / S3 7

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·지적은 반환 본문 그대로이고 §0 표는 요지만 옮겼다. 실행 0(판독만). root 판정은 `build/def-tpost-obs/decisions-r1.json`이다.

# DEF-TPOST-OBS 설계 v1 검토(비작성자, D06, 작성 rcy-claude-pb, 최종 승인 아님)

- 대상 `build/def-tpost-obs/design.md` `cc7ed0d4`, 근거 R1 판정 r8 RD9-02, pA D-9 검토 `4882d72b`, 코드 R1 `39a50dee`(위의 1822c692·0014f646·5bf2dd2b는 library.py·health 시험을 바꾸지 않음).

## 0. 맞음을 확인한 것

- 줄 인용(`library.py:23`, `:175-176`, `:184`, `:284-286` 고리 `maxlen=32`, `:6068-6100` F2, `:6107-6130`, `:6170-6182`, `:6189-6191`) 모두 맞다. 기록 형식 6키가 F2·입장 기록과 같다. stall 한 번에 기록 1건(`_defer_sql_bound()` 뒤 둘째 재획득은 대기 없이 끝남). 경고 인자는 outcome·seconds뿐(개인정보 충돌 없음). 고리 회전 산술(약 1.7건/초, 32칸 약 19 s) 맞음. F2·입장 기록이 밀려날 위험 없음. a-2와 함수 단위 겹침 0.

## 1. 발견

| ID | 심각도 | 내용 | 요청 |
|---|---|---|---|
| TP-02 | **S2** | "영속 진단은 warning이 맡는다"(§4)와 "실장비 1.0 s 충분성을 셀 수 있다"(§9)는 근거가 없다: src에 logging handler 설정 0(경고는 `logging.lastResort` stderr로만), 데스크톱은 gui-script(pythonw, stderr None)라 버려짐, `diagnostics.DiagnosticLog`는 library 로그를 받지 않음, 고리를 읽는 제품 코드 0 | §4·§9·§10 문구를 고친다(고리는 시험·디버거용 RAM, 경고는 stderr가 있는 실행에서만). 실장비 계수는 별도 sink가 필요한 남는 위험으로 적고 root가 후속을 정한다 |
| TP-01 | S3 | fence는 reconcile 여러 곳에서 풀리므로 실제 빈도 상한은 K 주기(녹음당 약 3 s에 1줄 이하)다. O8은 어떤 구현에서도 통과해 아무것도 시험하지 않는다 | §3 근거를 K 주기 상한식으로, O8을 `on_commit` hook 기반 반복 stall 행으로 바꾸고 빈도 변이를 더한다 |
| TP-03 | S3 | 살아 있는 deque를 comprehension으로 도는 동안 append되면 `RuntimeError`. 건강 thread가 새 주기적 writer다. O7의 "가장 오래된 하나 빠짐"은 실제 입장 기록이 끼면 깨진다 | `list(...)` 스냅숏 또는 join 뒤 읽기 규칙, O7은 feed 0 rig와 phase 상대 위치. 기존 읽기 자리는 소유 단위에 알림 |
| TP-04 | S3 | §6 "probe 1회 0이면 그대로"는 시점 의존 근거다 | 행별 구조 근거(판독으로 0)를 적고 probe는 확인용·반복 |
| TP-05 | S3 | O4 `≤ 1.1 s`, O1·O2 엄격 0은 부하에 흔들린다 | O4 하한만, O1·O2는 feed 0 또는 STRICT_TIMING, `_publication_clock` patch·가짜 mutex로 결정적 경계 unit 행과 변이 `>=`→`>` |
| TP-06 | S3 | §9에 DEF-WRITER-THROUGHPUT seam 파일 겹침(append_fencing, isolation, lanes)이 없고 a-2 인용이 a-2a만 덮음 | 겹침과 3-way 재정렬 기록, 인용을 a-2 r1 §7 :202로 |
| TP-07 | S3 | 경고를 D·lane을 쥔 채 낸다(막힌 stderr pipe에서 D 보유 연장 가능) | F2 선례를 따른다고 명시하거나 bound 뒤로 미루는 안을 결정 항목으로 |
| TP-08 | S3 | 첫째·둘째 재획득을 구분할 수 없다(`point="root"` 공통) | 닫힌 `point`(commit·restore) 또는 서수(선택, root 결정) |

- §8 결정 의견: 1 stall당 한 줄(K 주기 근거), 2 고리 32 유지(근거는 제품 reader 0·기존 행 < 32), 3 0.1 s 동의, 4 구조 근거로 보면 필요 없을 가능성. 경우의 수: 분모 16·O1~O9 타당(O8 교체), 결정적 경계 unit 행·`force=True` 경로·변이 셋 추가.
- 미검증: TP-03 재현, TP-04(판독만), pythonw lastResort 폐기(소스 판독만).

## 설계 재확인 r2(CHANGES_REQUESTED S2 1·S3 2, root 저장 사본, 요약, 줄끝 정규화)

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 1 / S3 2

> root 저장 메모: 하위 재확인자(R1과 같은 검토자)의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·지적은 반환 본문 그대로이고 표는 요지만 옮겼다. 실행 0. root 판정은 `build/def-tpost-obs/decisions-r2.json`이다.

# DEF-TPOST-OBS 설계 v2 재확인(D06, 작성 rcy-claude-pb, 최종 승인 아님)

- 대상 `design-v2.md` `993fb844`, 판정 r1 `62f0e9d6`. 코드 main `5bf2dd2b`(`39a50dee`와 관련 네 파일 diff 0, v2 줄 인용 유효).
- R1 항목: TP-02·03·04·05·06·07 닫힘, TP-01 상한식은 맞고 수리 주체 문구는 RV2-A2, **TP-08 열림 → RV2-A1**.

| ID | 심각도 | 내용 | 요청 |
|---|---|---|---|
| RV2-A1 | **S2** | point와 호출 자리의 대응이 코드와 다르다: COMMIT 자체가 `_SQLAccess.commit` → `_sql_call` → `_without_root` 안에서 돌아 COMMIT 반환 직후 재획득도, PRAGMA 복원 재획득도 모두 `:6251`(`_without_root` 끝)이다. `:6222`는 section 본문 안 재진입이라 RLock 비차단 획득이 성공해 T_post에 오지 않는다. v2 모양대로면 F9·F10·F12 기록이 모두 `restore`가 되어 O3·O4·O6 기대와 TP-08 목적(2 × T_post 구분)이 실패한다 | point를 자리가 아니라 차례로: (가) `_SQLBound`에 `post_commit_reacquires` 계수, 1번째 `commit`·2번째 이상 `restore`, 또는 (나) `_sql_call`이 `commit_returned` 전환을 보고 그 재획득만 `commit`. §2·§3·§9·O5 hook·U4·T14 목표 행 맞춤 |
| RV2-A2 | S3 | 건강 시도는 health bound 안이라 `_sql_section` 입구 reconcile이 꺼져(`library.py:6497-6517`) 건강 thread는 스스로 fence를 풀지 못한다. O8'이 feed·공개 읽기 없이 돌면 올바른 구현에서도 N = 1 | "bound 밖 reconcile(캡처 등록·공개 읽기)이 푼다"로 고치고 O8'에 주기 사이 feed와 `sid not in _sql_fenced` 확인 단언 |
| RV2-A3 | S3 | U2 `seconds == 0.1`과 T13은 가짜 시계가 0에서 시작할 때만 정확(100.1 − 100.0 = 0.09999999999999432) | 가짜 시계 시작 0.0 고정과 acquire만 시계를 민다고 명시, 또는 문턱을 2진 정확 값(0.125)으로. U3 가짜 mutex에 `_is_owned() → False` |

- 관찰: §6 `:1590` "구조상 가능"은 D 직렬화 판독과 갈린다(phase 거름은 무해, probe SR 빈도로 정함).

## 설계 재확인 r3(ACCEPTABLE S3 1, root 저장 사본, 요약, 줄끝 정규화)

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1

> root 저장 메모: 하위 재확인자(R1·R2와 같은 검토자)가 하네스 거부 정책으로 쓰지 않은 보고를 root가 반환 본문에서 저장했다. 판정·지적은 반환 본문 그대로이고 서술은 요지만 옮겼다. 실행 0.

# DEF-TPOST-OBS 설계 v3 재확인(D06, 작성 rcy-claude-pb, 최종 승인 아님)

- 대상 `design-v3.md` `c840a1e7`, 판정 r2 `f02941a4`, 코드 main `5bf2dd2b`.
- RV2-A1 닫힘: bound별 계수를 비차단 시도 앞에서 증가, `not _sql_root_owned()` 조건으로 재진입 제외, `_without_root`가 depth만큼 놓은 뒤 `:6251`에서 부르는 실제 재획득만 세어짐(판독과 맞음), O5·U4~U6·T14~T17·§9 맞춤. RV2-A2 닫힘(bound 밖 reconcile, O8' feed·fence 단언, O8'-0). RV2-A3 닫힘(0.0 시작 시계, 2진 정확 값).
- **RV3-A1(S3):** 계수 범위가 bound인데 RD9-01의 "COMMIT 뒤 두 번"은 COMMIT(section) 단위다. 지금 건강 쓰기는 bound당 COMMIT 하나지만, COMMIT이 둘이면 둘째 COMMIT 첫 재획득이 `restore`로 붙는다. 요청: (가) 전제와 근거를 §3에 적거나 (나) COMMIT마다 계수를 다시 시작(예: `state.post_commit_view`가 지금 view와 다르면 0) + "한 bound에서 COMMIT 둘이면 각 첫 재획득이 commit" unit 행. (나)가 싸고 단단하다.
- 관찰: U4·U6은 상태가 있는 가짜 mutex와 `commit_returned = True` 꾸밈이 필요하다.

## 구현 코드 검토 r1(ACCEPTABLE S3 1, root 저장 사본, 요약)

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1

> root 저장 메모: 하위 검토자가 하네스 거부 정책으로 쓰지 않은 보고를 root가 반환 본문에서 저장했다. 판정·ID·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 증거는 같은 폴더의 `unit.log` `d377223f`, `hct.log` `d3fd8fd6`, `probe-f9.log` `f142683c`, `probe-f9-snippet.py` `f507d494`다.

# DEF-TPOST-OBS 구현 비작성자 검토 r1(설계 v1~v3 검토자, D06, 작성 rcy-claude-pb, 최종 승인 아님)

- 대상 `impl/` report `287cb444`(sha256.txt 13개 일치), probe report `955cba00`, 기준 main `5bf2dd2b`, 판정 r1~r3. `candidate.diff`는 폴더에 없어 BASE blob과 후보를 직접 비교했다.
- **봉인 선행:** `seal.json` 14:04:34Z, 후보·조립 도구 14:10Z 이후, runs 23:10~23:22 KST, mutants 23:25(mtime은 정황 증거). 후보 g15 문서 = BASE + 봉인 §22.6 bytes(136줄) 정확히 1회.
- **설계에서 바뀐 행은 정당:** O5 → O5'(F9 모양 경합 probe에서도 section마다 COMMIT 뒤 획득 1번, point `commit`, `restore` 0 — 설계 O5가 잡으려던 둘째 재획득은 지금 코드에 없음, U4·U7이 계수 논리를 덮음, O5'는 tripwire), O8' feed 0(빈도 상한·stall당 한 줄 의도 유지, 버린 "fence 풀림"은 사실이 아니었음), O8'-0 삭제.
- **제품 diff(+57 −6) 맞음:** `_HEALTH_POST_RECORD_SECONDS = 0.1`, `_post_commit_point`(health 아니면 즉시 None, root 소유면 None, `commit_returned` 거짓이면 None, view가 바뀌면 0부터), `_acquire_post_commit_root`(stall 또는 ≥ 0.1 s면 키 여섯, stall이면 경고 한 줄 + `_defer_sql_bound()`). `point is not None` 분기는 옛 조건과 같은 뜻(point는 비차단 시도 앞에서 구하고 이 thread의 소유는 그 사이 불변; HeldRoot·RootHoldMeter·management owner 대역·blocked_reason Lock 모두 제어 흐름 불변). health post-commit 밖 변화 0, 새 lock·순서 변화 0.
- **시험:** U1~U8 oracle 손 literal, FakeRoot 상태 모형 맞음. 통합 F9·F10·F12 단언과 새 행 O1·O2·O5'·O7·O8'·O10, `test_append_fencing.py` phase 거름(단언 불변).
- **변이 T1~T19는 봉인과 같음**(실행 안 함). T5 죽일 행 표기(O9 → U3·O4)는 O4 안의 `assert_no_ids` 때문이라 맞음. T15는 U5가 죽임.
- **실행(LF tree, 출처 단언, commit 6.8~7.7 GB):** unit 8 passed(0.46 s), `test_health_checkpoint_thread.py` 53 passed(321.80 s, O8' 10.04 s), F9 probe 1 passed. 실수 1건: `-k review_probe`가 모듈 전체를 돌리기 시작해 `timeout 300`으로 끊음(남은 프로세스 0).

| ID | 심각도 | 요지 |
|---|---|---|
| TI-01 | S3 | 기본 실행에 실시간 상한·창이 남는다: O8'은 `sleep(10.0)` 창 안 N ≥ 2(느린 runner에서 stall 1번 가능), O2는 0.03 s 보유 → 대기 < 0.1 s 상한, O3·O6 `>= 0.1` 하한. FU-F4 규칙(지연 상한은 STRICT_TIMING, 기본 실행은 구조 단언 + 15 s 대기)에 맞춘다: O8'은 `until(len(stalled) >= 2, …, 60)` 뒤 단언(간격 ≥ 2.9 s 하한은 유지), O2 "기록 0"은 STRICT로 옮기거나 보유 0.01 s, 새 hook `taken.wait(5)` → 15 |

- **FU-F4 겹침:** 같은 `test_health_checkpoint_thread.py`에서 865/866(TPOST helper 삽입이 FU-F4 F8 hunk 끝에 붙음)과 884-892 대 892-905(F9·F10)가 충돌 자리. 순서: FU-F4 먼저, TPOST는 그 위에 다시 얹고 TI-01을 FU-F4 규칙에 맞춘다. R1 사례의 기존 "O2"(p99)와 §22.6 O 이름이 겹친다(시험 이름은 `test_tpost_*`).
- **관찰(TPOST 밖):** (가) probe P-2 — 끈적한 fence가 남아도 건강 쓰기는 계속되고 공개 `capture_health()`는 거부된다. R1 계약 I5 문언과 대조할 가치(R1 소유). (나) pA D-9의 "F9 section COMMIT 뒤 재획득 2회"는 공개 R1 bytes에서 재현되지 않아 RD9-01의 2 × `T_post`는 보수 상한이다.

## 구현 r2 재확인(rcy-claude-p9 작성 원문, CHANGES_REQUESTED S3 1)

CHANGES_REQUESTED(S3 1, 문서 한 문장) — DEF-TPOST-OBS 구현 r2의 TI-01·I5 반영 재확인(rcy-claude-p9, 비작성자, root 배정 r375)

- **판정 요지:** TI-01 세 줄은 판정대로 반영됐고, r1 후보 대비 다른 변경은 없다.
- **S3:** 공개 문서에 더한 I5 문장의 한 구절("관리 health 입력은 `DELETION_HISTORY_UNAVAILABLE`")이 코드 판독과 맞지 않는다. 시험·코드 변경 없이 문장만 고치면 된다.
- 판독만 했다(실행 0). 자기 최종 승인 아님.

## 0. 입력

| 항목 | 값 |
| --- | --- |
| 판정 | `build/def-tpost-obs/decisions-r4.json` `8285dfaab07e6df9`(TI-01, `r1_notes_i5`) |
| 보고 | pB `build/def-tpost-obs/impl/r2/report.md` `f20ae4496a42b17b` |
| I5 확인 | p8 `build/def-g15-r1-fu-f4/i5-check/report.md` `44e9118bae3af162` |
| TI-01 원문 | `build/def-tpost-obs/review-root-impl-r1/report.md` 17행 |
| 후보 | r1 `impl/candidate/`, r2 `impl/r2/candidate/` |
| 봉인 | `impl/r2/seal/` addendum-r2 `f4753b76`, correction-r2a `38ea88e8` |
| 재얹기 diff | `impl/r2/hct-5bf2dd2b-to-r2.diff` |
| 코드 판독 기준 | `5bf2dd2b`(r2 `library.py`는 r1과 같은 bytes) |

## 1. TI-01 반영(판정 세 줄)

| 판정 | r2 | 확인 |
| --- | --- | --- |
| O8': stall 2번까지 60 s 기다린 뒤 단언, 간격 하한 유지 | `time.sleep(10.0)` → `until(len(stalled) >= 2, "two stalls", 60)`. 뒤 단언은 그대로다: N ≥ 2, 경고 = stalled, point 모두 `commit`, 이웃 간격 ≥ 2.9 s, fence 남음 | **맞음** |
| O2: "기록 0"은 STRICT_TIMING **또는** 보유 0.01 s | **둘 다** 했다 | **맞음**(아래) |
| 새 hook `taken.wait(5)` → 15 | O8'(1118행)·O10(1169행) | **맞음** |

**O8':**
- 2번째 stall 기록 바로 뒤에 멈추므로, 다음 시도(K 간격 ≥ 2.9 s) 전에 holder join·스냅숏이 끝난다.
- 경고는 같은 함수에서 기록 append 직후 `raise` 전에 남는다(`library.py` `_acquire_post_commit_root`). 그래서 `len(lines) == len(stalled)` 경합이 r1의 임의 10 s 창보다 줄었다.
- T11(프로세스당 경고 한 번)과 T12(stall마다 경고 둘)는 여전히 이 행에서 갈린다.

**O2:**
- 보유를 0.01 s로 했다.
- `records == []`는 `if STRICT_TIMING:` 아래로 옮겼다.
- 기본 실행은 `lines == []`와 "기록이 있으면 모두 `seconds >= 0.1`"을 단언한다.
- 변이 T2(문턱 0)는 기본 실행에서도 둘째 단언으로 죽는다(0.01 s 대기가 기록됨). U1이 결정적으로도 죽인다. 둘 다 한 것은 판정의 "또는"보다 넓지만 약해지는 곳이 없다.

**hook 대기:**
- 이 모듈의 다른 `taken.wait(5)`(913행 `_root_after_commit`, 1509행 r1-f11)는 `5bf2dd2b`에 이미 있는 R1 코드다.
- `_root_after_commit` 본문은 기준과 같고, 다른 것은 다음 함수 서명의 줄바꿈뿐(r1 변경)이다.
- 따라서 "새 hook"은 O8'·O10 둘이 전부다.

## 2. I5 반영(`r1_notes_i5`)

| 항목 | r2 | 확인 |
| --- | --- | --- |
| O8' 옆 공개 읽기 거부 선택 단언 | `pytest.raises(StateConflict)`, `args == ("SESSION_OPERATION_IN_PROGRESS",)` | **맞음** |
| §22 I5 (a) 줄에 한 문장 | 1808행 끝에 덧붙임 | 판정이 든 요소는 모두 있다. 단 한 구절이 S3(§3) |

**O8' 단언 판독:**
- 공개 `capture_health(sid)`(`library.py:3229-3240`)는 `for_capture=False`라 `session_id`가 있는 비 query-only `_sql_section`을 연다.
- 입구 `_reconcile_entry_target`(`:1815-`) → `_reconcile_entry_attempt`에서, fence된 세션의 등록된 capture owner가 살아 있으면 `_capture_ack_state`가 거부한다. 그래서 `StateConflict("SESSION_OPERATION_IN_PROGRESS")`다. `retry_contention`이어도 contention이 아니라 바로 올린다.
- 같은 값을 `_live`(`:1634`)도 낸다.
- 이 행은 서비스가 도는 동안 부르므로 값이 결정적이다. 22.6.10의 까닭 설명과 줄 번호가 맞다.

**I5 문장에 든 판정 요소:**
- 건강 thread 쓰기 계속
- 공개 `capture_health()` 거부
- desktop backend 기록·stop `health_extra` 연기
- 같은 세션 관리 확정·복구 DEFERRED
- 원본 손실 0

## 3. 지적

| ID | 심각도 | 내용 | 고침 |
| --- | --- | --- | --- |
| P9-R2-01 | **S3** | §22 I5 (a) 문장과 §22.6.10 끝 줄이 "관리 health 입력은 `DELETION_HISTORY_UNAVAILABLE`(판독)"이라 적는다. 판독으로는 위층 호출에서 그렇지 않다(아래 판독 근거) | 구절을 빼거나 문맥으로 나눈다. 예: "관리 health 입력(`_health_input`)도 거부된다: 위층 호출은 같은 입구에서 `SESSION_OPERATION_IN_PROGRESS`, 입구를 지난 중첩·capture 범위 호출만 `_job_authority_state`의 `DELETION_HISTORY_UNAVAILABLE`(판독)." 이미 봉인된 §22.6.9·22.6.10 bytes는 두고, 정정 절 하나로 덧붙이면 된다. 시험·코드는 바뀌지 않는다 |

**P9-R2-01 판독 근거:**
- `_health_input(session_id)`(`:3393`)은 `capture=False`면 `_health_authority`(`:3263-3268`)에서 먼저 `with self._sql_section(session_id, purpose="_health_authority_probe")`를 연다.
- 이것은 query-only가 아니다. 위층에서 부르면(현재 section·bound·root·loan 없음) 공개 읽기와 **같은 입구 reconcile**을 지나므로, owner가 살아 있는 끈적한 fence에서는 `SESSION_OPERATION_IN_PROGRESS`로 거부된다.
- `_job_authority_state`의 `:944`(`HISTORY_UNAVAILABLE` → `DELETION_HISTORY_UNAVAILABLE`)에는 입구를 건너뛰는 중첩 호출이나 capture 범위 호출만 닿는다.
- 같은 문장이 든 두 결과는 `DELETION_HISTORY_UNAVAILABLE` 갈래를 지나지 않는다. 둘 다 먼저 공개 `library.capture_health(...)`를 부르기 때문이다.
  - desktop `_persist_backend_health`: `desktop.py:332`
  - stop `health_extra`: `recording.py:1566`
- 그래서 둘의 연기는 실측된 `SESSION_OPERATION_IN_PROGRESS` 거부에서 온다. "그래서" 인과는 맞고, 틀린 것은 관리 입력의 code 구절뿐이다.
- p8 확인(`44e9118b` §2 셋째 줄)의 `DELETION_HISTORY_UNAVAILABLE`는 `_job_authority_state` 분기만 본 판독이었다. pB 실측이 공개 읽기에서 이를 이미 바로잡았는데, 같은 입구 논리가 관리 입력에도 적용된다.

## 4. 기록(심각도 없음)

- **R-1:** O2 기본 실행의 `lines == []`(stall 경고 0)도 대기 상한(< `T_post` 1.0 s)이다. 다만 보유 0.01 s의 100배 여유다.
  - 판정은 "기록 0"만 옮기라 했으므로 문언에는 맞다.
  - FU-F4 원칙을 글자대로 하면 이것도 STRICT로 갈 수 있다. root 판단 사항이다.
- **R-2:** §22.6.10은 실제 값의 근거로 `runs/hct-rows-lf.log`를 든다. 그런데 이 파일은 정정 뒤 재실행 로그(00:29:21 KST, 9 passed)다. 실패한 첫 실행 로그(8 passed, O8' 1 failed)는 덮어써져 남아 있지 않다.
  - 값 자체는 재실행이 `args == ("SESSION_OPERATION_IN_PROGRESS",)` 단언으로 통과한 것이 증명한다.
  - 인용 문구를 "정정 뒤 재실행이 이 값의 단언으로 통과"로 바꾸거나, 다음부터 첫 실행 로그를 따로 두기를 권한다.
- **R-3:** O8'이 2번째 stall에서 멈추므로 간격 단언은 이웃 하나(경고 2줄)만 본다. r1의 10 s 창은 보통 두 간격이었다. 하한 2.9 s와 T11·T12 판별은 그대로다.

## 5. r1 후보 대비 다른 변경 없음

- **같은 bytes 3파일:** `src/recoryn/storage/library.py`, `tests/unit/test_health_post_commit_record.py`, `tests/integration/test_append_fencing.py`
- **`tests/integration/test_health_checkpoint_thread.py`:** hunk 셋뿐이다.
  - O2 docstring·보유·단언
  - O8' 대기·I5 단언·`taken.wait(15)`
  - O10 `taken.wait(15)`
  - import 변경은 없다. `StateConflict`(29행)·`STRICT_TIMING`(43행)은 r1에 이미 있다.
- **`docs/testing/g15-seal-mutex-cases.md`:** 1808행 I5 (a) 줄 덧붙임과, 22.6.8 뒤 §22.6.9·§22.6.10 삽입뿐이다.
  - §22.6.1~22.6.8은 바뀌지 않았다.
  - §22.6.9·22.6.10은 봉인 파일 `addendum-r2.md`·`correction-r2a.md`의 bytes를 그대로 담는다(포함 확인, 길이 1146·964).
- **재얹기 diff:** `hct-5bf2dd2b-to-r2.diff`(hunk 5)를 `5bf2dd2b`의 R1 모듈에 `git apply`(autocrlf 끔)하면 r2 모듈과 bytes가 같다.
- **봉인 순서:**
  - 추록 r2는 15:26:50Z에 봉인됐다(실행 전).
  - 실행: `o2-strict` 15:27:54Z → 첫 실행(실패) → 정정 r2a 15:28:39Z → 후보 재생성 15:28:54Z → `hct-rows` 15:29:21Z
  - 정정이 코드 재생성 전에 봉인됐다.

## 6. 운영

- **판독만:** 실행 0, 하위 에이전트 0, Git 쓰기 0, 자동 메모리 0
- **읽기 전용 git:** `--no-optional-locks`
- **쓰기:** 이 파일 하나. 재얹기 diff 확인은 Temp 사본에서 하고 지웠다.

## 구현 r3 재확인(ACCEPTABLE S3 0, root 저장 사본, 요약)

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 검토자가 하네스 거부 정책으로 쓰지 않은 보고를 root가 반환 본문에서 저장했다. 판정·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다.

# DEF-TPOST-OBS r3 증분 재확인(구현 r1 검토자, D06, 작성 rcy-claude-pb, 최종 승인 아님)

- 기계적 rebase 맞음: 시험 파일 TPOST r2 × 5bf2dd2b × FU-F4 r2(13d92aad blob) merge-file 충돌 0, r3 후보와 bytes 같음; library.py r2 × 5bf2dd2b × 3c9440a4(CLOCK-STEP 포함) 충돌 0, r3와 같음; fencing·unit 파일은 r2와 같음.
- TI-01 유지(O8' `until(… two stalls, 60)`, O2 0.01 s 보유 + STRICT, hook `taken.wait(15)`).
- I5 문장(판정 r5) 정정: §22 I5 (a)가 정정 r3 문장 — 공개 읽기·관리 health 입력은 `SESSION_OPERATION_IN_PROGRESS`, `DELETION_HISTORY_UNAVAILABLE`은 capture 범위·중첩 호출만. §22.6.11은 봉인 `correction-r3.md`와 함께.
- HEAVY 주장이 `runs/heavy`와 맞음: unit 8/8, R1 모듈 53/53, fencing 185/185(각 LF·CRLF), 영향 mci 27·seal_mutex 104·track_health 384·lanes 86(경로 오류로 따로 돌림, 보고서에 밝힘), SR ×5, 변이 T01~T19 모두 failed, sha256.txt 37개 OK. 새 실행 0.
