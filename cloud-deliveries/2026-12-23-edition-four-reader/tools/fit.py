#!/usr/bin/env python3
"""After the series was fitted to a new main: did anything but line numbers and context change?
    python3 -B fit.py REPO OLD_BASE OLD_PATCHES NEW_BASE NEW_PATCHES        exit 0: nothing else. 1: something, and each place is named. 2: a series doesn't apply
    python3 -B fit.py REPO BASE PATCHES --places FILE ...                   where the series touches these files: patch, lines before the patch, function
REPO is a clone that has both commits. Nothing is written into its files, its index or its branches: the patches go into an index of their own.
Both series are applied for real. Then, patch by patch and file by file, the lines that go and the lines that come are held against each other, each with the function, class or
heading in which it stands. So a line that kept its text and landed in another function is noticed too. If it stands in the same function
beside other lines, the place is printed as LOOK: that is what a fit does to its context, and a person has to read it. A file that isn't text is compared by its bytes. Python 3.9, git."""
import os, re, subprocess, sys, tempfile
from pathlib import Path

def git(repo, *args, env=None, ok=True):
    p = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, env={**os.environ, **(env or {})})
    if ok and p.returncode: print("git " + " ".join(args[:3]) + ": " + p.stderr.decode(errors="replace").strip()[:600]); sys.exit(2)
    return p.stdout

def order(folder):
    names = [p for p in Path(folder).glob("*.patch")]
    if not names or any(not re.match(r"\d+-", p.name) for p in names): sys.exit(f"{folder}: patches are named NUMBER-WORDS.patch")
    return sorted(names, key=lambda p: int(p.name.split("-")[0]))

def trees(repo, base, folder):
    """[(name of the patch, tree before, tree after)]"""
    out = []
    with tempfile.TemporaryDirectory() as t:
        env = {"GIT_INDEX_FILE": os.path.join(t, "index")}; git(repo, "read-tree", base, env=env); before = git(repo, "write-tree", env=env).decode().strip()
        for p in order(folder):
            git(repo, "apply", "--cached", "--whitespace=nowarn", str(p.resolve()), env=env); after = git(repo, "write-tree", env=env).decode().strip(); out.append((p.stem, before, after)); before = after
    return out

HEAD = re.compile(r"(?:\s*(?:async\s+)?(?:def|class)\s+(\w+))|(?:(#{1,4} .+))|(?:(?!\s|[{}#/*]|if\b|for\b|else\b|return\b)([A-Za-z_][^;{=]*\()|^([A-Z_]{3,})\s*=)")
def places(text, kind):
    """for each line the innermost function, class or heading in which it stands"""
    out, stack = [], []
    for line in text:
        bare = line.lstrip(); indent = len(line) - len(bare); m = HEAD.match(line)
        if kind == "py":
            if bare.strip() and not bare.startswith("#"):
                while stack and stack[-1][0] >= indent and bare[0] not in ")]}": stack.pop()
            if m and m[1]: stack.append((indent, m[1]))
            out.append(".".join(n for _, n in stack) or "top of the file")
        else:
            if m and (m[2] if kind == "md" else m[3] if kind in ("c", "h", "ml") else None): stack = [(0, (m[2] or m[3]).strip().rstrip("(").split()[-1] if m[3] else m[2].strip())]
            out.append(stack[-1][1] if stack else "top of the file")
    return out

def blob(repo, tree, path):
    p = subprocess.run(["git", "-C", str(repo), "cat-file", "blob", f"{tree}:{path}"], capture_output=True); return p.stdout if p.returncode == 0 else None

def blocks(repo, before, after, path):
    """[(first line before, count, place, lines that go, lines that come)], or the two bytes for a file that isn't text"""
    a, b = blob(repo, before, path), blob(repo, after, path)
    if any(x is not None and b"\0" in x for x in (a, b)): return [(0, 0, "not text", [str(hash(a))], [str(hash(b))])]
    split = lambda x: (x or b"").decode("utf-8", "surrogateescape").split("\n"); a, b = split(a), split(b); kind = path.rsplit(".", 1)[-1]; pa, pb = places(a, kind), places(b, kind); out = []
    text = git(repo, "diff", "--no-color", "--no-ext-diff", "--no-renames", "-U0", before, after, "--", path).decode("utf-8", "surrogateescape")
    for m in re.finditer(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", text, re.M):
        x, n, y, k = int(m[1]), int(m[2] or 1), int(m[3]), int(m[4] or 1)
        out.append((x, n, pa[x - 1] if n and x else pb[y - 1] if k and y else "top of the file", a[x - 1:x - 1 + n] if n else [], b[y - 1:y - 1 + k] if k else [], [pa[i] for i in range(x - 1, x - 1 + n)] if n else [], [pb[i] for i in range(y - 1, y - 1 + k)] if k else []))
    return out

def neighbours(repo, before, after, path):
    """for each block the nearest lines around it that stay and aren't empty"""
    a = (blob(repo, after, path) or b"").decode("utf-8", "surrogateescape").split("\n"); out = []
    text = git(repo, "diff", "--no-color", "--no-ext-diff", "--no-renames", "-U0", before, after, "--", path).decode("utf-8", "surrogateescape")
    for m in re.finditer(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@", text, re.M):
        y, k = int(m[1]), int(m[2] or 1); i, j = (y - 2, y - 1 + k) if k else (y - 1, y)
        while i >= 0 and not a[i].strip(): i -= 1
        while j < len(a) and not a[j].strip(): j += 1
        out.append((a[i] if i >= 0 else "", a[j] if j < len(a) else "", y))
    return out

def files(repo, before, after): return git(repo, "diff", "--no-renames", "--name-only", "-z", before, after).decode().split("\0")[:-1]

def lines(found):
    """the change as text alone: what goes and what comes, each line with its place"""
    out = []
    for f in found:
        if len(f) == 5: out += [("-", f[2], f[3][0]), ("+", f[2], f[4][0])]; continue
        out += [("-", p, l) for p, l in zip(f[5], f[3])] + [("+", p, l) for p, l in zip(f[6], f[4])]
    return out

def compare(repo, old, new):
    bad = moved = look = 0
    if [o[0] for o in old] != [n[0] for n in new]: print("the two series have other patches:", [o[0] for o in old], [n[0] for n in new]); return 1
    for (name, a, b), (_, c, d) in zip(old, new):
        fo, fn = files(repo, a, b), files(repo, c, d)
        for path in sorted(set(fo) | set(fn)):
            if path not in fn or path not in fo: bad += 1; print(f"{name}: {path}: touched only by the {'old' if path in fo else 'new'} series"); continue
            x, y = blocks(repo, a, b, path), blocks(repo, c, d, path); p, q = lines(x), lines(y)
            if p == q or sorted(p) == sorted(q):
                u, v = neighbours(repo, a, b, path), neighbours(repo, c, d, path)
                for l, m in zip(u, v):
                    if l[:2] != m[:2] and len(u) == len(v): look += 1; print(f"{name}: {path}: LOOK, line {m[2]} has another neighbour: before it {m[0].strip()[:90]!r}, after it {m[1].strip()[:90]!r}")
            if p == q: moved += [f[0] for f in x] != [f[0] for f in y] or blob(repo, a, path) != blob(repo, c, path); continue
            if sorted(p) == sorted(q) and [l for l in p if l[0] == "+"] == [l for l in q if l[0] == "+"] and [l for l in p if l[0] == "-"] == [l for l in q if l[0] == "-"]: moved += 1; continue     # the same lines, cut into other hunks
            bad += 1; print(f"{name}: {path}: CHANGED"); rest = list(q); gone = []
            for l in p:
                if l in rest: rest.remove(l)
                else: gone.append(l)
            for word, some in (("only in the old series", gone), ("only in the new series", rest)):
                for s, place, l in some[:12]: print(f"    {word}, in {place}:  {s}{l[:200]}")
                if len(some) > 12: print(f"    ... and {len(some) - 12} more")
            if not gone and not rest: print("    the same lines in another order")
    print(f"{len(old)} patches: " + (f"{bad} files CHANGED" if bad else "nothing changed but line numbers and context") + f"; {moved} files moved or have another surrounding" + (f"; {look} places with another neighbour, to be read by a person" if look else "")); return int(bool(bad))

def main():
    if "--places" in sys.argv:
        k = sys.argv.index("--places"); repo, base, folder = sys.argv[1:k]; want = sys.argv[k + 1:]; print("| Patch | File | Lines before the patch | Function | goes / comes |\n|---|---|---|---|---|")
        for name, a, b in trees(repo, base, folder):
            for path in files(repo, a, b):
                if any(path.endswith(w) for w in want):
                    for f in blocks(repo, a, b, path): print(f"| {name} | {path.split('/')[-1]} | {f[0]}{'–%d' % (f[0] + f[1] - 1) if f[1] > 1 else '' if f[1] else ', after it'} | `{f[2]}` | {len(f[3])} / {len(f[4])} |")
        return 0
    if len(sys.argv) != 6: sys.exit(__doc__)
    repo, ob, op, nb, np = sys.argv[1:]; return compare(repo, trees(repo, ob, op), trees(repo, nb, np))
if __name__ == "__main__": sys.exit(main())
