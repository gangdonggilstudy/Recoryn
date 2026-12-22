"""TEST-G16S-AUDIT-01 (root, D05): drive the stopped timer's deletion-history audit.

Exactly-once replacements on the LF candidate; aborts on any mismatch.
usage: python -I apply_audit.py <candidate/tests/ui/test_device_policy_ui.py>
"""
import sys
from pathlib import Path

path = Path(sys.argv[1])
text = path.read_bytes().decode("utf8")
assert "\r" not in text

EDITS = [
    (
        '''    def choose_only(self, policy: str) -> None:
''',
        '''    def audit(self) -> None:
        """Drive the stopped timer's deletion-history duty explicitly, at its own cadence.

        ``window.timer.stop()`` keeps ticks deterministic, but every tick also asks the
        window's audit coordinator for the periodic (5 s) history audit. Without it the
        initial 30 s receipt expires mid-module and each Job transition is refused
        HISTORY_UNAVAILABLE by wall time alone. The window's own coordinator decides
        whether an audit is due; a started audit is awaited until its answer is delivered.
        """
        self.window._request_history()
        spin(self.app, lambda: not self.window._history_tasks)
        assert self.library.deletion_history_status() == {"status": "READY", "code": ""}

    def choose_only(self, policy: str) -> None:
''',
    ),
    (
        '''    env, service = senv, senv.service
    env.provider(kind, provider)
''',
        '''    env, service = senv, senv.service
    env.audit()  # the product timer's audit cadence; never a policy or Job action
    env.provider(kind, provider)
''',
    ),
]
for old, new in EDITS:
    count = text.count(old)
    assert count == 1, (count, old[:60])
    text = text.replace(old, new)
path.write_bytes(text.encode("utf8"))
print("ok", len(text.encode("utf8")))
