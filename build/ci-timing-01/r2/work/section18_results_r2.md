
### 18.4 실행 결과(작성자, 이 PC, `git archive 8e4e533` + r2 후보 시험)

| 실행 | 결과 | 기록(`build/ci-timing-01/r2/runs/`) |
|---|---|---|
| 모듈 전체 LF | 103/103(278초) | `module-lf` |
| 모듈 전체 CRLF(src .py 87개 중 LF 전용 0) | 103/103(301초) | `module-crlf` |
| LAT 정상 10행(LF) | sealer 벽시계 4.0~5.1ms, 귀속 3.9~5.1ms, CPU ≤ 15.6ms(해상도), 구조 0. 배선은 1트랙 sync 18·verify 6, 2트랙 36·12회이고 모두 seal 수 이상이다 | `module-lf` |
| 양성 대조 행(LF) | 벽시계 0.703, SQLite 0.701, 귀속 0.004초. 끝난 frame은 `_seal_loop:757` → `register_chunk:1657`이다. 같은 동안 writer의 root acquire 대기 최장이 0.704초였다(느린 commit 보유가 소비자를 막는 모양이 기록됨) | `module-lf` |
| 정적 | 시험 ruff check·format PASS | — |

**검출력(각 1회, LAT 11행):**

| 변이 | 주입 | 결과 |
|---|---|---|
| R1(검토 정의) | descriptor `sync`를 root 안으로 | **11/11 FAIL**. 구조 판정이다(lock 안 sync 6회). 귀속은 0.05~0.22초라 시간만으로는 놓친다 |
| R3(검토 정의, 속임) | SQLite `executemany`의 지연 parameter 안에서 0.6초 CPU 일 | **11/11 FAIL**. 보유별 CPU 보조 판정이 잡는다(CPU 0.59~0.61초). 귀속은 0.004~0.039초라 빼기만으로는 숨는다 |
| MW0 | 시험이 `chunks.sync`를 감싸지 않음(배선 고장) | **11/11 FAIL**. 배선 대조가 잡는다(lock 밖 sync 0 < seal 수) |

- **meter 점검**(`build/ci-timing-01/r2/work/meter-check.txt`):
  - SQLiteCallMeter 없이 생긴 긴 보유의 SQLite 열은 `None`이고, 있으면 숫자다.
  - 기록 중 예외를 강제하면, r2는 release가 일어나 다른 thread가 root를 얻는다. r1 meter는 얻지 못했다.
- **이번 모듈 실행에서** HB4·IDX-UI에는 50ms 이상 보유가 없어 null이 실제로 찍히지 않았다. 동작은 위 점검으로 확인했다.
- **미실행:** 원격 CI, 3.11, Windows runner 디스크, 실제 백신 검사 지연. 이 후보로 CI 실패가 사라지는지는 원격 CI에서만 확인된다.
