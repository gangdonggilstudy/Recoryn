# CI-TIMING-01 r2 응답(root r70, decisions-r2)

- **작성:** rcy-claude-p8(w5:p8). 자기 최종 승인 아님.
- **입력:** 검토 R1 `build/ci-timing-01/review-root-r1/report.md` `f9b14097…`(ACCEPTABLE S3 5), 판정 `build/ci-timing-01/decisions-r2.json` `bba96c0a…`
- **기준:** main `8e4e533`. 시험과 사례 문서 blob은 e76cf56과 같다(`d6945bf6`, `a7d299c7`).
- **r2 후보:** r1 후보(`64db5e5f…`) 위에 판정을 반영했다. 시험·문서만 바꿨고 제품은 0이다.

| 발견·판정 | 처리 | 확인 |
|---|---|---|
| D-1 (B) 채택 | 귀속 보유 판정을 유지한다 | — |
| CIT01R-01 원인 단정 문구, 7a849e2 누락 | 시험 주석을 "0.52 s (dbff6b4), 0.82 s (7a849e2), 3.61 s (d2c4f07); its in-lock WAL commit is the most likely cause, not yet measured by component"로 고쳤다. §18 머리와 18.1, analysis(r2 정정판) §1·§4에 7a849e2(`G15-LAT-seal0-append5ms`, 0.8243초, 거부 164)를 더하고 "가장 유력, 성분 미측정"으로 고쳤다 | `r1-to-r2.diff` |
| CIT01R-02 계측 없는 시험의 SQLite 열 | `RootHoldMeter.sql_metered`를 두었다. SQLiteCallMeter가 처음 forward하면 참이 된다. 아니면 `long_holds()`의 SQLite 열이 null이다. `meter()`에 wrapper를 설치하지는 않았다(판정대로) | `work/meter-check.txt`: 계측 없음 `None`, 있음 숫자 |
| CIT01R-03 제품 위험 귀속, writer acquire 대기 | 주석·§18.3·analysis §4·§7을 "느린 디스크 → QUEUE_DROP: 소비자 블록당 fsync 처리량(root 밖, G-P17a 이후) + 가능하면 sealer의 root 안 commit"으로 고쳤다. 1트랙 둘은 소비자 처리량 쪽이 유력하고, d2c4f07은 두 설명과 모두 맞는다고 적었다. r1의 "writer는 mutex 안에서 fsync" 전제가 틀렸음을 적었다. meter가 바깥쪽 acquire마다 대기를 기록하고, LAT은 `writer_root_wait_max_s`·`p99`를 남긴다 | 양성 대조 행에서 writer 대기 최장이 0.704초로 찍혔다(느린 commit 보유가 소비자를 막는 모양) |
| CIT01R-04 (a) 배선 대조 | 같은 wrapper가 sealer의 lock 밖 sync·verify를 `sealer_unlocked_*`로 센다. LAT은 각각 seal 수 이상을 단언한다 | 정상 1트랙 18·6, 2트랙 36·12. 변이 MW0(sync 미배선) 11/11 FAIL |
| CIT01R-04 (b) 상설 음성 대조(선택) | 하지 않았다. r1 변이 MS1(lock 안 비SQLite 0.6초)과 검토 R2가 같은 성질을 이미 보였다 | — |
| CIT01R-04 (c) release를 finally로 | `__exit__`가 depth를 줄인 뒤 기록을 `try`, release를 `finally`에서 한다 | 기록 예외를 강제했을 때 r2는 다른 thread가 root를 얻고, r1은 얻지 못한다(`meter-check.txt`) |
| CIT01R-05 한계·감사, CPU 보조 판정 | §18.3에 적었다. SQLite 호출 안 Python은 S에 들어가고, CPU 일은 보조 판정이 잡으며, sleep·대기는 남는다. 제품 감사 결과는 0건이다(`sqlite3.Row` C 구현, authorizer는 JobStore 연결뿐). LAT에 `longest_cpu(sealer) < 0.5`를 더했다 | 검토 R3 11/11 FAIL(CPU 0.59~0.61초, 귀속 0.004~0.039) |
| D-2 | HB4·IDX-UI 벽시계 판정은 그대로다. 문서에 "흔들리면 다시 본다"를 적었다 | — |
| D-3 DEF-G15-SLOWDISK | S2, 소유 G-P17 1순위, sealer commit 경계는 G04-F3-HOLD 계열, 실장비에서 재현되면 S1. §18.3·analysis §7·주석에 적었다 | — |

## 추가로 바꾼 것(검토 관찰 반영)

- 양성 대조 단언 여유: 검토가 "SQLite ≥ 0.7 여유 1.1~2.5ms"를 관찰했다. 타이머 해상도를 생각해 SQLite·벽시계 하한을 `commit_delay − 0.05`(0.65초)로 낮췄다. 귀속 < 0.5 판정은 그대로다.

## 바뀌지 않은 것

- 상한 0.5초, LAT 11행 ID·입력, 분모(LAT 11, 합계 102)
- 기존 구조 판정
- HEAD의 기존 주석 중 "append keeps its two fsyncs per block inside the mutex (C00 decision 4)"
  - G-P17a 이후로는 사실이 아니다.
  - 이번 수정 범위(새 주석과 §18) 밖의 기존 문장이라 그대로 두었다. 새 주석이 소비자 fsync가 root 밖임을 적는다. 고칠지는 root가 정한다.
