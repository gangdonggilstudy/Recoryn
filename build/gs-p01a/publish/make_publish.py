"""GS-P01a publish package (root assembles; authors pA design + p9 implementation). Stacked on G09a-D28-G1U r3 9b7ad0a."""
import hashlib
import json
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/gs-p01a"
OUT = UNIT / "publish"
PARENT = "9b7ad0a8c85d7e6ddbd2a922e80c185bbe1af13c"
sha = lambda b: hashlib.sha256(b).hexdigest()

r1 = (UNIT / "review-root-r1/report.md").read_bytes()
r2 = (UNIT / "review-root-r2/report.md").read_bytes()
author = (UNIT / "r2/report.md").read_bytes()
cand = UNIT / "r2/candidate"
files_src = {
    "src/recoryn/ui/privacy.py": ("ba778379", cand / "src/recoryn/ui/privacy.py"),
    "tests/ui/test_gsp01a_consent_status_ui.py": ("ac83599c", cand / "tests/ui/test_gsp01a_consent_status_ui.py"),
    "tests/ui/test_secret_lifetime_ui.py": ("89007a69", cand / "tests/ui/test_secret_lifetime_ui.py"),
    "docs/testing/gs-p01a-consent-status-cases.md": ("1bfcfb97", cand / "docs/testing/gs-p01a-consent-status-cases.md"),
}
for b in (r1, r2):
    assert b"\r" not in b and b.endswith(b"\n")
for rel, (pre, src) in files_src.items():
    b = src.read_bytes()
    assert b"\r" not in b and b.endswith(b"\n"), rel
    assert sha(b).startswith(pre), rel

header = f"""# GS-P01a 동의 패널 status 문맥 일치(G02B-01) 검토

동의 패널(`PrivacyPanel`)의 status가 현재 선택·범위 문맥의 사실과 어긋나는 네 경우를 닫는다.
- 세션 세대가 바뀌면 응답 전까지 "확인 중"을 보인다(C-G1).
- 선택 대기 중에는 대기 문구를 보인다(C-G2). 같은 문맥 오류가 있으면 오류가 우선한다(명시 예외, 검토 GPA-R1-02).
- 오류 표시는 세대 변경 때 모두, 범위·데이터 종류 변경 때 그 종류만 지운다(C-G3).
- 범위·데이터 종류를 바꾸면 그 종류의 캐시를 버리고 명령 nonce를 바꿔 이전 문맥 응답을 적용하지 않는다(C-G3b·C-G4, GD-23 A·GD-04 A).
- 동의를 철회하거나 다시 확인하라고 요구하지 않는다(C-G5). 전송·동의 저장 쓰기·네트워크는 바뀌지 않았다.

변경 파일은 4개다.
- `src/recoryn/ui/privacy.py`
- 새 `tests/ui/test_gsp01a_consent_status_ui.py`: 계약 r4 열거 276행과 ID 시험 1행. BASE에서 220행이 FAIL하고, 후보에서 LF·CRLF 각 277 PASS다.
- `tests/ui/test_secret_lifetime_ui.py`: 869행 한 줄은 GD-04 A가 의도적으로 바꾸는 BASE 동작(범위 변경 뒤 캐시 유지)을 고정한 단언이어서 고쳤다. 그 결과 이 회귀 시험이 PRIVR-01 계열 helper 결함을 놓치게 되어(검토 GPA-R1-01), 같은 intent 재요청으로 낡은 캐시를 보존하는 node 하나를 더했다. 이 node는 BASE·후보 두 판에서 PRIVR-01 계열 helper를 고정 단언으로 잡는다.
- `docs/testing/gs-p01a-consent-status-cases.md`: 경우의 수와 결과. 문서 머리말의 BASE `4d7b297`과 main `ddbb909`의 차이 3파일은 이 단위의 파일과 실행 모듈 밖이다(검토 R2 O-1).

이 문서는 비작성자 검토 R1·R2를 싣는다. 두 검토는 모두 오케스트레이터 rcy-claude04의 하위 에이전트가 했다. 하위 에이전트의 .md 쓰기를 하네스가 막아서 오케스트레이터가 증거 hash를 대조한 뒤 원 파일에 저장했다. R1 원 파일은 저장할 때 오케스트레이터가 요약 형태로 줄였고, 아래에는 그 원 파일을 바이트 그대로 싣는다. 작성자는 rcy-claude-pa(조사·설계)와 rcy-claude-p9(이어받은 뒤 구현)이고, 검토자는 두 작성자와 다르다. 모두 Claude이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- R1 원문: 원 파일 `build/gs-p01a/review-root-r1/report.md`, raw SHA256 `{sha(r1)}`. CHANGES_REQUESTED, S2 1 / S3 3. 제품은 계약대로이고 신규 277 node를 독립 재현했다(BASE 220 FAIL, 후보 277 PASS). 검토자가 새로 만든 변이 7개 중 6개가 신규 모듈에서 KILLED였고, RM-5는 관련 6모듈에서 55건 KILLED였다(suite 수준 검출, 검토 PUB-PB-01 반영). GPA-R1-01은 869행 판별력, 02~04는 문서·계약 문구다.
- R2 원문: 원 파일 `build/gs-p01a/review-root-r2/report.md`, raw SHA256 `{sha(r2)}`. ACCEPTABLE, GPA-R1-01~04와 RM-5 메모 모두 CLOSED다.
- 오케스트레이터 판정: `build/gs-p01a/decisions-r2.json`(GPA-R1-01은 node 추가안 (a), 02는 명시 예외로 기록하고 계약 문구는 다음 판으로 이월).
- 작성자 증거: `build/gs-p01a/r2/report.md`, raw SHA256 `{sha(author)}`.
  - 관련 12모듈 LF·CRLF 각 2518 PASS, 13번째 관련 모듈 LF·CRLF 각 72 PASS
  - r1 HEAVY v2: 작성자 변이 10/10 KILLED, a11y 1254 LF·CRLF 0 FAIL
  - 정적 3종 PASS
""" + "".join(f"  - {rel} LF SHA256 `{sha(src.read_bytes())}`\n" for rel, (_, src) in files_src.items()) + """
## 검토 R1 원문

"""
review = header.encode("utf8") + r1 + "\n## 검토 R2 원문\n\n".encode("utf8") + r2
(OUT / "candidate/docs/reviews").mkdir(parents=True, exist_ok=True)
(OUT / "candidate/docs/reviews/gs-p01a-consent-status-review.md").write_bytes(review)

message = (
    "fix: keep the consent panel status in step with its context\n"
    "\n"
    "The consent panel could show a status that belonged to a previous\n"
    "session, scope or data kind. It now shows checking until the new\n"
    "context answers, shows the pending wording while a selection is\n"
    "pending, clears stale errors when the context changes, and drops the\n"
    "cached view and the command nonce of a kind whose scope or data kind\n"
    "changed so late replies from the old context are ignored. Consent is\n"
    "never revoked or re-requested by these changes, and nothing is sent.\n"
    "\n"
    "Add 277 rows for the enumerated cases. Update one assertion in the\n"
    "secret lifetime test that pinned the old cached view, and add a node\n"
    "that keeps a stale cached view through a same-intent refresh so the\n"
    "settle helper still cannot report a masked view as done. Record the\n"
    "cases in docs/testing/gs-p01a-consent-status-cases.md and the\n"
    "independent reviews in docs/reviews/gs-p01a-consent-status-review.md.\n"
)
(OUT / "message.txt").write_text(message, "utf8", newline="\n")
files = {rel: str(src.relative_to(REPO)).replace("\\", "/") for rel, (_, src) in files_src.items()}
files["docs/reviews/gs-p01a-consent-status-review.md"] = "build/gs-p01a/publish/candidate/docs/reviews/gs-p01a-consent-status-review.md"
(OUT / "publish-spec.json").write_text(json.dumps({
    "branch": "task/gs-p01a-publish-r2", "parent": PARENT,
    "message_file": "build/gs-p01a/publish/message.txt", "files": files}, indent=2) + "\n", "utf8")
print("files", len(files), "review", len(review), sha(review))
print("message", sha(message.encode()))
