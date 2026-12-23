REVIEW_READY: GS-P01c(경고 slot·결과 영역: R2-O1, G05R-07, GD-08~GD-12), 현재 공개 순서 stack 기준. 후보 3파일 bytes 불변. GS-P01c 70 + G-P12c 47 = 117/117(LF·CRLF), BASE 70 FAIL, 필수 변이 11/11 KILLED(목표 행 누락 0, 실패 행 집합 재적층 전후 동일), 관련 34 모듈 LF·CRLF 각 4,363/4,363, HEAVY a11y 1,254 LF·CRLF 통과. 비작성자 검토로 넘김. 자기 최종 승인 아님

# GS-P01c 작성자 보고(root r35, r37 뒤 재개, r46 재적층, HEAVY 반영)

- **작성자:** rcy-claude-p8(w5:p8). 같은 모델 비작성자 검토(D06 예외)를 대체하지 않는다.
- **계약:** `build/gs-p01-contract/r4` 단위 c(70행, 필수 변이 11, MG10·MG11 포함).
- **판정:** GD-08a LT-B, GD-09a α-M, GD-10a 재시도 결과 포함(+4행), GD-11a (b) + I2 명시 예외를 따른다.
- **판 이력:** 이 파일의 13:35 판(`a3a7bc81…`, 2b8275a 기준)은 `work/report-1335-a3a7bc81.md`에 보존했다. 재적층 상세는 `restack-r46/report.md` `a1add1ee…`다.

## 현재 stack(공개 순서)

| 층 | 파일 |
|---|---|
| main | `e76cf56` |
| X1-TICK-FIX r2 후보 | main.py `03105b52…`(GS-P01b가 덮음), test_x1 `1871ed6f…`, 문서 `0273bf25…` |
| GS-P01b r3c 후보 | main.py `89feac97…`, test_gsp01b `cc50dae2…`, test_track_health `7517453b…`, 문서 `b5c14216…` |
| G-P12c r2 content + r2b | content.py `3cd3ef3e…`, 시험 `4845e885…`, 문서 `ef66b933…` |
| **GS-P01c 후보(이 단위)** | 아래 산출 3파일 |

- 조립은 `restack-r46/work/build_trees_r2b.sh <이름> r2b [crlf]`(GSP01C=1)이다.
- GS-P01c main.py의 BASE인 b main.py `89feac97…`는 2b8275a와 e76cf56에서 같다. G-P12c는 content.py·자체 시험·g12 문서만 바꾼다. 그래서 후보를 다시 만들 필요가 없었다.

## 산출(`build/gs-p01c/`, bytes는 13:35 판과 같음)

| 파일 | sha256 |
|---|---|
| `candidate/src/recoryn/ui/main.py` | `d6e301c6348c9fed502b0678df4301ef2ebfe5a76886f5ccdbdb5b07d6db6fb7`(b main.py 대비 +64/−15, 적용기 `work/apply_c.py` `c433c14a…`, patch `work/main-diff-base-cand.patch`) |
| `candidate/tests/ui/test_gsp01c_warning_slot_ui.py` | `2b8c4ef389e09f66188306675d6cb03ca8fef058ac0472a7ad69fe33b5a08c0a`(1603줄, 수집 70) |
| `candidate/docs/testing/gs-p01c-warning-slot-cases.md` = `case-space.md` | `6ff979b472641378…`(70행. 코드보다 먼저 쓴 r1 `6ec9780b…`에 §6 실측·§7 결과·§8을 채움) |
| 변이 하네스 `work/mutants_c.py`, 실측 `work/mutation-c-summary.json` | `6ab7b5f2…`, `74f580bc…` |

## 제품 변경 요지

1. **결과 영역 신설(C-O1, U1).** warning 바로 뒤에 `self.operation_status = QLabel("")`를 두었다. 줄바꿈을 켰고 접근성 이름은 `작업 결과`다.
2. **`_announce`(C-O6).** alert guard **앞에서** 결과 영역을 먼저 쓴다. warning은 지금처럼 alert가 표시 중이면 양보한다.
3. **결과 경로를 `_announce`로 통일했다.** 대상은 `operation()` failure(C-O2), DEVICES, `_show_refusal`, RECOVERED, FINALIZED(3변형), EXPORTED다. STARTED만 GD-11a (b)의 I2 예외로 결과 영역과 warning에 직접 쓴다.
4. **LT-B(GD-08a, U4).** success에서 `done` 앞, 두 번째 `a11y.alive` guard 안에서 결과 영역을 비운다.
5. **α-M(GD-09a, U5).** 삭제 worker는 예외를 잡아 `{"failed": code}`를 돌려준다.
   - code를 정하는 `_deletion_failure_code`는 두 닫힌 code를 먼저 정확 일치(type과 args)로 본다. 그 밖에는 `Task.run`의 규칙을 `Task.SAFE_CODES`로 그대로 적용한다.
   - `_delete_result`는 실패 문구를 `_announce`한다. 닫기 요청 중이 아니면 `_adopt_pending`과 `refresh_sessions()`로 다시 조회한다(C-O3).
   - `library.delete_session(session_id)`의 호출 형태와 `_retry_one`의 서명은 그대로다.

## 게이트 — 현재 stack(모두 이 세션 실행, 기록 `restack-r46/runs/`)

| 항목 | 결과 | 기록 |
|---|---|---|
| GS-P01c + G-P12c 모듈 LF | 117/117 | `c2-cand-lf` |
| 같은 두 모듈 CRLF(.py LF 전용 0) | 117/117 | `c2-cand-crlf` |
| GS-P01c BASE(stack + GS-P01c 시험만) | 70 FAIL | `c2-base-lf` |
| 필수 변이 11 | R05b 2, R05d 2, MO-1 26, MO-2 66, MO-3 66, MO-4 7, MO-5 12, MO-7 8, MO-8 4, MG10 31, MG11 3행. 모두 KILLED이고, 실패 행 집합이 아래 원래 실측과 11/11 같다 | `c-mut-*` |
| 관련 34 모듈 LF | 4,363/4,363 | `reg2-lf` |
| 관련 34 모듈 CRLF | 4,363/4,363 | `reg2-crlf` |
| **HEAVY(root 승인) `tests/ui/test_basis_a11y_ui.py` LF** | **1,254/1,254**(72초) | `heavy-a11y-lf` |
| **HEAVY 같은 시험 CRLF(.py 233개 중 LF 전용 0)** | **1,254/1,254**(64초) | `heavy-a11y-crlf` |

- **HEAVY 실행 조건:** 시작 직전 L34를 확인했다(RAM 14.1 GB, 커밋 여유 9.9 GB). 이 세션의 다른 시험 프로세스는 0이었고, 실행 중에도 다른 시험을 돌리지 않았다. tree는 위 stack(GS-P01c 후보 포함)이다.
- **34 모듈:** GS-P01c 원래 28 모듈, G-P12c 관련(basis_a11y_case_space, claim_basis, basis_publication), GS-P01a 모듈, G-P12c 시험, 이 시험이다. 목록은 `restack-r46/work/reg-modules.txt`다. e76cf56에서 바뀐 `test_secret_lifetime_ui.py`(`library.delete_session` 호출 형태를 확인하는 모듈)를 포함한다.
- **변이를 돌린 tree:** r2b 직전 tree에서 돌렸다. 변이는 main.py만 바꾸고 GS-P01c 시험 모듈만 실행하므로 r2b(G-P12c 시험만 바뀜)와 무관하다.

## 게이트 — 원래 BASE(2b8275a + X1 r2 + GS-P01b r3, 기록 `runs/`)

| 항목 | 결과 |
|---|---|
| 후보 LF | 70/70 ×4(하위 에이전트 3회, 이 세션 1회) |
| 후보 CRLF | 70/70 |
| BASE | 70 FAIL / 0 PASS. 전제 오류 0이고, 모든 행의 사유에 결과 영역 부재가 들어 있다 |
| 문서 ID = 수집 ID | 70 = 70 |
| 필수 변이 11 | 위 수치와 같고, 계약 표기 목표 행 누락 0 |
| 선택 변이 | MO-12·MLT-1·MG11a·R05x-a·R05x-b·MLT-3 KILLED. MO-6a·6b·6c SURVIVED(6b는 동등, 6c는 K2에서 동등, 근거 코드 확인. 사례 문서 §8) |
| 정적 | ruff check·format PASS(main.py, 새 시험), mypy 100 files 오류 0 |
| 회귀 28 모듈 | LF 3,420/3,420, CRLF 3,420/3,420 |

## 검토 요청 지점

- **`_deletion_failure_code` 중복:** `Task.run`의 code 규칙(①~③)을 그대로 옮겨 두었다. 두 곳이 어긋나면 MO-12 같은 변이 행(O1-K1-F2, LT-03)이 일부를 잡는다. 공통 helper로 묶을지는 검토 판단에 맡긴다(tasks.py는 범위 밖이라 바꾸지 않았다).
- **삭제 worker의 `except Exception`:** worker에서 나는 모든 예외를 결과로 바꾼다. `Task.run`이 failed 신호로 모든 예외를 받는 것과 같은 범위다. 결과는 닫힌 code로만 나가고, 예외 문자열은 노출되지 않는다(canary 행으로 확인).
- **실제 timer 행 ①의 관측 근거:** "추가 연결한 slot이 창의 실패 slot 바로 뒤에 실행된다"는 queued connection 순서에 기대는 추론이다. 근거는 반복 실행과 BASE·MO-1 검출이다.
- **G-P12c 결합:** G-P12c r2의 N-DELETE-T가 삭제 완료 뒤 warning이 "로컬 삭제를 완료했습니다."인지 단언한다. GS-P01c의 `_announce`를 거쳐도 그대로임을 117/117로 확인했다.

## 미검증·잔여

- 실제 GUI 클릭, 창 모드, Windows 실장비, 화면 낭독기 출력
- GS-P01b의 알려진 잔여 DEF-GS01-R9S(pause_resume이 안내 없이 return): 이 단위 계약 70행에 없다. 결과 영역으로 다룰지는 root가 정할 일이다.
- G-P12c 관찰 OBS-G12C-R2-1·2·3(요약 영역 권유, 활성 패널 구간, 삭제 완료 뒤 패널 상태): G-P12c·GS-P01b 범위다.
- 선택 MO-6a는 관측 행이 없어 생존한다.
- 정리: `restack-r46/run/` 사본은 이 보고 뒤 지운다. 기록과 junit은 남긴다.
