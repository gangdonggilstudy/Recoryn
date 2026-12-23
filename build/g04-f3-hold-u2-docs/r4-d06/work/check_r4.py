"""Static checks of r3 candidates: tables, links, placeholders, forbidden patterns."""
from pathlib import Path
import re
import sys

OUT = Path(__file__).resolve().parents[1]
REPO = OUT.parents[2]
CAND = OUT / "candidate"
TARGET = {
    "g04-management-commit-boundary.md": "docs/implementation/",
    "g04-unfinished-session-cases.md": "docs/testing/",
    "g04-f3-hold-review.md": "docs/reviews/",
    "assignments.md": "docs/collaboration/",
}
problems = []
report = {}


def strip_code(line):
    return re.sub(r"(`+)(?:(?!\1).)*?\1", "``", line)


for name, folder in TARGET.items():
    text = (CAND / name).read_text(encoding="utf-8")
    lines = text.split("\n")
    # tables: consecutive lines starting with '|'
    tables = 0
    i = 0
    while i < len(lines):
        if lines[i].startswith("|"):
            block = []
            while i < len(lines) and lines[i].startswith("|"):
                block.append((i + 1, lines[i]))
                i += 1
            tables += 1
            counts = {ln: strip_code(l).count("|") for ln, l in block}
            if len(set(counts.values())) != 1:
                first = block[0][1]
                odd = [l for ln, l in block if strip_code(l).count("|") != strip_code(first).count("|")]
                base_path = OUT / "work" / "base" / name
                base_text = base_path.read_text(encoding="utf-8") if base_path.exists() else ""
                if odd and all(l in base_text.split("\n") for l in odd):
                    report.setdefault("pre_existing_in_BASE", []).append((name, [l[:60] for l in odd]))
                else:
                    problems.append((name, "table column mismatch", sorted(counts.items())[:3], sorted(set(counts.values()))))
        else:
            i += 1
    # relative markdown links must resolve inside the repo
    links = re.findall(r"(?<!!)\[[^\]\n]+\]\(([^)\n#]+)(?:#[^)\n]*)?\)", "\n".join(strip_code(l) for l in lines))
    bad = []
    pseudo = [x for x in links if any(c.isspace() for c in x)]  # not a CommonMark link destination
    if pseudo:
        report.setdefault("not_links_whitespace_destination", []).append((name, pseudo))
    links = [x for x in links if x not in pseudo]
    for target in links:
        if target.startswith("http"):
            continue
        if "build/" in target:
            bad.append(target)
            continue
        resolved = (REPO / folder / target).resolve()
        rel = resolved.relative_to(REPO).as_posix()
        exists = resolved.exists() or rel in (
            "docs/implementation/g04-management-commit-boundary.md", "docs/reviews/g04-f3-hold-review.md")
        if not exists:
            bad.append(target)
    if bad:
        problems.append((name, "bad links", sorted(set(bad))[:10]))
    report[name] = dict(tables=tables, links=len(links))
    for pattern in ["Co-authored-by", "Signed-off-by", "TODO", "TBD", "\r"]:
        if pattern in text:
            problems.append((name, "forbidden pattern", pattern))

for k, v in report.items():
    print(k, v)
print("PROBLEMS", len(problems))
for p in problems:
    print(p)
sys.exit(1 if problems else 0)
