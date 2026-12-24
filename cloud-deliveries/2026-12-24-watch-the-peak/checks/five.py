"""Five runs in which something is shared, dies late or is held by a waiting call, and awkward records. The expected sums were worked out by hand
and written here before the first run of this file. usage: five.py ALIVE.py EVALUATOR TWINS_FOLDER [FOLDER to keep the starts in]"""
import json, os, subprocess, sys, tempfile
T, E, W = sys.argv[1:4]; tmp = sys.argv[4] if len(sys.argv) > 4 else tempfile.mkdtemp(); os.makedirs(tmp, exist_ok=True); bad = 0
def start(name, defs, W=1000, C=100, **more):
    return {"batch": "five", "start": name, "context": {"admission": "A0", "admission_map": "M0", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"},
            "export": "b", "program": "P0", "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": {"seven": 7, "one": 1, "three": 3}, "admissions": {"input": "seven"},
            "offered": ["input"], "grant": {"W": W, "C": C}, "declarations": [], "program": {"entry": "main", "definitions": defs}, "selection": ["main", next(iter(defs["main"]["sites"])), 1], "builtin_pool": [], **more}
def own(sites):
    """A site may stand in one place only (but for two equal operands): give each further place its own copy of a leaf."""
    seen, out = {}, dict(sites)
    def leaf(n, parent):
        if not isinstance(n, str) or n not in sites or sites[n][0] not in ("local", "literal"): return n
        k = seen[n] = seen.get(n, 0) + 1
        if k == 1: return n
        out[f"{n}-{k}"] = sites[n]; return f"{n}-{k}"
    def walk(x, parent): return [walk(y, parent) for y in x] if isinstance(x, list) else leaf(x, parent)
    for s, n in sites.items():
        if n[0] not in ("local", "literal"): k = 2 if n[0] in ("prim", "call") else 1; out[s] = n[:k] + [walk(x, s) for x in n[k:]]
    return out
def d(params, root, **sites): return {"parameters": params, "root": root, "sites": own(sites)}
def L(n): return ["local", n]
RUNS = {
 # ⟨(let a = ⟨x,x⟩ in let b = option.1(a) in b), ⟨x⟩⟩: a's name ends, b's value still holds it
 "late": (start("late", {"main": d(["x"], "r", r=["tuple", ["a", "o"]], a=["let", "p", "b"], p=["tuple", ["x1", "x1"]], b=["let", "c", "rb"], c=["case", "option", 1, "ra"], ra=L("main.a"), rb=L("main.b"), x1=L("main.x"), o=["tuple", ["x1"]])}),
          [1, 4, 6, 8, 11], [1, 4, 6, 8, 11], [1, 4, 6, 8, 11]),
 # ⟨⟨x⟩, f(x)⟩, f(y) = y+y: a waiting operand and a name are kept; two equal peaks, the first counts
 "operand": (start("operand", {"main": d(["x"], "r", r=["tuple", ["o", "c"]], o=["tuple", ["x1"]], c=["call", "f", ["x1"]], x1=L("main.x")), "f": d(["y"], "s", s=["prim", "add", ["y1", "y1"]], y1=L("f.y"))}),
          [1, 3, 6, 10, 10], [1, 3, 6, 10, 10], [1, 3, 6, 10, 10]),
 # let t = ⟨x,x,x⟩ in case option.1(x) of option.1(p) → g(p); g(y) = h(y); h(z) = ⟨z,z⟩: last place inside a let and a branch
 "chain": (start("chain", {"main": d(["x"], "t", t=["let", "p", "k"], p=["tuple", ["x1", "x1", "x1"]], k=["case_of", "c", "option", [[1, "g"]], "x1"], c=["case", "option", 1, "x1"], g=["call", "g", ["rp"]], rp=L("main.k.b0"), x1=L("main.x")),
          "g": d(["y"], "c", c=["call", "h", ["y1"]], y1=L("g.y")), "h": d(["z"], "p", p=["tuple", ["z1", "z1"]], z1=L("h.z"))}), [1, 5, 7, 9, 11, 14], [1, 5, 7, 4], [1, 5, 7, 9, 12]),
 # k(option.1(⟨x⟩)), k(option.1(v)) = ⟨v, m(v)⟩, m(w) = ⟨w,w⟩: the hidden parameter stands beside the rule's variable
 "rule": (start("rule", {"main": d(["x"], "r", r=["call", "k", ["c"]], c=["case", "option", 1, "o"], o=["tuple", ["x1"]], x1=L("main.x")),
          "k": {"parameters": ["p"], "rules": [{"patterns": [["con", "option", 1, [["var", "v"]]]], "body": "t"}, {"patterns": [["var", "z"]], "body": "e"}], "sites": own({"t": ["tuple", ["v1", "m"]], "m": ["call", "m", ["v1"]], "v1": L("k.r0.v"), "e": L("k.r1.z")})},
          "m": d(["w"], "p", p=["tuple", ["w1", "w1"]], w1=L("m.w"))}), [1, 3, 5, 7, 11, 14, 13], [1, 3, 5, 9, 12, 11], [1, 3, 5, 7, 11, 14, 13]),
 # let r = (let d = (x+x) divmod 3 in d[1]) in f(r) + f(r), f(y) = y+y: the remainder outlives its pair; the first answer waits
 "rest": (start("rest", {"main": d(["x"], "r", r=["let", "d", "e"], d=["let", "q", "g"], q=["prim", "divmod", ["s", "three"]], s=["prim", "add", ["x1", "x1"]], x1=L("main.x"), three=["literal", "three"], g=["get", "rd", "one"], rd=L("main.d"), one=["literal", "one"],
          e=["prim", "add", ["c", "c"]], c=["call", "f", ["rr"]], rr=L("main.r")), "f": d(["y"], "s", s=["prim", "add", ["y1", "y1"]], y1=L("f.y"))}), [1, 5, 13, 6, 9, 10, 13, 13], [1, 5, 13, 6, 9, 10, 13, 13], [1, 5, 13, 6, 9, 10, 13, 13]),
}
def tool(*a): p = subprocess.run([sys.executable, T, *map(str, a)], capture_output=True, text=True); return p.returncode, p.stdout, p.stderr
def record(s, name):
    f = f"{tmp}/{name}.json"; raw = json.dumps(s, ensure_ascii=False).encode(); open(f, "wb").write(raw)
    p = subprocess.run([E, f"{s['batch']}/{s['start']}", "ordinary", "program-stdin", str(len(raw))], input=raw, capture_output=True); r = f"{tmp}/{name}.jsonl"; open(r, "wb").write(p.stdout); return f, r
def say(name, got, want):
    global bad; ok = got == want; bad += not ok; print(f"{'ok   ' if ok else 'WRONG'} {name}: {got}" + ("" if ok else f"   by hand: {want}"))
def sums(out): return [int(r[-1]) for r in (x.replace("<- peak", "").replace("refused or stopped", "").split() for x in out.split("\n")[1:] if x[:5].strip().isdigit()) if int(r[-2])]
for name, (s, *want) in RUNS.items():
    f, r = record(s, name)
    for way, w in zip(("keep", "go", "go-not-first"), want):
        _, out, err = tool(f, r, "--table", "--last-call", way); say(f"{name}, {way}", sums(out) or err, w)
        j = json.loads(tool(f, r, "--json", "--last-call", way)[1]); say("  its peak", j["peak"], max(w))
# awkward ends of a record
f, r = f"{tmp}/chain.json", f"{tmp}/chain.jsonl"; whole = open(r, "rb").read()
def ending(raw, f=f): open(f"{tmp}/x", "wb").write(raw); c, out, err = tool(f, f"{tmp}/x", "--json"); return json.loads(out)["ending"] if out.strip() else err.strip()
ls = whole.split(b"\n"); say("whole", ending(whole), "result"); say("the last line is missing", ending(b"\n".join(ls[:-2]) + b"\n"), "broken off"); say("half of the last line", ending(whole[:-40]), "broken off"); say("empty", ending(b""), "broken off")
# a step that is refused for construction asks for more than ever passed, and doesn't count
s = json.loads(json.dumps(RUNS["chain"][0])); s["grant"]["C"] = 8; s["start"] = "short"; f2, r2 = record(s, "short"); j = json.loads(tool(f2, r2, "--json")[1]); say("a refused request doesn't count", (j["peak"], j["ending"]), (11, "stopped: construction"))
# the pair: does it say that the number needs the start?
g = {n: record(json.load(open(f"{W}/{n}.json")), n) for n in ("round", "waits")}
same = open(g["round"][1], "rb").read().replace(b"round", b"") == open(g["waits"][1], "rb").read().replace(b"waits", b"")
out = tool(g["waits"][0], g["waits"][1])[1]; say("the record of `waits` with the start of `round`, and with its own", (tool(g["round"][0], g["waits"][1], "--json")[1][:9], tool(*g["waits"], "--json")[1][:10]), ('{"peak":3', '{"peak":99'))
say("the answer itself says that it needs the start", "this start" in out, True); say("one file alone: says what is missing", "record" in tool(g["waits"][0])[2], True)
print(f"{bad} wrong"); sys.exit(bool(bad))
