"""G-P13b-d non-author review (p8): independent reproduction of the no-behaviour claims.
Reads HEAD blobs with git show; writes nothing outside this folder."""
import ast
import hashlib
import io
import json
import marshal
import pathlib
import subprocess
import sys
import tokenize

REPO = pathlib.Path("D:/project/Recoryn")
UNIT = REPO / "build/g-p13b-d"
HEAD = "e76cf56"


def blob(path: str) -> bytes:
    return subprocess.run(["git", "-C", str(REPO), "show", f"{HEAD}:{path}"],
                          capture_output=True, check=True).stdout


out: dict = {}
src_path = "src/recoryn/models/artifacts.py"
before = blob(src_path)
after = (UNIT / "candidate" / src_path).read_bytes()
out["sha"] = {"head": hashlib.sha256(before).hexdigest(), "cand": hashlib.sha256(after).hexdigest()}
out["cr"] = [before.count(b"\r"), after.count(b"\r")]
b_lines, a_lines = before.split(b"\n"), after.split(b"\n")
out["newlines"] = [before.count(b"\n"), after.count(b"\n")]
changed = [i + 1 for i, (x, y) in enumerate(zip(b_lines, a_lines)) if x != y]
out["changed_lines"] = changed
out["changed_all_comments"] = all(
    b_lines[i - 1].lstrip().startswith(b"#") and a_lines[i - 1].lstrip().startswith(b"#")
    for i in changed)
bt, at = before.decode("utf-8"), after.decode("utf-8")
out["ast_equal"] = ast.dump(ast.parse(bt), include_attributes=True) == ast.dump(
    ast.parse(at), include_attributes=True)
name = "src/recoryn/models/artifacts.py"
out["bytecode_equal"] = marshal.dumps(compile(bt, name, "exec")) == marshal.dumps(
    compile(at, name, "exec"))


def toks(text: str) -> list:
    skip = {tokenize.COMMENT, tokenize.NL}
    return [(t.type, t.string, t.start, t.end)
            for t in tokenize.generate_tokens(io.StringIO(text).readline) if t.type not in skip]


out["tokens_equal_without_comments"] = toks(bt) == toks(at)
comments_b = [t.string for t in tokenize.generate_tokens(io.StringIO(bt).readline)
              if t.type == tokenize.COMMENT]
comments_a = [t.string for t in tokenize.generate_tokens(io.StringIO(at).readline)
              if t.type == tokenize.COMMENT]
out["comment_count"] = [len(comments_b), len(comments_a)]
out["comment_diff"] = [[x, y] for x, y in zip(comments_b, comments_a) if x != y]
# The negative control the verifier must not hide: a non-comment change is detected.
mutated = at.replace('WHISPER_VOCABULARIES = ("vocabulary.json", "vocabulary.txt")',
                     'WHISPER_VOCABULARIES = ("vocabulary.txt", "vocabulary.json")')
assert mutated != at
out["negative_order_detected"] = {
    "ast": ast.dump(ast.parse(bt), include_attributes=True) != ast.dump(ast.parse(mutated),
                                                                        include_attributes=True),
    "bytecode": marshal.dumps(compile(bt, name, "exec")) != marshal.dumps(compile(mutated, name, "exec")),
    "tokens": toks(bt) != toks(mutated),
}

doc_path = "docs/testing/g13-manual-model-cases.md"
doc_b = blob(doc_path)
doc_a = (UNIT / "candidate" / doc_path).read_bytes()
section = (UNIT / "work/section.md").read_bytes()
out["doc"] = {
    "head_sha": hashlib.sha256(doc_b).hexdigest(),
    "cand_sha": hashlib.sha256(doc_a).hexdigest(),
    "head_is_prefix": doc_a.startswith(doc_b),
    "tail_equals_section": doc_a[len(doc_b):] == section,
    "tail_first_bytes": doc_a[len(doc_b):len(doc_b) + 20].decode("utf-8", "replace"),
    "cr": [doc_b.count(b"\r"), doc_a.count(b"\r")],
}
lines = doc_b.decode("utf-8").split("\n")
out["cited_doc_lines"] = {n: lines[n - 1][:400] for n in (351, 475, 483, 506, 679)}
rv = blob("docs/reviews/g13-manual-model-review.md").decode("utf-8").split("\n")
out["cited_review_lines"] = {n: rv[n - 1][:400] for n in (256, 257, 258, 295, 296, 297, 298)}
aio = blob("src/recoryn/models/_artifact_io.py").decode("utf-8").split("\n")
out["artifact_io_322"] = aio[321][:300]
tm = blob("tests/unit/test_manual_models.py").decode("utf-8").split("\n")
out["test_1070_1076"] = tm[1069:1076]
gs04 = blob("docs/testing/gs04-provider-facts-cases.md").decode("utf-8").split("\n")
out["gs04_36"] = gs04[35][:300]
grep = subprocess.run(["git", "-C", str(REPO), "grep", "-n", "VOCABULARY_AMBIGUOUS", HEAD, "--"],
                      capture_output=True, text=True, encoding="utf-8").stdout.splitlines()
out["vocabulary_ambiguous_grep"] = grep
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
