"""shelf.py EVALUATOR SCRATCH-CLONE: writes examples/14-changing-table into the scratch clone and brings the catalogue up to it."""
import hashlib, json, pathlib, random, re, subprocess, sys
import kit, programs as P
from kit import K, L
NONE = L(K("option", 0, ()))
low = lambda a, b, yes, no: ("of", ("cmp", a, b), "order", {0: ("_", yes)}, no)
# a position that isn't below n, or an input of another shape, ends in option.0
DEFS = {
 "main": (("x",), ("let", "n", ("get", "x", L(0)), ("call", "writes", P.GROW("n"), "n", ("get", "x", L(1)), L(0), ("get", "x", L(2))))),
 "writes": (("t", "n", "ws", "k", "qs"), low("k", ("len", "ws"), ("let", "w", ("get", "ws", "k"), low(("get", "w", L(0)), "n",
     ("call", "writes", ("call", "change", "t", ("get", "w", L(0)), ("get", "w", L(1))), "n", "ws", ("add", "k", L(1)), "qs"), NONE)),
     ("call", "reads", "t", "n", "qs", L(0), L(0)))),
 "reads": (("t", "n", "qs", "k", "s"), low("k", ("len", "qs"), ("let", "q", ("get", "qs", "k"), low("q", "n",
     ("call", "reads", "t", "n", "qs", ("add", "k", L(1)), ("add", "s", ("call", "read", "t", "q"))), NONE)), "s")),
 **P.direct(P.TREE_OPS), **P.TREE_BUILD}
def readable(doc):
    """Sites get names that say what they do, and pool entries too."""
    words = {}
    val = {}
    def text(k):
        v = doc["pool"][k]
        if type(v) is int: return {0: "zero", 1: "one", 2: "two"}.get(v, f"n{v}")
        return ("tuple_" + "_".join(map(text, v[1]))).rstrip("_") if v[0] == "tuple" else f"{v[1]}{v[3]}_{text(v[4])}"
    for k in doc["pool"]: words[k] = "empty" if doc["pool"][k] == ["tuple", []] else text(k)
    assert len(set(words.values())) == len(words)
    defs = {}
    for d, v in doc["program"]["definitions"].items():
        name, seen = {}, {}
        for s, n in v["sites"].items():
            base = n[1].split(".")[1] + "_" if n[0] == "local" and n[1].count(".") == 1 and n[1].split(".")[1] in v["parameters"] else {"local": "bound_", "literal": "lit_", "prim": f"{n[1]}_", "case_of": "look_", "call": f"{n[1]}_", "case": f"{n[1]}_"}.get(n[0], n[0] + "_")
            seen[base] = seen.get(base, 0) + 1; name[s] = f"{base}{seen[base]}"
        def r(x): return [r(y) for y in x] if type(x) is list else x
        out = {}
        for s, n in v["sites"].items():
            n = json.loads(json.dumps(n)); f = lambda q: name[q]
            if n[0] == "local":
                p = n[1].split("."); 
                if p[1] in name: p[1] = name[p[1]]
                n = ["local", ".".join(p)]
            elif n[0] == "literal": n = ["literal", words[n[1]]]
            elif n[0] in ("call", "prim"): n[2] = list(map(f, n[2]))
            elif n[0] == "tuple": n[1] = list(map(f, n[1]))
            elif n[0] == "case": n[3] = f(n[3])
            elif n[0] == "case_of": n = [n[0], f(n[1]), n[2], [[j, f(b)] for j, b in n[3]], None if n[4] is None else f(n[4])]
            else: n = [n[0]] + list(map(f, n[1:]))
            out[name[s]] = n
        defs[d] = {"parameters": v["parameters"], "root": name[v["root"]], "sites": out}
    def ref(v): return v if type(v) is int else ["tuple", [words[x] for x in v[1]]] if v[0] == "tuple" else v[:4] + [words[v[4]]]
    return {"program": {"entry": "main", "definitions": defs}, "declarations": doc["declarations"], "builtin_pool": [], "pool": {words[k]: ref(v) for k, v in doc["pool"].items()}}
def dump(p, x): p.write_bytes((json.dumps(x, indent=1, ensure_ascii=False) + "\n").encode())
def dump2(p, x): p.write_bytes((json.dumps(x, indent=2, ensure_ascii=False) + "\n").encode())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
if __name__ == "__main__":
    exe, clone = sys.argv[1], pathlib.Path(sys.argv[2]).resolve(); ex = clone / "examples"; d = ex / "14-changing-table"; d.mkdir(exist_ok=True)
    doc = kit.start(DEFS, "main", 0, 1, 1, P.TCH); used = json.dumps(doc["program"])
    dump(d / "program.json", readable(doc))
    r = random.Random(14); n = 16
    dump(d / "input-1.json", {"data": [4, [[1, 7], [3, 5], [1, 9]], [1, 3, 0]], "grant": {"W": 20000, "C": 2000}})
    dump(d / "input-2.json", {"data": [n, [[r.randrange(n), r.randrange(100)] for _ in range(n)], [r.randrange(n) for _ in range(n)]], "grant": {"W": 100000, "C": 10000}})
    cat = json.loads((ex / "catalogue.json").read_text()); cat = [c for c in cat if c["name"] != d.name]
    def pin(ans):
        dump(d / "answers.json", ans)
        dump2(ex / "catalogue.json", cat + [{"name": d.name, "kind": "value", "program_sha256": sha(d / "program.json"), "answers_sha256": sha(d / "answers.json")}])
        s = (ex / "run.py").read_text(); (ex / "run.py").write_text(re.sub(r"CAT_SHA = '\w+'", f"CAT_SHA = '{sha(ex / 'catalogue.json')}'", s))
    # the expected answers are worked out here, without the evaluator; the price is measured once and then pinned
    ans = []
    for k in (1, 2):
        size, ws, qs = json.loads((d / f"input-{k}.json").read_text())["data"]; t = [0] * size
        for p, v in ws: t[p] = v
        ans.append({"input": f"input-{k}.json", "ending": {"result": sum(t[q] for q in qs)}, "paid": [0, 0], "sha256": sha(d / f"input-{k}.json")})
    pin(ans)
    out = subprocess.run([sys.executable, str(ex / "run.py"), d.name, "--evaluator", exe, "--json"], capture_output=True, text=True).stdout
    for a, line in zip(ans, out.splitlines()):
        got = json.loads(line); assert got["ending"] == a["ending"], (got, a); a["paid"] = got["paid"]
    pin(ans); print(ans)
