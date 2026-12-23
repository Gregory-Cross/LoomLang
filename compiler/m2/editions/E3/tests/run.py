"""Runs the tests of edition 3 against an evaluator or against compiled programs.

  python3 -I -B run.py evaluator PROGRAM DIGEST [--own-words] [--probe] [renamed] [NAME...]
  python3 -I -B run.py compiled REPOSITORY DIGEST [--own-words] [renamed] [NAME...]
  python3 -I -B run.py digest PROGRAM|REPOSITORY
  python3 -I -B run.py show NAME ordinary|linked-exact
  python3 -I -B run.py check

-I: no file beside this one and no PYTHON... variable goes before Python's own.

PROGRAM has the command line of reference/ocaml. REPOSITORY is a tree with compiler/m2; its programs are built here with gcc (Linux only).
DIGEST is the SHA-256 that the build record names for the program or tree. With - in its place the run says that nothing binds the program.
The words of a refusal aren't fixed by the edition (E3-d), so other words than the stored ones are no fault. What counts: exit 2, no record, some
word, and the kind of ending. For several grounds the message must name their number, and for a document that the reader refuses the byte.
--own-words: prints each refusal in other words beside the stored one, for a person who wants to compare the reasons. It changes no verdict.
--probe: PROGRAM is the probe image of the reference evaluator, which writes a line on standard error for each of its steps. They are checked for their
run, their numbers and their closing count, and taken off; what remains is judged as without it. What the steps say isn't judged. It ends with PASS, probe.
renamed: every document gets a fresh batch and start name, and its records are expected with them. A table of the stored answers fails then.
NAME may have * and ? in it, as in "cut-*".

Every answer is compared with the stored one, never with another run: the exit code, every byte of the records, and for a refusal that no record
came out and that it is of the same kind. Then the endings are counted and compared with the counts in set.json.

Exit 0 PASS: every document ran under both observers, all as expected, the program is the bound one, and the set stands beside the page and the
descriptor that it was sealed for, by a final seal. Exit 1 FAILED. Exit 2 DAMAGED SET: nothing was run. Exit 3 NOT A PASS: nothing that ran differs,
but something wasn't run, or isn't bound, or the seal is a trial."""
import collections, concurrent.futures as cf, contextlib, ctypes, fnmatch, gzip, hashlib, json, os, random, re, secrets, shutil, signal, subprocess, sys, tempfile, threading, time, zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEAL = "ac52687f0596ff4e346a888ec97de81432be35d89b38496a5ad7ef25090803ee"                    # SHA-256 of set.json, written by seal.py; a new seal is a new set and needs a review
LINE = re.compile(rb'(?m)^SEAL = "([^"\r\n]*)"')
OBSERVERS = ("ordinary", "linked-exact")
DATA = ("compiled.json", "expected.jsonl", "linux/io.h", "linux/windows.h", "open.json", "records.jsonl", "sentences.jsonl")      # records.jsonl is kept packed
TOOLS = ("README.md", "cases.py", "run.py", "seal.py", "sentences.py")
SECONDS = 20                                                  # for one answer, from the start of the program until all its output has ended
LIMIT = 8_000_000                                             # bytes of one output; the longest stored record has about 371,000
LATE = 10                                                     # after so many answers that never came nothing more is asked
SCRIPT = b"#!"                                                # the digest of a script (also .bat, .cmd) doesn't bind the programs that it calls
LEAD = ()                                                     # only cases.py sets this: what starts its players, which are Python programs


getattr(sys, "set_int_max_str_digits", int)(0)                # a natural may have more digits than Python reads by itself; older ones have no limit


class Damaged(Exception):
    pass


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def strict(text):
    """JSON in which no object has a member twice: of two, Python would silently take the last."""
    def once(pairs):
        d = dict(pairs)
        if len(d) != len(pairs):
            raise ValueError("a member stands twice")
        return d
    return json.loads(text, object_pairs_hook=once)


def pack(raw):
    """Gzip with a header written here. Python's own differs between systems (it names the system) and between versions."""
    z = zlib.compressobj(9, zlib.DEFLATED, -15, 8)
    return b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x02\xff" + z.compress(raw) + z.flush() + (zlib.crc32(raw) & 0xffffffff).to_bytes(4, "little") + (len(raw) & 0xffffffff).to_bytes(4, "little")


def due_words(e):
    """The words of a refusal that the reference evaluator of main must give. Where main changed only the wording, the row keeps the old words too."""
    return e.get("words_on_main", e.get("words"))


def flagged(x, user=False):
    """Has an object in x a member `interned`? In choices and head_coverage the members are names that a user chose; there it may stand."""
    if type(x) is dict:
        return not user and "interned" in x or any(flagged(v, k in ("choices", "head_coverage") and not user) for k, v in x.items())
    return type(x) is list and any(map(flagged, x))


# ---- the set, checked before anything runs

def load(here=HERE, seal=None):
    try:
        return checked(Path(here), seal or SEAL)
    except (KeyError, TypeError, ValueError, AttributeError, IndexError, RecursionError, OSError) as e:
        raise Damaged("a row or a file lacks something or has the wrong form: %r" % e)


def checked(here, seal):
    def need(ok, *what):
        if not ok:
            raise Damaged(" ".join(map(str, what)))

    def read(path):
        try:
            return path.read_bytes()
        except OSError as e:
            raise Damaged("%s can't be read: %s" % (path.name, e.strerror))

    def rows(raw):
        need(raw.endswith(b"\n"), "a list breaks off in the middle of a line")
        return [strict(line) for line in raw.decode("utf-8").split("\n")[:-1]]

    top = read(here / "set.json")
    need(sha(top) == seal, "set.json isn't the one that run.py names" + (": its lines end with CR LF, as Git writes them with core.autocrlf" if b"\r\n" in top else ""))
    top, files = strict(top), {}
    need(sorted(top) == sorted(("why", "before", "trial", "page_commit", "edition", "documents", "endings", "files", "tools")), "set.json has other members than it must have")
    need(type(top["trial"]) is bool, "set.json doesn't say whether its seal is a trial")
    need(sorted(top["files"]) == sorted(DATA) and sorted(top["tools"]) == sorted(TOOLS) and sorted(top["edition"]) == ["EDITION.md", "descriptor.json"], "set.json doesn't name every file")
    due = {"set.json", "documents", "linux", "records.jsonl.gz", *TOOLS, *(n for n in DATA if "/" not in n and n != "records.jsonl")}
    extra = {p.name for p in here.iterdir()} - due - {"__pycache__"}
    need(not extra, "not in the list:", *sorted(extra))
    for name, digest in top["files"].items():
        if name == "records.jsonl":
            packed = read(here / "records.jsonl.gz")
            try:                                              # bound by what is in it; another zlib may pack the same otherwise
                files[name] = gzip.decompress(packed)
            except (OSError, EOFError, zlib.error) as e:
                raise Damaged("records.jsonl.gz can't be unpacked: %s" % e)
        else:
            files[name] = read(here / name)
        need(sha(files[name]) == digest, name, "isn't the file that set.json names")
    for name, digest in top["tools"].items():
        need(sha(LINE.sub(b'SEAL = ""', read(here / name))) == digest, name, "isn't the program or text that set.json names")
    for p in (here / "linux").iterdir():                      # gcc would take any other header there before its own
        need("linux/" + p.name in files, "not in the list: linux/" + p.name)
    placed = any((here.parent / name).exists() for name in top["edition"])
    for name, digest in top["edition"].items() if placed else ():
        need(sha(read(here.parent / name)) == digest, name, "isn't the one that the set was sealed for; see sentences.py, then seal again")
    expected = rows(files["expected.jsonl"])
    names = [r["name"] for r in expected]
    need(expected and len(expected) == top["documents"], len(expected), "documents in expected.jsonl,", top["documents"], "in set.json")
    need(names == sorted(set(names)), "the names in expected.jsonl aren't in their order, or one stands twice")
    need(len({n.lower() for n in names}) == len(names), "two names differ only in small and capital letters, which Windows takes for one")
    for n in names:
        need(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9@-]{0,99}", n) and not re.fullmatch(r"(?i)con|prn|aux|nul|com\d|lpt\d", n), "no name for a file on every system:", n)
    there = {p.name for p in (here / "documents").iterdir()} if (here / "documents").is_dir() else set()
    listed = {n + ".json" for n in names}
    need(not listed - there, "missing:", *sorted(listed - there))
    need(not there - listed, "not in the list:", *sorted(there - listed))
    documents = {}
    for r in expected:
        raw = documents[r["name"]] = read(here / "documents" / (r["name"] + ".json"))
        need(sha(raw) == r["document"], r["name"], "isn't the document that was listed")
        need(raw.endswith(b"\n"), r["name"], "has no LF at its end")
        need(r["source"] and r["checked"], r["name"], "doesn't say who made it and who checked it")
    need(len(set(documents.values())) == len(documents), "two documents are equal")
    records = {}
    for name, observer, text in rows(files["records.jsonl"]):
        need((name, observer) not in records, "two records for", name, observer)
        records[name, observer] = text.encode()
    wanted, counts = [], collections.Counter()
    for r in expected:
        need(list(r["answers"]) == list(OBSERVERS), r["name"], "lacks an observer")
        for observer, e in r["answers"].items():
            key = r["name"], observer
            counts[e["ending"]] += 1
            if e["exit"] == 0:
                wanted.append(key)
                need(key in records and records[key] and sha(records[key]) == e["sha256"], "the stored record isn't the listed one:", *key)
                need(ending(0, records[key], "") == e["ending"], "the stored record has another ending:", *key)
                need(records[key].endswith(b"\n"), "the stored record breaks off:", *key)
                start = json.loads(documents[r["name"]])
                for line in records[key].decode().split("\n")[:-1]:
                    line, may = json.loads(line), '"interned"' in line
                    need((line["batch"], line["start"], line["observer"]) == (start["batch"], start["start"], observer), "a line of the record belongs to another run:", *key)
                    need(not may or not flagged(line), "a record has the member interned:", *key)
            else:
                need(e["exit"] == 2 and e["words"] and due_words(e), "neither a record nor a refusal is stored:", *key)
                need(ending(2, b"", e["words"]) == ending(2, b"", due_words(e)) == e["ending"], "the stored words have another ending:", *key)
    need(dict(counts) == top["endings"], "the endings aren't those in set.json")
    need(list(records) == wanted, "records without a listed run, or not in their order")
    sentences = rows(files["sentences.jsonl"])
    unknown = {n for s in sentences for n in (*s.get("tests", ()), *s.get("written", ()))} - set(names)
    need(not unknown, "sentences.jsonl names an unknown document:", *sorted(unknown))
    compiled = strict(files["compiled.json"])
    for table in ("not_run", "words"):
        need(set(compiled[table]) <= set(names), "compiled.json names an unknown document")
    for r in expected:
        if r["name"] in compiled["words"]:
            need(set(compiled["words"][r["name"]]) == set(OBSERVERS) and r["name"] not in compiled["not_run"], "compiled.json lacks an observer or lists a document twice:", r["name"])
        for observer, words in compiled["words"].get(r["name"], {}).items():
            e = r["answers"][observer]
            need((words is None) == (e["exit"] == 0) and words != "", "compiled.json has the wrong sort of answer for", r["name"], observer)
            need(words is None or grounds(words) == grounds(due_words(e)), "compiled.json has another number of grounds for", r["name"], observer)
    points = strict(files["open.json"])
    need(top["trial"] or points == [], "a final seal, but open.json still lists a point")
    return dict(expected=expected, documents=documents, records=records, compiled=compiled, sentences=sentences, top=top, placed=placed, open=points)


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
            for key in [(name, o) for o in OBSERVERS if (name, o) in records]:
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
    """None, or what is wrong with a run that stopped for its stack: all lines before the stopped event must be the stored ones, and at least `due` of them."""
    code, out, message = answer
    if want["exit"] != 0 or not stack_guard(out):
        return "only one observer stopped for its stack"
    lines = out.split(b"\n")
    n = next((i for i, line in enumerate(lines) if b'"phase":"HostStop"' in line), 0)
    if code != 0 or message or due is None or n < due or len(lines) != n + 3:      # later is no fault: the room for calls is no rule of the edition (E3-g)
        return "it stopped for its stack after %d lines, exit %s; compiled.json says not before %s: %s" % (n, code, due, message[:200])
    same = stored.split(b"\n")[:n]
    return None if n and lines[:n] == same else "before the stack ended: " + place(b"\n".join(same) + b"\n", b"\n".join(lines[:n]) + b"\n")


CRASH = re.compile(r"(?m)^(Fatal error: exception |Traceback \(most recent call last\)|panic: |fatal error: |runtime: |reader: (?:Attribute|Type|Key|Index|Name|Recursion|Assertion|ZeroDivision)\w*Error\b)")


def other_words(want, words, message):
    """None, or what is wrong with a refusal in other words than the stored ones. The edition fixes no words (E3-d), only what is tested here."""
    if not message.strip():
        return "refused without a word"
    if CRASH.search(message):                                 # OCaml and Go end so with exit 2; the last form is an accident inside the compiler
        return "it crashed, which is no refusal: %s" % message[:200]
    if ending(2, b"", message) not in (want["ending"], "document error"):      # words that nobody here knows count as a document error
        return "%s expected, %s found: %s" % (want["ending"], ending(2, b"", message), message[:200])
    fixed = re.search(r"\bhas (\d+) pre-entry faults\b|\bat byte (\d+)\b", words)
    number = fixed and (fixed[1] or fixed[2])
    if number and number not in re.findall(r"(?<![\w.])\d+(?!\w)", message):
        return "the refusal must name the number %s: expected %r, found %r" % (number, words[:200], message[:200])
    return None


def judge(want, stored, answer, words, read):
    """None, or in words what is wrong with this answer. A right refusal in other words than the stored ones goes into the list `read`."""
    code, out, message = answer
    if code != want["exit"]:
        if want["exit"] == 0:
            return "exit %s instead of a record: %s" % (code, message[:200])
        return "accepted, though it must be refused" if code == 0 else "exit %s instead of a refusal: %s" % (code, message[:200])
    if code == 0:
        if not out:
            return "exit 0, but nothing was printed"
        if message:
            return "a record, but words besides: %r" % message[:200]
        try:
            return None if out == stored else place(stored, out)
        except RecursionError:
            return "it nests deeper than any record"
    if out:
        return "refused, but %d bytes of records came out" % len(out)
    if message == words:
        return None
    wrong = other_words(want, words, message)
    if not wrong:
        read.append(message)
    return wrong


# ---- the two sides; each gives (exit, standard output, message)

RUNNING = set()                                               # the programs that are being asked just now


def boxed(p):
    """Windows: puts a program that was started suspended into a job object of its own and lets it run. What it starts is in the job too, and all of it ends
    with the job: when the program has answered, when it is stopped, and when this runner is ended from outside, since Windows then closes the job."""
    kernel, handle = ctypes.WinDLL("kernel32", use_last_error=True), ctypes.c_void_p
    kernel.CreateJobObjectW.restype = handle
    kernel.CreateJobObjectW.argtypes = [handle, handle]
    kernel.SetInformationJobObject.argtypes = [handle, ctypes.c_int, handle, ctypes.c_uint32]
    kernel.AssignProcessToJobObject.argtypes = [handle, handle]
    limits = (ctypes.c_uint64 * 18)()                         # JOBOBJECT_EXTENDED_LIMIT_INFORMATION of 64 bits: 144 bytes, its flags at byte 16
    limits[2] = 0x2000                                        # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    job = kernel.CreateJobObjectW(None, None)
    if not (job and kernel.SetInformationJobObject(job, 9, limits, 144) and kernel.AssignProcessToJobObject(job, int(p._handle))):
        error = ctypes.get_last_error()
        p.kill()
        raise OSError(error, "no job object for it: Windows error %d" % error)
    ctypes.WinDLL("ntdll").NtResumeProcess(handle(int(p._handle)))
    return job


def unbox(p, close=False):
    """Ends everything in the program's job."""
    kernel = ctypes.WinDLL("kernel32")
    job = p.box
    if close:
        p.box = 0                                             # first, so that no other thread takes the number once it may mean another job
    if job:
        kernel.TerminateJobObject(ctypes.c_void_p(job), 1)
        if close:
            kernel.CloseHandle(ctypes.c_void_p(job))


def stop(p):
    """Ends the program and what it started. It hasn't been waited for yet, so its number can't belong to another one."""
    try:
        if getattr(p, "box", None) is not None:
            unbox(p)
        elif os.name == "nt":
            subprocess.run([os.path.join(os.environ.get("SYSTEMROOT", r"C:\Windows"), "System32", "taskkill.exe"), "/F", "/T", "/PID", str(p.pid)], stdin=subprocess.DEVNULL, capture_output=True, timeout=SECONDS)
        elif p.returncode is None:
            os.killpg(p.pid, signal.SIGKILL)
    except (OSError, subprocess.TimeoutExpired):
        pass
    try:
        p.kill()
    except OSError:
        pass


def ask(argv, data, ready=None, live=None, **more):
    """Starts a program, gives it `data` and takes what it writes: (exit or "none", standard output, message, what came through `live`).
    Nothing here can wait for ever: each pipe has a thread of its own, one clock runs for all of them, and at its end, or when the output is too long,
    the program is stopped and whatever still holds a pipe is left behind. `ready` is a pipe on which it must first say that it is ready: the one byte R, then the end."""
    clock, over, unready = time.monotonic() + SECONDS, threading.Event(), []
    if os.name == "nt":
        more["creationflags"] = subprocess.CREATE_NO_WINDOW | 4      # 4: suspended, until it is in its job
    else:
        more["start_new_session"] = True                      # a group of its own, so that it can be stopped with all that it started
    try:
        p = subprocess.Popen([*LEAD, *argv], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=0, **more)
        if os.name == "nt":
            p.box = boxed(p)
    except (OSError, ValueError) as e:
        for fd in (ready, live):
            if fd is not None:
                os.close(fd)
        return "none", b"", "it doesn't start: %s" % (getattr(e, "strerror", None) or e), b""
    finally:
        for fd in more.get("pass_fds", ()):
            os.close(fd)
    RUNNING.add(p)
    got = [bytearray(), bytearray(), bytearray()]

    def take(fd, into):
        try:
            while part := os.read(fd, 65536):
                if len(into) + len(part) > LIMIT:
                    over.set()
                    stop(p)
                    return
                into += part
        except OSError:
            pass

    def give():
        try:
            if ready is not None:
                said_so = b""
                while len(said_so) < 2 and (part := os.read(ready, 2)):
                    said_so += part
                if said_so != b"R":
                    unready.append(said_so)
                    stop(p)
                    return
            rest = memoryview(data)
            while rest:
                rest = rest[os.write(p.stdin.fileno(), rest[:65536]):]
        except OSError:                                       # it closed its input; what it answered is judged
            pass
        finally:
            try:
                p.stdin.close()
            except OSError:
                pass

    threads = [threading.Thread(target=take, args=(fd, into), daemon=True) for fd, into in ((p.stdout.fileno(), got[0]), (p.stderr.fileno(), got[1]), (live, got[2])) if fd is not None]
    threads.append(threading.Thread(target=give, daemon=True))
    for t in threads:
        t.start()
    late = False
    for t in threads:
        t.join(max(0, clock - time.monotonic()))
        late = late or t.is_alive()
    if not late:
        try:
            p.wait(max(0.01, clock - time.monotonic()))
        except subprocess.TimeoutExpired:
            late = True
    if late:
        stop(p)
        for t in threads:
            t.join(1)
        try:
            p.wait(5)
        except subprocess.TimeoutExpired:
            pass
    if os.name == "nt":                                       # what it leaves running without a pipe is stopped too; its answer stands
        unbox(p, close=True)
    elif not late:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except OSError:
            pass
    RUNNING.discard(p)
    if not any(t.is_alive() for t in threads):                # a pipe that a thread still reads must stay open, or its number would soon mean another file
        for f in (p.stdout, p.stderr):
            f.close()
        for fd in (ready, live):
            if fd is not None:
                os.close(fd)
    out, err = bytes(got[0]), bytes(got[1]).decode("utf-8", "backslashreplace")
    if os.name == "nt" and p.returncode == 0xC0000135:
        return "none", out, "it doesn't start: Windows finds a DLL of it nowhere. It gets no PATH, so put the DLL beside the program", b""
    if over.is_set():
        return "none", out, "more than %d bytes came out" % LIMIT, b""
    if late:
        return "none", out, "no answer in %d s" % SECONDS, b""
    if unready:
        return "none", out, "it didn't say that it is ready, but %r: %s" % (unready[0], err[:200]), b""
    return p.returncode, out, re.sub(r"\r?\n\Z", "", err) if p.returncode else err, bytes(got[2])


def key_of(raw):
    try:
        d = json.loads(raw)
        key = "%s/%s" % (d["batch"], d["start"])
        key.encode()
        return key
    except (ValueError, KeyError, TypeError):                 # UnicodeEncodeError is a ValueError
        return "x/x"


def without_steps(raw, observer, answer):
    """The answer of the probe image without the lines of its steps. A refusal ends them without a count (reference/ocaml/PROGRAM-INPUT.md)."""
    code, out, message = answer
    if code == "none":
        return answer
    run, lines, n, closed = "%s/%s" % (key_of(raw), observer), message.split("\n"), 0, False
    if lines[-1] == "":
        lines.pop()
    for line in lines:
        try:
            x = json.loads(line)
        except (ValueError, RecursionError):
            break
        if x == {"run": run, "operation": "end-stream", "count": n}:
            closed = True
            break
        if type(x) is not dict or sorted(x) not in (["read", "run", "seq"], ["run", "seq", "step"]) or x["run"] != run or x["seq"] != n + 1:
            break
        n += 1
    if not n or closed != (code == 0):
        return "none", out, "exit %s, but the steps of the probe image break off or are out of order after %d" % (code, n)
    rest = lines[n + closed:]
    return code, out, "\n".join(rest) if any(rest) else "an empty line" if rest else ""


def ask_evaluator(program, raw, observer):
    key = key_of(raw)
    env = {k: v for k, v in os.environ.items() if k.upper() == "SYSTEMROOT"}      # nothing from outside may steer the program, nor a file where the caller stands
    return ask([program, key, observer, "program-stdin", str(len(raw))], raw, env=env, cwd=os.path.abspath(os.sep))[:3]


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

    @staticmethod
    def lacks_rules(e):
        return str(e).endswith("a definition by rules that may not match not supported yet")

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
            if not self.lacks_rules(e):
                return refused(e)
            try:                                              # the document may be refused before its rules matter
                for o in OBSERVERS:
                    self.emit.prepare(raw, o)
            except (Exception, SystemExit) as x:
                if not self.lacks_rules(x):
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
        ready, w1 = os.pipe()
        live, w2 = os.pipe()
        env = dict(LOOM_M1_READY=str(w1), LOOM_M2_LIVE=str(w2), LOOM_M2_CHALLENGE=secrets.token_hex(16))
        code, out, message, record = ask([str(program)], wire, ready, live, env=env, pass_fds=(w1, w2))
        if code == 0:
            try:
                n = json.loads(record)
                sound = n["blocks_allocated"] == n["blocks_freed"] and n["owners_acquired"] == n["owners_released"] and n["evidence"] == "ok"
            except (ValueError, KeyError, TypeError):
                sound = False
            if not sound:
                return "none", out, "the live record doesn't close"
        return code, out, message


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

def compare(suite, kind, answers, names, read):
    """answers(name, document without its last LF) -> {observer: answer} or a string. Returns failures, the not run, and the counts of endings.
    The dict `read` gets the refusals in other words: (name, observer) -> message."""
    rows = [r for r in suite["expected"] if not names or r["name"] in names]
    allowed = suite["compiled"]["not_run"] if kind == "compiled" else {}
    pinned = suite["compiled"]["words"] if kind == "compiled" else {}
    late = []                                                 # answers that never came

    def one(r):
        raw = suite["documents"][r["name"]]
        if len(late) >= LATE:
            return r, {}, [("both", "not asked: %d answers before it never came" % LATE)], None
        got = answers(r["name"], raw[:-1] if raw.endswith(b"\n") else raw)
        if isinstance(got, (str, tuple)):
            why, (reason, partly) = allowed.get(r["name"]), (got, {}) if isinstance(got, str) else got
            wrong = [] if why and why["kind"] == reason else [("both", "NOT RUN (%s), but the list of what can't run doesn't say so" % reason)]
            if why and reason == "frames" and set(partly) != set(OBSERVERS):
                wrong.append(("both", "an observer has no answer"))
            for o, answer in partly.items():
                said = before_the_stop(r["answers"][o], suite["records"].get((r["name"], o)), answer, (why or {}).get("lines"))
                if said:
                    wrong.append((o, said))
            return r, None, wrong, why
        bad = []
        if set(got) != set(OBSERVERS):
            return r, got, [("both", "an observer has no answer")], None
        for o in OBSERVERS:
            want, words = r["answers"][o], due_words(r["answers"][o])
            if r["name"] in pinned:
                words = pinned[r["name"]][o]
            if got[o][0] == "none" and got[o][2].startswith("no answer in "):
                late.append(r["name"])
            own = []
            wrong = judge(want, suite["records"].get((r["name"], o)), got[o], words, own)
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
            e = r["answers"][o]
            due[e["ending"]] += 1
            a = got.get(o)
            refused_alike = a and r["name"] in pinned and a[0] == 2 and a[2] == pinned[r["name"]][o]
            found[e["ending"] if refused_alike or (r["name"], o) in read else ending(*a) if a else "no answer"] += 1
    return failed, idle, found, due, sum(got is not None for _, got, _, _ in done), len(suite["expected"]) - len(rows)


def print_read(suite, read, tests):
    """The refusals in other words, each beside the stored one, and the words that answer for several different refusals."""
    rows, several = {r["name"]: r["answers"] for r in suite["expected"]}, collections.defaultdict(set)
    for name in sorted({n for n, _ in read}):
        shown = collections.defaultdict(list)
        for o in OBSERVERS:
            if (name, o) in read:
                shown[due_words(rows[name][o]), read[name, o]].append(o)
        for (stored, message), observers in shown.items():
            several[message].add(stored)
            print("READ %s, %s\n    stored: %s\n    found:  %s" % (name, " and ".join(observers), stored, message))
        for s in tests[name][:3]:
            print("    it tests %s: %s" % (s["section"], s["words"][:160]))
    for message, stored in several.items():
        if len(stored) > 1:
            print("READ: the same words answer for %d different refusals: %s" % (len(stored), message[:200]))


def main(argv):
    own_words = argv[:1] in (["evaluator"], ["compiled"]) and "--own-words" in argv
    if own_words:
        argv = [a for a in argv if a != "--own-words"]
    probe = argv[:1] == ["evaluator"] and "--probe" in argv
    if probe:
        argv = [a for a in argv if a != "--probe"]
    if argv == ["check"]:
        suite = load()
        print("the set is whole: %d documents, sealed %s, %s" % (len(suite["expected"]), SEAL, "beside its page and descriptor" if suite["placed"] else "but its page and descriptor aren't one folder up"))
        print("made for the page of commit %s" % suite["top"]["page_commit"])
        print("sealed because: %s" % suite["top"]["why"])
        for point in suite["open"]:
            print("OPEN: %s" % point)
        if suite["top"]["trial"]:
            print("TRIAL SEAL: no run of this set can pass")
        print("SHA-256 of this run.py, which binds all of it: %s" % sha(Path(__file__).read_bytes()))
        return 0
    if len(argv) == 2 and argv[0] == "digest":
        print(digest("compiled" if Path(argv[1]).is_dir() else "evaluator", argv[1]))
        return 0
    if len(argv) == 3 and argv[0] == "show":
        suite, (_, name, observer) = load(), argv
        row = next((r for r in suite["expected"] if r["name"] == name), None)
        if not row or observer not in OBSERVERS:
            raise SystemExit("no such document or observer")
        sys.stdout.write(suite["records"].get((name, observer), (due_words(row["answers"][observer]) or "").encode() + b"\n").decode())
        return 0
    if len(argv) < 3 or argv[0] not in ("evaluator", "compiled"):
        raise SystemExit(__doc__ or "wrong command; see README.md")      # python -OO has no __doc__, and None would be exit 0
    kind, program, bound, *names = argv
    suite, began = load(), time.time()
    fresh, image = names[:1] == ["renamed"], ", probe" if probe else ""
    if fresh:
        suite, names = renamed(suite), names[1:]
    if names:
        every = [r["name"] for r in suite["expected"]]
        unknown = [n for n in names if not any(fnmatch.fnmatchcase(x, n) for x in every)]
        if unknown:
            raise SystemExit("not in the set: " + " ".join(unknown))
        names = [n for n in every if any(fnmatch.fnmatchcase(n, m) for m in names)]
    try:
        actual = digest(kind, program)
    except OSError as e:
        print("FAILED: %s: %s" % (program, e.strerror))
        return 1
    if bound != "-" and bound.lower() != actual:
        print("FAILED: this isn't the bound program. Bound: %s, found: %s. Nothing was run." % (bound, actual))
        return 1
    if kind == "compiled":
        if not sys.platform.startswith("linux"):
            print("FAILED: compiled programs are built and run here on Linux only. Nothing was run.")
            return 1
        if not shutil.which("gcc"):
            print("FAILED: there is no gcc in the path. Nothing was run.")
            return 1
        for name, sealed in suite["top"]["edition"].items():
            own = Path(program) / "compiler/m2/editions/E3" / name
            if own.exists() and sha(own.read_bytes()) != sealed:
                print("FAILED: the tree has another %s than the one that the set was sealed for" % name)
                return 1
    with tempfile.TemporaryDirectory() if kind == "compiled" else contextlib.nullcontext() as folder:
        if kind == "compiled":
            try:
                answers = Compiled(program, folder).answers
            except SystemExit as e:                           # the tree's own code runs in this process; its exit 0 would look like PASS
                print("FAILED: the tree ends the runner: %s" % e)
                return 1
        else:
            program = str(Path(program).resolve())

            def answers(name, raw):
                got = {o: ask_evaluator(program, raw, o) for o in OBSERVERS}
                return {o: without_steps(raw, o, a) for o, a in got.items()} if probe else got
        read = {}
        failed, idle, found, due, ran, unasked = compare(suite, kind, answers, names, read)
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
    if read and own_words:
        print_read(suite, read, tests)
    if read:
        due_kind = {(r["name"], o): e["ending"] for r in suite["expected"] for o, e in r["answers"].items()}
        silent = sum(not due_kind[key].endswith("grounds") and ending(2, b"", message) != due_kind[key] for key, message in read.items())
        print("OTHER WORDS: %d refusals of %d documents came in other words than the stored ones. The edition allows it; --own-words shows them" % (len(read), len({n for n, _ in read})))
        print("    nothing here has judged their reasons: %d different messages, and %d refusals that don't show their kind" % (len(set(read.values())), silent))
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
        more = set(suite["compiled"]["not_run"]) - {name for name, _ in idle} - {r["name"] for r, _ in failed}
        if more and not names:                                # a sealed list can't follow a compiler that learns more
            print("RAN, and right, though compiled.json lists them as not run: %d documents" % len(more))
        print("%d documents are refused in words of the compiler's own, which compiled.json lists" % sum(any(w.values()) for w in suite["compiled"]["words"].values()))
        print("NOT BOUND: built with %s" % shutil.which("gcc"))
    print("set %s, program %s" % (SEAL, actual))
    print("run.py %s, Python %s" % (sha(Path(__file__).read_bytes()), sys.version.split()[0]))
    print("%s%s: %d documents in the set, %d ran under both observers, %d failed, %d not run; %.0f s" % (kind + image, ", renamed" if fresh else "", len(suite["expected"]), ran, len(failed), len(idle) + unasked, time.time() - began))
    if failed or found != due:
        print("FAILED")
        return 1
    if suite["top"]["trial"]:
        print("NOT BOUND: the seal is a trial")
    if kind == "compiled" or idle or unasked or bound == "-" or script or not suite["placed"] or suite["top"]["trial"] or ran != len(suite["expected"]):
        print("NOT A PASS: nothing that ran differs, but see NOT RUN and NOT BOUND above")
        return 3
    print("PASS%s%s" % (image, ", renamed" if fresh else ""))
    return 0


def ready_to_start():
    """What the caller may have left in a state that would spoil the answers."""
    for fd in (0, 1, 2):                                      # a closed one would soon be the number of a pipe
        try:
            os.fstat(fd)
        except OSError:
            os.open(os.devnull, os.O_RDWR)
    if hasattr(signal, "SIGCHLD"):                            # if the caller ignores it, every exit code reads as 0
        signal.signal(signal.SIGCHLD, signal.SIG_DFL)
    if os.name == "nt":                                       # no window that waits for a click when a program crashes or lacks a DLL
        import msvcrt
        msvcrt.SetErrorMode(msvcrt.SEM_FAILCRITICALERRORS | msvcrt.SEM_NOGPFAULTERRORBOX)

    def end(*_):
        for p in list(RUNNING):
            stop(p)
        os._exit(143)
    signal.signal(signal.SIGTERM, end)


if __name__ == "__main__":
    ready_to_start()
    if sys.stdout:                                            # a page and a record have letters that not every console can write
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace", newline="\n")
    try:
        sys.exit(main(sys.argv[1:]))
    except Damaged as e:
        print("DAMAGED SET, nothing was run: %s" % e)
        sys.exit(2)
