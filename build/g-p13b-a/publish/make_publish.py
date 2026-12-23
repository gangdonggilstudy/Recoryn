"""G-P13b-a publish package (root assembles; author p9; reviews: pB R1 + root non-author r2 recheck). Stacked on c-f."""
import hashlib
import json
import sys
from pathlib import Path

REPO = Path("D:/project/Recoryn")
sha = lambda b: hashlib.sha256(b).hexdigest()
PARENT = sys.argv[1]
UNIT = REPO / "build/g-p13b-a"
branch = "task/g-p13b-a-publish-r3"
contract = (REPO / "build/g-p13b-contract/r2/contract.md").read_bytes()
dec2 = (REPO / "build/g-p13b-contract/decisions-r2.json").read_bytes()
dec5 = (REPO / "build/g-p13b-contract/decisions-r5.json").read_bytes()
r1 = (UNIT / "review-pb-r1/report.md").read_bytes()
rc = (UNIT / "r2-recheck-root/report.md").read_bytes()
author1 = (UNIT / "report.md").read_bytes(); author2 = (UNIT / "r2/report.md").read_bytes()
base_doc = (REPO / "build/g-p13b-ci/publish/compose/g13-manual-model-cases.md").read_bytes()
a_doc = (UNIT / "r2/candidate/docs/testing/g13-manual-model-cases.md").read_bytes()
cf_doc = (REPO / "build/g-p13b-cf/r2/g13-manual-model-cases.md").read_bytes()
assert a_doc.startswith(base_doc) and cf_doc.startswith(base_doc)
section = a_doc[len(base_doc):]
OUT = UNIT / "publish"
(OUT / "compose").mkdir(parents=True, exist_ok=True)
composed = OUT / "compose/g13-manual-model-cases.md"
composed.write_bytes(cf_doc + section)
cand = UNIT / "r2/candidate"
files_src = {
    "src/recoryn/models/_artifact_io.py": cand / "src/recoryn/models/_artifact_io.py",
    "src/recoryn/ui/models.py": cand / "src/recoryn/ui/models.py",
    "tests/unit/test_manual_models.py": cand / "tests/unit/test_manual_models.py",
    "tests/ui/test_manual_model_ui.py": cand / "tests/ui/test_manual_model_ui.py",
    "docs/testing/g13-manual-model-cases.md": composed,
}
for b in (r1, rc):
    assert b"\r" not in b and b.endswith(b"\n")
for rel, src in files_src.items():
    b = src.read_bytes(); assert b"\r" not in b and b.endswith(b"\n"), rel
review_path = "docs/reviews/g-p13b-a-review.md"
title = "G-P13b-a 대기 봉인 사본의 해제 조건(G13R1-01~03) 검토"
body = ("G-P13b 계약 r2의 단위 a다. 임시 볼륨의 여유가 예비량 − 256 MiB 아래로 내려가면 UI 정리 tick이 그 볼륨의 대기 봉인 사본을 닫고, 그다음 정리 대기 수를 센다(판정 O-1). "
        "모든 볼륨 조회가 닫기보다 먼저이고, 사용 중 사본은 어떤 해제 경로도 닫지 않는다. 재사용 직전에는 사본 폴더의 이름 목록을 소유 이름과 대조한다. 불일치이면 대기 사본은 retire하고 새로 복제하며, 쓰는 중인 사본이면 `MODEL_CHECKSUM_MISMATCH/BUNDLE_CHANGED`로 거부한다(판정 R2-01). "
        "예비량 식은 `_reserve_bytes` 한 벌을 복제와 해제가 함께 쓴다. 행은 22개다(계약 21 + r2의 A-22).")
header = (f"# {title}\n\n{body}\n\n"
          "이 문서는 두 비작성자 검토를 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다.\n\n"
          "- 검토 R1: rcy-claude-pb가 기준 8e4e533에서 했다. ACCEPTABLE이고 S3 1건(GPA-PB-01, O-1 순서를 고정하는 행 없음)이었다. 제품 2파일과 unit 시험은 root gate 167ceb5와 bytes가 같고, 그 gate에서 CI 3개 job이 모두 성공했다. ui 시험은 r2에서 A-22를 더해 gate 판과 다르며, 그 판은 작성자 r2와 root 재확인의 로컬 실행(8a11ecf, 1172/1172)으로 돌았다. 공개 commit의 원격 CI가 A-22를 포함해 다시 돈다(p8 공개 문서 검토 S3-1 반영).\n"
          "- r2 재확인: 작성자 r2가 A-22를 더했다. root가 배정한 다른 비작성자 하위 에이전트가 main 8a11ecf에서 다시 확인했고, RECHECK_PASS(GPA-PB-01 CLOSED)다.\n"
          "- 재확인의 새 S3 GPA-RC-01(정리 대기가 있을 때 tick 해제를 고정하는 행 없음, 제품 결함 아님)은 판정 decisions-r5에 따라 같은 파일을 쓰는 다음 단위 G-P13b-b의 첫 행으로 넘겼다. 담당은 p9이고, 기한은 b 공개 전이다.\n"
          "- 작성자 rcy-claude-p9는 G-P13b 계약의 작성자이기도 하다. 검토자는 작성자와 다른 세션이다. 모두 Claude이므로 D06 예외다. 인간 전문가나 실제 디스크·실장비 검증을 대체하지 않는다.\n\n"
          f"- R1 원문: 원 파일 `{(UNIT / 'review-pb-r1/report.md').relative_to(REPO).as_posix()}`, raw SHA256 `{sha(r1)}`.\n"
          f"- r2 재확인 원문: 원 파일 `{(UNIT / 'r2-recheck-root/report.md').relative_to(REPO).as_posix()}`, raw SHA256 `{sha(rc)}`.\n"
          f"- 작성자 증거: `build/g-p13b-a/report.md` `{sha(author1)}`, `build/g-p13b-a/r2/report.md` `{sha(author2)}`.\n"
          f"- 계약과 판정: `build/g-p13b-contract/r2/contract.md` `{sha(contract)}`, `decisions-r2.json` `{sha(dec2)}`, `decisions-r5.json` `{sha(dec5)}`.\n"
          "- 사례 문서는 앞 단위(c-f)까지의 문서 bytes 뒤에 이 단위의 절만 덧붙였다. 절 bytes는 작성자 r2 문서의 절과 같다.\n"
          "- 공개 파일(이 commit, LF SHA256):\n"
          + "".join(f"  - {rel} `{sha(src.read_bytes())}`\n" for rel, src in files_src.items())
          + "\n## 검토 R1 원문\n\n")
review = header.encode("utf8") + r1 + "\n## r2 재확인 원문\n\n".encode("utf8") + rc
(OUT / "candidate/docs/reviews").mkdir(parents=True, exist_ok=True)
rp = OUT / "candidate" / review_path; rp.write_bytes(review)
message = ("fix: release idle model copies when temp space runs low\n\n"
           "Idle sealed copies of a manual model stayed in the temporary folder\n"
           "whatever the free space. The cleanup tick now closes every idle copy\n"
           "on a volume whose free space is below the copy reserve minus 256 MiB,\n"
           "checks all volumes before closing any copy, and then counts the copies\n"
           "still waiting for cleanup. Copies in use are never closed. Before a\n"
           "sealed copy is reused its file list is checked again: a changed idle\n"
           "copy is retired and copied afresh, and a changed copy in use refuses\n"
           "the job with BUNDLE_CHANGED. Model files, confirmations and recording\n"
           "are unchanged.\n\n"
           "Add 22 rows, record the cases in docs/testing/g13-manual-model-cases.md,\n"
           "and the independent reviews in docs/reviews/g-p13b-a-review.md.\n")
(OUT / "message.txt").write_text(message, "utf8", newline="\n")
files = {rel: src.relative_to(REPO).as_posix() for rel, src in files_src.items()}
files[review_path] = rp.relative_to(REPO).as_posix()
(OUT / "publish-spec.json").write_text(json.dumps({"branch": branch, "parent": PARENT, "message_file": (OUT / "message.txt").relative_to(REPO).as_posix(), "files": files}, indent=2) + "\n", "utf8")
print("a files", len(files), "review", len(review), sha(review)[:12], "doc", sha(composed.read_bytes())[:12])
