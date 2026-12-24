"""Random walks with the sentences of next.py on programs of the edition's own set. usage: nextruns.py MODE EVERY SEED RUNS"""
import sys, random, collections, time, glob
from concurrent.futures import ProcessPoolExecutor
from base import *; from model import *; from watch import *; import next as N
MODE, EVERY, SEED, RUNS = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
EDITS = json.loads(os.environ.get("EDITS", "[]"))
def value(pool, l, names):
    e = pool[l]
    if type(e) is int: return nat(e)
    if e[0] == "natural": return nat(int(e[2][::-1], 2))
    return ("t", *(value(pool, x, names) for x in e[1])) if e[0] == "tuple" else ("c", names.index(e[1]), e[3], value(pool, e[4], names))
def options(t, m):
    rows, f = t.rows, m.frames[-1]
    if not m.trace: return [("step", 0)]
    out = [(c, i) for i, r in enumerate(rows) if r["definition"] == f["of"] for c in {"CALL": ("step", "tail", "open", "push", "jump"), "LET": ("bind",), "ANALYSIS": ("enter", "select"), "RULES": ("match",)}.get(r["op"], ("step",))]
    if m.entering: out.append(("push", m.entering[1]))
    out += [(c, i) for c in ("receive", "release", "clean", "move", "return") for i in range(t.frame)] + [("close", 0), ("abandon", 0), ("pop", 0)]
    return out
def walk(R, t, offer, length):
    m = N.State(t, offer["grant"]); script = []; costs = []
    for _ in range(length):
        can = [(c, w) for c in options(t, m) if (w := N.says(t, offer, m, *c))]
        if not can or (m.stop and R.random() < .25): break
        front = [x for x in can if x[0][0] not in ("release", "clean", "move", "abandon")]
        if m.entering and any(x[0][0] != "release" for x in front): pass
        back = [x for x in can if x not in front and not (x[0][0] == "clean" and m.frames[-1]["cells"][x[0][1]] is None and R.random() < .9) and not (x[0][0] == "abandon" and R.random() < .9)]
        rare = [x for x in front if x[0][0] in ("open", "push", "receive", "close", "jump", "select", "bind", "match", "return", "pop", "tail") or (x[0][0] == "step" and t.rows[x[0][1]]["args"])]
        pick = rare if rare and R.random() < .75 else front if front and R.random() < (.85 if m.stop is None else 0) else back or front
        again = [x for x in can if x[0][0] in ("tail", "jump")]
        if m.entering and m.entering[0] == "tailed" and not again: # what the text does before a jump: all but the arguments goes
            keep = [t.rows[a]["dest"] for a in t.rows[m.entering[1]]["args"]]; again = [x for x in can if x[0][0] == "release" and x[0][1] not in keep]
        if again and R.random() < .8: pick = again
        call, want = R.choice(pick or can); script.append(call)
        if call[0] in ("step", "tail"):
            d = N.event(t, m, call[1], offer); costs.append((d[2][0], d[2][1], d[0], sum(e[0] == d[0] for e in m.trace) + 1))
        m = want[2]
    return script, costs
def work(path):
    try: d = json.loads(Path(path).read_bytes())
    except ValueError: return Path(path).stem, None, ["(no JSON)"]
    R = random.Random(Path(path).stem + str(SEED)); b = Bench(TREE, WORK / ("next-" + MODE + Path(path).stem[:60] + os.environ.get("TAG", "")), MODE, EDITS)
    try:
        d["context"]["schedule"] = "no-external-interruption"; d["grant"] = dict(W=10**9, C=10**9); b.emit.prepare(raw(d), "ordinary"); text = b.units(d)["program.c"].decode(); t = N.Text(text)
    except (Exception, SystemExit) as e: return Path(path).stem, None, ["(not read)", repr(e)[:80]]
    if "\nstatic __attribute__((noinline)) m1_status root(run *r) { (void)r;" in text: return Path(path).stem, None, ["(only reports)"]
    if len(t.rows) > 120 or len(raw(d)) > 200000: return Path(path).stem, None, ["(too long for this test)"]
    image = b.image(d); names = t.choices; pool = {}
    try:
        offered = d["admissions"][d["offered"][0]]
        pool = {l: value(d["pool"], l, names) for l in {offered, *(r["label"] for r in t.rows if r["label"])}}
    except (ValueError, KeyError, TypeError, RecursionError): return Path(path).stem, None, ["(offer refused)"]
    if not b.run(image, d, [("end", 1)])[4]: return Path(path).stem, None, ["(offer refused)"]
    tally, wrong = collections.Counter(), []
    begun = time.time()
    for n in range(RUNS):
        if time.time() - begun > 12: tally["(a program that was left after 12 s)"] += 1; break
        offer = dict(input=pool[offered], pool=pool, grant=(10**9, 10**9), schedule=None); dice, length = R.getrandbits(48), R.choice([8, 20, 40, 80])
        script, costs = walk(random.Random(dice), t, offer, length)
        if costs and R.random() < .6:
            k = R.randrange(len(costs)) + 1; w, c = sum(x[0] for x in costs[:k]), sum(x[1] for x in costs[:k])
            grant = R.choice([(w, c), (w - 1, c), (w, max(c - 1, 0)), (10**9, 10**9)]); plan = None
            if grant[0] == 10**9 or R.random() < .3: plan = dict(selection=[*costs[k - 1][2], costs[k - 1][3]], after=R.choice(["before-quote", "hold", "commit"]), cause="host")
            offer = dict(offer, grant=grant, schedule=plan); script, _ = walk(random.Random(dice), t, offer, length)
        e = json.loads(json.dumps(d)); e["grant"] = dict(zip("WC", offer["grant"])); e["context"]["schedule"] = offer["schedule"] or "no-external-interruption"
        code, out, err, live, states = b.run(image, e, script + [("end", 1)])
        if len(states) != len(script) + 1: wrong.append(("(no state)", script, code, err, len(states))); continue
        m, v = N.State(t, offer["grant"]), View(offer, names); v.next(states[0], out)
        for k, (call, s) in enumerate(zip(script, states[1:])):
            mem = v.next(s, out); name, answer, after, lines = N.says(t, offer, m, *call)
            got = dict(cells=[[content(x) for x in row] for row in s["cells"]], result=mem.result, bal=mem.bal, trace=mem.trace, stop=mem.stop, record=mem.record, sets=s["sets"], open=s["open"])
            want = after.seen(); bad = [x for x in want if want[x] != got[x]]
            if s["answer"] != answer: bad.append("answer")
            if len(v.lines) != lines: bad.append("lines")
            if s["fault"] or s["resource"] or s["unsent"]: bad.append("fault")
            if call[0] != "push" and not after.entering and (s["tickets"] != s["full"] or not s["owned"]): bad.append("(account)")
            if bad:
                wrong.append((name, script[:k + 1], bad, s["answer"], s["fault"] or s["resource"], {x: (want.get(x), got.get(x)) for x in bad if x in want})); break
            what = "" if name not in ("p_select",) else " none" if answer == t.rows[call[1]]["arity"] - 1 else " arm" if answer < t.rows[call[1]]["alternative"] else " else"
            if name in ("p_step", "p_tuple", "p_case", "p_get", "p_length", "p_call", "p_tail"): what = " paid" if answer else " " + after.stop[0]
            if name == "p_abandon" and len(m.sets) != len(after.sets): what = " with open sets"
            tally[name + what] += 1; m = after
        if live.get("evidence") != "ok" or live["final_acquired"] != live["final_released"] or live["blocks_allocated"] != live["blocks_freed"]: wrong.append(("(account)", script, live))
    return Path(path).stem, tally, wrong
def guarded(path):
    """A program may be too much for this test: then it says so."""
    import signal
    def late(*_): raise TimeoutError
    signal.signal(signal.SIGALRM, late); signal.alarm(25)
    try: return work(path)
    except TimeoutError: return Path(path).stem, None, ["(left after 25 s)"]
    finally: signal.alarm(0)
if __name__ == "__main__":
    begun = time.time(); total, bad, used, not_used = collections.Counter(), [], 0, collections.Counter()
    paths = sorted(glob.glob(os.environ.get("DOCUMENTS", str(TREE / "compiler/m2/editions/E3/tests/documents")) + "/*.json"))[SEED % EVERY::EVERY]
    if os.environ.get("NAMES"): import re; paths = [p for p in paths if re.search(os.environ["NAMES"], Path(p).stem)]
    if os.environ.get("ONLY"): # programs whose text has one of these words
        import re; paths = [p for p in paths if re.search(os.environ["ONLY"].encode(), Path(p).read_bytes())]
    with ProcessPoolExecutor(2) as e:
        for name, a, w in e.map(guarded, paths):
            if a is None: not_used[w[0]] += 1; print(name, w[0]) if "left" in w[0] else None; continue
            used += 1; total += a; bad += [(name, *x) for x in w]
    for k, v in sorted(total.items()): print("%-24s %d" % (k, v))
    print("programs", used, "not usable", dict(not_used), "calls compared:", sum(v for k, v in total.items() if k[0] == "p"), "differences:", len(bad), "seconds: %.0f" % (time.time() - begun))
    for k, v in collections.Counter(x[1] for x in bad).items(): print("  ", k, v)
    seen = collections.Counter()
    for x in sorted(bad, key=lambda x: len(x[2])):
        seen[x[1]] += 1
        if seen[x[1]] <= int(os.environ.get("SHOW", 2)): print("   ", str(x)[:1200])
