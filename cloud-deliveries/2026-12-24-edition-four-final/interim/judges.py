"""judges.py TREE EVALUATOR [PER_CELL] [SEED] : made-up runs for the three judges of edition 4, at least PER_CELL for each row of freeze/JUDGES.md.
The records are those of the set. A program's own stop is not built with the judges' own code: it comes from the evaluator, run on the same start with a
schedule that stops it at that event at `hold` with the cause `stack guard` or `memory guard`; only `start_context.schedule` is put back.
run.py of the set is asked with a real child process that writes these bytes and ends so. For the two comparers the stand-ins of the
kept tests make the receipt and the streams (broken_off_test.compared, stream_compare_test.verdict); the runs and the due answers are mine."""
import sys, json, random, lzma, pathlib, subprocess, tempfile, io, contextlib, collections, types, copy, os, re
from unittest.mock import patch
P = pathlib.Path; TREE, EXE = P(sys.argv[1]).resolve(), str(P(sys.argv[2]).resolve()); PER = int(sys.argv[3]) if len(sys.argv) > 3 else 10; R = random.Random(sys.argv[4] if len(sys.argv) > 4 else "cells")
sys.dont_write_bytecode = True; M2 = TREE / "compiler/m2"; T = M2 / "editions/E4/tests"
sys.path[:0] = [str(M2 / "development"), str(M2), str(M2 / "machine"), str(T)]
import broken_off_test as B, stream_compare_test as K, run
DOCS = {json.loads(l)["start"]: l + b"\n" for l in (T / "starts.jsonl").read_bytes().split(b"\n")[:-1]}
REC = {n: t.encode() for n, o, t in map(json.loads, lzma.open(T / "records.jsonl.xz", "rt", encoding="utf-8", newline="\n")) if o == "ordinary"}
dump = lambda o: json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
RIGHT, WRONG, OPEN = "match", "difference", "no answer"
def ends(n):
    l = REC[n].splitlines()
    if not l: return "refused"
    j = json.loads(l[-1])
    if j["kind"] == "pre-entry": return "report"
    return next(k for k in ("result", "failure", "stop") if k in j["projection"])
plain = [n for n in DOCS if REC[n] and len(REC[n]) < 60000 and DOCS[n] == dump(json.loads(DOCS[n])) + b"\n"]
BY = collections.defaultdict(list)
for n in DOCS: BY[ends(n)].append(n)
res = [n for n in plain if ends(n) == "result"]; ref = []
for n in BY["refused"]:                       # a1_compare needs a start whose offer the compiler's own writer can make: the refusals of the screen
    try: B.M.prepare(DOCS[n], "ordinary"); ref.append(n)
    except (ValueError, KeyError): pass

def own(n, cause, want=None):
    """(lines before, line of the stop, lines after it), from the evaluator"""
    d = json.loads(DOCS[n]); L = [json.loads(x) for x in REC[n].splitlines()]
    at = [i for i, x in enumerate(L) if x["kind"] == "private-event" and "commit" in x["terminal"] and "stop" not in x["terminal"] and (x["event"] == "call") == (cause == "stack guard") and (want is None or want(x)) and x["event"] != "entry" and (want is not None or x["event"] not in ("add", "sub"))]
    if not at: return None
    i = R.choice(at); x = L[i]; old = d["context"]["schedule"]; d["context"]["schedule"] = dict(selection=[x["definition"], x["occurrence"], x["visit"]], after="hold", cause=cause); b = dump(d) + b"\n"
    p = subprocess.run([EXE, d["batch"] + "/" + d["start"], "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True)
    new = json.loads(p.stdout.splitlines()[0]).get("start_context", {}).get("schedule"); out = p.stdout.replace(b'"schedule":' + dump(new), b'"schedule":' + dump(old)).splitlines(True)
    same = REC[n].splitlines(True); assert out[:i] == same[:i] and out[i] != same[i], n
    return b"".join(out[:i]), out[i], out[i + 1:]
def some_own(cause=None, want=None, after=None):
    while True:
        c = cause or R.choice(["memory guard", "stack guard", "memory guard"]); n = R.choice(res); o = own(n, c, want)
        if o and (after is None or len(o[2]) >= after): return n, c, *o
def cut(b): return b[:R.randrange(1, len(b))]
def spoil(b):
    i = R.randrange(1, len(b) - 1); return b[:i] + bytes([b[i] ^ R.choice([1, 2, 32])]) + b[i + 1:]
def crash(): return R.choice([(-11, b""), (-9, b""), (3, b"m1 child: record bytes\r\n"), (3, b"m1 child: record storage\r\n"), (4, b"program: limit of this build\n"), (-6, b"")])
def guard(c): return R.choice([(3, ("m1 child: %s\r\n" % c).encode()), (0, b""), (-11, b"")])
SAYS = b"refused: invalid M1-offer-1 envelope\r\nm1 child: invalid M1-offer-1 envelope\r\n"
ELSE = [b"", b"\n", b" \r\n", b"Fatal error: exception Out_of_memory\n", b"fatal error: runtime: out of memory\n", b"m1 child: retain overflow\r\n", b"python3: can't open file\n", b"m1 child: invalid M1-offer-1 envelope\r\n"]

def cells():
    for _ in range(PER):
        n = R.choice(res); yield 1, n, "the record", REC[n], 0, b"", RIGHT
        n = R.choice(res); yield 2, n, "the record", REC[n], *R.choice([(-11, b""), (3, b"m1 child: record bytes\r\n"), (2, b""), (2, SAYS), (-9, b"")]), OPEN
        n = R.choice(res); k = R.choice(["nothing", "lines", "cut", "no last LF"]); L = REC[n].splitlines(True)
        yield 3, n, k, dict(nothing=b"", lines=b"".join(L[:R.randrange(1, len(L))]), cut=cut(REC[n]))[k] if k != "no last LF" else REC[n][:-1], 0, b"", WRONG
        n = R.choice(res); yield 4, n, "cut", cut(REC[n]), *(crash() if R.random() < .7 else (2, R.choice([b"", SAYS]))), OPEN
        n = R.choice(res); yield 5, n, "refused", b"", 2, SAYS, WRONG
        n = R.choice(res); yield 6, n, "silent, or words that refuse nothing", b"", 2, R.choice(ELSE), OPEN
        yield 5, n, "refused, as the evaluator says it", b"", 2, b"program: x at /pool\n", WRONG
        n = R.choice(res); yield 7, n, "nothing", b"", *crash(), OPEN
        n = R.choice(res); k = R.choice(["byte", "more", "line twice", "cut and wrong"]); L = REC[n].splitlines(True); i = R.randrange(len(L))
        out = dict(byte=spoil(REC[n]), more=REC[n] + R.choice([b"\n", b"{}\n", L[-1], b" ", L[0]]))
        out["line twice"] = b"".join(L[:i + 1] + L[i:]); out["cut and wrong"] = cut(REC[n]) + b"\x00"; yield 8, n, k, out[k], *R.choice([(0, b""), crash()]), WRONG
        n, c, a, s, z = some_own(); yield 9, n, c + ", whole", a + s + b"".join(z), *guard(c), OPEN
        n, c, a, s, z = some_own("memory guard", lambda x: x["event"] in ("add", "sub") and x["primitive"]["route"] != "wrong-kind")
        yield 9.5, n, "at an add or a sub, with the route of an ordered stop", a + s + b"".join(z), *guard(c), WRONG
        yield 9.6, n, "at an add or a sub, as the image writes it", a + s.replace(b'"route":"natural-add"', b'"route":"unreached"').replace(b'"route":"natural-sub"', b'"route":"unreached"') + b"".join(z), *guard(c), OPEN
        n, c, a, s, z = some_own(); k = R.choice(["after the line", "in the line", "in the rest"]); same = next(i for i, (x, y) in enumerate(zip(s, REC[n][len(a):])) if x != y)
        yield 10, n, c + ", cut " + k, a + (s if k == "after the line" else s[:R.randrange(same + 1, len(s))] if k == "in the line" else s + cut(b"".join(z))), *guard(c), OPEN
        n, c, a, s, z = some_own(); k = R.choice(["a wrong line before", "a wrong byte in the line", "the line, then a result"]); e = guard(c)
        yield 11, n, c + ": " + k, {"a wrong line before": (spoil(a) if a else a) + s + b"".join(z), "a wrong byte in the line": a + spoil(s) + b"".join(z), "the line, then a result": a + s + REC[n].splitlines(True)[-1]}[k], *e, WRONG
        # 11 again, where all of the fault lies after a right line of the stop
        n, c, a, s, z = some_own(); e = guard(c); k = R.choice(["other bytes, no line feed", "another cause in the end", "a member too many in the end", "a wrong member in the end"]); q = json.loads(z[-1])
        if k == "another cause in the end": q["projection"]["stop"]["cause"] = "tea"
        if k == "a member too many in the end": q["projection"]["stop"]["more"] = 1
        if k == "a wrong member in the end": q["private_projection_accesses"] = [{"access": "x"}]
        yield 11.5, n, c + ": " + k, a + s + (b"rubbish" if k.startswith("other") else b"".join(z[:-1]) + dump(q) + b"\n"), *e, WRONG
        n, c, a, s, z = some_own("memory guard"); s2 = s.replace(b'"memory guard"', b'"stack guard"'); yield 11.7, n, "stack guard at an event that isn't a call", a + s2 + b"".join(z).replace(b'"memory guard"', b'"stack guard"'), *guard("stack guard"), WRONG
        n = R.choice(res); o = own(n, c)
        while not o: n = R.choice(res); o = own(n, c)
        yield 12, (n, c), "ordered stop with the word of the build", None, 0, b"", RIGHT
        n = R.choice(ref); yield 13, n, "refused", b"", 2, B.REFUSES, RIGHT
        n = R.choice(ref); yield 14, n, "silent, or words that refuse nothing", b"", 2, R.choice(ELSE), OPEN
        yield 14.5, R.choice(ref), "no room, says so", b"", 2, R.choice([b"Fatal error: exception Out_of_memory\n", b"fatal error: runtime: out of memory\n"]), OPEN
        yield 15, R.choice(ref), "nothing, exit 0", b"", 0, b"", WRONG
        yield 16, R.choice(ref), "nothing", b"", *crash(), OPEN
        yield 17, R.choice(ref), "something", R.choice([b"{}\n", b"x", REC[res[0]], b"\n"]), *R.choice([(0, b""), (2, SAYS), crash()]), WRONG

FAKE = "import sys,os,signal\nd=sys.argv[1]\nsys.stdin.buffer.read()\nsys.stdout.buffer.write(open(d+'/out','rb').read()); sys.stdout.flush()\nsys.stderr.buffer.write(open(d+'/err','rb').read()); sys.stderr.flush()\nc=int(open(d+'/code').read())\nos.kill(os.getpid(),-c) if c<0 else os._exit(c)\n"
def runner(n, out, code, err, rec=None, doc=None):
    with tempfile.TemporaryDirectory() as t:
        t = P(t); (t / "out").write_bytes(out); (t / "err").write_bytes(err); (t / "code").write_text(str(code)); (t / "fake.py").write_text(FAKE); shown = io.StringIO(); extra = contextlib.nullcontext()
        with patch.object(run, "whole", lambda f: []), contextlib.redirect_stdout(shown), extra: run.main(["--set", "large", "--only", n, "--jobs", "2", "--cmd", f"{sys.executable} -S {t}/fake.py {t}", "--out", str(t / "said")])
        said = [l.split("\t") for l in (t / "said").read_text(encoding="utf-8").splitlines()]
    return next(({"different": WRONG, "incomplete": OPEN}[x[0]] for x in said if x[2] == "ordinary"), RIGHT)
NAMES = {"agreement": RIGHT, "established mismatch": WRONG, "incomplete": OPEN, "no verdict": OPEN}
def lend(n):
    B.DOCUMENTS[n], B.RECORDS[n] = DOCS[n], REC[n]
def compared(n, out, code, err): lend(n); return NAMES[B.compared(n, out, code, err)]
def streamed(n, out, code, err): lend(n); return NAMES[B.streamed(n, out, code, err)]

def ordered(n, cause):
    """the same start with that stop ordered: its own record, which here is the expected one"""
    a, s, z = own(n, cause); d = json.loads(DOCS[n]); x = json.loads(s); d["context"]["schedule"] = dict(selection=[x["definition"], x["occurrence"], x["visit"]], after="hold", cause=cause); b = dump(d) + b"\n"
    p = subprocess.run([EXE, d["batch"] + "/" + d["start"], "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True); return b, p.stdout

if __name__ == "__main__":
    table = collections.defaultdict(collections.Counter); faults = []; total = 0; what = {}
    for cell, n, name, out, code, err, due in cells():
        total += 1; judges = [("runner", runner), ("a1_compare", compared)] + ([("stream_compare", streamed)] if cell < 13 else [])
        if cell == 12:
            doc, rec = ordered(*n); n = "ordered"; import hashlib
            v = run.judge((0, len(rec), hashlib.sha256(rec).hexdigest()), 0, rec, b""); table[cell][("runner", RIGHT, {"match": RIGHT, "different": WRONG, "incomplete": OPEN}[v[0]])] += 1
            DOCS[n], REC[n] = doc, rec; judges = judges[1:]; out = rec
        for j, f in judges:
            try: got = f(n, out, code, err)
            except Exception as e: got = "BREAKS " + type(e).__name__ + ": " + str(e)[:60]
            table[cell][(j, due, got)] += 1
            if got != due: faults.append((cell, j, due, got, name, "exit %d" % code)); 
    print(total, "made-up runs")
    for c in sorted(table):
        for (j, due, got), k in sorted(table[c].items()): print("%-5s %-15s due %-11s said %-24s %3d%s" % (c, j, due, got, k, "" if due == got else "   <--"))
    print("\nwhat was said otherwise than due:")
    for x, k in sorted(collections.Counter(faults).items(), key=str): print(k, *x, sep=" | ")
