#!/usr/bin/env python3
"""digests.py BEFORE AFTER    every line that AFTER has more than BEFORE, in files under compiler/, reference/, docs/ (or anywhere) with a digest of 64 digits, by kind of file; and
whether the old digest of a file that changed still stands anywhere in AFTER: SHA-256 with LF and with CRLF, and git's name."""
import hashlib, re, subprocess, sys
from pathlib import Path
a, b = map(Path, sys.argv[1:]); git = lambda t, *x: subprocess.run(["git", *x], cwd=t, capture_output=True, check=True).stdout
CODE = {".py", ".ml", ".mli", ".c", ".h", ".ps1", ".sh", ".cmd", ".bat", ".rs"}; HEX = re.compile(rb"(?<![0-9A-Fa-f])[0-9A-Fa-f]{64}(?![0-9A-Fa-f])")
files = lambda t: {n: (t / n).read_bytes() for n in git(t, "ls-files", "-z").decode().split("\0") if n}
x, y = files(a), files(b); changed = [n for n in y if x.get(n) != y[n]]; unknown = 0
print(len(changed), "files changed or new:", sum(n not in x for n in changed), "new")
for n in changed:
    more = [d for d in HEX.findall(y[n]) if d not in set(HEX.findall(x.get(n, b"")))]
    code = Path(n).suffix.lower() in CODE; loose = re.findall(rb"[0-9A-Fa-f]{32,}", y[n]) if code and n not in x else []; unknown += code * len(more)
    if more or loose: print("  %-60s %d digests more, %s" % (n, len(more), "CODE: check_pins.py must know them" if code else "no code: check_pins.py doesn't read it"), loose[:2] or "")
stale = 0
for n in changed:
    if n in x:
        old = x[n]; names = {hashlib.sha256(old).hexdigest(), hashlib.sha256(old.replace(b"\n", b"\r\n")).hexdigest(), hashlib.sha1(b"blob %d\0" % len(old) + old).hexdigest()}
        for m, t in y.items():
            for d in names:
                if d.encode() in t.lower(): stale += 1; print("  OLD DIGEST of", n, "stands in", m)
print("%d new digests in code, %d old digests of changed files left" % (unknown, stale)); sys.exit(bool(unknown or stale))
