
### r2 실행 결과(root r37 보충, 작성자 실행)

- **바뀐 것:** 시험 파일만 바뀌었다(`tests/ui/test_x1_tick_isolation_ui.py` `1871ed6f…`, 생성기 `r2/work/make_test.py`, 꼬리 `r2/work/test_tail.py`). sentinel tick 함수 `marked_tick`은 rig의 `tick(sentinels=True)` 결과를 그대로 두고 S9 표지와 순서 spy를 더한다. 수집은 16행으로 같다. main.py는 r1과 같다(`03105b52…`).
- **사본:** `r2/run/base-lf`(2b8275a LF archive + r2 시험), `r2/run/cand-lf`(+ 후보 main.py), `r2/run/cand-crlf`(autocrlf=true archive + CRLF 후보, src .py 87/87 CRLF), `r2/run/mut`(변이 전용).
- **후보:** LF `r2-cand-lf-2·3` 각 16/16, CRLF `r2-cand-crlf` 16/16. 시험 ruff check·format PASS.
- **BASE(`r2-base-lf`, 2b8275a):** 16 FAIL / 0 PASS. r1(14 FAIL / 2 PASS)과 달라진 행은 X1-C-S·X1-C-D 두 개뿐이다. 실패 항목은 `{'S9 before the AI tick': False}` 하나다. BASE의 `_tick`은 `ai_bridge.tick()`(1447행)을 삭제 대기 구간(1483행)보다 먼저 부르므로 C-R4 순서를 어긴다. 나머지 14행은 r1과 같은 행이 FAIL이다.
- **변이(`r2/work/mutants_x1.py`, XT11 추가):** **11/11 KILLED**.

  | 변이 | 실패 행 수 | 비고 |
  |---|---:|---|
  | XT11 | 15 | sentinel 행 전부(TIMER 제외). r1 시험은 XT11 = 검토 MR4를 0행 검출했다 |
  | XT1 | 15 | r1은 XO 1행. 순서 spy로 늘었다 |
  | XT2 | 7 | |
  | XT3 | 9 | |
  | XT4 | 9 | |
  | XT5 | 9 | |
  | XT6 | 7 | |
  | XT7 | 2 | |
  | XT8 | 2 | |
  | XT9 | 2 | |
  | XT10 | 1 | XO. 미터 순서는 spy 대상이 아니라 r1과 같다 |

  복원 hash는 후보 `03105b52…`와 같다.
- **회귀:** 제품이 바뀌지 않아 관련 모듈 회귀는 r1 값을 그대로 쓴다. 바뀐 시험 모듈은 위 후보 실행으로 확인했다.
