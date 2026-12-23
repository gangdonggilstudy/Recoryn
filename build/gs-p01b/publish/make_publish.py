"""GS-P01b publish package (root assembles; author p8; reviews root subagents R1/R2, pB r3c). Stacked on X1-TICK-FIX 814c4c8."""
import hashlib
import json
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/gs-p01b"
OUT = UNIT / "publish"
PARENT = "c5055bd51002a0b5eeeef7eb3f65cbd765cfe889"
sha = lambda b: hashlib.sha256(b).hexdigest()
r1 = (UNIT / "review-root-r1/report.md").read_bytes()
r2 = (UNIT / "review-root-r2/report.md").read_bytes()
r3c = (UNIT / "r3c-review-pb.md").read_bytes()
heavy = (UNIT / "heavy-root/report.md").read_bytes()
a3 = (UNIT / "r3/report.md").read_bytes()
a3c = (UNIT / "r3c/report.md").read_bytes()
d3 = (REPO / "build/gs-p01-contract/decisions-r3.json").read_bytes()
d4 = (UNIT / "decisions-r4.json").read_bytes()
files_src = {
    "src/recoryn/ui/main.py": ("89feac97", UNIT / "r3/candidate/src/recoryn/ui/main.py"),
    "tests/ui/test_gsp01b_safe_reads_ui.py": ("cc50dae2", UNIT / "r3/candidate/tests/ui/test_gsp01b_safe_reads_ui.py"),
    "tests/ui/test_track_health_ui.py": ("7517453b", UNIT / "r3/candidate/tests/ui/test_track_health_ui.py"),
    "docs/testing/gs-p01b-safe-reads-cases.md": ("b5c14216", UNIT / "r3c/candidate/docs/testing/gs-p01b-safe-reads-cases.md"),
}
for b in (r1, r2, r3c):
    assert b"\r" not in b and b.endswith(b"\n")
for rel, (pre, src) in files_src.items():
    b = src.read_bytes()
    assert b"\r" not in b and b.endswith(b"\n") and sha(b).startswith(pre), rel
header = f"""# GS-P01b 메인 창 안전 읽기(R2-O2, G01BR-12, G01BR-16(c)) 검토

메인 창의 선택 세션 읽기와 수락 시간 표시가 저장소 읽기 실패에 안전하게 반응하도록 고친다.
- 선택 읽기가 실패하면(X1~X7) 상세에 정확한 안전 문구 "세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요."를 쓴다. AI 패널은 비활성으로 두고 이전 세션 내용(전사 표, 요약, 버전 콤보)을 비운다(GD-24 AP-1, GD-25 P-b).
- 선택이 바뀔 때마다, 같은 선택을 다시 그릴 때도 세대를 올린다. 그래서 밀려난 읽기의 결과는 적용되지 않는다(C-R1, M22 행 Q10).
- 명시적으로 쓴 상세(검토·blocked 안내)는 보호한다(C-R1d).
- 수락 시간 표시는 X1의 '확인 불가' 규칙을 따른다(GD-26).
- 녹음 시작·정지·저장·쓰기 경로와 네트워크는 바뀌지 않았다.

이 단위는 X1-TICK-FIX(814c4c8) 위에 쌓는다. 계약 r4의 C-R4 27행은 X1이 맡으므로 대응표로 정리했다.

시험:
- 새 `tests/ui/test_gsp01b_safe_reads_ui.py` 94행: BASE에서 68 FAIL / 26 PASS, 후보에서 LF·CRLF 94/94다.
- `tests/ui/test_track_health_ui.py`: 선택 결과 대기 4줄과 성공 단언 1줄을 더했다. 기대 의미는 바뀌지 않는다(GD-27).
- 필수 변이 9개와 M22가 KILLED다. 작성자 기준 관련 28모듈은 LF·CRLF 각 3419 PASS다.
- 경우의 수와 알려진 잔여는 `docs/testing/gs-p01b-safe-reads-cases.md`에 있다.

알려진 S3 잔여(데이터 영향 없음):
- DEF-GS01-15a: busy 중 재개로 epoch가 바뀌면 수락 시간이 0.00으로 떨어진다(BASE와 같음).
- DEF-GS01-R9S: 읽기 실패 뒤 메모리 상태가 일시정지 대상이 아니면 일시정지 클릭이 안내 없이 끝난다.
- C-R1d 부작용: 바뀐 선택의 읽기를 기다리는 동안 다른 경로가 상세에 덧붙이면 대기 문구와 안내가 함께 남는다.
- DEF-GS01-AP1W: 실패한 선택 뒤 비운 AI 패널이 content.py의 빈 전사 권유 문구("…전체 전사를 실행하세요")를 보인다. 삭제 중인 세션에는 맞지 않는 안내다. 담당은 G-P12c r2이고, 기한은 G-P12c 공개다(오케스트레이터 판정 `build/g-p12c/decisions-r3.json`).

이 문서는 비작성자 검토 세 건을 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다. 작성자는 rcy-claude-p8이다. R1·R2는 오케스트레이터의 하위 에이전트가, r3c 확인은 rcy-claude-pb가 했다. R1·R2는 하위 에이전트의 .md 쓰기를 하네스가 막아 오케스트레이터가 증거 hash를 대조한 뒤 원 파일에 저장했다. 모두 Claude이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- R1 원문: 원 파일 `build/gs-p01b/review-root-r1/report.md`, raw SHA256 `{sha(r1)}`. CHANGES_REQUESTED, S2 1(M22 비동치) / S3 7. 제품 변경 요구는 0이다.
- R2 원문: 원 파일 `build/gs-p01b/review-root-r2/report.md`, raw SHA256 `{sha(r2)}`. ACCEPTABLE, S3 1(사례 문서 두 문장).
- r3c 확인 원문: 원 파일 `build/gs-p01b/r3c-review-pb.md`, raw SHA256 `{sha(r3c)}`. ACCEPTABLE, 남은 발견 0.
- 오케스트레이터 판정: `build/gs-p01-contract/decisions-r3.json` raw SHA256 `{sha(d3)}`, `build/gs-p01b/decisions-r4.json` raw SHA256 `{sha(d4)}`.
- 오케스트레이터 무거운 실행: `build/gs-p01b/heavy-root/report.md` raw SHA256 `{sha(heavy)}`. a11y 1254 LF·CRLF PASS, `Internal C++ object` 0.
- 작성자 증거: `build/gs-p01b/r3/report.md` raw SHA256 `{sha(a3)}`, `build/gs-p01b/r3c/report.md` raw SHA256 `{sha(a3c)}`.
- 공개 파일(이 commit, LF SHA256):
""" + "".join(f"  - {rel} LF SHA256 `{sha(src.read_bytes())}`\n" for rel, (_, src) in files_src.items()) + """
## 검토 R1 원문

"""
review = (header.encode("utf8") + r1 + "\n## 검토 R2 원문\n\n".encode("utf8") + r2
          + "\n## r3c 확인 원문\n\n".encode("utf8") + r3c)
(OUT / "candidate/docs/reviews").mkdir(parents=True, exist_ok=True)
(OUT / "candidate/docs/reviews/gs-p01b-safe-reads-review.md").write_bytes(review)
message = (
    "fix: read the selected session safely in the main window\n"
    "\n"
    "A failed read of the selected session could leave the previous\n"
    "session's details and AI content on screen, and a superseded read could\n"
    "still be applied. A failed read now shows the exact safe status wording,\n"
    "disables the AI panel and clears the previous transcript, summary and\n"
    "versions. Every selection render bumps a generation so superseded\n"
    "results are dropped, explicit details are kept, and the accepted audio\n"
    "label follows the unknown rule. Recording and storage paths are\n"
    "unchanged.\n"
    "\n"
    "Add 94 rows, adjust one wait in the track health test with a success\n"
    "assertion, record the cases and known residue in\n"
    "docs/testing/gs-p01b-safe-reads-cases.md, and the independent reviews\n"
    "in docs/reviews/gs-p01b-safe-reads-review.md.\n"
)
(OUT / "message.txt").write_text(message, "utf8", newline="\n")
files = {rel: str(src.relative_to(REPO)).replace("\\", "/") for rel, (_, src) in files_src.items()}
files["docs/reviews/gs-p01b-safe-reads-review.md"] = "build/gs-p01b/publish/candidate/docs/reviews/gs-p01b-safe-reads-review.md"
(OUT / "publish-spec.json").write_text(json.dumps({"branch": "task/gs-p01b-publish-r2", "parent": PARENT,
    "message_file": "build/gs-p01b/publish/message.txt", "files": files}, indent=2) + "\n", "utf8")
print("files", len(files), "review", len(review), sha(review))
