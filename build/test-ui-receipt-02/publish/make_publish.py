"""TEST-UI-RECEIPT-02 publish package (root assembles; author pB). Stacked on the PRIV-QTIMER-S3 candidate 4d7b297."""
import hashlib
import json
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/test-ui-receipt-02"
OUT = UNIT / "publish"
PARENT = "4d7b29756915d7a9b3be243be53d34a90f6e2546"
sha = lambda b: hashlib.sha256(b).hexdigest()

review = (UNIT / "review-root-r1/report.md").read_bytes()
author = (UNIT / "report.md").read_bytes()
test = (UNIT / "candidate/tests/ui/test_resource_policy_ui.py").read_bytes()
doc = (UNIT / "candidate/docs/testing/g11-resource-policy-cases.md").read_bytes()
for b in (review, test, doc):
    assert b"\r" not in b and b.endswith(b"\n")
assert sha(test).startswith("89aca20b") and sha(doc).startswith("5b5c0eec")

header = f"""# TEST-UI-RECEIPT-02 resource-policy UI fixture 삭제 이력 감사 구동 검토

`tests/ui/test_resource_policy_ui.py`의 모듈 범위 `env` fixture도 결정적 tick을 위해 창 타이머를 멈춘다. 그래서 창의 `HistoryAuditCoordinator`가 하던 5초 주기 삭제 이력 감사가 돌지 않는다. 행들이 초기화 영수증의 수명(30 s)을 넘기면 다음과 같이 실패한다.
- claim·block_pending이 `DELETION_HISTORY_UNAVAILABLE`로 거부된다. fail은 acknowledgement 경로라 거부되지 않는다.
- owned-resource 행은 상태 대기 `spin`에서 시간 초과로 실패한다.

이 결함은 이미 공개된 TEST-G16S-AUDIT-01(`docs/reviews/test-g16s-audit-01-review.md`)과 같은 잠복 결함이며, rcy-claude-pb의 UI 영수증 sweep에서 찾았다. U2 tree의 원격 CI에서는 `test_ub_owned_resource_display[G11-UB-43..48]` 6건이 같은 형태로 실패했다.

수정은 행마다 창 자신의 `_request_history()`를 부르는 것이다. 감사가 시작됐으면 응답 전달까지 기다리고, 행마다 `deletion_history_status()`가 READY임을 단언한다. `audit()`은 G16 선례와 바이트 단위로 같다. 입력·ID·분모(모듈 200 node)·oracle은 바꾸지 않았고, G11 사례 문서 끝에 fixture 해석 절을 하나 더했다. 제품 source 변경은 0이다.

작성자는 rcy-claude-pb(w5:pB)다. 비작성자 검토는 오케스트레이터 rcy-claude04 세션의 하위 에이전트가 했다. 그 하위 에이전트는 작성자 세션과 산출물 생성에 관여하지 않았다. 아래에 그 검토 보고 R1을 바이트 그대로 싣고, 오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다. 작성자와 검토자가 모두 Claude이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- 검토 R1 원문: 원 파일 `build/test-ui-receipt-02/review-root-r1/report.md`, raw SHA256 `{sha(review)}`. 판정은 ACCEPTABLE, S3 1건(RCP2-R-01: 작성자 보고의 diff 줄 수 표기)이다. 아래 원문에는 RCP2-R-01이 OPEN으로 남아 있다. 작성자가 보고서를 +15/−0, +6/−0으로 정정했다(`report-correction-r1.json`, 후보 2파일 불변). 이 공개 문서 검토(p9 R1, 비작성자)가 이 commit의 numstat 15/0·6/0과 줄 수 833→848·945→951로 정정 내용을 확인했고, 오케스트레이터가 그 확인에 따라 RCP2-R-01을 종결했다. 정정된 작성자 보고는 raw SHA256 `{sha(author)}`다.
- 작성자 증거:
  - 기제 시험(수명 6 s)에서 원본은 U2와, 행마다 지연을 넣은 BASE에서 FAIL했고, 수정본은 같은 조건에서 PASS였다. 지연 없는 BASE 원본은 판별되지 않았다(192 PASS).
  - 정상 모듈 200 node는 BASE·U2 × LF·CRLF 모두 PASS였다.
  - 호출 지점 변이는 2/2 kill이었다.
  - 시험 후보 LF SHA256은 `{sha(test)}`, 사례 문서 LF SHA256은 `{sha(doc)}`다.

## 검토 R1 원문

"""
review_doc = header.encode("utf8") + review
(OUT / "candidate/docs/reviews").mkdir(parents=True, exist_ok=True)
(OUT / "candidate/docs/reviews/test-ui-receipt-02-review.md").write_bytes(review_doc)

message = (
    "test: keep the resource-policy fixture's deletion-history receipt fresh\n"
    "\n"
    "The resource-policy UI module also stops the window timer, so the\n"
    "window's periodic deletion-history audit never ran in its module-scoped\n"
    "environment. Once the rows outlived the 30 s receipt, claim and\n"
    "block_pending were refused with DELETION_HISTORY_UNAVAILABLE and the\n"
    "owned-resource rows timed out waiting for their state. Remote CI on a\n"
    "slower tree failed six of those rows.\n"
    "\n"
    "Each row now drives the window's own audit coordinator, waits for a\n"
    "started audit and asserts READY, as the device-policy module already\n"
    "does. Inputs, IDs, denominators and oracles are unchanged, and product\n"
    "code is unchanged. A shortened-lifetime harness shows the original\n"
    "fixture failing and the fixed one passing.\n"
    "\n"
    "Record the fixture interpretation in the G11 case document and the\n"
    "independent review in docs/reviews/test-ui-receipt-02-review.md.\n"
)
(OUT / "message.txt").write_text(message, "utf8", newline="\n")
files = {
    "tests/ui/test_resource_policy_ui.py": "build/test-ui-receipt-02/candidate/tests/ui/test_resource_policy_ui.py",
    "docs/testing/g11-resource-policy-cases.md": "build/test-ui-receipt-02/candidate/docs/testing/g11-resource-policy-cases.md",
    "docs/reviews/test-ui-receipt-02-review.md": "build/test-ui-receipt-02/publish/candidate/docs/reviews/test-ui-receipt-02-review.md",
}
(OUT / "publish-spec.json").write_text(json.dumps({
    "branch": "task/test-ui-receipt-02-publish-r2", "parent": PARENT,
    "message_file": "build/test-ui-receipt-02/publish/message.txt", "files": files}, indent=2) + "\n", "utf8")
print("review", len(review_doc), sha(review_doc))
print("message", sha(message.encode()))
