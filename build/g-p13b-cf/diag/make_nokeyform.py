"""Diagnosis variant: the delivered c-f test without its two key-form assertions, to see
whether the provider-call oracle alone detects MF-1 (F-01) and MF-5 (F-02)."""
from pathlib import Path

H = Path(__file__).resolve().parent
source = (H.parent / "candidate/tests/ui/test_g13b_live_terms_ui.py").read_text("utf8")
lines = [
    '    assert first["stream_scope"]["config_key"] == before.artifact_digest + ":cpu"\n',
    '        assert second["stream_scope"]["config_key"] == after.artifact_digest + ":cpu"\n',
]
for line in lines:
    assert source.count(line) == 1, line
    source = source.replace(line, "")
(H / "variant_nokeyform.py").write_text(source, "utf8", newline="\n")
print("ok")
