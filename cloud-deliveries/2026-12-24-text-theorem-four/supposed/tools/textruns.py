"""Part A, the text's own order: the calls that Machine.At leads to, made one by one of the real runtime, and after each the state against the sentence.
And the compiled text itself, unchanged, against the same lines. usage: textruns.py DEPTH SEED VARIANTS NAMES INPUTS ; NAMES: of progs.py, deepN, tailN, own:name, set:SLICE/OF"""
import sys, os; os.environ["LEVELS_MOST"] = "999"; os.environ["TAIL_IN_ROOT"] = "1"
import random, collections, time, glob
from concurrent.futures import ProcessPoolExecutor
from base import *; from watch import *; import progs, own, at, sentences, next as N
def value(pool, l, names):
    e = pool[l]
    if type(e) is int: return nat(e)
    if e[0] == "natural": return nat(int(e[2][::-1], 2))
    return ("t", *(value(pool, x, names) for x in e[1])) if e[0] == "tuple" else ("c", names.index(e[1]), e[3], value(pool, e[4], names))
DEPTH, SEED, VARIANTS = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); EDITS = json.loads(os.environ.get("EDITS", "[]"))
def reference(z, pool, names, formed):
    if isinstance(z, str): return value(pool, z, names)
    if z[0] == "formed": return formed[z[1] - 1] if z[1] <= len(formed) else z
    return {"none": NONE, "empty-tuple": EMPTY, "natural-zero": nat(0)}.get(z[1], z)
def document(n):
    if n.startswith("deep"): return progs.deep(int(n[4:]))
    if n.startswith("tail"): return progs.deep(int(n[4:]), True)
    if n.startswith("own:"): return own.OWN[n[4:]]
    if n.startswith("/"): return json.loads(Path(n).read_bytes())
    return progs.A[n]
def model(text, funs, frame, offer, most=15000):
    M = sentences.Sentences(text, offer, frame, DEPTH)
    try: _, st = at.run(M, funs, None, most)
    except sentences.Gap as e: return M, "gap: %s" % e
    return M, st
def work(job):
    name, inputs = job; R = random.Random("%s %d" % (name, SEED)); tally, wrong, info = collections.Counter(), [], collections.Counter(); begun = time.time()
    label = Path(name).stem
    try:
        d = json.loads(json.dumps(document(name))); b = Bench(TREE, WORK / ("t%d-%s%s" % (DEPTH, label[:50].replace(":", ""), os.environ.get("TAG", ""))), os.environ.get("MODE", "production"), EDITS)
        import calls, a1_emit; calls.DEPTH = a1_emit.DEPTH = b.bundle.DEPTH = DEPTH
        d["context"]["schedule"] = "no-external-interruption"; d["grant"] = dict(W=10**9, C=10**9); text = b.units(d)["program.c"].decode(); t = N.Text(text)
        if "a1_match" in text or "root(run *r) { (void)r;" in text: return label, None, "(rules or a report)", info
        funs = at.functions(text)
    except (Exception, SystemExit) as e: return label, None, "(not read) " + repr(e)[:100], info
    assert funs[None]; frame = t.frame
    for x in inputs or [None]:
        if x is not None:                                # no two entries of the pool may hold one value
            d["pool"]["input"] = 987654321; same = [l for l, y in d["pool"].items() if y == x and l != "input"]
            if same: d["admissions"][d["offered"][0]] = same[0]
            else: d["admissions"][d["offered"][0]] = "input"; d["pool"]["input"] = x
        single, whole = b.image(d), b.image(d, single=False)
        try: offered = d["admissions"][d["offered"][0]]; pool = {l: value(d["pool"], l, t.choices) for l in {offered, *(r["label"] for r in t.rows if r["label"])}}
        except (ValueError, KeyError, TypeError, RecursionError) as e: return label, None, "(offer refused) " + repr(e), info
        big = dict(input=pool[offered], pool=pool, grant=(10**9, 10**9), schedule=None); M, st = model(text, funs, frame, big)
        if st is None: big["grant"] = (300, 10**9); info["(endless with 10^9 work: 300 given)"] += 1; M, st = model(text, funs, frame, big)
        events = M.m.trace[::-1]; offers = [big]
        def plan(site, visit, after, cause="host"): return dict(selection=[*site, visit], after=after, cause=cause)
        for _ in range(VARIANTS):
            k = R.randrange(len(events)); w, c = sum(e[3] for e in events[:k + 1]), sum(e[4] for e in events[:k + 1]); e = events[k]
            offers.append(R.choice([dict(big, grant=(w, 10**9)), dict(big, grant=(w - 1, 10**9)), dict(big, grant=(w, max(c - 1, 0))), dict(big, grant=(w, c)), *(dict(big, schedule=plan(e[0], e[1], a)) for a in ("before-quote", "hold", "commit"))]))
        if M.m.guard:                                    # at the call that the build refuses
            z = M.m.stop; w, c = (10**9 - x for x in M.m.bal); info["(inputs that reach the depth)"] += 1
            offers += [dict(big, schedule=plan(z[3], z[4], a, q)) for a in ("before-quote", "hold", "commit") for q in ("host", "stack guard")]
            offers += [dict(big, grant=(w, c)), dict(big, grant=(w + 1, c)), dict(big, grant=(w, c), schedule=plan(z[3], z[4], "hold")), dict(big, grant=(w, c), schedule=plan(z[3], z[4], "before-quote")), dict(big, schedule=plan(z[3], z[4] + 1, "hold", "stack guard"))]
        for offer in offers:
            if time.time() - begun > 45: info["(offers left out for time)"] += 1; continue
            M, st = model(text, funs, frame, offer)
            if st is None or st.startswith("gap") or st == "stuck": wrong.append((label, x, "GAP", st, M.script[-3:])); continue
            e = json.loads(json.dumps(d)); e["grant"] = dict(zip("WC", offer["grant"])); e["context"]["schedule"] = offer["schedule"] or "no-external-interruption"
            end = dict(done=0, incomplete=1, invalid=2)[st]; code, out, err, live, states = b.run(single, e, M.script + [("end", end)])
            if not states: return label, None, "(offer refused) " + err[:200], info
            v = View(offer, t.choices); bad = None
            m = N.State(t, offer["grant"]); follow = True
            for k, (s, w) in enumerate(zip(states, M.states)):
                mem = v.next(s, out); got = dict(cells=[[content(y) for y in row] for row in s["cells"]], result=mem.result, bal=mem.bal, trace=mem.trace, stop=mem.stop, record=mem.record)
                diff = [y for y in got if got[y] != w[y]] + (["answer"] if w["answer"] is not None and s["answer"] != w["answer"] else []) + (["fault"] if s["fault"] or s["resource"] or s["unsent"] else [])
                for q in v.lines:                        # the operands of a call, paid or refused: `fee`
                    if q.get("event") == "call" and w["operands"] is not None:
                        refs = [z["reference"] for f in q["fragments"] for z in f.get("prepayment", [])]
                        said = [reference(z, d["pool"], t.choices, M.formed) for z in refs]
                        if refs: info["(calls whose line names their operands)"] += 1
                        else: info["(calls whose line names none)"] += 1
                        if refs and said != w["operands"]: diff.append("operands"); got["operands"] = refs
                if diff: bad = (label, x, w["name"], diff, M.script[max(0, k - 4):k], s["answer"], s["fault"] or s["resource"], [(w.get(y), got.get(y)) for y in diff][:2]); break
                tally[w["name"]] += 1; tally["(deepest)"] = max(tally["(deepest)"], len(s["cells"]))
                if k and follow and not w["limit"]:                 # the longer sentences of next.py on the same calls: do they always apply?
                    c = M.script[k - 1]; c = c if c[0] not in ("give", "project", "tidy") else None
                    if c and M.states[k]["stop"] is None and not m.record:
                        q = N.says(t, offer, m, *c)
                        if q is None: wrong.append((label, x, "next.py supposes more", c)); follow = False
                        else:
                            m = q[2]; h = m.seen(); h["sets"] == s["sets"] and h["open"] == s["open"] or wrong.append((label, x, "sets", c))
                            if any(h[y] != w[y] for y in ("cells", "bal", "trace")): wrong.append((label, x, "next.py differs", c)); follow = False
                            info["(also by next.py)"] += 1
                elif w["limit"]: follow = False
            if not bad and len(states) != len(M.states): bad = (label, x, "(states)", len(states), len(M.states), err[:200])
            if not bad and (code != end or live.get("evidence") != "ok" or live["final_acquired"] != live["final_released"] or live["blocks_allocated"] != live["blocks_freed"]): bad = (label, x, "(end)", code, end, err[:200], live.get("evidence"))
            if not bad:
                code2, out2, err2, live2, _ = b.run(whole, e); tally["(the compiled text itself: same bytes, same exit)"] += 1
                if (code2, out2) != (code, out): bad = (label, x, "(c_run)", code2, code, err2[:200], len(out2), len(out))
            if bad: wrong.append(bad); continue
            if M.m.guard: tally["(runs that end at the depth, exit %d)" % code] += 1
            tally["(runs)"] += 1; info["(most jumps in a run)"] = max(info["(most jumps in a run)"], M.used.count("r_jump"))
    return label, tally, wrong, info
if __name__ == "__main__":
    begun = time.time(); jobs = []; inputs = [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
    for n in sys.argv[4].split(","):
        if n == "all": jobs += [(k, inputs) for k in progs.A]
        elif n == "own": jobs += [("own:" + k, None) for k in own.OWN]
        elif n.startswith("set:"):
            i, k = map(int, n[4:].split("/")); jobs += [(p, None) for p in [p for p in sorted(glob.glob(str(TREE / "compiler/m2/editions/E3/tests/documents/*.json"))) if b'"call"' in Path(p).read_bytes()][i::k]]
        else: jobs.append((n, inputs))
    total, most, wrong, none = collections.Counter(), collections.Counter(), [], []; used = 0
    with ProcessPoolExecutor(2) as e:
        for label, a, w, info in e.map(work, jobs):
            if a is None: none.append((label, w)); continue
            used += 1; wrong += w; deepest = max(total["(deepest)"], a.pop("(deepest)", 0)); total += a; total["(deepest)"] = deepest
            for k, v in info.items(): most[k] = max(most[k], v) if "most" in k else most[k] + v
    for k, v in sorted({**total, **most}.items()): print("%-52s %d" % (k, v))
    print("programs", used, "not used", dict(collections.Counter(w for _, w in none)), "calls compared:", sum(v for k, v in total.items() if k[0] != "("), "differences:", len(wrong), "seconds: %.0f" % (time.time() - begun))
    for k, v in collections.Counter(str(x[2]) for x in wrong).items(): print("  ", k, v)
    seen = collections.Counter()
    for x in wrong:
        seen[str(x[2])] += 1
        if seen[str(x[2])] <= 2: print("   ", str(x)[:900])
