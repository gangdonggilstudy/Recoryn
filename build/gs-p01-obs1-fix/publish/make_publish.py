"""GS-P01-OBS1-FIX publish package (root assembles; author p8). Parent = main ddbb909."""
import hashlib
import json
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/gs-p01-obs1-fix"
OUT = UNIT / "publish"
PARENT = "ddbb909b317856a22ee072577b5ae7ff1dd95aa2"
sha = lambda b: hashlib.sha256(b).hexdigest()

r1 = (UNIT / "review-pa-r1/report.md").read_bytes()
r2 = (UNIT / "review-root-r2/report.md").read_bytes()
author = (UNIT / "r2/report.md").read_bytes()
main_py = (UNIT / "r2/candidate/src/recoryn/ui/main.py").read_bytes()
test = (UNIT / "r2/candidate/tests/ui/test_operation_busy_ui.py").read_bytes()
cases = (UNIT / "r2/candidate/docs/testing/gs-p01-obs1-cases.r2c.md").read_bytes()
for b in (r1, r2, main_py, test, cases):
    assert b"\r" not in b and b.endswith(b"\n")
assert sha(main_py).startswith("91d9ee8f") and sha(test).startswith("9fef4fc3") 

header = f"""# GS-P01-OBS1-FIX 녹음 중 busy 고착(S1) 수정 검토

녹음 중 `MainWindow.operation()`이 Task를 만들기 전에 부르는 `_update_controls()`에서 저장소 읽기가 한 번만 실패해도 `busy`가 영구히 True로 남았다. 그러면 사용자는 녹음을 정지할 수 없고(캡처는 디스크에 계속 쓰인다) 창 닫기와 절전 처리도 막혔다. 화면은 "정지 중"을 잘못 표시했다. 주입 2행(Q6-STOP·Q6-CLOSE, BASE·fb6c500·4d7b297 사본)과 주입 없는 실제 `deletion-journal/.tmp-` 잔여 2행(REAL-IDLE·REAL-REC, fb6c500·4d7b297 사본)으로 재현됐다(실행 10회 모두 재현, 검토 PBD-01 반영). 오케스트레이터는 이를 S1(핵심 기능 실패)로 판정했다.

수정은 `src/recoryn/ui/main.py` 한 곳이다.
- `operation()`은 Task 시작 전에 예외가 나도 어느 경로에서든 `busy`를 남기지 않는다.
- `_update_controls()`는 안전한 read model을 쓴다. 저장소 읽기에 실패하면 상태를 알 수 없음으로 둔다. 이때 정지·일시정지는 열고(fail-open) 녹음 시작·장치 변경은 닫는다(fail-closed). 녹음 중에는 recorder의 메모리 사실을 우선한다.
- 정지한 뒤 확정되지 않은 세션(ENDED)은 BASE처럼 저장소를 읽어 확정 경로를 유지한다.
- 녹음·저장 경로는 바꾸지 않았다.

`tests/ui/test_operation_busy_ui.py`에 23행을 더했다. 실제 `.tmp-` 잔여 행과 writer 분기를 강제한 행이 들어 있다. BASE에서는 21행이 FAIL하고 회귀 방지 2행은 PASS하며, 후보에서는 LF·CRLF 모두 23 PASS다. 경우의 수와 알려진 잔여는 `docs/testing/gs-p01-obs1-cases.md`에 있다.

이 문서는 검토 보고 R1(rcy-claude-pa)과 R2(오케스트레이터 rcy-claude04의 하위 에이전트)를 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다. 작성자는 rcy-claude-p8이고, 두 검토자는 작성자와 다른 세션이다. 모두 Claude이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- R1 원문: 원 파일 `build/gs-p01-obs1-fix/review-pa-r1/report.md`, raw SHA256 `{sha(r1)}`. CHANGES_REQUESTED, S2 2 / S3 3. 내용은 다음과 같다.
  - RV1-01: DEFERRED 세션 확정 불가(BASE 대비 회귀)
  - RV1-02: OB-05 비결정성
  - 그 밖의 S3 3건
- R2 원문: 원 파일 `build/gs-p01-obs1-fix/review-root-r2/report.md`, raw SHA256 `{sha(r2)}`. ACCEPTABLE, S3 2.
  - RV1-01~05는 모두 CLOSED이고, a11y 1254 PASS, 변이 13/13 KILLED다.
  - OBF-R2-01(문서 seam 문구)은 작성자가 사례 문서 r2b에서 고쳤다.
  - OBF-R2-02(완료된 녹음에 잔여가 있을 때 정지가 열리고, 정지 클릭 직후 "작업 실패" 문구가 표시됨. 치유 뒤에는 IDLE·FINALIZED로 돌아오고 닫기는 1회. 데이터 영향 없음. 검토 PBD-02 반영)는 오케스트레이터가 원칙 ②의 결과로 수용했다. 이 항목은 GS-P01b/c 후속 관측이며, 사례 문서에 알려진 잔여로 적었다.
- 작성자 증거: `build/gs-p01-obs1-fix/r2/report.md`, raw SHA256 `{sha(author)}`.
  - 10회 반복 230/230, 변이 12/12, 기존 25 모듈 LF·CRLF 각 3287 PASS
  - main.py LF SHA256 `{sha(main_py)}`
  - 시험 LF SHA256 `{sha(test)}`
  - 사례 문서(r2c) LF SHA256 `{sha(cases)}`

## 검토 R1 원문

"""
review = header.encode("utf8") + r1 + "\n## 검토 R2 원문\n\n".encode("utf8") + r2
(OUT / "candidate/docs/reviews").mkdir(parents=True, exist_ok=True)
(OUT / "candidate/docs/reviews/gs-p01-obs1-fix-review.md").write_bytes(review)

message = (
    "fix: never leave the window busy when a storage read fails\n"
    "\n"
    "One failed storage read in the controls refresh at the start of an\n"
    "operation left the main window busy for good. During a recording the\n"
    "user could no longer stop it while capture kept writing to disk, and\n"
    "closing and power handling were blocked as well. A leftover .tmp- entry\n"
    "in the deletion journal was enough to trigger it.\n"
    "\n"
    "The operation now clears busy on every path, and the controls use a safe\n"
    "read model: when storage cannot be read, stop and pause stay available\n"
    "and starting or changing devices stays closed, preferring the recorder's\n"
    "in-memory state. An ended but unconfirmed session still reads storage so\n"
    "it can be confirmed as before. Recording and storage paths are unchanged.\n"
    "\n"
    "Add twenty-three rows, including the real residue and both writer\n"
    "branches, record the cases and known residue in\n"
    "docs/testing/gs-p01-obs1-cases.md, and the independent reviews in\n"
    "docs/reviews/gs-p01-obs1-fix-review.md.\n"
)
(OUT / "message.txt").write_text(message, "utf8", newline="\n")
files = {
    "src/recoryn/ui/main.py": "build/gs-p01-obs1-fix/r2/candidate/src/recoryn/ui/main.py",
    "tests/ui/test_operation_busy_ui.py": "build/gs-p01-obs1-fix/r2/candidate/tests/ui/test_operation_busy_ui.py",
    "docs/testing/gs-p01-obs1-cases.md": "build/gs-p01-obs1-fix/r2/candidate/docs/testing/gs-p01-obs1-cases.r2c.md",
    "docs/reviews/gs-p01-obs1-fix-review.md": "build/gs-p01-obs1-fix/publish/candidate/docs/reviews/gs-p01-obs1-fix-review.md",
}
(OUT / "publish-spec.json").write_text(json.dumps({
    "branch": "task/gs-p01-obs1-fix-publish-r2", "parent": PARENT,
    "message_file": "build/gs-p01-obs1-fix/publish/message.txt", "files": files}, indent=2) + "\n", "utf8")
print("review", len(review), sha(review))
print("message", sha(message.encode()))
