"""TEST-G16S-AUDIT-01: record the S fixture's audit driver in the G16 case document (§10.4).

usage: python -I apply_doc.py <base LF doc> <candidate LF doc>
"""
import sys
from pathlib import Path

base, out = Path(sys.argv[1]), Path(sys.argv[2])
text = base.read_bytes().decode("utf8")
assert "\r" not in text
anchor = "- 구현으로 확인한 G-P07 동작:"
assert text.count(anchor) == 1
bullet = (
    "- S 환경은 창 타이머를 멈추므로(결정적 tick), 그 tick이 하던 삭제 이력 주기 감사"
    "(창 `HistoryAuditCoordinator`, 5초 요청 간격)를 S 행마다 시작에서 창의 `_request_history()`로"
    " 명시 구동하고, 감사가 시작됐으면 응답 전달까지 기다린 뒤 `deletion_history_status()`가 READY임을"
    " 확인한다. 감사가 due인지는 창 coordinator가 정하며, 정책 선택·요청·Job 동작이 아니므로 분모와"
    " oracle은 그대로다. 이 구동이 없으면 초기화 때의 30초 영수증이 모듈 중간에 만료되어 S의"
    " block_pending·fail·claim·계속이 실행 시간만으로 HISTORY_UNAVAILABLE로 거부된다"
    "(TEST-G16S-AUDIT-01: 영수증 수명 6초 기제 시험에서 BASE 원 fixture 26 FAIL, 수정 180 PASS).\n"
)
text = text.replace(anchor, bullet + anchor)
out.parent.mkdir(parents=True, exist_ok=True)
out.write_bytes(text.encode("utf8"))
print("ok", len(text.encode("utf8")))
