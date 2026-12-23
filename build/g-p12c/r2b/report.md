REVIEW_READY: G-P12c r2b(decisions-r4). 시험만 고쳤다(`test_g12c_tick_row`에 GS-P01b 선택 읽기 완료 대기 1곳, +3줄). 제품 content.py는 r2 `3cd3ef3e…`와 같다. tick 행 stack LF 20/20·CRLF, 순서 고정 probe에서 r2 FAIL / r2b PASS, 모듈 47/47 LF·CRLF, BASE 39F/8P(r2와 행별 동일), MG-A·B·Q4 재실행 6회 모두 순서 의존 0. 자기 최종 승인 아님

# G-P12c r2b 작성자 보고(rcy-claude-p8)

- **입력:** 판정 `build/g-p12c/decisions-r4.json` `85487a3d…`, r2 보고 `build/g-p12c/r2/report.md` `c452e59e…`(HEAVY와 T 행 순서 의존 발견).
- **검토:** pB R2가 r2와 r2b 차이를 함께 본다(decisions-r4).

## 산출(`build/g-p12c/r2b/`)

| 파일 | sha256 | 비고 |
|---|---|---|
| `candidate/tests/ui/test_content_deletion_slots_ui.py` | `4845e885e12f5d27ee6870d08307ccd49e6e881754b86b7d2f760775921c20e6` | r2 `e8dc2ad4…` 대비 +3/−0. 적용기 `work/apply_test_r2b.py` |
| `candidate/docs/testing/g12-basis-a11y-cases.md` | `ef66b9339888ed573a5b5b5793e9e3a321ad392ddbfa9dcfe7061efd7634f90c` | r2 `e10062a0…` 대비 T oracle의 r2b 항목, 주의 문단 정정, 변이 표 재실행 기록, r2b 결과 절. 절 앞 bytes = BASE(`ee12eee6…`)를 단언한다. 적용기 `work/apply_doc_r2b.py` |
| `r2-to-r2b.diff` | `57feb12e…` | 시험·문서 차이 |
| 제품 content.py | `3cd3ef3e…` | r2와 같다(r2b 후보에 두지 않음). main.py `89feac97…`도 그대로다 |

**바뀐 줄(시험):** `test_g12c_tick_row`의 C1 경로다. `rig.select("s")`·`rig.tick()` 뒤, 결함을 넣기 전에 다음 줄을 넣었다. C3 경로는 그대로다.

```python
assert pump(rig.app, lambda: selection_idle(rig.window))
```

## 게이트(모두 이 세션 실행, 기록 `runs/`)

| 항목 | 결과 | 기록 |
|---|---|---|
| tick 3행 stack LF 반복 | 20회 모두 3/3 | `t-rows-lf-1~20` |
| tick 3행 CRLF | 3/3 | `t-rows-crlf` |
| **순서 고정 probe** `work/probe_slow_reader.py` `96b33c7f…`: 선택 읽기가 "결함 뒤 첫 tick" 신호를 최대 3초 기다리고, 그 tick은 읽기가 끝난 뒤 시작한다 | **r2 시험: C1-INTENT-T·C1-HISTORY-T FAIL. r2b 시험: 3/3 PASS** | `probe-order-r2`, `probe-order-r2b` |
| 모듈 전체 LF·CRLF | 47/47, 47/47 | `cand-lf`, `cand-crlf` |
| BASE(stack + BASE content + r2b 시험) | 39 FAIL / 8 PASS, r2 `base-lf-1`과 행별로 같다 | `base` |
| MG-A·MG-B·MG-Q4 각 2회(r2 하네스 `../r2/work/heavy_mutants.py`) | 7·3·14행, 모두 KILLED, C1-*-T 실패 0. 실패 행은 HEAVY r2 실측에서 C1-HISTORY-T만 뺀 집합과 같다. RESTORE hash는 후보와 같다 | `mut-MG-*-1·2` |
| 정적 | 시험 ruff check·format PASS | — |

- **probe 경위:** 처음 쓴 지연 probe(모든 읽기를 0.3초, 다음엔 2초 늦춤)는 r2와 r2b를 가르지 못했다. 읽기가 행이 끝난 뒤(창 닫기 때)에 끝나서 결과에 닿지 않았기 때문이다. 결함은 읽기가 "결함 뒤, 다음 tick 전"에 끝날 때만 생긴다. 그래서 사건 순서로 고정한 probe로 바꿨고, 그것으로 판별을 확인했다(`probe-slow-*`·`probe-slow2-*` 기록도 남겼다).
- **tree:** main e76cf56 + X1 r2 3 + GS-P01b r3c 4 + G-P12c r2 content + r2b 시험·문서(`work/build_trees.sh lf|crlf r2b`, BASE는 `base base-test`).

## 미검증·잔여

- a11y 1,254는 r2 HEAVY에서 통과했다. r2b는 G-P12c 시험 파일만 바꿨고, `tests/ui/test_basis_a11y_ui.py`가 이 시험 모듈을 참조하는 곳은 0이다(grep 확인). 그래서 다시 돌리지 않았다.
- r2의 잔여(OBS-G12C-R2-1·2·3)는 그대로다(`build/g-p12c/r2/response.md`).
- 정리: `run/` 사본은 이 보고 뒤 지운다.
- 다음 할 일: 이 r2b 위에서 GS-P01c 재적층 회귀(멈춘 reg-lf)를 다시 돌리고 GS-P01c를 이어 간다.
