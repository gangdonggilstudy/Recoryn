"""G-P16b-1 (pA author): the mandatory PM mutants (33) and the optional ones (4) of the sealed
case-space section 7, as exact spans of the candidate device_policy.py. Every span must
occur exactly once (checked in order, as run.py applies them).

usage: python -I make_mutants.py   -> build/g-p16b-1/mutants/<ID>.json
"""

import hashlib
import json
from pathlib import Path

STAGE = Path("D:/project/Recoryn/build/g-p16b-1")
FILE = "src/recoryn/app/device_policy.py"
I8, I12, I16 = " " * 8, " " * 12, " " * 16

MUTANTS: dict[str, tuple[str, list[tuple[str, str]], str]] = {
    "PM-01": (
        "read retry removed",
        [(
            "read = self._read_retrying(path) if retry else self.io.read(path, MAX_BYTES)",
            "read = self.io.read(path, MAX_BYTES)",
        )],
        "RB-04,05,07,08",
    ),
    "PM-02a": (
        "a missing file (read None) is retried too",
        [(
            I16 + "return self.io.read(path, MAX_BYTES)\n" + I12 + "except PermissionError:",
            I16 + "read = self.io.read(path, MAX_BYTES)\n" + I16 + "if read is None:\n"
            + I16 + "    raise PermissionError('PM-02a')\n" + I16 + "return read\n"
            + I12 + "except PermissionError:",
        )],
        "RB-16, PF-16",
    ),
    "PM-02b": (
        "ValidationError is retried too",
        [(
            I12 + "except PermissionError:\n" + I16 + "now = self._monotonic()",
            I12 + "except (PermissionError, ValidationError):\n" + I16 + "now = self._monotonic()",
        )],
        "RB-15",
    ),
    "PM-03": (
        "IO_ERROR instead of READ_BUSY",
        [('raise _Unavailable("READ_BUSY") from None', 'raise _Unavailable("IO_ERROR") from None')],
        "RB-10,11, RR-40",
    ),
    "PM-04": (
        "re-query schedule removed",
        [(
            I12 + "self._due = self._clock() + RETRY_DELAYS[self._retries] if self._poll else None",
            I12 + "self._due = None",
        )],
        "RR-01..24, RR-37,38",
    ),
    "PM-05": (
        "permanent codes are re-queried too",
        [(
            "transient = result.state == UNAVAILABLE and result.reason in TRANSIENT_CODES",
            "transient = result.state == UNAVAILABLE",
        )],
        "RR-25..34",
    ),
    "PM-06": (
        "a late answer ignores generation and BROWSING",
        [(
            I8 + "browse = self._browse\n"
            + I8 + "if browse is not None:  # the file side only; the shown choice stays\n"
            + I12 + "if generation == browse.generation:\n"
            + I16 + "browse.shadow_policy = result.policy\n"
            + I12 + "browse.shadow_state = result.state\n"
            + I12 + "self._emit()\n"
            + I12 + "return\n"
            + I8 + "if generation != self._generation:\n"
            + I12 + "self._emit()  # unreachable defence: never shown over a newer choice\n"
            + I12 + "return\n"
            + I8 + "self.current = result.policy  # DEFAULT_POLICY unless RESTORED",
            I8 + "self._browse = None  # PM-06\n"
            + I8 + "self.current = result.policy  # DEFAULT_POLICY unless RESTORED",
        )],
        "RR browse x RESTORED (RR-04, RR-16), KC-01,02",
    ),
    "PM-07": (
        "a re-query requests a save",
        [(
            I12 + "self._loaded(generation, ticket, result, adopted=adopted and bool(result.revision))",
            I12 + "self._loaded(generation, ticket, result, adopted=adopted and bool(result.revision))\n"
            + I12 + "self._request_save()",
        )],
        "RR-01..24 (store save 0)",
    ),
    "PM-08": (
        "unobserved saves compare like BASE",
        [(
            I8 + "if observed is None:\n"
            + I12 + "if current.state != DEFAULT:\n"
            + I16 + "# Never seen by this caller: shown first, never blindly overwritten.\n"
            + I16 + 'return PolicyWriteResult(CONFLICT, policy, current.revision, "UNOBSERVED", current)\n'
            + I8 + "elif current.revision != observed:",
            I8 + "if observed is not None and current.revision != observed:",
        )],
        "UO-03,05,08,13",
    ),
    "PM-09": (
        "an unobserved save of a missing file is a CONFLICT too",
        [(I12 + "if current.state != DEFAULT:\n", I12 + "if True:  # PM-09\n")],
        "UO-01",
    ),
    "PM-10": (
        "an unobserved save of the same policy is skipped as idempotent",
        [(
            I12 + "if current.state != DEFAULT:\n",
            I12 + "if current.state != DEFAULT and not (\n"
            + I16 + "current.state == RESTORED and current.policy == policy\n" + I12 + "):\n",
        )],
        "UO-03",
    ),
    "PM-11": (
        "place checks removed",
        [(I8 + "self._check_places(location)\n", "")],
        "PF-01..15",
    ),
    "PM-12": (
        "replace retry removed",
        [(
            I12 + "except PermissionError:\n" + I16 + "if self._monotonic() >= deadline:\n",
            I12 + "except PermissionError:\n" + I16 + "if True:  # PM-12\n",
        )],
        "RT-01..04",
    ),
    "PM-13": (
        "replace retry on every OSError",
        [(
            I12 + "except PermissionError:\n" + I16 + "if self._monotonic() >= deadline:\n",
            I12 + "except OSError:\n" + I16 + "if self._monotonic() >= deadline:\n",
        )],
        "RT-08",
    ),
    "PM-20": (
        "a request does not end the re-query schedule",
        [(
            I8 + "self._due, self._waiting = None, False  # a request ends the re-query schedule",
            I8 + "pass  # PM-20",
        )],
        "RR-35",
    ),
    "PM-22": (
        "late answers show SAVED/RESTORED while browsing",
        [
            (
                I12 + "browse.shadow_state = result.state\n" + I12 + "self._emit()\n" + I12 + "return",
                I12 + "browse.shadow_state = result.state\n" + I12 + "self.state = result.state\n"
                + I12 + "self._emit(announce=result.state != DEFAULT)\n" + I12 + "return",
            ),
            (
                I16 + "browse.conflict, browse.reason = observed, result.reason\n"
                + I12 + "self._emit()\n" + I12 + "return",
                I16 + "browse.conflict, browse.reason = observed, result.reason\n"
                + I12 + "self.state = state\n" + I12 + "self._emit(announce=True)\n" + I12 + "return",
            ),
        ],
        "KC-01,03,05,07 (browsing part), RR browse x RESTORED",
    ),
    "PM-23": (
        "a REFUSED current is not adopted",
        [(
            I12 + "if result.state == REFUSED:\n"
            + I16 + "self._chain.adopt(observed.revision)  # no write follows from it",
            I12 + "if False:  # PM-23\n" + I16 + "self._chain.adopt(observed.revision)",
        )],
        "UO-15",
    ),
    "PM-24": (
        "LOCALAPPDATA and lock places not checked",
        [
            (
                "for place in reversed(list(location.parents)[:3]):",
                "for place in reversed(list(location.parents)[:2]):",
            ),
            (
                "for place in (location, location.with_name(LOCK_NAME)):",
                "for place in (location,):",
            ),
        ],
        "PF LOCALAPPDATA 3, lock 3",
    ),
    "PM-25": (
        "lock and read share one deadline",
        [(
            " " * 20 + "deadline = now + self.lock_timeout",
            " " * 20 + "deadline = self.lock_timeout  # PM-25: counted from the load's start",
        )],
        "RB-08",
    ),
    "PM-27": (
        "status_text says the REVISION sentence for UNOBSERVED",
        [(
            '    elif state == CONFLICT and reason == "UNOBSERVED":',
            '    elif state == CONFLICT and reason == "PM-27":',
        )],
        "TX-04,05, UO-13,14, RR-36,41,44,45",
    ),
    "PM-28": (
        "a re-query closed before it ran still reads",
        [(
            I12 + "if self.closed:\n" + I16 + "return None  # closed before it ran: no store I/O at all",
            I12 + "if False:  # PM-28\n" + I16 + "return None",
        )],
        "RR-39",
    ),
    "PM-29": (
        "a revert does not announce an urgent shadow state",
        [(
            "self._emit(announce=self.state in _URGENT or self.state == RESTORED)",
            "self._emit(announce=self.state == RESTORED)",
        )],
        "KC-06,08",
    ),
    "PM-37": (
        "a revert keeps the browsing generation",
        [(I8 + "self._generation = browse.generation\n", "")],
        "KC-11,12,13",
    ),
    "PM-38": (
        "a CONFLICT arriving while browsing is adopted at once",
        [(
            I12 + "if result.state == CONFLICT:\n"
            + I16 + "browse.conflict, browse.reason = observed, result.reason",
            I12 + "if result.state == CONFLICT:\n" + I16 + "self._chain.adopt(observed.revision)\n"
            + I16 + "browse.conflict, browse.reason = observed, result.reason",
        )],
        "KC-05",
    ),
    "PM-40": (
        "an implicit commit ignores BROWSING and its source",
        [(
            I12 + 'if browse is None or browse.source != "user":\n' + I16 + "return\n",
            I12 + "pass  # PM-40\n",
        )],
        "KC-15,16",
    ),
    "PM-41": (
        "a schedule and its tail without a poller",
        [
            (
                I12 + "self._due = self._clock() + RETRY_DELAYS[self._retries] if self._poll else None",
                I12 + "self._due = self._clock() + RETRY_DELAYS[self._retries]",
            ),
            (
                "return self._due if self._poll and not self.closed else None",
                "return self._due if not self.closed else None",
            ),
            (
                "retrying=self._poll and self._due is not None and not self.closed,",
                "retrying=self._due is not None and not self.closed,",
            ),
            (
                "if self.closed or store is None or not self._poll or due is None or self._ticket:",
                "if self.closed or store is None or due is None or self._ticket:",
            ),
        ],
        "RR-43",
    ),
    "PM-42": (
        "a re-query ignores the request marker",
        [(
            "adopt = not chain.requested and chain.revision is None and not chain.conflicted",
            "adopt = chain.revision is None and not chain.conflicted",
        )],
        "RR-36",
    ),
    "PM-48": (
        "a queued save reports REVISION instead of the original reason",
        [(
            "CONFLICT, policy, chain.revision, chain.reason, chain.observed",
            'CONFLICT, policy, chain.revision, "REVISION", chain.observed',
        )],
        "UO-14, RR-45",
    ),
    "PM-49": (
        "the first request keeps an unshown re-query adoption",
        [(
            I16 + "if chain.requeried and not self._requery_shown:\n"
            + " " * 20 + "chain.revision = None  # adopted by a re-query the user has not seen",
            I16 + "pass  # PM-49",
        )],
        "RR-41,44",
    ),
    "PM-50": (
        "a non-browse explicit commit saves while LOADING",
        [(
            I8 + "elif browse is None and self.state == LOADING:\n"
            + I12 + "return  # nothing observed yet and nothing browsed: Enter does not save",
            I8 + "elif False:  # PM-50\n" + I12 + "return",
        )],
        "KC-18",
    ),
    "PM-51": (
        "a reset is refused while browsing over a damaged file",
        [(
            "return self.state == INVALID or (browse is not None and browse.shadow_state == INVALID)",
            "return self.state == INVALID",
        )],
        "KC-19, G16-N reset 12",
    ),
    "PM-52": (
        "BROWSING over a damaged or newer file promises a save",
        [(
            I8 + "if read_state == INVALID:\n"
            + I12 + 'tail = "선택 중 · 저장 안 됨 · 설정 파일 손상"\n'
            + I8 + "elif read_state == FUTURE_VERSION:\n"
            + I12 + 'tail = "선택 중 · 저장 안 됨 · 다른(새) 버전의 설정을 보존"\n'
            + I8 + 'elif source == "program":',
            I8 + 'if source == "program":',
        )],
        "TX-09,10, RR browse x {INVALID, FUTURE}",
    ),
    "PM-53": (
        "every request takes the marker lock",
        [(
            I8 + "if not chain.requested:  # only the GUI writes the marker, once",
            I8 + "if True:  # PM-53",
        )],
        "RR-45",
    ),
    # --- optional (section 7) ---
    "PM-44": (
        "a revert does not adopt a shadow CONFLICT",
        [(
            I12 + "self._chain.adopt(browse.conflict.revision)  # shown now; a new choice may save",
            I12 + "pass  # PM-44",
        )],
        "KC-06",
    ),
    "PM-45": (
        "a non-browse revert returns to an origin",
        [(
            I8 + "if self.closed or browse is None:\n" + I12 + "return\n" + I8 + "self._browse = None\n"
            + I8 + "self.current = browse.shadow_policy",
            I8 + "if self.closed:\n" + I12 + "return\n" + I8 + "if browse is None:\n"
            + I12 + "self.current, self._generation = DEFAULT_POLICY, self._generation + 1\n"
            + I12 + "self._emit()\n" + I12 + "return\n" + I8 + "self._browse = None\n"
            + I8 + "self.current = browse.shadow_policy",
        )],
        "KC-17",
    ),
    "PM-46": (
        "NO_STORE enters BROWSING",
        [(
            I8 + "if self.store is None:  # nothing to save: never BROWSING",
            I8 + "if False:  # PM-46",
        )],
        "KC-14",
    ),
    "PM-47": (
        "a program BROWSING says the user sentence",
        [('        elif source == "program":\n', '        elif source == "PM-47":\n')],
        "TX-08, KC-16",
    ),
}
MANDATORY = 33


def main() -> None:
    text = (STAGE / "candidate" / FILE).read_text("utf8")
    out = STAGE / "mutants"
    out.mkdir(exist_ok=True)
    names = list(MUTANTS)
    assert len(names) == MANDATORY + 4 and names.index("PM-44") == MANDATORY
    for name, (title, edits, expect) in MUTANTS.items():
        work = text
        for old, new in edits:
            assert work.count(old) == 1, (name, old)
            work = work.replace(old, new)
        assert work != text, name
        compile(work, FILE, "exec")
        data = json.dumps(
            {"id": name, "title": title, "file": FILE, "edits": edits, "expect": expect,
             "optional": names.index(name) >= MANDATORY},
            ensure_ascii=False,
            indent=1,
        ).encode("utf8") + b"\n"
        (out / f"{name}.json").write_bytes(data)
        print(name, hashlib.sha256(data).hexdigest()[:16], title)


if __name__ == "__main__":
    main()
