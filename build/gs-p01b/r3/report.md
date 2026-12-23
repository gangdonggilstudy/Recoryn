REVIEW_READY: GS-P01b r3(r3b 포함). 94행 후보 PASS(LF×3, CRLF×1), 필수 9 + M22 KILLED. 제품 main.py는 r2와 같다(`89feac97…`). 자기 최종 승인 아님

# GS-P01b r3 작성자 보고(root r37, decisions-r4)

- 작성자: rcy-claude-p8(w5:p8). 시험 변경과 하위 에이전트 실행 결과는 이 세션이 다시 실행해 확인했다(아래 "직접 확인").
- 발견별 처리는 `r3/response.md`에 있다. 사례 문서는 `r3/case-space.md` = `r3/candidate/docs/testing/gs-p01b-safe-reads-cases.md` `07117f9cbeec60b9…`다.

## 게이트

| 항목 | 결과 | 기록 |
|---|---|---|
| 후보 LF(2b8275a + X1 후보 3 + main.py + r3 시험 2) | 94/94 ×2 | `runs/sa3-cand-lf-1·2` |
| 후보 CRLF | 94/94 | `runs/sa3-cand-crlf-1` |
| 바뀐 `test_track_health_ui.py` | LF 43/43, CRLF 43/43 | `runs/sa3-th-lf`, `sa3-th-crlf` |
| 직접 확인: 새 모듈 + track_health(LF) | 137/137 | `runs/r3-cand-lf` |
| 표본(track_health·recovery·operation_busy·x1_tick_isolation·새 모듈) | 207/207 | `runs/sa3-cand-sample` |
| BASE 94행 | 68 FAIL / 26 PASS, §5 예상과 일치. 기존 93행은 r2와 행별로 같다 | `runs/sa3-base-1` |
| 문서 ID 집합 = 수집 ID 집합 | 94 = 94 | `runs/r3-cand-lf.xml` 대조 |
| 필수 변이(직접 실행) | MC-1 3, MC-2 7, M3 28, M4 10, M5 4, M8 5, M10 28, M11 4, M15 1행. 모두 KILLED | `runs/r3-mut-*`, `r3/work/measured-r3.json` `8575e375…` |
| M22(GPB-R1-01) | KILLED, Q10 1행 | `runs/r3-mut-M22`(하위 에이전트 `sa3-mut-M22`와 같음) |
| 정적 | 두 시험 ruff check·format PASS. main.py는 r2와 bytes가 같아 r2 정적 결과(ruff·format·mypy 100 files)를 그대로 쓴다 | — |

## 바뀐 점 요약

1. Q10 행을 더해 94행이 됐다. M22가 동치가 아님을 이 행이 보인다.
2. Q1S는 실제 손상(`chunks.descriptor` = `{`)을 쓴다. D 표기는 E 변형이다.
3. GD-27 대기 뒤에 성공 단언을 넣었다.
4. r3b: R4 주입을 main.py 호출 지점 `ai_bridge.selection`으로 옮겼다. G-P12c(content.py 내부 경계) 뒤에도 R4가 유지되도록 하려는 것이다. 공개 순서는 X1 → GS-P01b → G-P12c다.
5. 문서 반영: decisions-r3·r4 hash, DEF-GS01-15a, DEF-GS01-R9S, C-R1d 부작용, C-R6 OBS1 예외, 변이 열 "계약 표기 / 실측", r2 §8의 미래형 문장을 사실로 고침.

## 하네스 보정

`work/mutants_b2.py`는 지워진 `run/base2-lf`의 status.py를 원본으로 읽는다. r3에서는 경로 한 줄만 `r3/work/status-2b8275a.py`(`git show 2b8275a:src/recoryn/app/status.py`, hash 고정 `6987c7a5…`)로 바꾼 `r3/work/mutants_b3.py`를 썼다. 변이 정의는 같고 CHECK 17/17 ok다. 거부 tree에 `r3/candidate`를 더했다.

## 미검증·잔여

- G-P12c 적용 tree에서 R4를 실행하지 않았다(추론: 주입이 content.load보다 앞이다).
- 선택 변이 M17~M21·M23·M24는 r3에서 다시 돌리지 않았다.
- 관련 28 모듈 회귀는 r2 값(LF·CRLF 각 3419/3419)이다. r3에서는 표본만 다시 돌렸다.
- HEAVY a11y는 root 큐에 있고 결과는 받지 않았다.
- 알려진 S3 잔여: DEF-GS01-15a, DEF-GS01-R9S, C-R1d 부작용(§7).
- 정리: 하위 에이전트 사본은 지웠다. 이 세션의 `r3/run/`(cand-lf, mut)은 보고 뒤 지운다. 남기는 것은 기록과 junit이다.
