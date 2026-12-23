"""Emulate a core.autocrlf=true checkout of HEAD on an LF archive tree.
usage: crlf_tree.py <repo> <tree>
Converts LF->CRLF for every index file git reports as i/lf whose attributes are not -text."""
import pathlib
import subprocess
import sys

repo, tree = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
out = subprocess.run(["git", "-C", str(repo), "ls-files", "--eol", "-z"], capture_output=True, check=True).stdout
converted = skipped = 0
for rec in out.split(b"\0"):
    if not rec:
        continue
    meta, path = rec.split(b"\t", 1)
    fields = meta.split()
    index_eol, attr = fields[0].decode(), " ".join(f.decode() for f in fields[2:])
    target = tree / path.decode("utf-8")
    if index_eol != "i/lf" or "-text" in attr or not target.is_file():
        skipped += 1
        continue
    data = target.read_bytes()
    if b"\r" in data:
        skipped += 1
        continue
    target.write_bytes(data.replace(b"\n", b"\r\n"))
    converted += 1
print("converted", converted, "skipped", skipped)
