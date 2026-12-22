"""TEST-G16S-AUDIT-01 r2 (root author): fix AUD-R1-01..03 wording. Exactly-once replacements."""
import hashlib
from pathlib import Path

ROOT = Path("D:/project/Recoryn/build")
doc = ROOT / "test-g16s-audit-01/candidate/docs/testing/g16-device-policy-cases.md"
report = ROOT / "test-g16s-audit-01/report.md"
r15 = ROOT / "g04-f3-hold-u2-implementation/fix-r15/report.md"


def replace(path: Path, pairs: list[tuple[str, str]]) -> None:
    text = path.read_bytes().decode("utf8")
    assert path != doc or "\r" not in text  # reports may be CRLF; replacements are single-line
    for old, new in pairs:
        assert text.count(old) == 1, (path.name, old[:50])
        text = text.replace(old, new)
    path.write_bytes(text.encode("utf8"))


text = doc.read_bytes().decode("utf8")
start = text.index("- S 환경은 창 타이머를 멈추므로")
end = text.index("\n", start) + 1
old_bullet = text[start:end]
new_bullet = (
    "- S 환경은 창 타이머를 멈추므로(결정적 tick), 그 tick이 하던 삭제 이력 주기 감사(창 `HistoryAuditCoordinator`, 5초 요청 간격)를"
    " S 행마다 시작에서 창의 `_request_history()`로 명시 구동한다. 감사가 due인지는 창 coordinator가 정하고, 감사가 시작됐으면 응답 전달까지"
    " 기다린 뒤 행마다 `deletion_history_status()`가 READY임을 단언한다. 정책 선택·요청·Job 동작이 아니므로 분모와 oracle은 그대로다."
    " 이 구동이 없으면 S 구간이 초기화 때 영수증의 시작 후 30초를 넘는 실행에서 영수증이 만료되고, 그 뒤 S의 claim·block_pending·명시 계속(resume)이"
    " 실행 시간만으로 HISTORY_UNAVAILABLE로 거부된다(fail은 acknowledgement 경로라 거부되지 않는다)."
    " TEST-G16S-AUDIT-01의 영수증 수명 6초 기제 시험에서 BASE 원 fixture는 FAIL이었고(개수는 실행 속도에 따라 다르다, 예: 26), 수정본은 180 PASS였다.\n"
)
replace(doc, [(old_bullet, new_bullet)])

replace(report, [
    ("S 구간이 30초를 넘기면 Job 전이(block_pending, fail, claim, 명시 계속)가 실행 시간만으로 HISTORY_UNAVAILABLE로 거부된다.",
     "S 구간이 영수증 시작 후 30초를 넘기면 Job 전이(claim, block_pending, 명시 계속)가 실행 시간만으로 HISTORY_UNAVAILABLE로 거부된다"
     "(fail은 acknowledgement 경로라 거부되지 않는다. AUD-R1-01 정정)."),
    ("180 PASS(구간 8.8 s, 경계 밖)",
     "180 PASS(junit S 합 7.71/8.14 s. 마지막 권한 행 시점의 영수증 나이가 8 s 미만이었다고 보지만 직접 측정은 없다. AUD-R1-03 정정)"),
])
replace(r15, [
    ("30초가 지나면 `job_authority`가 HISTORY_UNAVAILABLE을 돌려주고, block_pending, fail, claim, continue가 거부된다.",
     "30초가 지나면 `job_authority`가 HISTORY_UNAVAILABLE을 돌려주고, claim, block_pending, 명시 계속(resume)이 거부된다"
     "(fail은 acknowledgement 경로라 진행한다. TEST-G16S-AUDIT-01 검토 AUD-R1-01에 따른 정정)."),
])
data = doc.read_bytes()
print(len(data), hashlib.sha256(data).hexdigest())
