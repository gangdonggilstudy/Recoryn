"""GS-P01b r2: section 6 detection rows -> observed, section 8 -> results (case-space tail)."""
import pathlib

P = pathlib.Path("D:/project/Recoryn/build/gs-p01b/work/case-space-tail.md")
text = P.read_text(encoding="utf-8")
PAIRS = [
    ("| M3 | 비동기 선택 읽기 실패 적용 분기에서 SAFE setPlainText를 지운다 | T1-R2·R3·R5(27), Q1(3), Q1S |",
     "| M3 | 비동기 선택 읽기 실패 적용 분기에서 SAFE setPlainText를 지운다 | T1-R2·R3·R5(27), Q1S. **Q1(3)은 검출하지 않는다**: 후보의 Q1은 동기 load 실패 경로라 비동기 분기를 지나지 않는다(r2 실측) |"),
    ("| M4 | 동기 `ai_bridge.selection` guard 실패 분기에서 패널 초기화를 지운다 | T1-R4(4), Q1(3) |",
     "| M4 | 동기 `ai_bridge.selection` guard 실패 분기에서 패널 초기화를 지운다(`reset=False`) | T1-R4(4), Q1(3), 추가로 Q2(3) |"),
    ("| M8 | 비동기 선택 결과 적용의 세대 비교를 지운다 | Q4(2), Q4S(2), Q8-review-details(2) |",
     "| M8 | 비동기 선택 결과 적용의 세대·선택 비교 줄을 지운다 | Q4(2), Q4S(2). **Q8-review-details(2)는 검출하지 않는다**: 늦은 v0 결과는 C-R1d의 쓰기 계수 검사가 먼저 버린다(r2 실측, 이중 방어) |"),
    ("| M10 | worker가 읽기 실패 대신 빈 chunks·정상 상세 DTO를 돌려준다 | T1-R2·R3·R5(27) |",
     "| M10 | worker가 읽기 실패 대신 빈 chunks·정상 상세 DTO를 돌려준다 | T1-R2·R3·R5(27), 추가로 Q1S |"),
    ("| M11 | captured의 epoch 비교 `!=`를 `==`로 뒤집는다 | L05, L06, L11(busy 판) |",
     "| M11 | captured의 epoch 비교 `!=`를 `==`로 뒤집는다 | L05, L06, L11(busy 판), 추가로 L07 |"),
    ("| M15 | 저장 실패 indicator 문구를 다른 리터럴로 바꾼다 | L08, L09 |",
     "| M15 | 저장 실패 indicator 문구를 다른 리터럴로 바꾼다 | L08. L09는 다른 indicator 문구(종료 확인 필요)를 단언하므로 검출하지 않는다 |"),
    ("- **판정 규칙:**",
     "- **선택 실행 결과(r2 실측):** M17 → L13, M18 → L12, M19 → L06·L11, M20 → QG-destroyed(QG-closing은 closeEvent의 세대 증가로 동치), M21 → Q8-track-health, M23 → Q9(그리고 Q8 3행), M24 → Q4(2)(그리고 R2·R3·R5). **M22는 SURVIVED.** 세대를 선택 변경 때만 올려도 같은 선택의 늦은 결과는 C-R1d 쓰기 계수 검사와 직렬 pool 순서 때문에 적용되지 않는다. 중간 상태를 관측하는 행이 없어 동치로 본다. GD-22a에서 필수로 정하면 행 보강이 필요하다.\n- **판정 규칙:**"),
    ("r2 코드와 시험을 쓴 뒤 채운다. r1(BASE `6a69f8c`, 120행) 실행 기록은 `build/gs-p01b/runs/sa-*`와 `checkpoint.md` 갱신 7에 있다.",
     """r1(BASE `6a69f8c`, 120행) 실행 기록은 `build/gs-p01b/runs/sa-*`와 `checkpoint.md` 갱신 7에 있다. 아래는 r2다.

- **사본:**
  - `run/base2-lf`: 2b8275a + X1 3파일
  - `run/cand2-lf`: + r2 main.py `89feac97…`, GD-27 `test_track_health_ui.py` `9c09cf42…`, 시험 `9218aefc…`
  - `run/cand2-crlf`: autocrlf=true archive + 같은 파일 CRLF, .py 242/242
  - `run/mut2`: 변이 전용
- **실행기:** `work/run.sh`. 메모리 L34 기준으로 거부한다.
- **후보:** LF `sa2-cand-1~3` 각 93/93(25.7~29.2초), CRLF `sa2-crlf-1` 93/93. 하위 에이전트가 실행했고, 이 세션이 junit을 다시 집계했다. 수집 ID 집합은 §5의 93 ID와 같다.
- **새 BASE(`sa2-base-1`):** 67 FAIL / 26 PASS다. §5 BASE 예상과 모두 일치하며, COND 2행(Q3)은 C-R1 단언으로 FAIL이다.
  - X1 때문에 Q2의 tick 관련 단언은 BASE에서도 통과한다. P-b와 C-R1 단언으로 여전히 FAIL이다.
  - L13은 새 정의로 BASE PASS(회귀 방지)다. L11은 BASE에서 0.03(busy 때 previous 0)이라 FAIL이다.
- **변이(`work/mutants_b2.py` `ae845553…`, `runs/mutation2-summary.json`):** 필수 **9/9 KILLED**, 선택 8 중 7 KILLED(M22 SURVIVED, §6). 수집 오류는 0이고, 복원 hash는 후보와 같다.
  - M6·M7·M6b는 X1 XT2·XT5·XT1로 대응한다(§3.1, X1 실측 KILLED).
- **정적:** ruff check·format PASS(main.py, 새 시험, GD-27 시험), mypy(`src/recoryn scripts packaging`) 100 files 오류 0.
- **관련 tests/ui·integration 모듈 LF·CRLF:** 하위 에이전트가 실행한다(`runs/reg2-*`). 결과는 report에 적는다.
- **HEAVY:** `test_basis_a11y_ui`(1254)는 실행하지 않았다. root에 요청한다."""),
]
for old, new in PAIRS:
    assert text.count(old) == 1, (old[:50], text.count(old))
    text = text.replace(old, new)
P.write_bytes(text.encode("utf-8"))
print("ok")
