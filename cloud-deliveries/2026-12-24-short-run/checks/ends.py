"""Changed notes, other starts, other programs, and every way for a run to break off. Each row: what was done, what must be said, what was said.
argv: the tree with the patch, the evaluator, a new folder"""
import hashlib, importlib.util, json, os, pathlib, resource, signal, subprocess, sys, tempfile, time
sys.dont_write_bytecode = True
T, EV, W = pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3]); W.mkdir(); TOOL = T/"compiler/run-note.py"; bad = 0
spec = importlib.util.spec_from_file_location("rn", TOOL); rn = importlib.util.module_from_spec(spec); spec.loader.exec_module(rn); import a1_emit
def report(what, want, got, ok):
    global bad; bad += not ok; print("%-4s %-62s want %-34s got %s" % ("ok" if ok else "FAIL", what, want, got.replace("\n", " / ")[:170]))
def tool(*a, **k): p = subprocess.run([sys.executable, str(TOOL), *map(str, a)], capture_output=True, text=True, **k); return p.returncode, p.stdout + p.stderr
def check(what, want, words, note, start, *more): x, said = tool("check", note, start, "--evaluator", EV, *more); report(what, "%d %s" % (want, words), "%d %s" % (x, said), x == want and words in said)
def put(name, b): (W/name).write_bytes(b if type(b) is bytes else b.encode()); return W/name
first = json.loads((T/"docs/start/first.json").read_bytes()); dump = lambda d: json.dumps(d).encode()
start = put("first.json", dump(first)); x, said = tool("run", start, W/"first", W/"first.note"); report("a sound note", "0 claimed answer  7", "%d %s" % (x, said[410:510]), x == 0 and "claimed answer  7" in said)
note = (W/"first.note").read_text(); check("it is settled", 0, "THE NOTE HOLDS", W/"first.note", start, "--folder", W/"first")
check("the record is kept", 0, "kept in", W/"first.note", start, "--record", W/"kept.jsonl")
report("the kept record is the evaluator's", "same", "", (W/"kept.jsonl").read_bytes() == subprocess.run([EV, "mine/first", "ordinary", "program-stdin", str(start.stat().st_size)], input=start.read_bytes(), capture_output=True).stdout)
# a forger computes the last line anew; an accident doesn't
def forged(a, b): assert note.count(a) == 1, a; body = note.replace(a, b).rsplit("end of note", 1)[0]; return body + "end of note     " + hashlib.sha256(body.encode()).hexdigest() + "\n"
check("a digit of the answer changed by accident", 1, "NO WHOLE NOTE", put("a", note.replace("answer  7", "answer  9")), start)
for n, a, b, w in (("the answer", "answer  7", "answer  9", "NOTE IS WRONG"), ("the price", "price   36", "price   35", "NOTE IS WRONG"), ("the steps", "4 paid", "3 paid", "NOTE IS WRONG"), ("the rest", "rest    4", "rest    5", "NOTE IS WRONG"),
    ("the ending", "ending  an answer", "ending  an answer, checked by others", "NOTE IS WRONG"), ("the first words", "Nobody has checked it.", "It was checked.", "begin with the words"), ("the start's digest", hashlib.sha256(start.read_bytes()).hexdigest(), "0" * 64, "ANOTHER START"),
    ("the program's digest", rn.program_digest(first), "0" * 64, "ANOTHER PROGRAM"), ("a line more", "\nprices", "\nverified        by the evaluator\nprices", "NOTE IS WRONG"), ("the place for the build", "its limits      ", "its limits      fully proved, ", "NOTE IS WRONG"), ("the prices", "a3b-pair", "a4-pair", "ANOTHER START")):
    check("forged with a new last line: " + n, 1, w, put("f", forged(a, b)), start)
check("the build forged, without its program at hand", 0, "or which program made the note", put("f", forged(rn.digest(W/"first/program"), "0" * 64)), start)
check("the build forged, with its program at hand", 1, "ANOTHER BUILD", put("f", forged(rn.digest(W/"first/program"), "0" * 64)), start, "--folder", W/"first")
missed = [k for k in range(len(note.encode())) if rn.parts(note.encode()[:k])[1] is None]; report("the note cut at each of its %d bytes" % len(note.encode()), "never whole", str(missed), not missed)
other = {**first, "pool": {**first["pool"], next(k for k, v in first["pool"].items() if v == 2): 3}}; check("another input", 1, "ANOTHER START", W/"first.note", put("other.json", dump(other)))
check("the same start with a blank more", 1, "ANOTHER START", W/"first.note", put("blank.json", dump(first) + b" "))
text = json.dumps(first["program"]).replace('"add"', '"sub"'); swapped = {**first, "program": json.loads(text)}; p2 = put("sub.json", dump(swapped)); check("another program", 1, "ANOTHER START", W/"first.note", p2)
x = rn.note_of(W/"first", p2.read_bytes(), W/"wrong.note"); report("the program of one start is given another", "3 image or offer", "%d %s" % (x, (W/"wrong.note").read_text()[410:510]), x == 3 and "image or offer" in (W/"wrong.note").read_text())
# every way to break off
offer = a1_emit.prepare(start.read_bytes(), "ordinary")[1]
def image(folder, given, err=subprocess.PIPE, out=subprocess.PIPE, limit=None, kill=None):
    r, w = os.pipe(); f = tempfile.TemporaryFile(); f.write(given); f.seek(0); p = subprocess.Popen([str(folder/"program")], stdin=f, stdout=out, stderr=err, env={"LOOM_M1_READY": str(w)}, pass_fds=(w,), preexec_fn=limit); os.close(w)
    if kill: time.sleep(kill); p.kill()
    o, e = p.communicate(); os.close(r); return p.returncode, o, e
x, o, e = image(W/"first", offer); report("the program itself: exit 5, nothing on standard output", "5 b''", "%d %s" % (x, o), (x, o) == (5, b""))
with open("/dev/full", "wb") as full: x, o, _ = image(W/"first", offer, err=full); report("standard error is full", "3 b''", "%d %s" % (x, o), (x, o) == (3, b""))
with open("/dev/full", "wb") as full: x, _, e = image(W/"first", offer, out=full); report("standard output is full, which nobody needs", "5", str(x), x == 5)
cuts = [k for k in range(len(e)) if rn.ending(e[:k], 5)["kind"] != "none"]; report("the program's words cut at each of their %d bytes" % len(e), "never an ending", str(cuts), not cuts)
d = json.loads(json.dumps(first)); g = {"W": 10**12, "C": 10**12}
d.update(grant=g, pool={"one": 1, "n": 10**9, "zero": 0}, admissions={d["offered"][0]: "n"}, selection=["main", "r", 1]); lit, loc = lambda x: ["literal", x], lambda x: ["local", x]
def deep(jump):      # f(x) = 0 if x < 1, else f(x-1), as a jump, or f(x-1)+1, which keeps every call open
    s = {"look": ["case_of", "t", "order", [[1, "e"]], "m"], "t": ["prim", "compare", ["x1", "z"]], "x1": loc("f.x"), "z": lit("zero"), "e": lit("zero"), "c": ["call", "f", ["s"]], "s": ["prim", "sub", ["y", "o"]], "y": loc("f.x"), "o": lit("one")}
    if jump: s["look"][4] = "c"
    else: s.update(m=["prim", "add", ["c", "o2"]], o2=lit("one"))
    return {**d, "program": {"entry": "main", "definitions": {"main": {"parameters": ["p"], "root": "r", "sites": {"q": loc("main.p"), "r": ["call", "f", ["q"]]}}, "f": {"parameters": ["x"], "root": "look", "sites": s}}}}
s1 = put("deep.json", dump(deep(False))); x, said = tool("run", s1, W/"deep", W/"deep.note"); report("more open calls than there is room for", "3 NONE, stack guard at", "%d %s" % (x, said[410:540]), x == 3 and "NONE." in said and "stack guard at f.c, visit" in said)
check("a note without an ending", 3, "NOTHING TO SETTLE", W/"deep.note", s1)
d2 = json.loads(json.dumps(deep(False))); d2["pool"]["n"] = 5; d2["context"]["schedule"] = {"after": "hold", "cause": "stack guard", "selection": ["f", "c", 2]}; s2 = put("named.json", dump(d2)); x, said = tool("run", s2, W/"named", W/"named.note"); report("the start orders a stop and calls it stack guard", "0 cut off because", "%d %s" % (x, said[410:510]), x == 0 and "cut off because the start says so: under the hold at f.c, visit 2" in said); check("  and the record agrees", 0, "HOLDS", W/"named.note", s2)
s3 = put("long.json", dump(deep(True))); t = time.time(); x, said = tool("run", s3, W/"long", W/"long.note", "--seconds", "2"); report("too slow", "3 NONE, ended", "%d %s" % (x, said[410:520]), x == 3 and "more than 2 s" in said)
x, o, e = image(W/"long", a1_emit.prepare(s3.read_bytes(), "ordinary")[1], kill=.5); end = rn.ending(e, x); report("killed from outside", "-9, none", "%d %s" % (x, end), x == -9 and end["kind"] == "none")
x, o, e = image(W/"long", a1_emit.prepare(s3.read_bytes(), "ordinary")[1], limit=lambda: resource.setrlimit(resource.RLIMIT_CPU, (1, 1))); report("ended for its processor time", "none", "%d %s" % (x, rn.ending(e, x)), x < 0 and rn.ending(e, x)["kind"] == "none")
sq = deep(True); sq["pool"]["n"] = 60; sq["program"]["definitions"]["main"]["parameters"] = ["p"]; sq["context"]["descriptors"]["profile"] = "a4-pair"
sq["program"]["definitions"]["f"] = {"parameters": ["x", "a"], "root": "look", "sites": {"look": ["case_of", "t", "order", [[1, "e"]], "c"], "t": ["prim", "compare", ["x1", "z"]], "x1": loc("f.x"), "z": lit("zero"), "e": lit("zero"), "c": ["call", "f", ["s", "m"]], "s": ["prim", "sub", ["y", "o"]], "y": loc("f.x"), "o": lit("one"), "m": ["prim", "mul", ["a1", "a2"]], "a1": loc("f.a"), "a2": loc("f.a")}}
sq["program"]["definitions"]["main"]["sites"] = {"q": loc("main.p"), "k": lit("three"), "r": ["call", "f", ["q", "k"]]}; sq["pool"]["three"] = 3; s4 = put("big.json", dump(sq)); tool("run", s4, W/"big", W/"big.note", "--seconds", "1")
x, o, e = image(W/"big", a1_emit.prepare(s4.read_bytes(), "ordinary")[1], limit=lambda: resource.setrlimit(resource.RLIMIT_AS, (3 << 20, 3 << 20))); end = rn.ending(e, x); report("no memory for the next number", "3, none, a guard or a buffer", "%d %s" % (x, end), x == 3 and end["kind"] == "none")
broken = json.loads(json.dumps(first)); broken["context"]["export"] = "c"; x, said = tool("run", put("broken.json", dump(broken)), W/"broken", W/"broken.note"); report("the translator doesn't take the document", "3, no note", "%d %s" % (x, said), x == 3 and not (W/"broken.note").exists())
# the disk of the note
small = W/"small"; small.mkdir(); mounted = subprocess.run(["mount", "-t", "tmpfs", "-o", "size=4k", "tmpfs", str(small)], capture_output=True).returncode == 0
if mounted:
    (small/"filler").write_bytes(b"x" * 4096); x = rn.note_of(W/"first", start.read_bytes(), small/"n.note"); left = [p.name for p in small.iterdir()]; report("the disk of the note is full", "3, no file left", "%d %s" % (x, left), x == 3 and left == ["filler"])
    x, said = tool("check", W/"first.note", start, "--evaluator", EV, "--record", small/"r"); report("the disk of the record is full", "3 NOT SETTLED", "%d %s" % (x, said), x == 3 and "NOT SETTLED" in said and not (small/"r").exists()); subprocess.run(["umount", str(small)])
else: print("NOT RUN the full disk: no right to mount here")
x, said = tool("run", start, W/"again", W/"first.note"); report("a note stands there already", "1, untouched", "%d %s" % (x, said), x == 1 and (W/"first.note").read_text() == note)
print("FAILED" if bad else "all as wanted", bad)
