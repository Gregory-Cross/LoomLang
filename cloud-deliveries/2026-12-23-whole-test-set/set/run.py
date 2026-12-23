"""Runs the tests of edition 3 against the reference evaluator or against compiled programs.

  python3 -I -B run.py evaluator PROGRAM DIGEST decided|today [--own-words] [renamed] [NAME...]
  python3 -I -B run.py compiled REPOSITORY DIGEST decided|today [renamed] [NAME...]
  python3 -I -B run.py digest PROGRAM|REPOSITORY
  python3 -I -B run.py show NAME decided|today ordinary|linked-exact
  python3 -I -B run.py check

-I: no file beside this one and no PYTHON... variable goes before Python's own.

PROGRAM has the command line of reference/ocaml. REPOSITORY is a tree with compiler/m2; its programs are built here with gcc (Linux only).
DIGEST is the SHA-256 that the build record names for the program or tree. With - in its place the run says that nothing binds the program.
--own-words: PROGRAM isn't the reference evaluator and refuses in words of its own. Each such refusal is printed under READ beside the stored
words, for a person to judge, and the run can't pass (exit 3 at best). Everything else is compared as without it. So is what the edition fixes in a
message: it must name the number of grounds, or the byte at which the reader refuses.
renamed: every document gets a fresh batch and start name, and its records are expected with them. A table of the stored answers fails then.
decided: the k-th value formed in a run is value k, no member `interned`, labels K0 and H0 only. today: the names before that decision.

Every answer is compared with the stored one, never with another run: the exit code, every byte of the records, and for a refusal that no record
came out, the number of grounds and the words of the refusal. Then the endings are counted and compared with the counts in set.json.

Exit 0 PASS: every document ran under both observers, all as expected, the program is the bound one, and the set stands beside the page and the
       descriptor that it was sealed for. PASS is the exit and the last line together. The last line says under which names, and whether renamed.
Exit 1 FAILED: something differs.
Exit 2 the set itself is damaged; nothing was run.
Exit 3 NOT A PASS: nothing differs, but some documents were NOT RUN, or the program, the page or the descriptor isn't bound."""
import collections, concurrent.futures as cf, gzip, hashlib, json, os, random, re, secrets, select, shutil, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEAL = "00a005aed1074574402c33cea5d996b0924fb840af548905d5748731014018bc"                    # SHA-256 of set.json, written by seal.py; a new seal is a new set and needs a review
OBSERVERS = ("ordinary", "linked-exact")
RULES = ("decided", "today")
SECONDS = 20
SCRIPT = b"#!"                                                # the digest of a script (also .bat, .cmd) doesn't bind the programs that it calls


getattr(sys, "set_int_max_str_digits", int)(0)                # a natural may have more digits than Python reads by itself; older ones have no limit


class Damaged(Exception):
    pass


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


# ---- the set, checked before anything runs

def load(here=HERE, seal=None):
    def need(ok, *what):
        if not ok:
            raise Damaged(" ".join(map(str, what)))

    def read(path):
        try:
            return path.read_bytes()
        except OSError as e:
            raise Damaged("%s can't be read: %s" % (path.name, e.strerror))

    def rows(raw):
        return [json.loads(line) for line in raw.decode("utf-8").split("\n") if line]

    top = read(here / "set.json")
    need(sha(top) == (seal or SEAL), "set.json isn't the one that run.py names" + (": its lines end with CR LF, as Git writes them with core.autocrlf" if b"\r\n" in top else ""))
    top, files = json.loads(top), {}
    for name, digest in top["files"].items():
        files[name] = read(here / name)
        need(sha(files[name]) == digest, name, "isn't the file that set.json names")
    for p in (here / "linux").iterdir():                      # gcc would take any other header there before its own
        need("linux/" + p.name in files, "not in the list: linux/" + p.name)
    placed = any((here.parent / name).exists() for name in top["edition"])
    for name, digest in top["edition"].items() if placed else ():
        need(sha(read(here.parent / name)) == digest, name, "isn't the one that the set was sealed for; see sentences.py, then seal again")
    expected = rows(files["expected.jsonl"])
    names = [r["name"] for r in expected]
    need(expected and len(expected) == top["documents"], len(expected), "documents in expected.jsonl,", top["documents"], "in set.json")
    need(len(set(names)) == len(names), "a name stands twice in expected.jsonl")
    there = {p.name for p in (here / "documents").iterdir()} if (here / "documents").is_dir() else set()
    listed = {n + ".json" for n in names}
    need(not listed - there, "missing:", *sorted(listed - there))
    need(not there - listed, "not in the list:", *sorted(there - listed))
    documents = {}
    for r in expected:
        raw = documents[r["name"]] = read(here / "documents" / (r["name"] + ".json"))
        need(sha(raw) == r["document"], r["name"], "isn't the document that was listed")
    need(len(set(documents.values())) == len(documents), "two documents are equal")
    records = {}
    for rule in RULES:
        packed = files["records-%s.jsonl.gz" % rule]
        for name, observer, text in rows(gzip.decompress(packed)):
            need((rule, name, observer) not in records, "two records for", rule, name, observer)
            records[rule, name, observer] = text.encode()
    wanted = set()
    for rule in RULES:
        counts = collections.Counter()
        for r in expected:
            need(set(r[rule]) == set(OBSERVERS), r["name"], "lacks an observer")
            for observer, e in r[rule].items():
                key = rule, r["name"], observer
                counts[e["ending"]] += 1
                if e["exit"] == 0:
                    wanted.add(key)
                    need(key in records and records[key] and sha(records[key]) == e["sha256"], "the stored record isn't the listed one:", *key)
                    need(ending(0, records[key], "") == e["ending"], "the stored record has another ending:", *key)
                    need(rule == "today" or b'"interned"' not in records[key], "a decided record has the member interned:", *key)
                else:
                    need(e["exit"] == 2 and e["words"], "neither a record nor a refusal is stored:", *key)
                    need(ending(2, b"", e["words"]) == e["ending"], "the stored words have another ending:", *key)
        need(dict(counts) == top["endings"][rule], "the endings of", rule, "aren't those in set.json")
    need(set(records) == wanted, "records without a listed run")
    sentences = rows(files["sentences.jsonl"])
    unknown = {n for s in sentences for n in (*s.get("tests", ()), *s.get("written", ()))} - set(names)
    need(not unknown, "sentences.jsonl names an unknown document:", *sorted(unknown))
    compiled = json.loads(files["compiled.json"])
    for table in ("not_run", "words"):
        need(set(compiled[table]) <= set(names), "compiled.json names an unknown document")
    for r in expected:
        for observer, words in compiled["words"].get(r["name"], {}).items():
            e = r["decided"][observer]
            need((words is None) == (e["exit"] == 0), "compiled.json has the wrong sort of answer for", r["name"], observer)
            need(words is None or grounds(words) == grounds(e["words"]), "compiled.json has another number of grounds for", r["name"], observer)
    return dict(expected=expected, documents=documents, records=records, compiled=compiled, sentences=sentences, top=top, placed=placed)


def renamed(suite):
    """The same set with other letters in every batch and start name, drawn anew for each run. A record has both names once in each line and nowhere
    else. The length stays, since some refusals name a byte of the document."""
    letters = random.SystemRandom().sample("abcdefghijklmnopqrstuvwxyz", 26)
    a, b = "".join(letters), "".join(letters[1:] + letters[:1])      # one round through all letters, so none stays
    other = str.maketrans(a + a.upper(), b + b.upper())
    documents, records = dict(suite["documents"]), dict(suite["records"])
    for name, raw in suite["documents"].items():
        try:
            d = json.loads(raw.decode("utf-8"))
        except ValueError:                                    # the reader refuses it; there is no record to rename
            continue
        for member in ("batch", "start"):
            if not isinstance(d.get(member), str):
                continue
            old, new = (('"%s":"%s"' % (member, s)).encode() for s in (d[member], d[member].translate(other)))
            documents[name] = documents[name].replace(old, new)
            for key in [k for k in records if k[1] == name]:
                if raw.count(old) != 1 or any(line.count(old) != 1 for line in records[key].splitlines()):
                    raise Damaged("%s can't be renamed: %s in a record" % (name, member))
                records[key] = records[key].replace(old, new)
    return dict(suite, documents=documents, records=records)


# ---- what an answer is

def grounds(message):
    found = re.search(r"\bhas (\d+) pre-entry faults\b", message)
    return int(found[1]) if found else None


def ending(code, out, message):
    """The kind of ending, read from the answer alone."""
    if code == 0:
        try:
            last = json.loads(out.decode("utf-8").rstrip("\n").split("\n")[-1])
            if last["kind"] == "pre-entry":
                return "report"
            p = last["projection"]
            if "result" in p:
                return "return"
            if "failure" in p:
                return "failure"
            if "axis" in p["stop"]:
                return "cut " + p["stop"]["axis"]
            events = [json.loads(line) for line in out.decode("utf-8").split("\n") if '"kind":"private-event"' in line]
            return "stop " + events[-1]["terminal"]["stop"]["after"]
        except (ValueError, KeyError, IndexError, TypeError, RecursionError):
            return "no whole record"
    if code == 2:
        n = grounds(message)
        return "%d grounds" % n if n else "analysis as operand" if "analysis as a live primitive operand" in message else "document error"
    return "exit %s" % code


def place(want, got):
    """The first place where two records differ, in words."""
    if got.replace(b"\r\n", b"\n") == want:
        return "only the ends of lines differ: CR LF instead of LF alone"
    a, b = want.decode("utf-8").split("\n"), got.decode("utf-8", "replace").split("\n")
    for n, (x, y) in enumerate(zip(a, b), 1):
        if x == y:
            continue
        if not x or not y:
            break
        try:
            x, y = json.loads(x), json.loads(y)
        except ValueError:
            return "line %d isn't a whole record" % n

        def go(p, q, way):
            if type(p) is type(q) is dict:
                for k in sorted(p.keys() | q.keys()):
                    if k not in p:
                        return "%s/%s is too much" % (way, k)
                    if k not in q:
                        return "%s/%s is missing" % (way, k)
                    if p[k] != q[k]:
                        return go(p[k], q[k], way + "/" + k)
            if type(p) is type(q) is list and len(p) == len(q):
                for i, (r, s) in enumerate(zip(p, q)):
                    if r != s:
                        return go(r, s, "%s/%d" % (way, i))
            return "%s: expected %s, found %s" % (way, json.dumps(p, ensure_ascii=False)[:80], json.dumps(q, ensure_ascii=False)[:80])
        where = x.get("event", x.get("transition", x.get("kind")))
        return "line %d (%s at %s): %s" % (n, where, x.get("site", "-"), go(x, y, "") if x != y else "the order or the writing of the members")
    return "%d lines expected, %d found" % (len(a) - 1, len(b) - 1)


def stack_guard(out):
    """Did a compiled program stop for its stack? Its limit is no part of the edition, and such a run never counts as agreement (E3-g)."""
    return out.rstrip(b"\n").split(b"\n")[-1].count(b'"stop":{"cause":"stack guard"}') == 1


def before_the_stop(want, stored, answer, due):
    """None, or what is wrong with a run that stopped for its stack: the `due` lines before the stopped event must be the stored ones."""
    code, out, message = answer
    if want["exit"] != 0 or not stack_guard(out):
        return "only one observer stopped for its stack"
    lines = out.split(b"\n")
    n = next((i for i, line in enumerate(lines) if b'"phase":"HostStop"' in line), 0)
    if code != 0 or message or n != due or len(lines) != n + 3:
        return "it stopped for its stack after %d lines, exit %s; compiled.json says after %s: %s" % (n, code, due, message[:200])
    same = stored.split(b"\n")[:n]
    return None if n and lines[:n] == same else "before the stack ended: " + place(b"\n".join(same) + b"\n", b"\n".join(lines[:n]) + b"\n")


def other_words(words, message):
    """None, or what the edition itself finds wrong with a refusal in other words. The rest of the message is for a person to read."""
    if not message:
        return "refused without a word"
    if re.search(r"(?m)^(Fatal error: exception |Traceback \(most recent call last\)|panic: )", message):
        return "it crashed, which is no refusal: %s" % message[:200]      # OCaml and Go end so with exit 2
    if grounds(message) not in (None, grounds(words)):
        return "refused with another number of grounds: expected %r, found %r" % (words[:200], message[:200])
    fixed = re.search(r"\bhas (\d+) pre-entry faults\b|\bat byte (\d+)\b", words)
    number = fixed and (fixed[1] or fixed[2])
    if number and number not in re.findall(r"\d+", message):
        return "the refusal must name the number %s: expected %r, found %r" % (number, words[:200], message[:200])
    return None


def judge(want, stored, answer, words, read=None):
    """None, or in words what is wrong with this answer. With a list `read`, a refusal in other words is no fault but goes into the list."""
    code, out, message = answer
    if code != want["exit"]:
        if want["exit"] == 0:
            return "exit %s instead of a record: %s" % (code, message[:200])
        return "accepted, though it must be refused" if code == 0 else "exit %s instead of a refusal: %s" % (code, message[:200])
    if code == 0:
        if not out:
            return "exit 0, but nothing was printed"
        if message:
            return "a record, but words besides: %s" % message[:200]
        try:
            return None if out == stored else place(stored, out)
        except RecursionError:
            return "it nests deeper than any record"
    if out:
        return "refused, but %d bytes of records came out" % len(out)
    if read is not None and message != words:
        wrong = other_words(words, message)
        if not wrong:
            read.append(message)
        return wrong
    if ending(code, out, message) != want["ending"] and words == want["words"]:
        return "%s expected, %s found: %s" % (want["ending"], ending(code, out, message), message[:200])
    if message != words:
        return "refused for another reason: expected %r, found %r" % (words[:200], message[:200])
    return None


# ---- the two sides; each gives (exit, standard output, message)

def ask_evaluator(program, raw, observer):
    try:
        d = json.loads(raw)
        key = "%s/%s" % (d["batch"], d["start"])
        key.encode()
    except (ValueError, KeyError, TypeError):                 # UnicodeEncodeError is a ValueError
        key = "x/x"
    try:
        env = {k: v for k, v in os.environ.items() if k.upper() == "SYSTEMROOT"}      # nothing from outside may steer the program, nor a file where the caller stands
        p = subprocess.run([program, key, observer, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=SECONDS, env=env, cwd=os.path.abspath(os.sep))
    except subprocess.TimeoutExpired:
        return "none", b"", "no answer in %d s" % SECONDS
    except OSError as e:
        return "none", b"", "it doesn't start: %s" % e.strerror
    return p.returncode, p.stdout, p.stderr.decode("utf-8", "replace").strip()


class Compiled:
    """Builds with the emitter, the bundle and the C text of the tree as they are. Only the compiler (this machine's gcc), two header stand-ins
    (linux/) and the start of the child are replaced. A trial build: it makes no claim about the pinned one."""
    def __init__(self, tree, folder):
        m2 = Path(tree).resolve() / "compiler/m2"
        sys.pycache_prefix = str(Path(folder) / "pycache")     # compiled leftovers in the tree are neither in its digest nor used
        sys.path[:0] = [str(m2 / "development"), str(m2 / "machine")]
        import a1_emit, a1_offer
        a1_offer.pinned = lambda: True
        a1_offer.TOOLS = ((Path(shutil.which("gcc") or "/no/gcc"), None),)
        a1_offer.FLAGS = (*a1_offer.FLAGS, "-isystem", str(HERE / "linux"))
        self.emit, self.build = a1_emit, a1_offer.workshop(Path(folder))[0]

    def answers(self, name, raw):
        """An answer for each observer; or "rules": nothing could be run; or ("frames", answers): the stack ended before the run did."""
        def refused(e):
            return {o: (2, b"", "reader: %s: %s" % (type(e).__name__, e)) for o in OBSERVERS}
        try:
            d = json.loads(raw)
        except ValueError as e:
            return refused(e)
        try:
            program = self.build(name, d, "production", [])
        except SystemExit as e:
            return {o: ("none", b"", "it doesn't compile: %s" % str(e)[-300:]) for o in OBSERVERS}
        except Exception as e:
            if "rules not supported" not in str(e):
                return refused(e)
            try:                                              # the document may be refused before its rules matter
                for o in OBSERVERS:
                    self.emit.prepare(raw, o)
            except (Exception, SystemExit) as x:
                if "rules not supported" not in str(x):
                    return refused(x)
            return "rules"
        got = {}
        for o in OBSERVERS:
            try:
                wire = self.emit.prepare(raw, o)[1]
            except (Exception, SystemExit) as e:
                got[o] = refused(e)[o]
                continue
            got[o] = self.child(program, wire)
        return ("frames", got) if any(stack_guard(out) for _, out, _ in got.values()) else got

    @staticmethod
    def child(program, wire):
        r1, w1 = os.pipe()
        r2, w2 = os.pipe()
        env = dict(LOOM_M1_READY=str(w1), LOOM_M2_LIVE=str(w2), LOOM_M2_CHALLENGE=secrets.token_hex(16))
        with subprocess.Popen([str(program)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, pass_fds=(w1, w2)) as p:
            os.close(w1)
            os.close(w2)
            with os.fdopen(r1, "rb") as f:
                late = not select.select([f], [], [], SECONDS)[0]      # it never said that it is ready
                if late:
                    p.kill()
                f.read(2)
            try:
                out, err = p.communicate(wire, timeout=SECONDS)
            except subprocess.TimeoutExpired:
                p.kill()
                out, err = p.communicate()
                late = True
            except BrokenPipeError:
                p.wait()
                out, err = b"", b"it closed its input"
            with os.fdopen(r2, "rb") as f:
                live = f.read()
        if late:
            return "none", out, "no answer in %d s" % SECONDS
        if p.returncode == 0:
            try:
                n = json.loads(live)
                sound = n["blocks_allocated"] == n["blocks_freed"] and n["owners_acquired"] == n["owners_released"] and n["evidence"] == "ok"
            except (ValueError, KeyError, TypeError):
                sound = False
            if not sound:
                return "none", out, "the live record doesn't close"
        return p.returncode, out, err.decode("utf-8", "replace").strip()


def digest(kind, path):
    path = Path(path).resolve()
    if kind == "evaluator":
        return sha(path.read_bytes())
    m2 = path / "compiler/m2"
    every = [p for f in ("development", "integration", "machine", "runtime") for p in (m2 / f).rglob("*") if "__pycache__" not in p.parts]
    linked = [p for p in every if p.is_symlink() and p.is_dir()]
    if linked:
        raise OSError(2, "%s is a linked folder, which no digest covers" % linked[0].relative_to(m2))
    names = sorted(p.relative_to(m2).as_posix() for p in every if p.is_file())
    names += sorted(p.relative_to(m2).as_posix() for p in (m2 / "editions").glob("*/*.json") if p.name in ("descriptor.json", "checks.json"))      # the emitter reads both
    if not names:
        raise OSError(2, "no compiler/m2 there")
    return sha("".join("%s %s\n" % (sha((m2 / n).read_bytes()), n) for n in names).encode())


# ---- the run

def compare(suite, kind, answers, rule, names=(), read=None):
    """answers(name, document without its last LF) -> {observer: answer} or a string. Returns failures, the not run, and the counts of endings.
    A dict `read` gets the refusals in other words: (name, observer) -> message."""
    rows = [r for r in suite["expected"] if not names or r["name"] in names]
    allowed = suite["compiled"]["not_run"] if kind == "compiled" else {}
    pinned = suite["compiled"]["words"] if kind == "compiled" else {}

    def one(r):
        raw = suite["documents"][r["name"]]
        got = answers(r["name"], raw[:-1] if raw.endswith(b"\n") else raw)
        if isinstance(got, (str, tuple)):
            why, (reason, partly) = allowed.get(r["name"]), (got, {}) if isinstance(got, str) else got
            wrong = [] if why and why["kind"] == reason else [("both", "NOT RUN (%s), but the list of what can't run doesn't say so" % reason)]
            if why and reason == "frames" and set(partly) != set(OBSERVERS):
                wrong.append(("both", "an observer has no answer"))
            for o, answer in partly.items():
                said = before_the_stop(r[rule][o], suite["records"].get((rule, r["name"], o)), answer, (why or {}).get("lines"))
                if said:
                    wrong.append((o, said))
            return r, None, wrong, why
        bad = []
        if set(got) != set(OBSERVERS):
            return r, got, [("both", "an observer has no answer")], None
        if r["name"] in allowed:
            bad.append(("both", "it ran, but compiled.json lists it as not run; correct the list"))
        for o in OBSERVERS:
            want, words = r[rule][o], r[rule][o].get("words")
            if r["name"] in pinned:
                words = pinned[r["name"]][o]
                if words and want["exit"] == 0:                     # compiled programs refuse the other labels already
                    want = r["decided"][o]
            own = None if read is None else []
            wrong = judge(want, suite["records"].get((rule, r["name"], o)), got[o], words, own)
            if own:
                read[r["name"], o] = own[0]
            if wrong:
                bad.append((o, wrong))
        return r, got, bad, None

    with cf.ThreadPoolExecutor(os.cpu_count() or 1) as pool:
        done = list(pool.map(one, rows))
    failed = [(r, bad) for r, _, bad, _ in done if bad]
    idle = [(r["name"], why) for r, got, bad, why in done if got is None and not bad]
    found, due = collections.Counter(), collections.Counter()
    for r, got, bad, why in done:
        if got is None:
            continue
        for o in OBSERVERS:
            e = r[rule][o]
            if r["name"] in pinned and pinned[r["name"]][o] and e["exit"] == 0:
                e = r["decided"][o]
            due[e["ending"]] += 1
            a = got.get(o)
            refused_alike = a and r["name"] in pinned and a[0] == 2 and a[2] == pinned[r["name"]][o]
            found[e["ending"] if refused_alike or (r["name"], o) in (read or {}) else ending(*a) if a else "no answer"] += 1
    return failed, idle, found, due, sum(got is not None for _, got, _, _ in done), len(suite["expected"]) - len(rows)


def print_read(suite, rule, read, tests):
    """The refusals in other words, each beside the stored one, and the words that answer for several different refusals."""
    rows, several = {r["name"]: r[rule] for r in suite["expected"]}, collections.defaultdict(set)
    for name in sorted({n for n, _ in read}):
        shown = collections.defaultdict(list)
        for o in OBSERVERS:
            if (name, o) in read:
                shown[rows[name][o]["words"], read[name, o]].append(o)
        for (stored, message), observers in shown.items():
            several[message].add(stored)
            print("READ %s, %s\n    stored: %s\n    found:  %s" % (name, " and ".join(observers), stored, message))
        for s in tests[name][:3]:
            print("    it tests %s: %s" % (s["section"], s["words"][:160]))
    for message, stored in several.items():
        if len(stored) > 1:
            print("READ: the same words answer for %d different refusals: %s" % (len(stored), message[:200]))
    print("READ: %d refusals of %d documents came in other words; nothing here has judged their reasons" % (len(read), len({n for n, _ in read})))


def main(argv):
    own_words = argv[:1] == ["evaluator"] and "--own-words" in argv
    if own_words:
        argv = [a for a in argv if a != "--own-words"]
    if argv == ["check"]:
        suite = load()
        print("the set is whole: %d documents, sealed %s, %s" % (len(suite["expected"]), SEAL[:16], "beside its page and descriptor" if suite["placed"] else "but its page and descriptor aren't one folder up"))
        print("SHA-256 of this run.py, which binds all of it: %s" % sha(Path(__file__).read_bytes()))
        return 0
    if len(argv) == 2 and argv[0] == "digest":
        print(digest("compiled" if Path(argv[1]).is_dir() else "evaluator", argv[1]))
        return 0
    if len(argv) == 4 and argv[0] == "show":
        suite, (_, name, rule, observer) = load(), argv
        row = next((r for r in suite["expected"] if r["name"] == name), None)
        if not row or rule not in RULES or observer not in OBSERVERS:
            raise SystemExit("no such document, rule or observer")
        sys.stdout.write(suite["records"].get((rule, name, observer), (row[rule][observer].get("words") or "").encode() + b"\n").decode())
        return 0
    if len(argv) < 4 or argv[0] not in ("evaluator", "compiled") or argv[3] not in RULES:
        raise SystemExit(__doc__ or "wrong command; see README.md")      # python -OO has no __doc__, and None would be exit 0
    kind, program, bound, rule, *names = argv
    suite, began = load(), time.time()
    fresh = names[:1] == ["renamed"]
    if fresh:
        suite, names = renamed(suite), names[1:]
    unknown = set(names) - {r["name"] for r in suite["expected"]}
    if unknown or len(set(names)) != len(names):
        raise SystemExit("asked for twice or not in the set: " + " ".join(sorted(unknown) or names))
    try:
        actual = digest(kind, program)
    except OSError as e:
        print("FAILED: %s: %s" % (program, e.strerror))
        return 1
    if bound != "-" and bound.lower() != actual:
        print("FAILED: this isn't the bound program. Bound: %s, found: %s. Nothing was run." % (bound, actual))
        return 1
    if kind == "compiled":
        if not shutil.which("gcc"):
            print("FAILED: there is no gcc in the path. Nothing was run.")
            return 1
        for name, sealed in suite["top"]["edition"].items():
            own = Path(program) / "compiler/m2/editions/E3" / name
            if own.exists() and sha(own.read_bytes()) != sealed:
                print("FAILED: the tree has another %s than the one that the set was sealed for" % name)
                return 1
    with tempfile.TemporaryDirectory() as folder:
        if kind == "compiled":
            try:
                answers = Compiled(program, folder).answers
            except SystemExit as e:                           # the tree's own code runs in this process; its exit 0 would look like PASS
                print("FAILED: the tree ends the runner: %s" % e)
                return 1
        else:
            program = str(Path(program).resolve())

            def answers(name, raw):
                return {o: ask_evaluator(program, raw, o) for o in OBSERVERS}
        read = {} if own_words else None
        failed, idle, found, due, ran, unasked = compare(suite, kind, answers, rule, names, read)
    if digest(kind, program) != actual:
        print("FAILED: the program was changed while it ran")
        return 1
    tests = collections.defaultdict(list)
    for s in suite["sentences"]:
        for n in s.get("tests", ()):
            tests[n].append(s)
    for r, bad in failed:
        for o, wrong in bad:
            print("FAILED %s, %s\n    %s" % (r["name"], o, wrong))
        for s in tests[r["name"]][:3]:
            print("    it tests %s: %s" % (s["section"], s["words"][:160]))
    if read:
        print_read(suite, rule, read, tests)
    print("ending                 expected   found")
    for k in sorted(due | found):
        print("%-22s %8d %7d%s" % (k, due[k], found[k], "" if due[k] == found[k] else "   DIFFERENT"))
    for name, why in idle:
        print("NOT RUN %s: %s" % (name, why["reason"]))
    if unasked:
        print("NOT RUN: %d documents of the set that weren't asked for" % unasked)
    if bound == "-":
        print("NOT BOUND: no digest was given for the program")
    script = kind == "evaluator" and (Path(program).read_bytes().startswith(SCRIPT) or program.lower().endswith((".bat", ".cmd")))
    if script:
        print("NOT BOUND: the program is a script, and its digest doesn't bind what it calls")
    if not suite["placed"]:
        print("NOT BOUND: EDITION.md and descriptor.json aren't one folder up, so nobody knows which page this set tests")
    if kind == "compiled":
        print("%d documents are refused in words of the compiler's own, which compiled.json lists" % sum(any(w.values()) for w in suite["compiled"]["words"].values()))
        print("NOT BOUND: built with %s" % shutil.which("gcc"))
    print("set %s, program %s" % (SEAL, actual))
    print("run.py %s, Python %s" % (sha(Path(__file__).read_bytes()), sys.version.split()[0]))
    print("%s, names %s%s: %d documents in the set, %d ran under both observers, %d failed, %d not run; %.0f s" % (kind, rule, ", renamed" if fresh else "", len(suite["expected"]), ran, len(failed), len(idle) + unasked, time.time() - began))
    if failed or found != due:
        print("FAILED")
        return 1
    if own_words:
        print("NOT A PASS: nothing that a program can compare differs, but a person must judge what stands under READ above")
        return 3
    if idle or unasked or bound == "-" or script or not suite["placed"] or ran != len(suite["expected"]):
        print("NOT A PASS: nothing that ran differs, but see NOT RUN and NOT BOUND above")
        return 3
    print("PASS, names %s%s" % (rule, ", renamed" if fresh else ""))
    return 0


if __name__ == "__main__":
    if sys.stdout:                                            # a page and a record have letters that not every console can write
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace", newline="\n")
    try:
        sys.exit(main(sys.argv[1:]))
    except Damaged as e:
        print("DAMAGED SET, nothing was run: %s" % e)
        sys.exit(2)
