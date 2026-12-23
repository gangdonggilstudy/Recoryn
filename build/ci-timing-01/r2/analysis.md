# CI-TIMING-01 분석과 경우의 수(코드보다 먼저, r2 정정판)

- **r2 정정(decisions-r2, 비작성자 검토 R1 `review-root-r1/report.md` `f9b14097…`):**
  - 7a849e2를 더했다.
  - 원인을 단정하던 문구를 "가장 유력, 성분 미측정"으로 고쳤다.
  - 소비자 fsync가 root 밖이라는 사실(G-P17a 이후)을 반영했다.
  - 제품 위험 귀속과 R3 한계·제품 감사를 적었다.
  - r1 판(`../analysis.md` `2e838ff7…`)은 그대로 둔다.

- **작성:** rcy-claude-p8(w5:p8), root 배정 r64. 작성자 판단이며 자기 최종 승인이 아니다.
- **대상:** `tests/integration/test_seal_mutex.py::test_injected_latency_keeps_the_root_mutex_short`(LAT 8행 + LAT2 2행)
- **기준:** r1은 main `e76cf56`, r2는 main `8e4e533`이다. 시험·seal 경로는 2b8275a 이후 바뀌지 않았다. 실패한 세 commit도 이 경로를 바꾸지 않았다.

## 1. 실패 사실

| CI | 행 | 판정 값 | 같은 측정의 다른 값 |
|---|---|---|---|
| CODEC gate `d2c4f07`, core 3.11(`build/test-codec-order-s3/ci/core311-d2c4f07.log:809`) | `G15-LAT2-two-tracks-seal1` | `sealer_root_max_s` **3.6145** ≥ 0.5 | writer 최장 0.0458, p99 0.0029. 거부 **378** 블록, fifo 최대 2. long_holds는 sealer 3.6145 한 건 |
| G-P12c 후보 `dbff6b4`, core 3.13(`build/g-p12c/publish/ci/core313-dbff6b4.log:815`) | `G15-LAT-seal1-append0ms` | `sealer_root_max_s` **0.5177** ≥ 0.5 | writer 최장 0.0885, p99 0.0037. 거부 105. sealer 보유가 여러 번 0.065·0.089·0.147·0.211·0.518초 |
| GS-P03b 후보 `7a849e2`, core 3.13(`build/gs-p03b/publish/ci/core313-7a849e2.log:816`) | `G15-LAT-seal0-append5ms` | `sealer_root_max_s` **0.8243** ≥ 0.5 | writer 최장 0.0531, p99 0.0062. 거부 164(1트랙) |

- 이 PC에서 sealer의 정상 최장 보유는 35.3ms다(사례 문서 §15.3).
- CI에서는 같은 일이 15~100배 길다.
- **r2 정정:** writer(소비자)의 블록당 fsync 2회는 G-P17a 이후 root **밖**이다(`chunks.py` `_append`: `sync(self._pcm)`, `sync(self._journal)`가 root 구간 사이에 있다). r1의 "mutex 안에서 fsync"라는 전제는 틀렸다. writer의 root 보유(p99 3~6ms)에는 fsync가 들어 있지 않다.

## 2. 시험이 재는 것

- `RootHoldMeter`(시험 242-288행)는 `library._mutex`와 `coordination._roots[root]`를 대신한다. 그래서 product의 `root_mutex(self.root)`와 `with self._mutex:`가 모두 이 meter를 지난다.
- 보유 = **바깥쪽 acquire가 돌아온 시점부터 마지막 release까지의 `time.perf_counter()` 벽시계**다. thread별 depth로 중첩을 합친다. 기다린 시간(acquire 전)은 빠진다.
- 판정은 `measured.longest("recoryn-sealer-") < HOLD_LIMIT_SECONDS(0.5)`다. writer(소비자) 보유와 거부 수는 측정값일 뿐이다(C00 결정, 사례 문서 §17.2).
- **즉 이 시험은 "lock 안에서 한 일"이 아니라 "lock을 쥐고 있던 벽시계 구간"을 잰다.** 그 구간에는 다음이 모두 들어간다.
  - (가) lock 안의 CPU 작업
  - (나) lock 안의 디스크 대기
  - (다) lock을 쥔 채 GIL을 기다린 시간
  - (라) OS가 그 thread를 실행하지 않은 시간(선점)

## 3. sealer가 root mutex 안에서 하는 일(코드, HEAD e76cf56)

| 구간 | 위치 | 하는 일 | 디스크 접근 |
|---|---|---|---|
| seal 시작 | `chunks.py:574-579` `seal_chunk` | `_check_media_write`(`check_write_allowed`: journal 이름·mtime), `_check_sealable`, 상태 표시 | 디렉터리 stat(이름 캐시) |
| descriptor 생성 | `chunks.py:638-645` `_prepare` | `open_file(staging/descriptor.json, "xb")`, `write_all`. fsync는 lock **밖**이다 | 파일 생성·쓰기 |
| 게시 | `chunks.py:582-588`, `_publish` `:657-664` | `_check_media_write`, `mkdir(parent)`, `check_path`, `exists`, `staging.rename(final)` | 디렉터리 생성·lstat·**rename** |
| 등록 | `library.py:1648-1664` `register_chunk` | `PRAGMA busy_timeout` 읽기와 설정, `attempt()`: `issued_descriptor`, `_is_live`, `_writer_intent`, `_transaction()`(BEGIN IMMEDIATE, SELECT 3, INSERT, UPDATE, **commit**) | **SQLite commit**(WAL, `synchronous=FULL`, `library.py:293-294`). WAL 자동 checkpoint가 같은 commit에서 일어날 수 있다. `_db` 접근마다 `check_path(db_path)` |

- G15가 lock 밖으로 옮긴 것(fsync, 재검증 `_verified`, 해시, decode)은 정상 코드에서 lock 안에 없다. 사례 문서 57행은 G15 이전 sealer 보유의 대부분이 "fsync가 아니라 중복 재검증(CPU)"이었다고 적는다.
- 남은 lock 안 작업 중 디스크에 묶인 것은 commit(fsync·checkpoint), rename·생성, 메타데이터 stat이다. 설계상 root 안에 있다.

## 4. runner 부하에서 측정에 끼는 비결정 요소

| # | 요소 | 기전 | 크기 근거 |
|---|---|---|---|
| N1 | **SQLite commit의 fsync와 WAL checkpoint(가장 유력, 성분 미측정)** | `synchronous=FULL` WAL commit은 WAL을 fsync한다. WAL이 커지면 commit이 checkpoint(DB 쓰기와 fsync)를 한다. 둘 다 root 안이다 | 선례 D24 진단(`build/g04-f3-ci-d24-diagnosis`): CI에서 관리 보유 3.54초가 root 안 commit 지연으로 진단됐다. GT04: 50.2ms가 마지막 commit fsync였다(사례 문서 §15.3 인용) |
| N2 | 파일 생성·rename·디렉터리 생성 | Windows runner의 실시간 백신 검사와 NTFS 메타데이터 갱신이 create·rename을 늦출 수 있다 | 추론(CI 측정 없음). 이 PC는 ms 미만 |
| N3 | OS 선점과 CPU 경합 | 2~4 vCPU runner에서 lock을 쥔 thread가 실행되지 못한 시간이 벽시계 보유에 더해진다 | 추론. 같은 runner의 writer p99가 3~4ms이므로 상시적이지는 않다 |
| N4 | GIL 대기 | lock을 쥔 sealer가 GIL을 기다리는 동안에도 보유는 늘어난다(switch interval 5ms, 경쟁 thread는 main 제출 loop와 writer) | 한 번에 수 ms 수준(추론) |
| N5 | 시험 계측 자체 | meter·structure_probe wrapper의 Python 호출 | 수 µs~ms(이 PC 정상 35ms 안에 포함) |

- **거부(QUEUE_DROP)의 귀속(r2 정정):** 캡처 큐는 256블록이다. 1트랙이면 2.56초, 2트랙이면 1.28초 분량이다.
  - dbff6b4(0.52초, 거부 105)와 7a849e2(0.82초, 거부 164)는 1트랙이고, 단일 sealer 보유가 큐 길이보다 짧다. 그래서 그 거부는 **소비자의 블록당 fsync 처리량**(root 밖)에서 왔을 가능성이 크다.
  - d2c4f07(2트랙, 3.61초, 거부 378)은 두 설명과 모두 맞는다. 소비자 처리량일 수도 있고, 긴 sealer 보유 동안 소비자의 root acquire가 막힌 것일 수도 있다.
  - 어느 쪽인지 확정하려고 r2 meter는 writer의 root acquire 대기를 기록한다(`writer_root_wait_max_s`·`p99`).
- 어느 요소가 0.52·0.82·3.61초를 만들었는지는 CI 성분 측정이 없어 확정하지 못한다. N1이 가장 유력하다(D24 선례, 보유가 seal마다 반복되는 모양). **수정안은 다음 CI 실패가 원인을 스스로 보이도록 보유를 성분별로 기록한다.**

## 5. 수정 방향 비교

| 안 | 판정값 | 장점 | 잃는 것 |
|---|---|---|---|
| (0) 한도만 올림 | 벽시계 | 간단 | 근거 없음. MU7 검출력이 줄어든다(배정이 금지) |
| (A) thread CPU 시간 | `time.thread_time()` 보유 중 증가분 | N1~N4에 모두 강하다 | lock 안의 **sleep·대기·디스크 작업 회귀**를 못 잡는다. MU7 주입 지연이 sleep이라 LAT 시간 검출이 사라진다. Windows 해상도 약 15.6ms |
| **(B) 귀속 보유(선례 `db2edae`)** | 벽시계 − lock 안 **실제 SQLite 호출 구간의 합** | 저장소 선례와 같은 방식이다(`tests/integration/test_unfinished_recovery.py:205-331`, 관리 0.5초 상한). N1을 뺀다. lock 안 sleep·CPU·파일 I/O 회귀는 그대로 잡는다(MU7 포함) | N2~N4는 남는다. lock 안의 **무거운 SQL 회귀**는 LAT 시간으로 못 잡는다(REG·IDX의 구조 판정이 맡는다: decode 수, journal 읽기 수) |
| (B+) (B)에 파일 생성·rename 시간까지 빼기 | 벽시계 − SQLite − 지정 파일 연산 | N2도 뺀다 | 제외 목록이 넓어진다. 파일 I/O 회귀를 가릴 위험이 있다 |

**권고: (B) + 구조 판정 보강 + 성분 기록.**
- 판정은 sealer 귀속 보유 < 0.5초다. 상한 값은 바꾸지 않는다.
- 구조 보강: sealer(소비자가 아닌 thread)가 root를 쥔 채 `chunks.sync`나 `chunks._verified`를 부르면 0이어야 한다. MU7 같은 "준비를 lock 안으로" 회귀를 지연 주입 없이도(seal0 행에서도) 결정적으로 잡는다.
- 기록: 각 long hold에 벽시계·SQLite·CPU(`thread_time`)·귀속을 함께 남긴다. 판정은 하지 않는다. 다음 CI 실패에서 N1인지 N2~N4인지 바로 보인다.
- (B+)는 지금 채택하지 않는다. 기록에서 N2가 주원인으로 보이면 그때 root가 정한다.

## 6. 경우의 수(시험 변경)

### 6.1 입력 분할

| 축 | 값 |
|---|---|
| 지연 위치 | 없음 / 준비 단계(lock 밖, 기존 `seal_delay`) / append fsync(기존 `append_delay`) / **lock 안 SQLite commit(새 주입)** |
| 트랙 | 1 / 2 |
| 판정 성분 | 벽시계(기록) / SQLite 합(기록) / CPU(기록) / 귀속(판정) |

### 6.2 행(분모)

- 기존 10행(LAT 8, LAT2 2)은 ID와 입력이 그대로다. 판정값만 벽시계에서 귀속 보유로 바뀌고, 구조 판정 2종이 더해진다.
- **새 1행 `G15-LATQ-seal0-commit700ms`**(양성 대조): 1트랙, 지연 없음. sealer가 root를 쥔 채 하는 SQLite `commit`마다 0.7초를 주입한다(CI의 N1을 결정적으로 흉내 냄). 기대는 다음과 같다.
  - 벽시계 sealer 최장 ≥ 0.7(주입이 root 안에서 일어났음)
  - 그 보유의 SQLite 합 ≥ 0.7
  - 귀속 최장 < 0.5
  - 구조 0, 보존 성립
  - 이 행이 없으면 빼기 계측이 고장 나도(예: SQLite 시간을 0으로 재도) 기존 10행은 그대로 통과한다. 그래서 둔다.
- **합계 11행.**

### 6.3 독립 oracle

- 기대값은 손으로 쓴 상수다(0.5, 0.7, 0). 제품 상수를 import하지 않는다.
- 귀속 = 벽시계 − SQLite 합은 meter 안의 산술이다. 양성 대조 행이 "주입 0.7초가 SQLite 합에 들어가고 귀속에서 빠진다"를 따로 단언한다.

### 6.4 검출력 확인(변이, 후보에 대해 실행)

| ID | 주입 | 기대 |
|---|---|---|
| MU7p8 | `seal_chunk`의 `_prepare()` 호출을 root 안으로 옮김(사례 문서 MU7 정의) | 구조(lock 안 sync·verify)로 **모든 LAT 행**에서 검출된다. seal1·seal3 행은 귀속 보유로도 검출된다 |
| MS1 | `_publish` 안(root 안)에 0.6초 sleep | 귀속 보유로 검출된다(빼기가 SQLite에만 좁다는 증거) |
| MQ0 | meter의 SQLite 합을 0으로(계측 고장) | 양성 대조 행이 검출한다 |
| (기존 판정 대조) | 현재 HEAD 시험에 commit 0.7초 주입 | 벽시계 판정이 실패한다(CI 실패 기전 재현) |

## 6.5 r2 보강(decisions-r2)

- **보유별 CPU < 0.5초 보조 판정(CIT01R-05):** SQLite 호출 안에서 도는 Python(UDF·callback·adapter·Python row_factory·지연 parameter iterator)은 S에 들어가 귀속에서 빠진다. 검토 변이 R3이 이 경로로 살아남았다.
  - 제품 감사(검토 §2, 8e4e533): 이런 경로는 0건이다. Library 연결의 `row_factory`는 C 구현 `sqlite3.Row`이고, authorizer는 다른 연결(JobStore)에만 있다.
  - 보조 판정으로 sealer 보유마다 CPU(`thread_time`)가 0.5초보다 작아야 한다. 그러면 R3 같은 CPU 일은 잡힌다. 다만 SQLite 호출 안의 **sleep·대기**는 여전히 빠진다. 이것은 남는 한계다.
- **배선 대조(CIT01R-04 (a)):** 같은 wrapper가 sealer의 lock 밖 sync·verify를 seal 수 이상 본다. 구조 판정 0이 "wrapper가 안 걸려서 0"이 아님을 보인다.
- **release를 finally로(CIT01R-04 (c)):** 기록 중 예외가 나도 root가 풀린다.
- **SQLite null(CIT01R-02):** SQLiteCallMeter가 없는 시험(HB4·IDX-UI)의 long hold에서는 SQLite 열이 null이다.
- **writer acquire 대기(CIT01R-03):** 측정값으로만 기록한다.
- HB4·IDX-UI의 벽시계 sealer 판정은 그대로 둔다(D-2).

## 7. 제품 위험(시험 정정으로 닫지 않음)

- **DEF-G15-SLOWDISK(root 기록, S2):** 느린 디스크에서 QUEUE_DROP이 생긴다.
  - 기전은 소비자의 블록당 fsync 처리량(root 밖, G-P17)과, 가능하면 sealer의 root 안 commit(G04-F3-HOLD 계열)이다.
  - 손실은 고지된다(녹음 중 경고, health의 QUEUE_DROP gap, 상태 표시).
  - 소유는 G-P17이 1순위다. sealer의 lock 안 commit 경계는 G04-F3-HOLD 계열과 함께 본다. 실장비에서 재현되면 S1로 올린다(decisions-r2 D-3).
- **이 시험 정정은 그 위험을 해결하지 않는다.**
