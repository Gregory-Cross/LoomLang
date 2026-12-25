#!/usr/bin/env python3
"""Run a start WITHOUT its list of steps and write a note of it; or make the list for such a note and compare.

  python3 compiler/run-note.py run   START.json NEW_FOLDER NOTE
  python3 compiler/run-note.py check NOTE START.json --evaluator ../loom-linux/evaluator --record NEW_FILE

A note is no record and no evidence: it says what one program claims about one run, and nobody can see from it which steps were
taken. The normal form of a run is the one with its record, the list of its steps. `check` makes that with the evaluator, for this one
start, and says whether the claimed lines are those of the record. Linux only, editions 3 and 4, with gcc or, with --cc, clang.
It compiles and runs C: use it on starts that you trust.
Exit of run: 5 the note claims an ending, as the program itself does, 2 the document was refused, 3 there is no answer, 1 nothing was run; never 0, which is
the exit of a run with its record. Exit of check: 0 the claimed lines are those of the record, 1 the note is wrong, 3 nothing was compared. 143, 130 or 129:
ended from outside. A file whose name ends in .part was broken off, and may be deleted."""
import argparse, contextlib, hashlib, importlib.util, json, os, pathlib, re, signal, subprocess, sys, tempfile, time
sys.dont_write_bytecode = True
if hasattr(sys, "set_int_max_str_digits"): sys.set_int_max_str_digits(0)
spec = importlib.util.spec_from_file_location("linux_compile", pathlib.Path(__file__).resolve().parent / "linux-compile.py")
lc = importlib.util.module_from_spec(spec); spec.loader.exec_module(lc)
HEAD = """NOT A RECORD: a run without its list of steps. How the run ended is the word of the compiled program alone. Nobody has checked it.
Whoever started it asked to leave the list out, so nothing here shows where the answer or the price comes from.
This note is no evidence, in none of its lines. Those that begin with "claimed" can be wrong. Those from "start" to "its limits" name the files and settings; compare them with yours.
Work and construction are Loom's two prices, not time. What an answer means stands on the page of its program.
"""
LIMITS = [("stack guard", "too many calls were open at once"), ("memory guard|storage", "there was no more storage"), ("projection", "the answer is too long to be written"),
          ("note transport", "its last lines could not be written"), ("bytes|width|buffer|capacity", "a number or a value grew too long for this program")]
sha = lambda b: hashlib.sha256(b).hexdigest()

def digest(path):
    h = hashlib.sha256()                                                  # hashlib.file_digest needs Python 3.11
    with open(path, "rb") as f:
        while b := f.read(lc.BLOCK): h.update(b)
    return h.hexdigest()

def tell(words):
    """To standard error. If nobody can read it there, the exit still has to be the right one."""
    try: sys.stderr and print(words, file=sys.stderr, flush=True)         # for print, None is the standard output
    except OSError: os.dup2(os.open(os.devnull, os.O_WRONLY), 2)

# --- the text of a note -------------------------------------------------------------------------------------------------------

def claims(end, start):
    """The claimed lines. `end`: kind, and what belongs to it: answer, site, visit, missing, cause, paid (work, construction, steps)."""
    kind, grant = end["kind"], start.get("grant") or {}
    place = "%s, visit %s" % (end.get("site"), end.get("visit"))
    if kind == "result": words = "an answer"
    elif kind == "unmatched": words = "no answer: no rule fits"
    elif kind in ("work", "construction"):
        n = end["missing"]
        words = "no answer: not enough %s for the step %s. It costs %s than was left, and wasn't paid" % (kind, place, "more" if n is None else "%d more" % n)
    elif kind in ("before-quote", "hold", "commit"):
        words = "no answer: cut off because the start says so, %s at %s" % ({"before-quote": "before the quote", "hold": "under the hold", "commit": "after the payment"}[kind], place)
    elif kind == "not-entered": words = "no answer: not begun, because of a fault in the start: " + end["cause"]
    elif kind == "refused": words = "no answer: the document is refused, nothing was run"
    else: words = "NONE. The run broke off, and this says nothing about the program: " + end["cause"]
    rows = ["claimed ending  " + words]
    if kind == "result": rows.append("claimed answer  " + end["answer"])
    if "paid" in end:
        w, c, steps = end["paid"]
        rows.append("claimed price   %d work, %d construction, for %d paid steps%s" % (w, c, steps, "" if kind == "result" else ", up to there"))
        rows.append("claimed left    %d work, %d construction, of %d and %d allowed" % (grant["W"] - w, grant["C"] - c, grant["W"], grant["C"]))
    return rows

def about(raw, observer):
    """The lines that name the start and the program, from the start document alone."""
    d = json.loads(raw)
    row = lambda name, text: "%-16s%s" % (name, text)
    return d, [row("start", json.dumps(d["batch"] + "/" + d["start"], ensure_ascii=False)), row("start sha256", "%s, %d bytes" % (sha(raw), len(raw))),
               row("program sha256", program_digest(d)), row("prices", d["context"]["descriptors"]["profile"]), row("observer", observer)]

def build_lines(folder):
    """The two lines about the program in this folder."""
    return ["%-16s%s" % ("compiled sha256", digest(folder / "program")), "%-16s%d open calls at most" % ("its limits", int((folder / "open-calls").read_text()))]

def program_digest(d): return sha(json.dumps(d["program"], ensure_ascii=False, separators=(",", ":")).encode())

def text(rows_claimed, rows_about, rows_build):
    body = HEAD + "\n" + "\n".join(rows_claimed) + "\n\n" + "\n".join([*rows_about, *rows_build]) + "\n\n" + \
        "To write the list of steps into NEW_FILE and compare: python3 compiler/run-note.py check THIS_NOTE START --evaluator EVALUATOR --record NEW_FILE\n" + \
        "The last line is the sha256 of all lines above it. It can show damage; it can't show a forgery.\n"
    return body + "end of note     " + sha(body.encode()) + "\n"

def parts(note):
    """The lines of a note, if it is whole. Its digest finds an accident, not a forger."""
    try: s = note.decode()
    except UnicodeDecodeError: return None, "it is no text"
    m = re.fullmatch(r"(?s)(.*\n)end of note     ([0-9a-f]{64})\n", s)
    if not m: return None, "it is cut off, or it is no note: its last line is missing"
    if sha(m[1].encode()) != m[2]: return None, "its last line doesn't fit the lines above it: it was changed or damaged"
    if not s.startswith(HEAD): return None, "it doesn't begin with the words of a note"
    lines = m[1][len(HEAD):].split("\n")
    if [bool(re.fullmatch("compiled sha256 [0-9a-f]{64}", l)) + 2 * bool(re.fullmatch("its limits      [0-9]+ open calls at most", l)) for l in lines if l.startswith(("compiled", "its limits"))] != [1, 2]:
        return None, "it doesn't name one program and its one limit"
    return lines, None

@contextlib.contextmanager
def whole(path):
    """A new file that gets its name only when all of it is there. Whatever ends the command before, no half file has this name.
    No file is replaced, unless the disk knows no second names and another program makes the file in the same instant."""
    if os.path.lexists(path): raise FileExistsError("there is a file %s already" % path)
    with tempfile.NamedTemporaryFile("wb", buffering=0, dir=path.parent, prefix=path.name[:50] + ".", suffix=".part", delete=False) as f:
        try:
            yield f
            mask = os.umask(0o77); os.umask(mask)
            with contextlib.suppress(OSError): os.fchmod(f.fileno(), 0o666 & ~mask)  # as for any new file; some disks know no such rights
            os.fsync(f.fileno())
            try: os.link(f.name, path)
            except FileExistsError: raise
            except OSError:                                               # a disk without second names for a file
                if os.path.lexists(path): raise FileExistsError("there is a file %s already" % path)
                os.rename(f.name, path)
        finally: pathlib.Path(f.name).unlink(missing_ok=True)

def put(f, b):
    while b: b = b[f.write(b):]

# --- run ----------------------------------------------------------------------------------------------------------------------

def child(command, given, env={}, fds=(), out=subprocess.DEVNULL, err=subprocess.PIPE):
    with tempfile.TemporaryFile() as f:
        f.write(given); f.seek(0); here = os.getpid()
        return subprocess.Popen(command, stdin=f, stdout=out, stderr=err, env=env, pass_fds=fds, preexec_fn=lambda: lc.bounds(here))

def ending(said, exit):
    """What the program's own lines say, taken only if they are whole and its exit fits them."""
    lines = said.decode("utf-8", "replace").split("\n")
    if exit < 0: return {"kind": "none", "cause": "it was ended from outside by signal %d" % -exit}
    if exit == 2 and said.startswith(lc.REFUSED): return {"kind": "refused"}
    say = [l[10:].split(" ", 1) for l in lines if l.startswith("loom note ")]
    got = {k[0]: k[1] if len(k) > 1 else "" for k in say}
    place = dict(zip(("visit", "site"), got["place"].split(" ", 1))) if "place" in got else {}
    if exit != 5:
        why = next((l for l in lines if l.startswith("loom limit: ")), None) or next((l for l in reversed(lines) if l.startswith("m1 child: ")), "no word from it: ")
        cause = why.split(": ", 1)[1]
        plain = next((": " + v for k, v in LIMITS if re.search(k, cause)), "")
        if exit == 2: plain = ". It refused the document or met a fault of its own; a program of edition 3 doesn't say which"
        return {"kind": "none", "cause": cause + (" at %(site)s, visit %(visit)s" % place if place and "loom limit" not in why else "") + plain + " (exit %d)" % exit}
    if len(got) != len(say) or say[-1:] != [["end"]] or not said.endswith(b"loom note end\n") or not said.startswith(b"loom note: NOT A RECORD"):
        return {"kind": "none", "cause": "its last lines are cut off"}
    kind, _, cause = got["ending"].partition(" "); end = {"kind": kind, **place}
    if cause: end["cause"] = cause
    if "answer" in got: end["answer"] = got["answer"]
    if "missing" in got: end["missing"] = None if got["missing"] == "null" else int(got["missing"])
    if "paid" in got: end["paid"] = tuple(map(int, got["paid"].split(" ")))
    return end

def run(o):
    if os.path.lexists(o.note): sys.exit("There is a file %s already. A note is never replaced." % o.note)
    if not o.note.absolute().parent.is_dir(): sys.exit("There is no folder for the note: %s" % o.note.absolute().parent)
    folder, cc = lc.ready(o.start, o.folder, o.cc); raw = o.start.read_bytes()
    if o.note.resolve().is_relative_to(folder): sys.exit("The note can't stand in the new folder.")
    tell("Compiler: " + lc.known(cc))
    try: room = lc.build(raw, folder, cc, note=True); (folder / "open-calls").write_text("%d\n" % room)
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as e:
        tell("NOT COMPILED, so there is no note: " + str(e)); return 3
    return note_of(folder, raw, o.note, o.observer, o.seconds)

def note_of(folder, raw, path, observer="ordinary", seconds=600):
    import a1_emit
    offer = a1_emit.prepare(raw, observer)[1]; d, rows = about(raw, observer)
    ready, w = os.pipe()
    try: made = build_lines(folder); p = child([str(folder / "program")], offer, {"LOOM_M1_READY": str(w)}, (w,))
    except (OSError, ValueError, subprocess.SubprocessError) as e: tell("NOT RUN, so there is no note: " + str(e)); os.close(ready); return 3
    finally: os.close(w)
    try: _, said = p.communicate(timeout=seconds)
    except subprocess.TimeoutExpired: p.kill(); p.communicate(); end = {"kind": "none", "cause": "it took more than %g s and was ended" % seconds}
    else: end = ending(said, p.returncode)
    os.close(ready)
    note = text(claims(end, d), rows, made)
    try:
        with whole(path) as f: put(f, note.encode())
    except OSError as e: lost = str(e)
    else: lost = None
    shown = " What stands above is only on the screen." if sys.stdout else ""
    try: print(note, end="", flush=True)
    except OSError: shown = ""; os.dup2(os.open(os.devnull, os.O_WRONLY), 1)          # nobody reads it here; the file has it, if it could be written
    if shown:
        try: note.encode(sys.stdout.encoding)
        except UnicodeEncodeError: tell("This screen can't show every sign: a \\u or \\x above can stand for one. So the last line doesn't fit a copy of the screen.")
    if lost: tell("NO NOTE: it could not be written: %s.%s" % (lost, shown)); return 3
    return {"refused": 2, "none": 3}.get(end["kind"], 5)

# --- check -------------------------------------------------------------------------------------------------------------------

def record(evaluator, raw, observer, seconds, keep=None):
    """Make the full record. Gives what its last lines say, its length, its digest and how many lines it has."""
    d = json.loads(raw); size, h, count, event, last, left = 0, hashlib.sha256(), 0, None, b"", b""
    words = tempfile.TemporaryFile()                                      # no pipe: one that nobody reads could fill up and stop the evaluator
    p = child([str(evaluator), d["batch"] + "/" + d["start"], observer, "program-stdin", str(len(raw))], raw, out=subprocess.PIPE, err=words)
    signal.signal(signal.SIGALRM, lambda *_: p.kill()); signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        while b := os.read(p.stdout.fileno(), lc.BLOCK):
            size += len(b); h.update(b); new = b
            if keep: put(keep, b)
            left += new
            if b"\n" not in new: continue
            *lines, left = left.split(b"\n"); count += len(lines); last = lines[-1]
            event = next((l for l in reversed(lines) if b'"kind":"private-event"' in l), event)       # a quote inside a name has a backslash
        p.wait(); words.seek(0); said = words.read(4000)
    except BaseException: p.kill(); p.wait(); raise                       # a full disk, for example: then nothing is settled
    finally: signal.setitimer(signal.ITIMER_REAL, 0)
    whole = p.returncode == 0 and size and not left
    end = {"kind": "refused"} if p.returncode == 2 and not size and said.startswith(lc.REFUSED) else record_ending(event, last) if whole else \
        {"kind": "none", "cause": "the evaluator broke off, exit %d %s" % (p.returncode, said.decode(errors="replace").strip()[:200])}
    return end, size, h.hexdigest(), count

def record_ending(event, last):
    last = json.loads(last)
    if last["kind"] == "pre-entry": return {"kind": "not-entered", "cause": last["report"]["cause"]}
    e, out = json.loads(event), last["projection"]
    end = {"paid": (*e["committed_pair"], e["committed_prefix_after"])}
    if "result" in out: return {**end, "kind": "result", "answer": json.dumps(out["result"], ensure_ascii=False)}
    if "stop" not in out: return {**end, "kind": "unmatched"}
    end.update(site=e["site"], visit=str(e["visit"]))
    if "axis" in out["stop"]: return {**end, "kind": out["stop"]["axis"], "missing": e["deficits"][out["stop"]["axis"] == "construction"]}
    return {**end, "kind": e["terminal"]["stop"]["after"]}

class NoList(Exception): "The evaluator made no whole record, so no file gets the name of one."

def check(o):
    raw = o.start.read_bytes(); lines, wrong = parts(o.note.read_bytes())
    say = lambda verdict, *more: print("\n".join([verdict, *more]), flush=True)
    if wrong: say("THIS IS NO WHOLE NOTE: " + wrong); return 1
    seen = next((l[16:] for l in lines if l.startswith("observer")), "")
    if seen not in ("ordinary", "linked-exact"): say("THIS IS NO WHOLE NOTE: it names no observer"); return 1
    d, rows = about(raw, seen)
    made = [l for l in lines if l.startswith(("compiled", "its limits"))]                    # `parts` has seen that there are two, in their form
    for name in ("start", "start sha256", "program sha256", "prices"):
        want, got = (next((l for l in x if l[:16].rstrip() == name), "") for x in (rows, lines))
        if want != got: say("ANOTHER %s: this note is not about %s" % ("PROGRAM" if name == "program sha256" else "START", o.start), "  the note:  " + got, "  the start: " + want); return 1
    if o.folder:
        if made != build_lines(o.folder): say("ANOTHER BUILD: the program in %s didn't make this note, or has another limit" % o.folder); return 1
    if lines[1].startswith("claimed ending  NONE."): say("NOTHING TO COMPARE: the note claims no ending"); return 3
    try:
        with whole(o.record) if o.record else contextlib.nullcontext() as keep:
            end, size, h, count = record(o.evaluator.resolve(), raw, seen, o.seconds, keep)
            if end["kind"] in ("none", "refused"): raise NoList
    except NoList: pass
    except (OSError, subprocess.SubprocessError) as e: say("NOT COMPARED: the record could not be made or kept: " + str(e)); return 3
    if end["kind"] == "none": say("NOT COMPARED: " + end["cause"]); return 3
    want = [*text(claims(end, d), rows, made).split("\n")[HEAD.count("\n"):-2], ""]
    if lines != want:
        n = max(len(lines), len(want)); differ = [(a, b) for a, b in zip(lines + ["(no line)"] * (n - len(lines)), want + ["(no line)"] * (n - len(want))) if a != b]
        say("THE NOTE IS WRONG for this start. Go by the evaluator's record.", *(x for a, b in differ[:4] for x in ("  the note:   " + a[:300], "  the record: " + b[:300]))); return 1
    if end["kind"] == "refused": say("BOTH REFUSED: the evaluator refuses this document too. There is no list of steps, and nothing was compared."); return 3
    say("SAME END: the evaluator ran this start too, and each line that begins with \"claimed\" is what its record says. No step was compared: the note has none.",
        "The record, which is the list of steps: %d lines, %d bytes, sha256 %s%s" % (count, size, h, ", kept in %s" % o.record if o.record else ", not kept (--record NEW_FILE keeps it)"),
        "From here on cite the record with its start, not the note. This says nothing about another start, nor about the steps that the program took." +
        ("" if o.folder else " NOT CHECKED: which program made the note, and its limit (--folder)."))
    return 0

class Words(argparse.ArgumentParser):
    def error(self, message): tell(self.format_usage() + message); sys.exit(3 if self.prog.endswith(" check") else 1)      # argparse says 2, which means a refused document here

def main():
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):             # an ordinary end, so that no .part stays; a compiler may still write into the new folder for a moment. nohup keeps its word
        if signal.getsignal(s) != signal.SIG_IGN: signal.signal(s, lambda n, _: sys.exit(128 + n))
    lc.streams(); p = Words(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="what", required=True); P = pathlib.Path
    a = s.add_parser("run"); a.add_argument("start", type=P); a.add_argument("folder", type=P, help="is made; holds the C text and the program"); a.add_argument("note", type=P)
    a.add_argument("--cc", default="gcc", metavar="COMPILER", help="gcc (if you say nothing) or clang, also with a version: clang-18")
    a.add_argument("--observer", choices=("ordinary", "linked-exact"), default="ordinary"); a.add_argument("--seconds", type=float, default=600)
    b = s.add_parser("check"); b.add_argument("note", type=P); b.add_argument("start", type=P); b.add_argument("--evaluator", type=P, required=True, help="made by reference/ocaml/linux-quickstart.py")
    b.add_argument("--folder", type=P, help="also check that the program in this folder made the note"); b.add_argument("--record", type=P, metavar="NEW_FILE", help="keep the record here, the list of steps"); b.add_argument("--seconds", type=float, default=3600)
    o = p.parse_args(); 0 < o.seconds <= 2e6 or (a if o.what == "run" else b).error("--seconds: a number above 0, and 2,000,000 at most, which is 23 days")      # Python waits no longer than 2^31 ms
    if o.what == "run": sys.exit(run(o))
    try: sys.exit(check(o))
    except Exception as e:                                                # any: Python's own exit is 1, which means here that the note is wrong
        tell("NOT COMPARED, or nobody can read the verdict. A file is missing, full or not what it should be: %s" % (str(e) or type(e).__name__))
        os.dup2(os.open(os.devnull, os.O_WRONLY), 1); sys.exit(3)
if __name__ == "__main__": main()
