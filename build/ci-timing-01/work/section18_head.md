
## 18. CI-TIMING-01: sealer 보유 판정을 귀속 보유로(기준 HEAD `e76cf56`)

- **배정:** root r64. 작성 rcy-claude-p8. 시험만 바꾼다(`tests/integration/test_seal_mutex.py`). 제품 코드는 바꾸지 않는다. 분석 전문은 `build/ci-timing-01/analysis.md`다.
- **실패:** `test_injected_latency_keeps_the_root_mutex_short`의 sealer 판정(`sealer_root_max_s < 0.5`)이 원격 CI에서 두 번 실패했다.
  - CODEC gate `d2c4f07` core 3.11, `G15-LAT2-two-tracks-seal1`: 3.6145초, 거부 378블록
  - G-P12c 후보 `dbff6b4` core 3.13, `G15-LAT-seal1-append0ms`: 0.5177초
  - 두 commit 모두 이 시험과 seal 경로를 바꾸지 않았다.

### 18.1 무엇을 재고 있었나

- `RootHoldMeter`는 바깥쪽 acquire가 돌아온 때부터 마지막 release까지를 **벽시계**로 잰다. 그 구간에는 lock 안의 CPU 작업과 함께 lock 안의 디스크 대기, GIL 대기, OS 선점이 모두 들어간다.
- sealer는 설계상 root를 쥔 채 다음 일을 한다.
  - descriptor 생성·쓰기(fsync는 lock 밖), mkdir, rename
  - 등록의 SQLite 트랜잭션: WAL commit(`synchronous=FULL`), 자동 checkpoint 포함
- CI 디스크에서는 이 commit만으로 0.5초를 넘을 수 있다. 같은 기전이 관리 경로에서 이미 진단됐다(D24 `build/g04-f3-ci-d24-diagnosis`, root 안 commit 지연 3.54초).
- G15가 lock 밖으로 옮긴 것(fsync, 재검증 `_verified`, 해시, decode)은 정상 코드에서 lock 안에 없다(§1, 57행: G15 이전 sealer 보유의 대부분은 CPU 재검증이었다).

### 18.2 바꾼 판정

- **귀속 보유:** LAT의 sealer 상한 0.5초(`HOLD_LIMIT_SECONDS`, 값 그대로)는 이제 **벽시계 − 그 보유 안의 실제 SQLite 호출 구간 합**에 적용한다.
  - `test_unfinished_recovery.py`가 관리 경로에 쓰는 방식과 같다(`db2edae`, "관리 귀속 보유").
  - SQLite 호출은 `library._connection`을 감싼 `SQLiteCallMeter`가 잰다.
- **구조 보강:** sealer가 root를 쥔 채 `chunks.sync`나 `chunks._verified`를 부른 횟수가 0이어야 한다(`sealer_locked_sync`, `sealer_locked_verify`).
  - MU7(준비를 lock 안으로)을 지연 주입 없이도, seal0·seal0.2 행에서도 결정적으로 잡는다.
  - 이 둘은 IDX-UI 행의 구조 판정에도 함께 들어간다.
- **기록(판정 아님):** 50ms 이상 보유마다 [thread, 벽시계, SQLite, CPU(`thread_time`), 끝난 제품 frame]을 남긴다. 다음 CI 실패에서 원인(commit인지 파일 연산·대기인지)이 바로 보인다. 벽시계 최장 `sealer_root_max_s`도 계속 기록한다.
- **양성 대조 1행:** `G15-LATQ-seal0-commit700ms`. sealer가 root 안에서 하는 commit마다 0.7초를 주입한다(CI의 느린 commit을 결정적으로 흉내 냄). 기대는 다음과 같다.
  - 벽시계 ≥ 0.7, 그 보유의 SQLite 합 ≥ 0.7
  - 귀속 < 0.5
  - 구조 0, 보존 성립
- **분모:** LAT 8 + 2 + 1 = 11. 모듈 ID 합계는 28 + 7 + 11 + 3 + 49 + 2 + 2 = 102다.

### 18.3 잃는 것과 남는 위험

- lock 안의 **무거운 SQL** 회귀는 LAT 시간으로 잡지 못한다. 이것은 REG·IDX의 구조 판정(decode 수, journal 읽기 수)이 맡는다. SQL 밖의 지연(sleep, 파일 I/O, CPU)은 귀속 보유에 그대로 남는다.
- 파일 생성·rename 지연(백신 검사 등)과 OS 선점·GIL 대기는 빼지 않았다. 기록에서 이것이 주원인으로 보이면 root가 다시 정한다.
- **제품 위험은 닫히지 않았다.** 느린 디스크에서 sealer가 root 안 commit을 하는 동안 소비자 append가 막혀 QUEUE_DROP이 생긴다(d2c4f07: 378블록). 소비자 append fsync(G-P17)와 관리 경로 G04-F3-HOLD와 같은 계열이며, 소유 단위와 기한은 root가 정한다.
