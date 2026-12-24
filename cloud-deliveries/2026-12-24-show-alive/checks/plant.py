"""Plant one fault at a time in the tool and count what notices it. usage: python3 plant.py TOOL MODELS0563 MODEL0624 EVALUATOR DOCS0633 DOCS30.json BASE
Also: a fault planted in a record must be refused, or change nothing that the tool reads. Four at once."""
import concurrent.futures as cf, glob, json, os, re, subprocess, sys, tempfile
T, A, B, E, D, N, X = sys.argv[1:]; here = os.path.dirname(os.path.abspath(__file__)); src = open(T).read(); tmp = tempfile.mkdtemp()
P = {
 "none": [],
 "a jump keeps its caller": [("moves = last and (target == d or ", "moves = last and (")],
 "every last call lets go": [('self.last == "go" or', "True or")],
 "the caller's names do not count": [("keeps = f.places() - len(args)", "keeps = f.waits - len(args)")],
 "the operands that wait do not count": [("keeps = f.places() - len(args)", "keeps = len(f.names)")],
 "the arguments count as kept": [("keeps = f.places() - len(args)", "keeps = f.places()")],
 "a let never ends": [('f.conts[-1] = ("end", x["binder"])', 'f.conts.pop()')],
 "the remainder is not a value of its own": [('cost -= q["width"]', 'self.values -= q["width"] * (q["role"] == "remainder"); cost -= q["width"]')],
 "a dead value stays": [("self.values -= self.size.pop(k)", "self.size.pop(k)")],
 "a slot does not hold its value": [("for s in slots: self.own(s)", "pass"), ("todo += self.slots.pop(k)", "self.slots.pop(k)")],
 "a stop at the hold is not counted": [('any(f["phase"] == "FullHold" for f in x["fragments"])', "bool(done)")],
 "a refused step is counted": [('any(f["phase"] == "FullHold" for f in x["fragments"])', 'x["requested"] is not None and x["requested"][1] is not None')],
 "a branch has no name": [('self.bind(f, name, next(a["obtained_reference"] for a in x["accesses"] if "obtained_reference" in a))\n                    f.conts.append(("end", name))', "pass")],
 "the hidden parameters go at the match": [('for b in y["selected"]["substitution"]:', 'for b in list(g.names): self.end(g, b)\n            for b in y["selected"]["substitution"]:')],
}
SETS = [[f"{D}/DOCS-0{i}.json" for i in range(1, 6)], [N], [f"sets:{X}/compiler/m2/editions/E4/tests"], [f"e3:{X}/compiler/m2/editions/E3/tests"], ["start:" + f for f in sorted(glob.glob(here + "/../hand/*.json"))]]
def tool(name):
    t = src
    for old, new in P[name]: assert t.count(old) == 1, (name, old); t = t.replace(old, new)
    f = f"{tmp}/{re.sub('[^a-z]', '-', name)}.py"; open(f, "w").write(t); return f
def one(job):
    name, s = job; out = subprocess.run([sys.executable, here + "/compare.py", files[name], A, B, E, *s], capture_output=True, text=True).stdout
    # differences of model.py alone are its own faults (REPORT) and are not counted
    return name, len([l for l in out.split("\n") if " | " in l and re.search(r"\| (alive|count)\.py|\| hand|\| one less|Misfit|Error: ", l.replace("KeyError 'f.r0.b0'", ""))])
files = {n: tool(n) for n in P}; jobs = [(n, s) for n in P for s in SETS]
with cf.ThreadPoolExecutor(4) as ex: got = list(ex.map(one, jobs))
print(f"{'planted in the tool':<42}{'the 150':>8}{'the 30':>8}{'E4 set':>8}{'E3 set':>8}{'my 3':>6}")
for i, n in enumerate(P): print(f"{n:<42}" + "".join(f"{g[1]:>{w}}" for g, w in zip(got[i * 5:i * 5 + 5], (8, 8, 8, 8, 6))))
# faults in the record of the third run by hand
start = here + "/../hand/3-pass-on.json"; data = open(start, "rb").read()
rec = subprocess.run([E, "hand/pass-on", "ordinary", "program-stdin", str(len(data))], input=data, capture_output=True).stdout.decode().split("\n")[:-1]
def seen(lines):
    f = tempfile.NamedTemporaryFile("w", delete=False, dir=tmp, encoding="utf-8"); f.write("\n".join(lines) + "\n"); f.close()
    p = subprocess.run([sys.executable, T, start, f.name, "--json"], capture_output=True, text=True); return p.stdout.strip() or "REFUSED " + p.stderr.strip()
print("\nplanted in a record (3-pass-on)\nnone:", seen(rec))
i = next(k for k, l in enumerate(rec) if '"site":"pick.two","source"' in l)
for name, lines in {"a line left out": rec[:9] + rec[10:], "two lines exchanged": rec[:9] + [rec[10], rec[9]] + rec[11:], "one payment changed": [l if k != i else l.replace('"event_debit":[6,3]', '"event_debit":[6,2]') for k, l in enumerate(rec)],
                    "another value in a slot": [l.replace('"slots":[["formed",5],"two"]', '"slots":[["formed",3],"two"]') for l in rec], "the last ten lines missing": rec[:-10]}.items(): assert lines != rec, name; print(f"{name}:", seen(lines))
