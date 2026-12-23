DRAFT_READY: CI-TIMING-01. 원인 분석과 시험만 바꾸는 수정 후보가 준비됐다. 후보는 LAT sealer 판정을 벽시계에서 선례(db2edae)와 같은 "귀속 보유(벽시계 − lock 안 SQLite 호출)"로 바꾸고, 상한 0.5초는 그대로 둔다. 여기에 구조 판정 2종, 성분 기록, 양성 대조 1행을 더했다. 모듈 103/103, LAT 11/11, 변이 3종이 기대대로 검출됐다. **G15 판정량을 바꾸므로 root 결정 후 검토로 넘긴다.** 자기 최종 승인 아님

# CI-TIMING-01 작성자 보고(rcy-claude-p8, root r64)

- 분석·경우의 수: `analysis.md` `2e838ff7…`(코드보다 먼저 썼다)
- 체크포인트: `checkpoint.md`

## 1. 결론

1. **시험이 재는 것:** sealer thread의 바깥쪽 root mutex 보유를 `perf_counter` **벽시계**로 잰다. 그래서 lock 안의 CPU 작업만이 아니라 다음 시간이 모두 들어간다.
   - lock 안 디스크 대기
   - GIL 대기
   - OS 선점
2. **runner 부하에서 끼는 비결정 요소**(분석 §4):
   - N1 SQLite WAL commit의 fsync와 자동 checkpoint(`synchronous=FULL`, root 안): 가장 유력하다. D24 진단에서 관리 경로 3.54초의 원인이었다.
   - N2 파일 생성·rename(백신 검사 가능성)
   - N3 OS 선점
   - N4 GIL 대기
   - N5 계측 자체
   - 이 PC의 sealer 정상 보유는 4~34ms다. CI에서는 0.5~3.6초였다.
3. **G15 보장과의 관계:** G15가 lock 밖으로 옮긴 것(fsync, 재검증, 해시, decode)은 정상 코드에서 lock 안에 없다. CI 실패는 설계상 root 안에 남은 commit·파일 연산이 느린 디스크에서 길어진 것이다. G15 회귀의 신호가 아니다.
4. **제품 위험(닫지 않음):** d2c4f07의 3.6초 보유 동안 소비자가 막혀 378블록이 QUEUE_DROP됐다. 측정만의 문제가 아니라 느린 디스크에서의 실제 손실이다. 소비자 append fsync(G-P17)와 관리 G04-F3-HOLD와 같은 계열이며, 소유와 기한은 root가 정한다.

## 2. 수정 후보(시험만)

| 파일 | sha256 | 변경 |
|---|---|---|
| `candidate/tests/integration/test_seal_mutex.py` | `64db5e5f102ebca6936972c07ee010c5303f4794ec7f42816f4ffbd4fa6c39a1` | HEAD `d6945bf6`(blob) 대비 +187/−21(`candidate.diff` `71250baa…`). 적용기 `work/apply_candidate.py`(정확 치환 + 저장소 ruff format) |
| `candidate/docs/testing/g15-seal-mutex-cases.md` | `e56c09fb47487a9a4fe732380a1bec4fb9d565a175476b7679b9e36328bc45a5` | HEAD 문서 bytes 뒤에 §18만 덧붙였다(`work/apply_doc.py`) |

- **`RootHoldMeter`:** 보유마다 SQLite 합(`SQLiteCallMeter`가 `library._connection`을 감싸 잼), CPU(`thread_time`), 귀속 = 벽시계 − SQLite를 기록한다. 50ms 이상 보유에는 끝난 제품 frame도 남긴다. 기존 `longest`·`p99`·`holding`은 그대로다.
- **LAT 판정:** `sealer_root_attributable_max_s < HOLD_LIMIT_SECONDS(0.5)`. 벽시계 `sealer_root_max_s`는 기록만 한다. 모든 보유에서 `0 ≤ SQLite ≤ 벽시계`를 단언한다.
- **구조 판정 2종(LAT·IDX-UI 공통):** sealer가 root를 쥔 채 `chunks.sync`·`chunks._verified`를 부른 횟수가 0이어야 한다.
- **양성 대조 `G15-LATQ-seal0-commit700ms`:** root 안 sealer commit마다 0.7초를 주입한다. 벽시계 ≥0.7, SQLite ≥0.7, 귀속 <0.5를 단언한다.
- **분모:** LAT 10 → 11, 모듈 ID 합계 101 → 102. 분모 시험 두 단언을 함께 갱신했다(그 시험이 처음엔 이 변경을 FAIL로 잡았다).

## 3. 게이트(이 세션 실행, 기록 `runs/`)

| 항목 | 결과 |
|---|---|
| LAT 11행(최종 시험 판 직전, 바뀐 것은 분모 단언 두 줄뿐) | 11/11(`cand-lat-1`, `cand-lat-3`) |
| 모듈 전체(최종 후보) | **103/103**(332초, `cand-module-lf-2`). 그 안의 LAT 11행 귀속 3.8~13.4ms, 양성 대조 벽시계 0.734·귀속 0.010초 |
| 분모 시험 | PASS(`cand-census-2`) |
| 변이 MU7p8(준비를 lock 안으로) | 11/11 FAIL, 모두 구조 판정(`mut3-MU7p8`). 시간만으로는 seal0·seal0.2 행(0.16~0.38초)을 놓친다 |
| 변이 MS1(lock 안 비SQLite 0.6초) | 11/11 FAIL, 귀속 0.60~0.62초(`mut3-MS1`) |
| 변이 MQ0(SQLite 계측 고장) | 양성 대조 1행만 FAIL(`mut3-MQ0`) |
| 정적 | 시험 ruff check·format PASS |
| 메모리 | 각 실행 전 L34 확인. 시험 프로세스는 한 번에 1개 |

- **실행 중 정정:**
  - 첫 측정 기록 판은 긴 보유 frame 목록을 `round()`하다 `TypeError`가 났다. 그 판의 4개 실행은 `runs/*.invalid-typeerror.*`로 이름을 바꿔 보존했고, 고친 판으로 모두 다시 돌렸다.
  - 처음 모듈 전체 실행(`cand-module-lf`)은 분모 시험이 새 행을 잡아 1 FAIL이었다. 분모를 갱신해 해결했다.

## 4. root 결정 요청

1. **D-1(판정량):** LAT sealer 상한을 귀속 보유(선례 db2edae 방식)로 바꾸는 것을 채택할지. 대안은 analysis §5의 (A) CPU 시간과 (B+) 파일 연산까지 빼기다. 권고는 (B)이고 이유는 다음과 같다.
   - (A)는 lock 안 sleep·대기 회귀를 못 잡는다.
   - (B+)는 제외 목록이 넓어 파일 I/O 회귀를 가릴 위험이 있다.
2. **D-2(범위):** 같은 meter를 쓰는 다른 sealer·관리 상한(HB4 `:461`, IDX-UI `:1226` 등)은 이번에 바꾸지 않았다. CI에서 아직 실패하지 않았다. 같은 처리로 맞출지는 root가 정한다.
3. **D-3(제품 위험):** 느린 디스크에서 sealer의 root 안 commit이 QUEUE_DROP을 만드는 위험의 소유 단위와 기한(G-P17, G04-F3-HOLD 설계 중 어디로 묶을지)

## 5. 미검증

- 원격 CI(이 후보로 CI 실패가 사라지는지는 CI에서만 확인된다)
- 3.11, Windows runner 디스크, 백신 검사 지연, CRLF 체크아웃(이 시험은 저장소 파일 bytes를 읽지 않는다)
- N2~N4가 CI 3.6초에 얼마나 기여했는지(새 기록이 다음 실패에서 보여 준다)
- 정리: scratchpad 사본(`cit/`)은 이 보고 뒤 지운다. 기록·junit은 `runs/`에 남긴다.
