"""G-P12c r2 HEAVY (root-approved): r1 mutants MG-* (build/g-p12c/impl/mutants/*.json)
against the r2 candidate content.py on the publish-order stack.
usage: python heavy_mutants.py CHECK | <MG-ID|RESTORE> <tree>"""
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path("D:/project/Recoryn/build/g-p12c")
SOURCE = ROOT / "r2/candidate/src/recoryn/ui/content.py"
REL = "src/recoryn/ui/content.py"
PINNED = "3cd3ef3e8126e0a81b186e69b0bbe62a1da30a61ed6c0be4482c80d9c7c90422"
IDS = ["MG-A", "MG-B", "MG-C", "MG-D", "MG-E", "MG-F", "MG-R", "MG-V", "MG-SC", "MG-VE",
       "MG-KE", "MG-AN", "MG-KM", "MG-Q4"]
REFUSED = [ROOT / "r2/candidate", ROOT / "impl/candidate"]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def original() -> str:
    data = SOURCE.read_bytes()
    assert sha(data) == PINNED, ("original", sha(data))
    return data.decode("utf-8")


def spec(ident: str) -> dict:
    return json.loads((ROOT / "impl/mutants" / f"{ident}.json").read_text(encoding="utf-8"))


def mutate(ident: str, source: str) -> str:
    record = spec(ident)
    assert record["file"] == REL, (ident, record["file"])
    assert source.count(record["old"]) == 1, (ident, source.count(record["old"]))
    return source.replace(record["old"], record["new"], 1)


def main(argv: list[str]) -> int:
    ident = argv[1]
    source = original()
    if ident == "CHECK":
        hashes = {sha(source.encode())}
        for name in IDS:
            text = mutate(name, source)
            compile(text, REL, "exec")
            hashes.add(sha(text.encode()))
            print(name, "count=1 compile=ok", sha(text.encode())[:16])
        assert len(hashes) == len(IDS) + 1, "two mutants collide"
        return 0
    tree = pathlib.Path(argv[2]).resolve()
    assert all(tree != refused.resolve() for refused in REFUSED), ("refused tree", tree)
    target = tree / REL
    known = {sha(source.encode())} | {sha(mutate(name, source).encode()) for name in IDS}
    assert sha(target.read_bytes()) in known, ("unknown target content", sha(target.read_bytes()))
    text = source if ident == "RESTORE" else mutate(ident, source)
    target.write_bytes(text.encode("utf-8"))
    for pyc in (tree / "src/recoryn/ui/__pycache__").glob("content.*.pyc"):
        pyc.unlink()
    print(ident, sha(text.encode())[:16])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
