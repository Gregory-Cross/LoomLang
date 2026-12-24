#!/usr/bin/env python3
"""python3 -B apply_more.py CLONE [--begin-with-4] [--without 11]   Put the patches of this folder on the clone that after-the-freeze/apply.py made.

Looks at the clone itself for what the owner said yes to: 07 needs "two editions" (a), 08 the sentence that it corrects, 10 "what a proof is" (i); one that lacks its
page is left out and named. 09 goes in only with --begin-with-4. One commit a patch; stops at the first that doesn't apply, with nothing of it in."""
import hashlib, subprocess, sys
from pathlib import Path
here, args = Path(__file__).resolve().parent / "patches", sys.argv[1:]
if not args or args[0].startswith("-"): sys.exit(__doc__)
clone = Path(args[0])
def git(*a, given=None, fail=False):
    p = subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "core.whitespace=-trailing-space,-blank-at-eof", *a], cwd=clone, input=given, capture_output=True)
    if p.returncode and not fail: sys.exit(f"STOP: git {' '.join(a[:3])}: {p.stderr.decode()[-500:]}")
    return p
text = lambda f: git("show", "HEAD:" + f, fail=True).stdout.decode("utf-8")
if git("status", "--porcelain").stdout.strip(): sys.exit("STOP: the clone isn't clean")
two, proof = "edition 4" in text("docs/start/SHEET.md").lower(), bool(text("docs/start/PROVED.md"))
shelf = "the browser runs only edition 3" in text("examples/README.md")
out = {n.strip() for i, a in enumerate(args) if a == "--without" for n in args[i + 1].split(",")}
why = {"07": None if two else "the page on two editions (a) isn't in", "08": None if shelf else "the shelf's page doesn't say that sentence",
       "09": ("no --begin-with-4" if "--begin-with-4" not in args else None if two else "needs 07"), "10": None if proof else "PROVED.md (i) isn't in"}
sums = dict(reversed(l.split()) for l in (here / "SHA256SUMS").read_text().splitlines())
for p in sorted(here.glob("*.patch")):
    n = p.name[:2]
    if n == "07" and "On Linux, as a trial with ordinary GCC" not in text("README.md"): p = here / "variants/07-without-g.patch"
    raw, name = p.read_bytes(), p.relative_to(here).as_posix()
    if hashlib.sha256(raw).hexdigest() != sums[name]: sys.exit(f"STOP: {name} isn't the file that was delivered")
    if n in out or why.get(n): print(f"left out: {p.stem}: {'as asked' if n in out else why[n]}"); continue
    if git("apply", "--index", "-", given=raw, fail=True).returncode: sys.exit(f"STOP: {p.name} doesn't apply; the clone stands at the patch before it")
    git("commit", "-q", "-F", str(next(here.glob(n + "-*.msg"))))
    print(git("rev-parse", "HEAD^{tree}").stdout.decode().strip(), p.stem, flush=True)
