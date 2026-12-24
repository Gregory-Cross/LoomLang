"""docs.py TREE OUT [--evaluator-starts DIR]: writes frames for Beside652.lean: OUT/sets, OUT/drawn, OUT/damaged, OUT/edges, and OUT/*.tsv with names."""
import copy, json, random, subprocess, sys
from pathlib import Path
tree, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(exist_ok=True)
R = random.Random(20261224)
raw = lambda d: json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
def write(name, rows):
    with (out / name).open("wb") as f:
        for _, b in rows: f.write(b"%d\n" % len(b) + b + b"\n")
    (out / (name + ".tsv")).write_text("".join(n + "\n" for n, _ in rows)); print(name, len(rows))

# the sets, whole
sets = []
for f in ["reference/lean/E3/checks/starts.jsonl", "reference/lean/E3/checks/programs.jsonl", "reference/lean/E4/checks/later.jsonl", "compiler/m2/editions/E3/tests/starts.jsonl", "compiler/m2/editions/E4/tests/starts.jsonl"]:
    if (tree / f).exists():
        for i, l in enumerate((tree / f).read_bytes().split(b"\n")):
            if l: sets.append((f.replace("/", ":") + f"#{i}", l))
prep = out / "prep"
if not prep.exists():
    subprocess.run([sys.executable, "-B", "examples/run.py", "all", "--prepare", "--records", str(prep.resolve())], cwd=tree, check=True, stdout=subprocess.DEVNULL)
for p in sorted(prep.glob("*.start.json")): sets.append(("examples:" + p.name, p.read_bytes()))
for p in sorted((tree / "docs/start").rglob("*.json")): sets.append(("docs:" + p.name, p.read_bytes()))
for p in sorted((tree / "reference/ocaml").rglob("*.json")):
    if p.stat().st_size > 30_000_000: continue
    try: d = json.loads(p.read_bytes())
    except ValueError: continue
    def starts(x):
        if isinstance(x, dict):
            if "program" in x and "pool" in x: yield x
            else:
                for v in x.values(): yield from starts(v)
        elif isinstance(x, list):
            for v in x: yield from starts(v)
    for i, x in enumerate(starts(d)): sets.append((f"ocaml:{p.name}#{i}", raw(x)))
write("sets", sets)

# drawn: programs from a grammar, all kinds of expression, rules with patterns
OPS3, OPS4 = ["add", "sub", "compare"], ["and", "or", "xor", "shl", "shr", "mul", "divmod"]
def drawn(k):
    profile = R.choice(["a3b-pair", "a4-pair", "a4-pair"]); ops = OPS3 + (OPS4 if profile[1] == "4" else [])
    choices = {"option": 2, "order": 3, "truth": 2, "hue": R.randint(1, 5)}
    pool, by = {}, {}
    def put(e):
        key = json.dumps(e)
        if key not in by: by[key] = f"p{len(pool)}"; pool[by[key]] = e
        return by[key]
    for _ in range(R.randint(2, 9)):
        r = R.random(); old = list(pool)
        if r < .5 or not old: put(R.choice([R.randint(0, 9), R.getrandbits(80)]))
        elif r < .75: put(["tuple", [R.choice(old) for _ in range(R.randint(0, 4))]])
        else:
            c = R.choice(list(choices)); put(["case", c, choices[c], R.randrange(choices[c]), R.choice(old)])
    names = ["main"] + [f"f{i}" for i in range(R.randint(0, 3))]; arity = {n: 1 if n == "main" else R.randint(1, 3) for n in names}
    defs = {}
    for n in names:
        sites = {}; params = [f"x{i}" for i in range(arity[n])]
        def e(scope, room, operand=False):
            o = f"s{len(sites)}"; sites[o] = None
            kinds = ["local", "literal"] + ([] if room == 0 else ["let", "call", "tuple", "case", "case_of", "prim", "length", "get"])
            if operand: kinds = [x for x in kinds if x not in ("case_of", "let")]
            t = R.choice(kinds); go = lambda s=scope, op=False: e(s, room - 1, op)
            if t == "local": v = ["local", R.choice(scope)] if scope else ["literal", R.choice(list(pool))]
            elif t == "literal": v = ["literal", R.choice(list(pool))]
            elif t == "let": v = ["let", go(op=True), go(scope + [f"{n}.{o}"])]
            elif t == "call": f = R.choice(names); v = ["call", f, [go(op=True) for _ in range(arity[f])]]
            elif t == "tuple": v = ["tuple", [go(op=True) for _ in range(R.randint(0, 3))]]
            elif t == "case": c = R.choice(list(choices)); v = ["case", c, R.randrange(choices[c]), go(op=True)]
            elif t == "case_of":
                c = R.choice(list(choices)); js = R.sample(range(choices[c]), R.randint(1, choices[c])); sub = go(op=True)
                arms = [[j, go(scope + [f"{n}.{o}.b{i}"])] for i, j in enumerate(js)]
                v = ["case_of", sub, c, arms, None if len(js) == choices[c] else go()]
            elif t == "prim": a = go(op=True); v = ["prim", R.choice(ops), [a, a if R.random() < .3 else go(op=True)]]
            elif t == "length": v = ["length", go(op=True)]
            else: v = ["get", go(op=True), go(op=True)]
            sites[o] = v; return o
        if n == "main" or R.random() < .6: defs[n] = {"parameters": params, "root": e([f"{n}.{p}" for p in params], R.randint(1, 5)), "sites": sites}
        else:
            rules = []
            for i in range(R.randint(1, 3)):
                xs = []
                def pat(room):
                    if room == 0 or R.random() < .5: xs.append(f"v{len(xs)}"); return ["var", xs[-1]]
                    c = R.choice(list(choices)); return ["con", c, R.randrange(choices[c]), [pat(room - 1)] if R.random() < .8 else []]
                ps = [pat(3) for _ in params]; rules.append({"patterns": ps, "body": e([f"{n}.r{i}.{x}" for x in xs], 2)})
            defs[n] = {"parameters": params, "sites": sites, "rules": rules}
    return {"batch": "b", "start": f"d{k}", "context": {"admission": "a", "admission_map": "m", "build": "b", "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile}, "export": "b", "program": "p", "schedule": "no-external-interruption", "scope": "serial-root"},
            "pool": pool, "admissions": {"i": R.choice(list(pool))}, "offered": ["i"], "grant": {"W": R.randint(0, 9999), "C": R.randint(0, 999)}, "declarations": [["hue", choices["hue"]]], "program": {"entry": "main", "definitions": defs},
            "selection": ["main", defs["main"]["root"], 1], "builtin_pool": R.sample(list(pool), R.randint(0, 2))}
base = [drawn(k) for k in range(500)]
write("drawn", [(f"drawn{k}", raw(d)) for k, d in enumerate(base)])

# damaged: 25 kinds, 20 each; every fifth has a second fault
def site(d):
    n = R.choice([n for n, x in d["program"]["definitions"].items() if x["sites"]]); s = d["program"]["definitions"][n]["sites"]; return s, R.choice(list(s))
def repeat(d):
    s, _ = site(d); v = [o for o in s if s[o][0] == "tuple"]; o = R.choice(list(s)); s[o] = ["tuple", [R.choice(list(s)), R.choice(list(s))]]
def deep(d, n, how):
    x = 1
    for i in range(n): x = [x] if how == 0 or (how == 2 and i % 2) else {"a": x}
    d["batch"] = x
def nest(d, n):
    p = ["var", "v"]
    for _ in range(n): p = ["con", "option", 1, [p]]
    d["program"]["definitions"]["g"] = {"parameters": ["x"], "sites": {"z": ["local", "g.r0.v"]}, "rules": [{"patterns": [p], "body": "z"}]}
def cycle(d):
    k = list(d["pool"]); d["pool"].update({"cy0": ["tuple", ["cy1"]], "cy1": ["case", "option", 2, 0, R.choice(["cy0", k[0], "nowhere"])]})
FAULT = {
 "site repeated": repeat, "site missing": lambda d: (lambda s: s[0].__setitem__(s[1], ["length", "gone"]))(site(d)),
 "site loops": lambda d: (lambda s: s[0].__setitem__(s[1], ["let", s[1], s[1]]))(site(d)),
 "same child twice in a prim": lambda d: (lambda s: s[0].__setitem__(s[1], ["prim", "add", [R.choice(list(s[0]))] * 2]))(site(d)),
 "same child twice in a get": lambda d: (lambda s: s[0].__setitem__(s[1], ["get"] + [R.choice(list(s[0]))] * 2))(site(d)),
 "unused site": lambda d: site(d)[0].__setitem__("extra", ["literal", list(d["pool"])[0]]), "node of no kind": lambda d: (lambda s: s[0].__setitem__(s[1], ["loop", 1]))(site(d)),
 "operation unknown": lambda d: (lambda s: s[0].__setitem__(s[1], ["prim", "mod", [s[1], s[1]]]))(site(d)),
 "local out of scope": lambda d: (lambda s: s[0].__setitem__(s[1], ["local", "main.nobody"]))(site(d)), "call of nobody": lambda d: (lambda s: s[0].__setitem__(s[1], ["call", "nobody", [s[1]]]))(site(d)),
 "cyclic pool": cycle, "pool label missing": lambda d: d["pool"].__setitem__("w", ["tuple", ["nowhere"]]), "wrong count in the pool": lambda d: (d["pool"].__setitem__("w", ["case", "option", 7, 9, list(d["pool"])[0]]), d["admissions"].__setitem__("i", "w")),
 "reserved root with faults": lambda d: (d["pool"].update({"w": ["case", "ghost", 1, 1, list(d["pool"])[0]], "ww": ["tuple", ["w"] * 5]}), d["builtin_pool"].extend(["ww", "ww"])),
 "containers 61 to 66": lambda d: deep(d, R.randint(61, 66), R.randint(0, 2)), "pattern nested": lambda d: nest(d, R.choice([1, 5, 26, 27, 28, 29, 30, 31])),
 "not a letter of ASCII": lambda d: (d.__setitem__("start", "größe ∮ 数"), d["pool"].__setitem__("ü∮", R.getrandbits(99))), "case_of without rows": lambda d: d["context"]["descriptors"].__setitem__("profile", "a3a-pair"),
 "selection of nobody": lambda d: d.__setitem__("selection", ["main", "gone", 0]), "grant missing": lambda d: d["grant"].pop("W"), "schedule": lambda d: d["context"].__setitem__("schedule", {"selection": ["main", R.choice(["entry", "s0", "gone"]), R.randint(0, 2)], "after": "hold", "cause": "c"}),
}
BYTES = {"byte taken out": lambda b: (lambda i: b[:i] + b[i + 1:])(R.randrange(len(b))), "byte changed": lambda b: (lambda i: b[:i] + bytes([R.choice(b'"[]{},:0\\ \t\x01\xff\xc3 9')]) + b[i + 1:])(R.randrange(len(b))),
 "cut off": lambda b: b[:R.randrange(len(b))], "not UTF-8": lambda b: (lambda i: b[:i] + R.choice([b"\xc0\x80", b"\xed\xa0\x80", b"\xff", b"\xc3", "٣".encode()]) + b[i:])(R.randrange(len(b)))}
kinds = list(FAULT) + list(BYTES); rows = []
for i in range(500):
    k = kinds[i % 25]; d = copy.deepcopy(base[R.randrange(500)])
    if k in FAULT: FAULT[k](d)
    if i % 5 == 0: FAULT[(second := R.choice(list(FAULT)))](d); k += " + " + second
    b = raw(d)
    if kinds[i % 25] in BYTES: b = BYTES[kinds[i % 25]](b)
    rows.append((k, b))
write("damaged", rows)

# the edges of the three counts
def simple(pool, offer, reserved=(), decl=()):
    return {"batch": "b", "start": "s", "context": base[0]["context"], "pool": pool, "admissions": {"i": offer}, "offered": ["i"], "grant": {"W": 9, "C": 9}, "declarations": list(decl),
            "program": {"entry": "main", "definitions": {"main": {"parameters": ["x"], "root": "a", "sites": {"a": ["local", "main.x"]}}}}, "selection": ["main", "a", 1], "builtin_pool": list(reserved)}
rows = []
for n in (99_998, 99_999, 100_000):                                   # root + n fields = n + 1 visits
    rows.append((f"offered walk of {n + 1} visits", raw(simple({"z": 0, "t": ["tuple", ["z"] * n]}, "t"))))
for n in (99_999, 100_000, 100_001):                                  # grounds below a reserved root
    rows.append((f"{n} grounds below the reserved roots", raw(simple({"z": 0, "g": ["case", "ghost", 1, 0, "z"], "t": ["tuple", ["g"] * n]}, "z", ["t"]))))
write("edges", rows)
