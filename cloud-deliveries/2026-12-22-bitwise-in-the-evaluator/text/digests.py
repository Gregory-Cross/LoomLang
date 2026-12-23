"""Write DIGESTS.txt: SHA-256 of every file here that differs from the second text, old and new. Run: python3 -B digests.py SECOND_TEXT_FOLDER [--check]

SECOND_TEXT_FOLDER is the delivery 2026-12-22-multiplication-edition-second-text on its branch, at commit 38edc4eb.
"""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OLD = Path(sys.argv[1])
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
skip = lambda n: n == "DIGESTS.txt" or "__pycache__" in n or n.startswith("readers/") or n == "REPORT.md"
files = lambda root: {n: digest(p) for p in root.rglob("*") if p.is_file() and not skip(n := p.relative_to(root).as_posix())}


def text():
    old, new = files(OLD), files(HERE)
    out = ["Files that changed: path, then SHA-256 in the second text and in the third."]
    out += ["%s\n  old %s\n  new %s" % (n, old[n], new[n]) for n in sorted(old.keys() & new.keys()) if old[n] != new[n]]
    out += ["", "New files."] + ["%s  %s" % (new[n], n) for n in sorted(new.keys() - old.keys())]
    out += ["", "Left out, besides readers/ and REPORT.md."] + ["%s  %s" % (old[n], n) for n in sorted(old.keys() - new.keys())]
    out += ["", "Unchanged: %d files." % sum(old[n] == new[n] for n in old.keys() & new.keys())]
    a, b = (json.loads((r / "cases/checks.json").read_text(encoding="utf-8"))["starts"] for r in (OLD, HERE))
    assert a.keys() == b.keys()
    out += ["", "Record digests in cases/checks.json that changed, of %d." % sum(len(e["record_sha256"]) for e in b.values())]
    for n in sorted(b):
        for o in b[n]["record_sha256"]:
            if a[n]["record_sha256"][o] != b[n]["record_sha256"][o]:
                out.append("%s %s\n  old %s\n  new %s" % (n, o, a[n]["record_sha256"][o], b[n]["record_sha256"][o]))
        assert {k: v for k, v in a[n].items() if k != "record_sha256"} == {k: v for k, v in b[n].items() if k != "record_sha256"}, n
    return "\n".join(out) + "\n"


if "--check" in sys.argv:
    sys.exit(0 if (HERE / "DIGESTS.txt").read_text(encoding="utf-8") == text() else "DIGESTS.txt differs")
(HERE / "DIGESTS.txt").write_text(text(), encoding="utf-8", newline="\n")
