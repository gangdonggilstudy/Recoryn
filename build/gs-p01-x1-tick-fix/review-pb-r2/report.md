**ACCEPTABLE — OPEN: S0 0 / S1 0 / S2 0 / S3 0. X1R-PB-01·02 CLOSED.**
- `main.py`는 r1과 bytes가 같다(`03105b52…`, `cmp` 동일).
- r2 시험 16행은 BASE 2b8275a와 현재 main e76cf56 위에서 LF·CRLF 모두 16/16이다.
- r1에서 작성자 시험을 통과하던 변이 MR4(삭제 대기 구간을 AI tick 뒤로)를 이제 15행이 잡는다.

X1-TICK-FIX r2 비작성자 재확인이다(root 배정 r46 (1)).
- **검토자:** rcy-claude-pb(w5:pB). 작성자 rcy-claude-p8이 아니다. D06 예외이고 자기 최종 승인은 0이다.
- **하위 에이전트·Workflow:** 0개다.

## 고정 입력

| 입력 | sha256 |
|---|---|
| 작성자 보고 `r2/report.md` | `be9c87c3…`(REVIEW_READY) |
| 응답 `r2/response.md` | (발견별 처리, 읽음) |
| 후보 `src/recoryn/ui/main.py` | `03105b52…`(r1 `candidate/`와 `cmp` 동일) |
| 후보 `tests/ui/test_x1_tick_isolation_ui.py` | `1871ed6f…` |
| 후보 사례 문서 = `r2/case-space.md` | `0273bf25…`(`cmp` 동일) |
| 내 r1 검토 | `review-pb-r1/report.md` `48d05b1d…` |

## 1. X1R-PB-01(S3) → CLOSED

**시험 diff(r1 → r2) 원문 확인.**
- 새 `marked_tick`이 기존 `rig.tick(sentinels=True)`를 감싼다. 그 tick 동안만 확인 전 삭제 대기 항목 1개(`_pending_unconfirmed=True`, count만 읽는 분기)를 넣고 `deletion_status`에 표지를 둔다.
- `_tick`을 감싼 wrapper의 `finally`에서 `deletion_status`를 읽는다. 즉 `_tick` 직후, rig의 processEvents 전이다.
- 바뀐 값이면 손 리터럴 `"삭제 이력 확인 불가 · 마지막으로 확인한 목록을 확인 전 상태로 보여줍니다. "`가 들어 있는지 단언한다.
- 순서 spy가 `_show_pending_deletions`와 `ai_bridge.tick`을 감싼다. 감싼 함수는 label만 남기고 실제 코드를 부르며, 끝나면 원 속성을 복원한다. `order[:2] == ["pending", "ai_tick"]`을 `ALL_SECTIONS`의 새 키 두 개로 단언한다.
- monkeypatch된 `ai_bridge.tick`(실패 주입 행)도 spy가 그 위를 감싸고 복원하므로 행의 주입이 유지된다.
- r1 제안(S9 표지, processEvents 전 읽기, 순서 고정, XT11 추가)과 맞는다.

**실행**(내 실행기. `git archive` blob 대조, 고정 LF overlay, 정확 16 node, `-I -B`, offscreen, `-W error::ResourceWarning`, 소켓 차단, 각 1회, retry 0).

| 실행 | tree | 결과 | wall(s) |
|---|---|---|---:|
| base-2b8275a-lf | 2b8275a + r2 시험만 | **16 FAIL** | 41.0 |
| cand-2b8275a-lf / crlf | 2b8275a + r2 3파일 | 16/16 / 16/16 | 39.8 / 40.6 |
| cand-e76cf56-lf / crlf | **e76cf56(현재 main)** + r2 3파일 | 16/16 / 16/16 | 40.0 / 39.9 |

BASE의 실패 위치: 잔여 4행은 tick 예외(503행), C-S·C-D는 sections 단언(514행), XO는 536행, TICK-*는 557행, CHUNKS-*는 584행, TIMER는 605행이다.
- C-S·C-D는 r1에서 BASE PASS였고 r2에서 FAIL로 바뀐 두 행이다. 원인은 BASE `_tick`이 AI tick을 삭제 대기보다 먼저 부르는 것이고, 순서 키 하나만 거짓이다. 작성자 서술과 같다.

**변이**(r1에서 쓴 내 정의를 그대로 r2 시험에 적용. 2b8275a + r2 후보, 16 node).

| 변이 | r1 시험(작성자 16) | r2 시험 | 실패 위치 |
|---|---|---|---|
| MR1 순서 되돌림 | 1 FAIL | **15 FAIL** | sections(514·536·560·587) |
| MR2 AI tick 격리 제거 | 7 | **7** | — |
| MR3 chunks 격리 제거 | 9 | **9** | — |
| **MR4 삭제 대기를 AI tick 뒤로** | **0(생존)** | **15 FAIL** | sections의 S9 순서(514 6, 536 1, 560 4, 587 4) |
| MR5 격리를 `except Exception`으로 | 1 | **1** | 535(XO `RuntimeError` 기대) |

- MR4 15행은 작성자 XT11 결과(15)와 같다. TIMER 행은 sentinel을 쓰지 않으므로 빠지는 것이 맞다.

## 2. X1R-PB-02(S3) → CLOSED

사례 문서 diff(r1 → r2):
- 3행 상태: r2와 내 r1 검토(`48d05b1d…`) 반영으로 바꿨다.
- 9행 BASE: 공개 BASE 2b8275a를 적었다. r1의 6a69f8c와는 docs만 다르므로 행 번호가 유효하다고 밝혔다(내 r1 확인과 같음).
- 회귀 줄: 실제 결과(CRLF 3326/3326, LF 3325/3326, 비결정 1건)를 적었다.
- HEAVY 줄: "root에 요청했고 결과 미수신"으로 바꿨다.
- 행 표: X1-C-S·C-D의 BASE 예상을 r2 FAIL로 바꾸고 이유를 적었다.
- §5에 XT11을 더했고, r2 실행 결과 절을 더했다.

미래형과 작성 시점 서술은 남지 않았다.

## 3. 관찰(발견으로 세지 않음)

- **XT10:** 미터 구간 순서는 여전히 XO 1행만 검출한다. 미터가 spy 대상이 아니기 때문이다. 작성자가 범위 밖으로 밝혔다. C-R4의 미터 순서는 XO 행이 고정한다.
- **HEAVY a11y(1254):** 결과는 아직 없다. root 소관이다.
- **e76cf56 결합:** e76cf56(main)은 2b8275a 대비 G1U r3·GS-P01a·CODEC을 더한 tree다. 그 위에서도 r2 16행이 LF·CRLF로 통과했다.

## 4. 기록

- **도구:** `prepare.py` `0ecf39d3…`, `runner.py` `04dd3ba9…`
- **보존:** 실행별 `phases.jsonl`·`results.xml`·`audit.json`·`spec.json`·`overlay.json`
- **정리:** 사본 tree와 TEMP(`recoryn-pb-x1r2`)는 지웠다.
- **메모리:** 시작 때 RAM 8.8 GB, 커밋 8.1 GB였다. 실행기 gate는 RAM 8·커밋 3이다. 동시 시험 프로세스는 1개다.
- **쓰기 범위:** 이 폴더와 C: TEMP뿐이다. Git, 공유 src/tests/docs, 작성자 산출, 배정표, 자동 메모리에는 쓰지 않았다.
