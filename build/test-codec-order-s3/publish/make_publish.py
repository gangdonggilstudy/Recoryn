"""TEST-CODEC-ORDER-S3 publish package (root assembles; diagnosis root subagent, implementation pB, review pA). Stacked on GS-P01a 70e77ee."""
import hashlib
import json
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/test-codec-order-s3"
OUT = UNIT / "publish"
PARENT = "ceed8587eba5336e93e78fc9fd47d783c278b065"
sha = lambda b: hashlib.sha256(b).hexdigest()

diag = (UNIT / "report.md").read_bytes()
rev = (UNIT / "review-pa-r1/report.md").read_bytes()
author = (UNIT / "impl/report.md").read_bytes()
decision = (UNIT / "decision-r1.json").read_bytes()
manifest = json.loads((UNIT / "impl/candidate-manifest.json").read_text("utf8"))
files = {}
for rel, meta in manifest.items():
    if rel.startswith("_"):
        continue
    src = UNIT / "impl/candidate" / rel
    b = src.read_bytes()
    assert b"\r" not in b and b.endswith(b"\n"), rel
    assert sha(b) == meta["lf_sha256"], rel
    files[rel] = str(src.relative_to(REPO)).replace("\\", "/")
assert len(files) == 4
for b in (diag, rev):
    assert b"\r" not in b and b.endswith(b"\n")

header = f"""# TEST-CODEC-ORDER-S3 관리 codec 무I/O 순서 의존 수정 검토

관리 codec은 계약상 파일 I/O를 하지 않아야 한다. 그런데 `schema.py:933`의 길이 검사가 처음 불릴 때 Python codec 조회(`utf-16-le`)를 하고, PySide6의 `__feature_import__` hook이 깔린 프로세스에서는 그 첫 조회가 무I/O guard 안에서 import I/O를 일으켰다. 그래서 시험 수집 순서에 따라 36개 node가 실패했다(U2OBS17). 제품 앱도 첫 호출에서 같은 I/O를 하므로 시험 쪽 예열(안 b)은 기각했고, 제품 쪽 수정(안 a2)을 택했다(판정 `build/test-codec-order-s3/decision-r1.json`, raw SHA256 `{sha(decision)}`). 심각도는 S3(데이터 피해 없는 계약 위반)다.

수정과 시험:
- `src/recoryn/schema.py`: 933행 한 줄을 codec 없는 UTF-16 길이 계산으로 제자리 교체했다. 줄 수 3988을 유지해 D18 native-memory 좌표가 바뀌지 않는다.
- `tests/fixtures/g09_inventory_native_memory_literals_v1.json`: source hash를 G1U 최종본 위에서 다시 결속했다.
- `tests/unit/test_schema_catalog.py`: fixture loader에 G1U 복원 고리를 하나 더했다.
- 새 `tests/integration/test_management_codec_no_io.py`: 새 subprocess에서 PySide6 hook과 합성 hook을 깔고 관리 codec이 I/O를 하지 않음을 확인한다. 길이 경계 행도 둔다. LF·CRLF 각 18 PASS다.

진단 BASE에서 36개 node가 순서 의존으로 실패했고, 후보에서는 같은 순서로 37 PASS다.

진단은 오케스트레이터 rcy-claude04의 하위 에이전트가, 구현은 rcy-claude-pb가, 비작성자 검토는 rcy-claude-pa가 했다. 아래에는 진단 보고와 검토 R1을 바이트 그대로 싣는다. 진단 보고는 하위 에이전트의 .md 쓰기를 하네스가 막아 오케스트레이터가 증거를 대조한 뒤 원 파일에 저장했다. 오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다. 모두 Claude 세션이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- 진단 원문: 원 파일 `build/test-codec-order-s3/report.md`, raw SHA256 `{sha(diag)}`. REPRODUCED.
- 검토 R1 원문: 원 파일 `build/test-codec-order-s3/review-pa-r1/report.md`, raw SHA256 `{sha(rev)}`. ACCEPTABLE, S0~S3 모두 0. 의미 동치, 좌표 불변, rebinding, 무I/O 시험 판별력(변이 6/6 KILLED), 순서 재현 해소를 직접 확인했다.
- 작성자 증거: `build/test-codec-order-s3/impl/report.md`, raw SHA256 `{sha(author)}`.
""" + "".join(f"  - {rel} LF SHA256 `{manifest[rel]['lf_sha256']}`\n" for rel in files) + """
## 진단 원문

"""
review = header.encode("utf8") + diag + "\n## 검토 R1 원문\n\n".encode("utf8") + rev
(OUT / "candidate/docs/reviews").mkdir(parents=True, exist_ok=True)
(OUT / "candidate/docs/reviews/test-codec-order-s3-review.md").write_bytes(review)
files["docs/reviews/test-codec-order-s3-review.md"] = "build/test-codec-order-s3/publish/candidate/docs/reviews/test-codec-order-s3-review.md"

message = (
    "fix: keep the management codec free of file I/O\n"
    "\n"
    "The first length check in the management codec looked up the utf-16-le\n"
    "codec. In a process with the PySide6 feature import hook that first\n"
    "lookup performed import I/O inside the no-I/O guard, so 36 tests failed\n"
    "depending on collection order, and the application did the same I/O on\n"
    "its first call.\n"
    "\n"
    "Compute the UTF-16 length without a codec lookup, in place so the line\n"
    "count and the native-memory coordinates stay the same. Rebind the\n"
    "fixture source hash on top of the G1U layout, extend the loader, and\n"
    "add fresh-subprocess rows with the PySide6 and a synthetic hook plus\n"
    "length boundary rows. Record the diagnosis and the independent review\n"
    "in docs/reviews/test-codec-order-s3-review.md.\n"
)
(OUT / "message.txt").write_text(message, "utf8", newline="\n")
(OUT / "publish-spec.json").write_text(json.dumps({
    "branch": "task/test-codec-order-s3-publish-r2", "parent": PARENT,
    "message_file": "build/test-codec-order-s3/publish/message.txt", "files": files, "max_bytes": 6000000}, indent=2) + "\n", "utf8")
print("files", len(files), "review", len(review), sha(review))
