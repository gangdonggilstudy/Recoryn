# GS-P01c 체크포인트

## 갱신 1(root r35 착수, 2026-12-23)

- **배정:** root r35 GS-P01c 구현(경고 slot: R2-O1, G05R-07, GD-08~GD-12). 작성자는 rcy-claude-p8이다.
- **기준:**
  - 계약: r4 단위 c(`build/gs-p01-contract/r4/contract.md` 271~310, cases c.3·c.4)
  - 판정: decisions-r3 `13c77de6…`의 unit_c(GD-08a LT-B, GD-09a α-M, GD-10a 재시도 포함 +4행, GD-11a (b) + I2 명시 예외)
- **BASE:** `2b8275a` archive 위에 X1 후보 3파일과 GS-P01b 후보 4파일을 얹었다(`run/base-lf`). main.py는 `89feac97…`다. b가 검토에서 바뀌면 다시 맞춘다.
- **진행:** 하위 에이전트 2개(`research/code-map.md`, `research/rows.*`) → 경우의 수(코드보다 먼저) → 구현 → 시험 → 게이트.

## 갱신 2(코드 지도 수신, 설계 메모, 코드 전)

- `research/code-map.md`(하위 에이전트): c.1 사실의 의미는 모두 유지된다. 바뀐 것은 `_tick`(X1)과 `_pin_review`(b) 두 곳이다. 기존 시험 수정은 0으로 예상한다.
- **설계(경우의 수 확정 뒤 구현):**
  1. **결과 영역:** `self.operation_status = QLabel("")`, wordWrap, 접근성 이름 `작업 결과`. warning(306) 바로 뒤에 둔다.
  2. **`_announce`:** guard 앞에서 결과 영역을 먼저 쓴다(C-O6 단일 helper). 삭제 3분기·대기 announce·재시도가 자동으로 포함된다(GD-10a).
  3. **failure 499:** `_announce(실패 문구)`로 바꾼다(C-O1·C-O2). 위치는 QTIMER guard 뒤다.
  4. **결과 경로:** DEVICES 574·RECOVERED 1027·FINALIZED 1093~1100·EXPORTED 1119·REFUSAL(`_show_refusal` 941)을 `_announce`로 바꾼다. **STARTED 605는 결과 영역과 warning에 직접 쓴다**(GD-11a I2 예외).
  5. **LT-B:** success의 `done` 앞에 두 번째 alive guard를 두고 그 안에서 결과 영역을 비운다.
  6. **삭제 α-M:** worker가 예외를 잡아 결과로 돌려준다. 정확 일치 2 code만 매핑하고, 그 밖은 `Task.SAFE_CODES` 규칙 ①~③을 그대로 쓴다. `_delete_result` 실패 분기에서 실패 문구를 `_announce`로 쓰고 `_adopt_pending`과 `refresh_sessions()`를 부른다. `library.delete_session(session_id)` 호출 형태와 `_retry_one` 서명은 유지한다.

## 갱신 3(root r37: GS-P01b r3 우선, 일시 중단)

- **끝난 것:**
  - 사례 문서 `case-space.md` `6ec9780b…`(70행, `work/make_cases.py`·머리·꼬리)
  - 후보 main.py `d6e301c6348c9fed502b0678df4301ef2ebfe5a76886f5ccdbdb5b07d6db6fb7`(79369 B, `work/apply_c.py`), 정적 3종 PASS
  - 조기 회귀 `runs/early-cand`: desktop·pending_deletion·recovery·secret_lifetime·gsp01b·x1·operation_busy·integration desktop_independent, 411/411 PASS
- **진행 중(결과 보존용으로 그대로 둠):** 하위 에이전트 2개
  - 시험 모듈 `candidate/tests/ui/test_gsp01c_warning_slot_ui.py`(`sa-tests/`, `runs/sa-*`)
  - 변이 하네스 `work/mutants_c.py`·`.md`
- **재개 때:** GS-P01b r3가 main.py를 바꾸지 않으면(root 확인) BASE는 그대로 유효하다. 할 일은 하위 에이전트 결과 확인 → 변이 → 관련 모듈 LF·CRLF → §8 → report다.

## 갱신 4(재개, BASE 재정렬)

- GS-P01b r3(REVIEW_READY)와 X1 r2(REVIEW_READY)는 둘 다 main.py를 바꾸지 않았다.
- `run/base-lf`·`run/cand-lf`의 시험·문서를 새 판으로 갈았다.
  - X1 r2: test_x1 `1871ed6f…`, 사례 문서 `0273bf25…`
  - b r3: test_gsp01b `cc50dae2…`, test_track_health `7517453b…`, 사례 문서 `07117f9c…`
- main.py는 BASE `89feac97…`, 후보 `d6e301c6…`로 그대로다.
- 하위 에이전트 결과:
  - 변이 하네스 `work/mutants_c.py` `6ab7b5f2…`(20개, CHECK ok)는 받았다.
  - 시험 모듈은 분모와 리터럴만 있는 상태(`e4bd3e08…`, 130줄)로 일시 중단됐다.
- `sa-tests/`는 지웠다(재개 때 새 BASE로 다시 만든다).

## 갱신 5(완료, REVIEW_READY)

- `report.md` 첫 줄은 REVIEW_READY다.
- 산출 hash:
  - main.py `d6e301c6…`
  - 시험 `2b8c4ef3…`(70행)
  - 사례 문서 `6ff979b4…`
- 실행 결과:
  - 후보 LF×4·CRLF×1: 70/70
  - BASE: 70 FAIL
  - 필수 변이: 11/11 KILLED(누락 0)
  - 회귀 28 모듈 LF·CRLF: 각 3420/3420
- HEAVY a11y는 요청 대상이다.
- `run/` 사본 4개는 지웠다. 기록과 junit은 `runs/`에 있다.

## 갱신 6(root r46·decisions-r4: G-P12c r2b 위 재적층, `restack-r46/`)

- 새 stack: e76cf56 + X1 r2 3 + GS-P01b r3c 4 + G-P12c r2 content + r2b 시험·문서 + GS-P01c 후보 3. 조립은 `restack-r46/work/build_trees_r2b.sh`다.
- GS-P01c 후보 main.py `d6e301c6…`는 그대로다. b main.py `89feac97…`가 e76cf56에서도 같기 때문이다.
- 실행 결과:
  - GS-P01c 70 + G-P12c 47 LF·CRLF: 117/117
  - GS-P01c BASE: 70 FAIL
  - 필수 변이 11: 실패 행이 이전 실측과 11/11 같음(r2 stack에서 실행했다. G-P12c 시험 변화와 무관)
- 첫 reg-lf는 HEAVY 우선으로 중단했다(로그에 기록).
- reg2-lf(34 모듈)는 진행 중이고, reg2-crlf는 그다음에 돌린다.

## 갱신 7(재적층 완료, REVIEW_READY)

- `restack-r46/report.md` 첫 줄은 REVIEW_READY다.
- r2b 위 결과:
  - 117/117 LF·CRLF
  - BASE 70F
  - 변이 11/11 같은 행
  - reg2-lf·reg2-crlf 각 4363/4363
- GS-P01c를 포함한 a11y 1254 HEAVY는 미실행이다. 요청을 유지한다.
- `run/` 사본은 지웠다.

## 갱신 8(HEAVY a11y 완료, report 현재 stack 기준 갱신)

- root 승인 HEAVY를 돌렸다. 시작 직전 L34는 RAM 14.1 / 커밋 9.9, 다른 시험 0.
  - a11y 1254 LF: 1254/1254(`restack-r46/runs/heavy-a11y-lf`)
  - a11y 1254 CRLF: 1254/1254(`heavy-a11y-crlf`)
- `report.md`를 현재 stack 기준으로 갱신했고 첫 줄은 REVIEW_READY다. 13:35 판은 `work/report-1335-a3a7bc81.md`에 보존했다.
- `restack-r46/run/`은 지웠다.
- 다음: 비작성자 검토(root 배정)를 기다린다.

## 갱신 9(GS-P01c r2 착수, root r60·r75, decisions-r1)

- pA 검토 R1 `665c7eda…`(ACCEPTABLE S3 6)와 판정 r1 `574c1c4c…`를 받았다. 시험·문서만 바꾸고 main.py는 그대로 둔다.
- 그 사이 CI-TIMING-01 r1·r2, G-P13b 공개 문서 확인 4건을 먼저 했다(root 우선 배정).
- 다음: 공개 사슬(22b0eb5) 위에 tree 구성 → K1·LT-07·LT-08 시험 수정 → 사례 문서 재고정 → 실행.

## 갱신 10(r2 완료, REVIEW_READY)

- `r2/report.md` 첫 줄은 REVIEW_READY다.
- 산출 hash:
  - 시험 `7d6b7f65…`(+15)
  - 사례 문서 `69fce3a0…`
  - main.py `d6e301c6…`(그대로)
- 22b0eb5 위 실행 결과:
  - 후보 LF×3·CRLF: 70/70
  - BASE: 70F
  - 변이 11/11(r1과 같은 행)
  - MP1·MP2: 새 LT 단언이 잡음
  - 회귀 37 모듈 LF·CRLF: 4413/4413
- scratchpad는 지웠다. 다음은 pA 재확인 대기다.
