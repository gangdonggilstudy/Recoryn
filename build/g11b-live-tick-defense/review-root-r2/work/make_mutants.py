"""Re-derive R1-M1/M2/M3 from the r2 candidate ai_bridge.py and compare with review-root-r1 bytes."""

import hashlib
import json
from pathlib import Path

UNIT = Path("D:/project/Recoryn/build/g11b-live-tick-defense")
ME = UNIT / "review-root-r2"
CAND = UNIT / "r2/candidate/src/recoryn/ui/ai_bridge.py"
R1 = UNIT / "review-root-r1/mutants"

spec = json.loads((R1 / "mutants.json").read_text(encoding="utf-8"))
source = CAND.read_text(encoding="utf-8")
assert hashlib.sha256(source.encode()).hexdigest().startswith("1327f9e2")
result = {}
for name, entry in spec.items():
    text = source
    for old, new in entry["edits"]:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    data = text.encode("utf-8")
    digest = hashlib.sha256(data).hexdigest()
    r1_bytes = (R1 / (name + ".py")).read_bytes()
    (ME / "mutants" / (name + ".py")).write_bytes(data)
    result[name] = {
        "sha256": digest,
        "r1_sha256_recorded": entry["sha256"],
        "same_as_r1_file": data == r1_bytes,
        "edits": entry["edits"],
    }
(ME / "mutants" / "mutants.json").write_text(
    json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
)
print(json.dumps({k: (v["sha256"][:8], v["same_as_r1_file"]) for k, v in result.items()}))
