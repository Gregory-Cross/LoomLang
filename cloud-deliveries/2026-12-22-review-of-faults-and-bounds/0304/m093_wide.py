"""m093_wide.py BASE FAULTDIR PROBE_BASE PROBE_FAULTDIR REPO SEEDS : looks for a run in which M093 (or a control C1, C2) changes stdout, stderr or exit.
Generated programs (bound: SEEDS programs, tree depth 4, 2 definitions, every grant W from 1 up to the first return or 25 values, C from 0 1 3 60) in which add and sub stand
inside open subjects, tuples, calls, lets and other operands, with a random selection and in a third of them a random schedule; then the repository's program suites (older profiles).
Every counted run is one in which the unchanged evaluator refuses an add or a sub for work, the only place M093 touches; the others are counted apart.
Also with standard output closed for writing (/dev/full)."""
import json, random, subprocess, sys
from collections import Counter
base, fd, pbase, pfd, repo, seeds = sys.argv[1:6] + [int(sys.argv[6])]
def run(exe, name, obs, b, sink=None):
    if sink:
        with open(sink, "wb") as f: p = subprocess.run([exe, name, obs, "program-stdin", str(len(b))], input=b, stdout=f, stderr=subprocess.PIPE, timeout=30); return p.returncode, b"", p.stderr
    p = subprocess.run([exe, name, obs, "program-stdin", str(len(b))], input=b, capture_output=True, timeout=30); return p.returncode, p.stdout, p.stderr
def program(r):
    sites = {}
    def new(defn, depth, bs, op=False):
        n = "%s%d" % (defn, len(sites)); sites[n] = None
        kinds = ["local","lit"] if depth == 0 else ["add","sub","add","sub","tuple","call","let","of","compare","length","get","local","lit"]
        if op: kinds = [k for k in kinds if k not in ("of","let")]
        k = r.choice(kinds); go = lambda b=bs, o=False: new(defn, depth-1, b, o)
        if k == "local": v = ["local", r.choice(bs)]
        elif k == "lit": v = ["literal", r.choice(["v0","v1","v2","v9","x","e","none"])]
        elif k in ("add","sub","compare"): v = ["prim", k, [go(o=True), go(o=True)]]
        elif k == "tuple": v = ["tuple", [go() for _ in range(r.randint(0,3))]]
        elif k == "call" and defn == "d": v = ["call", "f", [go(), go()]]
        elif k == "call": v = ["case","option",r.randint(0,1),go()]
        elif k == "let": v = ["let", go(), go(bs+["%s.%s" % (defn, n)])]
        elif k == "of": v = ["case_of", go(), r.choice(["option","order"]), [[0, go(bs+["%s.%s.b0" % (defn, n)])]], go()]
        elif k == "length": v = ["length", go(o=True)]
        else: v = ["get", go(o=True), go(o=True)]
        sites[n] = v; return n
    root = new("d", 4, ["d.p"]); d = dict(sites); sites.clear(); fr = new("f", 3, ["f.q","f.s"]); f = dict(sites)
    x = r.choice([3, 200, ["tuple",["v1","v2"]], ["case","option",2,1,"v9"]])
    priced = [("d",k,1) for k, v in d.items() if v[0] not in ("let","case_of")] + [("f",k,1) for k, v in f.items() if v[0] not in ("let","case_of")] + [("d","entry",1)]
    sched = "no-external-interruption" if r.random() < .67 else {"selection": list(r.choice(priced)), "after": r.choice(["before-quote","hold","commit"]), "cause": "c"}
    return {"admissions":{"h":"x"},"batch":"W","builtin_pool":["e","none"],"context":{"admission":"A0","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},"export":"b","program":"P","schedule":sched,"scope":"serial-root"},
      "declarations":[],"grant":{},"offered":["h"],"pool":{"e":["tuple",[]],"none":["case","option",2,0,"e"],"v0":0,"v1":1,"v2":2,"v9":9,"x":x},
      "program":{"definitions":{"d":{"parameters":["p"],"root":root,"sites":d},"f":{"parameters":["q","s"],"root":fr,"sites":f}},"entry":"d"},"selection":list(r.choice(priced)),"start":"w"}
hit, seen, ends = Counter(), Counter(), Counter()
def refused_here(out):
    for l in out.splitlines():
        if b'"private-event"' in l:
            j = json.loads(l)
            if j["event"] in ("add","sub") and j["phase"] == "WorkCheck" and not any("contributions" in str(f) for f in j["fragments"][:1]):
                return [len([1 for m in out.splitlines() if b"analysis-subject-cut" in m]) > 0]
    return None
def trial(b, name, obs, kind):
    t = run(base, name, obs, b); at = refused_here(t[1])
    ends["exit %d" % t[0]] += 1
    if at is None: seen["not at M093's place"] += 1; return t
    seen[kind + (" inside open subjects" if at[0] else "")] += 1
    for m in ("M093","C1","C2"):
        if run(fd+"/"+m, name, obs, b) != t: hit[m, kind] += 1
    pt = run(pbase, name, obs, b)
    for m in ("M093","C1","C2"):
        if run(pfd+"/"+m, name, obs, b) != pt: hit[m, kind + ", probe image"] += 1
    full = run(base, name, obs, b, "/dev/full"); ends["/dev/full exit %d" % full[0]] += 1
    for m in ("M093","C1","C2"):
        if run(fd+"/"+m, name, obs, b, "/dev/full") != full: hit[m, kind + ", /dev/full"] += 1
    return t
r = random.Random(304); n = 0
for s in range(seeds):
    d = program(r)
    for W in range(1, 400):
        d["grant"] = {"C": r.choice([0,1,3,60]), "W": W}
        b = json.dumps(d, separators=(",",":")).encode(); n += 1
        t = trial(b, "W/w", r.choice(["ordinary","linked-exact"]), "generated a3b")
        if t[0] != 0 or b'"result"' in t[1].splitlines()[-1] or b'"failure":' in t[1].splitlines()[-1] or b'"cause":"c"},"' in t[1].splitlines()[-1]: break
        if W > 25: break
for suite in ("b13-program","a3b-program","b14-program","b15-program","b8-program","b6-program"):
    for st in json.load(open(repo+"/reference/ocaml/"+suite+"-starts.json")):
        b = json.dumps(st, ensure_ascii=False, separators=(",",":")).encode()
        name = st.get("fixture_key") or "%s/%s" % (st["batch"], st["start"])
        if st.get("reading"): name += "/" + st["reading"]
        for obs in ("ordinary","linked-exact"): trial(b, name, obs, suite + " " + st["context"]["descriptors"]["profile"]); n += 1
print("runs of the unchanged evaluator", n, dict(ends)); print("where", dict(seen)); print("noticed", {"%s, %s" % k: v for k, v in sorted(hit.items())} or "never")
