"""X1-TICK-FIX r2 case document (pB review X1R-PB-01/02): r1 case-space.md -> r2/case-space.md."""
import hashlib
import pathlib

ROOT = pathlib.Path("D:/project/Recoryn/build/gs-p01-x1-tick-fix")
src = (ROOT / "case-space.md").read_bytes().decode("utf-8")
assert hashlib.sha256(src.encode()).hexdigest().startswith("a033e791")
E = [
    ("- **상태:** 작성자 경우의 수(코드보다 먼저). 비작성자 검토 전이다.\n",
     "- **상태:** 작성자 경우의 수 r2(root r37 보충). r1은 코드보다 먼저 썼다. pB 비작성자 검토 r1"
     "(`build/gs-p01-x1-tick-fix/review-pb-r1/report.md` `48d05b1d…`, ACCEPTABLE S3 2)의 "
     "X1R-PB-01(삭제 대기 구간 순서)과 X1R-PB-02(시점 서술)를 반영했다. 제품 main.py는 r1과 같다.\n"),
    ("- **BASE:** OBS1-FIX 후보 `6a69f8ce3e5cd9e3fc6aebc05a53a2e024432549`. `src/recoryn/ui/main.py`는 `91d9ee8f…`이고, 행 번호는 이 BASE 기준이다.\n",
     "- **BASE:** 공개 BASE는 `2b8275a`다. r1은 OBS1-FIX 후보 `6a69f8ce3e5cd9e3fc6aebc05a53a2e024432549`"
     "(main.py `91d9ee8f…`)에서 썼다. 두 BASE의 차이는 docs뿐이라 이 문서의 행 번호는 그대로 유효하다. "
     "r2 실행은 `2b8275a`에서 했다.\n"),
    ("모든 구간이 실행됐으면 모든 표지가 바뀐다. 구간은 S0 경과, S2/S3/S5 indicator, S2/S5/S6 warning, S4 track_health, S7 captured, S8 미터다.\n",
     "모든 구간이 실행됐으면 모든 표지가 바뀐다. 구간은 S0 경과, S2/S3/S5 indicator, S2/S5/S6 warning, "
     "S4 track_health, S7 captured, S8 미터다. **r2(X1R-PB-01):** 이 tick 동안만 확인 전 삭제 대기 항목 1개"
     "(`_pending_unconfirmed`)를 넣고 `deletion_status`에도 표지를 둔다(S9 삭제 대기). `deletion_status`는 "
     "`_tick` 직후, processEvents 전에 읽는다. 바뀐 값은 손 리터럴 `삭제 이력 확인 불가 · 마지막으로 확인한 "
     "목록을 확인 전 상태로 보여줍니다. `를 포함해야 한다. 또 호출 순서 spy(`_show_pending_deletions` → "
     "`ai_bridge.tick`, 실제 코드를 부르고 이름만 기록)로 S9가 AI tick보다 먼저 불렸는지 본다(\"S9 before the "
     "AI tick\"). 그래서 AI tick이 실패하지 않는 행에서도 순서가 고정된다. 검토 probe "
     "`review-pb-r1/probes/pb_tail.py`의 방식을 따랐다.\n"),
    ("| X1-C-S | 없음 | 켬 | 저장(OSError seam) | 재현 대조와 같다. STORAGE 표시, captured는 숫자, sentinel 모두 실행, excepthook 0, 세션 INTERRUPTED | PASS(회귀 방지) |\n",
     "| X1-C-S | 없음 | 켬 | 저장(OSError seam) | 재현 대조와 같다. STORAGE 표시, captured는 숫자, sentinel 모두 실행(S9와 그 순서 포함), excepthook 0, 세션 INTERRUPTED | r2: FAIL(BASE는 `ai_bridge.tick()`이 삭제 대기 구간보다 먼저라 \"S9 before the AI tick\"만 거짓). r1은 PASS(회귀 방지)였다 |\n"),
    ("| X1-C-D | 없음 | 켬 | 장치 | 재현 대조와 같다. DEVICE 표시, sentinel 모두 실행, excepthook 0 | PASS(회귀 방지) |\n",
     "| X1-C-D | 없음 | 켬 | 장치 | 재현 대조와 같다. DEVICE 표시, sentinel 모두 실행(S9와 그 순서 포함), excepthook 0 | r2: FAIL(X1-C-S와 같은 순서 단언). r1은 PASS(회귀 방지)였다 |\n"),
    ("captured = UNKNOWN_CAPTURED. sentinel 6구간 모두 실행. time",
     "captured = UNKNOWN_CAPTURED. sentinel 구간 모두 실행(r2: S9와 그 순서 포함). time"),
    ("그래도 sentinel 6구간이 모두 실행됐고 STORAGE 표시가 나온다(R1 순서)",
     "그래도 sentinel 구간(r2: S9 포함 7구간과 순서)이 모두 실행됐고 STORAGE 표시가 나온다(R1 순서)"),
    ("- 실행 구간은 sentinel 표지로 관측한다. 제품 내부 호출 횟수에 기대지 않는다.\n",
     "- 실행 구간은 sentinel 표지로 관측한다. 제품 내부 호출 횟수에 기대지 않는다. r2의 S9 순서는 예외다. "
     "`_show_pending_deletions`와 `ai_bridge.tick`의 호출 순서만 spy로 본다. spy는 실제 코드를 그대로 부르고 "
     "이름만 기록하며, 기대 순서는 계약 C-R4의 손 기대다.\n"),
    ("| XT10 | 미터 구간을 `ai_bridge.tick()` 뒤로 옮김(부분 순서, 블록 이동이라 2 span) | R1 | X1-XO-tick |\n",
     "| XT10 | 미터 구간을 `ai_bridge.tick()` 뒤로 옮김(부분 순서, 블록 이동이라 2 span) | R1 | X1-XO-tick |\n"
     "| XT11 | 삭제 대기 구간을 `ai_bridge.tick()` 뒤로 옮김(부분 순서, 블록 이동이라 2 span, r2·검토 MR4와 같은 변이) | R1(C-R4 삭제 대기) | sentinel을 쓰는 행 모두(X1-R-*·X1-C-*·X1-XO-tick·X1-TICK-*·X1-CHUNKS-*). 순서 spy 때문에 AI tick이 실패하지 않아도 잡힌다 |\n"),
    ("- **관련 tests/ui 모듈 LF·CRLF:** 하위 에이전트가 실행한다(`runs/reg-lf`, `reg-crlf`). 결과는 report에 적는다.\n",
     "- **관련 tests/ui 모듈 LF·CRLF(`runs/reg-lf`, `reg-crlf`, 하위 에이전트 실행):** CRLF 3326/3326. LF 3325/3326이고, "
     "남은 1건은 cost_cap의 clock 비결정 실패로 재실행에서 재현되지 않았다(r1 report).\n"),
    ("- **HEAVY:** `tests/ui/test_basis_a11y_ui.py`(1254)는 실행하지 않았다. root에 요청한다.",
     "- **HEAVY:** `tests/ui/test_basis_a11y_ui.py`(1254)는 작성자가 실행하지 않았다. root에 요청했고, 이 문서 작성 시점에 결과는 받지 않았다."),
]
text = src
for old, new in E:
    n = text.count(old)
    assert n == 1, (old[:60], n)
    text = text.replace(old, new)
text = text.rstrip("\n") + "\n" + (ROOT / "work/r2_results.md").read_text(encoding="utf-8")
out = ROOT / "r2/case-space.md"
out.write_bytes(text.encode("utf-8"))
(ROOT / "r2/candidate/docs/testing").mkdir(parents=True, exist_ok=True)
(ROOT / "r2/candidate/docs/testing/gs-p01-x1-tick-cases.md").write_bytes(text.encode("utf-8"))
print(len(text.encode()), hashlib.sha256(text.encode()).hexdigest())
