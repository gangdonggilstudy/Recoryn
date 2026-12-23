REVIEW_READY: GS-P01c r2(decisions-r1 GSC-R1-01~06). 시험·문서만 바꿨고 main.py는 r1과 같다. 공개 사슬 끝 22b0eb5 위에서 70/70(LF×3, CRLF), BASE 70 FAIL, 필수 변이 11/11(실패 행 r1과 동일), 새 LT 단언이 전원 사건 변이 2개를 잡는다. 관련 37 모듈 LF·CRLF 각 4,413/4,413. 자기 최종 승인 아님

# GS-P01c r2 작성자 보고(rcy-claude-p8)

- 발견별 처리는 `response.md`에 있다.

## 산출(`build/gs-p01c/r2/`)

| 파일 | sha256 | 비고 |
|---|---|---|
| `candidate/tests/ui/test_gsp01c_warning_slot_ui.py` | `7d6b7f6505dd40d68be2d9066524562907c877e50edde6722c93ace7c0f2520b` | r1 `2b8c4ef3…` 대비 +15/−0. 적용기 `work/apply_test_r2.py` |
| `candidate/docs/testing/gs-p01c-warning-slot-cases.md` = `case-space.md` | `69fce3a00f8287e89486d699bfac9e4e65d3c5274d1477943f912334d727475d` | r1 `6ff979b4…` 대비. 생성기 `work/make_cases_r2.py`(r1 머리·꼬리·행 데이터 + r2 편집, 결과 절은 실행 뒤 쓴 `work/results_r2.md`에서만 읽음) |
| `candidate/src/recoryn/ui/main.py` | `d6e301c6…` | r1과 같다(변경 0, 묶음 완결용 사본) |
| `r1-to-r2.diff` | — | 시험·문서의 r1→r2 차이 |

## 게이트(모두 이 세션 실행, 기록 `runs/`)

| 항목 | 결과 |
|---|---|
| 후보 LF(`git archive 22b0eb5` + main.py + r2 시험) | 70/70 ×3 |
| 후보 CRLF(src·tests .py 239개 중 LF 전용 0) | 70/70 |
| BASE(22b0eb5 + r2 시험만) | 70 FAIL, 전제 오류 0, 모든 행에 결과 영역 부재 사유 |
| 필수 변이 11 | 11/11 KILLED. 실패 행 집합이 r1 실측(`../work/mutation-c-summary.json`)과 11/11 같고, 계약 표기 누락 0 |
| 새 단언 판별(선택) | MP1(resume 재감사 없음) → LT-08 FAIL, MP2(영수증 무효화 없음) → LT-07 FAIL |
| 관련 37 모듈(재적층 34 + `test_g11b_live_tick_defense_ui`·`test_g13b_real_modal_ui`·`test_g13b_live_terms_ui`) | LF 4,413/4,413(652초), CRLF 4,413/4,413(561초) |
| 정적 | 시험 ruff check·format PASS |
| 문서 점검 | 행 70·유일 70, "완료 직후" 0, U15·U19·U21·U23 있음, 직접 요구 36, K1 `PEND_ROW([추론]` 0 |

- **HEAVY:** a11y 1,254는 재적층(r46) 때 GS-P01c를 포함한 tree에서 LF·CRLF PASS였다. r2는 시험만 바뀌었으므로 다시 돌리지 않았다.

## 남는 것

- 검토 관찰 O-4(`_deletion_failure_code`와 `Task.run`의 차등 시험)는 범위 밖이다. root가 정한다.
- MO-6a 생존과 STARTED-A0 무판별은 r1 보고와 같다.
- 실제 GUI 클릭, 창 모드, Windows 실장비, 화면 낭독기 출력
- 정리: scratchpad 사본(`c2/`)은 이 보고 뒤 지운다.
