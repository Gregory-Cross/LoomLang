#!/usr/bin/env python3
"""Tests run-note.py and the programs without a list of steps. Linux, half a minute.   python3 compiler/run_note_test.py NEW_FOLDER --evaluator ../loom-linux/evaluator
Each way for a run to end, with its exit and its claimed lines; then the ends of the command itself: files, limits, broken writes; then notes that say something else, each with
a right last line, which must not pass."""
import argparse, hashlib, importlib.util, json, os, pathlib, re, resource, signal, subprocess, sys, time
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("run_note", HERE / "run-note.py"); rn = importlib.util.module_from_spec(spec); spec.loader.exec_module(rn)
import a1_emit
p = argparse.ArgumentParser(description=__doc__); p.add_argument("folder", type=pathlib.Path); p.add_argument("--evaluator", type=pathlib.Path, required=True); o = p.parse_args(); W = o.folder.resolve(); W.mkdir(); failed = []

def tool(*a, **more): r = subprocess.run([sys.executable, str(HERE / "run-note.py"), *map(str, a)], **{**dict(stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True), **more}); return r.returncode, (r.stdout or "") + (r.stderr or "")
def expect(name, right, seen):
    if not right: failed.append(name)
    print("ok  " if right else "FAIL", name, "" if right else "| " + repr(seen)[:600], flush=True)
def settle(name, note, start, exit, words, *more): (W / "a.note").write_bytes(note.encode()); x, said = tool("check", W / "a.note", start, "--evaluator", o.evaluator, "--seconds", 20, *more); expect(name, x == exit and said.startswith(words), (x, said))
def sealed(body): return body + "end of note     " + hashlib.sha256(body.encode()).hexdigest() + "\n"
def program(folder, raw, **more):
    r, w = os.pipe(); q = subprocess.run([str(folder / "program")], input=a1_emit.prepare(raw, "ordinary")[1], env={"LOOM_M1_READY": str(w)}, pass_fds=(w,), **{**dict(stdout=subprocess.PIPE, stderr=subprocess.PIPE), **more}); os.close(r); os.close(w); return q
claimed = lambda note: [l[16:] for l in note.split("\n") if l.startswith("claimed ")]

first = json.loads((HERE.parent / "docs/start/first.json").read_bytes())
def start(name, profile="a3b-pair", work=1000, stop=None, x=5, construction=900, **sites):
    """d(x) = x + 1, or the sites given. Every site that is asked for by name here is d.s."""
    d = json.loads(json.dumps(first)); d.update(start=name, pool={"n": x, "one": 1}, grant={"W": work, "C": construction}, selection=["d", "s", 1], admissions={d["offered"][0]: "n"})
    d["context"]["descriptors"]["profile"] = profile; d["program"] = {"entry": "d", "definitions": {"d": {"parameters": ["x"], "root": "s", "sites": sites or {"s": ["prim", "add", ["k", "o"]], "k": ["local", "d.x"], "o": ["literal", "one"]}}}}
    if stop: d["context"]["schedule"] = {"selection": ["d", "s", 1], "after": stop, "cause": "stack guard"}
    return d
def bad_visit(profile): d = start("refused", profile, stop="hold"); d["context"]["schedule"]["selection"][2] = 0; return d
x, one = ["local", "d.x"], ["literal", "one"]
endless = lambda profile: start("endless", profile, 10**6, s=["prim", "add", ["c", "o"]], c=["call", "d", ["k"]], k=x, o=one)
doubling = start("doubling", "a4-pair", 10**60, construction=10**60, s=["call", "d", ["m"]], m=["tuple", ["a", "b"]], a=x, b=x)      # for ever, with a new pair each time
broke, at = "NONE. The run broke off, and this says nothing about the program: ", "no answer: cut off because the start says so, "
sum4 = json.loads((HERE.parent / "docs/start/sum-4.json").read_bytes()); short = {**sum4, "grant": {"W": 300, "C": 2000}}
ruled = start("ruled", r=["call", "pick", ["k"]], k=x); ruled["selection"][1] = "r"; ruled["program"]["definitions"]["d"]["root"] = "r"
ruled["program"]["definitions"]["pick"] = {"parameters": ["p"], "rules": [{"patterns": [["con", "option", 1, [["var", "v"]]]], "body": "found"}, {"patterns": [["var", "other"]], "body": "last"}],
                                         "sites": {"found": ["local", "pick.r0.v"], "last": ["let", "two", "body"], "two": ["prim", "add", ["a", "b"]], "a": one, "b": one, "body": ["local", "pick.last"]}}
ENDS = [("an answer", start("answer"), 5, ["an answer", "6", "35 work, 3 construction, for 4 paid steps", "965 work, 897 construction, of 1000 and 900 allowed"]),
        ("a pair as the answer", start("pair", s=["tuple", ["k", "o"]], k=x, o=one), 5, ["an answer", '"⟨5,1⟩"']),
        ("too little work", start("work", work=4), 5, ["no answer: not enough work for the step d.s, visit 1. It costs 31 more than was left, and wasn't paid", "3 work, 0 construction, for 3 paid steps, up to there"]),
        ("too little construction", start("construction", construction=2), 5, ["no answer: not enough construction for the step d.s, visit 1. It costs 1 more than was left, and wasn't paid"]),
        ("an ordered stop before the quote", start("before", stop="before-quote"), 5, [at + "before the quote at d.s, visit 1"]), ("an ordered stop at hold", start("hold", stop="hold"), 5, [at + "under the hold at d.s, visit 1"]),
        ("an ordered stop at commit", start("commit", stop="commit"), 5, [at + "after the payment at d.s, visit 1"]), ("no allowance is given", {**start("grant"), "grant": {}}, 5, ["no answer: not begun, because of a fault in the start: missing-required-grant"]),
        ("a refused document", bad_visit("a4-pair"), 2, ["no answer: the document is refused, nothing was run"]),
        ("a refused document, edition 3", bad_visit("a3b-pair"), 3, [broke + "image or offer. It refused the document or met a fault of its own; a program of edition 3 doesn't say which (exit 2)"]),
        ("a product of edition 4", start("product", "a4-pair", s=["prim", "mul", ["k", "o"]], k=x, o=x), 5, ["an answer", "25"]),
        ("a loop with a choice", sum4, 5, ["an answer", "6"]), ("a loop that runs out of work in its fourth round", short, 5, ["no answer: not enough work for the step walk.test, visit 4. It costs 2 more than was left, and wasn't paid"]), ("rules and a let", ruled, 5, ["an answer", "2"]),
        ("an answer of 6,021 digits", start("long", "a4-pair", 10**9, x=20000, construction=10**9, s=["prim", "shl", ["o", "k"]], k=x, o=one), 5, ["an answer", str(1 << 20000)]),
        ("a step whose price nobody works out", start("unknown", "a4-pair", 100, x=10**30, s=["prim", "shl", ["o", "k"]], k=x, o=one), 5, ["no answer: not enough work for the step d.s, visit 1. It costs more than was left, and wasn't paid"]),
        ("a number that grows too long", start("grow", "a4-pair", 10**60, construction=10**60, s=["call", "d", ["m"]], m=["prim", "shl", ["a", "b"]], a=x, b=x), 3, [broke]),
        ("the limit on open calls, edition 3", endless("a3b-pair"), 3, [broke + "stack guard at d.c, visit "]), ("the limit on open calls, edition 4", endless("a4-pair"), 3, [broke + "stack guard at d.c"])]
for i, (name, d, due, words) in enumerate(ENDS):
    s, f, n = W / ("%d.json" % i), W / str(i), W / ("%d.note" % i); s.write_text(json.dumps(d)); x, said = tool("run", s, f, n, "--seconds", 20)
    if not n.exists(): expect(name, False, said); continue
    claim, head = claimed(n.read_text()), n.read_text().split("\n")[0]
    expect(name + ": the note", x == due and claim[0].startswith(words[0]) and claim[1:len(words)] == words[1:] and head.startswith("NOT A RECORD: a run without its list of steps"), (x, said))
    if "open calls" in name: expect(name + ": in plain words, and at the limit that the note names", re.search(r"visit (\d+): too many calls were open at once", claim[0])[1] == re.search(r"its limits +(\d+) open", n.read_text())[1], claim)
    q = program(f, s.read_bytes()); expect(name + ": the program writes no record", q.returncode == (2 if due == 3 and "refused" in name else due) and not q.stdout, (q.returncode, q.stdout[:80]))
    settle(name + ": compared", n.read_text(), s, *((3, "NOTHING TO COMPARE") if due == 3 else (3, "BOTH REFUSED") if due == 2 else (0, "SAME END")), "--folder", f)

s, f, good = W / "0.json", W / "0", (W / "0.note").read_text(); raw = s.read_bytes()
# The ends of the command itself. None is 0, and 1 of `run` says that nothing was run.
q = program(f, raw, stderr=open("/dev/full", "wb")); expect("the program's last lines can't be written", q.returncode == 3, q.returncode)
for name, words, a in [("no such start", "There is no file", ("run", W / "none.json", W / "n1", W / "n1.note")), ("no folder for the note", "There is no folder for the note", ("run", s, W / "n2", W / "none/n.note")), ("a note is there already", "There is a file", ("run", s, W / "n3", W / "1.note")),
        ("no such compiler", "There is no compiler", ("run", s, W / "n4", W / "n4.note", "--cc", "no-gcc")), ("a word that it doesn't know", "usage", ("run", s, W / "n5", W / "n5.note", "--fast"))]:
    x, said = tool(*a); expect(name, x == 1 and said.startswith(words) and not a[2].exists() and "Traceback" not in said, (x, said))
for name, a in [("check: no such note", (W / "none.note", s, "--evaluator", o.evaluator)), ("check: no such start", (W / "0.note", W / "none.json", "--evaluator", o.evaluator)), ("check: no evaluator there", (W / "0.note", s, "--evaluator", W / "none")),
        ("check: the list is there already", (W / "0.note", s, "--evaluator", o.evaluator, "--record", s)), ("check: no evaluator given", (W / "0.note", s))]:
    x, said = tool("check", *a); expect(name, x == 3 and "Traceback" not in said and "SAME" not in said, (x, said))
expect("check: the start isn't touched by that", s.read_bytes() == raw, "")
big, rn.lc.BLOCK = rn.lc.BLOCK, 1000
try: parted = rn.record(o.evaluator, raw, "ordinary", 20)
except (TypeError, ValueError) as e: parted = ({}, 0, "", 0, str(e))
rn.lc.BLOCK = big; expect("check: lines that come in parts", parted == rn.record(o.evaluator, raw, "ordinary", 20) and parted[3] == 5 and parted[0].get("answer") == "6", parted)
x, said = tool("check", W / "0.note", s, "--evaluator", o.evaluator, "--record", W / "0.list"); kept = (W / "0.list").read_text().split("\n")
expect("the list can be had afterwards", x == 0 and len(kept) == 6 and '"kind":"public-projection"' in kept[4] and "kept in" in said, (x, said))
x, _ = tool("check", W / "0.note", s, "--evaluator", o.evaluator, "--record", "/dev/full"); expect("check: the list can't be kept there", x == 3, x)
x, _ = tool("check", W / "0.note", s, "--evaluator", o.evaluator, stdout=open("/dev/full", "wb")); expect("check: nobody can read the verdict", x == 3, x)
x, _ = tool("run", s, W / "full", W / "full.note", stdout=open("/dev/full", "wb")); expect("the note stands though the screen is gone", x == 5 and rn.parts((W / "full.note").read_bytes())[1] is None, x)
x, said = tool("run", s, W / "small", W / "small.note", preexec_fn=lambda: (signal.signal(signal.SIGXFSZ, signal.SIG_IGN), resource.setrlimit(resource.RLIMIT_FSIZE, (1000, 1000)))); expect("no room on the disk to compile", x == 3 and not (W / "small.note").exists() and "NOT COMPILED" in said, (x, said))
def within(name, due, start_, words=None, screen=None, **more):
    n = W / (name + ".note"); r, pipe = os.pipe(); out = os.dup(1); sys.stdout.flush(); os.dup2(pipe, 1)
    try: x = rn.note_of(more.pop("folder", f), start_, n, **more)
    finally: sys.stdout.flush(); os.dup2(out, 1); os.close(pipe); os.close(out); shown = os.read(r, 60000).decode(); os.close(r)
    if screen: expect(name + ": the screen has it", screen in shown, shown)
    said = claimed(n.read_text()) if n.exists() else None; expect(name, x == due and (said is None if words is None else said and words in said[0]), (x, said))
within("the program is gone", 3, raw, folder=W / "no program")
link, rn.os.link = os.link, lambda *_: (_ for _ in ()).throw(PermissionError(1, "no second names here")); within("a disk that knows no second name for a file", 5, raw, "an answer"); rn.os.link = link
chmod, rn.os.fchmod = os.fchmod, lambda *_: (_ for _ in ()).throw(PermissionError(1, "no such rights here")); within("a disk that knows no rights of a file", 5, raw, "an answer"); rn.os.fchmod = chmod
room, quiet = resource.getrlimit(resource.RLIMIT_FSIZE), signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
put = rn.put
def full(*a):                                                               # the disk is full just when the note is written
    resource.setrlimit(resource.RLIMIT_FSIZE, (900, room[1]))
    try: put(*a)
    finally: resource.setrlimit(resource.RLIMIT_FSIZE, room)
rn.put = full; within("no room for the note", 3, raw, screen="claimed answer  6"); rn.put = put; signal.signal(signal.SIGXFSZ, quiet)
x, said = tool("run", W / "1.json", W / "ascii", W / "ascii.note", env={**os.environ, "PYTHONIOENCODING": "ascii"}); expect("a screen that can't show the answer's signs", x == 5 and (W / "ascii.note").exists() and "Traceback" not in said and "can't show every sign" in said, (x, said))
closed = lambda k: (lambda: os.close(k))
for k in ((0, 2), (1, 2), (0, 1, 2)):
    n = W / ("closed%d%d.note" % (k[0], len(k))); x, _ = tool("run", s, n.with_suffix(""), n, preexec_fn=lambda: [os.close(i) for i in k]); expect("closed together, %s: the note has the answer" % (k,), x == 5 and "claimed answer  6" in n.read_text(), (x, n.read_text()[600:900]))
x, said = tool("run", s, W / "quiet", W / "quiet.note", preexec_fn=closed(2)); expect("the error output is closed: its words don't go to the output", x == 5 and said.startswith("NOT A RECORD"), (x, said))
gone = lambda: (os.dup2(os.open("/dev/full", os.O_WRONLY), 1), os.dup2(1, 2))
x, _ = tool("check", W / "0.note", s, "--evaluator", o.evaluator, preexec_fn=gone); expect("check: nobody can read the verdict, nor why", x == 3, x)
x, _ = tool("run", s, W / "gone", W / "gone.note", preexec_fn=gone); expect("run: nobody can read anything, and the note stands", x == 5 and (W / "gone.note").exists(), x)
(W / "deep.json").write_text("[" * 200000 + "]" * 200000); x, said = tool("check", W / "0.note", W / "deep.json", "--evaluator", o.evaluator); expect("check: a start that Python can't read is no wrong note", x == 3 and "Traceback" not in said, (x, said[-300:]))
for what in (("run", s, W / "years", W / "years.note"), ("check", W / "0.note", s, "--evaluator", o.evaluator)):
    x, said = tool(*what, "--seconds", 3e6); expect("%s: longer than Python can wait is refused at once" % what[0], x == (1 if what[0] == "run" else 3) and "--seconds" in said and "Traceback" not in said, (x, said[-300:]))
(W / "3.10").mkdir(); (W / "3.10/sitecustomize.py").write_text("import hashlib\nif hasattr(hashlib, 'file_digest'): del hashlib.file_digest\n")
x, said = tool("run", s, W / "older", W / "older.note", env={**os.environ, "PYTHONPATH": str(W / "3.10")}); expect("Python 3.10 has no hashlib.file_digest", x == 5, (x, said[-300:]))
tool("check", W / "0.note", s, "--evaluator", o.evaluator, "--record", W / "private.list", preexec_fn=lambda: os.umask(0o77)); expect("a list that only its owner may read, if the user wants that", (W / "private.list").stat().st_mode & 0o777 == 0o600, oct((W / "private.list").stat().st_mode))
for k, stream in ((1, "output"), (2, "error output")):
    x, _ = tool("check", W / "0.note", s, "--evaluator", o.evaluator, preexec_fn=closed(k)); y, _ = tool("run", s, W / ("closed%d" % k), W / ("closed%d.note" % k), preexec_fn=closed(k))
    expect("the %s is closed: check gives its verdict, run its note" % stream, (x, y) == (0, 5) and (W / ("closed%d.note" % k)).exists(), (x, y))
odd = W / "it's a \"name\" $HOME; -x"; odd.mkdir(); (odd / "cc").write_text('#!/bin/sh\necho "$TMPDIR" >> "$(dirname "$0")/seen"\nexec gcc "$@"\n'); (odd / "cc").chmod(0o755); (odd / "-s.json").write_bytes(raw)
x, said = tool("run", odd / "-s.json", odd / "f", odd / "-n.note", "--cc", odd / "cc"); expect("names with spaces and quotation marks", x == 5 and (odd / "-n.note").exists(), (x, said))
expect("the compiler keeps its own files in the new folder", (odd / "seen").read_text().split("\n")[-3:] == [str(odd / "f")] * 2 + [""], (odd / "seen").read_text())
big = json.dumps(doubling).encode(); rn.lc.build(big, W / "big", note=True); (W / "big/open-calls").write_text("64\n")
within("too slow", 3, big, "it took more than 0.5 s and was ended", folder=W / "big", seconds=.5)
expect("storage is bounded at 4 GB", re.search(r"RLIMIT_AS, \(4 << 30, 4 << 30\)", (HERE / "linux-compile.py").read_text()), "")
rn.lc.storage = lambda: resource.setrlimit(resource.RLIMIT_AS, (200 << 20, 200 << 20)); within("no more storage", 3, big, "there was no more storage", folder=W / "big", seconds=20)
rn.lc.storage = lambda: resource.setrlimit(resource.RLIMIT_CPU, (1, 1)); within("killed from outside", 3, big, "ended from outside by signal", folder=W / "big", seconds=20)
b = W / "big.json"; b.write_bytes(big); q = subprocess.Popen([sys.executable, str(HERE / "run-note.py"), "run", str(b), str(W / "ended"), str(W / "ended.note")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
alive = lambda: any(c.is_symlink() and os.path.realpath(c) == str(W / "ended/program") for c in pathlib.Path("/proc").glob("[0-9]*/exe") if os.access(c, os.R_OK)); begun = time.time()
while not alive() and time.time() < begun + 20: time.sleep(.05)
was = alive(); q.terminate(); x = q.wait(10); time.sleep(.2); expect("the command is ended: its program ends too, and there is no note", was and x == 143 and not alive() and not (W / "ended.note").exists(), (was, x))

(W / "slow").write_text("#!/bin/sh\necho a line\necho $$ > '%s'\nexec sleep 30\n" % (W / "slow.pid")); (W / "slow").chmod(0o755)              # an evaluator that is in the middle of its record
unshielded = lambda: [signal.signal(x, signal.SIG_DFL) for x in (signal.SIGINT, signal.SIGHUP)]      # nohup, or a shell with & behind the line, has them ignored, and the command keeps to that
for sig, due in ((signal.SIGTERM, 143), (signal.SIGINT, 130), (signal.SIGHUP, 129), (signal.SIGKILL, -9)):
    (W / "slow.pid").unlink(missing_ok=True); q = subprocess.Popen([sys.executable, str(HERE / "run-note.py"), "check", str(W / "0.note"), str(s), "--evaluator", str(W / "slow"), "--record", str(W / "part.list")], stdout=-3, stderr=-3, preexec_fn=unshielded); begun = time.monotonic()
    while not ((W / "slow.pid").exists() and (W / "slow.pid").read_text().endswith("\n")) and time.monotonic() < begun + 20: time.sleep(.01)
    time.sleep(.2); q.send_signal(sig); x = q.wait(10); time.sleep(.2); left = [p.name for p in W.glob("part.list*")]
    expect("check is ended by %s: no list has the name, and the evaluator ends too" % sig.name, x == due and (not left if x > 0 else len(left) == 1 and left[0].endswith(".part")) and not pathlib.Path("/proc", (W / "slow.pid").read_text().strip(), "exe").exists(), (x, left))

body = good.rsplit("end of note", 1)[0]; made, limit = (next(l + "\n" for l in body.split("\n") if l.startswith(w)) for w in ("compiled", "its limits")); at = ("--folder", f)
for name, a, b, words, more in [("another answer", "answer  6", "answer  7", "THE NOTE IS WRONG", ()), ("a step more", "for 4 paid", "for 5 paid", "THE NOTE IS WRONG", ()), ("another rest", "claimed left    ", "claimed left    1", "THE NOTE IS WRONG", ()),
        ("a line more", "\nclaimed price", "\nclaimed proof   checked\nclaimed price", "THE NOTE IS WRONG", ()), ("empty lines at its end", "it can't show a forgery.\n", "it can't show a forgery.\n\n\n", "THE NOTE IS WRONG", ()), ("another maker", made, "compiled sha256 " + "0" * 64 + "\n", "ANOTHER BUILD", at),
        ("another limit", limit, "its limits      999999 open calls at most\n", "ANOTHER BUILD", at), ("two makers", made, "compiled sha256 " + "0" * 64 + "\n" + made, "THIS IS NO WHOLE NOTE", at), ("no maker", made, "", "THIS IS NO WHOLE NOTE", ()),
        ("no word that it is no record", "NOT A RECORD: a", "A", "THIS IS NO WHOLE NOTE", ())]:
    assert body.count(a) == 1, name; settle("changed: " + name, sealed(body.replace(a, b)), s, 1, words, *more)
settle("changed by accident", good.replace("answer  6", "answer  7"), s, 1, "THIS IS NO WHOLE NOTE"); settle("a note of another start", good, W / "1.json", 1, "ANOTHER START")
os.environ.update(LOOM_NOTE="1", CFLAGS="-DLOOM_NOTE"); rn.lc.build(raw, W / "whole"); q = program(W / "whole", raw); expect("the same start with its record: exit 0, and no word of a note", q.returncode == 0 and q.stdout and not q.stderr and b"loom note" not in (W / "whole/program").read_bytes(), q.stderr)
print("%d failed" % len(failed) if failed else "all right"); sys.exit(bool(failed))
