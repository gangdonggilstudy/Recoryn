REVIEW_READY: X1-TICK-FIX r2. 시험만 바뀜(S9 삭제 대기 sentinel + 호출 순서 spy), 후보 16/16(LF×2, CRLF×1), 변이 XT1~XT11 11/11 KILLED. main.py는 r1과 같다(`03105b52…`). 자기 최종 승인 아님

# X1-TICK-FIX r2 작성자 보고(root r37 보충 (b))

- 작성자: rcy-claude-p8(w5:p8). 발견별 처리는 `r2/response.md`에 있다.
- 사례 문서: `r2/case-space.md` = `r2/candidate/docs/testing/gs-p01-x1-tick-cases.md` `0273bf2586334f3c…`
- 시험: `r2/candidate/tests/ui/test_x1_tick_isolation_ui.py` `1871ed6f0ced86e0…`(16행)
- main.py: `03105b52…`(r1과 같음)

## 게이트

| 항목 | 결과 | 기록 |
|---|---|---|
| 후보 LF(2b8275a + main.py + r2 시험) | 16/16 ×2 | `runs/r2-cand-lf-2`, `r2-cand-lf-3` |
| 후보 CRLF(autocrlf=true archive + CRLF 후보, src .py 87/87 CRLF) | 16/16 | `runs/r2-cand-crlf` |
| BASE(2b8275a) | 16 FAIL / 0 PASS. r1과 다른 행은 X1-C-S·X1-C-D뿐이며, 순서 단언 하나만 거짓이다(BASE는 AI tick이 먼저) | `runs/r2-base-lf` |
| 변이 | XT11 15행, XT1 15, XT2 7, XT3 9, XT4 9, XT5 9, XT6 7, XT7 2, XT8 2, XT9 2, XT10 1. **11/11 KILLED**. 복원 hash는 후보와 같다 | `runs/r2-mut-XT*` |
| 정적 | 시험 ruff check·format PASS. main.py가 같아 r1 정적 결과(mypy 100 files 0)를 그대로 쓴다 | — |

참고: `r2-cand-lf-1`은 순서 spy를 넣기 전의 중간본(`ead9ac96…`)으로 돌린 것이다(16/16). 그 중간본에서 XT11은 1행(XO)만 검출했다. spy를 넣은 최종본에서는 15행이 됐다.

## 미검증·잔여

- 관련 tests/ui 회귀는 r1 값이다(CRLF 3326/3326, LF 3325/3326, 비결정 1건). 제품이 바뀌지 않아 다시 돌리지 않았다.
- HEAVY a11y는 root에 요청했고 결과는 받지 않았다.
- XT10(미터 순서)은 여전히 XO 1행만 검출한다. 미터는 spy 대상에 넣지 않았다. 검토 범위 밖이다.
- 정리: `r2/run/` 사본(base-lf, cand-lf, cand-crlf, mut)은 이 보고 뒤 지운다. 기록과 junit은 남긴다.
