"""G04-F3-HOLD-U2-DOCS-R4B: r4 assignments candidate + 5 rows + 1 status cell.

Input  : r4-d06/candidate/assignments.md (read only, sha pinned)
Output : r4b-d06/candidate/assignments.md, r4b-d06/work/proof-r4b.json
No tests, no git writes. Asserts exact-once edits and inverse recovery of the r4 candidate.
"""
import hashlib
import json
from pathlib import Path

W = Path(__file__).resolve().parent
OUT = W.parent
R4 = OUT.parent / "r4-d06" / "candidate" / "assignments.md"
R4_SHA = "620de366a5ce33b8fdaa699005fc6f5e2c377f60d05f15afec648bbca8542c7a"
ANCHOR_ID = "TEST-G16S-AUDIT-01"
NEW_IDS = ["PRIV-QTIMER-S3-PUBLISH", "TEST-UI-RECEIPT-02", "GS-P01-OBS1-FIX", "G09a-D28-G1U", "GS-P01"]
PLACEHOLDERS = ["[CI 결과 대기]", "[공개 대기]", "[검토 대기]", "[HEAVY 결과 대기]", "[봉인 대기]", "[구현 결과 대기]", "[판정 대기]"]
STATUS_ID = "PRIV-QTIMER-S3"
OLD_STATUS = (
    " OPEN_S3_OBSERVATION — ui/main.py 468행에서 1482행으로 이어지는 종료 callback이 삭제된 QTimer에 접근해 "
    "RuntimeError를 stderr에 남긴다. 단언 실패는 아니다. HEAD helper에서도 나는 기존 현상이며 원인은 미정이다 "
)
NEW_STATUS = (
    " FIX_PUBLISH_CANDIDATE — 관측 원문: ui/main.py 468행에서 1482행으로 이어지는 종료 callback이 삭제된 QTimer에 접근해 "
    "RuntimeError를 stderr에 남긴다. 단언 실패는 아니다. HEAD helper에서도 나는 기존 현상이며 원인은 미정이다. "
    "이후 root 진단 a1d0a758이 원인(지연 삭제가 queued 종료 완료보다 먼저 처리됨)을 정했고, 수정은 PRIV-QTIMER-S3-PUBLISH 행의 "
    "공개 후보 4d7b297에서 공개를 기다린다. main 공개·같은 SHA CI 성공 전에는 CLOSED가 아니다 "
)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def row_of(text: str, key: str) -> str:
    hits = [line for line in text.splitlines(keepends=True) if line.startswith("| " + key + " |")]
    assert len(hits) == 1, (key, len(hits))
    return hits[0]


def main() -> None:
    raw = R4.read_bytes()
    assert sha(raw) == R4_SHA and b"\r" not in raw and not raw.startswith(b"\xef\xbb\xbf")
    base = raw.decode("utf-8")

    rows_raw = (W / "rows-r4b.txt").read_bytes()
    assert b"\r" not in rows_raw and rows_raw.endswith(b"\n")
    rows = rows_raw.decode("utf-8").splitlines(keepends=True)
    ids = [line.split("|")[1].strip() for line in rows]
    assert ids == NEW_IDS, ids
    for line in rows:
        assert len(line.split("|")) == 7 and line.startswith("| ") and line.endswith(" |\n"), line[:40]
        assert "\n" not in line[:-1]
    for key in NEW_IDS:
        assert ("| " + key + " |") not in base, key

    anchor = row_of(base, ANCHOR_ID)
    result = base.replace(anchor, anchor + "".join(rows), 1)

    before = row_of(base, STATUS_ID)
    cells = before.rstrip("\n").split("|")
    assert len(cells) == 7 and cells[5] == OLD_STATUS, repr(cells[5][:80])
    cells[5] = NEW_STATUS
    after = "|".join(cells) + "\n"
    assert result.count(before) == 1
    result = result.replace(before, after, 1)

    inverse = result.replace(after, before, 1).replace(anchor + "".join(rows), anchor, 1)
    assert inverse == base
    assert len(result.splitlines()) == len(base.splitlines()) + len(rows)

    data = result.encode("utf-8")
    assert b"\r" not in data and data.endswith(b"\n")
    (OUT / "candidate").mkdir(exist_ok=True)
    (OUT / "candidate" / "assignments.md").write_bytes(data)
    proof = {
        "input": {"path": "build/g04-f3-hold-u2-docs/r4-d06/candidate/assignments.md", "bytes": len(raw), "sha256": R4_SHA},
        "output": {"path": "build/g04-f3-hold-u2-docs/r4b-d06/candidate/assignments.md", "bytes": len(data), "sha256": sha(data)},
        "rows_file_sha256": sha(rows_raw),
        "added_after": ANCHOR_ID,
        "added_row_ids": ids,
        "status_cell": {"id": STATUS_ID, "before": before, "after": after},
        "inverse_recovers_r4_candidate": True,
        "line_delta": len(rows),
        "placeholders": {ph: result.count(ph) - base.count(ph) for ph in PLACEHOLDERS},
        "placeholders_in_r4_candidate_unchanged": {ph: base.count(ph) for ph in ("[R16 결과 대기]", "[r8 판정 대기]")},
    }
    (W / "proof-r4b.json").write_bytes((json.dumps(proof, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    print(json.dumps({k: proof[k] for k in ("output", "added_row_ids", "line_delta", "placeholders")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
