"""The documents of 0287 as compiled programs, whole records against the reference evaluator.
python3 -B stops_0287.py REPO REF NEW_FOLDER DOCUMENTS.jsonl...
A program without rules is taken as it is. The loop of S01 to S10 has two heads, `order` number 1 and a general one. `unruled` writes the same choice
as an analysis: one more read (`subject`) for each turn, every other site and visit unchanged. A program with another rule is not compiled.
For each document, under both observers and in both builds: the whole output must equal the evaluator's bytes, with exit 0 and no message. For a
document that the evaluator refuses, the compiled side must refuse too, before any record. Then every paid event of one program is stopped at each
point. The planted faults are edits of the C text; each must be seen."""
import collections, concurrent.futures as cf, copy, hashlib, json, sys, time
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import linux_images, ref
A = linux_images.load(sys.argv[1]); REF, OUT = sys.argv[2], Path(sys.argv[3])
import a1_emit
OBSERVERS, MODES, POINTS = ("ordinary", "linked-exact"), ("development", "production"), ("before-quote", "hold", "commit")
def unruled(d):
    d = copy.deepcopy(d)
    for n, f in d["program"]["definitions"].items():
        if "rules" not in f: continue
        r = f.pop("rules"); heads = [x["patterns"] for x in r]
        if len(r) != 2 or heads[0][0] != ["con", "order", 1, []] or any(p[0] != "var" for p in heads[0][1:] + heads[1]): return None
        names = {}
        for i, h in enumerate(heads):
            names.update({"%s.r%d.%s" % (n, i, p[1]): "%s.%s" % (n, q) for p, q in zip(h, f["parameters"]) if p[0] == "var"})
        f["sites"] = {k: (["local", names.get(v[1], v[1])] if v[0] == "local" else v) for k, v in f["sites"].items()}
        f["sites"].update(subject=["local", n + "." + f["parameters"][0]], pick=["case_of", "subject", "order", [[1, r[0]["body"]]], r[1]["body"]])
        f["root"] = "pick"
    return d
def events(out): return [r for r in ref.records(out) if r["kind"] == "private-event"]
def program(d): return hashlib.sha256(json.dumps([d["program"], d["declarations"], d["pool"], d["context"]["descriptors"], d["builtin_pool"]], sort_keys=True).encode()).hexdigest()
def compiled(image, d, o):
    try: wire = a1_emit.prepare(A.raw(d), o)[1]
    except ValueError as e: return "refused by the reader", str(e)
    code, out, err, live = linux_images.child(image, wire)
    if out == "" and code == 2: return "refused by the program", err.strip()
    gone = live["blocks_allocated"] == live["blocks_freed"] and live["owners_acquired"] == live["owners_released"] and live["evidence"] == "ok"
    return (code, err, gone), out.encode()
def main():
    OUT.mkdir(); began = time.time(); build = A.workshop(OUT)[0]
    docs, count = [], collections.Counter()
    for f in sys.argv[4:]:
        for l in open(f, encoding="utf-8"):
            d = json.loads(l); u = unruled(d); kind = "not compiled (rules)" if u is None else "as it is" if u == d else "rewritten"
            count[kind] += 1
            if u is not None: docs.append((d["start"], kind, u))
    plain = {}
    for name, _, d in docs:
        h = copy.deepcopy(d); h["context"]["schedule"] = "no-external-interruption"; plain.setdefault(program(d), h)
    sweep = next((p for p, h in plain.items() if "loop" in h["program"]["definitions"]), list(plain)[-1])
    whole = events(ref.run(REF, plain[sweep])[1])
    for e in whole:
        for q in POINTS:
            d = copy.deepcopy(plain[sweep]); d["context"]["schedule"] = dict(selection=[e["definition"], e["occurrence"], e["visit"]], after=q, cause="sweep"); docs.append(("sweep", "sweep", d))
    with cf.ThreadPoolExecutor(4) as pool:
        made = dict(zip(((p, m) for p in plain for m in MODES), pool.map(lambda x: build(x[0], plain[x[0]], x[1], []), [(p, m) for p in plain for m in MODES])))
        def one(job):
            (name, kind, d), o = job; code, out, err = ref.run(REF, d, o); rows = []
            for m in MODES:
                state, got = compiled(made[program(d), m], d, o)
                if code: ok = isinstance(state, str) and out == b""; end = "both refuse: evaluator %r, compiled side %s %r" % (err.strip(), state, got)
                else:
                    ok = state == (0, "", True) and got == out; last = ref.records(out)[-1]["projection"]
                    end = "cut " + last["stop"]["axis"] if "axis" in last.get("stop", {}) else "stop " + d["context"]["schedule"]["after"] if "stop" in last else "return" if "result" in last else str(last)
                rows.append((ok, kind, end, name))
            return rows
        rows = [r for x in pool.map(one, [(d, o) for d in docs for o in OBSERVERS]) for r in x]
        for (kind, end), n in sorted(collections.Counter((r[1], r[2]) for r in rows).items()): print("%5d runs  %-10s %s" % (n, kind, end))
        bad = [r for r in rows if not r[0]]
        print("documents", dict(count), "sweep: %d events x 3 points" % len(whole), "programs", len(plain), "images", len(made), "different", len(bad), bad[:3])
        plants = {"the cause is the tool's own": ("e.state=AFTER; e.cause=r->o->stop_cause;", "e.state=AFTER;"),
                  "the visit is not asked for": ("&& clamped(o->stop_visit)==r->im->visits[i];\n}\n#define", ";\n}\n#define"),
                  "the hold is not a boundary": ("bool here=!e->before && HOLDS(r,e->i);", "bool here=false;")}
        if all(e["visit"] == 1 for e in whole): del plants["the visit is not asked for"]  # it can't show without a second visit
        jobs = [d for d in docs if d[1] == "sweep"]; images = list(pool.map(lambda x: build(x[0], plain[sweep], "production", [("m1_runtime.c", *x[1])]), plants.items()))
        for name, image in zip(plants, images):
            differ = sum(pool.map(lambda j: compiled(image, j[2], "ordinary")[1] != ref.run(REF, j[2])[1], jobs)); print("planted: %s: %d of %d sweep runs differ" % (name, differ, len(jobs))); bad += [] if differ else [name]
    print("seconds %.0f" % (time.time() - began), "FAILED" if bad else "all agree"); return bool(bad)
if __name__ == "__main__": sys.exit(main())
