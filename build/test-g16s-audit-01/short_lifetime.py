"""TEST-G16S-AUDIT-01 mechanism harness (pytest plugin, `-p short_lifetime`).

Shortens only the deletion-history receipt lifetime (the default `lifetime_ns`
argument of HistoryClockSample.within) to G16S_LIFETIME_NS so that the wall-time
dependence shows within one module run. The 5 s audit request interval and every
other explicit lifetime argument are unchanged. Test harness only; never shipped.
"""
import os

from recoryn.storage import deletion_history as _dh

_SHORT = int(os.environ["G16S_LIFETIME_NS"])
_original = _dh.HistoryClockSample.within
assert _dh.REQUEST_INTERVAL_NS < _SHORT < _dh.LIFETIME_NS


def _within(self, start, lifetime_ns=_dh.LIFETIME_NS):  # type: ignore[no-untyped-def]
    if lifetime_ns == _dh.LIFETIME_NS:
        lifetime_ns = _SHORT
    return _original(self, start, lifetime_ns)


_dh.HistoryClockSample.within = _within  # type: ignore[method-assign]
