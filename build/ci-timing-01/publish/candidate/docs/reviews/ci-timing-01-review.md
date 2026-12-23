# CI-TIMING-01 G15 지연 판정을 sealer 귀속 보유로 바꾼 시험 정정 검토

G15 지연 행(`test_seal_mutex.py` LAT)은 sealer가 root mutex를 쥔 시간을 벽시계로 쟀다. 그래서 CI runner에서 sealer의 벽시계 보유가 0.52·0.82·3.61초로 길어져 G15 회귀가 없어도 실패했다. 가장 유력한 원인은 lock 안 SQLite commit이지만, 성분별로 측정하지는 않았다(사례 문서 §18, pB 공개 문서 검토 CITPUB-PB-01 반영).이 단위는 시험만 바꾼다. 상한 0.5초는 그대로 두고, 판정량을 '보유 − 그 안의 SQLite 호출'(귀속 보유, 선례 db2edae)로 바꾼다. sealer가 root를 쥔 채 chunk sync·verify를 부르지 않는다는 구조 판정, 그 계측이 실제로 걸렸는지 보는 배선 대조, 보유별 CPU < 0.5초 보조 판정, commit 0.7초 주입 양성 대조를 더했다. 벽시계 보유, SQLite 시간, CPU, writer 대기는 계속 기록한다. 느린 디스크에서 캡처 블록이 버려지는 제품 위험은 DEF-G15-SLOWDISK(S2, G-P17 1순위)로 따로 기록했다.

이 문서는 두 비작성자 검토를 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다.

- 검토 R1: root(rcy-claude04)가 배정한 비작성자 하위 에이전트가 기준 8e4e533에서 했다. ACCEPTABLE이고 S3 5건(CIT01R-01~05)이었다. 판정 decisions-r2가 모두 고치게 했다.
- r2 재검: 작성자 r2를 다른 비작성자 하위 에이전트가 main 8a11ecf에서 다시 확인했다. RECHECK_PASS이고 다섯 건이 모두 닫혔다.
- 재검의 새 S3 CIT01R2-01(`held()`가 진단 기록 `details`를 비우지 않음, 판정 영향 없음)과 관찰 O1(IDX-UI GUI tick 보유 0.4518초, 벽시계 판정)은 판정 decisions-r3에 따라 후속 CI-TIMING-02로 넘겼다.
- 작성자는 rcy-claude-p8이다. 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다. 원격 CI에서 흔들림이 사라지는지는 공개 뒤 CI 기록으로 확인한다.

- R1 원문: 원 파일 `build/ci-timing-01/review-root-r1/report.md`, raw SHA256 `f9b14097e99368b0d2038910ca9421c1471be96724a772ed69265aaff33f67ae`.
- r2 재검 원문: 원 파일 `build/ci-timing-01/r2-recheck-root/report.md`, raw SHA256 `7607782a9a88db934c3392dd9eedaa2598a8e1e6a4c59b02c68a7fcbac1db7b0`.
- 작성자 증거: `build/ci-timing-01/report.md` `743d1c3f7625be50ab895f830010ca5cf6b54e81625099c973ac8d1edffbdec4`, `build/ci-timing-01/r2/report.md` `10ad7f64f70f0b61669e6b73ca7aafbfef2dd0ddf78d45b7824ec93dbdaf8824`.
- 판정: `build/ci-timing-01/decisions-r2.json` `bba96c0a0238cf13d79ce5a0aa374899701449214ef6c598bc2608f93ce1f4cd`, `decisions-r3.json` `59bdee07e1ec584cd5b01e0051bb36a6a06f0e0108dba39100f7106fab3be0e8`.
- 사례 문서는 HEAD 문서 bytes 뒤에 §18만 덧붙였다.
- 공개 파일(이 commit, LF SHA256):
  - tests/integration/test_seal_mutex.py `41b053082afc3e6a90cf53e30d2426866983b01c5dedc1ee78ad33ea611ee8a1`
  - docs/testing/g15-seal-mutex-cases.md `99992705cbedc1041100a46321fc9f92f07f07b838df7d7769989709abbecb7b`

## 검토 R1 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 5

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아, root가 반환 본문을 저장했다.
> - 대조한 증거: `run.sh` 1074ac54…, `mutants.py` 2e6d6960…, `runs/module-lf.xml` 12a2ca13…, `runs/mut-R1.xml` c1c7c286…
> - 판정, 표, 발견, 권고는 반환 보고 그대로다. root 판정은 `build/ci-timing-01/decisions-r2.json`이다.

# CI-TIMING-01 비작성자 검토 r1(root 대리)

- **검토자:** rcy-claude04 root가 배정한 비작성자 Claude 하위 에이전트다. 작성자는 rcy-claude-p8이다. 이 검토는 자기 승인이 아니다.
- **기준:** main `8e4e533` + 후보 시험 `64db5e5f…`(LF).
- **입력.** 작성자 보고 `743d1c3f…`, analysis `2e838ff7…`, diff `71250baa…`, 사례 문서 `e56c09fb…`의 sha256이 일치한다.
  - 문서 후보는 HEAD 문서 118,709 bytes를 그대로 두고 §18만 덧붙였다.
  - seal·등록 경로는 e76cf56과 8e4e533에서 같다.

## 1. G15 회귀 검출력

- **구조 논증.** 귀속 = 벽시계 − S다. S는 root를 쥔 thread의 `library._connection`·cursor 호출 구간 합이다. 따라서 lock 안의 비SQLite 일이 X초 늘면 귀속도 정확히 X초 는다.

| G15 회귀 | 후보에서 잡는 곳 | HEAD 대비 |
|---|---|---|
| `_verified`를 lock 안으로 | 새 구조 판정 `sealer_locked_verify` + 귀속 시간 | 같거나 강화 |
| `chunks.sync`를 lock 안으로 | 새 구조 판정 `sealer_locked_sync`(HEAD는 시간으로 못 잡음) | 강화(R1) |
| 준비 전체를 lock 안으로(MU7/V1) | 구조 판정 11/11 | 강화(HEAD는 seal0·0.2를 놓침) |
| decode, 기타 Python·파일 I/O·sleep | 귀속 시간 | 같음 |
| seal·등록을 소비자로, journal 읽기 | 기존 구조 판정 | 같음 |
| busy 대기를 root 안으로 | `test_append_fencing.py` 구조 판정 | 같음 |
| lock 안 무거운 SQL | REG·IDX 구조 판정 + IDX-SCALE 벽시계 판정 | 같음 |

- **변이 실행.** 사본은 `git archive 8e4e533` + 후보이고, 변이마다 원본으로 복원했으며 hash가 일치했다.

| ID | 주입 | 결과 |
|---|---|---|
| R1 | `_prepare`의 `sync(stream)`을 root 안으로 | 11/11 FAIL(구조 판정). 시간은 2.2~51.4ms라 HEAD 벽시계 판정은 놓친다 |
| R2 | `register_chunk` 트랜잭션 안에 0.6초 CPU 일 | 11/11 FAIL. 귀속 0.6008~0.6185초. 양성 대조 행도 귀속 0.6011로 FAIL |
| R3(속임 probe) | 같은 일을 `executemany` 지연 parameter 안에서 실행 | 3/3 PASS(SURVIVED, 예상대로). 귀속 0.0007~0.0009, CPU 열 0.59~0.61 |

## 2. SQLite 계측 속임

- **기전.** SQLite 호출 안에서 도는 Python(UDF·callback·adapter·Python row_factory·지연 iterator)은 S에 포함된다. 그래서 R3이 살아남았다.
- **제품 감사(8e4e533 src).** 위 경로는 0건이다. Library 연결의 `row_factory`는 C 구현 `sqlite3.Row`다. 유일한 authorizer는 다른 연결(JobStore)에 있다.
- **판단:** S3(CIT01R-05).

## 3. 독립 실행

| 실행 | 결과 |
|---|---|
| 수집 | HEAD 102, 후보 103. 차이는 `G15-LATQ-seal0-commit700ms` 하나다 |
| 모듈 LF | 103 passed, 292초 |
| 모듈 CRLF | 103 passed, 277초 |
| 정적 | ruff PASS |

- 정상 10행: 벽시계 2.5~33.3ms, 귀속 2.4~33.2ms.
- 양성 대조: LF는 벽시계 0.7025 / SQLite 0.7011 / 귀속 0.0014, CRLF는 0.7021 / 0.7013 / 0.0007. 세 단언이 모두 성립한다.
- 관찰(발견 아님): SQLite ≥ 0.7 단언의 여유가 1.1~2.5ms로 작다.

## 4. 분모

- LAT는 11, 선언 ID는 102(이전 101)이고, 중복 0이다.
- 수집 103은 parametrized 100 + 비parametrized 3이다.

## 5. 제품 위험과 심각도

- **d2c4f07.** 2트랙, 보유 3.6145초, 거부 378이다. 산술 보존은 성립한다. 다만 `assert_conserved` 앞에서 멈췄다.
- **사용자 고지는 있다.** 손실이 조용하지 않다.
  - `recording.py:615-641`이 `QUEUE_DROP` gap과 누계를 기록한다.
  - `ui/main.py:1555-1558`이 녹음 중 경고를 띄운다(`test_pending_deletion_ui.py:610`).
  - `status.py:74-83`이 상태를 표시한다.
- **귀속 정정.** 큐는 `max_blocks` 256으로, 1트랙 2.56초·2트랙 1.28초 분량이다.
  - dbff6b4(1트랙, 0.5177초, 거부 105)와 7a849e2(1트랙, 0.8243초, 거부 164)는 단일 보유가 큐 길이보다 짧다. 그래서 거부는 소비자 처리량에서 왔을 가능성이 크다. 소비자의 블록당 fsync 2회는 G-P17a 이후 root 밖에 있다.
  - d2c4f07은 두 설명 모두와 맞는다.
  - analysis §1의 "writer는 mutex 안에서 fsync" 전제는 G-P17a 이후 틀렸다.
- **DEF-G15-SLOWDISK 권고: S2.** 근거는 네 가지다.
  - 손실이 고지된다.
  - 손실이 정지 구간에 한정된다.
  - 느린 디스크에서만 재현된다.
  - G04-F3-HOLD(S2)·G-P17과 등급을 맞춘다.
  - 실장비에서 반복되면 S1로 올린다. 소유는 G-P17이 1순위다.

## 6. 발견(모두 S3)

| ID | 위치 | 문제 | 권고 |
|---|---|---|---|
| CIT01R-01 | 시험 416~418 주석, §18 머리, analysis §1 | 성분을 측정하지 않았는데 commit을 원인으로 단정한다. 7a849e2(0.8243초)가 빠졌다 | "0.52/0.82/3.61 s; the commit is the most likely cause, not yet measured by component". §18과 analysis에 7a849e2를 더한다 |
| CIT01R-02 | `long_holds()` 338~354(HB4·IDX-UI 호출처) | wrapper가 LAT에만 있다. 그래서 HB4·IDX-UI에서 SQLite 열이 늘 0.0으로 찍힌다 | 계측이 없으면 `null`로 찍는다. 또는 `meter()`에서 wrapper를 설치한다(호환성 확인 필요) |
| CIT01R-03 | report §1.4, analysis §1·§4·§7, §18.3, 주석 406~410 | 제품 위험의 귀속이 입증되지 않았다 | "느린 디스크 → QUEUE_DROP(소비자 PER_BLOCK fsync 처리량 + 가능하면 sealer의 root 안 commit)"으로 고친다. writer의 root acquire 대기를 기록한다 |
| CIT01R-04 | `__exit__` 269~289, probe 428~483 | (a) 구조 판정 배선 대조가 없다(선례에는 outside-call 양성 대조가 있다). (b) 과다 차감을 막는 상설 음성 대조가 없다. (c) `__exit__`에 try/finally가 없어, 기록 중 예외가 나면 root가 풀리지 않는다 | (a) lock 밖 sealer의 sync·verify 수 ≥ seal 수를 단언한다. (b) 선택. (c) release를 finally로 옮긴다 |
| CIT01R-05 | §18.3, `SQLiteCallMeter` | SQLite 호출 안 Python이 S에 포함된다(R3). 제품에는 0건이다 | §18.3에 한계와 감사 결과를 적는다. 선택으로 보유별 CPU < 0.5초 보조 판정을 둔다 |

발견으로 올리지 않은 것:
- 양성 대조 여유 1.1ms
- 짧은 보유에서 CPU 값이 벽시계보다 큼(측정 해상도 때문)
- D-2: HB4·IDX-UI의 벽시계 판정도 같은 흔들림을 다시 낼 수 있다. root가 정할 일이다.

## 7. D-1~D-3에 대한 의견

- **D-1:** (B) 귀속 보유에 동의한다. 검출력 손실이 없다.
- **D-2:** CIT01R-02를 먼저 정리하기를 권고한다.
- **D-3:** S2이고, 소유는 G-P17이 1순위다.

## 8. 미검증

- 원격 CI에서 실패가 사라지는지. N2(rename·생성)나 N3(선점)이 원인이면 다시 실패할 수 있다.
- 세 CI 실패의 실제 성분, 소비자의 root 대기 시간
- HEAD에 R1을 적용한 대조(추론만 했다)
- coverage 추적, 전체 suite, 정확 tree QA

## 9. 증거

`build/ci-timing-01/review-root-r1/`에 다음이 있다.
- run.sh, mutants.py
- runs/ 아래 module-lf·crlf, mut-R1·R2·R3, collect, ids

사본과 TEMP는 삭제했다. 저장소·git 쓰기는 0이다.

## r2 재검 원문

RECHECK_PASS — OPEN S0 0 / S1 0 / S2 0 / S3 1(새 발견, 진단 기록 전용, 판정 영향 없음)

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 대조한 증거는 `tools/run.py` 4ae9495b…, 후보 시험 41b05308…, 후보 문서 99992705…다. 판정, 표, 발견은 반환 본문 그대로다. root 판정은 `build/ci-timing-01/decisions-r3.json`이다.

# CI-TIMING-01 r2 비작성자 재검(root 대리)

- **재검자:** rcy-claude04 root가 배정한 비작성자 Claude 하위 에이전트다. 작성자는 rcy-claude-p8이다. 이 재검은 자기 승인이 아니다.
- **입력(sha256 일치):**
  - r2 시험 `41b05308…`(blob `e086193a`)
  - r2 문서 `99992705…`(blob `e5160eaf`)
  - `candidate.diff` `e1b54fad…`, `r1-to-r2.diff` `500c1fe5…`, analysis r2 `0b598e5e…`
  - 검토 R1 `review-root-r1/report.md`, 판정 `decisions-r2.json`
- **기준:** main `8a11ecf`. 다음 다섯 파일의 blob이 `8e4e533`과 `8a11ecf`에서 같다. 그래서 r2 후보는 그대로 적용된다.
  - `tests/integration/test_seal_mutex.py` `d6945bf6`
  - `docs/testing/g15-seal-mutex-cases.md` `a7d299c7`
  - `src/recoryn/storage/chunks.py` `a1d7f4d7`
  - `src/recoryn/storage/library.py` `d8172a0f`
  - `src/recoryn/app/recording.py` `8e801316`
  - 8e4e533..8a11ecf의 12개 파일은 ui·e2e·문서뿐이다.

## 1. CIT01R-01~05와 decisions-r2 반영

| 항목 | r2 처리 | 재검 |
|---|---|---|
| CIT01R-01 | 시험 주석이 "0.52 s (dbff6b4, 3.13), 0.82 s (7a849e2, 3.13), 3.61 s (d2c4f07, 3.11); … most likely cause, not yet measured by component"로 바뀌었다. §18 머리, 18.1, analysis r2 §1·§4에 7a849e2가 들어갔다 | **닫힘.** CI 기록 3건의 원문과 수치(0.8243/164, 0.5177/105, 3.6145/378)가 일치한다 |
| CIT01R-02 | `sql_metered` 플래그를 두었다. SQLiteCallMeter 생성 시 참이 된다. 계측이 없으면 `long_holds()`의 SQLite 열이 `None`이다. `meter()`에 wrapper를 설치하지 않았다 | **닫힘.** 직접 점검에서 계측 없음은 `None`, 있음은 `0.0001`이었다. CRLF 모듈 실행의 IDX-UI에서 실제 `null`이 한 번 찍혔다(O1) |
| CIT01R-03 | 주석·§18.3·analysis §4·§7을 고쳤다: "소비자 블록당 fsync 처리량(root 밖) + 가능하면 sealer의 root 안 commit". 1트랙 두 건은 소비자 쪽이 유력하다고 적었다. `__enter__`가 바깥쪽 acquire마다 대기를 기록하고, LAT는 `writer_root_wait_max_s`·`p99`를 남긴다 | **닫힘.** 양성 대조 행의 writer 대기 최장이 LF 0.7038, CRLF 0.7028초로 찍혔다 |
| CIT01R-04 (a) | lock 밖 sealer의 sync·verify 수가 각각 seal 수 이상인지 단언한다 | **닫힘.** 정상 1트랙 18/6, 2트랙 36/12다. MW0과 MW1이 각각 11/11 FAIL했다 |
| CIT01R-04 (c) | `__exit__`가 기록을 `try`에서 하고, release를 `finally`에서 한다 | **닫힘.** 기록 예외를 강제하면 다른 thread가 root를 얻는다. 변이 MFIN에서는 얻지 못한다 |
| CIT01R-05 | §18.3에 SQLite 안 Python의 한계를 적었다(CPU는 보조 판정이 잡고 sleep·대기는 남는다). 제품 감사 0건도 적었다. LAT에 `longest_cpu(sealer) < 0.5`를 더했다 | **닫힘.** 감사를 재확인했다: Library 연결 `row_factory = sqlite3.Row`(C 구현). authorizer는 `jobs/__init__.py:742`의 JobStore 연결뿐이다. Library 경로에는 UDF·adapter·converter·trace가 없다. R3이 11/11 FAIL했다 |
| D-1·D-2·D-3 | (B) 유지. HB4·IDX-UI 벽시계 판정은 그대로 두고 "흔들리면 다시 본다"를 적었다. DEF-G15-SLOWDISK는 S2, G-P17 1순위, G04-F3-HOLD 계열, 실장비에서 재현되면 S1 | **반영 확인** |

## 2. r1→r2 diff 범위

- 모든 hunk가 위 항목에 대응한다. 각 hunk의 대응은 다음과 같다.
  - docstring, `waits`·`sql_metered`, `__enter__` 대기, `__exit__` finally
  - `longest_cpu`·`longest_wait`·`wait_p99`, `long_holds` null
  - 주석 블록, `SEALER_WIRING`·`sealer_note`, 측정 키 5개, 단언 3개
  - 문서 §18
- **추가 변경 1건(선언됨):** 양성 대조의 SQLite·벽시계 하한을 `commit_delay`에서 `commit_delay − 0.05`(0.65초)로 낮췄다.
  - response의 "추가로 바꾼 것"과 §18.2에 적혀 있다.
  - 계측 고장(MQ0형)은 여전히 잡힌다. SQLite가 0이면 0.65 미만이고, 귀속 0.70은 0.5 이상이기 때문이다.
- **바뀌지 않은 것:**
  - `HOLD_LIMIT_SECONDS = 0.5`
  - LAT 11행의 ID·입력
  - 분모 단언(LAT 8+2+1, 합계 102)
  - 기존 구조 판정
- `SEALER_WIRING`은 `structure_counts`에 들어가지 않는다. 그래서 IDX-UI의 "== 0" 판정에 섞이지 않는다.

## 3. 독립 실행(8a11ecf + r2 후보, 이 PC)

사본은 이 폴더 안의 `git -c core.autocrlf=false archive 8a11ecf`(LF)와 `git -c core.autocrlf=true archive 8a11ecf`(CRLF) 트리다. CRLF 트리의 후보 시험은 CRLF로 바꿨다(정규화 hash `41b05308`).
- Python 점검 결과 CRLF 트리의 src·tests `.py` 235개 중 LF 전용은 0개다.
- 실행 명령은 `python -I -B -X utf8`이다. 실행이 끝날 때 `recoryn.storage.chunks`·`library`·`recording`이 사본 트리의 src에서 import되었음을 출력해 확인했다.
- 각 실행 전에 메모리를 확인했고(RAM 8.1~12.5 GB, commit 3.2~7.9 GB), 시험 프로세스는 한 번에 1개만 돌렸다.

| 실행 | 결과 |
|---|---|
| 모듈 LF | **103/103**(275.5초), junit tests=103 failures=0 |
| 모듈 CRLF | **103/103**(286.3초), junit tests=103 failures=0 |
| ruff check·format(후보 시험) | PASS |

**LAT 측정:**

| 측정 | LF | CRLF |
|---|---|---|
| 정상 10행 sealer 벽시계 | 2.4~17.3ms | 2.7~24.8ms |
| 정상 10행 귀속 | 2.4~16.0ms | 2.6~24.7ms |
| 정상 10행 CPU 최장(Windows tick 1개) | ≤ 15.6ms | ≤ 15.6ms |
| 정상 10행 구조·배선 | 구조 0, 배선 18/6·36/12 | 구조 0, 배선 18/6·36/12 |
| 양성 대조 벽시계 / SQLite / 귀속 | 0.7022 / 0.7013 / 0.0029 | 0.7026 / 0.7019 / 0.0035 |
| 양성 대조 CPU | 0.0 | 0.0156 |
| 양성 대조 writer 대기 | 0.7038 | 0.7028 |

- 양성 대조 단언은 모두 성립했다. SQLite ≥ 0.65의 여유는 약 51ms, 귀속 < 0.5의 여유는 약 0.497초다.
- 양성 대조의 끝난 frame은 `_seal_loop:757` → `register_chunk:1657`이다.

## 4. 변이(LF 트리, LAT 11행만, 변이마다 원본으로 복원해 hash 확인)

| ID | 주입 | 결과 |
|---|---|---|
| R1(검토 정의) | descriptor `sync`를 root 안으로 | **11/11 FAIL**, 구조 판정(lock 안 sync 6·12). 귀속은 2.7~9.4ms라 시간만으로는 놓친다 |
| R3(검토 정의) | `executemany` 지연 parameter 안에서 0.6초 CPU | **11/11 FAIL**, CPU 보조 판정(0.609 < 0.5 거짓). 귀속은 2.1~18.2ms라 빼기만으로는 숨는다 |
| MW0 | 시험이 `chunks.sync`를 감싸지 않음 | **11/11 FAIL**, 배선(0 ≥ 6·12 거짓) |
| MW1(재검 추가) | 시험이 `chunks._verified`를 감싸지 않음 | **11/11 FAIL**, verify 배선(0 ≥ 6·12 거짓) |
| MCPUWALL(재검 추가) | 보유 "CPU"를 벽시계로 바꿈(CPU 판정이 벽시계로 퇴행) | **FAIL**(양성 대조 1행, 0.704 < 0.5 거짓). 정상 10행은 통과한다. 퇴행하면 CI 흔들림이 돌아오는데, 이를 양성 대조가 지킨다 |
| MFIN(재검 추가, 직접 점검) | release를 finally 밖으로 옮기고 기록 경로에서 예외 | **FAIL**(다른 thread가 root를 얻지 못함). 모듈 시험은 원리상 이 차이를 보지 못한다. 기록 예외 없이는 동작이 같기 때문이다 |

복원 뒤 hash: test `41b05308`, chunks `e499f0bd`, library `9f1e625c`(원본).

## 5. CPU 보조 판정의 흔들림 여유

- **측정 대상:** CI는 `windows-latest`다. `time.thread_time()`은 `GetThreadTimes()`이고, **호출 thread(sealer) 하나의 user+kernel CPU**다. tick 표본이라 해상도는 15.625ms다.
- **직접 점검 결과:**

| 보유 안에서 한 일 | 벽시계 | CPU |
|---|---|---|
| sleep | 0.600초 | 0.000 |
| 4개 thread GIL 경쟁 속의 가벼운 일 | 0.679~0.712초 | 0.0156 |
| 바쁜 loop | 0.600초 | 0.594~0.609 |

- 즉 I/O·fsync·commit 대기, sleep, GIL·lock 대기, 선점(실행되지 않은 시간)은 CPU에 들어가지 않는다.
- **여유:** 정상 10행의 보유별 CPU 최장은 이 재검 LF·CRLF와 작성자 LF·CRLF 모두 ≤ 0.0156초(1 tick)다. 상한 0.5초는 32 tick이다. 여유는 0.484초 이상, 약 32배다.
  - 판정이 실패하려면 sealer가 한 보유 안에서 실제로 약 0.5초를 CPU에서 실행해야 한다. 실제 일은 수 ms다.
  - 디스크가 느리거나 runner가 과적재되어도 이 값은 커지지 않는다. 늘어나는 것은 벽시계뿐이다.
- **남는 불확실성(미검증):**
  - (a) 하이퍼바이저가 runnable 상태의 guest thread에 steal 시간을 CPU로 매기는지. 그렇더라도 그 보유의 벽시계를 넘지 못한다.
  - (b) SQLite C 코드의 CPU(예: 큰 WAL checkpoint)는 CPU에 들어간다. 이 DB에서는 작다.
  - (c) CI의 실제 성분은 아직 측정되지 않았다. 그래서 CI에서의 거동은 추론이다.

## 6. 사례 문서

- 후보 문서의 앞 118,709 bytes는 `8a11ecf`(= `8e4e533`) 문서와 byte 단위로 같다(`cmp` 일치).
- 그 뒤에 `\n## 18. …`(18.1~18.4)만 덧붙었다. CR은 0개다.
- §18이 기준을 `8e4e533`으로 적은 것은 blob이 같으므로 지금도 유효하다.

## 7. 발견

| ID | 심각도 | 위치 | 문제 | 권고 |
|---|---|---|---|---|
| CIT01R2-01(새 발견) | S3 | 후보 `held()`(1006~1011행)와 `long_holds()`(364~380행) | r1부터 `long_holds()`가 `self.details`를 읽는다. 그런데 `held()`는 `holds`만 비운다. 그래서 REG·IDX-SCALE의 진단 기록에 판정 동작 전 setup의 긴 보유가 계속 남는다. IDX-SCALE은 판정할 때마다 누적 목록을 찍는다. 재현: setup에서 0.06초 보유 → `held(동작 없음)`. HEAD 기록은 `[]`, 후보 기록은 `[['MainThread', 0.0602, None, 0.0, []]]`이다. 판정(`longest`는 `holds` 기준)은 영향이 없다. 그러나 "느린 CI 보유가 원인을 보이게 한다"는 기록 목적에 어긋나, 원인을 잘못 짚게 할 수 있다 | `held()`에서 `measured.details.clear()`(가능하면 `waits.clear()`도)를 함께 한다. 시험만 바꾸는 한 줄이다. 이번 단위에 넣을지 후속으로 할지는 root가 정한다 |

**관찰(발견 아님):**
- **O1(D-2 관련):** CRLF 모듈 실행의 `G15-IDX-UI`(tombstone 0)에서 GUI tick 보유가 **0.4518초**였다(상한 0.5).
  - SQLite는 `null`, CPU는 0.0이고, 끝난 frame은 `Library.chunks:1695`다. 다른 작업자의 무거운 변이 묶음이 함께 돌던 때다.
  - CPU가 0이므로 일이 아니라 대기였다. 벽시계 판정은 D-2로 유지 중이다. root가 다시 볼 후보다.
- **O2:** site frame이 함수 이름만 적는다. `chunks:1695`는 chunks.py가 아니라 `library.py`의 `Library.chunks`다. 가독성을 위해 파일 이름을 붙이는 것을 고려할 수 있다.
- **O3:** HEAD의 기존 주석 "append keeps its two fsyncs per block inside the mutex"는 G-P17a 이후 사실이 아니다. 작성자가 짚었고 범위 밖으로 두었다. root가 정할 일이다.
- **O4:** response는 `sql_metered`가 "처음 forward하면" 참이 된다고 적었다. 실제로는 SQLiteCallMeter를 생성할 때 참이 된다. 코드 주석 표현은 맞고, 동작 영향은 없다.

## 8. 미검증

- 원격 CI(3.11·3.13 runner)에서 실패가 사라지는지와 CI 보유의 실제 성분
- 하이퍼바이저 steal이 thread CPU에 매겨지는지(§5 (a))
- 전체 suite, coverage, 정확 tree QA(범위 밖)

## 9. 증거(`build/ci-timing-01/r2-recheck-root/`)

- `tools/`
  - `run.py` `4ae9495b…`, `mutants.py` `375b7a09…`, `mutrun.sh` `f2ce62e1…`
  - `meter_check.py` `5b63855c…`, `held_check.py` `5ae2bbb3…`
  - `eolcheck.py`, `latsum.py`
  - `crlf_tree.py`는 실행했지만 변환 0건이었다. archive가 이미 CRLF였다.
- `runs/`
  - `module-lf`·`module-crlf`(.log·.xml·-lat.jsonl)
  - `mut-{R1,R3,MW0,MW1,MCPUWALL}`(.apply·.log·.xml·-lat.jsonl)
  - `mutrun.out`, `direct-checks.log`
  - R1·R3 실행 직후의 요약 단계는 내 파서 오류로 traceback을 냈다(`mutrun.out`). 시험 실행과 log·xml은 온전하다. jsonl은 log에서 다시 추출했다.
- 사본 트리, TEMP, basetemp는 삭제했다. 저장소 편집과 git 쓰기는 0이다(`git status`는 시작과 같다).
