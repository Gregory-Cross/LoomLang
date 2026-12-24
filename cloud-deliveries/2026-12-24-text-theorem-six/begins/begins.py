"""begins.py CHECKER K/N SEEDS: random starts, with faults of every kind that keeps a start from its entry, on real images; and what Begins.lean says of each.
Counts pairs (said, seen). Seen: the exit, and `kind` of the last line. FAULT=1..4 plants a fault in the runtime."""
import sys, json, random, copy, collections, os
from concurrent.futures import ThreadPoolExecutor
os.environ.setdefault("TREE", "e4")
import lab
from pathlib import Path
import subprocess, tempfile
checker, part, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); k, m = map(int, part.split("/"))
T = lab.S / "e4/reference/lean/E4-text/texts"
FAULTS = {0: (), 1: [("m1_runtime.c", 'if (!o->work || !o->construction) { ++grounds; cause="missing-required-grant"; }', "")],
          2: [("m1_runtime.c", 'if (grounds>1) {', 'if (grounds>2) {')],
          3: [("m1_runtime.c", '++grounds; cause="visit-zero";', '')],
          4: [("m1_runtime.c", "grounds+=r.root_faults;", "grounds+=1;")]}
edits = FAULTS[int(os.environ.get("FAULT", "0"))]
def start(d, observer): return json.loads(lab.a1_emit.prepare(lab.raw(d), observer)[1])
def change(r, o, d, how):
    defs = d["program"]["definitions"]; f = r.choice(list(defs)); s = r.choice(list(defs[f]["sites"])); labels = list(o["pool"])
    if how == "visit": o["selection"][2] = 0
    elif how == "place": o["selection"][:2] = r.choice([[f, s], [f, "entry"], ["nobody", "entry"], [f, "nowhere"], ["nobody", s]])
    elif how == "grant": o["grant"].pop(r.choice("WC"), None)
    elif how == "handle": o["offered"] = ["zz"]
    elif how == "digest": o["subject"] = "0" + o["subject"][1:]
    elif how == "declared":
        x = o["declarations"]
        if isinstance(x, dict): x["zz"] = 3
        else: x.append(["zz", 3])
    elif how == "schedule": o["context"]["schedule"] = {"selection": [r.choice([f, "nobody"]), r.choice([s, "entry", "nowhere"]), r.choice([0, 1, 1, 2])], "after": r.choice(["before-quote", "hold", "commit"]), "cause": "plan"}
    elif how == "input":
        i = o["admissions"].get(o["offered"][0]); c = r.choice([["option", 2, 5], ["option", 3, 1], ["nochoice", 2, 1], ["nochoice", 2, 7], ["order", 3, 2], ["a", 2, 1]])
        o["pool"]["below"] = 77; o["pool"]["wrong"] = ["case", *c, "below"]; o["pool"]["two"+"fold"] = ["tuple", ["wrong", "wrong"]]
        o["admissions"]["h2"] = r.choice(["wrong", "twofold"]); o["offered"] = ["h2"] if o["offered"] != ["zz"] else ["zz"]
    elif how == "reserved":
        o["pool"]["below2"] = 78; o["pool"]["w2"] = ["case", *r.choice([["option", 2, 5], ["truth", 2, 1], ["nochoice", 2, 1]]), "below2"]; o["builtin_pool"] = r.choice([["w2"], ["w2", "w2"], ["w2", labels[0]]])
    elif how == "label": o["admissions"]["h9"] = "nolabel"
    elif how == "none": pass
HOW = "none visit place grant handle digest declared schedule input reserved label".split()
WEIGHT = [2, 2, 5, 2, 2, 1, 1, 4, 4, 3, 1]
names = sorted(p.stem for p in T.glob("*.json"))[k::m]; seen = collections.Counter(); bad = []
def one(job):
    f, o = job; w = json.dumps(o, separators=(",", ":"), ensure_ascii=False).encode() + b"\n"
    r, a = os.pipe(); b, c = os.pipe()
    p = subprocess.run([str(f)], input=w, capture_output=True, pass_fds=(a, c), env=dict(LOOM_M1_READY=str(a), LOOM_M2_LIVE=str(c), LOOM_M2_CHALLENGE="0" * 32), timeout=60)
    for x in (r, a, b, c): os.close(x)
    l = p.stdout.splitlines(); kind = json.loads(l[-1]).get("kind") if l else None
    return ("exit %d" % p.returncode, {"pre-entry": "report", "public-projection": "run"}.get(kind, str(kind)), len(l), p.stderr.decode()[-120:].strip())
with tempfile.TemporaryDirectory() as tmp:
    jobs, ask = [], []
    for name in names:
        d = json.loads((T / (name + ".json")).read_bytes()); f = lab.image(d, harness=False, edits=edits)
        for i in range(n):
            r = random.Random(f"{name} {i}"); o = start(d, r.choice(["ordinary", "linked-exact", "linked-exact"])); how = r.choices(HOW, WEIGHT, k=r.choice([1, 1, 2, 3]))
            for h in how: change(r, o, d, h)
            q = Path(tmp, f"{name}-{i}.json"); q.write_text(json.dumps(o, separators=(",", ":"), ensure_ascii=False)); jobs.append((f, o, name, how)); ask.append(f"{q} {T/(name+'.c.txt')}\n")
    l = Path(tmp, "list"); l.write_text("".join(ask)); said = subprocess.run([checker, "--begins", str(l)], capture_output=True, text=True).stdout.splitlines()
    assert len(said) == len(jobs)
    with ThreadPoolExecutor(2) as pool: got = list(pool.map(one, [j[:2] for j in jobs]))
for (f, o, name, how), s, g in zip(jobs, said, got):
    due = s if s in ("run", "report") else "none"
    ok = (g[0] == "exit 0" and g[1] == due and (due != "report" or g[2] == 1)) or (g[0] != "exit 0")
    seen[s, g[0], g[1]] += 1
    if not ok or (g[0] != "exit 0" and due != "none"): bad.append((ok, name, how, s, g))
for x, c in sorted(seen.items()): print(c, *x)
print("starts", len(jobs), "contradictions", sum(not b[0] for b in bad))
for b in [b for b in bad if not b[0]][:4] + [b for b in bad if b[0]][:4]: print(b)
