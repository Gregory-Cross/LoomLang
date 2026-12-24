"""stale.py FOLDER...: trees after each commit, the first being main. A written digest (8 or more hex digits at the start of a
SHA-256, or a Git blob name) that fits a file of an earlier tree, but no file of this one, is stale. Bounded by the files that Git tracks."""
import re, subprocess, sys
from hashlib import sha1, sha256
from pathlib import Path
HEX = re.compile(rb"(?<![0-9A-Za-z])[0-9a-fA-F]{8,64}(?![0-9A-Za-z])")
old, base = {}, None
for folder in map(Path, sys.argv[1:]):
    names = subprocess.run(["git", "ls-files", "-z"], cwd=folder, capture_output=True, check=True).stdout.decode().split("\0")[:-1]
    now, texts = {}, {}
    for n in names:
        b = (folder / n).read_bytes(); texts[n] = b
        now[sha256(b).hexdigest()] = n; now[sha1(b"blob %d\0" % len(b) + b).hexdigest()] = n
    heads, olds = {d[:8] for d in now}, {}
    for d, n in old.items(): olds.setdefault(d[:8], []).append((d, n))
    seen = 0; stale = []
    for n, b in texts.items():
        for m in set(HEX.findall(b)):
            h = m.decode().lower()
            if any(d.startswith(h) for d in now if d[:8] == h[:8]) if h[:8] in heads else False: seen += 1
            elif any(d.startswith(h) for d, _ in olds.get(h[:8], [])): stale.append((n, h[:16], next(x for d, x in olds[h[:8]] if d.startswith(h))))
    print(f"{folder.name}: {len(names)} files, {seen} written digests fit a file, stale {len(stale)}")
    for s in stale: print("   ", *s)
    old.update(now)
