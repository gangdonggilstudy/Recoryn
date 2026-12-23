REVIEW_READY: GS-P01c(경고 slot·결과 영역: R2-O1, G05R-07, GD-08~GD-12). 70행 후보 PASS(LF×4, CRLF×1), BASE 70 FAIL, 필수 변이 11/11 KILLED(목표 행 누락 0), 회귀 28 모듈 LF·CRLF 각 3420/3420. 자기 최종 승인 아님

# GS-P01c 작성자 보고(root r35, r37 뒤 재개)

- **작성자:** rcy-claude-p8(w5:p8). 같은 모델 비작성자 검토(D06 예외)를 대체하지 않는다.
- **계약:** `build/gs-p01-contract/r4` 단위 c(70행, 필수 변이 11, MG10·MG11 포함).
- **판정:** GD-08a LT-B, GD-09a α-M, GD-10a 재시도 결과 포함(+4행), GD-11a (b) + I2 명시 예외를 따른다.
- **BASE:** 2b8275a + X1 r2 3파일 + GS-P01b r3 4파일. r37 뒤 두 단위의 시험·문서 판으로 다시 맞췄다. 두 단위 모두 main.py는 바뀌지 않았다(`89feac97…`).

## 산출(`build/gs-p01c/`)

| 파일 | sha256 |
|---|---|
| `candidate/src/recoryn/ui/main.py` | `d6e301c6348c9fed…`(BASE 대비 +64/−15, 적용기 `work/apply_c.py` `c433c14a…`, patch `work/main-diff-base-cand.patch`) |
| `candidate/tests/ui/test_gsp01c_warning_slot_ui.py` | `2b8c4ef389e09f66…`(1603줄, 수집 70) |
| `candidate/docs/testing/gs-p01c-warning-slot-cases.md` = `case-space.md` | `6ff979b472641378…`(70행, 코드보다 먼저 쓴 r1 `6ec9780b…`에 §6 실측·§7 결과·§8을 채움) |
| 변이 하네스 `work/mutants_c.py`, 실측 `work/mutation-c-summary.json` | `6ab7b5f2…`, `74f580bc…` |

## 제품 변경 요지

1. **결과 영역 신설(C-O1, U1).** warning 바로 뒤에 `self.operation_status = QLabel("")`를 두었다. 줄바꿈을 켜고 접근성 이름은 `작업 결과`다.
2. **`_announce`(C-O6).** alert guard **앞에서** 결과 영역을 먼저 쓴다. warning은 지금처럼 alert가 표시 중이면 양보한다.
3. **결과 경로를 `_announce`로 통일.** 대상은 `operation()` failure(C-O2), DEVICES, `_show_refusal`, RECOVERED, FINALIZED(3변형), EXPORTED다. STARTED만 GD-11a (b)의 I2 예외로 결과 영역과 warning에 직접 쓴다.
4. **LT-B(GD-08a, U4).** success에서 `done` 앞, 두 번째 `a11y.alive` guard 안에서 결과 영역을 비운다.
5. **α-M(GD-09a, U5).** 삭제 worker는 예외를 잡아 `{"failed": code}`를 돌려준다.
   - code를 정하는 `_deletion_failure_code`는 두 닫힌 code를 정확 일치(type과 args)로 먼저 본다. 해당하지 않으면 `Task.run`의 규칙을 `Task.SAFE_CODES`로 그대로 적용한다.
   - `_delete_result`는 실패 문구를 `_announce`한다. 닫기 요청 중이 아니면 `_adopt_pending`과 `refresh_sessions()`로 다시 조회한다(C-O3).
   - `library.delete_session(session_id)`의 호출 형태와 `_retry_one`의 서명은 그대로다.

## 게이트

| 항목 | 결과 | 기록 |
|---|---|---|
| 후보 LF | 70/70 ×4(하위 에이전트 3회, 이 세션 1회), 14~16초 | `runs/sa-cand1~3`, `c-cand-lf` |
| 후보 CRLF | 70/70 | `runs/c-cand-crlf` |
| BASE | 70 FAIL / 0 PASS. 전제 오류 0이고, 모든 행의 사유에 결과 영역 부재가 들어 있다. §5 예상과 같다 | `runs/c-base-lf`, `sa-base1` |
| 문서 ID = 수집 ID | 70 = 70(하위 에이전트 확인, `rows.json`과 같음) | — |
| 필수 변이 11 | R05b 2, R05d 2, MO-1 26, MO-2 66, MO-3 66, MO-4 7, MO-5 12, MO-7 8, MO-8 4, MG10 31, MG11 3행. **모두 KILLED이고 계약 표기 목표 행 누락 0** | `runs/c-mut-*` |
| 선택 변이 | MO-12·MLT-1·MG11a·R05x-a·R05x-b·MLT-3 KILLED. MO-6a·6b·6c SURVIVED(6b는 동등, 6c는 K2에서 동등, 근거 코드 확인. §8) | 같음 |
| 정적 | ruff check·format PASS(main.py, 새 시험), mypy 100 files 오류 0 | — |
| 회귀(tests/ui·integration 28 모듈) | LF 3420/3420, CRLF 3420/3420 | `runs/reg-lf`, `reg-crlf` |
| 조기 회귀(8 모듈, r37 전 BASE) | 411/411 | `runs/early-cand` |

## 검토 요청 지점

- **`_deletion_failure_code` 중복:** `Task.run`의 code 규칙(①~③)을 그대로 옮겨 두었다. 두 곳이 어긋나면 MO-12 같은 변이 행(O1-K1-F2, LT-03)이 일부를 잡지만, 공통 helper로 묶을지는 검토 판단에 맡긴다(tasks.py는 범위 밖이라 바꾸지 않았다).
- **삭제 worker의 `except Exception`:** worker에서 나는 모든 예외를 결과로 바꾼다. `Task.run`이 failed 신호로 모든 예외를 받는 것과 같은 범위다. 바꾼 결과는 닫힌 code로만 나가고 예외 문자열은 노출되지 않는다(canary 행으로 확인).
- **실제 timer 행 ①의 관측 근거:** "추가 연결한 slot이 창의 실패 slot 바로 뒤에 실행된다"는 queued connection 순서에 기대는 추론이다. 4회 실행과 BASE·MO-1 검출이 그 근거다.

## 미검증·잔여

- HEAVY `tests/ui/test_basis_a11y_ui.py`(1254)는 실행하지 않았다. 새 QLabel이 대상이므로 **HEAVY 요청**한다.
- 실제 GUI 클릭, 창 모드, Windows 실장비, 화면 낭독기는 확인하지 않았다.
- GS-P01b의 알려진 잔여 DEF-GS01-R9S(pause_resume이 안내 없이 return)는 이 단위 계약 70행에 없어 손대지 않았다. 결과 영역으로 다룰지는 root가 정할 일이다.
- 선택 MO-6a는 관측 행이 없어 생존한다. 이력 재읽기 여부를 보는 행은 이 단위에 두지 않았다.
- 정리: 하위 에이전트 사본(`sa-tests`)은 지웠다. 이 세션의 `run/` 사본(base-lf, cand-lf, cand-crlf, mut-c)은 보고 뒤 지운다. 남기는 것은 기록과 junit이다.
