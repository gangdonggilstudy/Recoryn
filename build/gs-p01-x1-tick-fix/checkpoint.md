# GS-P01-X1-TICK-FIX 체크포인트

## 갱신 1(root r24, 2026-12-23)

- 판정은 X1-SEVERITY-R1(S1, GD-26 결정)이다. BASE는 `6a69f8c`(main.py `91d9ee8f…`)이고, 사본은 `run/base-lf`와 `run/cand-lf`다.
- `case-space.md`를 코드보다 먼저 썼다. 16행, 변이 XT1~XT10이다.
- 후보:
  - `candidate/src/recoryn/ui/main.py` `03105b52c5753b4d48367ef2470332c3d69c4f2f3f69abcbc1d753e570a270cc`(71072 B, +27/−13, `work/apply_x1.py`)
  - `candidate/tests/ui/test_x1_tick_isolation_ui.py` `1fe436cdfeb4a3d41cbea5b3bee596ef658c744cd51d724121b82e39aa6d909c`(`work/make_test.py`. root 재현 rig를 그대로 가져오고 행은 새로 썼다)
- 정적: ruff check·format PASS, mypy 100 files 오류 0.
- 실행:
  - 후보 LF `runs/cand-1`: 16/16 PASS
  - BASE `runs/base-1`: 14 FAIL / 2 PASS(C-S·C-D 대조). FAIL은 모두 목표 단언에서 났다.
- 다음: CRLF → 반복 → 변이 XT1~XT10 → 관련 tests/ui LF·CRLF → 사례 문서 §7 → report.
- 같은 시각 OBS1 r2c 문서 정정도 끝냈다(`gs-p01-obs1-fix/r2/candidate/docs/testing/gs-p01-obs1-cases.r2c.md` `124d588a…`).

## 갱신 2(게이트 대부분 완료)

- **후보 3파일:**
  - main.py `03105b52…`
  - 시험 `1fe436cd…`
  - 사례 문서 `candidate/docs/testing/gs-p01-x1-tick-cases.md` = `case-space.md` `a033e791b6d21c82c611378b27697eb0e68fe8e5246da3bbfa5aee722d400ecf`
- **실행:**
  - BASE: 14F/2P
  - 후보 LF: 4회 64/64
  - CRLF: 16/16
  - 변이 XT1~XT10: 10/10 KILLED(`runs/mutation-summary.json`)
  - 정적 3종: PASS
- **진행 중:** 관련 tests/ui 모듈 LF·CRLF 회귀(하위 에이전트, `runs/reg-lf`, `runs/reg-crlf`)
- **남은 일:** 회귀 확인 → report.md → 사본 tree 삭제 → GS-P01b 재개 대기(root 지시)

## 갱신 3(완료: REVIEW_READY)

- report.md를 썼다. 사본 tree(`run/`)와 basetemp는 지웠다.
- 관련 모듈 회귀: CRLF 3326/3326, LF 3325/3326. 실패 1건(cost_cap clock)은 재현되지 않았다. 단독 1/1, 모듈 3회 56/56.
- 다음: root 지시를 기다린다. GS-P01b 재개는 root 지시를 받아서 한다.

## 갱신(r2, root r37 보충 (b), REVIEW_READY)

- pB 검토 r1 `48d05b1d…`(ACCEPTABLE S3 2)를 반영했다. 시험만 바뀌었다. S9 삭제 대기 sentinel과 호출 순서 spy를 더했고, 변이 XT11(= MR4)을 추가했으며, 사례 문서 시점 서술을 고쳤다.
- `r2/report.md` 첫 줄은 REVIEW_READY다. 시험은 `1871ed6f…`, 사례 문서는 `0273bf25…`, main.py는 `03105b52…`(r1과 같음)다.
- 결과: LF×2·CRLF×1 각 16/16, BASE 16 FAIL(C 2행은 순서 단언으로 새로 FAIL), XT1~XT11 11/11 KILLED. `r2/run` 사본은 지웠다.
