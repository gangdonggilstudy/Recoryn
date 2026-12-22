"""Candidate doc r2: replace the appended fixture section after the self-check and r2 runs. r1 kept in history/."""
import hashlib
import json
import shutil
from pathlib import Path

H = Path(__file__).resolve().parent
sha = lambda b: hashlib.sha256(b).hexdigest()
DOC = H / "candidate/docs/testing/g11-resource-policy-cases.md"
pin = json.loads((H / "candidate-pin.json").read_bytes())
raw = DOC.read_bytes()
assert sha(raw) == pin["docs/testing/g11-resource-policy-cases.md"]["lf_sha256"], "r1 doc changed unexpectedly"
(H / "history").mkdir(exist_ok=True)
shutil.copyfile(DOC, H / "history/g11-resource-policy-cases.r1.md")
text = raw.decode("utf8")
head = "\n## §시험 fixture 해석(TEST-UI-RECEIPT-02, fb6c500 기준)\n"
assert text.count(head) == 1
base = text[: text.index(head)]
section = (
    head
    + "\n"
    + "- `tests/ui/test_resource_policy_ui.py`의 모듈 범위 `env`(Ua 144·Ub 48행이 함께 쓰는 창)는 결정적 tick을 위해 창 타이머를 멈춘다(`window.timer.stop()`). "
    "그래서 그 tick이 하던 삭제 이력 주기 감사(창 `HistoryAuditCoordinator`, 5초 요청 간격)를 Ua·Ub 행마다 시작에서 창의 `_request_history()`로 명시 구동한다. "
    "감사가 due인지는 창 coordinator가 정하고, 감사가 시작됐으면 응답 전달까지 기다린 뒤 행마다 `deletion_history_status()`가 READY임을 단언한다. "
    "정책 선택·준비·접수·Job 동작이 아니고, G11 oracle이 읽는 작업 표시(`job_status`)를 바꾸지 않는다(감사 완료는 창의 삭제 이력 표시만 바꾼다). "
    "그래서 입력·ID·분모(Ua 144, Ub 48, 모듈 200 node)와 oracle은 그대로다. "
    "행마다 새 창을 만드는 `lone` 시험(T29·T30·T31·보조 3)은 바꾸지 않는다.\n"
    "- 이 구동이 없으면 `env` 구간이 초기화 때 영수증의 시작 후 30초를 넘는 실행에서 영수증이 만료된다. "
    "그 뒤 Ua의 active·blocked 행은 시험이 직접 부른 claim·block_pending이 `DELETION_HISTORY_UNAVAILABLE`로 바로 실패한다. "
    "Ub의 blocked·active·ack_wait 행은 runner worker의 claim이 거부돼 Job이 QUEUED에 남으므로, 작업자 진입·BLOCKED 대기(`spin`, 30초)가 시간 초과된다. "
    "영수증 수명 6초 기제 시험에서 원 fixture는 FAIL이었다(U2 overlay, 그리고 행마다 40 ms 지연을 넣어 느린 실행을 모사한 BASE. 개수는 실행 속도에 따라 다르다). "
    "수정본은 같은 조건에서 192행 PASS였고, 그 실행들에서 창 coordinator 감사가 각각 4회·2회 READY로 실행됐다(TEST-UI-RECEIPT-02).\n"
    "- 잔여 위험: 감사가 일시적 I/O 오류로 실패하거나 전원 suspend로 무효화되면 행마다의 READY 단언이 정직하게 실패한다. "
    "G16 §10.4와 같은 설계다. "
    "원래 영수증과 무관하던 Ua prepare·queued, Ub queued·refused 행도 이제 이 단언을 거친다.\n"
)
new = (base + section).encode("utf8")
DOC.write_bytes(new)
pin2 = {**pin, "docs/testing/g11-resource-policy-cases.md": {
    **pin["docs/testing/g11-resource-policy-cases.md"], "lf_sha256": sha(new), "bytes": len(new),
    "r1_lf_sha256": sha(raw)}}
(H / "candidate-pin-r2.json").open("xb").write((json.dumps(pin2, indent=2) + "\n").encode())
print(json.dumps(pin2, indent=1))
