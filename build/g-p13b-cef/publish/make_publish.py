"""G-P13b-c-e and G-P13b-c-f publish packages (root assembles; implementation author pB, contract author p9; reviews: root non-author subagents r1 + HEAD recheck). c-e stacked on c-i r2, c-f stacked on c-e."""
import hashlib
import json
import sys
from pathlib import Path

REPO = Path("D:/project/Recoryn")
sha = lambda b: hashlib.sha256(b).hexdigest()
which, PARENT = sys.argv[1], sys.argv[2]
contract = (REPO / "build/g-p13b-contract/r2/contract.md").read_bytes()
dec3 = (REPO / "build/g-p13b-contract/decisions-r3.json").read_bytes()
dec4 = (REPO / "build/g-p13b-contract/decisions-r4.json").read_bytes()
recheck_path = REPO / "build/g-p13b-cef-head-recheck/report.md"
recheck = recheck_path.read_bytes()
if which == "ce":
    UNIT = REPO / "build/g-p13b-ce"; branch = "task/g-p13b-ce-publish"
    test_rel = "tests/ui/test_g13b_real_modal_ui.py"
    review_path = "docs/reviews/g-p13b-ce-review.md"
    title = "G-P13b-c-e 실제 확인 모달(G13R-09 (e)) 검토"
    body = ("G-P13b 계약 r2의 단위 c-e다. 제품 코드는 바꾸지 않고 시험만 둔다. 새 `tests/ui/test_g13b_real_modal_ui.py`는 18행 + 분모 행 1이다. "
            "Whisper와 화자 두 role에 대해 실제 확인 모달을 Yes·No·Esc로 답하고, 모달이 열린 동안 사건 없음·세션 변경·tick을 조합한다(2 × 3 × 3). "
            "`QMessageBox.question`을 바꾸지 않으며, 기본 단추와 초점, 확인 기록 여부, 상태 문구, privacy 상태 불변, 새 작업 0을 단언한다.")
    message = ("test: pin the real model confirmation modal answers\n\n"
               "Add 18 rows that answer the real confirmation modal for the Whisper\n"
               "and speaker models with Yes, No and Escape, with no event, a session\n"
               "change or a timer tick while the modal is open. The rows check the\n"
               "default button and focus, which answers record the confirmation, the\n"
               "status wording, that no job starts and that the privacy state is\n"
               "unchanged. No product code changes.\n\n"
               "Record the cases in docs/testing/g13-manual-model-cases.md and the\n"
               "independent reviews in docs/reviews/g-p13b-ce-review.md.\n")
else:
    UNIT = REPO / "build/g-p13b-cf"; branch = "task/g-p13b-cf-publish-r2"
    test_rel = "tests/ui/test_g13b_live_terms_ui.py"
    review_path = "docs/reviews/g-p13b-cf-review.md"
    title = "G-P13b-c-f 확인 갱신 뒤 live 전사 재개(G13R-09 (f)) 검토"
    body = ("G-P13b 계약 r2의 단위 c-f다. 제품 코드는 바꾸지 않고 시험만 둔다. 새 `tests/ui/test_g13b_live_terms_ui.py`는 2행 + 분모 행 1이다. "
            "녹음 중 모델 확인이 갱신된 뒤 live 전사가 어떻게 이어지는지 고정한다. G13B-F-01은 사용 조건(license terms)만 바뀐 경우(LICENSE 파일 추가)로,같은 결과 key로 첫 draft에 이어 쓴다(`[0, 2000]`). "
            "G13B-F-02는 모델 bytes가 바뀐 경우로, 새 key로 처음부터 다시 전사한다(`[0, 0, 2000]`). 두 경우 모두 재확인 전에는 tick이 보류되고, 재확인 뒤 `retry_live`로 재개된다. "
            "검토 관찰 OBS-CF-1(재개 draft가 활성 transcript로 바뀌지 않음)은 의도된 규칙으로 기록했고(DEF-G13B-LIVESEL), 이 시험은 그 동작을 고정하지 않는다.")
    message = ("test: pin live transcription after a model confirmation update\n\n"
               "Add two rows for live transcription after the model confirmation is\n"
               "renewed during recording. When only the model's license terms change\n"
               "(a LICENSE file is added), the next draft keeps the result key and\n"
               "continues from the first draft.\n"
               "When the model bytes change, it gets a new key and transcribes from\n"
               "the start again. In both cases the tick holds until the model is\n"
               "confirmed again and resumes through retry. No product code changes.\n\n"
               "Record the cases in docs/testing/g13-manual-model-cases.md and the\n"
               "independent reviews in docs/reviews/g-p13b-cf-review.md.\n")
rev = (UNIT / "review-root-r1/report.md").read_bytes(); author = (UNIT / "report.md").read_bytes(); r2 = (UNIT / "r2/report.md").read_bytes()
files_src = {test_rel: UNIT / "candidate" / test_rel, "docs/testing/g13-manual-model-cases.md": UNIT / "r2/g13-manual-model-cases.md"}
OUT = REPO / "build/g-p13b-cef/publish" / which
for b in (rev, recheck):
    assert b"\r" not in b and b.endswith(b"\n")
for rel, src in files_src.items():
    b = src.read_bytes(); assert b"\r" not in b and b.endswith(b"\n"), rel
header = (f"# {title}\n\n{body}\n\n"
          "이 문서는 두 비작성자 검토를 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다.\n\n"
          "- 검토 R1: root(rcy-claude04)가 배정한 비작성자 하위 에이전트가 기준 8e4e533에서 했다. ACCEPTABLE이고, S3 1건(사례 문서 절 없음)은 작성자 r2 문서 절로 닫혔다(판정 decisions-r3).\n"
          "- HEAD 재확인: G11b 공개 뒤 main 8a11ecf에서, 다른 비작성자 하위 에이전트가 행·변이·보류 경로·안전을 다시 확인했다. RECHECK_PASS다.\n"
          "- 재확인의 RC-01(S3)은 c-f 절의 줄 인용 4개가 8a11ecf에서 밀린 것이다. 판정 decisions-r4는 선택지 (b)다. 절은 `기준 8e4e533` 표기대로 검토된 bytes를 그대로 두고, 8a11ecf 줄 번호는 아래 재확인 원문 §8에 남긴다.\n"
          "- 구현 작성자는 rcy-claude-pb이고 계약 작성자는 rcy-claude-p9다. 검토자는 둘 다 아니다. 모두 Claude이므로 D06 예외다. 인간 전문가, 실제 화면·스크린리더, 실장비 검증을 대체하지 않는다.\n\n"
          f"- R1 원문: 원 파일 `{(UNIT / 'review-root-r1/report.md').relative_to(REPO).as_posix()}`, raw SHA256 `{sha(rev)}`.\n"
          f"- HEAD 재확인 원문: 원 파일 `{recheck_path.relative_to(REPO).as_posix()}`, raw SHA256 `{sha(recheck)}`.\n"
          f"- 작성자 증거: `{(UNIT / 'report.md').relative_to(REPO).as_posix()}` `{sha(author)}`, 문서 절 r2 `{(UNIT / 'r2/report.md').relative_to(REPO).as_posix()}` `{sha(r2)}`.\n"
          f"- 계약과 판정: `build/g-p13b-contract/r2/contract.md` `{sha(contract)}`, `decisions-r3.json` `{sha(dec3)}`, `decisions-r4.json` `{sha(dec4)}`.\n"
          "- 사례 문서는 앞 단위 문서 뒤에 이 단위의 절만 덧붙였다(앞부분 bytes 동일).\n"
          "- 공개 파일(이 commit, LF SHA256):\n"
          + "".join(f"  - {rel} `{sha(src.read_bytes())}`\n" for rel, src in files_src.items())
          + "\n## 검토 R1 원문\n\n")
review = header.encode("utf8") + rev + "\n## HEAD 재확인 원문\n\n".encode("utf8") + recheck
(OUT / "candidate/docs/reviews").mkdir(parents=True, exist_ok=True)
rp = OUT / "candidate" / review_path; rp.write_bytes(review)
(OUT / "message.txt").write_text(message, "utf8", newline="\n")
files = {rel: src.relative_to(REPO).as_posix() for rel, src in files_src.items()}
files[review_path] = rp.relative_to(REPO).as_posix()
(OUT / "publish-spec.json").write_text(json.dumps({"branch": branch, "parent": PARENT, "message_file": (OUT / "message.txt").relative_to(REPO).as_posix(), "files": files}, indent=2) + "\n", "utf8")
print(which, "files", len(files), "review", len(review), sha(review)[:12])
