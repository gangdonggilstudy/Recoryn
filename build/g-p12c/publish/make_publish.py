"""G-P12c publish package (root assembles; scope p8, implementation pA r1 / p8 r2-r2b, review pB). Stacked on GS-P01b r2 8e4e533."""
import hashlib
import json
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/g-p12c"
OUT = UNIT / "publish"
PARENT = "8e4e533843b2192cd8ea23929fdb7eaf43b037a7"
sha = lambda b: hashlib.sha256(b).hexdigest()
r1 = (UNIT / "review-pb-r1/report.md").read_bytes()
r2 = (UNIT / "review-pb-r2/report.md").read_bytes()
a1 = (UNIT / "impl/report.md").read_bytes()
a2 = (UNIT / "r2/report.md").read_bytes()
a2b = (UNIT / "r2b/report.md").read_bytes()
decs = {n: (UNIT / f"decisions-{n}.json").read_bytes() for n in ("r1", "r2", "r3", "r4")}
files_src = {
    "src/recoryn/ui/content.py": ("3cd3ef3e", UNIT / "r2/candidate/src/recoryn/ui/content.py"),
    "tests/ui/test_content_deletion_slots_ui.py": ("4845e885", UNIT / "r2b/candidate/tests/ui/test_content_deletion_slots_ui.py"),
    "docs/testing/g12-basis-a11y-cases.md": ("ef66b933", UNIT / "r2b/candidate/docs/testing/g12-basis-a11y-cases.md"),
}
for b in (r1, r2):
    assert b"\r" not in b and b.endswith(b"\n")
for rel, (pre, src) in files_src.items():
    b = src.read_bytes()
    assert b"\r" not in b and b.endswith(b"\n") and sha(b).startswith(pre), rel
header = f"""# G-P12c 내용 패널 삭제 계열 읽기 실패(G12R-11) 검토

내용 패널(`ContentPanel`)의 slot이 삭제 계열 읽기 거부를 밖으로 내던 다섯 경로를 닫는다.
- 삭제 의도(`StateConflict`의 정확한 args)와 삭제 이력 확인 불가(`DELETION_HISTORY_UNAVAILABLE`)는 각자의 code 기준 문구로 보인다. 메시지 문자열은 파싱하지 않는다.
- 폴더만 남은 세션의 `KeyError`는 삭제 문구와 분리한 별도 문구로 보인다. 거짓 삭제 안내는 0이다.
- 그 밖의 읽기 실패는 넷째 일반 문구로 보인다.
- 버전 선택 완료 경로도 같은 규칙을 따른다.
- 알림은 기존 `SELECTION_CONFLICT`를 다시 쓴다.
- 세션이 없는 상태에서는 빈 전사 권유("…전체 전사를 실행하세요") 대신 무세션 문구를 쓴다. 권유는 살아 있는 세션에 revision이 정말 없을 때만 나온다. 이로써 GS-P01b의 알려진 잔여 DEF-GS01-AP1W를 닫는다.
- 결합 상태에서도 삭제 사실을 잃지 않는다. 결합 상태는 load가 삭제 거부를 흡수한 뒤 GS-P01b가 reset하는 경우다.
- 전송, 녹음, 저장 경로는 바뀌지 않았다.

변경 파일은 3개다.
- `src/recoryn/ui/content.py`
- 새 `tests/ui/test_content_deletion_slots_ui.py`: 38행, 수집 47이다.
  - 공개 순서 stack(main → X1 → GS-P01b → G-P12c)에서 LF·CRLF 47/47이다.
  - BASE content에서는 39 FAIL / 8 PASS다.
  - T 행은 GS-P01b의 비동기 선택 읽기가 끝난 뒤 결함을 넣는다(r2b).
- `docs/testing/g12-basis-a11y-cases.md`의 G-P12c 절: 경우의 수, 변이 실측, 알려진 잔여 OBS-G12C-1(content 내부 slot의 `OSError`·`sqlite3.Error`, 담당 P10)을 적었다.

이 문서는 비작성자 검토 R1·R2(rcy-claude-pb)를 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다.
- 범위 작성자는 rcy-claude-p8이다.
- 구현 작성자는 r1이 rcy-claude-pa, r2·r2b가 rcy-claude-p8이다.
- 검토자는 어느 작성자와도 다른 세션이다.
- 모두 Claude이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- R1 원문: 원 파일 `build/g-p12c/review-pb-r1/report.md`, raw SHA256 `{sha(r1)}`. ACCEPTABLE, S3 2.
  - GP12C-PB-01: 공개 순서 stack의 결합 상태
  - GP12C-PB-02: 서술 정밀도
- R2 원문: 원 파일 `build/g-p12c/review-pb-r2/report.md`, raw SHA256 `{sha(r2)}`. ACCEPTABLE(r2 + r2b), 남은 발견 0.
- 오케스트레이터 판정(raw SHA256):
  - decisions-r1 `{sha(decs["r1"])}`
  - decisions-r2 `{sha(decs["r2"])}`
  - decisions-r3 `{sha(decs["r3"])}`
  - decisions-r4 `{sha(decs["r4"])}`
- 작성자 증거(raw SHA256):
  - `build/g-p12c/impl/report.md` `{sha(a1)}`
  - `build/g-p12c/r2/report.md` `{sha(a2)}`
    - HEAVY: stack에서 a11y 1254 LF·CRLF PASS
    - r1 변이 MG-* 14/14 KILLED, 새 변이 3/3 KILLED
    - 관련 33 모듈 LF·CRLF 각 4,293 PASS
  - `build/g-p12c/r2b/report.md` `{sha(a2b)}`
- 공개 파일(이 commit, LF SHA256):
""" + "".join(f"  - {rel} `{sha(src.read_bytes())}`\n" for rel, (_, src) in files_src.items()) + """
## 검토 R1 원문

"""
review = header.encode("utf8") + r1 + "\n## 검토 R2 원문\n\n".encode("utf8") + r2
(OUT / "candidate/docs/reviews").mkdir(parents=True, exist_ok=True)
(OUT / "candidate/docs/reviews/g-p12c-content-deletion-slots-review.md").write_bytes(review)
message = (
    "fix: keep content panel slots safe on deletion-family read failures\n"
    "\n"
    "Five content panel paths let a refused read escape the slot when the\n"
    "selected session was being deleted, its deletion history could not be\n"
    "verified, or only its folder was left. Each now shows a closed wording:\n"
    "deletion intent and history are classified by exact arguments, a missing\n"
    "session gets its own wording instead of a deletion notice, and other\n"
    "read failures get a generic one. Version selection follows the same\n"
    "rule. With no session the panel no longer suggests running a full\n"
    "transcription, and a combined deletion and failed selection keeps the\n"
    "deletion fact. Nothing is sent and recording paths are unchanged.\n"
    "\n"
    "Add 47 collected rows, record the cases in\n"
    "docs/testing/g12-basis-a11y-cases.md, and the independent reviews in\n"
    "docs/reviews/g-p12c-content-deletion-slots-review.md.\n"
)
(OUT / "message.txt").write_text(message, "utf8", newline="\n")
files = {rel: str(src.relative_to(REPO)).replace("\\", "/") for rel, (_, src) in files_src.items()}
files["docs/reviews/g-p12c-content-deletion-slots-review.md"] = "build/g-p12c/publish/candidate/docs/reviews/g-p12c-content-deletion-slots-review.md"
(OUT / "publish-spec.json").write_text(json.dumps({"branch": "task/g-p12c-publish", "parent": PARENT,
    "message_file": "build/g-p12c/publish/message.txt", "files": files}, indent=2) + "\n", "utf8")
print("files", len(files), "review", len(review), sha(review))
