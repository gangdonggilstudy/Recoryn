"""Static checks of the r5 candidates: table column counts, relative links, build links,
placeholder forms, CR/BOM/final LF, and the r4/r4b -> r5 line diff summary."""

from __future__ import annotations

import difflib
import json
import re
from pathlib import Path

R5 = Path(__file__).resolve().parent.parent
DOCS = R5.parent
REPO = DOCS.parents[1]
CAND = R5 / "candidate"
PREV = {
    "g04-management-commit-boundary.md": DOCS / "r4-d06/candidate/g04-management-commit-boundary.md",
    "g04-unfinished-session-cases.md": DOCS / "r4-d06/candidate/g04-unfinished-session-cases.md",
    "g04-f3-hold-review.md": DOCS / "r4-d06/candidate/g04-f3-hold-review.md",
    "assignments.md": DOCS / "r4b-d06/candidate/assignments.md",
}
TARGET = {
    "g04-management-commit-boundary.md": "docs/implementation/",
    "g04-unfinished-session-cases.md": "docs/testing/",
    "g04-f3-hold-review.md": "docs/reviews/",
    "assignments.md": "docs/collaboration/",
}


def strip_code(text: str) -> str:
    text = re.sub(r"(?ms)^(```|~~~)[^\n]*\n.*?^\1[^\n]*(?:\n|$)", "", text)
    return re.sub(r"(`+)(?:(?!\1).)*?\1", "", text, flags=re.S)


def table_problems(text: str, start: int = 0) -> list[tuple[int, int, int]]:
    problems, header = [], None
    lines = text.split("\n")
    for i, line in enumerate(lines, 1):
        if i < start:
            continue
        if line.startswith("|"):
            n = line.count("|") - line.count("\\|")
            if header is None:
                header = n
            elif n != header:
                problems.append((i, header, n))
        else:
            header = None
    return problems


def main() -> None:
    result = {}
    for name, prev in PREV.items():
        text = (CAND / name).read_text(encoding="utf-8")
        raw = (CAND / name).read_bytes()
        old = prev.read_text(encoding="utf-8")
        body = strip_code(text)
        links = re.findall(r"(?<!!)\[[^\]\n]+\]\(([^)\n#]+)(?:#[^)\n]*)?\)", body)
        missing = []
        for target in links:
            if "://" in target:
                continue
            path = (REPO / TARGET[name] / target).resolve()
            if not path.exists():
                missing.append(target)
        diff = list(difflib.unified_diff(old.split("\n"), text.split("\n"), lineterm="", n=0))
        added = sum(1 for d in diff if d.startswith("+") and not d.startswith("+++"))
        removed = sum(1 for d in diff if d.startswith("-") and not d.startswith("---"))
        old_problems = {(h, n) for _, h, n in table_problems(old)}
        new_problems = [p for p in table_problems(text) if (p[1], p[2]) not in old_problems]
        result[name] = {
            "cr": raw.count(b"\r"), "bom": raw.startswith(b"\xef\xbb\xbf"), "final_lf": raw.endswith(b"\n"),
            "table_problems_new": new_problems[:10], "table_problems_total": len(table_problems(text)),
            "table_problems_prev": len(table_problems(old)),
            "relative_links": len(links), "missing_links": missing,
            "build_links": [t for t in links if "build/" in t],
            "placeholders": sorted(set(re.findall(r"\[[^\]\n]*대기\]", text))),
            "lines_added": added, "lines_removed": removed,
        }
    (R5 / "work/check-r5.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
