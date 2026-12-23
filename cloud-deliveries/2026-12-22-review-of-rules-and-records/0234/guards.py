"""Rule 20 (guards, separate trial) against the reference's b15 route (profile b4-pair with guard_mode), as far as comparable.
usage: python3 -B guards.py REPO EVALUATOR [--swap]     --swap: planted fault, conditions before membership checks"""
import json, pathlib, subprocess, sys, collections, random
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import deval, normal
STATE = {"invoked": "reached", "accepted": "accept", "rejected": "reject", "unpaid-quote": "unpaid", "body-cut": "cut-in-test", "propagated-failure": "test-failed"}
def ref(exe, d, obs):
    b = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode(); key = d.get("fixture_key") or d["batch"] + "/" + d["start"]
    r = subprocess.run([exe, key, obs, "program-stdin", str(len(b))], input=b, capture_output=True, timeout=30)
    return r.returncode, [json.loads(x) for x in r.stdout.splitlines()], r.stderr.decode()
def start(d):
    pool = {l: e if isinstance(e, int) else e if e[0] == "tuple" else ["case", e[1], e[3], e[4]] for l, e in d["pool"].items()}
    defs, G, lits = {}, {}, []
    for f, D in d["program"]["definitions"].items():
        S = {}; bind = {f + "." + p: ("p", f, p) for p in D["parameters"]}
        for i, r in enumerate(D.get("rules", [])):
            def vs(p): return [p[1]] if p[0] == "var" else [v for q in p[3] for v in vs(q)]
            bind.update({"%s.r%d.%s" % (f, i, v): ("r", f, i, v) for p in r["patterns"] for v in vs(p)})
        for o, n in D["sites"].items():
            if n[0] == "let": bind[f + "." + o] = ("l", f, o)
            if n[0] == "case_of": bind.update({"%s.%s.b%d" % (f, o, i): ("b", f, o, i) for i in range(len(n[3]))})
        for o, n in D["sites"].items():
            if n[0] == "local": n = ["local", bind[n[1]]]
            if n[0] == "literal": lits.append(n[1])
            if n[0] == "call": G.update({(f, o, int(i) + 1): t for i, t in (n[3] if len(n) > 3 else {}).items()}); n = n[:3]
            S[o] = n
        defs[f] = dict(params=D["parameters"], sites=S, conditions=[(c["test"], c["on"]) for c in D.get("conditions", [])])
        if "root" in D: defs[f]["root"] = D["root"]
        else: defs[f]["rules"] = [(r["patterns"], r["body"]) for r in D["rules"]]
    return dict(pool=pool, defs=defs, entry=d["program"]["entry"], input=d["admissions"][d["offered"][0]], literals=lits, builtin=[], grant=(d["grant"]["W"], d["grant"]["C"]), selection=d["selection"], schedule=None, guards=G)
def norm_ref(rows, obs):
    """events and matcher rows by normal.reference; guard rows added in place"""
    out = []; keep = {}
    for r in rows:
        if r.get("transition") == "call-ready": out.append(("ready", (r["definition"], r["occurrence"], r["visit"], r["activation"]), r["target"], [normal.operand(o) for o in r["ready_arguments"]], r["committed_prefix"]))
        elif r.get("transition") == "guard-test": t = r["trigger"]; c = r["check"]; out.append(("guard", (t["definition"], t["occurrence"], t["visit"], t["activation"]), "%s(%d)" % (c["kind"], c["position"]), r["test"], STATE[r["state"]], r["committed_prefix"]))
        elif r["kind"] == "private-event":
            r = json.loads(json.dumps(r).replace('"phase": "Hold"', '"phase": "FullHold"'))
            if r["event"] == "test-call": r["source"]["operands"] = [dict(reference=a["reference"], paid_event=a["origin"]) for a in r["source"]["reused_arguments"]]
            out.append(normal.reference([r], obs)[0][0])
        elif r["kind"] == "private-structure":
            if r["transition"] == "rule-selection" and "ready_arguments" not in r and "reused_arguments" in r: r["ready_arguments"] = [dict(reference=a["reference"], paid_event=a["origin"]) for a in r["reused_arguments"]]
            out.append(normal.reference([r], obs)[0][0])
    p = rows[-1]["projection"]; f = p.get("failure"); q = f and f["payload"]
    end = ("return", p["result"]) if "result" in p else ("failure", q["definition"], q["arguments"], "%s(%d)" % (q["check"]["kind"], q["check"]["position"]) if "check" in q else None) if f else ("cut", p["stop"]["axis"])
    return out, (end, (p["selected_debit"], p["available"]) if obs == "linked-exact" else None)
def norm_mine(res, obs):
    ev, _ = normal.mine(dict(rows=[r for r in res["rows"] if r["kind"] not in ("ready", "guard")], end=res["end"] if res["end"]["end"] != "guard-failure" else dict(res["end"], end="failure")), obs); it = iter(ev); out = []
    for r in res["rows"]:
        if r["kind"] == "ready": out.append(("ready", r["trig"], r["target"], [(a, b, None) for a, b in r["args"]], r["prefix"]))
        elif r["kind"] == "guard": out.append(("guard", r["trig"], r["tag"], r["test"], r["state"], r["prefix"]))
        else: out.append(next(it))
    e = res["end"]; end = ("return", normal.content(e["result"])) if e["end"] == "return" else ("cut", e["axis"]) if e["end"] == "cut" else ("failure", e["target"], [normal.content(a) for a in e["args"]], e.get("check"))
    return out, (end, (list(e["selected_debit"]), list(e["selected_available"])) if obs == "linked-exact" else None)
def same(exe, d, obs):
    code, rows, err = ref(exe, d, obs); assert code == 0, err
    a, b = norm_mine(deval.run(start(d)), obs), norm_ref(rows, obs)
    for i, (x, y) in enumerate(zip(a[0], b[0])):
        if x != y: return "row %d\n     mine %s\n     ref  %s" % (i, x if isinstance(x, tuple) else {k: v for k, v in x.items() if v != (y.get(k) if isinstance(y, dict) else None)}, y if isinstance(y, tuple) else {k: v for k, v in y.items() if not isinstance(x, dict) or v != x.get(k)})
    return None if len(a[0]) == len(b[0]) and a[1] == b[1] else "end %s %s %d %d" % (a[1], b[1], len(a[0]), len(b[0]))
if __name__ == "__main__":
    repo, exe = sys.argv[1:3]; n = collections.Counter(); bad = []
    if "--swap" in sys.argv:
        g0 = deval.Ev.guards; src = open(H / "deval.py").read().replace('for tag, g, pos in checks:', 'for tag, g, pos in checks[::-1]:'); ns = {}; exec(compile(src, "swapped", "exec"), ns); deval = type("M", (), ns); deval.run = staticmethod(ns["run"])
    for d in json.load(open(repo + "/reference/ocaml/b15-program-starts.json", encoding="utf-8")):
        if any(D.get("result_check") for D in d["program"]["definitions"].values()): n["result check, outside rule 20"] += 1; continue
        code, rows, err = ref(exe, d, "linked-exact")
        if rows and rows[0]["kind"] == "pre-entry": n["pre-entry"] += 1; continue
        n["compared starts"] += 1; W = d["grant"]["W"]
        for w in range(0, W + 1):
            for o in ("ordinary", "linked-exact"):
                e = dict(d, grant={"W": w, "C": 0}); n["runs"] += 1
                r = same(exe, e, o)
                if r: bad.append((d["start"], w, o, r))
    print(dict(n)); print("DIFFERENT", len(bad)); [print("  ", *b) for b in bad[:6]]
    # nested reach of one written guarded call inside its own test
    base = json.load(open(repo + "/reference/ocaml/b15-program-starts.json", encoding="utf-8"))[2]
    d = json.loads(json.dumps(base));
    d["program"] = {"entry": "d0", "definitions": {"d0": {"parameters": ["p0"], "root": "n0", "sites": {"n0": ["call", "h", ["n1"], {}], "n1": ["local", "d0.p0"]}, "conditions": []},
        "h": {"parameters": ["p"], "root": "s", "sites": {"s": ["call", "f", ["a"], {"0": "t"}], "a": ["local", "h.p"]}, "conditions": []},
        "f": {"parameters": ["p"], "root": "r", "sites": {"r": ["literal", "v4"]}, "conditions": []},
        "t": {"parameters": ["p"], "rules": [{"patterns": [["con", "ch0", 1, [["var", "y"]]]], "body": "c"}, {"patterns": [["var", "z"]], "body": "k"}], "sites": {"c": ["call", "h", ["b"], {}], "b": ["local", "t.r0.y"], "k": ["literal", "v4"]}, "conditions": []}}}
    d["admissions"] = {"h0": "v7"}; d["selection"] = ["h", "s", 1]; d["grant"] = {"W": 100, "C": 0}
    for dd in (d,):
        code, rows, err = ref(exe, dd, "linked-exact")
        if code: print("nested: exit", code, err.strip()[:300]); sys.exit(1)
        print("nested, reference: written call h.s as (visit, activation, commit):", [(r["visit"], r["activation"], r["terminal"]["commit"]["commit_ordinal"]) for r in rows if r["kind"] == "private-event" and r["site"] == "h.s"], "linked", rows[-1]["projection"])
        m = deval.run(start(dd)); print("nested, rule 20:   written call h.s as (visit, activation, commit):", [(r["loc"][2], r["loc"][3], r["ordinal"]) for r in m["rows"] if r["kind"] == "event" and r["loc"][:2] == ("h", "s")], "linked", m["end"]["selected_debit"], m["end"]["selected_available"])
    sys.exit(1 if bad else 0)
