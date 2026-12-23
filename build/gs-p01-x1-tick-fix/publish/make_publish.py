"""GS-P01-X1-TICK-FIX publish package (root assembles; author p8, reviewer pB). Parent = main e76cf56."""
import hashlib
import json
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/gs-p01-x1-tick-fix"
OUT = UNIT / "publish"
PARENT = "e76cf5630f30049a5f2cb3e741fb73016c19607a"
sha = lambda b: hashlib.sha256(b).hexdigest()
r1 = (UNIT / "review-pb-r1/report.md").read_bytes()
r2 = (UNIT / "review-pb-r2/report.md").read_bytes()
author1 = (UNIT / "report.md").read_bytes()
author2 = (UNIT / "r2/report.md").read_bytes()
repro = (REPO / "build/x1-live-tick/report.md").read_bytes()
sev = (REPO / "build/x1-live-tick/severity-decision.json").read_bytes()
cand = UNIT / "r2/candidate"
files_src = {
    "src/recoryn/ui/main.py": ("03105b52", cand / "src/recoryn/ui/main.py"),
    "tests/ui/test_x1_tick_isolation_ui.py": ("1871ed6f", cand / "tests/ui/test_x1_tick_isolation_ui.py"),
    "docs/testing/gs-p01-x1-tick-cases.md": ("0273bf25", cand / "docs/testing/gs-p01-x1-tick-cases.md"),
}
for b in (r1, r2):
    assert b"\r" not in b and b.endswith(b"\n")
for rel, (pre, src) in files_src.items():
    b = src.read_bytes()
    assert b"\r" not in b and b.endswith(b"\n") and sha(b).startswith(pre), rel
header = f"""# GS-P01-X1-TICK-FIX 녹음 중 저장 오류 표시 가림(S1) 수정 검토

녹음 중 deletion-journal `.tmp-` 잔여가 생기고 "녹음 중 임시 전사"가 켜져 있으면, `DesktopAI._live_tick`이 tick마다 `ValidationError('DELETION_HISTORY_UNAVAILABLE')`를 냈다. 이 예외는 `ai_bridge.tick`과 `MainWindow._tick` 밖으로 나갔다. 같은 잔여 때문에 writer가 append를 거부해 저장이 멈췄는데도, 그 뒤의 저장 오류 indicator·alert, 장치 alert, 트랙 건강, 수락 오디오, 미터, 삭제 대기 갱신이 모두 건너뛰어졌다. 화면은 "녹음 중 · 로컬 저장"을 계속 보였고, 놓친 오디오는 복구할 수 없었다. 임시 전사를 꺼도 `library.chunks` 읽기에서 같은 예외가 나 수락 오디오와 미터가 멈췄다. 오케스트레이터는 이를 S1로 판정했다(판정 GD-26).

수정은 `src/recoryn/ui/main.py`의 `MainWindow._tick` 한 곳이다.
- 녹음 상태, 건강, 저장 오류, 장치 alert, dropped, 미터, 삭제 대기 구간을 모두 `ai_bridge.tick()` 앞으로 옮겼다.
- `ai_bridge.tick()`과 `library.chunks` 읽기를 각각 안전 예외 집합(KeyError, ValueError, OSError, sqlite3.Error)으로 격리했다. 그 밖의 예외는 그대로 나간다.
- `chunks` 읽기가 실패하면 수락 오디오를 '확인 불가'로 두고 tick을 계속한다.
- 녹음·저장 경로와 STT 호출은 바꾸지 않았다.

`tests/ui/test_x1_tick_isolation_ui.py`의 16행이 재현 행(R-S, R-D, R-S-off)을 수정 뒤 기대로 뒤집어 확인한다. 첫 tick에 저장 오류 indicator와 alert가 나오고, sentinel 구간이 모두 실행되고, excepthook이 0이다. 삭제 대기 구간의 순서와 호출 순서도 고정한다(검토 X1R-PB-01 반영). 경우의 수는 `docs/testing/gs-p01-x1-tick-cases.md`에 있다. 보조 방어(`ai_bridge.py`)는 별도 단위 G11b가 맡는다.

이 문서는 비작성자 검토 R1·R2(rcy-claude-pb)를 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다. 작성자는 rcy-claude-p8이다. 재현은 오케스트레이터의 하위 에이전트가 했다. 모두 Claude이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- 재현 보고: `build/x1-live-tick/report.md`, raw SHA256 `{sha(repro)}`(REPRODUCED). 심각도 판정: `build/x1-live-tick/severity-decision.json`, raw SHA256 `{sha(sev)}`(S1, GD-26).
- R1 원문: 원 파일 `build/gs-p01-x1-tick-fix/review-pb-r1/report.md`, raw SHA256 `{sha(r1)}`. ACCEPTABLE, S3 2(X1R-PB-01 삭제 대기 순서 미고정, X1R-PB-02 사례 문서 시점 서술).
- R2 원문: 원 파일 `build/gs-p01-x1-tick-fix/review-pb-r2/report.md`, raw SHA256 `{sha(r2)}`. ACCEPTABLE, 남은 발견 0. main.py는 r1과 같고, 16행이 2b8275a와 main e76cf56에서 LF·CRLF 16/16이며, 변이 MR4를 15행이 잡는다.
- 작성자 증거: `build/gs-p01-x1-tick-fix/report.md` raw SHA256 `{sha(author1)}`, `build/gs-p01-x1-tick-fix/r2/report.md` raw SHA256 `{sha(author2)}`(시험 r2, 변이 XT1~XT11 11/11 KILLED).
- 오케스트레이터 무거운 실행: X1 r1 시험과 GS-P01b r3 후보를 합친 tree(main.py는 GS-P01b 후보 `89feac97…`)에서 a11y 1254 LF·CRLF PASS, `Internal C++ object` 0(`build/gs-p01b/heavy-root/report.md`). 이 tree는 아래 공개 파일과 같지 않다(검토 X1PUB-PB-01 반영).
- 공개 파일(이 commit, LF SHA256):
""" + "".join(f"  - {rel} LF SHA256 `{sha(src.read_bytes())}`\n" for rel, (_, src) in files_src.items()) + """
## 검토 R1 원문

"""
review = header.encode("utf8") + r1 + "\n## 검토 R2 원문\n\n".encode("utf8") + r2
(OUT / "candidate/docs/reviews").mkdir(parents=True, exist_ok=True)
(OUT / "candidate/docs/reviews/gs-p01-x1-tick-fix-review.md").write_bytes(review)
message = (
    "fix: keep recording status visible when the AI tick fails\n"
    "\n"
    "During a recording a leftover deletion-journal entry made the live\n"
    "transcription tick raise on every timer tick. The exception escaped the\n"
    "main window tick before the storage error indicator, device alerts,\n"
    "track health, accepted audio, meters and pending deletions were\n"
    "updated, so the window kept showing a healthy recording while capture\n"
    "had stopped writing.\n"
    "\n"
    "Run all recording sections before the AI tick, and isolate the AI tick\n"
    "and the chunk read with the safe read error set. A failed chunk read\n"
    "shows the accepted audio as unknown and the tick continues. Recording\n"
    "and storage paths are unchanged.\n"
    "\n"
    "Add sixteen rows that flip the reproduction and pin the section order,\n"
    "record the cases in docs/testing/gs-p01-x1-tick-cases.md, and the\n"
    "independent reviews in docs/reviews/gs-p01-x1-tick-fix-review.md.\n"
)
(OUT / "message.txt").write_text(message, "utf8", newline="\n")
files = {rel: str(src.relative_to(REPO)).replace("\\", "/") for rel, (_, src) in files_src.items()}
files["docs/reviews/gs-p01-x1-tick-fix-review.md"] = "build/gs-p01-x1-tick-fix/publish/candidate/docs/reviews/gs-p01-x1-tick-fix-review.md"
(OUT / "publish-spec.json").write_text(json.dumps({"branch": "task/gs-p01-x1-tick-fix-publish-r2", "parent": PARENT,
    "message_file": "build/gs-p01-x1-tick-fix/publish/message.txt", "files": files}, indent=2) + "\n", "utf8")
print("files", len(files), "review", len(review), sha(review))
