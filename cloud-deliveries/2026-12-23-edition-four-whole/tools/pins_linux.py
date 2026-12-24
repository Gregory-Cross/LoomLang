"""Which code literals that look like a SHA-256 does a tree have more than main, and does compiler/check_pins.py speak of their files? Its own walk is used; its check needs the PC.
usage: pins_linux.py MAIN TREE"""
import re, sys
from collections import Counter
from pathlib import Path
def found(tree):
    s = (tree/"compiler/check_pins.py").read_text(encoding="utf-8"); suffix = eval(re.search(r"^CODE = (.*?)$", s, re.M)[1]) if re.search(r"^CODE = ", s, re.M) else {".py", ".ml", ".c", ".h"}
    skip = {"cloud-deliveries", ".git", ".lake"}; c = {}
    for p in tree.rglob("*"):
        if p.is_file() and p.suffix in suffix and not skip & set(p.relative_to(tree).parts):
            n = Counter(re.findall(r"(?<![0-9A-Fa-f])[0-9A-Fa-f]{64}(?![0-9A-Fa-f])", p.read_text(encoding="utf-8", errors="replace")))
            if n: c[p.relative_to(tree).as_posix()] = sum(n.values())
    return c, s
a, _ = found(Path(sys.argv[1])); b, s = found(Path(sys.argv[2])); print("literals:", sum(a.values()), "on main,", sum(b.values()), "here"); bad = 0
for f in sorted(b):
    if b[f] != a.get(f, 0): ok = Path(f).name in s; bad += not ok; print(f, a.get(f, 0), "->", b[f], "named in check_pins.py" if ok else "NOT NAMED: check_pins.py will end with 1")
sys.exit(bool(bad))
