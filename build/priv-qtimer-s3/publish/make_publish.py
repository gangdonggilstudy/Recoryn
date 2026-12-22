"""PRIV-QTIMER-S3 publish package (root author): review doc + message + exact-4 spec on base fb6c500. No git writes."""
import hashlib
import json
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/priv-qtimer-s3"
OUT = UNIT / "publish"
BASE = "fb6c500b7e314ba69c5c583af98741c73f3930ba"
sha = lambda b: hashlib.sha256(b).hexdigest()

pb = (UNIT / "review-pb-r1/report.md").read_bytes()
d1 = (UNIT / "docs-review-p8-r1.md").read_bytes()
d2 = (UNIT / "docs-review-p8-r2.md").read_bytes()
author = (UNIT / "report.md").read_bytes()
main_py = (UNIT / "candidate/src/recoryn/ui/main.py").read_bytes()
test = (UNIT / "candidate/tests/ui/test_desktop_ui.py").read_bytes()
cases = (UNIT / "candidate/docs/testing/priv-qtimer-s3-cases.md").read_bytes()
for b in (pb, d1, d2, main_py, test, cases):
    assert b"\r" not in b and b.endswith(b"\n")
assert sha(main_py).startswith("47dc60f4") and sha(test).startswith("36d37b17")

header = f"""# PRIV-QTIMER-S3 종료 완료 callback의 파괴된 창 접근 수정 검토

PRIV-FLAKY-02 검토 때 관측된 `RuntimeError: libshiboken: Internal C++ object (PySide6.QtCore.QTimer) already deleted.`(stderr, 단언 실패 아님, OPEN_S3_OBSERVATION)를 닫는 단위다.

root 진단(작성자 rcy-claude04, D07에 따라 root 하위 에이전트가 진단·후보 준비):
- 종료 shutdown이 control pool에서 도는 동안 창이 `deleteLater`로 파괴될 수 있다.
- 그러면 뒤늦게 도착한 queued `finished`가 `operation.success → closeEvent.closed`에서 이미 삭제된 `self.timer`와 위젯에 접근한다.
- 연결 대상이 receiver 없는 Python closure라서 창이 파괴돼도 queued 호출이 폐기되지 않는다.
- 자연 재현은 `tests/ui/test_basis_a11y_ui.py`의 세 node 순서에서 일어난다. BASE에서는 5/5, 후보에서는 0/5였다.

수정은 `src/recoryn/ui/main.py` 한 곳이다. 기존 관용구 `a11y.alive`를 써서 파괴된 timer·위젯·창에는 접근하지 않는다. 성공 종료의 `removeNativeEventFilter`와 `_closing=True`는 항상 실행한다. 살아 있는 창의 동작은 같다.

`tests/ui/test_desktop_ui.py`에는 손 oracle 8행 `QT-S3-01..08`을 더했다. 구성은 {{finished, failed}} × {{살아 있는 창, 파괴된 창}} × {{timer active, stopped}}다. BASE에서는 4행이 FAIL하고 후보에서는 8행이 PASS한다. 변이는 6/6 KILLED다.

경우의 수는 `docs/testing/priv-qtimer-s3-cases.md`에 있다. 제품의 다른 파일과 저장·녹음 경로는 바꾸지 않았다.

이 문서는 다음 세 보고를 바이트 그대로 싣는다.
- pB의 코드 검토 R1
- p8의 사례 문서 검토 R1·R2

오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다. 작성자와 검토자가 모두 Claude이므로 D06 예외(작성자가 아닌 Claude 세션의 검토)이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- 코드 검토 R1(pB): 원 파일 `build/priv-qtimer-s3/review-pb-r1/report.md`, raw SHA256 `{sha(pb)}`. ACCEPTABLE이고 S3 2건(PQS3-R-01 정책 서술과 "누수" 표현, PQS3-R-02 관측 추적성)이 있다. 오케스트레이터가 사례 문서 r3에서 두 건을 반영했다. filter 유지는 의도된 정책이라고 명시했고, 관측 ID는 PRIV-QTIMER-OBS-01로 남겼다.
- 사례 문서 검토 R1(p8): 원 파일 `build/priv-qtimer-s3/docs-review-p8-r1.md`, raw SHA256 `{sha(d1)}`. CHANGES_REQUESTED, S3 11건이다.
- 사례 문서 검토 R2(p8): 원 파일 `build/priv-qtimer-s3/docs-review-p8-r2.md`, raw SHA256 `{sha(d2)}`. ACCEPTABLE이다. CLOSED 5건, ACCEPTED_NARROWED 6건이다. 남은 공백 3건은 오케스트레이터가 잔여 위험으로 수용했다.
  - 살아 있는 창의 성공 뒤 `self.close()`는 시험이 고정하지 않는다.
  - 진단 단계 정상 실행의 명령 증거가 없다.
  - timer만 삭제된 구성은 실행하지 않았다.
- 작성자 증거: `build/priv-qtimer-s3/report.md`, raw SHA256 `{sha(author)}`. 후보 8 run(LF·CRLF 사본 모듈)은 수집 2860, FAIL 0이다. 정적 3종도 PASS다.
  - main.py LF SHA256 `{sha(main_py)}`
  - 시험 LF SHA256 `{sha(test)}`
  - 사례 문서 r3 LF SHA256 `{sha(cases)}`

## 코드 검토 R1 원문

"""
review = (header.encode("utf8") + pb + "\n## 사례 문서 검토 R1 원문\n\n".encode("utf8") + d1
          + "\n## 사례 문서 검토 R2 원문\n\n".encode("utf8") + d2)
(OUT / "candidate/docs/reviews").mkdir(parents=True, exist_ok=True)
(OUT / "candidate/docs/reviews/priv-qtimer-s3-review.md").write_bytes(review)

message = (
    "fix: keep shutdown completions off a destroyed main window\n"
    "\n"
    "A queued shutdown completion could arrive after deferred deletion had\n"
    "destroyed the main window. Stopping the timer then raised \"Internal C++\n"
    "object already deleted\" on stderr, and the exception skipped removing\n"
    "the native event filter. The completion now touches the timer, the\n"
    "controls and the window only while they are alive. A successful\n"
    "shutdown always removes the filter and records that it finished.\n"
    "Behaviour for a live window is unchanged.\n"
    "\n"
    "Eight hand-written cases cover finished and failed completions with a\n"
    "live or destroyed window and an active or stopped timer. Four of them\n"
    "fail before the change.\n"
    "\n"
    "Record the cases in docs/testing/priv-qtimer-s3-cases.md and the\n"
    "independent reviews in docs/reviews/priv-qtimer-s3-review.md.\n"
)
(OUT / "message.txt").write_text(message, "utf8", newline="\n")
files = {
    "src/recoryn/ui/main.py": "build/priv-qtimer-s3/candidate/src/recoryn/ui/main.py",
    "tests/ui/test_desktop_ui.py": "build/priv-qtimer-s3/candidate/tests/ui/test_desktop_ui.py",
    "docs/testing/priv-qtimer-s3-cases.md": "build/priv-qtimer-s3/candidate/docs/testing/priv-qtimer-s3-cases.md",
    "docs/reviews/priv-qtimer-s3-review.md": "build/priv-qtimer-s3/publish/candidate/docs/reviews/priv-qtimer-s3-review.md",
}
(OUT / "publish-spec.json").write_text(json.dumps({
    "branch": "task/priv-qtimer-s3-publish", "parent": BASE,
    "message_file": "build/priv-qtimer-s3/publish/message.txt", "files": files}, indent=2) + "\n", "utf8")
print("review", len(review), sha(review))
print("message", sha(message.encode()))
