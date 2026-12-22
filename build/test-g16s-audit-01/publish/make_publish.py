"""TEST-G16S-AUDIT-01 publish package (root): review doc + message + exact-3 spec. No git writes."""
import hashlib
import json
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/test-g16s-audit-01"
OUT = UNIT / "publish"
sha = lambda b: hashlib.sha256(b).hexdigest()

r1 = (UNIT / "review-pa-r1/report.md").read_bytes()
r2 = (UNIT / "review-pa-r2/report.md").read_bytes()
author = (UNIT / "report.md").read_bytes()
test = (UNIT / "candidate/tests/ui/test_device_policy_ui.py").read_bytes()
doc = (UNIT / "candidate/docs/testing/g16-device-policy-cases.md").read_bytes()
for b in (r1, r2, test, doc):
    assert b"\r" not in b
assert r1.endswith(b"\n") and r2.endswith(b"\n")

header = f"""# TEST-G16S-AUDIT-01 G16-S fixture 삭제 이력 감사 구동 검토

G04-F3-HOLD-U2의 FIX-R14·R15 정확 23 전체 실행에서 `tests/ui/test_device_policy_ui.py::test_a_saved_choice_reaches_only_new_snapshots`가 실패했다. 실패 수는 17건과 5건이었고, 모두 S 구간 누적 29.9 s부터였다. 오류는 주로 `StateConflict: DELETION_HISTORY_UNAVAILABLE`이었다(R14 17건 모두, R15 5건 중 4건). R15의 G16-S-176 1건은 그 귀결인 상태 단언 실패(`'BLOCKED' == 'QUEUED'`)였다.

root 진단(작성자 rcy-claude04):
- 모듈 범위 S fixture는 결정적 tick을 위해 `window.timer.stop()`을 한다. 그래서 창의 `HistoryAuditCoordinator`가 하던 5초 주기 삭제 이력 감사가 돌지 않는다.
- S 구간이 초기화 영수증의 수명(30 s)을 넘으면, claim·block_pending·명시 계속(resume)이 실행 시간만으로 거부된다. fail은 acknowledgement 경로라 거부되지 않는다.
- 이 결함은 BASE부터 있었고, U2가 이 경로를 느리게 만들어 드러났다. 수명만 줄인 기제 시험(6 s)에서 BASE 원 fixture는 FAIL, 수정본은 BASE와 U2에서 180 PASS였다.

수정은 S 행마다 창 자신의 `_request_history()`를 부르는 것이다. 감사가 시작됐으면 응답 전달까지 기다리고, 행마다 `deletion_history_status()`가 READY임을 단언한다. 정책·Job 동작, 입력, ID, 분모(S180, 모듈 263), oracle은 바꾸지 않았다. 사례 문서 §10.4에 이 fixture 해석을 한 줄 더했다. 제품 source 변경은 0이다.

이 문서는 pA의 검토 보고 R1·R2를 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다. 작성자와 검토자가 모두 Claude이므로 D06 예외(작성자가 아닌 Claude 세션의 검토)이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- R1 원문: 원 파일 `build/test-g16s-audit-01/review-pa-r1/report.md`, raw SHA256 `{sha(r1)}`. 시험 code는 수용했고, 문서·보고 문구 S3 3건으로 CHANGES_REQUESTED였다.
- R2 원문: 원 파일 `build/test-g16s-audit-01/review-pa-r2/report.md`, raw SHA256 `{sha(r2)}`. S3 3건이 모두 CLOSED되어 ACCEPTABLE이다.
- 작성자 증거: `build/test-g16s-audit-01/report.md`, raw SHA256 `{sha(author)}`.
  - 정확 code tree CRLF 전체 31239 PASS / 0 FAIL, coverage 7종·정적 3종·wheel PASS. QA tree `2239303c489b7f1339bac3c86f0b65d839735662`, QA commit `60dc8905878e76044538de3763f65e911fa30485`.
  - 시험 후보 LF SHA256 `{sha(test)}`, 사례 문서 LF SHA256 `{sha(doc)}`.

## 검토 R1 원문

"""
review = header.encode("utf8") + r1 + "\n## 검토 R2 원문\n\n".encode("utf8") + r2
(OUT / "candidate/docs/reviews").mkdir(parents=True, exist_ok=True)
(OUT / "candidate/docs/reviews/test-g16s-audit-01-review.md").write_bytes(review)

message = (
    "test: keep the G16-S fixture's deletion-history receipt fresh\n"
    "\n"
    "The device-policy UI module stops the window timer for deterministic\n"
    "ticks, which also stopped the window's periodic deletion-history audit.\n"
    "When the S rows outlived the 30 s receipt, claim, block_pending and the\n"
    "explicit continue were refused with DELETION_HISTORY_UNAVAILABLE by\n"
    "wall time alone. The failure existed on the base and appeared once\n"
    "slower runs pushed the rows past the receipt lifetime.\n"
    "\n"
    "Each S row now asks the window's own audit coordinator, waits for a\n"
    "started audit and asserts READY. Inputs, IDs, denominators and oracles\n"
    "are unchanged, and product code is unchanged. A shortened-lifetime\n"
    "harness shows the original fixture failing and the fixed one passing.\n"
    "\n"
    "Record the fixture interpretation in the G16 case document and the\n"
    "independent review in docs/reviews/test-g16s-audit-01-review.md.\n"
)
(OUT / "message.txt").write_text(message, "utf8", newline="\n")
files = {
    "tests/ui/test_device_policy_ui.py": "build/test-g16s-audit-01/candidate/tests/ui/test_device_policy_ui.py",
    "docs/testing/g16-device-policy-cases.md": "build/test-g16s-audit-01/candidate/docs/testing/g16-device-policy-cases.md",
    "docs/reviews/test-g16s-audit-01-review.md": "build/test-g16s-audit-01/publish/candidate/docs/reviews/test-g16s-audit-01-review.md",
}
(OUT / "publish-spec.json").write_text(json.dumps({
    "branch": "task/test-g16s-audit-01-publish-r2", "parent": "cf1e561f8972f19c72f1417590fca8e69cdb6cde",
    "message_file": "build/test-g16s-audit-01/publish/message.txt", "files": files}, indent=2) + "\n", "utf8")
print("review", len(review), sha(review))
print("message", sha(message.encode()))
