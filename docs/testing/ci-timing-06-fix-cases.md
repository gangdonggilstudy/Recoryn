# CI-TIMING-06-FIX 경우의 수(lane map 감사 행의 stop 시간 제한)

이 문서는 CI-TIMING-06-FIX 작성자 rcy-claude-p9의 경우의 수 기록 2개를 봉인 순서대로 바이트 그대로 잇는다(원문 모두 LF). 공개 생성기가 더한 것은 이 머리말과 각 원문 앞의 `## … 원문` 제목뿐이다. 검토자(root 하위 검토자)는 이 이은 문서가 아니라 아래 원본 파일을 보았다. 새 문서로 둔 까닭은 이 시험 파일의 사례 기록이 한 문서에 모여 있지 않기 때문이다. 파일을 만든 G04-F3-HOLD(`d11b5ae`)는 `docs/testing/g04-unfinished-session-cases.md`에, 그 뒤 G-P08b(`c8b9833`)와 CI-TIMING-05-FIX(`600d831`)는 `docs/testing/g08-track-health-cases.md`에, DEF-G15-R3의 case 11과 r5는 `docs/testing/g15-seal-mutex-cases.md`에 적혔다. `test_management_lane_map_audit` 행을 사례로 적은 문서는 없다. 부모의 `docs/testing`에 이 함수 이름은 없고, 줄인 이름 `lane_map_audit`가 g04의 FIX-R17 표 한 칸에만 나온다. 원문이 적은 '부모'와 '기준 tree'는 작성 당시의 것, 곧 DEF-G15-R3 첫 판(r4 bytes)이다. 이 commit은 같은 고침을 DEF-G15-R3 -r2 위에 다시 놓았다(DEF-G15-R3 판정 r11). 원문의 시험 파일 줄 번호(1313·1738·2190 등)는 그 첫 판 부모 판, 곧 R3 r4의 `600d831c` 병합본(`644751428ce5c504`) 기준이다. 이 commit의 부모 판(DEF-G15-R3 r5, `bf3bd0810ad3393b`)에서는 r5가 그 앞쪽에 줄을 더해 1738행이 1742행, 2190행이 2202행이다(1313행은 그대로). CI 로그의 2189행은 `600d831` 판 기준이다. `recording.py` 줄 번호는 원문이 적은 판 기준이다. §0의 1282~1288은 `42e23f41` 판, P-4의 1454·1347·1276은 R3 r4 판(= 이 commit의 부모 판), CI의 1222·1115·1044는 `600d831` 판이다. 원문 안의 상대 경로(`p8-draft-r241/…`, `tools/…`, `runs/…`, `edits/…`, `candidate.diff`)는 원본이 있던 `build/ci-timing-06-fix/`의 작업 기록을 가리키며, 그 기록은 저장소에 없다. 원문이 [p8]로 출처를 밝힌 항목의 원본인 rcy-claude-p8의 초안은 싣지 않고 아래에 sha만 적는다. 검토 원문과 판정 요약은 `docs/reviews/ci-timing-06-fix-review.md`에 있다.

- 봉인(case-space.md): `build/ci-timing-06-fix/case-space.md` SHA256 `8f9a3e34b1d38feaac825daa2ae78cd2d097b47538effa9ece44c5e7c41ebf60`. 봉인 기록 `case-space-seal.txt`: 2026-12-24T13:56:27Z, 시험 수정 전. 검토 §4가 봉인 hash와 봉인 기록이 같고 봉인 → 후보 → 첫 실행 순서임을 적었다.
- 봉인 뒤 관측 기록 1(case-space-post-1.md): `build/ci-timing-06-fix/case-space-post-1.md` SHA256 `708323688420174695098585a2d9c031bd5544624e747a97073ba128e1b511af`. 봉인 기록 없음. 첫 항목이 봉인 `8f9a3e34b1d38fea`(13:56:27Z)를 바꾸지 않았고 아래가 실행 뒤의 이탈과 관측이라고 적는다. 작성자 보고(판정 r1 입력 `fb1f35ea`)가 이 파일을 가리킨다.
- p8 초안(싣지 않음): `build/ci-timing-06-fix/p8-draft-r241/case-space.md` SHA256 `84220fb746e11db1e342c99467bb00aed10e8e18264bbd480bca398238141336`. 봉인 기록 `p8-draft-r241/case-space-seal.txt`: 2026-12-24T13:50:16Z(root r241). `p8-draft-r241/README.md` SHA256 `430bf3bb5ecb2820cecdaa7c585a4b79a835a75e6aaeafeefd6ab727227a8839`에 따르면 p8은 시험·probe·실행을 하지 않았고, root r242로 이 단위를 p9에게 넘겼다.

## 봉인(case-space.md) 원문

# CI-TIMING-06-FIX 경우의 수(rcy-claude-p9, root r243·r246) — 시험 수정 전 봉인

- **출처(p8 초안):** `p8-draft-r241/case-space.md` `84220fb746e11db1`(r241, 13:50:16Z 봉인 기록, 시험·probe·실행 0, README `430bf3bb`). 초안 파일은 그대로 두었다.
  - 이 문서가 받아 쓴 것: 입력 분할의 두 축, oracle O1~O3, `stop(timeout=60)` 선택과 `join_writer()`를 고르지 않은 이유, 같은 모양 찾기 결론, probe 두 모형. 각 항목에 **[p8]**을 붙인다.
  - 내가 다시 확인했거나 더한 것에는 **[p9]**를 붙인다.
- **대상:** `tests/integration/test_management_commit_isolation.py::test_management_lane_map_audit`
- **기준 tree:** `42e23f41`, R3 r4 후보 7파일, isolation은 600d831c 병합본 `644751428ce5c504`
  - [p9] R3 r4 후보 8파일 가운데 isolation과 새 파일 `test_seal_backpressure.py`를 뺀 6파일은 사슬 `c8b9833..42e23f41`에서 blob이 바뀌지 않았다. 그래서 그 위에 얹어도 사슬의 변경을 되돌리지 않는다.
  - isolation의 `42e23f41` 판은 600d831c 판(`bae51156` blob)과 같다. 그래서 병합본이 그 위 판이다.
- **공개 위치:** DEF-G15-R3 다음, DEF-G15-R1 앞(판정 r7)
- **판정:** `build/orchestrator-resource/decision-ci-flake-r7.json`

## 0. 증상과 제품 계약(판독)

- **CI 로그** `build/ci-evidence/600d831c-core311.log`:
  - 1019행: `1 failed, 32835 passed in 6021.78s (1:40:21)`
  - 실패 위치는 600d831c 판 2189행 `result = recorder.stop()`이다. 경로는 `recording.py:1222 stop` → `:1115 _drain` → `:1044 _join_workers(timeout=5.0)` → `RecordingError("WRITER_ACK_PENDING")`
- **제품(`42e23f41` `recording.py`):**
  - `stop(timeout=5.0)`는 STOP 사유로 `_drain(timeout)`을 부른다. `_join_workers`는 writer, sealer 순으로 같은 기한을 나눠 join하고, 살아 있으면 `WRITER_ACK_PENDING`을 낸다. 저장 소유는 유지하며 데이터 손실이 아니다.
  - `join_writer()`는 `_accepting = False`로 두고 queue를 닫은 뒤 기한 없이 join한다(`:1282-1288`).
- **이 행 [p8]:**
  - 모든 sqlite 연결을 계측 Connection·Cursor로 바꾼다. 호출마다 ROOT·G·W·gate 보유를 검사하고 `counts`에 센다.
  - 계측 lock 셋을 건다.
  - 200 block을 넣고(`source.feed(range(200))`), 곧바로 기본 5초 `stop()`을 부른다.

## 1. 입력 분할과 조합 분모

| 축 | 값 |
|---|---|
| D: `stop()` 시작부터 writer·sealer가 끝날 때까지 [p8] | d1 D < 5 s / d2 5 ≤ D < 60 s / d3 D ≥ 60 s |
| stop 시간 제한 [p8] | t5 기본 5초(BASE) / t60 명시 60초(CAND) / [p9] tN `timeout=None`(대조 변이) |
| 느린 원인 모형 [p8 계획, p9 정함] | S0 없음(이 PC 그대로) / S1 계측 sqlite 호출마다 지연(writer·sealer thread만, 이 행의 `counts` 갱신에서) / S2 writer의 block append마다 지연 |
| 줄끝 [p9] | LF / CRLF |

- **조합 분모:** D 3 × 제한 3 = 9칸
- **덮는 칸과 기대:**

| 칸 | 기대 | 행 |
|---|---|---|
| d1 × t5 | 통과 | R-L-BASE(S0, LF) |
| d1 × t60 | 통과(O1) | R-L-CAND(S0) LF ×5, CRLF ×5, 모듈 LF·CRLF |
| d2 × t5 | `WRITER_ACK_PENDING`, 약 5 s(O3) | R-S1-BASE, R-S2-BASE |
| d2 × t60 | 통과, stop 걸린 시간 > 5 s(O1 + O4) | R-S1-CAND, R-S2-CAND |
| d3 × t60 | `WRITER_ACK_PENDING`, 약 60 s(O2) | R-O2-CAND(S1) |
| d3 × tN | 통과(기한이 없으면 정체가 드러나지 않음, O2의 판별 대조) | R-O2-NONE(S1) |
| d3 × t5 | 실패(d2 × t5에 함의) | 돌리지 않음 |
| d1 × tN, d2 × tN | 통과(함의) | 돌리지 않음 |

## 2. oracle(독립)

- **O1 [p8]:** CAND에서 D < 60이면 행이 통과한다. 기존 단언은 빼거나 느슨하게 하지 않는다.
  - 대상 단언: FINALIZED와 `frame_count == 96000`, `rejections == []`, execute·fetchone·commit 계수 > 0, 운영 중 R 닫힘 > 0, 유휴 reader, `probe_closes == 1`, store 닫힘 ≥ 유휴 수, 모두 닫힘
  - 단언 목록의 불변은 O5가 본다.
- **O2 [p8, p9 시간 창]:** CAND에서 D ≥ 60이면 `stop()`이 `RecordingError("WRITER_ACK_PENDING")`을 낸다. probe가 잰 stop 걸린 시간은 [60, 65) s다.
- **O3 [p8, p9 시간 창·경로]:** BASE에서 5 ≤ D이면 `stop()`이 `WRITER_ACK_PENDING`을 낸다. stop 걸린 시간은 [5, 6) s이고, traceback은 CI와 같은 `stop → _drain → _join_workers`다.
- **O4 [p9] probe 타당성:** d2 행에서 CAND stop 걸린 시간이 5 s보다 크다. 곧 그 실행이 실제로 기본 제한을 넘는 D를 만들었다. probe는 지연한 호출 수와 thread 이름을 따로 센다.
- **O5 [p9] 정적:**
  - 바뀐 함수는 `test_management_lane_map_audit` 하나다.
  - 그 함수와 파일의 단언 목록이 순서·글자까지 같다.
  - 바뀐 문은 `recorder.stop()` → `recorder.stop(timeout=60.0)` 하나이고, 주석이 더해진다.
  - 제품 bytes 0, 나머지 6파일 = R3 r4, `candidate.diff` 왕복, CR 0, ruff check·format

## 3. 수정(정함)

- **바꾸는 것 [p8]:** `result = recorder.stop()` → `result = recorder.stop(timeout=60.0)`, 그리고 이유 주석 두 줄. 다른 단언과 계측은 그대로다.
- **고른 이유:**
  - [p8] 기한이 있어 실제 정체는 계속 드러난다(O2). `join_writer()` 대기는 기한이 없어 정체를 CI 시간 초과로만 드러낸다.
  - [p9] `join_writer()`를 먼저 부르면 STOP 사유를 두기 전에 queue를 닫는다. 그래서 행이 보는 stop 경로가 바뀐다. 시간 제한만 바꾸면 같은 `stop → _drain(STOP)` 경로를 그대로 지난다.
  - [p9] 60 s는 기본의 12배다. `faulthandler_timeout = 600`(`pyproject.toml:47`)보다 짧다. 실패 때 `finally`의 `join_writer()`가 기한 없이 기다리는 것은 지금과 같다.
- **hunk [p9]:** 한 곳이다. 병합본 2189~2190행(`source.acknowledge()` 뒤 `result = recorder.stop()`) 자리에 주석 두 줄을 넣고 한 줄을 바꾼다. DEF-G15-R1 재정렬(p8)에 보고한다.

## 4. 같은 모양 찾기(같은 파일, 병합본 기준)

- **[p8] 결론:** 기본 `stop()` 여섯 곳 가운데 "많은 block + 계측 sqlite + 기본 stop"은 이 행 하나다.
- **[p9] 독립 재판독:** `stop(`·`pause(`·`join_writer()`·`feed(`를 모두 찾았다.

| 위치 | 함수 | 앞에 넣은 block | 제한 | 앞에서 writer를 기다림 | 계측 | 판단 |
|---|---|---|---|---|---|---|
| 1313 | `isolation_cut` | 1(`feed([0])`, frame 480) | 기본 5 s | 아님 | case별 commit cut | 모양 아님(block 1) |
| 1738·1741 | `profile_case` | 많음(최대 200 + 압력 400) | 기본 5 s | `join_writer()`(1732) | 있음 | 모양 아님(먼저 기다림) |
| 1809 | `acknowledgement_case` | 1 | `stop(timeout=0.05)`·`pause(timeout=5)` | — | 등록 막음 | 일부러 짧음(ACK_PENDING을 보는 행) |
| 1836 | `acknowledgement_case` | 1 | 기본 5 s | `join_writer()` 또는 pause actor join | — | 모양 아님 |
| 1976 | `health_case` | 2(frame 960) | 기본 5 s | 아님 | 건강 쓰기 조용히 | 모양 아님(block 2) |
| **2190** | **`test_management_lane_map_audit`** | **200** | **기본 5 s** | **아님** | **모든 sqlite 연결** | **고침** |

- 200 block을 넣지만 `stop()`을 부르지 않는 곳도 있다. 둘 다 `join_writer()`만 부른다.
  - `proof_deadline_subtrace` 322행(`join_writer` 368)
  - `registration_case` 956행(`join_writer` 1055)
- **[p9] 실행 확인:** S0 timing probe로 CAND 모듈 LF를 돌려, 기본 제한 stop 곳마다 이 PC의 stop 걸린 시간을 기록한다. 여유 기록이고, 판정에 쓰지 않는다.

## 5. 실행 계획(가벼움, 한 번에 하나, 시작 직전 RAM ≥ 6 GB · commit ≥ 6 GB)

1. **B-0:** BASE LF 대상 행, probe 계수만(지연 없음). D0(stop 걸린 시간), writer·sealer thread의 계측 호출 수 n_sql, append 수 n_app를 잰다.
   - **B-0c:** 같은 행을 `--cov=recoryn --cov-branch`로 한 번 더 돌려 coverage 배수를 기록한다.
2. **지연값:**
   - d2: 기대 D가 약 15 s가 되게 `d = (15 − D0) / n`(S1은 n_sql, S2는 n_app)
   - d3: 기대 D가 약 75 s가 되게(S1만)
   - 값은 실행 기록에 적는다.
3. R-S1-BASE, R-S1-CAND, R-S2-BASE, R-S2-CAND, R-O2-CAND, R-O2-NONE(편집 JSON `timeout=60.0` → `timeout=None`)
4. R-L-CAND LF ×5·CRLF ×5, R-L-BASE LF ×1
5. CAND isolation 모듈 LF(S0 timing probe)·CRLF
6. 정적 O5
- **tree:** `git archive 42e23f41`(blob 확인)에 R3 r4 6파일과 병합본을 hash 단언 뒤 얹는다(BASE). CAND는 그 위에 후보 isolation을 얹는다.
  - import 출처 단언, `-W error::ResourceWarning`, 실행마다 scratch 지움
- **probe:** scratch 전용, `-p`로 적재. 시험 파일은 바꾸지 않는다. S1은 대상 시험 모듈의 `Counter` 이름을 대상 node 동안만 지연 하위 클래스로 바꾼다.

## 6. 위험·미검증

- 실제 CI runner의 D 분포는 모른다. 60 s를 넘는 runner에서는 O2처럼 크게 실패한다.
- coverage 배수는 이 PC에서만 잰다. 3.11은 로컬에 없다(3.13.1).
- S1·S2는 느린 runner의 모형이다. coverage 추적의 실제 비용 분포와 같지 않다.

## 봉인 뒤 관측 기록 1(case-space-post-1.md) 원문

# CI-TIMING-06-FIX 봉인 뒤 관측 기록 1(p9)

- **봉인:** `case-space.md` `8f9a3e34b1d38fea`(13:56:27Z). 봉인은 바꾸지 않았다. 아래는 실행 뒤에 생긴 이탈과 관측이다.

## P-1. probe v2: stop 안의 join 시간(판정 변화 없음)

- **관측:**
  - `mod-cand-lf`(S0, probe v1 `tools/p9_slow_v1.py` `8709290d`)에서 기본 5 s `stop()` 하나가 6.337 s 걸리고 정상 반환했다.
  - 그 stop은 `test_management_isolation[G04-HU2-I11]`의 둘째 recorder다. `profile_case`라 앞에서 `join_writer()`를 부른다.
- **이탈:**
  - probe에 `RecordingService._join_workers` 시간을 더했다(v2 `tools/p9_slow.py` `1999df26`).
  - I09·I10·I11·I01·I14 다섯 행을 다시 돌렸다(`mod-cand-lf-v2`, 5 passed).
- **결과:** I11 둘째 stop은 6.212 s 걸렸고 그 안의 `_join_workers`는 **0.0 s**다. I09·I10도 join 0.0 s, I01·I14는 0.03 s다.
  - 5 s 기한은 `_join_workers`에만 걸린다. 그래서 이 시간은 기한을 쓰지 않는다. 판독(§4)의 "모양 아님(먼저 기다림)"과 맞다.
  - 나머지 6 s는 stop의 다른 단계다. R3 case 11 행이 일부러 둔 정체로 읽히지만, 단계별로 재지는 않았다.
- v2 이전 실행은 모두 v1로 돌았다. v2는 측정 필드만 더하고 지연 동작은 같다.

## P-2. S2에서 writer의 계측 SQL

- S2(append 지연)에서는 writer thread의 계측 SQL 1,540회가 나타났다. S0·S1에서는 0회였다.
- writer가 느려지면 건강 기록 쓰기가 생기는 것으로 읽힌다(판독, 측정은 호출 수뿐).
- S2는 append만 늦추고 이 SQL은 세기만 했다. 판정(O3·O1)에는 영향이 없다.

## P-3. ruff 점검 방법

- 첫 점검은 `pyproject.toml`만 둔 scratch 폴더에서 ruff를 돌렸다. 그러자 부모·후보·`42e23f41` 판이 모두 I001(import 정렬)을 냈다. `src/recoryn`이 없어 first-party로 보지 못한 배치 탓이다.
- 그래서 저장소 root에서 `--stdin-filename tests/integration/…`로 다시 돌렸다. 셋 모두 check "All checks passed!"이고 format은 바뀌지 않았다(`check.json`).
- CI 로그 253행도 "All checks passed!"다.

## P-4. 계획과 실행 이름

- 계획의 R-L-BASE(LF ×1)는 `b0-base-lf`(계수만, 지연 없음)가 맡았다.
- 그 밖의 이름 대응: R-S1-* → `s1-*`, R-S2-* → `s2-*`, R-O2-CAND → `o2-cand-lf`, R-O2-NONE → `o2-none-lf`
- **CI와 줄 번호가 다른 이유:** 로컬 traceback의 `recording.py` 줄 번호(1454 `stop`, 1347 `_drain`, 1276 raise)는 CI(1222·1115·1044)와 다르다. tree가 R3 r4 `recording.py`(`27a28993`)를 쓰기 때문이다. 함수 경로 `stop → _drain → _join_workers`는 같다.
