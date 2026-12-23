REVIEW_READY: CI-TIMING-01 r2(decisions-r2). 시험·문서만 바꿨다. main 8e4e533에서 모듈 LF·CRLF 각 103/103. 새 판정이 검토 변이 R1(lock 안 sync, 구조 판정)·R3(executemany 속임, CPU 보조 판정)과 배선 고장 MW0을 각 11/11 잡는다. 상한 0.5초와 분모는 그대로다. 자기 최종 승인 아님

# CI-TIMING-01 r2 작성자 보고(rcy-claude-p8, root r70)

- 발견별 처리는 `response.md`에 있다.
- 정정판 분석은 `analysis.md` `0b598e5e…`다. r1 판 `../analysis.md`는 그대로 둔다.

## 산출(`build/ci-timing-01/r2/`)

| 파일 | sha256 | 비고 |
|---|---|---|
| `candidate/tests/integration/test_seal_mutex.py` | `41b053082afc3e6a90cf53e30d2426866983b01c5dedc1ee78ad33ea611ee8a1` | main 8e4e533 blob `d6945bf6` 대비 +232/−25(`candidate.diff` `e1b54fad…`). r1 후보 대비 +80/−39 |
| `candidate/docs/testing/g15-seal-mutex-cases.md` | `99992705cbedc1041100a46321fc9f92f07f07b838df7d7769989709abbecb7b` | main 8e4e533 문서 bytes 뒤에 §18(r2)만 덧붙였다 |
| `r1-to-r2.diff` | `500c1fe5…` | 시험과 문서의 r1→r2 차이 |
| 적용기 | `work/apply_r2.py` `e1446c4f…`(r1 후보 hash 고정 → 정확 치환 → 저장소 ruff format), `work/apply_doc_r2.py` `23119067…`, `work/edit_analysis.py` `24e435ae…` | — |
| 실행기·변이기 | `work/run.sh` `96fc3d1d…`, `work/mutants_r2.py` `2c8fd475…`(R1·R3는 검토 정의를 그대로, MW0 추가) | — |

## 게이트(모두 이 세션 실행, 기록 `runs/`)

| 항목 | 결과 |
|---|---|
| 모듈 LF(`git archive 8e4e533` + r2 시험) | **103/103**(278초, `module-lf`) |
| 모듈 CRLF(autocrlf=true archive + CRLF 시험, src .py LF 전용 0) | **103/103**(301초, `module-crlf`) |
| LAT 정상 10행 | 벽시계 4.0~5.1ms, 귀속 3.9~5.1ms, CPU ≤ 15.6ms, 구조 0, 배선 ≥ seal 수 |
| 양성 대조 행 | 벽시계 0.703, SQLite 0.701, 귀속 0.004초, writer 대기 최장 0.704초 |
| R1(lock 안 descriptor sync) | 11/11 FAIL, 구조 판정(`mut-R1`) |
| R3(executemany 지연 parameter 안 0.6초 CPU) | 11/11 FAIL, CPU 보조 판정(CPU 0.59~0.61초, `mut-R3`) |
| MW0(sync 미배선) | 11/11 FAIL, 배선 대조(`mut-MW0`) |
| meter 점검(`work/meter-check.txt`) | 계측 없으면 SQLite `None`. 기록 예외 뒤에도 r2는 release(r1은 lock 잔류) |
| 정적 | 시험 ruff check·format PASS |
| 메모리·동시성 | 각 실행 전 L34 확인. 시험 프로세스는 한 번에 1개 |

- **실행 중 정정:** 첫 백그라운드 묶음은 상대 경로가 잘못 풀려 아무것도 실행하지 못했다(기록 0, 결과 없음). 절대 경로로 다시 돌렸다.

## 남는 것

- 원격 CI에서의 효과(이 후보로 실패가 사라지는지)와 3.11·runner 디스크·백신 검사 지연
- SQLite 호출 안의 sleep·대기는 귀속에서 빠진다(제품에는 그런 경로가 0건, §18.3)
- DEF-G15-SLOWDISK(S2, G-P17 1순위). 이 시험 정정은 위험을 닫지 않는다
- HEAD의 기존 주석 "append keeps its two fsyncs per block inside the mutex"는 G-P17a 이후 사실이 아니다. 범위 밖이라 두었다(response 참조)
- 정리: scratchpad 사본(`cit2/`)은 이 보고 뒤 지운다
- 다음 할 일: GS-P01c r2로 돌아간다
