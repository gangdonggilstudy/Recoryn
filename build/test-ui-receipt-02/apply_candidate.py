"""Build candidate/ from BASE fb6c500 blobs with exact single-occurrence edits. Never touches shared files."""
import hashlib
import json
import tarfile
from pathlib import Path

H = Path(__file__).resolve().parent
sha = lambda b: hashlib.sha256(b).hexdigest()
with tarfile.open(H / "base-fb6c500-blobs.tar") as t:
    base = {m.name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
TEST = "tests/ui/test_resource_policy_ui.py"
DOC = "docs/testing/g11-resource-policy-cases.md"


def once(text: str, old: str, new: str) -> str:
    assert text.count(old) == 1, old[:80]
    return text.replace(old, new)


test = base[TEST].decode("utf8")
assert "\r" not in test
test = once(
    test,
    "    def click(self, kind: str) -> None:\n        bridge = self.bridge\n",
    '    def audit(self) -> None:\n'
    '        """Drive the stopped timer\'s deletion-history duty explicitly, at its own cadence.\n'
    "\n"
    "        ``window.timer.stop()`` keeps ticks deterministic, but every tick also asks the\n"
    "        window's audit coordinator for the periodic (5 s) history audit. Without it the\n"
    "        initial 30 s receipt expires mid-module and each Job transition is refused\n"
    "        HISTORY_UNAVAILABLE by wall time alone. The window's own coordinator decides\n"
    "        whether an audit is due; a started audit is awaited until its answer is delivered.\n"
    '        """\n'
    "        self.window._request_history()\n"
    "        spin(self.app, lambda: not self.window._history_tasks)\n"
    '        assert self.library.deletion_history_status() == {"status": "READY", "code": ""}\n'
    "\n"
    "    def click(self, kind: str) -> None:\n        bridge = self.bridge\n",
)
test = once(
    test,
    "    policy, kind, backend, stage = row\n    case = UA_IDS[UA.index(row)]\n",
    "    policy, kind, backend, stage = row\n    case = UA_IDS[UA.index(row)]\n"
    "    env.audit()  # the product timer's audit cadence; never a policy or Job action\n",
)
test = once(
    test,
    "    policy, path, stage, estimate = row\n    case = UB_IDS[UB.index(row)]\n",
    "    policy, path, stage, estimate = row\n    case = UB_IDS[UB.index(row)]\n"
    "    env.audit()  # the product timer's audit cadence; never a policy or Job action\n",
)

doc = base[DOC].decode("utf8")
assert "\r" not in doc and doc.endswith("\n")
doc += (
    "\n## §시험 fixture 해석(TEST-UI-RECEIPT-02, fb6c500 기준)\n"
    "\n"
    "- `tests/ui/test_resource_policy_ui.py`의 모듈 범위 `env`(Ua 144·Ub 48행이 함께 쓰는 창)는 결정적 tick을 위해 창 타이머를 멈춘다(`window.timer.stop()`). "
    "그래서 그 tick이 하던 삭제 이력 주기 감사(창 `HistoryAuditCoordinator`, 5초 요청 간격)를 Ua·Ub 행마다 시작에서 창의 `_request_history()`로 명시 구동한다. "
    "감사가 due인지는 창 coordinator가 정하고, 감사가 시작됐으면 응답 전달까지 기다린 뒤 행마다 `deletion_history_status()`가 READY임을 단언한다. "
    "정책 선택·준비·접수·Job 동작·표시가 아니므로 입력·ID·분모(Ua 144, Ub 48, 모듈 200 node)와 oracle은 그대로다. "
    "행마다 새 창을 만드는 `lone` 시험(T29·T30·T31·보조 3)은 바꾸지 않는다. "
    "이 구동이 없으면 `env` 구간이 초기화 때 영수증의 시작 후 30초를 넘는 실행에서 영수증이 만료되고, 그 뒤 Job claim·block_pending이 실행 시간만으로 HISTORY_UNAVAILABLE로 거부된다"
    "(Ub에서는 worker의 claim 거부로 표시 대기가 시간 초과된다). "
    "영수증 수명 6초 기제 시험에서 원 fixture는 BASE와 U2 overlay 모두 FAIL이었고(개수는 실행 속도에 따라 다르다), 수정본은 192행 PASS였다(TEST-UI-RECEIPT-02).\n"
)

out = {}
for rel, text in ((TEST, test), (DOC, doc)):
    p = H / "candidate" / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    data = text.encode("utf8")
    with p.open("xb") as f:
        f.write(data)
    out[rel] = {"base_sha256": sha(base[rel]), "base_bytes": len(base[rel]), "lf_sha256": sha(data), "bytes": len(data)}
(H / "candidate-pin.json").open("xb").write((json.dumps(out, indent=2) + "\n").encode())
print(json.dumps(out, indent=1))
