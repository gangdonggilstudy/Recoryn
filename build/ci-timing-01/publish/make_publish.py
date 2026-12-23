"""CI-TIMING-01 publish package (root assembles; author p8; reviews: root non-author R1 + r2 recheck). Stacked on G-P13b-a r2."""
import hashlib
import json
import sys
from pathlib import Path

REPO = Path("D:/project/Recoryn")
sha = lambda b: hashlib.sha256(b).hexdigest()
PARENT = sys.argv[1]
UNIT = REPO / "build/ci-timing-01"
branch = "task/ci-timing-01-publish-r2"
r1 = (UNIT / "review-root-r1/report.md").read_bytes()
rc = (UNIT / "r2-recheck-root/report.md").read_bytes()
author1 = (UNIT / "report.md").read_bytes(); author2 = (UNIT / "r2/report.md").read_bytes()
dec2 = (UNIT / "decisions-r2.json").read_bytes(); dec3 = (UNIT / "decisions-r3.json").read_bytes()
files_src = {
    "tests/integration/test_seal_mutex.py": UNIT / "r2/candidate/tests/integration/test_seal_mutex.py",
    "docs/testing/g15-seal-mutex-cases.md": UNIT / "r2/candidate/docs/testing/g15-seal-mutex-cases.md",
}
for b in (r1, rc):
    assert b"\r" not in b and b.endswith(b"\n")
for rel, src in files_src.items():
    b = src.read_bytes(); assert b"\r" not in b and b.endswith(b"\n"), rel
OUT = UNIT / "publish"
review_path = "docs/reviews/ci-timing-01-review.md"
title = "CI-TIMING-01 G15 지연 판정을 sealer 귀속 보유로 바꾼 시험 정정 검토"
body = ("G15 지연 행(`test_seal_mutex.py` LAT)은 sealer가 root mutex를 쥔 시간을 벽시계로 쟀다. 그래서 CI runner에서 sealer의 벽시계 보유가 0.52·0.82·3.61초로 길어져 G15 회귀가 없어도 실패했다. 가장 유력한 원인은 lock 안 SQLite commit이지만, 성분별로 측정하지는 않았다(사례 문서 §18, pB 공개 문서 검토 CITPUB-PB-01 반영)."
        "이 단위는 시험만 바꾼다. 상한 0.5초는 그대로 두고, 판정량을 '보유 − 그 안의 SQLite 호출'(귀속 보유, 선례 db2edae)로 바꾼다. "
        "sealer가 root를 쥔 채 chunk sync·verify를 부르지 않는다는 구조 판정, 그 계측이 실제로 걸렸는지 보는 배선 대조, 보유별 CPU < 0.5초 보조 판정, commit 0.7초 주입 양성 대조를 더했다. "
        "벽시계 보유, SQLite 시간, CPU, writer 대기는 계속 기록한다. 느린 디스크에서 캡처 블록이 버려지는 제품 위험은 DEF-G15-SLOWDISK(S2, G-P17 1순위)로 따로 기록했다.")
header = (f"# {title}\n\n{body}\n\n"
          "이 문서는 두 비작성자 검토를 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다.\n\n"
          "- 검토 R1: root(rcy-claude04)가 배정한 비작성자 하위 에이전트가 기준 8e4e533에서 했다. ACCEPTABLE이고 S3 5건(CIT01R-01~05)이었다. 판정 decisions-r2가 모두 고치게 했다.\n"
          "- r2 재검: 작성자 r2를 다른 비작성자 하위 에이전트가 main 8a11ecf에서 다시 확인했다. RECHECK_PASS이고 다섯 건이 모두 닫혔다.\n"
          "- 재검의 새 S3 CIT01R2-01(`held()`가 진단 기록 `details`를 비우지 않음, 판정 영향 없음)과 관찰 O1(IDX-UI GUI tick 보유 0.4518초, 벽시계 판정)은 판정 decisions-r3에 따라 후속 CI-TIMING-02로 넘겼다.\n"
          "- 작성자는 rcy-claude-p8이다. 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다. 원격 CI에서 흔들림이 사라지는지는 공개 뒤 CI 기록으로 확인한다.\n\n"
          f"- R1 원문: 원 파일 `{(UNIT / 'review-root-r1/report.md').relative_to(REPO).as_posix()}`, raw SHA256 `{sha(r1)}`.\n"
          f"- r2 재검 원문: 원 파일 `{(UNIT / 'r2-recheck-root/report.md').relative_to(REPO).as_posix()}`, raw SHA256 `{sha(rc)}`.\n"
          f"- 작성자 증거: `build/ci-timing-01/report.md` `{sha(author1)}`, `build/ci-timing-01/r2/report.md` `{sha(author2)}`.\n"
          f"- 판정: `build/ci-timing-01/decisions-r2.json` `{sha(dec2)}`, `decisions-r3.json` `{sha(dec3)}`.\n"
          "- 사례 문서는 HEAD 문서 bytes 뒤에 §18만 덧붙였다.\n"
          "- 공개 파일(이 commit, LF SHA256):\n"
          + "".join(f"  - {rel} `{sha(src.read_bytes())}`\n" for rel, src in files_src.items())
          + "\n## 검토 R1 원문\n\n")
review = header.encode("utf8") + r1 + "\n## r2 재검 원문\n\n".encode("utf8") + rc
(OUT / "candidate/docs/reviews").mkdir(parents=True, exist_ok=True)
rp = OUT / "candidate" / review_path; rp.write_bytes(review)
message = ("test: judge the seal mutex latency by the sealer's own hold time\n\n"
           "The G15 latency rows measured the sealer's hold of the root mutex by\n"
           "wall clock. On CI runners such holds reached 0.52, 0.82 and 3.61 s and\n"
           "failed the rows although no G15 work had moved back under the lock;\n"
           "the in-lock SQLite commit is the most likely cause, not yet measured\n"
           "by component.\n\n"
           "Keep the 0.5 s bound but judge it on the hold minus the SQLite calls\n"
           "made under it. Add structural checks that the sealer never syncs or\n"
           "verifies chunks while holding the root, a check that this\n"
           "instrumentation is wired, a per-hold CPU limit and a positive control\n"
           "with a 0.7 s injected commit. Wall-clock holds, SQLite time, CPU and\n"
           "writer waits are still recorded. No product code changes.\n\n"
           "Record the cases in docs/testing/g15-seal-mutex-cases.md and the\n"
           "independent reviews in docs/reviews/ci-timing-01-review.md.\n")
(OUT / "message.txt").write_text(message, "utf8", newline="\n")
files = {rel: src.relative_to(REPO).as_posix() for rel, src in files_src.items()}
files[review_path] = rp.relative_to(REPO).as_posix()
(OUT / "publish-spec.json").write_text(json.dumps({"branch": branch, "parent": PARENT, "message_file": (OUT / "message.txt").relative_to(REPO).as_posix(), "files": files}, indent=2) + "\n", "utf8")
print("cit files", len(files), "review", len(review), sha(review)[:12])
