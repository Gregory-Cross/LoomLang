"""Programs whose waiting calls go deeper than the build's limit, as images of gcc on Linux and in the evaluator.
python3 -B deep.py TREE EVALUATOR NEW_FOLDER [OUT.json]"""
import importlib.util, json, os, secrets, sys
from pathlib import Path
sys.dont_write_bytecode = True
TREE, EVALUATOR, FOLDER = Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3]).resolve()
FOLDER.mkdir()
spec = importlib.util.spec_from_file_location("run", TREE / "compiler/m2/editions/E3/tests/run.py")
run = importlib.util.module_from_spec(spec); spec.loader.exec_module(run)
compiled = run.Compiled(TREE, FOLDER)
import a1_emit

def raw(d): return (json.dumps(d, separators=(",", ":"), ensure_ascii=False) + "\n").encode()

def start(name, definitions, profile, W=10**6, C=10**6, schedule="no-external-interruption"):
    d = dict(canonical="K0", hash="H0", profile=profile)
    c = dict(admission="A", admission_map="M", build="B", program="P", export="b", scope="serial-root", schedule=schedule, descriptors=d)
    return dict(batch="T", start=name, selection=["main", "r", 1], admissions=dict(h="input"), offered=["h"], builtin_pool=[],
                grant=dict(W=W, C=C), context=c, pool=dict(input=5, one=1), declarations={}, program=dict(entry="main", definitions=definitions))

# main(x) = f(x), f(x) = f(x) + 1: the call waits in the sum and never ends
def forever(profile, name="forever", **k):
    k = dict(W=1000, C=1000) | k
    return start(name, dict(main=dict(parameters=["x"], root="r", sites=dict(a=["local", "main.x"], r=["call", "f", ["a"]])),
        f=dict(parameters=["x"], root="r", sites=dict(a=["local", "f.x"], c=["call", "f", ["a"]], k=["literal", "one"], r=["prim", "add", ["c", "k"]]))), profile, **k)

# main and n-1 more definitions, each one adds 1 to the call of the next: n frames are open at once, and the run ends with a result
def chain(profile, n, **k):
    d = {}
    for i in range(1, n + 1):
        me = "main" if i == 1 else "d%d" % i
        d[me] = dict(parameters=["x"], root="r", sites=dict(a=["local", me + ".x"]) | (dict(c=["call", "d%d" % (i + 1), ["a"]]) if i < n else dict(c=["literal", "one"])) | dict(k=["literal", "one"], r=["prim", "add", ["c" if i < n else "a", "k"]]))
        if i == n: del d[me]["sites"]["c"]
    return start("chain-%d" % n, d, profile, **k)

def plan(site, visit, after, cause="stack guard"): return dict(selection=[*site, visit], after=after, cause=cause)

built = {}
def image(d, observer):
    key = a1_emit.prepare(raw(d), observer)[2]["subject"]
    if key not in built: built[key] = compiled.build(d["start"] + d["context"]["descriptors"]["profile"], d, "production", [])
    return run.Compiled.child(built[key], a1_emit.prepare(raw(d), observer)[1])

def last(out): return [json.loads(x) for x in out.splitlines()[-2:]]
def brief(answer):
    code, out, err = answer; two = last(out) if out else []
    return dict(exit=code, stderr=err, lines=out.count(b"\n"), event={k: two[0].get(k) for k in ("site", "visit", "phase")} if len(two) == 2 else None,
                stop=two[0].get("terminal", {}).get("stop") if len(two) == 2 else None, projection=two[-1].get("projection") if two else None)

if __name__ == "__main__":
    CASES = []
    for p in ("a3b-pair", "a4-pair"):
        CASES += [(p, "forever", forever(p)), (p, "chain-64", chain(p, 64)), (p, "chain-65", chain(p, 65)),
                  (p, "plan at f.c 3, hold", forever(p, schedule=plan(("f", "c"), 3, "hold"))),
                  (p, "plan at f.c 3, before-quote", forever(p, schedule=plan(("f", "c"), 3, "before-quote"))),
                  (p, "plan at f.c 3, commit", forever(p, schedule=plan(("f", "c"), 3, "commit"))),
                  (p, "plan at f.c 63, hold (the limit's own place)", forever(p, schedule=plan(("f", "c"), 63, "hold"))),
                  (p, "plan at f.c 63, hold, cause tea", forever(p, schedule=plan(("f", "c"), 63, "hold", "tea"))),
                  (p, "plan at f.c 63, before-quote", forever(p, schedule=plan(("f", "c"), 63, "before-quote"))),
                  (p, "plan at f.c 63, commit", forever(p, schedule=plan(("f", "c"), 63, "commit"))),
                  (p, "plan at f.c 64, hold (never reached)", forever(p, schedule=plan(("f", "c"), 64, "hold")))]
    report = []
    for p, name, d in CASES:
        for o in run.OBSERVERS:
            got, due = image(d, o), run.ask_evaluator(EVALUATOR, raw(d), o)
            row = dict(profile=p, case=name, observer=o, image=brief(got), evaluator=brief(due), same_bytes=got[1] == due[1])
            report.append(row); i, e = row["image"], row["evaluator"]
            print("%s | %s | %s | IMAGE exit %s, stderr %r, %d lines, stop %s at %s | EVALUATOR exit %s, %s, %d lines, %s | same bytes %s" % (p, name, o, i["exit"], i["stderr"], i["lines"], (i["projection"] or {}).get("stop"), i["event"], e["exit"], e["stderr"][:80], e["lines"], str(e["projection"])[:90], row["same_bytes"]))
    # the smallest allowance at which `forever` meets the limit
    for p in ("a3b-pair", "a4-pair"):
        for W in range(100, 200):
            code, out, err = image(forever(p, W=W, C=0), "ordinary")
            if b'"cause":"stack guard"' in out: print(p, "forever: smallest W with a stack guard, C=0:", W, "| at W", W - 1, brief(image(forever(p, W=W - 1, C=0), "ordinary"))["projection"]); break
    # the limit's line beside a plan's line of the same place
    for p in ("a3b-pair", "a4-pair"):
        for o in run.OBSERVERS:
            ends = [image(d, o)[1].splitlines()[-2:] for d in (forever(p), forever(p, schedule=plan(("f", "c"), 63, "hold")))]
            def paths(a, b, w=""):
                if type(a) is dict and type(b) is dict: return [q for k in sorted(set(a) | set(b)) for q in paths(a.get(k, "MISSING"), b.get(k, "MISSING"), w + "." + k)]
                return [] if a == b else ["%s: %s | %s" % (w, json.dumps(a), json.dumps(b))]
            print(p, o, "limit | plan: event line:", paths(*map(json.loads, (ends[0][0], ends[1][0]))), "last line:", paths(*map(json.loads, (ends[0][1], ends[1][1]))), "last line's bytes equal:", ends[0][1] == ends[1][1])
    if len(sys.argv) > 4: Path(sys.argv[4]).write_text(json.dumps(report, indent=1))
