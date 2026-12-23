"""Tests of the runner: every way in which it could pass wrongly must end as said here.

  python3 -I -B cases.py [WORD...]        all cases, or those whose title has one of the words

It needs no evaluator. A small program plays the stored answers back, once faithfully and then with one thing wrong, and copies of this folder are
damaged in one place. A copy counts as finally sealed, since a trial can't pass. The files of the page must stand one folder up, or in compiler/m2/editions/E3
of the repository around this folder. Exit 0: every case ended as it must. Exit 1: some case didn't, or none was chosen. Exit 3: what ran is right, but this
system can't run some (they are for compiled programs, which need Linux and gcc)."""
import concurrent.futures as cf, contextlib, gzip, importlib.util, io, json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

sys.dont_write_bytecode = True                                # or a changed copy of run.py could be taken from its cache
HERE = Path(__file__).resolve().parent
NO_GIT = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}      # inside a hook GIT_DIR names the caller's repository
PAGE = next((p for p in (HERE.parent, *(q / "compiler/m2/editions/E3" for q in HERE.parents)) if (p / "EDITION.md").is_file()), HERE.parent)
FILES = ("EDITION.md", "descriptor.json", "checks.json", "byte-cases.json", "SST-map.json")
PLAYER = '''#!python, started by LEAD of run.py
import json, sys, time, zlib
observer, raw = sys.argv[2], sys.stdin.buffer.read()
code, out, words = json.loads(open(%r + "/" + observer + str(zlib.crc32(raw)), "rb").read())
if code == "sleep":
    time.sleep(9)
sys.stdout.buffer.write(out.encode())
sys.stderr.buffer.write(words.encode())
sys.exit(code)
'''
CASES, BASE = [], {}
LINUX = sys.platform.startswith("linux") and bool(shutil.which("gcc"))


def case(title, exit_code, says="", linux=False):
    def keep(f):
        CASES.append((title, exit_code, says, f, linux or title.startswith(("compiled", "a tree"))))
        return f
    return keep


class Place:
    """A copy of this folder, the module run.py of the copy, and the stored answers as a table (document, observer) -> [exit, output, words]."""
    def __init__(self, folder):
        self.folder, self.set = Path(folder), Path(folder) / "set"
        for name in ("EDITION.md", "descriptor.json"):
            shutil.copy(PAGE / name, self.folder / name)
        if not BASE:                                          # once in each process: the copy that all its cases start from is made and loaded
            shutil.copytree(HERE, self.set, ignore=shutil.ignore_patterns("__pycache__"))
            self.writable()
            self.reseal(True, trial=False)
            BASE.update({n: (self.set / n).read_bytes() for n in ("set.json", "run.py")}, suite=self.module().load())
        else:
            shutil.copytree(HERE, self.set, ignore=shutil.ignore_patterns("__pycache__"))
            self.writable()
            for n in ("set.json", "run.py"):
                (self.set / n).write_bytes(BASE[n])
        self.suite = BASE["suite"]

    def writable(self):
        for q in (self.set, *self.set.rglob("*")):            # the folder here may be one that can only be read
            q.chmod(q.stat().st_mode | (0o700 if q.is_dir() else 0o600))
        (self.set / "open.json").write_bytes(b"[]\n")         # a copy counts as finally sealed

    def module(self):
        spec = importlib.util.spec_from_file_location("run_copy", self.set / "run.py")
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        m.LEAD = (sys.executable, "-IS")                      # Windows can't start a Python file by itself
        return m

    def answers(self):
        return {(r["name"], o): [e["exit"], self.suite["records"].get((r["name"], o), b"").decode(), e.get("words_on_main", e.get("words", ""))] for r in self.suite["expected"] for o, e in r["answers"].items()}

    def older(self):
        """The answers of a program from before the rule for names: a second formed value gets the name of the first."""
        return {k: [a, b.replace('["formed",2]', '["formed",1]'), c] for k, (a, b, c) in self.answers().items()}

    def player(self, answers, name="program", real=True):
        import zlib
        data = self.folder / (name + ".data")
        data.mkdir()
        for (n, o), a in answers.items() if real else ():      # a file for each question, so that a player starts quickly
            (data / (o + str(zlib.crc32(self.suite["documents"][n][:-1])))).write_bytes(json.dumps(a).encode())
        p = self.folder / name
        p.write_bytes((PLAYER % str(data)).encode())
        return str(p)

    def run(self, *argv, **changes):
        m = self.module()
        for k, v in changes.items():
            setattr(m, k, v)
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            try:
                code = m.main([str(a) for a in argv])
            except m.Damaged as e:
                code = 2
                print("DAMAGED SET, nothing was run: %s" % e)
            except SystemExit as e:
                code = "stopped: %s" % str(e)[:60]
        return code, said.getvalue()

    def evaluator(self, answers, bound=True, names=(), real=False, **changes):
        """With `real` the player runs as a program for each question; otherwise its answers are handed over inside this process, which is quicker."""
        p = self.player(answers, real=real)
        changes.setdefault("SCRIPT", b"none")                 # the player is a script; only here may one pass
        if not real:
            table = {(self.suite["documents"][n][:-1], o): (a[0], a[1].encode(), a[2]) for (n, o), a in answers.items()}
            changes["ask_evaluator"] = lambda program, raw, observer: table[raw, observer]
        return self.run("evaluator", p, self.module().digest("evaluator", p) if bound else "-", *names, **changes)

    def compiled(self, change=lambda name, got: got):
        """The compiled side played back: what compiled.json lists is not run, its words are used for refusals."""
        table, stored = self.suite["compiled"], self.answers()
        outer = self

        class Played:
            def __init__(self, tree, folder):
                pass

            def answers(self, name, raw):
                if name in table["not_run"]:
                    kind = table["not_run"][name]["kind"]
                    return change(name, kind if kind != "frames" else (kind, {o: (0, outer.stopped(stored[name, o][1]), "") for o in ("ordinary", "linked-exact")}))
                got = {}
                for o in ("ordinary", "linked-exact"):
                    words = table["words"].get(name, {}).get(o)
                    code, out, w = stored[name, o]
                    got[o] = code, out.encode(), w if words is None else words
                return change(name, got)
        tree = outer.folder / "tree"
        (tree / "compiler/m2/runtime").mkdir(parents=True)
        (tree / "compiler/m2/runtime/a.c").write_text("x")
        return self.run("compiled", tree, self.module().digest("compiled", tree), Compiled=Played)

    @staticmethod
    def stopped(record, lines=128):
        """A record that breaks off for the stack after `lines` lines."""
        return ("\n".join(record.split("\n")[:lines]) + '\n{"phase":"HostStop"}\n{"kind":"public-projection","projection":{"stop":{"cause":"stack guard"}}}\n').encode()

    def tool(self, *argv):
        """seal.py or sentences.py of the copy."""
        r = subprocess.run([sys.executable, "-I", "-B", *map(str, argv)], cwd=self.set, capture_output=True, stdin=subprocess.DEVNULL, text=True, encoding="utf-8")
        return r.returncode, r.stdout + r.stderr

    def tree(self, change):
        """A tree is bound, then changed in one place, then run under the old digest."""
        m2 = self.folder / "tree/compiler/m2"
        for f in ("development", "integration", "machine", "runtime"):
            (m2 / f).mkdir(parents=True)
            (m2 / f / "a.c").write_text("x")
        bound = self.module().digest("compiled", self.folder / "tree")
        change(m2)
        return self.run("compiled", self.folder / "tree", bound)

    def first(self, ending):
        return next(r["name"] for r in self.suite["expected"] if r["answers"]["linked-exact"]["ending"] == ending == r["answers"]["ordinary"]["ending"])

    def rows(self, change):
        p = self.set / "expected.jsonl"
        rows = change([json.loads(x) for x in p.read_text(encoding="utf-8").split("\n") if x])
        p.write_bytes("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode())

    def records(self, change):
        """The stored records as a list of [name, observer, text], changed and packed again; the digests in expected.jsonl follow."""
        p, m = self.set / "records.jsonl.gz", self.module()
        kept = change([json.loads(x) for x in gzip.decompress(p.read_bytes()).decode().split("\n") if x])
        p.write_bytes(m.pack("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in kept).encode()))
        text = {(n, o): t for n, o, t in kept}

        def follow(rows):
            for r in rows:
                for o, e in r["answers"].items():
                    if (r["name"], o) in text:
                        e["sha256"] = m.sha(text[r["name"], o].encode())
            return rows
        self.rows(follow)

    def reseal(self, into_runner, **more):
        """set.json as if someone had sealed the damaged folder; with into_runner also the digest in run.py."""
        m = self.module()
        top = json.loads((self.set / "set.json").read_text(encoding="utf-8"))
        rows = [json.loads(x) for x in (self.set / "expected.jsonl").read_text(encoding="utf-8").split("\n") if x]
        raw = {n: (self.set / n).read_bytes() for n in (*m.DATA[:-2], "sentences.jsonl", *m.TOOLS)}
        raw["records.jsonl"] = gzip.decompress((self.set / "records.jsonl.gz").read_bytes())
        count = {}
        for r in rows:
            for e in r["answers"].values():
                count[e["ending"]] = count.get(e["ending"], 0) + 1
        top.update(documents=len(rows), endings=count, files={n: m.sha(raw[n]) for n in m.DATA}, tools={n: m.sha(m.LINE.sub(b'SEAL = ""', raw[n])) for n in m.TOOLS}, **more)
        (self.set / "set.json").write_bytes(json.dumps(top, indent=1).encode())
        if into_runner:
            (self.set / "run.py").write_bytes(m.LINE.sub(b'SEAL = "%s"' % m.sha((self.set / "set.json").read_bytes()).encode(), raw["run.py"]))

    def repository(self, change=lambda e3: None):
        """A repository with the files of the page and this set in its place; `change` acts on the page's folder before the commit. Gives the set's folder."""
        e3 = self.folder / "repository/compiler/m2/editions/E3"
        e3.mkdir(parents=True)
        for name in FILES:
            shutil.copy(PAGE / name, e3 / name)
        change(e3)
        shutil.copytree(self.set, e3 / "tests", ignore=shutil.ignore_patterns("__pycache__"))
        (e3 / "tests/cases.py").write_bytes(b'print("0 cases, 0 wrong")\n')      # sealing runs the cases; here they would start themselves for ever
        for argv in (["init", "-q"], ["add", "-A"], ["-c", "user.name=case", "-c", "user.email=case@example.invalid", "-c", "commit.gpgsign=false", "commit", "-q", "-m", "case"]):
            subprocess.run(["git", "-C", str(self.folder / "repository"), "-c", "core.autocrlf=false", *argv], check=True, capture_output=True, stdin=subprocess.DEVNULL, env=NO_GIT)
        return e3 / "tests"

    def seal(self, kind="trial", change=lambda e3: None, commit="HEAD", program=None):
        """What seal.py says there. These cases all end in a refusal before its long checks; sealing itself is what seal.py does when it runs these cases."""
        tests = self.repository(change)
        was = {n: (tests / n).read_bytes() for n in ("set.json", "run.py")}
        r = subprocess.run([sys.executable, "-I", "-B", "seal.py", kind, commit, program or str(self.player({}, real=False)), "a case", "--without-compiled", "a case"], cwd=tests, capture_output=True, stdin=subprocess.DEVNULL, text=True, encoding="utf-8")
        same = was == {n: (tests / n).read_bytes() for n in was}
        return r.returncode if same else "set.json or run.py was written", r.stdout + r.stderr


def with_both(a, name, answer):
    for o in ("ordinary", "linked-exact"):
        a[name, o] = list(answer(a[name, o]))
    return a


# ---- the faithful player: only here may PASS be said

@case("a faithful program", 0, "\nPASS\n")
def _(p): return p.evaluator(p.answers(), real=True)


# ---- the set

@case("an empty set, sealed as such", 2, "breaks off")
def _(p):
    shutil.rmtree(p.set / "documents")
    (p.set / "documents").mkdir()
    a = p.answers()
    p.rows(lambda rows: [])
    (p.set / "records.jsonl.gz").write_bytes(gzip.compress(b""))
    p.reseal(True)
    return p.evaluator(a)


@case("a document is missing", 2, "missing:")
def _(p):
    (p.set / "documents" / (p.suite["expected"][3]["name"] + ".json")).unlink()
    return p.evaluator(p.answers())


@case("a document too many", 2, "not in the list:")
def _(p):
    (p.set / "documents/another.json").write_text("{}\n")
    return p.evaluator(p.answers())


@case("a shortened list", 2, "isn't the file that set.json names")
def _(p):
    p.rows(lambda rows: rows[:-1])
    return p.evaluator(p.answers())


@case("a shortened list, its document taken away and set.json sealed again", 2, "isn't the one that run.py names")
def _(p):
    a, last = p.answers(), p.suite["expected"][-1]["name"]
    p.rows(lambda rows: rows[:-1])
    (p.set / "documents" / (last + ".json")).unlink()
    p.reseal(False)
    return p.evaluator(a)


@case("a shortened list, everything sealed again, but the document still lies there", 2, "not in the list:")
def _(p):
    p.rows(lambda rows: rows[:-1])
    p.reseal(True)
    return p.evaluator(p.answers())


@case("one document under the name of another", 2, "isn't the document that was listed")
def _(p):
    d = p.set / "documents"
    a, b = (p.suite["expected"][i]["name"] + ".json" for i in (1, 2))
    (d / a).write_bytes((d / b).read_bytes())
    return p.evaluator(p.answers())


@case("two names for one document, everything sealed again", 2, "two documents are equal")
def _(p):
    d, (a, b) = p.set / "documents", [r["name"] for r in p.suite["expected"][1:3]]
    (d / (a + ".json")).write_bytes((d / (b + ".json")).read_bytes())

    def change(rows):
        rows[1]["document"] = rows[2]["document"]
        return rows
    p.rows(change)
    p.reseal(True)
    return p.evaluator(p.answers())


@case("a stored record is missing, everything sealed again", 2, "the stored record isn't the listed one")
def _(p):
    f = p.set / "records.jsonl.gz"
    f.write_bytes(gzip.compress(b"\n".join(gzip.decompress(f.read_bytes()).split(b"\n")[1:])))
    p.reseal(True)
    return p.evaluator(p.answers())


@case("a name that isn't in the set is asked for", "stopped: not in the set: no-such-document")
def _(p): return p.evaluator(p.answers(), names=["no-such-document"])


# ---- the program

@case("a program that prints nothing", 1, "nothing was printed")
def _(p): return p.evaluator({k: [0, "", ""] for k in p.answers()}, real=True)


@case("a program that prints nothing for one document", 1, "nothing was printed")
def _(p): return p.evaluator(with_both(p.answers(), p.first("return"), lambda x: [0, "", ""]))


@case("a program that refuses everything without a word", 1, "instead of a record")
def _(p): return p.evaluator({k: [2, "", ""] for k in p.answers()})


@case("a program that fails everywhere in the same way", 1, "exit 5")
def _(p): return p.evaluator({k: [5, "", "Fatal error"] for k in p.answers()}, real=True)


@case("a program that doesn't exist", 1, "No such file")
def _(p): return p.run("evaluator", p.folder / "nothing", "-")


@case("a program that doesn't answer", 1, "no answer in 1 s")
def _(p): return p.evaluator(with_both(p.answers(), p.first("return"), lambda x: ["sleep", "", ""]), real=True, names=[p.first("return"), p.first("report")], SECONDS=1)


@case("another program under the bound name", 1, "isn't the bound program")
def _(p):
    good = p.player(p.answers(), "good")
    old = p.player(p.older(), "old")
    return p.run("evaluator", old, p.module().digest("evaluator", good))


@case("the program of yesterday, bound to nothing", 1, "\nFAILED\n")
def _(p): return p.evaluator(p.older(), bound=False)


@case("a faithful program that nothing binds", 3, "NOT BOUND")
def _(p): return p.evaluator(p.answers(), bound=False)


@case("a faithful program asked for one document only", 3, "NOT RUN")
def _(p): return p.evaluator(p.answers(), names=[p.first("return")])


# ---- a program with its own words of refusal

def own_words(p, change=lambda n, x: x, names=(), **more):
    """All refusals in words that share nothing with the stored ones but the number that the edition fixes."""
    def say(words):
        n = re.search(r"\bhas (\d+) pre-entry|\bat byte (\d+)", words)
        return "no: %s grounds" % n[1] if n and n[1] else "no: byte %s." % n[2] if n else "no"
    a = {k: [2, "", say(x[2])] if x[0] == 2 else x for k, x in p.answers().items()}
    return p.evaluator({k: change(k[0], x) for k, x in a.items()}, names=names, **more)


@case("right refusals in other words pass", 0, "OTHER WORDS: ")
def _(p):
    code, said = own_words(p)
    return code, said if said.endswith("\nPASS\n") and "\nREAD" not in said else "no PASS"


@case("right refusals in other words, shown beside the stored ones", 0, "\nREAD ")
def _(p): return own_words(p, names=["--own-words"])


@case("the reference's own words have nothing to show", 0, "\nPASS\n")
def _(p):
    code, said = p.evaluator(p.answers(), names=["--own-words"])
    return code, said if "WORDS" not in said and "READ" not in said else "it shows words"


@case("other words for a document error that speak of several grounds", 1, "document error expected, 3 grounds found")
def _(p):
    n = p.first("document error")
    return own_words(p, lambda m, x: [2, "", "the start has 3 pre-entry faults"] if m == n else x)


@case("other words that take a document error for an analysis as operand", 1, "document error expected, analysis as operand found")
def _(p):
    n = p.first("document error")
    return own_words(p, lambda m, x: [2, "", "analysis as a live primitive operand"] if m == n else x)


@case("other words: Go ends so when its stack is full", 1, "it crashed, which is no refusal")
def _(p):
    n = p.first("document error")
    return own_words(p, lambda m, x: [2, "", "fatal error: stack overflow"] if m == n else x)


@case("one message for refusals of every kind passes, but the run says so", 0, "1 different messages, and 40 refusals that don't show their kind")
def _(p): return p.evaluator({k: [2, "", "no"] if x[0] == 2 and not re.search(r"pre-entry faults| at byte ", x[2]) else x for k, x in p.answers().items()})


@case("other words in which the number of grounds is only part of a name", 1, "must name the number 2")
def _(p):
    n = p.first("2 grounds")
    return own_words(p, lambda m, x: [2, "", "refused at d.n2, v2 and 2nd"] if m == n else x)


@case("other words with another number of grounds", 1, "must name the number 2")
def _(p):
    n = p.first("2 grounds")
    return own_words(p, lambda m, x: [2, "", x[2].replace("2", "3")] if m == n else x)


@case("other words for the reader without the byte", 1, "must name the number")
def _(p):
    n = next(r["name"] for r in p.suite["expected"] if " at byte " in r["answers"]["ordinary"].get("words", ""))
    return own_words(p, lambda m, x: [2, "", "unreadable"] if m == n else x)


@case("other words, but one refusal is empty", 1, "refused without a word")
def _(p):
    n = p.first("document error")
    return own_words(p, lambda m, x: [2, "", ""] if m == n else x)


@case("other words, but a record differs", 1, "\nFAILED\n")
def _(p):
    n = p.first("return")
    return own_words(p, lambda m, x: [0, x[1].replace('"available"', '"availabel"'), ""] if m == n else x)


@case("a sentence names a document that isn't there, everything sealed again", 2, "names an unknown document")
def _(p):
    f = p.set / "sentences.jsonl"
    t = f.read_text(encoding="utf-8")
    n = next(n for r in p.suite["sentences"] for n in r.get("tests", ()))
    f.write_text(t.replace('"%s"' % n, '"%s-"' % n), encoding="utf-8")
    p.reseal(True)
    return p.evaluator(p.answers())


# ---- the answers

@case("a document error in words of another place", 0, "OTHER WORDS: 2 refusals of 1 documents")
def _(p): return p.evaluator(with_both(p.answers(), p.first("document error"), lambda x: [2, "", "program: something else at /pool"]))


@case("refused with another number of grounds", 1, "2 grounds expected, 3 grounds found")
def _(p): return p.evaluator(with_both(p.answers(), p.first("2 grounds"), lambda x: [2, "", x[2].replace("has 2", "has 3")]))


@case("refused without the number of grounds", 1, "must name the number 2")
def _(p): return p.evaluator(with_both(p.answers(), p.first("2 grounds"), lambda x: [2, "", "refused"]))


@case("refused, but a record came out first", 1, "bytes of records came out")
def _(p): return p.evaluator(with_both(p.answers(), p.first("2 grounds"), lambda x: [2, '{"kind":"private-event"}\n', x[2]]))


@case("accepted, though it must be refused", 1, "accepted, though")
def _(p):
    a = p.answers()
    return p.evaluator(with_both(a, p.first("document error"), lambda x: a[p.first("return"), "ordinary"]))


@case("refused, though it must run", 1, "exit 2 instead of a record")
def _(p):
    a = p.answers()
    return p.evaluator(with_both(a, p.first("return"), lambda x: a[p.first("document error"), "ordinary"]))


@case("both observers wrong in the same way: another result", 1, "projection/result")
def _(p):
    n = next(r["name"] for r in p.suite["expected"] if '"result":1}' in p.answers()[r["name"], "ordinary"][1])
    return p.evaluator(with_both(p.answers(), n, lambda x: [0, x[1].replace('"result":1}', '"result":2}').replace('"result":1,', '"result":2,'), ""]))


def only(observer):
    def play(p):
        a, n = p.answers(), p.first("return")
        a[n, observer] = [0, a[n, observer][1].replace('"event_debit":[1,0]', '"event_debit":[2,0]', 1), ""]
        return p.evaluator(a)
    return play


case("only the ordinary observer is wrong", 1, ", ordinary\n")(only("ordinary"))
case("only the linked-exact observer is wrong", 1, ", linked-exact\n")(only("linked-exact"))


@case("only a price in the middle is wrong", 1, "FAILED")
def _(p): return p.evaluator(with_both(p.answers(), p.first("return"), lambda x: [0, x[1].replace('"event_debit":[1,0]', '"event_debit":[2,0]', 1), ""]))


@case("the last line of a record is missing", 1, "FAILED")
def _(p): return p.evaluator(with_both(p.answers(), p.first("return"), lambda x: [0, "\n".join(x[1].split("\n")[:-2]) + "\n", ""]))


@case("a line too many", 1, "lines expected")
def _(p): return p.evaluator(with_both(p.answers(), p.first("return"), lambda x: [0, x[1] + x[1].split("\n")[-2] + "\n", ""]))


@case("the last line feed is missing", 1, "FAILED")
def _(p): return p.evaluator(with_both(p.answers(), p.first("return"), lambda x: [0, x[1][:-1], ""]))


@case("one observer answers for both", 1, "FAILED")
def _(p):
    a = p.answers()
    for n, o in a:
        a[n, o] = a[n, "ordinary"]
    return p.evaluator(a)


@case("the records are right, but the exit isn't 0", 1, "exit 3 instead of a record")
def _(p): return p.evaluator(with_both(p.answers(), p.first("return"), lambda x: [3, x[1], ""]))


@case("the records are right, but words come out besides", 1, "words besides: 'warning'")
def _(p): return p.evaluator(with_both(p.answers(), p.first("return"), lambda x: [0, x[1], "warning"]))


# ---- the probe image, whose steps stand on standard error

def probe(p, change=lambda lines, code: lines, option=("--probe",)):
    m, a = p.module(), {}
    for (n, o), (code, out, words) in p.answers().items():
        run = "%s/%s" % (m.key_of(p.suite["documents"][n][:-1]), o)
        lines = [json.dumps({"run": run, "seq": i, k: {"x": i}}) for i, k in ((1, "step"), (2, "read"), (3, "step"))]
        lines = change([*lines, words] if code else [*lines, json.dumps({"run": run, "operation": "end-stream", "count": 3})], code)
        a[n, o] = [code, out, "\n".join(lines) + ("" if code else "\n")]
    return p.evaluator(a, names=option)


@case("the probe image", 0, "\nPASS, probe\n")
def _(p): return probe(p)


@case("the probe image without the option", 1, "words besides")
def _(p): return probe(p, option=())


@case("a program without steps isn't the probe image", 1, "break off or are out of order after 0")
def _(p): return p.evaluator(p.answers(), names=["--probe"])


@case("the probe image: a step is missing", 1, "break off or are out of order after 1")
def _(p): return probe(p, lambda lines, code: [lines[0], *lines[2:]])


@case("the probe image: the steps aren't closed", 1, "exit 0, but the steps of the probe image break off")
def _(p): return probe(p, lambda lines, code: lines if code else lines[:-1])


@case("the probe image: words besides the steps", 1, "words besides: 'warning'")
def _(p): return probe(p, lambda lines, code: lines if code else [*lines, "warning"])


@case("the probe image: an empty line after the steps", 1, "words besides: 'an empty line'")
def _(p): return probe(p, lambda lines, code: lines if code else [*lines, ""])


@case("the probe image: a refusal without the number of grounds", 1, "must name the number")
def _(p): return probe(p, lambda lines, code: [*lines[:-1], "refused"] if code else lines)


# ---- fresh names

@case("a table of the stored answers, fresh names", 1, "FAILED")
def _(p): return p.evaluator(p.answers(), real=True, names=["renamed"])


@case("a program that works its answers out, fresh names", 0, "\nPASS, renamed\n")
def _(p):
    names = ("batch", "start")

    def swap(text, old, new):
        for m in names:
            text = text.replace('"%s":"%s"' % (m, old[m]), '"%s":"%s"' % (m, new[m]))
        return text

    def read(raw):
        """The text of a document and its names; one that the reader refuses stands for itself."""
        try:
            text = raw.decode("utf-8")
            return text, json.loads(text)
        except ValueError:
            return raw.decode("latin-1"), {}

    def nameless(text, d):
        return swap(text, d, none) if d else text
    table, none = {}, dict.fromkeys(names, "")
    for (n, o), (code, out, words) in p.answers().items():
        text, d = read(p.suite["documents"][n][:-1])
        table[nameless(text, d), o] = code, nameless(out, d), words
    assert len(table) == 2 * len(p.suite["expected"])

    def ask(program, raw, observer):
        text, d = read(raw)
        code, out, words = table[nameless(text, d), observer]
        return code, (swap(out, none, d) if d else out).encode(), words
    prog = p.player({})
    return p.run("evaluator", prog, p.module().digest("evaluator", prog), "renamed", ask_evaluator=ask, SCRIPT=b"none")


# ---- what is bound

@case("one sentence more in the page", 2, "EDITION.md isn't the one that the set was sealed for")
def _(p):
    with open(p.folder / "EDITION.md", "ab") as f:
        f.write(b"A run may stop when it likes.\n")
    return p.evaluator(p.answers())


@case("one byte more in the descriptor", 2, "descriptor.json isn't the one that the set was sealed for")
def _(p):
    with open(p.folder / "descriptor.json", "ab") as f:
        f.write(b" ")
    return p.evaluator(p.answers())


@case("the page is there, the descriptor isn't", 2, "descriptor.json can't be read")
def _(p):
    (p.folder / "descriptor.json").unlink()
    return p.evaluator(p.answers())


@case("the set stands alone, without page and descriptor", 3, "nobody knows which page")
def _(p):
    for name in ("EDITION.md", "descriptor.json"):
        (p.folder / name).unlink()
    return p.evaluator(p.answers())


@case("a header stand-in is changed", 2, "linux/io.h isn't the file")
def _(p):
    with open(p.set / "linux/io.h", "ab") as f:
        f.write(b"#define NDEBUG 1\n")
    return p.evaluator(p.answers())


@case("a header too many", 2, "not in the list: linux/stdint.h")
def _(p):
    (p.set / "linux/stdint.h").write_text("")
    return p.evaluator(p.answers())


@case("a faithful script, which may call anything", 3, "the program is a script")
def _(p): return p.evaluator(p.answers(), SCRIPT=b"#!")


@case("the program is changed while it runs", 1, "changed while it ran")
def _(p):
    prog, table = p.player(p.answers()), {(p.suite["documents"][n][:-1], o): (a[0], a[1].encode(), a[2]) for (n, o), a in p.answers().items()}

    def ask(program, raw, observer):
        with open(program, "a") as f:
            f.write("#")
        return table[raw, observer]
    return p.run("evaluator", prog, p.module().digest("evaluator", prog), ask_evaluator=ask, SCRIPT=b"none")


@case("a variable of the caller steers the program", 3, "0 failed")
def _(p):
    prog, name = Path(p.player(p.answers())), p.first("return")
    prog.write_text(prog.read_text().replace("import json", 'import os\nif "LOOM_CASE" in os.environ:\n    raise SystemExit(7)\nimport json'))
    os.environ["LOOM_CASE"] = "1"
    try:
        return p.run("evaluator", prog, "-", name)
    finally:
        del os.environ["LOOM_CASE"]


@case("a tree: the C text of the child is changed", 1, "isn't the bound program")
def _(p): return p.tree(lambda m2: (m2 / "integration/a.c").write_text("y"))


@case("a tree: a compiled module without its source is added", 1, "isn't the bound program")
def _(p): return p.tree(lambda m2: (m2 / "development/a1_emit.pyc").write_bytes(b"x"))


@case("a tree: a linked folder is added", 1, "is a linked folder")
def _(p): return p.tree(lambda m2: (m2 / "development/a1_emit").symlink_to(p.folder, True))


@case("a tree with another page than the set's", 1, "the tree has another EDITION.md")
def _(p):
    e = p.folder / "tree/compiler/m2/editions/E3"
    e.mkdir(parents=True)
    (e / "EDITION.md").write_text("another page")
    (e / "descriptor.json").write_bytes((p.folder / "descriptor.json").read_bytes())
    return p.run("compiled", p.folder / "tree", p.module().digest("compiled", p.folder / "tree"))


@case("a tree whose checks.json changed", 1, "isn't the bound program")
def _(p): return p.tree(lambda m2: ((m2 / "editions/E3").mkdir(parents=True, exist_ok=True), (m2 / "editions/E3/checks.json").write_text("{}")))


@case("a tree whose own code ends the runner with exit 0", 1, "the tree ends the runner")
def _(p):
    (p.folder / "tree/compiler/m2/development").mkdir(parents=True)
    (p.folder / "tree/compiler/m2/development/a1_emit.py").write_text("raise SystemExit(0)")
    return p.run("compiled", p.folder / "tree", p.module().digest("compiled", p.folder / "tree"))


# ---- sealing

@case("sealing a set whose record is missing", 1, "the stored record isn't the listed one")
def _(p):
    f = p.set / "records.jsonl.gz"
    f.write_bytes(gzip.compress(b"\n".join(gzip.decompress(f.read_bytes()).split(b"\n")[1:])))
    return p.seal()


@case("sealing words that belong to another ending", 1, "the stored words have another ending")
def _(p):
    def change(rows):
        next(r for r in rows if r["answers"]["ordinary"]["ending"] == "analysis as operand")["answers"]["ordinary"]["words"] = "refused"
        return rows
    p.rows(change)
    return p.seal()


@case("sealing with a page that has a new sentence", 1, "NEW      E3-h: A run may stop when it likes.")
def _(p):
    def change(e3):
        with open(e3 / "EDITION.md", "ab") as f:
            f.write(b"A run may stop when it likes.\n")
    return p.seal(change=change)


@case("sealing with a page that lost a sentence", 1, "1 bound sentences are gone")
def _(p): return p.seal(change=lambda e3: swap(e3 / "EDITION.md", " The table gives what each kind has beside these.", ""))


def swap(path, old, new):
    raw = path.read_bytes()
    assert raw.count(old.encode()) == 1, old
    path.write_bytes(raw.replace(old.encode(), new.encode()))


def other_digest(e3):
    """The page binds another descriptor and names the right digest in a remark."""
    raw = (e3 / "EDITION.md").read_bytes()
    due = re.search(rb"SHA-256 `([0-9a-f]{64})`", raw)[1]
    (e3 / "EDITION.md").write_bytes(raw.replace(due, b"0" * 64) + b"\nThe file here has " + due + b".\n")


@case("sealing: the page binds another descriptor, and the right digest stands elsewhere on it", 1, "EDITION.md binds another descriptor.json")
def _(p): return p.seal(change=other_digest)


@case("sealing: the sentence that binds the descriptor may say DECIDED", 1, "NEW      E3-h: A run may stop when it likes.")
def _(p):
    def change(e3):
        raw = (e3 / "EDITION.md").read_bytes()
        (e3 / "EDITION.md").write_bytes(re.sub(rb"(?m)^PROPOSED( \xc2\xb7 Use descriptor)", rb"DECIDED\1", raw) + b"A run may stop when it likes.\n")
    code, said = p.seal(change=change)
    return code, "the sentence isn't found" if "EDITION.md must have the sentence" in said else said


@case("sealing: the page binds the descriptor twice", 1, "and has it 2 times")
def _(p): return p.seal(change=lambda e3: (e3 / "EDITION.md").write_bytes((e3 / "EDITION.md").read_bytes() + b"\n" + next(x for x in (e3 / "EDITION.md").read_bytes().split(b"\n") if b"Use descriptor.json exactly" in x) + b"\n"))


@case("sealing: checks.json has the right digest, but not in its member", 1, "checks.json names another descriptor.json")
def _(p):
    def change(e3):
        d = json.loads((e3 / "checks.json").read_bytes())
        d["note"], d["descriptor_sha256"] = d["descriptor_sha256"], "0" * 64
        (e3 / "checks.json").write_bytes(json.dumps(d).encode())
    return p.seal(change=change)


@case("a final seal while points are open", 1, "open: ")
def _(p):
    (p.set / "open.json").write_bytes(b'["somebody must still read this"]\n')
    p.reseal(True)
    return p.seal("final")


@case("a set sealed as final by hand while points are open", 2, "open.json still lists a point")
def _(p):
    (p.set / "open.json").write_bytes(b'["somebody must still read this"]\n')
    p.reseal(True)
    return p.evaluator(p.answers())


@case("sealing: cases.py ends with exit 0, but no case ran", 1, "cases ends with exit 0", linux=True)
def _(p): return p.seal(program="/bin/false")                 # `repository` puts such a cases.py there


@case("sealing: a run whose refusals have other words than the stored ones is seen", 0, "[True, True, False]")
def _(p):
    code, said = own_words(p)
    runs = said, "FAILED x\n" + said, said.split("\n", 1)[1]
    return p.tool("-c", "import sys; sys.path.insert(0, '.'); import seal; print([seal.other_words(x) for x in %r])" % (runs,))


@case("sealing: what no row of sentences.jsonl shows is named", 0, "[] ['the headings'] ['the targets of links'] ['the order of the sentences, or how often one stands there']")
def _(p):
    page = """# E3 · Page\n## E3-b · Charges\nOne pays. Two [pays](a.md).\n"""
    others = page, page.replace("Charges", "Charges. A literal is free"), page.replace("a.md", "b.md"), page.replace("One pays. Two [pays](a.md).", "Two [pays](a.md). One pays.")
    return p.tool("-c", "import sys; sys.path.insert(0, '.'); import seal; print(*(seal.beside(%r.encode(), x.encode()) for x in %r))" % (page, others))


@case("sealing for a commit that isn't there", 1, "REFUSED")
def _(p): return p.seal(commit="0123456789abcdef0123456789abcdef01234567")


@case("sealing inside a hook, where GIT_DIR names another repository", 1, "NEW      E3-h: A run may stop when it likes.")
def _(p):
    def change(e3):
        with open(e3 / "EDITION.md", "ab") as f:
            f.write(b"A run may stop when it likes.\n")
    os.environ["GIT_DIR"] = str(p.folder / "nowhere")
    try:
        return p.seal(change=change)
    finally:
        del os.environ["GIT_DIR"]


@case("sealing: run.py can't be written, so set.json is put back", 0, "stopped True")
def _(p):
    was = (p.set / "set.json").read_bytes()
    (p.set / "run.py.part").mkdir()
    r = subprocess.run([sys.executable, "-B", "-c", "import seal, pathlib\ntry: seal.put(pathlib.Path('.').resolve(), b'{}', b'x')\nexcept OSError as e: print('stopped')"], cwd=p.set, capture_output=True, stdin=subprocess.DEVNULL, text=True)
    return r.returncode, "%s %s" % (r.stdout.strip(), "stopped" in r.stdout and (p.set / "set.json").read_bytes() == was)


@case("seal.py: a wrong command under python -OO", 1, "wrong command")
def _(p): return p.tool("-OO", "seal.py", "trail")


@case("sentences.py: a wrong command under python -OO", 1, "wrong command")
def _(p): return p.tool("-OO", "sentences.py")


def old_and_new(p, change, new=lambda p: None):
    """OLD is the set as it is, damaged afterwards by `change`; the new folder is changed by `new` and sealed."""
    old = p.folder / "old/set"
    shutil.copytree(p.set, old)
    for name in ("EDITION.md", "descriptor.json"):
        shutil.copy(p.folder / name, p.folder / "old" / name)
    new(p)
    p.reseal(True)
    change(old)
    return p.tool("seal.py", "compare", old)


def another_answer(p):
    n = p.first("document error")

    def change(rows):
        for e in next(r for r in rows if r["name"] == n)["answers"].values():
            e["words"] = "program: another place"
            e.pop("words_on_main", None)
        return rows
    p.rows(change)


@case("compare: an answer was changed", 0, "answers changed: 1 ")
def _(p): return old_and_new(p, lambda old: None, another_answer)


@case("compare: OLD was damaged so that the changed answer looks unchanged", 1, "OLD is damaged, so nothing is compared: expected.jsonl")
def _(p):
    return old_and_new(p, lambda old: (old / "expected.jsonl").write_bytes((p.set / "expected.jsonl").read_bytes()), another_answer)


@case("compare: a document of OLD is damaged", 1, "OLD is damaged")
def _(p): return old_and_new(p, lambda old: (old / "documents" / (p.first("return") + ".json")).write_bytes(b"{}\n"))


@case("a sentence is taken out of the page", 1, "1 bound sentences are gone")
def _(p):
    page, last = (p.folder / "EDITION.md").read_text(encoding="utf-8"), " The table gives what each kind has beside these."
    assert page.count(last) == 1
    (p.folder / "one.md").write_text(page.replace(last, ""), encoding="utf-8")
    return p.tool("sentences.py", p.folder / "one.md")


@case("a sentence of one section stands in another section too", 1, "MOVED ")
def _(p):
    page, one = (p.folder / "EDITION.md").read_text(encoding="utf-8"), "A formation is a committed event of add.natural"
    whole = next(x for x in re.split(r"(?<=\.) ", page) if x.startswith(one))
    (p.folder / "one.md").write_bytes((page + "\n" + whole + " ").encode())
    return p.tool("sentences.py", p.folder / "one.md")


@case("an empty page", 1, "0 different sentences")
def _(p):
    (p.folder / "empty.md").write_text("")
    return p.tool("sentences.py", p.folder / "empty.md")


# ---- compiled programs

@case("compiled: what runs is right, the listed rest is not run", 3, "NOT A PASS")
def _(p): return p.compiled()


@case("compiled: nothing is run at all", 1, "doesn't say so")
def _(p): return p.compiled(lambda name, got: "rules")


@case("compiled: one more document isn't run", 1, "doesn't say so")
def _(p):
    n = p.first("return")
    return p.compiled(lambda name, got: "rules" if name in (n, *[r["name"] for r in p.suite["expected"] if r["name"] not in p.suite["compiled"]["not_run"]][:1]) else got)


@case("compiled: a document is not run for another reason than the listed one", 1, "doesn't say so")
def _(p): return p.compiled(lambda name, got: ("frames", {}) if got == "rules" else got)


@case("compiled: the stack ends in a document that isn't listed for it", 1, "doesn't say so")
def _(p):
    n = "a-self-call-as-the-result-until-the-work-ends"
    return p.compiled(lambda name, got: ("frames", {o: (0, p.stopped(p.answers()[n, o][1]), "") for o in got}) if name == n else got)


@case("compiled: the stack ends where the list says, but a line before it is wrong", 1, "before the stack ended")
def _(p): return p.compiled(lambda name, got: (got[0], {o: (c, b.replace(b'"committed_prefix_after":2', b'"committed_prefix_after":3'), w) for o, (c, b, w) in got[1].items()}) if isinstance(got, tuple) else got)


@case("compiled: the stack ends in every document", 1, "doesn't say so")
def _(p): return p.compiled(lambda name, got: got if isinstance(got, (str, tuple)) else ("frames", {}))


@case("compiled: the stack ends sooner than the list says", 1, "stopped for its stack after 1 lines")
def _(p): return p.compiled(lambda name, got: (got[0], {o: (0, p.stopped(p.answers()[name, o][1], 1), "") for o in got[1]}) if isinstance(got, tuple) else got)


@case("compiled: the stack ends as listed, but with exit 1 and words", 1, "stopped for its stack after 128 lines, exit 1")
def _(p): return p.compiled(lambda name, got: (got[0], {o: (1, b, "abort") for o, (c, b, w) in got[1].items()}) if isinstance(got, tuple) else got)


@case("compiled: the stack ends as listed, but there is no record", 1, "an observer has no answer")
def _(p): return p.compiled(lambda name, got: ("frames", {}) if isinstance(got, tuple) else got)


@case("compiled: listed documents run after all, and right", 3, "RAN, and right, though compiled.json lists them as not run: 12 documents")
def _(p):
    a = p.answers()
    return p.compiled(lambda name, got: {o: (a[name, o][0], a[name, o][1].encode(), a[name, o][2]) for o in ("ordinary", "linked-exact")} if got == "rules" else got)


@case("compiled: every document runs, and right: still no PASS, since nothing binds gcc", 3, "NOT A PASS")
def _(p):
    a = p.answers()
    return p.compiled(lambda name, got: {o: (a[name, o][0], a[name, o][1].encode(), a[name, o][2]) for o in ("ordinary", "linked-exact")} if isinstance(got, (str, tuple)) else got)


@case("compiled: a listed document runs after all, but wrong", 1, "FAILED a-failure-names-one-value-twice")
def _(p):
    a = p.answers()
    return p.compiled(lambda name, got: {o: (a[name, o][0], a[name, o][1].replace('"failure_argument":2', '"failure_argument":1').encode(), "") for o in ("ordinary", "linked-exact")} if name == "a-failure-names-one-value-twice" else got)


@case("compiled: the stack has more room than the list says", 3, "NOT A PASS")
def _(p): return p.compiled(lambda name, got: (got[0], {o: (0, p.stopped(p.answers()[name, o][1], 130), "") for o in got[1]}) if isinstance(got, tuple) else got)


@case("compiled: the reader in front stumbles over everything", 1, "FAILED")
def _(p): return p.compiled(lambda name, got: got if isinstance(got, (str, tuple)) else {o: (2, b"", "reader: KeyError: 'x'") for o in got})


@case("compiled: an observer is missing", 1, "an observer has no answer")
def _(p): return p.compiled(lambda name, got: got if isinstance(got, (str, tuple)) else {"ordinary": got["ordinary"]})


@case("compiled: wrong in the same way as the evaluator", 1, "FAILED")
def _(p):
    n = next(r["name"] for r in p.suite["expected"] if r["name"] not in p.suite["compiled"]["not_run"] and r["answers"]["ordinary"]["ending"] == "return")
    wrong = lambda b: b.replace(b'"committed_prefix_after":1', b'"committed_prefix_after":2')
    one, _ = p.evaluator({k: [v[0], wrong(v[1].encode()).decode(), v[2]] if k[0] == n else v for k, v in p.answers().items()})
    two, said = p.compiled(lambda name, got: {o: (c, wrong(b), w) for o, (c, b, w) in got.items()} if name == n else got)
    return (1 if one == two == 1 else "one side passed"), said


# ---- mistakes that passed, or stopped the runner without a clear word

@case("the output names the digest of the run.py that judged", 0, "SHA of run.py")
def _(p):
    code, said = p.evaluator(p.answers())
    return code, "SHA of run.py" if "\nrun.py %s, Python " % p.module().sha((p.set / "run.py").read_bytes()) in said else said


@case("a program that is right only where the caller stands", 1, "exit 7")
def _(p):
    prog, name = Path(p.player(p.answers())), p.first("return")
    prog.write_text(prog.read_text().replace("import json", 'import os\nif not os.path.exists("only-here"):\n    raise SystemExit(7)\nimport json'))
    (p.folder / "only-here").write_text("")
    back = os.getcwd()
    os.chdir(p.folder)
    try:
        return p.run("evaluator", prog, "-", name)
    finally:
        os.chdir(back)


@case("other words, but some refusals are crashes with exit 2", 1, "it crashed, which is no refusal")
def _(p):
    n = p.first("analysis as operand")
    return own_words(p, lambda m, x: [2, "", "Fatal error: exception Not_found"] if m == n else x)


@case("the ends of lines are CR LF", 1, "only the ends of lines differ")
def _(p): return p.evaluator(with_both(p.answers(), p.first("return"), lambda x: [0, x[1].replace("\n", "\r\n"), ""]))


@case("a record of 100,000 brackets", 1, "no whole record")
def _(p): return p.evaluator(with_both(p.answers(), p.first("return"), lambda x: [0, "[" * 100000 + "\n", ""]))


@case("a batch file, which may call anything", 3, "the program is a script")
def _(p):
    prog = p.player(p.answers(), "program.cmd")
    return p.run("evaluator", prog, p.module().digest("evaluator", prog), p.first("return"), SCRIPT=b"none")


@case("set.json with other ends of lines", 2, "core.autocrlf")
def _(p):
    f = p.set / "set.json"
    f.write_bytes(f.read_bytes().replace(b"\n", b"\r\n"))
    return p.evaluator(p.answers())


@case("a wrong command under python -OO", 1, "wrong command")
def _(p): return p.tool("-OO", "run.py", "evaluatr", "x", "-")


@case("letters that the console can't write", 0, "\u27e8")
def _(p):
    r = subprocess.run([sys.executable, "-B", "run.py", "show", next(r["name"] for r in p.suite["expected"] if "\u27e8" in p.answers()[r["name"], "ordinary"][1]), "ordinary"],
                       cwd=p.set, capture_output=True, env=dict(os.environ, PYTHONIOENCODING="cp1252"))
    return r.returncode, r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")


@case("compiled: no gcc in the path", 1, "there is no gcc")
def _(p):
    path, os.environ["PATH"] = os.environ["PATH"], str(p.folder)
    try:
        return p.compiled()
    finally:
        os.environ["PATH"] = path


def child(p, script, **changes):
    """What the runner makes of a compiled program; here a Python program stands for it."""
    m, prog, began = p.module(), p.folder / "child", time.monotonic()
    m.SECONDS = 2
    for k, v in changes.items():
        setattr(m, k, v)
    prog.write_bytes(("import os, subprocess, sys, time\nready, live = int(os.environ['LOOM_M1_READY']), int(os.environ['LOOM_M2_LIVE'])\n" + script).encode())
    code, _, said = m.Compiled.child(prog, b"x" * 100000)
    assert time.monotonic() - began < 12, "it took %.0f s" % (time.monotonic() - began)
    return code, said


READY = "os.write(ready, b'R'); os.close(ready); sys.stdin.buffer.read()\n"
LIVE = """os.write(live, b'{"blocks_allocated":2,"blocks_freed":%d,"owners_acquired":1,"owners_released":1,"evidence":"ok"}'); os.close(live)\n"""
HOLDER = "subprocess.Popen([sys.executable, '-ISc', 'import time; time.sleep(60)'], %s)\n"


@case("compiled: a program that never says that it is ready", "none", "no answer in 2 s", linux=True)
def _(p): return child(p, "time.sleep(60)\n")


@case("compiled: a program that ends without saying that it is ready", "none", "it didn't say that it is ready, but b''", linux=True)
def _(p): return child(p, "")


@case("compiled: a program that sends its byte and never ends that pipe", "none", "no answer in 2 s", linux=True)
def _(p): return child(p, READY.replace("os.close(ready); ", "") + LIVE % 2)      # without the end of the pipe it gets no input, and waits for it


@case("compiled: a program that sends two bytes for one", "none", "but b'RR'", linux=True)
def _(p): return child(p, "os.write(ready, b'RR'); os.close(ready)\n" + LIVE % 2 + "time.sleep(60)\n")


@case("compiled: a program that sends another byte", "none", "but b'X'", linux=True)
def _(p): return child(p, READY.replace("b'R'", "b'X'") + LIVE % 2)


@case("compiled: a program that is ready and doesn't answer", "none", "no answer in 2 s", linux=True)
def _(p): return child(p, READY + LIVE % 2 + "time.sleep(60)\n")


@case("compiled: a program that doesn't take its input", "none", "no answer in 2 s", linux=True)
def _(p): return child(p, READY.split("sys.stdin")[0] + "\n" + LIVE % 2 + "time.sleep(60)\n")


@case("compiled: it ends, but a program that it started keeps the live pipe", "none", "no answer in 2 s", linux=True)
def _(p): return child(p, HOLDER % "pass_fds=(live,), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True" + READY + LIVE % 2)


@case("compiled: a program that gives back all that it took", 0, linux=True)
def _(p): return child(p, READY + LIVE % 2)


@case("compiled: a program that keeps a block", "none", "the live record doesn't close", linux=True)
def _(p): return child(p, READY + LIVE % 1)


# ---- programs that don't end, write too much, or leave something behind

def asked(p, script, seconds=2, **changes):
    """The answer that the runner takes from a Python program for one question, and that it doesn't wait for ever."""
    m, prog, began = p.module(), p.folder / "asked", time.monotonic()
    m.SECONDS = seconds
    for k, v in changes.items():
        setattr(m, k, v)
    prog.write_bytes(("import os, subprocess, sys, time\n" + script).encode())
    code, out, said = m.ask_evaluator(str(prog), b'{"batch":"b","start":"s"}', "ordinary")
    assert time.monotonic() - began < 12, "it took %.0f s" % (time.monotonic() - began)
    return code, "%s; %d bytes" % (said, len(out))


@case("a program that writes without end", "none", "more than 100000 bytes came out")
def _(p): return asked(p, "while True: os.write(1, b'x' * 65536)\n", 9, LIMIT=100000)


@case("a program that writes words without end", "none", "more than 100000 bytes came out")
def _(p): return asked(p, "while True: os.write(2, b'x' * 65536)\n", 9, LIMIT=100000)


@case("a program that answers, ends its output and goes on running", "none", "no answer in 2 s")
def _(p): return asked(p, "os.write(1, b'record'); os.close(1); os.close(2); os.close(0); time.sleep(60)\n")


@case("a program that ends, while one that it started keeps its output", "none", "no answer in 2 s")
def _(p): return asked(p, HOLDER % "")


@case("the same, and the one that it started has left its group", "none", "no answer in 2 s", linux=True)
def _(p): return asked(p, HOLDER % "start_new_session=True")


def script(p, text):
    """A program for a run.py that isn't started by this one."""
    prog = p.folder / "script"
    prog.write_bytes(text.encode())
    prog.chmod(0o755)
    return prog


def alive(pid):
    if os.name == "nt":
        import ctypes
        kernel, code = ctypes.WinDLL("kernel32"), ctypes.c_uint32()
        kernel.OpenProcess.restype = ctypes.c_void_p
        there = ctypes.c_void_p(kernel.OpenProcess(0x1000, False, pid))
        running = bool(there) and bool(kernel.GetExitCodeProcess(there, ctypes.byref(code))) and code.value == 259
        kernel.CloseHandle(there)
        return running
    try:
        return Path("/proc/%d/stat" % pid).read_text().rsplit(")", 1)[1].split()[0] != "Z"
    except OSError:
        return False


def gone(file):
    pid, end = int(file.read_text()), time.monotonic() + 3
    while alive(pid) and time.monotonic() < end:
        time.sleep(0.05)
    return not alive(pid)


@case("a program that leaves another one running, without a pipe: it is stopped", 0, "gone: True")
def _(p):
    code, said = asked(p, "q = " + HOLDER % "stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL" + "open(%r, 'w').write(str(q.pid))\n" % str(p.folder / "pid"), 9)
    return code, "gone: %s" % gone(p.folder / "pid")


@case("a program that ends, while one that it started keeps its output: that one is stopped", "none", "gone: True")
def _(p):
    code, said = asked(p, "q = " + HOLDER % "" + "open(%r, 'w').write(str(q.pid))\n" % str(p.folder / "pid"))
    return code, "gone: %s" % gone(p.folder / "pid")


@case("a run that is ended from outside while a program hangs: the program ends too", 0, "gone: True")
def _(p):
    prog, pid = p.folder / "asked", p.folder / "pid"
    prog.write_bytes(("import os, time\nopen(%r, 'w').write(str(os.getpid()))\ntime.sleep(60)\n" % str(pid)).encode())
    r = subprocess.Popen([sys.executable, "-B", "-c", "import run, sys\nrun.ready_to_start()\nrun.LEAD = (sys.executable, '-IS')\nrun.ask([sys.argv[1]], b'')", str(prog)],
                         cwd=p.set, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    end = time.monotonic() + 20
    while time.monotonic() < end and not (pid.exists() and pid.read_text().strip()):
        time.sleep(0.05)
    r.terminate()
    r.wait(10)
    return 0, "gone: %s" % gone(pid)


@case("the runner is told to end while a program hangs: the program ends too", 143, "gone: True", linux=True)
def _(p):
    prog = script(p, "#!/bin/sh\necho $$ > %s\nexec sleep 60\n" % (p.folder / "pid"))
    r = subprocess.Popen([sys.executable, "-I", "-B", "run.py", "evaluator", str(prog), "-", p.first("return")], cwd=p.set, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    end = time.monotonic() + 20
    while time.monotonic() < end and not ((p.folder / "pid").exists() and (p.folder / "pid").read_text().strip()):
        time.sleep(0.05)
    r.terminate()
    return r.wait(10), "gone: %s" % gone(p.folder / "pid")


@case("the caller ignores the ends of its children", 1, "exit 5 instead of a record", linux=True)
def _(p):
    import signal
    r = subprocess.run([sys.executable, "-I", "-B", "run.py", "evaluator", str(script(p, "#!/bin/sh\nexit 5\n")), "-", p.first("return")], cwd=p.set, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                       preexec_fn=lambda: signal.signal(signal.SIGCHLD, signal.SIG_IGN))
    return r.returncode, r.stdout


@case("a program that answers without reading its input", 0, "6 bytes")
def _(p): return asked(p, "os.write(1, b'record')\n", 9)


@case("a program that never answers isn't asked to the end", 1, "not asked: 2 answers before it never came")
def _(p):
    m = {}
    return p.run("evaluator", p.player({}), "-", ask_evaluator=lambda *a: ("none", b"", "no answer in 20 s"), LATE=2, SCRIPT=b"none", **m)


@case("a record and an empty line on standard error", 1, "words besides")
def _(p): return p.evaluator(with_both(p.answers(), p.first("return"), lambda x: [0, x[1], "\n"]))


@case("other words, but a refusal is only white space", 1, "refused without a word")
def _(p):
    n = p.first("document error")
    return own_words(p, lambda m, x: [2, "", "  \n "] if m == n else x)


# ---- a damaged set that is sealed as if it were right, and a right one that must not be refused

def in_line(change):
    """The first record of the set with its first line changed."""
    def go(rows):
        first, *rest = rows[0][2].split("\n")
        line = json.loads(first)
        change(line)
        rows[0][2] = "\n".join([json.dumps(line, ensure_ascii=False, sort_keys=True, separators=(",", ":")), *rest])
        return rows
    return go


@case("a record with the member interned in a publication, everything sealed again", 2, "has the member interned")
def _(p):
    p.records(in_line(lambda line: line["fragments"][-1]["publication"].update(interned=False)))
    p.reseal(True)
    return p.evaluator(p.answers())


@case("a record with the member interned where it never stood, everything sealed again", 2, "has the member interned")
def _(p):
    p.records(in_line(lambda line: line["source"].update(interned=True)))
    p.reseal(True)
    return p.evaluator(p.answers())


@case("interned as the name of a choice and of a definition, as a string and in a list", 0, "free: True, True, True; member: False, False")
def _(p):
    f = p.module().flagged
    free = [{"start_context": {"choices": {"interned": 2}}}, {"meaning_manifest": {"head_coverage": {"interned": "all-variable-head"}}}, {"definition": "interned", "x": ["interned"]}]
    return 0, "free: %s; member: %s" % (", ".join(str(not f(x)) for x in free), ", ".join(str(not f(x)) for x in ({"a": [{"interned": 1}]}, {"choices": {"a": {"interned": 1}}})))


@case("the records of the two observers are exchanged, everything sealed again", 2, "belongs to another run")
def _(p):
    def change(rows):
        rows[0][2], rows[1][2] = rows[1][2], rows[0][2]
        return rows
    p.records(change)
    p.reseal(True)
    return p.evaluator(p.answers())


@case("a stored record without its last line feed, everything sealed again", 2, "breaks off")
def _(p):
    def change(rows):
        rows[0][2] = rows[0][2][:-1]
        return rows
    p.records(change)
    p.reseal(True)
    return p.evaluator(p.answers())


@case("a row with a member twice, everything sealed again", 2, "a member stands twice")
def _(p):
    f = p.set / "expected.jsonl"
    f.write_bytes(f.read_bytes().replace(b'{"name": ', b'{"name": "x", "name": ', 1))
    p.reseal(True)
    return p.evaluator(p.answers())


@case("a row without its document, everything sealed again", 2, "KeyError('document')")
def _(p):
    def change(rows):
        del rows[0]["document"]
        return rows
    p.rows(change)
    p.reseal(True)
    return p.evaluator(p.answers())


@case("the packed records are cut off", 2, "can't be unpacked")
def _(p):
    f = p.set / "records.jsonl.gz"
    f.write_bytes(f.read_bytes()[:-5000])
    return p.evaluator(p.answers())


@case("the same records, packed by another program", 0, "\nPASS\n")
def _(p):
    f = p.set / "records.jsonl.gz"
    was, raw = f.read_bytes(), gzip.decompress(f.read_bytes())
    f.write_bytes(gzip.compress(raw, 1))
    assert f.read_bytes() != was
    return p.evaluator(p.answers())


@case("packing: a header that names no system, no time and no file", 0, "1f8b08000000000002ff True")
def _(p):
    m = p.module()
    a = m.pack(b"loom" * 1000)
    return 0, "%s %s" % (a[:10].hex(), gzip.decompress(a) == b"loom" * 1000 and a == m.pack(b"loom" * 1000))


@case("a file too many in the folder itself", 2, "not in the list: records-today.jsonl.gz")
def _(p):
    (p.set / "records-today.jsonl.gz").write_bytes(b"")
    return p.evaluator(p.answers())


@case("a cut off README, or another program of the set", 2, "seal.py isn't the program")
def _(p):
    f = p.set / "seal.py"
    f.write_bytes(f.read_bytes() + b"\n")
    return p.run("check")


@case("two names that Windows takes for one, everything sealed again", 2, "small and capital letters")
def _(p):
    a, b = p.suite["expected"][0]["name"], p.suite["expected"][1]["name"]
    new = a.swapcase()
    (p.set / "documents" / (b + ".json")).unlink()
    (p.set / "documents" / (new + ".json")).write_bytes(b"{}\n")

    def change(rows):
        rows[1]["name"], rows[1]["document"] = new, p.module().sha(b"{}\n")
        return sorted(rows, key=lambda r: r["name"])
    p.rows(change)
    p.reseal(True)
    return p.evaluator(p.answers())


@case("a faithful program, but the seal is a trial", 3, "NOT BOUND: the seal is a trial")
def _(p):
    p.reseal(True, trial=True)
    return p.evaluator(p.answers())


@case("documents asked for with a star", 3, "NOT RUN")
def _(p):
    code, said = p.evaluator(p.answers(), names=["cut-*"])
    ran = int(re.search(r"(\d+) ran", said)[1])
    return code, said if ran == sum(r["name"].startswith("cut-") for r in p.suite["expected"]) else "%d ran" % ran


@case("compiled: refusals in other words are no failure", 3, "OTHER WORDS: 2 refusals of 1 documents")
def _(p):
    n = p.first("document error")
    return p.compiled(lambda name, got: {o: (2, b"", "reader: ValueError: other words") for o in got} if name == n else got)


@case("compiled: an accident inside the compiler is no refusal", 1, "it crashed, which is no refusal")
def _(p):
    n = p.first("document error")
    return p.compiled(lambda name, got: {o: (2, b"", "reader: TypeError: 'NoneType' object is not iterable") for o in got} if name == n else got)


@case("fresh names: every batch and every start with a letter is another one", 0, "0 names stay")
def _(p):
    fresh, stay, seen = p.module().renamed(p.suite)["documents"], 0, 0
    for n, raw in p.suite["documents"].items():
        try:
            was, now = json.loads(raw.decode("utf-8")), json.loads(fresh[n].decode("utf-8"))
        except ValueError:
            continue
        for m in ("batch", "start"):
            if isinstance(was.get(m), str) and any(c.isascii() and c.isalpha() for c in was[m]):
                seen, stay = seen + 1, stay + (was[m] == now[m])
    assert seen > 288, seen
    return stay, "%d names stay" % stay


def one(title):
    title, exit_code, says, f, linux = next(c for c in CASES if c[0] == title)
    if linux and not LINUX:
        return None, title, exit_code, "-", ""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        try:
            code, said = f(Place(folder))
        except Exception as e:
            code, said = "the case itself fails: %r" % e, ""
    return code == exit_code and says in said, title, exit_code, code, said


def main(argv):
    chosen = [c[0] for c in CASES if not argv or any(w in c[0] for w in argv)]
    bad = idle = 0
    with cf.ProcessPoolExecutor(min(os.cpu_count() or 1, 32)) as pool:      # processes, because a case redirects standard output
        for ok, title, want, code, said in pool.map(one, chosen):
            bad += ok is False
            idle += ok is None
            print("%-7s exit %s  %s" % ("NOT RUN" if ok is None else "ok" if ok else "WRONG", code, title))
            if ok is False:
                print("       expected exit %s; it said: %s" % (want, said[-400:]))
    print("%d cases, %d wrong, %d not run" % (len(chosen), bad, idle))
    return 1 if bad or not chosen else 3 if idle else 0


if __name__ == "__main__":
    if sys.stdout:
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace", newline="\n")
    sys.exit(main(sys.argv[1:]))
