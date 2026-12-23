**ACCEPTABLE — OPEN: S0 0 / S1 0 / S2 0 / S3 6, 관찰 5. 자기 최종 승인 아님.**

- **결론:** 제품 변경(main.py)은 계약 단위 c(C-O1~C-O9)와 판정 GD-08a·09a·10a·11a를 정확히 구현하고, 녹음·저장 경로는 바꾸지 않는다.
- **공개 stack 재현:** 공개 stack에서 70행과 BASE 70 FAIL을 독립 재현했고, 필수 변이 표본 5개가 모두 계약 검출 행을 덮는다.
- **열린 발견:** 6건은 모두 시험·사례 문서 쪽이다.
- **root 판단 요청:** GSC-R1-01을 계약 C-O3 관측 누락으로 보면 S2다.

# GS-P01c 비작성자 검토 R1(root r60)

- **검토자:** rcy-claude-pa(w5:pA). 작성자는 rcy-claude-p8이고, 나는 작성자가 아니다. 같은 모델이므로 D06 예외이고, 인간 전문가나 실장비를 대체하지 않는다.
- **하위 에이전트:** 1개를 썼다(사례 문서·시험 대조, 읽기 전용, 보조 산출 `doc-audit/audit-c*.json`). 하네스가 하위 에이전트의 .md 쓰기를 막아 결과를 메시지로 받았다. 그 결론은 내가 원문 행과 실행으로 다시 확인한 것만 넣었다(§4).
- **Workflow:** 0
- **Git 쓰기:** 0
- **무거운 실행:** 0. 작성자 HEAVY는 기록만 읽었다.

## 고정 입력

| 입력 | sha256 |
|---|---|
| 작성자 보고 `build/gs-p01c/report.md` | `0b436ef1d76a7920…` |
| 후보 `candidate/src/recoryn/ui/main.py` | `d6e301c6348c9fed…` |
| 후보 `candidate/tests/ui/test_gsp01c_warning_slot_ui.py` | `2b8c4ef389e09f66…` |
| 후보 `candidate/docs/testing/gs-p01c-warning-slot-cases.md`(= `case-space.md`, `cmp` 같음) | `6ff979b472641378…` |
| 계약 `build/gs-p01-contract/r4/contract.md` / `cases.md` | `cc36dc48…` / `4df90e70…`(하위 대조 표기) |
| 판정 decisions-r1 / r2 / r3 | `512c4d51…` / `cc12dc1f…` / `13c77de6…` |
| 공개 main `8e4e533`의 `src/recoryn/ui/main.py` | `89feac975da6085f…` = 작성자 BASE "b main.py"와 같다 |
| G-P12c `dbff6b4` | 8e4e533의 자식. content.py·시험·문서 4파일만 바꾼다. archive 490파일 |

**공개 stack = `git archive dbff6b4` + 후보 3파일**(`tools/run.py`, raw blob, OS TEMP, 실행 1회, retry 0).

## 1. 제품 diff(`main-diff.patch`, 공개 main.py 대비 76줄)

| 조항 | 후보 구현(행은 후보 main.py) | 판단 |
|---|---|---|
| C-O1 | `operation_status = QLabel("")`, 줄바꿈, 접근성 이름 `작업 결과`(329-333). failure의 실패 문구는 alive guard 뒤에 `_announce`로 쓴다(522-529) | 맞음 |
| C-O2 | `_announce`의 기존 guard(`_alert_text is not None and warning.text() == _alert_text`)는 그대로다 | 맞음 |
| C-O3 | 삭제 실패 분기에서 `_closing_requested`가 아니면 `_adopt_pending(start, snapshot)` → `refresh_sessions()`(`fresh_history` 인자 없음)를 한다(1184-1196) | 맞음 |
| C-O4 | `_deletion_failure_code`는 두 code를 `type(error) is kind and error.args == (closed,)`로 정확 일치시킨다. 그 밖은 Task 규칙 ①~③을 쓴다. 8e4e533 `tasks.py:69-84`와 같은 클래스(같은 import 경로)·같은 순서다 | 맞음(관찰 O-4) |
| C-O4b | α-M: worker가 `except Exception`을 받아 `{"failed": code}`를 돌려준다. 그 뒤 `_observe_pending()`(읽기 전용 관측)을 한다. `_delete_result`가 실패 문구를 `_announce`한 뒤 재조회한다 | 맞음 |
| C-O5 | DEVICES·`_show_refusal`·RECOVERED·FINALIZED(조건식 2변형 + 기존 1)·EXPORTED → `_announce`. STARTED만 결과 영역과 warning에 직접 쓴다(GD-11a (b), I2 예외) | 맞음 |
| C-O6 | `_announce`가 guard **앞에서** 결과 영역을 쓴다(1359) | 맞음 |
| C-O7 LT-B | success에서 `done` 앞의 alive guard 안에서 결과 영역을 비운다. done이 쓰면 남고, failure·동기 거부는 교체한다 | 맞음 |
| C-O8 | 남은 `warning.setText`는 전원 알림 476·478, 시작 전제 즉시 안내 616, STARTED 637, `_announce` 내부 1362, `_alert` 1656, 닫기 즉시 안내 1664다. 모두 범위 밖이거나 계약 예외다 | 맞음 |
| C-O9 | 장치 alert 수명은 바뀌지 않았다 | 맞음 |

**녹음·저장 경로는 바뀌지 않았다.**
- 녹음 시작 callback에는 label 쓰기 1줄만 늘었다.
- 삭제 worker의 `before_delete` → `recorder.close()` → `library.delete_session(session_id)` 호출 순서와 인자는 그대로이고, `try`로만 감쌌다.
- `_retry_one` 서명과 `refresh_sessions` 경로도 그대로다.
- `operation()`을 쓰는 작업(전원, 장치, 시작, 일시정지·재개, 정지, 건강 상세 읽기, 복구, 확정, 내보내기, 삭제, 재시도, 종료)의 성공은 LT-B에 따라 결과 영역을 비운다. `refresh_sessions`는 `operation()`을 쓰지 않으므로, 삭제 결과를 쓴 직후의 재조회가 그 결과를 지우지 않는다.

## 2. 공개 stack 재현(`runs/`)

| 실행 | 결과 |
|---|---|
| `cand-lf`: GS-P01c + G-P12c 모듈 LF | **117/117**(24.2 s) |
| `cand-crlf`: 같은 두 모듈 CRLF | **117/117** |
| `cand-lf-2`: GS-P01c LF 2회째(결정성) | **70/70**. 행별 결과가 1회째와 같다 |
| `base-lf`: 공개 stack + 새 시험만(후보 main.py 없음) | **70 FAIL / 0 PASS**. junit 사유 70/70이 결과 영역(`operation_status`) 부재다(`runs/base-lf/reasons.json`) |
| `rel-lf` / `rel-crlf` | **390/390** / **390/390** |
| `static` | ruff check 0, format 0(246 files), mypy 0(100 files) |

- **`rel` 대상 모듈:** test_desktop_ui(QT-S3 포함), test_desktop_independent(:531·:691 부분 단언), test_pending_deletion_ui, test_secret_lifetime_ui, test_gsp01b_safe_reads_ui, test_x1_tick_isolation_ui, test_recovery_ui
- **L34:** 시작 때 RAM 11.8 GB, 커밋 8.2 GB. 동시 시험은 1개였다.
- **작성자 기록(읽기만, 공개 전 stack `e76cf56` + X1 r2 + GS-P01b r3c + G-P12c r2b):**
  - HEAVY `test_basis_a11y_ui` 1,254/1,254 LF(72 s)·CRLF(64 s)
  - 회귀 34 모듈 4,363/4,363 LF·CRLF
  - `restack-r46/runs/heavy-a11y-*.log`, `reg2-*.log`
  - 공개 stack에서 다시 돌리지는 않았다(HEAVY 금지).

## 3. 필수 변이 표본(5/11, 내 span, 계약 `r4/cases.md` c.4 정의 기준, `mutants/`, `tools/make_mutants.py`)

| ID | 내 주입 | 실패 행 | 계약 필수 검출 행 누락 | 작성자 실측(`restack-r46/runs/c-mut-*.xml`)과 |
|---|---|---:|---|---|
| MG10 | `_announce`에서 결과 영역 쓰기를 guard 뒤로 옮김 | 31 | 0(G05-A1 4행 포함) | 같은 집합 |
| MG11 | EXPORTED lambda를 `warning.setText` 직접 쓰기로 | 3 | 0(S1-EXPORTED-A0·A1) | 같은 집합 |
| MO-4 | guard를 `_alert_text is not None`만 남김 | 7 | 0(K4-A3 4 + K1-A3 3) | 같은 집합 |
| MO-7 | 두 code 정확 일치 loop 제거 | 8 | 0(K1-{A0..A3}-{F3,F4}) | 같은 집합 |
| R05d | NOT_FOUND 분기를 `warning.setText` 단독으로 | 2 | 0(G05-A0·A1-NOTFOUND) | 같은 집합 |

- **결과 파일:** `mutants/results.json`. 모두 KILLED이고 INVALID 0이다.
- **정의 출처:** 작성자 하네스(`work/mutants_c.py`)는 쓰지 않았다. span은 계약 정의에서 내가 따로 만들었다.
- **나머지 6개:** 하위 대조가 작성자 summary와 xml로 확인했다(11/11 KILLED, 계약 검출 행 누락 0). 이것은 기록 대조이고 재실행은 아니다.

## 4. 사례 문서·시험 대조(하위 대조를 내가 다시 확인한 것)

- **산술: 맞음.** O1 35 + LT 8 + G05 12 + S1 15 = 70이고, 계약 c.3과 같다. GD-10a +4와 R3PB-01 +1이 반영됐다.
- **ID: 맞음.**
  - 문서 §5 표 ID(70행, `grep -c`)와 시험 parametrize ID, 계약 산식 열거가 같다(하위 `audit-c.json`, ast 파싱).
  - 내 실행의 수집도 70이다.
- **손 oracle: 맞음.** 시험은 제품 상수·helper(`_REFUSALS`, `_DELETION_REASONS`, `SAFE_CODES`)를 import하지 않는다. 문구는 손 리터럴이다.
- **RV-02: 대부분 맞음.**
  - 22개 함수가 모두 행마다 새 Library와 새 창을 만들고, 행 동작 전에 `receipt()`로 READY를 단언한다(T:457-459).
  - LT-07은 사건 직전에 단언한다.
  - 예외 서술은 아래 GSC-R1-02를 본다.

## 5. 발견

### GSC-R1-01 · S3(root가 C-O3 관측 누락으로 보면 S2) — K1 실패 재조회 뒤 `deletion_status` 미단언, 문서 행 기대 오류

- **계약.** C-O3 기대(`contract.md:300`)는 재조회 뒤 화면의 "대기 목록·세션 목록·`deletion_status`·재시도 버튼"이 시험이 직접 부른 저장 결과와 맞을 것을 요구한다.
- **시험.** `k1_facts`(T:698-709)는 대기 목록, 세션 목록, 재시도 버튼, 대기 행 선택만 비교한다. `deletion_status`는 없다.
- **문서 모순.** 사례 문서 §5의 K1 F1·F3·F4 12행 기대 열은 "deletion_status == PEND_ROW"([추론])라고 적는다. 반면 §2 U20은 문구 리터럴을 단언하지 않는다고 정한다.
- **실측(내 probe, 시험 사본의 `k1_facts`에 출력 1줄, `runs/probe-k1/statuses.txt`).**
  - K1 14행 24관측 모두 deletion_status가 `삭제 대기 1건 · 원본 제거 보류 · 재시도 필요 · 이전 제거 실패 사유는 보존되지 않음. …`이고, 대기 캐시는 `['s']`다.
  - 즉 문서의 `PEND_ROW`(`… · 원본 파일 제거 실패. …`)가 아니다.
  - 이 문구는 BASE부터 있던 `RETRY_REQUIRED` 사유(main.py 107행, G05 설계 "이전 사유 미보존")다. 제품 동작은 사실대로라고 본다. 실패 경로에서는 이번 시도의 사유가 `_pending_attempts`에 기록되지 않는다.
- **제안.**
  - K1 사실에 `deletion_status`를 넣는다. 형태는 둘 중 하나다:
    - 손 리터럴(RETRY_REQUIRED 변형)
    - U20 취지대로 "대기 1건·재시도 필요" 부분 단언과 저장 대기 수 일치
  - 문서 행 기대를 실측과 맞춘다.
  - 리터럴을 계속 단언하지 않는다면 C-O3 문장과의 차이를 root 판정으로 남긴다.

### GSC-R1-02 · S3 — 예외 행 LT-07·LT-08의 사건 뒤 기대 누락

- **계약.** §2.1 4번(`contract.md:86-89`)은 예외 행이 사건 전 READY를 단언하고, "그 뒤에는 HISTORY_UNAVAILABLE 계열 관측을 기대로 둔다"고 한다.
- **시험.** T:1172-1250은 사건 전 READY만 단언한다. 사건 뒤 history 관련 단언은 0이다(grep). 문서 §5 LT-07·08 행도 같다.
- **LT-08(resume).** 후보 main.py:470-472가 resume 뒤 다시 감사하므로, 계약 문장이 resume에는 맞지 않을 수 있다([추론]).
- **제안.**
  - LT-07은 suspend 뒤 HISTORY_UNAVAILABLE 계열(예: `history_status` 문구 또는 `deletion_history_status()`)을 단언한다.
  - LT-08은 root가 기대를 명확히 한다.

### GSC-R1-03 · S3 — 공개될 사례 문서가 현재 사실보다 오래됨

`docs/testing/gs-p01c-warning-slot-cases.md`는 13:35 판 그대로다.

| 줄 | 문서 서술 | 현재 사실 |
|---|---|---|
| 7행 | BASE를 2b8275a + X1·GS-P01b 후보 tree로 적는다 | 공개 stack은 8e4e533 + dbff6b4다 |
| 229행 | 회귀 28 모듈 3,420 | 보고서는 34 모듈 4,363이다 |
| 230행 | HEAVY "작성자가 실행하지 않았다" | 보고서는 HEAVY 1,254 LF·CRLF 통과다 |

- **영향:** 공개되면 HEAVY 서술이 사실과 달라진다.
- **제안:** 공개 stack 기준으로 BASE, 행 번호(code-map), 결과 절을 다시 고정한다.

### GSC-R1-04 · S3 — 영수증 집계 재고정과 미정 항목 누락

- **영수증 집계.** 계약 §2.1(`contract.md:102-108`)은 구현 선택이 정해지면 c의 "직접 요구 35~38"을 다시 맞추라고 한다. 사례 문서에는 c 집계 숫자(창 사용 70 / 영수증 필요 68 / 직접 요구 / 예외 2)가 없다(grep).
  - 구현 선택은 이미 정해졌다. EXPORTED는 health schema 2가 불필요하고, LT-03은 재삭제 DONE이다.
  - 하위 대조는 직접 요구를 36으로 [추론]했다.
- **미정 항목.** 문서 28행은 "U1~U22"라고 적지만, U15(단일 helper 전제)·U19·U21·U23 행이 없다(`grep` 0).
  - U15의 성립은 내가 §1에서 확인했다. 결과 경로가 모두 `_announce`를 거친다.

### GSC-R1-05 · S3 — 계약이 사례 문서로 옮기라고 한 정의 누락

`r4/cases.md:23-27`이 단위 문서로 옮기도록 둔 다음 정의가 문서 본문에 없고 참조만 있다(하위 대조, 표본 확인).
- O1 분모 산식(`cases.md:254`)
- c.4 case ID 형식 표(`:305-310`)
- c.3 제외 사유 전문(`:270-278`: 단일 helper 유효 조건, STARTED×A3, 선택 행)
- 기존 시험 대응 목록(`:286-291`)

### GSC-R1-06 · S3(문구) — 관측 시점 표현 불일치

- 문서 65행은 "완료 직후(이벤트 루프 전)"이고, §5 각 행과 시험은 "settle 뒤 첫 관측"이다.
- timer를 멈추므로 C-O9 판별에는 영향이 없다고 본다([추론]). 같은 표현으로 맞춘다.

## 6. 관찰(발견으로 세지 않음)

- **O-1:** BASE 70 FAIL은 모두 결과 영역 속성 부재라는 한 가지 사유다. 행마다의 동작 판별력(alert 중 warning 보존, 재조회 등)은 필수 변이 11이 맡는다(§3).
- **O-2:** 실행한 어떤 변이로도 판별되지 않는 행은 `GSP01C-S1-STARTED-A0`이다. 선택 MO-6a는 생존한다. C-O3의 "`fresh_history` 아님"을 관측하는 행이 없다. 작성자 보고와 같다.
- **O-3:** 시험의 census 단언(T:206)은 같은 하위 목록끼리 비교해 항진식에 가깝다. 실제 ID 누락·중복 0은 하위 대조의 텍스트 파싱과 내 수집(70)으로 확인했다.
- **O-4:** `_deletion_failure_code`는 `Task.run` 규칙을 복제한다. 공통 helper로 묶는 것은 `tasks.py` 범위 밖이므로 지금 형태를 받아들인다. 다만 두 곳이 어긋나지 않도록 예외 표 차등 시험을 권한다. 대상은 SAFE code, 비 SAFE, `.code` 속성, 교차형, args 2개이고, 비교는 `_deletion_failure_code(e)`와 `Task.run`이 내는 code다. 계약이 분모 밖 선택 행으로 둔 교차형·args 2개도 이 방식으로 값싸게 덮을 수 있다.
- **O-5:** 작성자가 요청한 검토 지점 판단.
  - 삭제 worker의 `except Exception` 범위는 `Task.run`의 failed 신호 범위와 같다. 노출은 닫힌 code뿐이라 수용한다.
  - 실제 timer 행의 queued 순서 추론은 내 2회 실행에서 결과가 같았다.
  - G-P12c N-DELETE-T와의 결합은 117/117로 확인했다.

## 7. 미실행·한계

- 공개 stack에서 HEAVY a11y와 34 모듈 전체를 다시 돌리지 않았다(무거운 실행 금지). 작성자 기록은 공개 전 stack이다.
- 필수 변이 11 중 6개는 기록 대조만 했다.
- 실제 GUI 클릭, 화면낭독기, 창 모드, Windows 실장비, 3.11은 다루지 않았다.
- **쓰기 범위:** `build/gs-p01c/review-pa-r1/` 아래(report.md, checkpoint.md, main-diff.patch, tools/, mutants/, runs/, doc-audit/)와 C: TEMP(실행 뒤 삭제)뿐이다. 후보, 공유 src/tests/docs, Git, 배정표, 자동 메모리에는 쓰지 않았다.
