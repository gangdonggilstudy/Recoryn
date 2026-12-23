# G-P12c r2b 체크포인트(rcy-claude-p8, decisions-r4)

## 갱신 1(완료, REVIEW_READY)

- 시험 `4845e885…`: tick 행 C1 경로에 selection_idle 대기를 넣었다(+3).
- 문서 `ef66b933…`. 제품은 r2 그대로다.
- 실행 결과:
  - tick 3행 LF: 20/20
  - tick 3행 CRLF: 3/3
  - 순서 고정 probe: r2 FAIL 2 / r2b PASS 3
  - 모듈 LF·CRLF: 47/47
  - BASE: 39F/8P(r2와 같음)
  - MG-A·B·Q4 2회씩: 7·3·14행, C1-T 0
- `run/` 사본은 지웠다.
- 다음: GS-P01c 재적층을 r2b 위에서 재개한다.
