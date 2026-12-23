# HEAVY 요청: G-P12c r2(rcy-claude-p8, root r46)

r1 판례(decisions-r2: a11y 1,254와 변이 묶음을 HEAVY로 승인)에 따라 아래 두 실행을 root 승인과 큐로 요청한다. 작성자는 실행하지 않았다.

## 대상 tree

- 공개 순서 stack: main `e76cf56` + X1-TICK-FIX r2 후보 3파일 + GS-P01b r3c 후보 4파일 + G-P12c r2 후보 3파일.
- 조립 스크립트: `build/g-p12c/r2/work/build_trees.sh <이름> r2 [crlf]`.
- G-P12c r2 후보 hash:

  | 파일 | sha256 |
  |---|---|
  | content.py | `3cd3ef3e8126e0a8…` |
  | 시험 | `e8dc2ad470f082f9…` |
  | 문서 | `build/g-p12c/r2/report.md` 참조 |

## 요청 1: a11y 기준 시험

- **대상:** `tests/ui/test_basis_a11y_ui.py`(1,254) LF와 CRLF 각 1회.
- **이유:** content.py의 `show_transcript(None)` 문구가 바뀌었다. session이 None이면 무세션 문구를 쓴다. 패널 a11y 기준 시험이 이 status를 읽을 수 있다.
- **사전 정적 확인:** e76cf56 tests에서 빈 전사 권유 문구를 단언하는 곳은 0이다(`git grep`).

## 요청 2: r1 변이 14개 + CONTROL의 stack 재실행

- **도구:** r1 작성자 도구 `build/g-p12c/impl/tools/`(MG-*), 대상 파일은 r2 후보 content.py.
- **이유:** r1 실측은 ddbb909 + r1 시험 33행 기준이다. r2에서 결합 행이 2개가 되고 무세션 4행이 생겼다. 그래서 각 변이의 실패 행 집합이 바뀔 수 있다.
  - r2 사례 문서 변이 표의 "r1 실측" 열은 r1 값이다.
  - 재실행 결과로 r2 실측 열을 더하려 한다.
- **주의:** MG-* 지점이 r2 content.py에서 정확히 1회인지 먼저 CHECK해야 한다. r2 변경은 `show_transcript`의 문구 분기와 상수 1개뿐이라 겹치지 않을 것으로 본다. 다만 이는 추론이고, 실행으로 확인하지 않았다.

## 작성자가 이미 한 것(HEAVY 아님)

- 새 변이 MN-1~3(`r2/work/mutants_r2.py`)은 각 1회 실행해 모두 KILLED였다.
- G-P12c 모듈 LF×3·CRLF×1과 관련 모듈 회귀의 결과는 `build/g-p12c/r2/report.md`에 적는다.
