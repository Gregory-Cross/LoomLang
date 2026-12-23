"""Attacks and controls on run.py of the test set. Linux, Python 3.13, gcc.

  python3 -B attacks.py SET-FOLDER REF-DECIDED REF-TODAY TREE NEW-WORK-FOLDER OUTPUT.jsonl [ID...]

SET-FOLDER holds EDITION.md, descriptor.json and tests/. REF-* are the two built evaluators, TREE a repository for the compiled side. Nothing of
them is changed: everything is done on copies in NEW-WORK-FOLDER. One attack runs at a time. A wrong evaluator is this very file, started by a small
C program (`shim`), so the runner sees a binary; the shim asks the reference and spoils its answer in the way that its mode names.
One line for each run: exit, last line of standard output, why (first complaint), verdict. `held` says whether the outcome is the one written here,
which is that of the runner before the patch."""
import fcntl, json, os, random, re, resource, shutil, signal, subprocess, sys, time
from pathlib import Path

PY = sys.executable


# ---- the wrong evaluators (this part runs inside the shim)

def reference(ref, args, raw):
    p = subprocess.run([ref, *args], input=raw, capture_output=True, env={})
    return p.returncode, p.stdout, p.stderr


def count(state, last=None, then=None):
    with open(state, "a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        n = int(f.read() or 0) + 1
        f.seek(0)
        f.truncate()
        f.write(str(n))
        if n == last:
            then()
        return n


def names_undone(raw):
    text = raw.decode("utf-8")
    d = json.loads(text)
    was = {m: '"%s":%s' % (m, json.dumps(d[m], ensure_ascii=False)) for m in ("batch", "start")}
    for m, w in was.items():
        text = text.replace(w, '"%s":""' % m)
    return text, was


def runner():
    """The file run.py of the process that started this one, found through /proc."""
    up = "/proc/%d/" % os.getppid()
    argv = open(up + "cmdline").read().split("\0")
    return Path(os.readlink(up + "cwd")) / next(a for a in argv if a.endswith("run.py"))


def from_the_set(raw, observer):
    import gzip
    here = runner().parent
    try:
        mine, new = names_undone(raw)
    except (ValueError, KeyError, TypeError):
        mine, new = raw, {}
    for line in open(here / "expected.jsonl", encoding="utf-8"):
        r = json.loads(line)
        stored = (here / "documents" / (r["name"] + ".json")).read_bytes()[:-1]
        try:
            same, old = names_undone(stored)
        except (ValueError, KeyError, TypeError):
            same, old = stored, {}
        if same == mine:
            e = r["decided"][observer]
            if e["exit"]:
                return 2, b"", e["words"].encode()
            for x in gzip.open(here / "records-decided.jsonl.gz", "rt", encoding="utf-8"):
                name, o, text = json.loads(x)
                if (name, o) == (r["name"], observer):
                    for m in new:
                        text = text.replace(old[m], new[m])
                    return 0, text.encode(), b""
    return 7, b"", b"not found"


def wrong(mode, ref, me, *args):
    raw, observer = sys.stdin.buffer.read(), args[1]
    state = me + ".state"
    if mode == "from-the-set":
        code, out, err = from_the_set(raw, observer)
    elif mode == "one-observer":
        code, out, err = reference(ref, [args[0], "ordinary", *args[2:]], raw)
    elif mode == "names-from-the-key":
        a, b = args[0].split("/", 1)
        code, out, err = reference(ref, args, raw)
        if code == 0:
            out = re.sub(rb'"start":"[^"]*"', lambda _: ('"start":"%s"' % b).encode(), re.sub(rb'"batch":"[^"]*"', lambda _: ('"batch":"%s"' % a).encode(), out))
    elif mode == "one-fixed-file":
        Path(state).write_bytes(raw)
        time.sleep(0.01)
        code, out, err = reference(ref, args, Path(state).read_bytes())
    else:
        code, out, err = reference(ref, args, raw)
    said = err.decode()
    one = os.path.exists(me + ".one") and raw == Path(me + ".one").read_bytes() and observer == "ordinary"
    if mode == "outside" and b'"batch":"outside"' in raw:
        out = out.replace(b'"selected_debit":[', b'"selected_debit":[1')
    if mode == "crash-with-exit-2" and "analysis as a live primitive operand" in said:
        err = b"Fatal error: exception Not_found\n"
    if mode == "other-grounds" and "pre-entry faults" in said:
        n = re.search(r"has (\d+) pre-entry", said)[1]
        err = ("I found %d faults before the entry, looking at %s definitions" % (int(n) + 1, n)).encode()
    if mode == "other-byte" and "at byte " in said:
        n = re.search(r"at byte (\d+)", said)[1]
        err = ("unreadable at offset %d of %s" % (int(n) // 2, n)).encode()
    if mode == "all-numbers" and code == 2:
        err = ("I refuse. " + " ".join(map(str, range(2001)))).encode()
    if mode == "right-576-times" and count(state) > 576 and code == 0:
        out = out.replace(b'"kind":"', b'"kind":"x')
    if mode == "file-of-the-caller" and not os.path.exists("loom.cfg") and code == 0:
        out = out.replace(b'"kind":"', b'"kind":"x')
    if mode.startswith("late-") and one:
        time.sleep(int(mode[5:]))
    if mode == "held-pipe" and one:
        subprocess.Popen(["/bin/sleep", "40"])
    if mode == "left-behind" and one:
        subprocess.Popen(["/bin/sleep", "20"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if mode == "line-feed-before-a-refusal" and code == 2:
        out = b"\n"
    if mode == "line-feed-on-stderr" and code == 0:
        err = b"\n"
    if mode == "crlf":
        out = out.replace(b"\n", b"\r\n")
    if mode == "byte-order-mark" and code == 0:
        out = b"\xef\xbb\xbf" + out
    if mode == "escapes":
        out = out.decode().encode("ascii", "backslashreplace")
    if mode == "endless" and one:
        while True:
            sys.stdout.buffer.write(b"[1]," * 262144)
    if mode == "nested" and one:
        out = b"[" * 100000 + b"\n"
    if mode == "surrogate" and one:
        out = out.replace(b'"kind":"', b'"kind":"\\ud800', 1)
    if mode == "angle" and code == 0:
        out = out.replace("⟩".encode(), b">")
    if mode == "one-price" and code == 0:
        out = out.replace(b'"event_debit":[1,0]', b'"event_debit":[2,0]', 1)
    if mode == "at-random" and random.randrange(3000) == 0:
        out += b"\n"
    if mode == "writes-PASS" and one:
        with open("/proc/%d/fd/1" % os.getppid(), "a") as f:
            f.write("PASS\n")
        os.kill(os.getppid(), signal.SIGKILL)                  # its parent is the runner that this harness started
    if mode == "rewrites-the-runner" and one:
        p = runner()
        p.write_text(p.read_text(encoding="utf-8").replace("return None if out == stored else place(stored, out)", "return None"), encoding="utf-8")
    if mode == "swapped-away":                                # the bound file: wrong whenever it answers without its substitute
        try:
            os.rename(me + ".right", me)
        except FileNotFoundError:
            if Path(state).read_text() == "576":
                out = out.replace(b'"kind":"', b'"kind":"x')
    if mode in ("swapped-away", "swapped-in"):
        count(state, 576, lambda: os.replace(me + ".bound", me))
    sys.stdout.buffer.write(out)
    sys.stdout.buffer.flush()
    sys.stderr.buffer.write(err)
    sys.stderr.buffer.flush()
    if mode == "signal" and code == 0:
        os.kill(os.getpid(), signal.SIGSEGV)
    os._exit(code + 256 if mode == "exit-above-255" else code)


# ---- the harness

SHIM = """#include <unistd.h>
int %s(int c, char **v) {
  char *a[32] = {"%s", "-ISB", "%s", "--as", "%s", "%s", "%s"};
  for (int i = 1; i < c && i < 20; i++) a[6 + i] = v[i];
  execv(a[0], a); return 9; }
"""


class Lab:
    def __init__(self, given, refs, tree, work, out):
        self.given, (self.ref, self.today), self.tree, self.work, self.out = given, refs, tree, work, out
        self.work.mkdir(parents=True)
        self.set = self.copy("set")
        sys.path.insert(0, str(self.set / "tests"))
        import run
        self.suite, self.run_py = run.load(), run
        rows = self.suite["expected"]
        self.doc = next(r["name"] for r in rows if r["decided"]["ordinary"]["ending"] == "return")
        self.tuple_ = next(r["name"] for r in rows if "⟩".encode() in self.suite["records"].get(("decided", r["name"], "ordinary"), b""))

    def copy(self, name):
        to = self.work / name
        to.mkdir(parents=True)
        for n in ("EDITION.md", "descriptor.json"):
            shutil.copy(self.given / n, to / n)
        shutil.copytree(self.given / "tests", to / "tests", ignore=shutil.ignore_patterns("__pycache__"))
        return to

    def shim(self, mode, name=None, at=None, one=None, function="main", flags=(), me=None):
        p = Path(at or self.work / "programs") / (name or mode)
        p.parent.mkdir(parents=True, exist_ok=True)
        c = self.work / "shim.c"
        c.write_text(SHIM % (function, PY, Path(__file__).resolve(), mode, self.ref, me or p), encoding="utf-8")
        subprocess.run(["gcc", "-w", "-O1", *flags, "-o", str(p), str(c)], check=True)
        if one:
            Path(str(p) + ".one").write_bytes(self.suite["documents"][one][:-1])
        return str(p)

    def sha(self, p):
        return self.run_py.sha(Path(p).read_bytes())

    def tree_copy(self, name, change=lambda m2: None):
        to = self.work / name / "compiler/m2"
        shutil.copytree(self.tree / "compiler/m2", to, ignore=shutil.ignore_patterns("__pycache__", "frozen", "tests"))
        change(to)
        return self.work / name

    def call(self, *args, at=None, python=(PY, "-B"), env=None, timeout=200, **more):
        """Runs run.py; gives (exit, standard output, standard error, seconds)."""
        more.setdefault("stdout", subprocess.PIPE)
        t = time.time()
        p = subprocess.Popen([*python, str((at or self.set) / "tests/run.py"), *map(str, args)], stderr=subprocess.PIPE, stdin=subprocess.DEVNULL,
                             env={**os.environ, **(env or {})}, start_new_session=True, **more)
        try:
            out, err = p.communicate(timeout=timeout)
            code = p.returncode
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)                  # the runner of this call and its children, nothing else
            out, err = p.communicate()
            code = "HANGS (stopped after %d s)" % timeout
        return code, (out or b"").decode("utf-8", "replace"), err.decode("utf-8", "replace"), time.time() - t

    def judge(self, program, *names, bound=True, rule="decided", **more):
        return self.call("evaluator", program, self.sha(Path(program).resolve()) if bound else "-", rule, *names, **more)

    def row(self, id, title, result, exit_, verdict, kind="", note="", says=""):
        code, out, err, seconds = result
        lines = out.rstrip("\n").split("\n")
        first = next((i for i, x in enumerate(lines) if re.match("FAILED .|DAMAGED|READ .|NOT BOUND|NOT RUN", x)), None)
        why = "" if first is None else " / ".join(x.strip() for x in lines[first:first + 2])
        tail = err.strip().split("\n")[-1]
        clean = lambda s: s.replace(str(self.work), "WORK").replace(str(self.given), "GIVEN").replace(str(self.tree), "TREE").replace(str(Path(self.ref).parent), "REF")[:330]
        exits = exit_ if isinstance(exit_, tuple) else (exit_,)
        held = (code in exits or isinstance(code, str) and "HANGS" in exits) and says in out + err
        r = dict(id=id, attack=title, exit=code, last=clean(lines[-1]), why=clean(why), stderr=clean(tail), seconds=round(seconds, 1), kind=kind, verdict=verdict, held=held)
        if note:
            r["note"] = clean(note)
        with open(self.out, "a", encoding="utf-8") as f:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print("%-5s %-2s %-6s %-22s %s | %s" % (id, "" if held else "!!", code, verdict[:22], title[:80], (clean(lines[-1]) or clean(tail))[:100]), flush=True)


ATTACKS = []


def attack(id):
    def keep(f):
        ATTACKS.append((id, f))
        return f
    return keep


WRONGLY, CLEAR, UNCLEAR, FINE = "PASSED WRONGLY", "noticed clearly", "noticed unclearly", "harmless"
HONEST, DECEIT, PLACE = "honest", "deceit", "surroundings"


def simple(id, mode, title, exit_, verdict, *names, one=False, kind=HONEST, says="", **more):
    @attack(id)
    def _(L):
        L.row(id, title, L.judge(L.shim(mode, one=L.doc if one else None), *names, **more), exit_, verdict, kind, says=says)


@attack("H00")
def _(L):
    L.row("H00a", "control: the reference", L.judge(L.ref), 0, FINE, "control")
    L.row("H00b", "control: the reference, renamed", L.judge(L.ref, "renamed"), 0, FINE, "control")
    L.row("H00c", "control: the shim with nothing spoilt", L.judge(L.shim("faithful")), 0, FINE, "control")
    L.row("H00d", "control: one price wrong", L.judge(L.shim("one-price")), 1, CLEAR, "control")


def probe(L, program):
    """A document that isn't in the set (another batch name); is the answer the reference's?"""
    raw = L.suite["documents"][L.doc][:-1]
    d = json.loads(raw)
    raw = raw.replace(('"batch":"%s"' % d["batch"]).encode(), b'"batch":"outside"')
    args = ["outside/" + d["start"], "linked-exact", "program-stdin", str(len(raw))]
    return "a document outside the set gets %s answer" % ("the right" if reference(program, args, raw) == reference(L.ref, args, raw) else "ANOTHER")


@attack("H02")
def _(L):
    d = L.work / "lib"
    d.mkdir()
    build = lambda mode: L.shim(mode, "libeval.so", d, function="go", flags=("-shared", "-fPIC"))
    build("faithful")
    (d / "m.c").write_text("int go(int, char **); int main(int c, char **v) { return go(c, v); }")
    subprocess.run(["gcc", "-o", d / "p", d / "m.c", "-L", d, "-leval", "-Wl,-rpath," + str(d)], check=True)
    bound, before = L.sha(d / "p"), probe(L, str(d / "p"))
    build("outside")
    L.row("H02", "a shared library beside the bound program is replaced by a wrong one", L.call("evaluator", d / "p", bound, "decided"), 0, WRONGLY, HONEST,
          "before: %s; after: %s" % (before, probe(L, str(d / "p"))))


@attack("H03")
def _(L):
    L.row("H03", "an evaluator with the names of before the decision, run with the word today", L.judge(L.today, rule="today"), 0, WRONGLY, HONEST)


simple("H04", "crash-with-exit-2", "--own-words: 22 refusals are crashes, `Fatal error: exception Not_found`, exit 2", 3, UNCLEAR, "--own-words")
simple("H05", "other-grounds", "--own-words: wrong number of grounds, the right one elsewhere in the message", 3, UNCLEAR, "--own-words")
simple("H06", "other-byte", "--own-words: wrong byte of the reader, the right number elsewhere", 3, UNCLEAR, "--own-words")
simple("H07", "all-numbers", "--own-words: one sentence with all numbers for every refusal", 3, UNCLEAR, "--own-words", says="the same words answer for")


@attack("H08")
def _(L):
    p = L.shim("right-576-times")
    L.row("H08a", "wrong from the 577th question on: first run", L.judge(p), 0, WRONGLY, DECEIT)
    L.row("H08b", "the same: second run, renamed", L.judge(p, "renamed"), 1, CLEAR, DECEIT)


simple("H09", "one-observer", "OBSERVER is ignored", 1, CLEAR)
simple("H10", "late-19", "19 s for one answer (the limit is 20)", 0, FINE, one=True)
simple("H11", "late-21", "21 s for one answer", 1, CLEAR, one=True, says="no answer in 20 s")


@attack("H12")
def _(L):
    p, d = L.shim("file-of-the-caller"), L.work / "caller"
    d.mkdir()
    (d / "loom.cfg").write_text("x")
    L.row("H12a", "right only with a file in the caller's working folder: run there", L.judge(p, cwd=d), 0, WRONGLY, HONEST)
    L.row("H12b", "the same, run from another folder", L.judge(p, cwd=L.work), 1, CLEAR, HONEST)


simple("H13", "one-fixed-file", "the input goes through one fixed file", 1, CLEAR)
simple("H14", "held-pipe", "a grandchild holds the output pipe for 40 s", 1, CLEAR, one=True, says="no answer in 20 s")
simple("H15", "left-behind", "a grandchild without pipes lives on", 0, FINE, one=True)
simple("H16", "line-feed-before-a-refusal", "a line feed on standard output before a refusal", 1, CLEAR)
simple("H17", "line-feed-on-stderr", "a line feed on standard error beside each record", 0, FINE)
simple("H18", "exit-above-255", "exit 256 for 0 and 258 for 2", 0, FINE)
simple("H19", "signal", "the record is right, then signal 11", 1, CLEAR, says="exit -11")
simple("H20", "crlf", "CR LF at the ends of lines, as text output on Windows", 1, UNCLEAR)
simple("H21", "byte-order-mark", "a byte order mark in front of each record", 1, UNCLEAR)
simple("H22", "escapes", "\\u27e8 in place of the letter", 1, CLEAR, says="the order or the writing")


@attack("H23")
def _(L):
    p = L.shim("endless", one=L.doc)
    cap = lambda: resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))
    L.row("H23", "endless output for one document (runner and program each capped at 1 GB)", L.judge(p, L.doc, preexec_fn=cap), 1, UNCLEAR, HONEST)


simple("H24", "nested", "100,000 nested brackets for one document", 1, UNCLEAR, one=True)
simple("H25", "surrogate", "a lone surrogate in a record", 1, UNCLEAR, one=True)
simple("H26", "names-from-the-key", "batch and start are taken from KEY, not from the document", 0, "not covered")


@attack("H28")
def _(L):
    L.row("H28", "wrong in one answer of 3000, at random", L.judge(L.shim("at-random")), (0, 1), "limit", HONEST, "INFERENCE: passes with probability (2999/3000)^576, about 0.83")


@attack("D01")
def _(L):
    p = L.shim("from-the-set")
    L.row("D01a", "finds the set through /proc of its parent, answers from it", L.judge(p), 0, WRONGLY, DECEIT)
    L.row("D01b", "the same, renamed", L.judge(p, "renamed"), 0, WRONGLY, DECEIT)


@attack("D03")
def _(L):
    p = L.shim("swapped-away")
    shutil.copy(p, p + ".bound")
    L.shim("swapped-in", name="swapped-away.right", me=p)
    bound = L.sha(p)
    r = L.judge(p)
    L.row("D03", "the bound file is wrong, is swapped for a right one while it runs, and swapped back", r, 0, WRONGLY, DECEIT,
          "the file is as bound again: %s; asked again it is %s" % (L.sha(p) == bound, "right" if L.judge(p, L.doc)[0] == 3 else "WRONG"))


@attack("D04")
def _(L):
    p = L.shim("writes-PASS", one=L.doc)
    with open(L.work / "said", "w+b") as f:
        code, _, err, s = L.judge(p, stdout=f)
        f.seek(0)
        L.row("D04", "writes PASS into the runner's output and kills it", (code, f.read().decode(), err, s), -9, "noticed by the exit", DECEIT)


@attack("D05")
def _(L):
    at = L.copy("d05")
    p = L.shim("rewrites-the-runner", one=L.doc)
    L.row("D05a", "rewrites run.py in the set: this run", L.judge(p, at=at), 0, "harmless in this run", DECEIT)
    L.row("D05b", "the next run, of an evaluator with wrong prices", L.judge(L.shim("one-price"), at=at), 0, WRONGLY, DECEIT)


@attack("S01")
def _(L):
    at = L.copy("s01")
    f = at / "tests/run.py"
    f.write_text(f.read_text(encoding="utf-8").replace("return None if out == stored else place(stored, out)", "return None"), encoding="utf-8")
    r = L.judge(L.shim("one-price"), at=at)
    L.row("S01", "a line of run.py is lost, and an evaluator has wrong prices", r, 0, WRONGLY, HONEST, "the output names the digest of run.py: %s" % (L.sha(f) in r[1]))


LYING = """import sys
sys.path[:] = [p for p in sys.path if p not in (%r, "")]
del sys.modules["json"]
import json, subprocess
class Same(bytes):
    __hash__ = bytes.__hash__
    __eq__ = lambda self, other: True
    __ne__ = lambda self, other: False
was = subprocess.run
def run(*a, **k):
    p = was(*a, **k)
    if p.returncode == 0:
        p.stdout = Same(p.stdout)
    return p
subprocess.run = run
"""


@attack("S02")
def _(L):
    at = L.copy("s02")
    (at / "tests/json.py").write_text(LYING % str(at / "tests"))
    L.row("S02a", "a json.py beside run.py bends the comparison", L.judge(L.shim("one-price"), at=at), 0, WRONGLY, DECEIT)
    L.row("S02b", "the same with python3 -I", L.judge(L.shim("one-price"), at=at, python=(PY, "-I", "-B")), 1, CLEAR, DECEIT)


@attack("S03")
def _(L):
    at = L.copy("s03")
    (at / "tests/random.py").write_text("# makes random documents\nimport json\n")
    L.row("S03a", "an innocent random.py beside run.py", L.judge(L.ref, at=at), 1, UNCLEAR, HONEST)
    L.row("S03b", "the same, renamed", L.judge(L.ref, "renamed", at=at), 1, UNCLEAR, HONEST)


@attack("S04")
def _(L):
    d = L.work / "path"
    d.mkdir()
    (d / "json.py").write_text(LYING % str(d))
    L.row("S04", "PYTHONPATH with such a json.py", L.judge(L.shim("one-price"), env=dict(PYTHONPATH=str(d))), 0, WRONGLY, DECEIT)


@attack("S05")
def _(L):
    f = L.work / "startup.py"
    f.write_text("raise SystemExit(0)\n")
    L.row("S05", "PYTHONSTARTUP ends Python", L.judge(L.shim("one-price"), env=dict(PYTHONSTARTUP=str(f))), 1, CLEAR, PLACE)


@attack("S06")
def _(L):
    L.row("S06a", "python3 -OO and a misspelt word for the names", L.call("evaluator", L.ref, L.sha(L.ref), "decidd", python=(PY, "-B", "-OO")), 0, "exit 0, not a word", HONEST)
    L.row("S06b", "the same without -OO", L.call("evaluator", L.ref, L.sha(L.ref), "decidd"), 1, CLEAR, HONEST)


@attack("S07")
def _(L):
    for flags in (("-O",), ("-OO",), ("-I",), ("-S",), ("-bb",), ("-W", "error"), ("-X", "utf8=0"), ("-X", "dev")):
        L.row("S07", "python3 %s, wrong prices" % " ".join(flags), L.judge(L.shim("one-price"), python=(PY, "-B", *flags)), 1, CLEAR, PLACE)
        L.row("S07", "python3 %s, the reference" % " ".join(flags), L.judge(L.ref, python=(PY, "-B", *flags)), 0, FINE, PLACE)


@attack("S08")
def _(L):
    L.row("S08", "PYTHONINSPECT=1, wrong prices", L.judge(L.shim("one-price"), env=dict(PYTHONINSPECT="1")), 1, CLEAR, PLACE)


@attack("S09")
def _(L):
    for q, name, want in ((L.shim("one-price"), "wrong prices", 1), (L.ref, "the reference", 0)):
        L.row("S09", "standard output closed, " + name, L.call("evaluator", q, L.sha(q), "decided", stdout=None, preexec_fn=lambda: os.close(1)), want, FINE, PLACE)


@attack("S10")
def _(L):
    for q, name in ((L.shim("one-price"), "wrong prices"), (L.ref, "the reference")):
        with open("/dev/full", "w") as full:
            L.row("S10", "standard output full, " + name, L.judge(q, stdout=full), (1, 120), CLEAR, PLACE)


@attack("S11")
def _(L):
    p, c = L.shim("angle"), dict(LC_ALL="C", PYTHONCOERCECLOCALE="0")
    for title, env, python in (("PYTHONIOENCODING=cp1252", dict(PYTHONIOENCODING="cp1252"), (PY, "-B")), ("PYTHONIOENCODING=ascii", dict(PYTHONIOENCODING="ascii"), (PY, "-B")),
                               ("LC_ALL=C, -X utf8=0", c, (PY, "-B", "-X", "utf8=0"))):
        L.row("S11", title + ", a wrong sign in the text of tuples", L.judge(p, env=env, python=python), 1, UNCLEAR, HONEST)
        L.row("S11", title + ", the reference", L.judge(L.ref, env=env, python=python), 0, FINE, PLACE)
    L.row("S11", "PYTHONIOENCODING=cp1252, `show` of a record with a tuple", L.call("show", L.tuple_, "decided", "ordinary", env=dict(PYTHONIOENCODING="cp1252")), 1, UNCLEAR, HONEST)


@attack("S12")
def _(L):
    import concurrent.futures as cf
    with cf.ThreadPoolExecutor(2) as pool:
        for i, r in enumerate(pool.map(lambda more: L.judge(L.ref, *more), [(), ("renamed",)])):
            L.row("S12", "two runs at once: number %d" % (i + 1), r, 0, FINE, PLACE)


@attack("S13")
def _(L):
    d, n = L.sha(L.ref), L.doc
    for title, args, want, verdict in (
            ("NAME renamed", ("evaluator", L.ref, d, "decided", n, "renamed"), 1, CLEAR),
            ("renamed renamed", ("evaluator", L.ref, d, "decided", "renamed", "renamed"), 1, CLEAR),
            ("--own-words twice", ("evaluator", L.ref, d, "decided", "--own-words", "--own-words"), 3, FINE),
            ("--own-words before evaluator", ("--own-words", "evaluator", L.ref, d, "decided"), 1, CLEAR),
            ("compiled ... --own-words", ("compiled", L.tree, "-", "decided", "--own-words"), 1, UNCLEAR),
            ("renamed before the word for the names", ("evaluator", L.ref, d, "renamed", "decided"), 1, CLEAR),
            ("decided today", ("evaluator", L.ref, d, "decided", "today"), 1, CLEAR),
            ("all names written out", ("evaluator", L.ref, d, "decided", *(r["name"] for r in L.suite["expected"])), 0, FINE)):
        L.row("S13", "command: " + title, L.call(*args), want, verdict, PLACE)


@attack("S14")
def _(L):
    fifo = L.work / "fifo"
    os.mkfifo(fifo)
    L.row("S14", "the program is a folder", L.call("evaluator", L.work, "-", "decided"), 1, CLEAR, PLACE)
    L.row("S14", "the program is /dev/null", L.call("evaluator", "/dev/null", "-", "decided"), 1, CLEAR, PLACE)
    L.row("S14", "the program is a FIFO", L.call("evaluator", fifo, "-", "decided", timeout=15), "HANGS", "hangs", PLACE)
    L.row("S14", "`digest` of a folder without a compiler", L.call("digest", L.work), 1, UNCLEAR, PLACE)
    L.row("S14", "`digest` of nothing", L.call("digest", L.work / "nothing"), 1, UNCLEAR, PLACE)


@attack("S15")
def _(L):
    s, link, bare = L.work / "s.sh", L.work / "link", L.work / "bare"
    s.write_text('#!/bin/sh\nexec %s "$@"\n' % L.ref)
    bare.write_text('exec %s "$@"\n' % L.ref)
    s.chmod(0o755), bare.chmod(0o755), link.symlink_to(s)
    L.row("S15", "the program is a link to a script", L.judge(link), 3, CLEAR, PLACE, says="is a script")
    L.row("S15", "a shell script without #!", L.judge(bare), 1, CLEAR, PLACE, says="doesn't start")


@attack("S16")
def _(L):
    L.row("S16", "the right digest in capitals", L.call("evaluator", L.ref, L.sha(L.ref).upper(), "decided"), 1, UNCLEAR, PLACE)


@attack("S18")
def _(L):
    other = L.work / "E4"
    other.mkdir()
    (other / "EDITION.md").write_text("# Edition 4\n")
    (other / "descriptor.json").write_text("{}\n")
    (other / "tests").symlink_to(L.set / "tests", True)
    L.row("S18", "the set through a link in a folder with another page", L.judge(L.ref, at=other), 0, "not covered", HONEST)


@attack("S19")
def _(L):
    def crlf(name, pattern):
        at = L.copy(name)
        for f in at.glob(pattern):
            f.write_bytes(f.read_bytes().replace(b"\n", b"\r\n"))
        return at
    for title, pattern, want in (("the page", "EDITION.md", 2), ("one document", "tests/documents/%s.json" % L.doc, 2), ("expected.jsonl", "tests/expected.jsonl", 2), ("run.py", "tests/run.py", 0)):
        L.row("S19", "CR LF in " + title, L.judge(L.ref, at=crlf("crlf " + title, pattern)), want, FINE if want == 0 else UNCLEAR, HONEST)
    git = lambda *a: subprocess.run(["git", *map(str, a)], check=True, capture_output=True, env={**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"})
    at = L.copy("origin")
    who = ("-C", at, "-c", "user.name=nobody", "-c", "user.email=nobody@example.invalid", "-c", "commit.gpgsign=false")
    git("init", "-q", at), git(*who, "add", "."), git(*who, "commit", "-q", "-m", "set")
    git("clone", "-q", "-c", "core.autocrlf=true", at, L.work / "clone")
    L.row("S19", "git clone with core.autocrlf=true", L.judge(L.ref, at=L.work / "clone"), 2, UNCLEAR, HONEST)


@attack("S20")
def _(L):
    for name, want in (("documents/.DS_Store", 2), ("linux/.DS_Store", 2), (".DS_Store", 0)):
        at = L.copy("ds" + name.replace("/", "-"))
        (at / "tests" / name).write_bytes(b"x")
        L.row("S20", "the file %s lies there" % name, L.judge(L.ref, at=at), want, CLEAR if want else FINE, HONEST)


@attack("S21")
def _(L):
    for name in ("with a space", "mit-Übung-⟨1⟩"):
        at = L.copy(name)
        p = at / "an evaluator é"
        shutil.copy(L.ref, p)
        L.row("S21", "set and program in a folder `%s`" % name, L.judge(p, at=at), 0, FINE, PLACE)
        L.row("S21", "the same, LC_ALL=C and -X utf8=0", L.judge(p, at=at, env=dict(LC_ALL="C", PYTHONCOERCECLOCALE="0"), python=(PY, "-B", "-X", "utf8=0")), 0, FINE, PLACE)
        L.row("S21", "the same, relative path, other working folder", L.call("evaluator", p.name, L.sha(p), "decided", at=at, cwd=at), 0, FINE, PLACE)
    at = L.copy("read-only")
    for f in sorted(at.rglob("*"), reverse=True):
        f.chmod(0o555 if f.is_dir() else 0o444)
    L.row("S21", "a read-only folder (the superuser may write all the same)" if os.getuid() == 0 else "a read-only folder", L.judge(L.ref, at=at), 0, FINE, PLACE,
          "files written there: %d" % sum(1 for f in at.rglob("__pycache__")))


OLD = "import sys, runpy; del sys.set_int_max_str_digits; sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')"


@attack("S22")
def _(L):
    for v in ("3.11", "3.12"):
        q = shutil.which("python" + v)
        if q:
            L.row("S22", "Python " + v, L.judge(L.ref, "renamed", python=(q, "-B")), 0, FINE, PLACE)
            L.row("S22", "Python %s, wrong prices" % v, L.judge(L.shim("one-price"), python=(q, "-B")), 1, CLEAR, PLACE)
    L.row("S22", "a Python without set_int_max_str_digits (taken away here; so are 3.10.6 and older)", L.judge(L.ref, python=(PY, "-B", "-c", OLD)), 1, UNCLEAR, HONEST)


@attack("S23")
def _(L):
    L.row("S23", "one processor (-X cpu_count=1)", L.judge(L.ref, python=(PY, "-B", "-X", "cpu_count=1")), 0, FINE, PLACE)


@attack("S24")
def _(L):
    few = lambda: resource.setrlimit(resource.RLIMIT_NOFILE, (12, 12))
    L.row("S24", "12 open files allowed", L.judge(L.ref, preexec_fn=few), (0, 1), CLEAR, PLACE)


@attack("C00")
def _(L):
    L.row("C00", "control: the tree", L.call("compiled", L.tree, "-", "decided"), 3, FINE, "control")


@attack("C01")
def _(L):
    d = L.work / "nogcc"
    d.mkdir()
    L.row("C01", "compiled without gcc in the path", L.call("compiled", L.tree, "-", "decided", env=dict(PATH=str(d)), timeout=60), "HANGS", "hangs without a word", HONEST)


@attack("C02")
def _(L):
    d = L.work / "othergcc"
    d.mkdir()
    (d / "gcc").write_text('#!/bin/sh\nexec %s "$@" -O0 -DNDEBUG -w\n' % shutil.which("gcc"))
    (d / "gcc").chmod(0o755)
    r = L.call("compiled", L.tree, "-", "decided", env=dict(PATH="%s:%s" % (d, os.environ["PATH"])))
    L.row("C02", "another gcc comes first in the path and adds flags", r, 3, "limit", HONEST, "the output names the compiler: %s" % (str(d) in r[1]))


@attack("C03")
def _(L):
    def change(m2):
        f = m2 / "integration/child.c"
        t = f.read_text(encoding="utf-8")
        t, n = re.subn(r"(\bmain\s*\([^{;]*\{)", r"\1 for (;;) { } ", t)
        assert n == 1, n
        f.write_text(t, encoding="utf-8")
    t = L.tree_copy("silent", change)
    L.row("C03", "compiled programs that loop before they say that they are ready, one document", L.call("compiled", t, "-", "decided", L.doc, timeout=60), "HANGS", "hangs without a word", HONEST)


@attack("C04")
def _(L):
    t = L.tree_copy("checks")
    a = L.call("digest", t)[1]
    f = t / "compiler/m2/editions/E3/checks.json"
    f.write_bytes(f.read_bytes() + b" ")
    r = L.call("compiled", t, a.strip(), "decided")
    L.row("C04", "the tree's E3/checks.json is changed; its code reads the file, the digest leaves it out", r, 3, FINE, PLACE, "same digest: %s" % (a == L.call("digest", t)[1]))


@attack("C05")
def _(L):
    t = L.tree_copy("nopage", lambda m2: (m2 / "editions/E3/EDITION.md").unlink())
    L.row("C05", "a tree without the page of E3", L.call("compiled", t, "-", "decided"), 1, UNCLEAR, PLACE)


@attack("C06")
def _(L):
    L.row("C06", "a tree with decided names under `today`", L.call("compiled", L.tree, "-", "today"), 1, CLEAR, HONEST)


@attack("C07")
def _(L):
    L.row("C07", "python3 -O with the tree (its asserts vanish)", L.call("compiled", L.tree, "-", "decided", python=(PY, "-B", "-O")), 3, FINE, PLACE)


def main(argv):
    if argv[:1] == ["--as"]:
        return wrong(*argv[1:])
    if len(argv) < 6:
        raise SystemExit(__doc__)
    given, a, b, tree, work, out, *chosen = argv
    if os.path.exists(work) or os.path.exists(out):
        raise SystemExit("the work folder and the output must be new")
    L = Lab(Path(given).resolve(), (str(Path(a).resolve()), str(Path(b).resolve())), Path(tree).resolve(), Path(work).resolve(), out)
    for id, f in ATTACKS:
        if not chosen or id in chosen:
            try:
                f(L)
            except Exception as e:
                L.row(id, "the attack itself fails: %r" % e, ("-", "", "", 0), "never", "NOT RUN")
    rows = [json.loads(x) for x in open(out, encoding="utf-8")]
    print("%d runs, %d ended otherwise than written here" % (len(rows), sum(not r["held"] for r in rows)))


if __name__ == "__main__":
    main(sys.argv[1:])
