"""plan.json: every choice of the owner's letters, applied in memory, and what comes out.  python3 plan2.py DELIVERY CLONE_WITH_THE_BASE PREVIOUS_PLAN
What a patch makes of its files depends on these files alone, so each patch is applied once for each state of its files that occurs."""
import hashlib, itertools, json, os, re, subprocess, sys, tempfile
from pathlib import Path
D, G, OLD = Path(sys.argv[1]), sys.argv[2], json.loads(Path(sys.argv[3]).read_text())
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
LET = dict(a="two editions", b="five programs", c="shelf by interest", d="your own solution", e="two comparisons", f="what edition 4 is for", g="compiling for visitors", h="larger grants",
           i="what a proof is", j="ways to the proofs", k="program 21, colours of a map", l="program 22, two circuits", m="repeat the 42 points", n="the browser runs edition 4", o="begin with edition 4")
NEEDS = dict(c="b", f="b", h="b", k="b", l="b", m="b", n="a", o="an")
def row(d, patch, w="", wo=""):
    msg = patch if (D/d/(patch + ".msg")).exists() else patch.rsplit(".without-g", 1)[0]
    return {"patch": patch, "message": msg, "with": w, "without": wo, "sha256": sha(D/d/(patch + ".patch")), "message_sha256": sha(D/d/(msg + ".msg"))}
q = "owner"; R = [row(q, p.stem, p.stem[0]) for p in sorted((D/q).glob("[a-j]-*.patch")) if p.stem != "i-2-proved-page"]
R.insert([r["patch"][0] for r in R].index("j"), row(q, "i-2-proved-page", "i"))
R += [row(q, p.stem, "n") for p in sorted((D/q).glob("n-[1-6]*.patch"))] + [row(q, "n-7-browser-runs-both", "gn"), row(q, "n-7-browser-runs-both.without-g", "n", "g"), row(q, "n-8-browser-runs-both-shelf", "bn"), row(q, "n-9-limits-tested", "n"), row(q, "nf-edition-4-in-the-browser", "fn"), row(q, "o-begin-with-4", "o")]
R += [row(q, "k-1-colours", "k"), row(q, "l-1-circuits", "l")]
for x, w, wo in (("k", "k", "l"), ("l", "l", "k"), ("kl", "kl", "")):
    R += [row(q, f"kl-2-rows.{x}", w, wo), row(q, f"kl-3-page.{x}.with-c", w + "c", wo), row(q, f"kl-3-page.{x}.without-c", w, wo + "c"), row(q, f"kl-4-browser.{x}.without-n", w, wo + "n")]
R += [row(q, "m-repeat-42-points", "m")]
assert sorted(r["patch"] for r in R) == sorted(p.stem for p in (D/q).glob("*.patch"))
plan = {"main": OLD["main"], "before": OLD["before"], "freeze": OLD["freeze"], "series": [row("series", p.stem) for p in sorted((D/"series").glob("*.patch"))], "owner": R, "letters": LET, "needs": NEEDS,
        "marked": ["README.md", "docs/start", "docs/spec/README.md", "examples", "reference/ocaml/README.md", "reference/lean/E3-shelf/README.md", "playground", "compiler/m2/development/layout_writer_test.py"]}
def git(*a, index=None, given=None):
    p = subprocess.run(["git", "-c", "core.whitespace=-trailing-space,-blank-at-eof", *a], cwd=G, input=given, capture_output=True, env={**os.environ, **({"GIT_INDEX_FILE": index} if index else {})})
    if p.returncode: raise SystemExit(f"{a[:3]}: {p.stderr.decode()[-600:]}")
    return p.stdout
tmp = tempfile.mkdtemp(); IX = tmp + "/i"
listing = lambda t: {x.split("\t", 1)[1]: x.split("\t")[0] for x in git("ls-tree", "-r", "-z", t).decode().split("\0") if x}
raw = lambda d, r: (D/d/(r["patch"] + ".patch")).read_bytes()
tree = os.environ.get("BEGIN", "44d169ec67c94a41a3d46e4039f3d890b0510189"); git("read-tree", tree, index=IX)
for r in plan["series"]: git("apply", "--cached", "-", index=IX, given=raw("series", r)); r["tree"] = git("write-tree", index=IX).decode().strip()
base = r["tree"]; first = listing(base)
def ok(c): return all(set(NEEDS.get(x, "")) <= set(c) for x in c)
CH = [c for n in range(len(LET) + 1) for c in ("".join(x) for x in itertools.combinations(LET, n)) if ok(c)]
now = {c: dict() for c in CH}      # what differs from the base
for r in R:
    files = re.findall(rb"^diff --git a/.* b/(.*)$", raw(q, r), re.M); files = [f.decode() for f in files]
    use = [c for c in CH if set(r["with"]) <= set(c) and not set(r["without"]) & set(c)]; memo = {}
    for c in use:
        state = tuple(now[c].get(f, first.get(f)) for f in files)
        if state not in memo:
            git("read-tree", "--empty", index=IX)
            lines = "".join(f"{s.split()[0]} {s.split()[2]}\t{f}\n" for f, s in zip(files, state) if s)
            if lines: git("update-index", "--index-info", index=IX, given=lines.encode())
            git("apply", "--cached", "-", index=IX, given=raw(q, r))
            memo[state] = {x.split("\t", 1)[1]: "{} blob {}".format(*x.split()[:2]) for x in git("ls-files", "-s", "-z", index=IX).decode().split("\0") if x}
        now[c].update(memo[state])
    print(f"{r['patch']:36} in {len(use):5} choices, {len(memo)} different states of its files", flush=True)
inside = lambda f: any(f == m or f.startswith(m + "/") for m in plan["marked"])
small = {f: s for f, s in first.items() if inside(f)}
def mark(d):
    whole = {**small, **d}; return hashlib.sha256("".join(f"{whole[f]}\t{f}\0" for f in sorted(whole, key=str.encode)).encode()).hexdigest()[:16]
assert not (bad := {f for f in {f for c in CH for f in now[c]} if not inside(f)}), bad
plan["marks"] = {c: mark(now[c]) for c in CH}
plan["pages"] = {f: s.split()[2] for f, s in first.items() if inside(f)}
(D/"plan.json").write_text(json.dumps(plan, indent=0, ensure_ascii=False) + "\n")
git("read-tree", base, index=IX); print("trees with all letters:"); r_all = [r for r in R if not r["without"]]; assert all(set(r["with"]) <= set(LET) for r in r_all)
for r in r_all: git("apply", "--cached", "-", index=IX, given=raw(q, r)); print(git("write-tree", index=IX).decode().strip(), r["patch"])
got = {f: s for f, s in listing(git("write-tree", index=IX).decode().strip()).items()}; assert got == {**first, **now["".join(LET)]}
print(len(CH), "choices, all applied;", len(set(plan["marks"].values())), "different results; none:", base)
json.dump({c: {f: s.split()[2] for f, s in d.items()} for c, d in now.items()}, open(sys.argv[4], "w"))
