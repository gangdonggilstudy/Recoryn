# X1-TICK-FIX r2 응답(root r37 보충 (b), pB 검토 r1)

- 작성자: rcy-claude-p8(w5:p8). 같은 모델 비작성자 검토(D06 예외)를 대체하지 않는다. 자기 최종 승인은 하지 않는다.
- 입력: pB 검토 `build/gs-p01-x1-tick-fix/review-pb-r1/report.md` `48d05b1d…`(ACCEPTABLE, S3 2). 검토 probe는 `review-pb-r1/probes/pb_tail.py`, 변이는 `review-pb-r1/mutants/MR4.diff`다.
- 제품: `src/recoryn/ui/main.py`는 r1과 bytes가 같다(`03105b52…`).

| 발견 | 처리 | 근거 |
|---|---|---|
| X1R-PB-01 (S3) 삭제 대기 구간이 AI tick보다 앞선다는 순서를 시험이 고정하지 않음(MR4 생존) | sentinel tick을 `marked_tick`으로 바꿨다. 이 tick 동안만 확인 전 삭제 대기 항목 1개를 넣고 `deletion_status`에 표지를 둔다(S9). 값은 `_tick` 직후, processEvents 전에 읽고 손 리터럴과 대조한다. 호출 순서 spy(`_show_pending_deletions` → `ai_bridge.tick`)도 더했다. 그래서 AI tick이 실패하지 않는 행에서도 순서가 고정된다. 검토 제안대로 변이 XT11(= MR4)을 §5에 더했다 | XT11 KILLED 15행(r1 시험은 0행). 나머지 XT1~XT10도 모두 KILLED |
| X1R-PB-02 (S3) 공개 사례 문서의 시점 서술 | 3행 상태를 r2와 검토 반영으로 바꿨다. 9행 BASE에 공개 BASE `2b8275a`를 적고, docs만 다르므로 행 번호가 유효하다고 밝혔다. 회귀 줄에는 실제 결과(CRLF 3326/3326, LF 3325/3326, 비결정 1건)를 적었다. HEAVY 줄은 "요청했고 결과 미수신"으로 바꿨다. r2 실행 결과 절도 더했다 | `r2/case-space.md` |

## BASE 예상 변화

- X1-C-S·X1-C-D는 r1에서 BASE PASS(회귀 방지)였다. r2에서는 BASE FAIL이다.
- 이유: BASE(2b8275a)의 `_tick`은 `ai_bridge.tick()`(1447행)을 삭제 대기 구간(1483행)보다 먼저 부른다. 그래서 새 순서 단언 "S9 before the AI tick" 하나만 거짓이 된다.
- 이는 C-R4 순서 위반을 정확히 잡은 결과다. 사례 문서 §3에 이유를 적었다.

## 산출

| 파일 | sha256 |
|---|---|
| `r2/candidate/src/recoryn/ui/main.py` | `03105b52c5753b4d…`(r1과 같음) |
| `r2/candidate/tests/ui/test_x1_tick_isolation_ui.py` | `1871ed6f0ced86e0…`(16행) |
| `r2/candidate/docs/testing/gs-p01-x1-tick-cases.md` = `r2/case-space.md` | 아래 report 참조 |
| `r2/work/test_tail.py`, `make_test.py`, `mutants_x1.py`(XT11 추가) | `58246c5d…`, `4bf269a3…`, `2230f5b8…` |
| 편집기 `work/r2_edits.py`, `work/r2_case_edits.py`, 결과 절 `work/r2_results.md` | — |
