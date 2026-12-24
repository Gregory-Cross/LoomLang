"""wrong_byte.py FOLDER CLONE : one wrong byte in each patch of FOLDER, one at a time. CLONE has the real order as commits, one for each step (order.sh of the report).
A: with SHA256SUMS as it is: does `Sums` see it? B: the list renewed too, as if the branch itself were wrong: which printed name of the page is the first to differ? The tests of a Step aren't run here,
so they can only notice earlier. The byte is a letter in an added line, near the middle of the patch."""
import hashlib, re, subprocess, sys, tempfile
from pathlib import Path
F, C = map(Path, sys.argv[1:]); git = lambda *a, at=C, ok=True, **k: subprocess.run(["git", "-C", str(at), *a], capture_output=True, check=ok, **k)
shas = git("rev-list", "--reverse", "HEAD~13..HEAD").stdout.decode().split(); base = git("rev-parse", "HEAD~13").stdout.decode().strip()
before = lambda *k: [p for x in k for p in sorted((F / "before").glob(x + "-*.patch"))]
steps = [("C", before("01", "02", "03", "05")), ("D", before("06")), ("E", before(*("%02d" % i for i in range(7, 15)))), ("E, more", before("more"))]
steps += [("1, step %d" % i, [p]) for i, p in enumerate(sorted((F / "series").glob("*.patch")), 1)] + [("6", before("sheet"))]
FIVE = ["compiler/m2/editions", "compiler/m2/machine", "compiler/m2/runtime", "compiler/m2/integration", "reference/ocaml/src"]
def shown(at, rev, name):      # what the page prints after this step
    n = lambda *p: tuple(git("rev-parse", rev + ":" + x, at=at).stdout.decode().strip()[:7] for x in p)
    if name in ("C", "D"): return git("rev-parse", rev + "^{tree}", at=at).stdout.strip()
    return n(*FIVE) if name.startswith("1") else n("reference/lean", "docs/start", *FIVE)
seen = {}
with tempfile.TemporaryDirectory() as t:
    w = Path(t) / "w"; git("worktree", "add", "-q", "--detach", str(w), base)
    for k, (name, patches) in enumerate(steps):
        for p in patches:
            raw = p.read_bytes(); at = [m.start() for m in re.finditer(rb"(?m)(?<=^\+)[^\n]*?[a-z]{4}", raw) if raw[m.start():m.start() + 2] != b"++"]
            i = next(x for x in range(at[len(at) // 2] + 1, len(raw)) if 97 <= raw[x] < 122); bad = raw[:i] + bytes([raw[i] + 1]) + raw[i + 1:]
            a = hashlib.sha256(bad).hexdigest() not in (p.parent / "SHA256SUMS").read_text()
            git("reset", "-q", "--hard", shas[k - 1] if k else base, at=w); where = None
            for q in patches:
                if git("apply", "--index", "-", at=w, ok=False, input=bad if q == p else q.read_bytes()).returncode: where = "in its own step: doesn't apply"; break
            else:
                git("-c", "user.name=x", "-c", "user.email=x@x", "commit", "-q", "-m", "x", at=w); f = git("diff", "--name-only", shas[k], "HEAD", at=w).stdout.decode().split()
                assert len(f) == 1, f
                where = "in its own step: another name" if shown(w, "HEAD", name) != shown(C, shas[k], name) else "at `Whole HEAD` in section 7"      # one file differs, and it isn't one of the two left out
                assert not re.search(r"reference/ocaml/run\.py$|development/stream_reference\.py$", f[0]) or where.startswith("in"), f
                where += " (" + f[0] + ")"
            seen[p.name] = (a, where); print("%-8s %-34s Sums: %-10s without the list: %s" % (name, p.name, "WRONG" if a else "NOT SEEN", where), flush=True)
    git("worktree", "remove", "--force", str(w))
print(len(seen), "patches,", sum(a for a, _ in seen.values()), "seen by Sums")
