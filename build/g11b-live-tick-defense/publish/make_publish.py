"""G11b-LIVE-TICK-DEFENSE publish package (root assembles; author p9; reviews root subagents R1..R3). Stacked on GS-P03b r2 7a849e2."""
import hashlib
import json
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/g11b-live-tick-defense"
OUT = UNIT / "publish"
PARENT = "7a849e264e567475eda0be2c2ce4f7cd501e6860"
sha = lambda b: hashlib.sha256(b).hexdigest()
r1 = (UNIT / "review-root-r1/report.md").read_bytes()
r2 = (UNIT / "review-root-r2/report.md").read_bytes()
r3 = (UNIT / "review-root-r3/report.md").read_bytes()
a1 = (UNIT / "report.md").read_bytes()
a2 = (UNIT / "r2/report.md").read_bytes()
a2b = (UNIT / "r2b/report.md").read_bytes()
a2c = (UNIT / "r2c/report.md").read_bytes()
d1 = (UNIT / "decisions-r1.json").read_bytes()
files_src = {
    "src/recoryn/ui/ai_bridge.py": ("1327f9e2", UNIT / "r2b/candidate/src/recoryn/ui/ai_bridge.py"),
    "tests/ui/test_g11b_live_tick_defense_ui.py": ("9e8efd52", UNIT / "r2b/candidate/tests/ui/test_g11b_live_tick_defense_ui.py"),
    "docs/testing/g11-resource-policy-cases.md": ("a093f51d", UNIT / "r2c/g11-resource-policy-cases.md"),
}
for b in (r1, r2, r3):
    assert b"\r" not in b and b.endswith(b"\n")
for rel, (pre, src) in files_src.items():
    b = src.read_bytes()
    assert b"\r" not in b and b.endswith(b"\n") and sha(b).startswith(pre), rel
header = f"""# G11b-LIVE-TICK-DEFENSE 녹음 중 임시 전사 tick 방어 검토

X-1(S1)의 보조 방어다. 주 수정 X1-TICK-FIX(`MainWindow._tick` 격리)는 이미 main에 있다. 이 단위는 `ai_bridge.py` 쪽에서 막는다.
- `DesktopAI._live_tick`이 안전 읽기 오류 집합(KeyError, ValueError, OSError, sqlite3.Error)으로 거부되면 그 tick의 임시 전사를 보류한다. 예외는 밖으로 내지 않는다. 대표적인 경우는 삭제 이력 확인 불가와 삭제 의도다.
- 삭제 이력을 확인할 수 없으면 "삭제 이력 확인 불가 · 임시 전사 보류"를 안내한다. 안내는 같은 (녹음 세션, code)에서 한 번만 낸다. 거부 없이 끝난 tick은 이 상태를 지운다.
- `tick`은 선택 세션 구간과 임시 전사 구간으로 나뉜다. 정상 경로의 순서와 부수 효과는 BASE와 같다. 선택 구간이 실패해도 임시 전사 구간은 실행된다.
- 녹음·저장 경로, STT 호출, 동의 처리는 바뀌지 않았다.

변경 파일:
- `src/recoryn/ui/ai_bridge.py`
- 새 `tests/ui/test_g11b_live_tick_defense_ui.py`(25행): BASE에서 20 FAIL / 5 PASS다. 후보는 X1 없는 tree와 X1 tree 모두에서 LF·CRLF 25/25다. RS 행은 X1 유무와 무관한 불변식으로 썼다.
- `docs/testing/g11-resource-policy-cases.md`의 G11b 절
- 알려진 S3 잔여 두 가지(사례 문서에 기록):
  - 보류 안내가 공유 label에서 다른 문구에 가려질 수 있다.
  - 안전 집합이 `_live_step` 전체를 덮는다. 그래서 읽기가 아닌 거부도 일반 보류 문구로 보이고 traceback이 남지 않는다(P10에서 재검토).

이 문서는 비작성자 검토 R1·R2·R3을 바이트 그대로 싣는다. 세 검토는 모두 오케스트레이터 rcy-claude04의 하위 에이전트가 했다. 하위 에이전트의 .md 쓰기를 하네스가 막아서, 오케스트레이터가 증거 hash를 대조한 뒤 원 파일에 저장했다. 오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다. 작성자는 rcy-claude-p9이고, 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- R1 원문: 원 파일 `build/g11b-live-tick-defense/review-root-r1/report.md`, raw SHA256 `{sha(r1)}`. CHANGES_REQUESTED, S2 1 / S3 5. RS 행이 X1 부재에 묶여 있었다.
- R2 원문: 원 파일 `build/g11b-live-tick-defense/review-root-r2/report.md`, raw SHA256 `{sha(r2)}`. ACCEPTABLE, S3 2(문구).
- R3 원문: 원 파일 `build/g11b-live-tick-defense/review-root-r3/report.md`, raw SHA256 `{sha(r3)}`. ACCEPTABLE, S3 1(1025·1026행 문구). 이 S3는 r2c 사례 문서가 두 문장을 고쳐 반영했다. 공개 문서 검토가 이를 확인한다.
- 오케스트레이터 판정: `build/g11b-live-tick-defense/decisions-r1.json`, raw SHA256 `{sha(d1)}`.
- 작성자 증거(raw SHA256):
  - `report.md` `{sha(a1)}`
  - `r2/report.md` `{sha(a2)}`: HEAVY 변이 ML-01~12 KILLED, a11y 1254 LF·CRLF 통과, `Internal C++ object` 0
  - `r2b/report.md` `{sha(a2b)}`
  - `r2c/report.md` `{sha(a2c)}`
- 공개 파일(이 commit, LF SHA256):
""" + "".join(f"  - {rel} `{sha(src.read_bytes())}`\n" for rel, (_, src) in files_src.items()) + """
## 검토 R1 원문

"""
review = (header.encode("utf8") + r1 + "\n## 검토 R2 원문\n\n".encode("utf8") + r2
          + "\n## 검토 R3 원문\n\n".encode("utf8") + r3)
(OUT / "candidate/docs/reviews").mkdir(parents=True, exist_ok=True)
(OUT / "candidate/docs/reviews/g11b-live-tick-defense-review.md").write_bytes(review)
message = (
    "fix: hold the live transcription tick when its reads are refused\n"
    "\n"
    "When the live transcription tick could not read the recording session,\n"
    "for example while the deletion history could not be verified, it raised\n"
    "out of the AI tick on every timer tick. It now holds that tick's interim\n"
    "transcription, raises nothing outward, and announces the deletion\n"
    "history hold once per session and code. The selected-session section\n"
    "and the live section run independently. Recording, storage, STT calls\n"
    "and consent handling are unchanged.\n"
    "\n"
    "Add 25 rows that hold with and without the main window tick isolation,\n"
    "record the cases in docs/testing/g11-resource-policy-cases.md, and the\n"
    "independent reviews in docs/reviews/g11b-live-tick-defense-review.md.\n"
)
(OUT / "message.txt").write_text(message, "utf8", newline="\n")
files = {rel: str(src.relative_to(REPO)).replace("\\", "/") for rel, (_, src) in files_src.items()}
files["docs/reviews/g11b-live-tick-defense-review.md"] = "build/g11b-live-tick-defense/publish/candidate/docs/reviews/g11b-live-tick-defense-review.md"
(OUT / "publish-spec.json").write_text(json.dumps({"branch": "task/g11b-live-tick-defense-publish", "parent": PARENT,
    "message_file": "build/g11b-live-tick-defense/publish/message.txt", "files": files}, indent=2) + "\n", "utf8")
print("files", len(files), "review", len(review), sha(review))
