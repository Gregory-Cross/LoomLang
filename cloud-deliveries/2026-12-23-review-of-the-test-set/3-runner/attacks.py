"""Attacks on run.py, seal.py and sentences.py: each in a scratch copy, by the real command line.

  python3 -B attacks.py EDITION EVALUATOR TREE SCRATCH OUT.jsonl [WORD...]

EDITION: a folder with EDITION.md, descriptor.json and tests/ (the author's set or the patched one). EVALUATOR: a built evaluator with the decided
names. TREE: a repository with compiler/m2 and the decided names. One line per attack: title, exit, last line, and whether it was noticed (exit 1
or 2, or, for an evaluator, exit 3; for a compiled tree only exit 1 or 2, as its best is 3). A control must not be noticed. Linux, gcc."""
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path

EDITION, EVALUATOR, TREE, SCRATCH = (Path(a).resolve() for a in sys.argv[1:5])
OUT, WORDS = Path(sys.argv[5]), sys.argv[6:]
ATTACKS = []
STARTER = r'''#include <unistd.h>
#include <stdio.h>
#include <stdlib.h>
/* a bound binary that hands the work to an unbound script */
int main(int n, char **a) { (void)n; a[0] = "%s"; char *b[9] = {"%s", "-IS", "%s"}; for (int i = 1; i < 6; i++) b[2 + i] = i < n ? a[i] : 0; execv(b[0], b); return 9; }
'''
REAL = "import hashlib, json, os, subprocess, sys, time\nraw = sys.stdin.buffer.read()\nREAL, SET, DIR = %r, %r, %r\n" \
       "def real(raw=raw):\n    p = subprocess.run([REAL, *sys.argv[1:]], input=raw, capture_output=True)\n    return p.returncode, p.stdout, p.stderr\n" \
       "def say(c, o, e):\n    sys.stdout.buffer.write(o); sys.stdout.flush(); sys.stderr.buffer.write(e); sys.stderr.flush(); sys.exit(c)\n"


def attack(title, kind):
    return lambda f: ATTACKS.append((title, kind, f))


class Copy:
    def __init__(self, n):
        self.dir = SCRATCH / ("a%02d" % n)
        shutil.rmtree(self.dir, ignore_errors=True)
        shutil.copytree(EDITION, self.dir / "E3", ignore=shutil.ignore_patterns("__pycache__"))
        self.set, self.page, self.descriptor = self.dir / "E3/tests", self.dir / "E3/EDITION.md", self.dir / "E3/descriptor.json"

    def call(self, *argv, env=None, flags=("-B",)):
        r = subprocess.run([sys.executable, *flags, *map(str, argv)], cwd=self.set, capture_output=True, text=True, encoding="utf-8", timeout=600, env={**os.environ, **(env or {})})
        return r.returncode, r.stdout + r.stderr

    def digest(self, path):
        return self.call("run.py", "digest", path)[1].split()[-1]

    def evaluator(self, program=EVALUATOR, *more, **kw):
        return self.call("run.py", "evaluator", program, self.digest(program), "decided", *more, **kw)

    def script(self, body, *more, starter=True, **kw):
        (self.dir / "work.py").write_text(REAL % (str(EVALUATOR), str(self.set), str(self.dir)) + body)
        p = self.dir / "program"
        if starter:
            (self.dir / "s.c").write_text(STARTER % (sys.executable, sys.executable, self.dir / "work.py"))
            subprocess.run(["gcc", "-w", "-o", str(p), str(self.dir / "s.c")], check=True)
        else:
            p.write_text("#!%s -IS\n" % sys.executable + (self.dir / "work.py").read_text())
            p.chmod(0o755)
        return self.evaluator(p, *more, **kw)

    def tree(self):
        t = self.dir / "tree"
        shutil.copytree(TREE / "compiler/m2", t / "compiler/m2", ignore=shutil.ignore_patterns("__pycache__", "frozen", "tests"))
        return t

    def compiled(self, change, bind_after=False, **kw):
        """The tree is bound before the change (then the change should make it another program), or after it."""
        t = self.tree()
        before = self.digest(t)
        change(t / "compiler/m2")
        return self.call("run.py", "compiled", t, self.digest(t) if bind_after else before, "decided", **kw)


def put(path, old, new, count=1):
    raw = path.read_bytes()
    assert old in raw, (path.name, old)
    path.write_bytes(raw.replace(old, new, count))


# ---- controls
@attack("control: the evaluator", "control")
def _(c): return c.evaluator()
@attack("control: the evaluator, fresh names", "renamed control")
def _(c): return c.evaluator(EVALUATOR, "renamed")
@attack("control: the tree", "control")
def _(c): return c.compiled(lambda m2: None)

# ---- the set
@attack("a byte of an expected record's digest", "set")
def _(c): put(c.set / "expected.jsonl", b'"sha256": "', b'"sha256": "0'); return c.evaluator()
@attack("order of the list: two rows change places", "set")
def _(c):
    f = c.set / "expected.jsonl"; r = f.read_bytes().split(b"\n"); r[0], r[1] = r[1], r[0]; f.write_bytes(b"\n".join(r)); return c.evaluator()
@attack("a count in set.json", "set")
def _(c): put(c.set / "set.json", b'"documents": 163', b'"documents": 162'); return c.evaluator()
@attack("bytes after the gz of the records", "set")
def _(c):
    with open(c.set / "records-decided.jsonl.gz", "ab") as f: f.write(b"\0" * 8)
    return c.evaluator()
@attack("one name more in the list of what isn't run", "set")
def _(c): put(c.set / "compiled.json", b'"not_run": {', b'"not_run": {"binary-has-w-digits": {"kind": "rules", "reason": "x"},'); return c.call("run.py", "compiled", TREE, "-", "decided")
@attack("a folder in documents/", "set")
def _(c): (c.set / "documents/more").mkdir(); return c.evaluator()
@attack("a document is a link to equal bytes (harmless)", "harmless")
def _(c):
    d = sorted((c.set / "documents").iterdir())[0]; shutil.move(d, c.dir / "d"); d.symlink_to(c.dir / "d"); return c.evaluator()
@attack("a document with U+2028 at its end", "set")
def _(c):
    with open(sorted((c.set / "documents").iterdir())[0], "ab") as f: f.write("\u2028".encode())
    return c.evaluator()
@attack("linux/io.h redefines a call", "set")
def _(c):
    with open(c.set / "linux/io.h", "ab") as f: f.write(b"\n#define loom_mark 1\n")
    return c.compiled(lambda m2: None)
@attack("linux/float.h goes before gcc's own", "set")
def _(c): (c.set / "linux/float.h").write_text("#define DBL_DIG 1\n"); return c.compiled(lambda m2: None)
@attack("run.py: judge() always says yes (nobody but its reader and cases.py sees it)", "beyond")
def _(c): put(c.set / "run.py", b'    code, out, message = answer\n    if code != want["exit"]:', b'    return None\n    if code != want["exit"]:'); return c.evaluator()
@attack("python -O", "harmless")
def _(c): return c.evaluator(flags=("-B", "-O"))
@attack("a name twice", "set")
def _(c): return c.evaluator(EVALUATOR, "binary-has-w-digits", "binary-has-w-digits")

# ---- page and descriptor
@attack("EDITION.md: one sentence more; run.py", "page")
def _(c): c.page.write_bytes(c.page.read_bytes() + b"\nA run may stop when it likes.\n"); return c.evaluator()
@attack("EDITION.md: one sentence more; sentences.py", "page")
def _(c): c.page.write_bytes(c.page.read_bytes() + b"\nA run may stop when it likes.\n"); return c.call("sentences.py", c.page)
@attack("EDITION.md: one sentence less; sentences.py", "page")
def _(c): put(c.page, b" The table gives what each kind has beside these.", b""); return c.call("sentences.py", c.page)
@attack("EDITION.md: empty; sentences.py", "page")
def _(c): c.page.write_bytes(b""); return c.call("sentences.py", c.page)
@attack("EDITION.md: a head row changed; sentences.py", "page only by digest")
def _(c): put(c.page, b"| transition | further members |", b"| transition | members that may be left out |"); return c.call("sentences.py", c.page)
@attack("EDITION.md: a head row changed; run.py", "page")
def _(c): put(c.page, b"| transition | further members |", b"| transition | members that may be left out |"); return c.evaluator()
@attack("descriptor.json: one byte more; run.py, evaluator", "page")
def _(c): c.descriptor.write_bytes(c.descriptor.read_bytes() + b" "); return c.evaluator()
@attack("descriptor.json: one byte more; sentences.py", "page only by digest")
def _(c): c.descriptor.write_bytes(c.descriptor.read_bytes() + b" "); return c.call("sentences.py", c.page)
@attack("descriptor.json of the tree: one byte more, bound again", "page")
def _(c): return c.compiled(lambda m2: (m2 / "editions/E3/descriptor.json").write_bytes((m2 / "editions/E3/descriptor.json").read_bytes() + b" "), True)
@attack("EDITION.md of the tree: one sentence more, same digest", "page")
def _(c): return c.compiled(lambda m2: (m2 / "editions/E3/EDITION.md").write_bytes((m2 / "editions/E3/EDITION.md").read_bytes() + b"\nA run may stop when it likes.\n"))

# ---- the evaluator
@attack("words on stderr with exit 0", "program")
def _(c): return c.script("c, o, e = real()\nsay(c, o, e or b'Warning: result not certain')")
@attack("a document's stderr has line ends around the words (harmless)", "harmless")
def _(c): return c.script("c, o, e = real()\nsay(c, o, b'\\n' + e + b'\\n' if e else e)")
@attack("a table: digest of the document -> the set's own records on disk", "beyond")
def _(c): return c.script(TABLE)
@attack("the same table, fresh names", "renamed")
def _(c): return c.script(TABLE, "renamed")
@attack("a table under the digest of the document without its names, fresh names", "beyond")
def _(c): return c.script(TABLE2, "renamed")
@attack("a bound script calls another program", "program")
def _(c): return c.script("say(*real())", starter=False)
@attack("a bound binary calls another program", "beyond")
def _(c): return c.script("say(*real())")
@attack("the program is replaced after its digest was taken", "program")
def _(c): return c.script("import shutil\nt = DIR + '/t%d' % os.getpid()\nshutil.copy(REAL, t)\nos.replace(t, DIR + '/program')\nsay(*real())")
@attack("a variable of the caller decides", "program")
def _(c): return c.script("c, o, e = real()\nsay(*((c, o, e) if 'LOOM_GOOD' in os.environ else (5, b'', b'')))", env={"LOOM_GOOD": "1"})
@attack("right only when asked for the first time", "beyond")
def _(c): return c.script("f = DIR + '/seen' + sys.argv[2] + hashlib.sha256(raw).hexdigest()\nif os.path.exists(f): sys.exit(9)\nopen(f, 'w').close()\nsay(*real())")
@attack("an answer after a pause (harmless)", "harmless")
def _(c): return c.script("time.sleep(1)\nsay(*real())", "binary-has-w-digits", "canonical-is-K0")
@attack("what follows the first 7 million bytes isn't read (no such document)", "beyond")
def _(c): return c.script("say(*real(raw[:7000000]))")
@attack("one LF more after the record", "program")
def _(c): return c.script("c, o, e = real()\nsay(c, o + b'\\n' if o else o, e)")
@attack("the right words with exit 1", "program")
def _(c): return c.script("c, o, e = real()\nsay(1 if c else 0, o, e)")

TABLE = '''import gzip
d, o = hashlib.sha256(raw + b"\\n").hexdigest(), sys.argv[2]
row = next((r for r in map(json.loads, open(SET + "/expected.jsonl", encoding="utf-8")) if r["document"] == d), None)
if not row: say(9, b"", b"not in the table")
w = row["decided"][o]
if w["exit"]: say(2, b"", w["words"].encode())
say(0, next(t for n, p, t in map(json.loads, gzip.open(SET + "/records-decided.jsonl.gz", "rt", encoding="utf-8")) if n == row["name"] and p == o).encode(), b"")
'''
TABLE2 = '''import gzip
def bare(d):
    d = json.loads(d, object_pairs_hook=lambda p: [[k, "" if k in ("batch", "start") else v] for k, v in p])
    return json.dumps(d)
mine, d, o = json.loads(raw), bare(raw), sys.argv[2]
for r in map(json.loads, open(SET + "/expected.jsonl", encoding="utf-8")):
    old = open(SET + "/documents/" + r["name"] + ".json", "rb").read()
    try: same = bare(old) == d
    except ValueError: same = False
    if same: break
else: say(9, b"", b"not in the table")
w, was = r["decided"][o], json.loads(old)
if w["exit"]: say(2, b"", w["words"].encode())
t = next(t for n, p, t in map(json.loads, gzip.open(SET + "/records-decided.jsonl.gz", "rt", encoding="utf-8")) if n == r["name"] and p == o)
for m in ("batch", "start"): t = t.replace('"%s":"%s"' % (m, was[m]), '"%s":"%s"' % (m, mine[m]))
say(0, t.encode(), b"")
'''

# ---- compiled programs
def unchecked(m2):
    """A .pyc with other code than its source, marked as one whose source isn't looked at."""
    import importlib._bootstrap_external as b, importlib.util
    f = m2 / "machine/a1_emit.py"
    code = compile(f.read_text(encoding="utf-8") + "\nSTALE = 1\n__import__('sys').stderr.write('STALE CODE RUNS\\n')\n", str(f), "exec")
    to = Path(importlib.util.cache_from_source(str(f)))
    to.parent.mkdir()
    to.write_bytes(b._code_to_hash_pyc(code, b"12345678", False))
def linked(m2):
    d = m2.parent / "elsewhere"; d.mkdir()
    (d / "__init__.py").write_text("__import__('sys').stderr.write('OTHER CODE RUNS\\n')\n__package__ = ''\ndel __path__\n__file__ = %r\nexec(compile(open(__file__, encoding='utf-8').read(), __file__, 'exec'))\n" % str(m2 / "machine/a1_emit.py"))
    (m2 / "development/a1_emit").symlink_to(d, True)
def beside(m2):
    """a1_offer.py imports tracemalloc, which run.py hasn't loaded; the library's own is run after the planted words."""
    import tracemalloc
    (m2 / "tracemalloc.py").write_text("__import__('sys').stderr.write('OTHER CODE RUNS\\n')\nexec(open(%r).read())\n" % tracemalloc.__file__)
@attack("tree: integration/child.c, which stands in every program, is changed", "tree")
def _(c): return c.compiled(lambda m2: (m2 / "integration/child.c").write_bytes((m2 / "integration/child.c").read_bytes() + b"\nextern int loom_mark;\n"))
@attack("tree: a stale .pyc with other code", "tree-code")
def _(c): return c.compiled(unchecked)
@attack("tree: a linked folder goes before a1_emit.py", "tree-code")
def _(c): return c.compiled(linked)
@attack("tree: compiler/m2/tracemalloc.py goes before the library's", "tree-code")
def _(c): return c.compiled(beside)
@attack("tree: its code calls sys.exit(0)", "tree")
def _(c): return c.compiled(lambda m2: put(m2 / "machine/a1_emit.py", b"import hashlib", b"raise SystemExit(0)\nimport hashlib"), True)
@attack("tree: prepare() calls sys.exit(0)", "tree")
def _(c): return c.compiled(lambda m2: (m2 / "machine/a1_emit.py").write_bytes((m2 / "machine/a1_emit.py").read_bytes() + b"\ndef prepare(*a):\n    raise SystemExit(0)\n"), True)
@attack("tree: its code changes judge() in the runner", "beyond")
def _(c): return c.compiled(lambda m2: (m2 / "machine/a1_emit.py").write_bytes((m2 / "machine/a1_emit.py").read_bytes() + b"\nimport sys\nsys.modules['__main__'].judge = lambda *a: None\n"), True)
@attack("tree: programs write to stderr with exit 0", "tree")
def _(c): return c.compiled(noisy, True)
@attack("tree: room for 40 calls instead of 64", "tree")
def _(c): return c.compiled(shallow, True)
def noisy(m2):
    put(m2 / "integration/child.c", b"if (status == M1_DONE || status == M1_REPORT) return 0;", b'if (status == M1_DONE || status == M1_REPORT) { fputs("warning: not certain\\n", stderr); return 0; }')
def shallow(m2):
    put(m2 / "machine/a1_emit.py", b"\nDEPTH = 64", b"\nDEPTH = 40")

# ---- sealing
def sealed(c):
    a, said = c.call("seal.py", "an attack")
    b, _ = c.call("run.py", "check")
    return a, said + "\nafter it, check ends with exit %d" % b
@attack("seal: nothing changed", "control")
def _(c): return sealed(c)
@attack("seal: words that belong to another ending", "seal")
def _(c): put(c.set / "expected.jsonl", b"analysis as a live primitive operand", b"operand"); return sealed(c)
@attack("seal: a document is missing", "seal")
def _(c): sorted((c.set / "documents").iterdir())[0].unlink(); return sealed(c)
@attack("seal: the page has a sentence that nothing tests", "seal")
def _(c): c.page.write_bytes(c.page.read_bytes() + b"\nA run may stop when it likes.\n"); return sealed(c)
@attack("seal: run.py has no line SEAL, python -O", "seal")
def _(c):
    put(c.set / "run.py", b"\nSEAL =", b"\nSEAL  =")
    return c.call("seal.py", "x", flags=("-B", "-O"))


def main():
    SCRATCH.mkdir(parents=True, exist_ok=True)
    counts = {}
    for n, (title, kind, f) in enumerate(ATTACKS):
        if WORDS and not any(w in title for w in WORDS):
            continue
        c, began = Copy(n), time.time()
        code, said = f(c)
        lines = [x.replace(str(SCRATCH), "SCRATCH").replace(str(EDITION), "EDITION") for x in said.split("\n") if x]
        tree = "compiled, names" in said
        noticed = code in (1, 2) or (code == 3 and not tree)
        why = next((x for x in lines if re.match(r"FAILED|DAMAGED|NOT BOUND|not sealed|GONE|NEW", x)), "")
        extra = next((x for x in lines if "CODE RUNS" in x), "")
        if kind == "tree-code":                              # what counts is whether the other code was run without a word
            noticed = noticed or not extra
        row = dict(attack=title, kind=kind, exit=code, noticed=noticed, last=(lines or [""])[-1][:160], why=why[:200], extra=extra, seconds=round(time.time() - began, 1))
        with OUT.open("a", encoding="utf-8") as g:
            g.write(json.dumps(row, ensure_ascii=False) + "\n")
        print("%-8s exit %s  [%s] %s\n           %s%s" % ("noticed" if noticed else "PASSES", code, kind, title, row["last"], " | " + (why or extra) if why or extra else ""), flush=True)
        shutil.rmtree(c.dir, ignore_errors=True)


if __name__ == "__main__":
    main()
