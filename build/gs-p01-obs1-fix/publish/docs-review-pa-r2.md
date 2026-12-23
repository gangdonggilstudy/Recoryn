**ACCEPTABLE — GS-P01-OBS1-FIX-PUBLISH-DOCS-R2 / OPEN S0 0 · S1 0 · S2 0 · S3 0. PBD-01 CLOSED, PBD-02 CLOSED.** 새 공개 후보 `2b8275a4`가 r1 후보 `6a69f8c`와 다른 것은 문서 2개의 머리말·상태·알려진 잔여 문장뿐이다. 코드·시험 blob id는 r1과 같다. 고친 문장은 원 재현 보고, R2 보고, probe S5 증거와 맞는다. 자기 최종 승인 0.

## 0. 검토 정보

| 항목 | 내용 |
|---|---|
| 배정 | GS-P01-OBS1-FIX-PUBLISH-DOCS-R2(root 배정 r28) |
| 검토자 | rcy-claude-pa(w5:pA). 이 단위의 R1 코드 검토자다. 작성자(p8), 공개 문서 R1 검토자(pB), R2 검토자(root 하위 에이전트), 머리말 작성자(root)가 아니다. D06 예외(같은 모델 Claude) |
| 대상 | 공개 후보 commit `2b8275a46e92039b36b14e98f0fac2970866df61`(parent `ddbb909`, task/gs-p01-obs1-fix-publish-r2) |
| 대조 | r1 후보 `6a69f8ce3e5c…`(CI success3), pB 문서 검토 `docs-review-pb-r1.md`(`42c50e20…`)<br>원 재현 `build/gs-p01-obs1/report.md` 1·18~23행<br>R2 `review-root-r2/report.md` 44행과 `evidence/probe-s5-r2-lf.json`<br>사례 r2c `build/gs-p01-obs1-fix/r2/candidate/docs/testing/gs-p01-obs1-cases.r2c.md` |
| 방법 | git 읽기(`diff`, `rev-parse`, `show`, `cat-file`, `interpret-trailers`)와 파일·증거 대조뿐이다. 시험 실행 0, Git 쓰기 0 |

## 1. r1 → r2 차이와 bytes 동일성

- `git diff --stat 6a69f8c 2b8275a4`의 결과는 2 files, +5/−5다.
  - `docs/reviews/gs-p01-obs1-fix-review.md`: 머리말 3행, 21~22행, 27행
  - `docs/testing/gs-p01-obs1-cases.md`: 상태 3행, 알려진 잔여 58행
- **코드·시험:** `git diff --quiet 6a69f8c 2b8275a4 -- src tests`가 0을 냈다. blob id도 같다.
  - `src/recoryn/ui/main.py` `c3c703d9…`(r1 = r2)
  - `tests/ui/test_operation_busy_ui.py` `97a6f05c…`(r1 = r2)
  - 그래서 r1의 원격 CI success 3과 R1·R2 코드 검토 결론이 그대로 적용된다.
- **tree 범위:** `git diff --name-status ddbb909 2b8275a4`는 정확히 4파일이다. 추가 3(검토 문서, 사례 문서, 시험), 수정 1(main.py).
- **문서 bytes:**
  - 사례 문서 blob의 LF sha256은 `124d588a…`다. r2c 출처 파일과 같고, 검토 문서 머리말에 적힌 "사례 문서(r2c) LF SHA256"과도 같다.
  - 네 파일 모두 CR 0이다.
- **R1·R2 원문 보존:** 공개 검토 문서 안에 R1 원 파일(`8b2d7229…`)과 R2 원 파일(`38f7a19b…`)이 각각 정확히 1회 바이트 그대로 들어 있다. R2는 문서 끝에 있다. diff hunk도 머리말 부분뿐이다.
- **commit 메시지:**
  - 본문이 r1 후보와 바이트까지 같다. pB R1이 사실·귀속 0을 확인한 메시지다.
  - 헤더는 tree·parent·author·committer뿐이다.
  - `git interpret-trailers --parse` 출력은 0바이트다.

## 2. 발견 판정

| ID | 원 지적(pB R1) | r2 반영 | 판정 |
|---|---|---|---|
| PBD-01 | 머리말이 "인위적 주입 없이 실제 잔여만으로 BASE, fb6c500, 4d7b297에서 모두 재현(10/10)"이라고 적어 원 보고보다 넓었다 | "주입 2행(Q6-STOP·Q6-CLOSE, BASE·fb6c500·4d7b297 사본)과 주입 없는 실제 `deletion-journal/.tmp-` 잔여 2행(REAL-IDLE·REAL-REC, fb6c500·4d7b297 사본)으로 재현됐다(실행 10회 모두 재현)" | **CLOSED** |
| PBD-02 | r2b 58행과 머리말이 "두 문구가 다음 시작 전까지 남는다"고 단정했다(관측 밖). 치유 뒤 관측이 빠져 있었다 | 아래 참조 | **CLOSED** |

**PBD-01 근거.** 원 재현 보고 표(18~23행)와 맞는다.
- 주입 행 Q6-STOP·Q6-CLOSE는 `tree`(BASE)·fb6c500·qtimer(=4d7b297) 사본 3곳에서 돌았다. 2 × 3 = 6회다.
- 실제 잔여 행 REAL-IDLE·REAL-REC는 fb6c500·qtimer 2곳에서 돌았다. 2 × 2 = 4회다.
- 합계 10회이고, 사본 귀속이 정확하다. pB 권고 문구와도 같다.

**PBD-02 근거.** r2c 58행이 서술을 관측과 추론으로 나눴다.
- **관측:** 정지 클릭 직후의 표시와 치유 뒤의 상태다. probe S5(`probe-s5-r2-lf.json`)의 사실과 한 항목씩 맞는다.
  - 클릭 직후: `busy` False, `mode` STOPPING, `ack_pending` True, warning "작업 실패: OPERATION_FAILED_MEDIA_PRESERVED…", indicator "종료 확인 대기 · 일부 원본 보존"
  - 치유 뒤: controls record True·stop False, `db_after_heal` FINALIZED, `first_close_done` True
  - R2 44행 "치유 뒤에는 IDLE·FINALIZED로 돌아오고 닫기는 1회"와도 같다.
- **추론:** 치유 뒤 두 문구의 지속은 "[정적 추론, 미관측] … 남을 수 있다"로 표시했다. probe에는 치유 뒤 문구 필드가 없다. 그러므로 미관측 표시가 맞다.
- **머리말 괄호:** "정지 클릭 직후 '작업 실패' 문구가 표시됨. 치유 뒤에는 IDLE·FINALIZED로 돌아오고 닫기는 1회"로 같은 수준에 맞췄다.

## 3. 관찰(OPEN 아님)

- pB R1의 관찰(머리말 "RV1-01~05는 모두 CLOSED"에 "(RV1-05는 단위 수준)" 덧붙이기 권고)은 반영되지 않았다. 바로 아래에 R2 원문이 바이트 그대로 실려 있어 사실 오인 위험이 낮다. 그래서 발견으로 세지 않는다.

## 4. 미검증·한계와 쓰기 범위

- 시험과 probe는 실행하지 않았다. r2 후보 commit의 원격 CI 결과는 보지 않았다. 코드·시험 bytes가 r1과 같다는 것까지만 확인했다.
- `ddbb909` 이후 main이 움직였는지는 확인하지 않았다. 대상 commit의 parent만 확인했다.
- **쓰기 범위:** 이 파일 하나뿐이다. Git, 공유 src/tests/docs, 공개 후보 파일, 배정표, 자동 메모리에는 쓰지 않았다.
