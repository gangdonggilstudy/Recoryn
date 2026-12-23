
### 18.4 실행 결과(작성자, 이 PC, `git archive e76cf56` + 후보 시험, LF)

| 실행 | 결과 | 기록(`build/ci-timing-01/runs/`) |
|---|---|---|
| LAT 11행 | 11/11. 정상 10행의 sealer 벽시계 최장 3.8~34.2ms, 귀속 3.8~13.4ms, 구조 0. 양성 대조 행은 벽시계 0.71~0.73초 중 SQLite 0.71초, 귀속 0.004~0.010초이고, 끝난 frame은 `_seal_loop` → `register_chunk`다 | `cand-lat-1`, `cand-lat-3` |
| 모듈 전체 `tests/integration/test_seal_mutex.py`(최종 후보) | 103/103(332초) | `cand-module-lf-2` |
| 분모 시험 | PASS(LAT 11, 합계 102) | `cand-census-2` |
| 정적 | 시험 파일 ruff check·format PASS(시험은 mypy 범위 밖) | — |

**검출력(후보에 대해 각 1회, LAT 11행):**

| 변이 | 주입 | 결과 |
|---|---|---|
| MU7p8 | `seal_chunk`의 `_prepare()`를 root 안으로(§MU7 정의) | **11/11 FAIL**. 모두 구조 판정이다(lock 안 sync 15~36회, verify 5~12회). 귀속 보유는 seal1·seal3 행 1.15~3.16초이고, seal0·seal0.2 행은 0.16~0.38초라 시간만으로는 놓친다 |
| MS1 | `_publish`(root 안)에 0.6초 sleep | **11/11 FAIL**. 귀속 0.60~0.62초. SQLite만 빼므로 다른 지연은 가리지 않는다 |
| MQ0 | SQLite 시간을 보유에 넣지 않음(계측 고장) | **양성 대조 1행만 FAIL**. 나머지 10행은 통과한다. 이 행이 계측을 지킨다 |

- **기존 판정과의 대조:** 양성 대조 행의 벽시계 최장은 0.71~0.73초다. 기존 판정(`sealer_root_max_s < 0.5`)이었다면 실패한다. 즉 CI의 실패 기전을 재현한 것이다.
- **실행 중 정정:** 첫 측정 기록 판은 긴 보유의 frame 목록을 `round()`하다 `TypeError`를 냈다. 그 판으로 돌린 실행 4개(`*.invalid-typeerror.*`)는 무효로 두고, 고친 판으로 모두 다시 돌렸다(`cand-lat-3`, `mut3-*`).
- **미실행:** 원격 CI, CRLF 체크아웃(이 시험은 저장소 파일 bytes를 읽지 않는다), 3.11, Windows runner 디스크, 실제 백신 검사 지연.
