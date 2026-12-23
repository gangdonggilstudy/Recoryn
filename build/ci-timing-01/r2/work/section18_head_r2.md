
## 18. CI-TIMING-01: sealer 보유 판정을 귀속 보유로(기준 main `8e4e533`)

- **배정:** root r64·r70. 작성 rcy-claude-p8. 시험만 바꾼다(`tests/integration/test_seal_mutex.py`). 제품 코드는 바꾸지 않는다.
- **근거 문서:**
  - 분석 `build/ci-timing-01/r2/analysis.md`
  - 비작성자 검토 R1 `build/ci-timing-01/review-root-r1/report.md`
  - 판정 `build/ci-timing-01/decisions-r2.json`(D-1 (B) 채택)
- **실패:** `test_injected_latency_keeps_the_root_mutex_short`의 sealer 판정(`sealer_root_max_s < 0.5`)이 원격 CI에서 세 번 실패했다.
  - CODEC gate `d2c4f07` core 3.11, `G15-LAT2-two-tracks-seal1`: 3.6145초, 거부 378
  - G-P12c 후보 `dbff6b4` core 3.13, `G15-LAT-seal1-append0ms`: 0.5177초, 거부 105
  - GS-P03b 후보 `7a849e2` core 3.13, `G15-LAT-seal0-append5ms`: 0.8243초, 거부 164
  - 세 commit 모두 이 시험과 seal 경로를 바꾸지 않았다.

### 18.1 무엇을 재고 있었나

- `RootHoldMeter`는 바깥쪽 acquire가 돌아온 때부터 마지막 release까지를 **벽시계**로 잰다. 그 구간에는 lock 안의 CPU 작업과 함께 lock 안의 디스크 대기, GIL 대기, OS 선점이 모두 들어간다.
- sealer는 설계상 root를 쥔 채 다음 일을 한다.
  - descriptor 생성·쓰기(fsync는 lock 밖), mkdir, rename
  - 등록의 SQLite 트랜잭션: WAL commit(`synchronous=FULL`), 자동 checkpoint 포함
- CI에서 길어진 원인은 **이 commit이 가장 유력하지만 성분별로 측정하지는 않았다.** 같은 기전이 관리 경로에서 진단된 적이 있다(D24 `build/g04-f3-ci-d24-diagnosis`, root 안 commit 지연 3.54초).
- G15가 lock 밖으로 옮긴 것(fsync, 재검증 `_verified`, 해시, decode)은 정상 코드에서 lock 안에 없다. 소비자의 블록당 fsync도 G-P17a 이후 root 밖이다.

### 18.2 바꾼 판정

- **귀속 보유(판정):** LAT의 sealer 상한 0.5초(`HOLD_LIMIT_SECONDS`, 값 그대로)를 **벽시계 − 그 보유 안의 실제 SQLite 호출 구간 합**에 적용한다. `test_unfinished_recovery.py`의 관리 귀속 보유와 같은 방식이다(`db2edae`). SQLite 호출은 `library._connection`을 감싼 `SQLiteCallMeter`가 잰다.
- **보유별 CPU(보조 판정):** sealer 보유마다 CPU(`thread_time`)가 0.5초보다 작아야 한다. SQLite 호출 안에서 도는 Python CPU 일이 빼기 뒤에 숨지 못한다(검토 변이 R3).
- **구조 판정:** sealer가 root를 쥔 채 `chunks.sync`나 `chunks._verified`를 부른 횟수가 0이어야 한다(`sealer_locked_sync`, `sealer_locked_verify`). LAT과 IDX-UI에 함께 적용된다.
- **배선 대조:** 같은 wrapper가 sealer의 lock 밖 sync·verify를 각각 seal 수 이상 본다(`sealer_unlocked_*` ≥ seal 수). 구조 판정 0이 wrapper가 걸리지 않아서 나온 값이 아님을 보인다.
- **양성 대조 1행 `G15-LATQ-seal0-commit700ms`:** sealer가 root 안에서 하는 commit마다 0.7초를 주입한다. 기대는 다음과 같다.
  - 벽시계 ≥ 0.65, 그 보유의 SQLite 합 ≥ 0.65(타이머 해상도를 고려해 주입값보다 50ms 낮춤)
  - 귀속 < 0.5
  - 구조 0, 보존 성립
- **기록(판정 아님):**
  - 50ms 이상 보유마다 [thread, 벽시계, SQLite, CPU, 끝난 제품 frame]을 남긴다. SQLiteCallMeter가 없는 시험(HB4·IDX-UI)에서는 SQLite가 null이다.
  - LAT은 벽시계 최장, sealer CPU 최장, writer의 root acquire 대기(최장·p99)도 남긴다.
  - meter의 release는 `finally`에서 한다. 기록 중 예외가 나도 root가 풀린다.
- **분모:** LAT 8 + 2 + 1 = 11. 모듈 ID 합계는 28 + 7 + 11 + 3 + 49 + 2 + 2 = 102다.
- HB4·IDX-UI의 벽시계 sealer 판정은 그대로 둔다(D-2). 흔들리면 다시 본다.

### 18.3 한계, 제품 감사, 남는 위험

- **SQLite 호출 안의 Python:** UDF·callback·adapter·Python row_factory·지연 parameter iterator에서 도는 Python은 S에 들어가 귀속에서 빠진다.
  - CPU 일은 보유별 CPU 보조 판정이 잡는다.
  - 그 안의 sleep·대기는 여전히 빠진다.
  - 제품 감사(검토 R1 §2, main 8e4e533): 이런 경로는 0건이다. Library 연결의 `row_factory`는 C 구현 `sqlite3.Row`이고, authorizer는 다른 연결(JobStore)에만 있다.
- **lock 안 무거운 SQL:** LAT 시간으로는 잡지 못한다. REG·IDX의 구조 판정(decode 수, journal 읽기 수)과 IDX-SCALE 벽시계 판정이 맡는다.
- **빼지 않은 것:** 파일 생성·rename 지연(백신 검사 등), OS 선점, GIL 대기는 귀속에 남는다. 기록에서 이것이 주원인으로 보이면 root가 다시 정한다.
- **제품 위험 DEF-G15-SLOWDISK(S2, root 기록):** 느린 디스크에서 QUEUE_DROP이 생긴다.
  - 기전은 소비자의 블록당 fsync 처리량(root 밖)과, 가능하면 sealer의 root 안 commit이다.
  - 1트랙 실패 둘(0.52·0.82초)은 단일 보유가 큐(2.56초)보다 짧다. 그래서 그 거부는 소비자 처리량에서 왔을 가능성이 크다. d2c4f07(2트랙, 3.61초)은 두 설명과 모두 맞는다.
  - 손실은 고지된다(녹음 중 경고, health의 QUEUE_DROP gap, 상태 표시).
  - 소유는 G-P17이 1순위다. sealer의 lock 안 commit 경계는 G04-F3-HOLD 계열과 함께 본다. 실장비에서 재현되면 S1로 올린다.
  - **이 시험 정정은 그 위험을 해결하지 않는다.**
