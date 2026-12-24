"""Makes the fitted patches from the delivered ones. python3 fit.py BASE(clone with a..i) OUT"""
import hashlib, os, re, shutil, subprocess, sys
from pathlib import Path
S = Path(__file__).resolve().parents[1]; A = S/"d/second-lines/patches"; B = S/"d/four-new-programs"; LR = S/"d/last-reader2"
OUT = Path(sys.argv[1]); shutil.rmtree(OUT, ignore_errors=True)
for d in ("series", "owner"): (OUT/d).mkdir(parents=True)
W = S/"fit/w"
def git(*a, given=None, ok=True, cwd=None):
    p = subprocess.run(["git", "-c", "core.whitespace=-trailing-space,-blank-at-eof", *a], cwd=cwd or W, input=given, capture_output=True)
    if ok and p.returncode: raise SystemExit(f"git {a}: {p.stderr.decode()[-600:]}")
    return p.stdout
def start(ref):
    shutil.rmtree(W, ignore_errors=True); subprocess.run(["git", "clone", "-q", S/"base2", W], check=True)
    git("config", "user.name", "Claude"); git("config", "user.email", "noreply@anthropic.com"); git("remote", "add", "x", S/"treeB"); git("fetch", "-q", "x"); git("remote", "add", "y", S/"treeA"); git("fetch", "-q", "y"); git("checkout", "-q", ref)
def put(p, *extra): git("apply", "--index", *extra, "-", given=Path(p).read_bytes()); git("commit", "-q", "-m", Path(p).stem)
def edit(path, *pairs):
    f = W/path; t = f.read_text(encoding="utf-8")
    for old, new in pairs:
        assert t.count(old) == 1, (path, t.count(old), old[:90]); t = t.replace(old, new)
    f.write_text(t, encoding="utf-8")
def give(name, msg=None):
    git("add", "-A"); raw = git("diff", "--cached", "--full-index", "--binary", "HEAD"); assert raw, name
    (OUT/(name + ".patch")).write_bytes(raw)
    if msg: (OUT/(name + ".msg")).write_text(msg, encoding="utf-8")
    git("commit", "-q", "-m", name)
def same(src, name): shutil.copy(str(src) + ".patch", OUT/(name + ".patch")); shutil.copy(str(src) + ".msg", OUT/(name + ".msg"))
def log(words): return git("log", "--format=%H", "--fixed-strings", "--grep", words, "-1", "origin/after-the-freeze", cwd=W).decode().strip()

ROWS = (Path(__file__).parent/'rows.txt').read_text(encoding='utf-8')

import lean_join
C = re.compile(r"<<<<<<< ours\n(.*?)=======\n(.*?)>>>>>>> theirs\n", re.S)
def three(p):   # git's three-way merge; what clashes stays marked
    subprocess.run(["git", "apply", "--3way", "--index", str(p)], cwd=W, capture_output=True)
def settle(path, rule, count):
    f = W/path; t = f.read_text(encoding="utf-8"); assert len(C.findall(t)) == count, (path, len(C.findall(t)))
    f.write_text(C.sub(lambda m: rule(m[1], m[2]), t), encoding="utf-8")
def swap(old, new):
    def rule(o, h): assert o.count(old) == 1, (old, o[:200]); return o.replace(old, new)
    return rule
def clean(): assert not git("grep", "-lE", "^(<<<<<<< ours|>>>>>>> theirs)", ok=False).strip(), git("grep", "-lE", "^(<<<<<<< ours|>>>>>>> theirs)")

# --- series: 01 to 16 of last-reader; 17 = the proofs of 21 and 22, 18 = "enters", both fitted
for d in ("series", "owner"):
    for n in sorted((LR/d).glob("*.patch")): same(n.with_suffix(""), f"{d}/{n.stem}")
L = "reference/lean/E4-shelf/"; start("origin/after-the-freeze"); S16 = log("Four checks that missed something"); git("checkout", "-q", S16)
subprocess.run([sys.executable, str(Path(__file__).parent/"guard.py"), str(W)], check=True)
subprocess.run([sys.executable, "-B", "checks/edition3.py", "--write"], cwd=W/"reference/lean/E4", check=True, capture_output=True)
give("series/17-one-name-in-two-files", "Refuse a proof that names an axiom, file by file, in the check of both editions\n\nOf two theorems of one name in two files Lean keeps one. So two proofs with a hole could hide behind each other,\nand 1 = 2 passed. One planted fault more in each folder.\n")
m = (Path(__file__).parent/"r5-mends.patch").read_text(encoding="utf-8")
git("apply", "--index", "--include=docs/start/check_pages.py", "-", given=m.encode()); give("series/18-links-to-headings", "Check of the pages: a link to a heading that isn't there is noticed\n")
three(B/"series/13-proofs-21-22.patch"); lean_join.main(W); clean()
HERE = Path(__file__).parent; AUD = L + "checks/Audit.lean"; own = lambda n: (HERE/n).read_text(encoding="utf-8")
first21 = "example (n k : Nat) (rows c q : List Nat) : LoomE4.Colours.program.enters none (coloursInput n k rows c q) = true := enters n k rows c q\n"
last22 = "(w = .case ⟨\"circuit\", 2⟩ 0 (.tuple []) ∨ ∃ j, w = .case ⟨\"circuit\", 2⟩ 1 (.nat j)) :=\n  answered n a b hn ha hb\n"
edit(AUD, (first21, first21 + own("audit21.txt")), (last22 + "end\n", last22 + own("audit22.txt").rstrip("\n") + "\n"), ("`LoomE4.Circuits.yes_iff, `LoomE4.Circuits.invalid_iff,", "`LoomE4.Circuits.yes_iff, `LoomE4.Circuits.raw_returns, `LoomE4.Circuits.invalid_iff,"))
fp = (W/L/"checks/fingerprints.txt").read_text(); y = [l for l in fp.split("\n") if l.startswith("LoomE4.Circuits.yes_iff ")][0]
edit(L + "checks/fingerprints.txt", (y + "\n", "LoomE4.Circuits.raw_returns 13a405f26d05b036738af54225bfed06863d621caca2dbbc4f675280af9b8539\n" + y + "\n"))
edit("reference/lean/E4/THEOREMS.md", ("Five programs are written for edition 4 alone:", "Seven programs are written for edition 4 alone:"), ("\n## What isn't proved\n", ROWS + "\n## What isn't proved\n"))
give("series/19-proofs-21-22", (B/"series/13-proofs-21-22.msg").read_text())
three(A/"11-enters.patch")
settle(L + "README.md", swap("seventy-five faults", "seventy-six faults"), 1); settle(L + "Shelf4.lean", lambda o, h: o + h, 1); clean()
edit("reference/lean/E4/THEOREMS.md", ("(`LoomE3.returned_back`). So what", "(`LoomE3.returned_back`). Edition 4 lets a program, an input and a schedule in exactly if edition 3 does (`LoomE3.enters_on4`). So what"))
give("series/20-enters", (A/"11-enters.msg").read_text())

# --- owner: a to j of last-reader; i-2 fitted; k = 21, l = 22, m = the 42 points, n = the browser runs edition 4, o = begin with 4
git("checkout", "-q", log("Add a page that shows what a proved program is")); three(A/"10-proved-page.patch")
settle("docs/start/PROVED.md", lambda o, h: h, 1); clean(); edit("docs/start/PROVED.md", ("for them it is proved what a yes tells you: [what is proved]", "for all of them but one, 11, it is proved what a yes tells you: [what is proved]")); give("owner/i-2-proved-page", (A/"10-proved-page.msg").read_text())
for i, n in enumerate("01-page-engine-delivered 02-page-delivered 03-page-engine 04-page-words 05-page-tests 06-page-mends".split(), 1): same(A/n, f"owner/n-{i}-{n[3:]}")
same(A/"08-browser-runs-both-shelf", "owner/n-8-browser-runs-both-shelf"); 
ROW = swap("A page that steps through runs of edition 3 in the browser.", "A page that steps through runs of editions 3 and 4 in the browser.")
git("checkout", "-q", "origin/after-the-freeze"); three(A/"07-browser-runs-both.patch"); settle("README.md", ROW, 1); clean(); give("owner/n-7-browser-runs-both", (A/"07-browser-runs-both.msg").read_text())
put(A/"09-begin-with-4.patch"); git("reset", "-q", "--soft", "HEAD~1"); edit("README.md", ("were written for edition 3 and say so; they give", "were written for edition 3; they give")); give("owner/o-begin-with-4", (A/"09-begin-with-4.msg").read_text())
for q in sorted((OUT/"owner").glob("n-[1-6]*.patch")): put(q)
edit("playground/app.js", ("The lengths of the two numbers alone fix all this", "Only the lengths of the two numbers, and whether one of them is 0, fix all this"))
t = re.sub(r"(?m)^(---|\+\+\+) .*$", lambda m: m[1] + (" a" if m[1] == "---" else " b") + "/playground/test/edition4.mjs", own("tests.diff"))
git("apply", "-", given=t.encode()); give("owner/n-9-limits-tested", "Playground: test the borders of the page's limits, and say what fixes the working space\n")
edit("docs/start/EDITION-4.md", ("To try it you need Linux and the evaluator, the program that runs Loom:", "The files of parts 1 and 2 also run [in the browser](RUN.md#in-the-browser-on-any-system), which shows the same results and prices but writes no record. To type the commands here you need Linux and the evaluator, the program that runs Loom:"))
give("owner/nf-edition-4-in-the-browser", "What edition 4 is good for: its files run in the browser too\n")
git("checkout", "-q", S16)
for p in sorted((LR/"owner").glob("*.patch")):
    if p.stem[0] != "g": put(p)
three(A/"variants/07-without-g.patch"); n = len(C.findall((W/"README.md").read_text(encoding="utf-8")))
if n: settle("README.md", ROW, n)
clean(); give("owner/n-7-browser-runs-both.without-g")

git("checkout", "-q", log("Add a page that shows what a proved program is")); git("apply", "--index", str(LR/"owner/j-way-to-the-proofs.patch"))
edit("examples/09-shortest-walk/README.md", ("is proved for every input, by the", "is proved for every graph and every certificate of its form, by the")); give("owner/j-way-to-the-proofs", (LR/"owner/j-way-to-the-proofs.msg").read_text())
git("checkout", "-q", "origin/after-the-freeze")
edit("examples/20-ramsey-graph/README.md", ("does both runs again and keeps no record.\n", "does both runs again and keeps no record.\n\n" + [l[1:] for l in (B/"owner/l-repeat-42-points.patch").read_text(encoding="utf-8").split("\n") if l.startswith("+**You can repeat it**")][0] + "\n"))
git("apply", "--index", "--include=docs/start/stream-loop.py", str(B/"owner/l-repeat-42-points.patch"))
edit("examples/20-ramsey-graph/README.md", ("**You can repeat it** with the evaluator alone.", "**You can repeat it** on Linux with the evaluator alone."))
edit("docs/start/stream-loop.py", ("if len(sys.argv) == 4 and sys.argv[3].isdigit(): SECONDS", "if len(sys.argv) == 4 and sys.argv[3].isdecimal() and 0 < int(sys.argv[3]) < 10**6: SECONDS")); give("owner/m-repeat-42-points", (B/"owner/l-repeat-42-points.msg").read_text())
def folder(src, name, drop, msg):
    raw = b"".join(p for p in re.split(rb"(?=^diff --git )", Path(src).read_bytes(), flags=re.M) if p and not re.match(rb"diff --git a/examples/(README.md|catalogue.json|run.py) ", p))
    git("apply", "--index", "-", given=raw)
    for e in drop: edit(*e)
    give(name, msg)
# b, mended: the two networks of 18 ask for what run.py allows also without h
git("checkout", "-q", log("Say on the pages for visitors that there are two editions")); git("apply", "--index", str(LR/"owner/b-five-programs.patch"))
dig = lambda p: hashlib.sha256((W/p).read_bytes()).hexdigest(); N18 = "examples/18-sorting-network/"; o5, oa, oc = dig(N18 + "wires-5.json"), dig(N18 + "answers.json"), dig("examples/catalogue.json")
for f in ("wires-5.json", "wires-12.json", "network.py"): edit(N18 + f, ("100000000", "10000000"))
edit(N18 + "answers.json", (o5, dig(N18 + "wires-5.json"))); edit("examples/catalogue.json", (oa, dig(N18 + "answers.json"))); edit("examples/run.py", (oc, dig("examples/catalogue.json")))
edit(N18 + "README.md", ("prints the last file.", "prints the last file. The allowance that it writes is enough up to 12 wires."))
give("owner/b-five-programs", (LR/"owner/b-five-programs.msg").read_text())
NOC = git("rev-parse", "HEAD").decode().strip(); put(LR/"owner/c-shelf-by-interest.patch"); WITHC = git("rev-parse", "HEAD").decode().strip(); git("checkout", "-q", NOC)
folder(B/"owner/j-colours.patch", "owner/k-1-colours", [("examples/21-colours/README.md", ("None of them says anything about the number of colours.", "If several things are wrong, the program names the one it meets first: it looks at the rows, then the colours, then the points. None of these answers says anything about the number of colours."))], (B/"owner/j-colours.msg").read_text())
folder(B/"owner/k-circuits.patch", "owner/l-1-circuits", [("examples/22-circuits/README.md",  
    ("`run.py` answers up to 13 lines, if you raise W and C to 1000000000; at 14", "For this pair `run.py` answers up to 13 lines, if you raise W and C to 10000000; at 14"),
    ("For the last two rows we ran the evaluator without it.", "For the last two rows we ran the evaluator without it. The record grows with the gates too, and `run.py` ends a run whose record reaches 64 MiB (`No answer: stdout-cap`): in our trials with 13 lines two circuits of 15 gates each went through, and with 20 gates each some pairs did and some didn't. For larger ones add `--prepare --records my-circuits` to the command, with a new folder, and give the start in it to `docs/start/stream-loop.py`, as on the page of [program 18](../18-sorting-network/README.md)."),
    ("Anything else, such as a gate that reads a later line, gets", "Anything else that the edition lets in, such as a gate that reads a later line, gets"),
    ("they don't, and j is an input on which they differ.", "they don't, and j is an input on which they differ: line i carries binary digit i of j, counted from the right and from 0."),
    ("The last line is what the circuit says.", "The last line is what the circuit says; without gates that is the last input line."))], (B/"owner/k-circuits.msg").read_text())
rowsof = {}
for p in ("j-colours", "k-circuits"):
    t = (B/"owner"/(p + ".patch")).read_text(encoding="utf-8"); cat = t[t.index("b/examples/catalogue.json\n"):]
    rowsof["k" if p[0] == "j" else "l"] = re.search(r'\+  \{\n(\+    .*\n)+', cat).group(0).replace("\n+", "\n")[1:]
prog = {"k": "21", "l": "22"}
def shelfrows(which):
    cat = W/"examples/catalogue.json"; t = cat.read_text(); assert t.endswith("  }\n]\n")
    t = t[:-len("\n]\n")] + "".join(",\n" + rowsof[w].rstrip("\n") + "\n  }" for w in which) + "\n]\n"
    import json; assert [r["name"][:2] for r in json.loads(t)][-len(which):] == [prog[w] for w in which]
    cat.write_text(t)
    run = W/"examples/run.py"; r = run.read_text(); r, n = re.subn(r"(?m)^CAT_SHA = '[0-9a-f]{64}'$", f"CAT_SHA = '{hashlib.sha256(t.encode()).hexdigest()}'", r); assert n == 1; run.write_text(r)
MSG = {"k": "Name program 21 on the shelf's page and in its catalogue\n", "l": "Name program 22 on the shelf's page and in its catalogue\n", "kl": "Name programs 21 and 22 on the shelf's page and in its catalogue\n"}
SAY = "Program 16 checks a certificate too: its yes is `1`. Programs 18, 19 and 20 get no certificate"
SAYS = {"k": "Programs 16 and 21 check a certificate too: their yes is `1`. Programs 18, 19 and 20 get no certificate",
        "l": "Program 16 checks a certificate too: its yes is `1`. Programs 18, 19, 20 and 22 get no certificate",
        "kl": "Programs 16 and 21 check a certificate too: their yes is `1`. Programs 18, 19, 20 and 22 get no certificate"}
UP = {"k": "15 to 21", "l": "15 to 20 and 22", "kl": "15 to 22"}
LINES = {"k": "| [21-colours](21-colours/README.md) | a certificate that k colours are enough for a map, and fewer are not, in edition 4 |\n", "l": "| [22-circuits](22-circuits/README.md) | do two circuits say the same on every input? Answered without a certificate, in edition 4 |\n"}
PLACE = {"k": (" equations in 0 and 1 have a solution, or none |", " equations in 0 and 1 have a solution, or none · [21](21-colours/README.md) k colours are enough for a map, and fewer are not |"),
         "l": (" whether a graph has s points all joined, or t all apart |", " whether a graph has s points all joined, or t all apart · [22](22-circuits/README.md) whether two circuits say the same on every input |")}
for c, at in (("", NOC), (".with-c", WITHC)):
    for which in ("k", "l", "kl"):
        git("checkout", "-q", at); R = "examples/README.md"
        if not c:
            shelfrows(which); give(f"owner/kl-2-rows.{which}", MSG[which])
            n = len(which); t = (W/R).read_text(encoding="utf-8"); last = [l for l in t.split("\n") if l.startswith("| [20-ramsey-graph]")][0] + "\n"
            edit(R, ("It runs 20 programs with two inputs or more each, two of them also in other forms, and prints 48 lines", f"It runs {20+n} programs with two inputs or more each, two of them also in other forms, and prints {48+2*n} lines"),
                 (last, last + "".join(LINES[w] for w in which)), (SAY, SAYS[which]))
        else: edit(R, *(PLACE[w] for w in which), ("15 to 20 are written for edition 4", UP[which] + " are written for edition 4"), (SAY, SAYS[which]))
        give(f"owner/kl-3-page.{which}{c or '.without-c'}", MSG[which])
        if c: continue
        edit(R, ("not one for edition 4 (15 to 20): the browser", f"not one for edition 4 ({UP[which]}): the browser")); give(f"owner/kl-4-browser.{which}.without-n", MSG[which])
shutil.rmtree(W)
for d in ("series", "owner"):
    fs = sorted(f for f in (OUT/d).iterdir()); (OUT/d/"SHA256SUMS").write_text("".join(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}\n" for f in fs))
print(len(list(OUT.rglob("*.patch"))), "patches")
