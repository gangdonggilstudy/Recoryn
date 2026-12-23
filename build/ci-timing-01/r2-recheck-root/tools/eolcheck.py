import pathlib, sys, hashlib
for tree in sys.argv[1:]:
    t = pathlib.Path(tree)
    py = [p for p in list((t / "src").rglob("*.py")) + list((t / "tests").rglob("*.py")) if p.stat().st_size]
    lf_only = [p for p in py if b"\r" not in p.read_bytes()]
    bare_lf = [p for p in py if p.read_bytes().count(b"\n") != p.read_bytes().count(b"\r\n")]
    src = [p for p in py if "src" in p.relative_to(t).parts[:1]]
    print(tree, "py", len(py), "src", len(src), "lf_only", len(lf_only), "has_bare_lf", len(bare_lf))
    for rel in ("src/recoryn/storage/chunks.py", "src/recoryn/storage/library.py", "src/recoryn/app/recording.py", "tests/integration/test_seal_mutex.py"):
        b = (t / rel).read_bytes()
        print("  ", rel, hashlib.sha256(b.replace(b"\r\n", b"\n")).hexdigest()[:16], "CRLF" if b"\r\n" in b else "LF")
