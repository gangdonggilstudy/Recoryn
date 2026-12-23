"""GS-P03b publish package (root assembles; author p9; reviews root subagents R1/R2). Stacked on G-P12c dbff6b4."""
import hashlib
import json
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/gs-p03b"
OUT = UNIT / "publish"
PARENT = "dbff6b44263122ac81375e1c7e83154fba619f8d"
sha = lambda b: hashlib.sha256(b).hexdigest()
r1 = (UNIT / "review-root-r1/report.md").read_bytes()
r2 = (UNIT / "review-root-r2/report.md").read_bytes()
a1 = (UNIT / "report.md").read_bytes()
a2 = (UNIT / "r2/report.md").read_bytes()
d1 = (UNIT / "decisions-r1.json").read_bytes()
c4 = (REPO / "build/gs-p03-contract/r4/contract.md").read_bytes()
d5 = (REPO / "build/gs-p03-contract/decisions-r5.json").read_bytes()
cand = UNIT / "r2/candidate"
files_src = {
    "tests/e2e/test_gsp03b_cli_output.py": ("db8cfbf1", cand / "tests/e2e/test_gsp03b_cli_output.py"),
    "tests/ui/test_gsp03b_output_ui.py": ("6f6c3d4e", cand / "tests/ui/test_gsp03b_output_ui.py"),
    "docs/testing/gs-p03b-cli-output-cases.md": ("4e26d8bd", cand / "docs/testing/gs-p03b-cli-output-cases.md"),
}
for b in (r1, r2):
    assert b"\r" not in b and b.endswith(b"\n")
for rel, (pre, src) in files_src.items():
    b = src.read_bytes()
    assert b"\r" not in b and b.endswith(b"\n") and sha(b).startswith(pre), rel
header = f"""# GS-P03b CLI·오디오 export 출력 회귀 시험 검토

GS-P03 계약 r4의 단위 b다. 제품 코드는 바꾸지 않고, 현재 동작을 고정하는 시험만 더한다. 다음 단위들이 출력 경로를 바꿀 때 회귀를 잡기 위해서다: G-P09b(reader 수명), G-P10(export 형식), GS-P03c(catch-all).
- CR 5행: 기본 root와 GUI의 기본 root 결정을 고정한다. HOME·USERPROFILE을 patch하고 홈 생성 0을 단언한다.
- CE 41행: 명령 8종 × 오류 5종 + KBI. 출력 키 집합, `code`, `error` 이름, `message`를 손으로 만든 표와 대조한다. stdout·stderr에 canary·Traceback이 없음을 확인한다.
- RE 6행: 관계 oracle이다. 같은 세션을 두 대상에 export하고 `export.json`을 뺀 상대 경로 → sha256 사상이 같은지 본다. `export.json`은 parse해 비교한다. 원본 미디어 불변, 미리 있는 빈 디렉터리, UNC 거부(경로 접근·폴더 생성 0), 라이브러리 밖 junction 거부를 확인한다.

단위의 변경 파일은 3개다. 새 `tests/e2e/test_gsp03b_cli_output.py`(49행), 새 `tests/ui/test_gsp03b_output_ui.py`(3행), 새 `docs/testing/gs-p03b-cli-output-cases.md`. 이 검토 문서는 공개용으로 함께 싣는다(검토 S3-1 반영). 두 시험 파일은 import 순서 때문에 같은 commit으로 공개한다. 이 단위는 G-P09b 착수 전에 공개한다(판정 decisions-r5).

이 문서는 비작성자 검토 R1·R2를 바이트 그대로 싣는다. 두 검토는 오케스트레이터 rcy-claude04의 하위 에이전트가 했다. 하위 에이전트의 .md 쓰기는 하네스가 막았다. 그래서 오케스트레이터가 증거 hash를 대조한 뒤 원 파일에 저장했다. 오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다. 작성자는 rcy-claude-p9다. 계약은 rcy-claude-pb(r1)와 rcy-claude-p9(r2~r4)가 썼다. 검토자는 이들과 다른 세션이다. 모두 Claude이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- R1 원문: 원 파일 `build/gs-p03b/review-root-r1/report.md`, raw SHA256 `{sha(r1)}`. ACCEPTABLE, S3 5건(stderr 점검, 폴더 생성 0, 미디어 불변, 파일 수, marker).
- R2 원문: 원 파일 `build/gs-p03b/review-root-r2/report.md`, raw SHA256 `{sha(r2)}`. ACCEPTABLE, 남은 발견 0. 강화한 단언이 mkdir-first 변이와 stderr 누출 probe를 잡는다.
- 계약·판정(raw SHA256):
  - `build/gs-p03-contract/r4/contract.md` `{sha(c4)}`
  - `build/gs-p03-contract/decisions-r5.json` `{sha(d5)}`
  - `build/gs-p03b/decisions-r1.json` `{sha(d1)}`
- 작성자 증거(raw SHA256):
  - `build/gs-p03b/report.md` `{sha(a1)}`
  - `build/gs-p03b/r2/report.md` `{sha(a2)}`
  - 결과: HEAD e76cf56 LF·CRLF 52/52, 필수 변이 MB-01·02·04·05·07 KILLED
- 공개 파일(이 commit, LF SHA256):
""" + "".join(f"  - {rel} `{sha(src.read_bytes())}`\n" for rel, (_, src) in files_src.items()) + """
## 검토 R1 원문

"""
review = header.encode("utf8") + r1 + "\n## 검토 R2 원문\n\n".encode("utf8") + r2
(OUT / "candidate/docs/reviews").mkdir(parents=True, exist_ok=True)
(OUT / "candidate/docs/reviews/gs-p03b-cli-output-review.md").write_bytes(review)
message = (
    "test: pin CLI and audio export output before the export changes\n"
    "\n"
    "Pin the current CLI output contract so the coming reader-lifetime,\n"
    "export-format and catch-all units cannot change it unnoticed. The rows\n"
    "cover the default library root for the CLI and the GUI, the closed\n"
    "error payload of eight commands for five error kinds and keyboard\n"
    "interrupt, and relational audio export checks: two targets give the\n"
    "same files apart from export.json, the original media stays unchanged,\n"
    "an existing empty directory and junctions outside the library are\n"
    "refused, and UNC targets are refused before any path access. No\n"
    "product code changes.\n"
    "\n"
    "Add 52 rows, record the cases in docs/testing/gs-p03b-cli-output-cases.md,\n"
    "and the independent reviews in docs/reviews/gs-p03b-cli-output-review.md.\n"
)
(OUT / "message.txt").write_text(message, "utf8", newline="\n")
files = {rel: str(src.relative_to(REPO)).replace("\\", "/") for rel, (_, src) in files_src.items()}
files["docs/reviews/gs-p03b-cli-output-review.md"] = "build/gs-p03b/publish/candidate/docs/reviews/gs-p03b-cli-output-review.md"
(OUT / "publish-spec.json").write_text(json.dumps({"branch": "task/gs-p03b-publish-r2", "parent": PARENT,
    "message_file": "build/gs-p03b/publish/message.txt", "files": files}, indent=2) + "\n", "utf8")
print("files", len(files), "review", len(review), sha(review))
