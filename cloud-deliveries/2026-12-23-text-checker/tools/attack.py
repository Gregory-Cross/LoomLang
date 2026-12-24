"""python3 attack.py [SCALE] : tries to fool textcheck.py. About a minute with SCALE 1; the counts in ATTACK.md say which scale they are of.
1. HAND: single attempts as data. Each is judged by the command line of the checker and, if accepted, compiled and run.
2. WALK: from the emitter's text of a drawn program through many accepted changes of cells (two cells become one, change places, one row goes
   elsewhere), then every table as small as the checker allows, then runs over several starts, in three builds: production, development
   (with the runtime's own checks) and production with the compiler's checks of memory and undefined behaviour.
3. EDITS: one to three blind edits of lines and numbers. Every text that is still accepted is compiled and run.
4. OFFERS: the emitter's text under odd starts: digests, order of members, spelling of numbers, stops, selections, huge grants.
5. STARTS: the text stays and the program changes. If the checker still accepts, the emitter must print the same text for the changed start.
Environment as for lab.py. It writes only below LOOM_WORK."""
import collections, copy, difflib, json, os, random, re, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import bank, lab, plain, textcheck
import a1_emit, a2_subject  # lab.py has set the path

FINE = {"equal", "64 frames"}   # also a run that hangs is no fine run
SANE = ["-fsanitize=address,undefined", "-fno-sanitize-recover=undefined"]


def accepted(raw, text): return textcheck.check(raw, text.encode())[0] == "ACCEPT"


# 1. By hand.

def program(definitions, declarations=(("a", 2),), pool={}, entry="d", **k):
    d = bank.start(**k)
    d["program"], d["declarations"] = {"entry": entry, "definitions": definitions}, [list(p) for p in declarations]
    d["pool"] = {**d["pool"], **pool}
    d["selection"] = [entry, next(o for o, s in definitions[entry]["sites"].items() if s[0] not in ("let", "case_of")), 1]
    return d


def one(**sites): return {"parameters": ["p"], "root": "r", "sites": {k: list(v) for k, v in sites.items()}}


def chain(kind, n):
    """n sites of one kind, one in the other."""
    s = {f"n{n}": ["local", "d.p"]}
    for i in range(n):
        if kind == "tuple": s[f"n{i}"] = ["tuple", [f"n{i+1}"]]
        else: s[f"n{i}"] = ["let", f"m{i}", f"n{i+1}"]; s[f"m{i}"] = ["literal", "one"]
    return {"parameters": ["p"], "root": "n0", "sites": s}


READ = {"d": one(r=("local", "d.p"))}
MUTUAL = {"d": one(r=("call", "f", ["x"]), x=("local", "d.p")), "f": {"parameters": ["x"], "root": "t", "sites": {"t": ["tuple", ["r"]], "r": ["call", "d", ["l"]], "l": ["local", "f.x"]}}}
DEAD = {**READ, "y": {"parameters": ["q"], "root": "an", "sites": {"an": ["case_of", "s", "a", [[0, "c"]], "e"], "s": ["local", "y.q"], "c": ["call", "y", ["v"]], "v": ["local", "y.an.b0"], "e": ["local", "y.q"]}}}
LOOP = {"d": one(r=("call", "d", ["x"]), x=("local", "d.p"))}
PROJECTION = "cell loom_a1_projection={0};\n"


def sub(*pairs):
    def edit(g):
        for old, new in pairs:
            g, n = re.subn(old, lambda m: m.expand(new), g, count=1, flags=re.S)
            assert n, old
        return g
    return edit


NOBODY = (r"static __attribute__\(\(noinline,unused\)\) bool definition_1\(run.*?\nreturn false;\n\}\n", "")
MORE = (r"(static __attribute__\(\(noinline\)\) m1_status root)", "static bool definition_7(run *,activation *,size_t,cell *);\n\\1")
HAND = [  # (what, start, edit of the emitter's text or None: the text as it is)
    ("a table `subjects` of 0 places, named in the image", program(READ), sub((PROJECTION.replace("{", r"\{"), PROJECTION + "open_subject loom_a1_subjects[0]={0};\n"), (r"NULL,0,NULL,NULL,0\};", "loom_a1_subjects,0,NULL,NULL,0};"))),
    ("a table `sets` of 0 places, named in the image", program(READ), sub((PROJECTION.replace("{", r"\{"), PROJECTION + "argument_set loom_a1_sets[0]={0};\n"), (r"projection,NULL", "projection,loom_a1_sets"))),
    ("a definition that nothing else calls: no body, and a branch's variable in cell 0", program(DEAD), sub(NOBODY, (r"(arms_\d+\[\]=\{\{0),\d+,", r"\1,0,"), (r'(\{"v","y\.v",NULL,LOCAL,0,0,\d+,\d+,"y",NULL,0),\d+,', r"\1,0,"))),
    ("the same: no body, and its rows name cell 77", program(DEAD), sub(NOBODY, (r'("y\.s",NULL,LOCAL,0,0,\d+,\d+,"y",NULL,0,)\d+,\d+', r"\g<1>77,77"))),
    ("the same: no body", program(DEAD), sub(NOBODY)),
    ("no prototypes, and two definitions call each other", program(MUTUAL, W=300), lambda g: re.sub(r"static bool definition_\d+\(run \*,.*\n", "", g)),
    ("no projection cell", program(READ), sub((PROJECTION.replace("{", r"\{"), ""))),
    ("two projection cells", program(READ), sub((PROJECTION.replace("{", r"\{"), PROJECTION * 2))),
    ("a prototype of no function", program(READ), sub(MORE)),
    ("a diagnostic text that ends with a backslash", program(READ), sub((r'"full destination root"', r'"full destination root\\"'))),
    ("a diagnostic text with \\x", program(READ), sub((r'"full destination root"', r'"full destination \\x"'))),
    ("a diagnostic text with \\0", program(READ), sub((r'"full destination root"', r'"full destination \\0"'))),
    ("a diagnostic text for another cell", program(READ), sub((r'if\(i==0\) return "full', 'if(i==5) return "full'))),
    ("a case label twice in the diagnostics", program(MUTUAL, W=300), sub((r"(case \d+:\n)", r"\1\1"))),
    ("two bodies of one definition, and one call goes to the copy", bank.start(), sub((r"(static __attribute__\(\(noinline,unused\)\) bool definition_)2(\(run.*?\nreturn false;\n\}\n)", r"\g<1>9\2\g<0>"), (r"definition_2\(r,&f,8,", "definition_9(r,&f,8,"))),
    ("two tables of formals for one definition", bank.start(), sub((r"(static const char \*const formals_)1(\[\]=[^\n]*\n)", r"\g<1>9\2\g<0>"), (r'("d","f",2,0,\d+,args_\d+,formals_)1', r"\g<1>9"))),
    ("the row of a jump names the cell of a parameter", program(LOOP, W=50), sub((r'(\{"r","d\.r",NULL,CALL.*?,1,0,)\d+', r"\g<1>0"), (r"cell frame\[3\]", "cell frame[2]"), (r"i=3;", "i=2;"))),
    ("a number of 4,301 digits in the pool", program(READ, pool={"huge": 10 ** 4300}), None),
    ("a grant of 4,301 digits", program(READ, W=10 ** 4300), None),
    ("21,000 tuples in one another", program({"d": chain("tuple", 21000)}, W=9), None),
    ("11,000 lets in one another", program({"d": chain("let", 11000)}, W=9), None),
    ("a choice of 0 cases, analysed without a path", program({"d": one(r=("case_of", "x", "z", [], None), x=("local", "d.p"))}, (("z", 0),)), None),
    ("case 2^64-1 of 2^64", program({"d": one(r=("case_of", "c", "z", [[2 ** 64 - 1, "e"]], "f"), f=("literal", "one"), e=("local", "d.r.b0"), c=("case", "z", 2 ** 64 - 1, "x"), x=("local", "d.p"))}, (("z", 2 ** 64),)), None),
    *((f"all names are {n[:9]!a}", program({n: {"parameters": [n + "p"], "root": n, "sites": {n: ["local", f"{n}.{n}p"]}}}, ((n + "{}\x7f", 3),), entry=n), None) for n in ("\x7f", "é?", "a b", "-", "??/", "1", "%s", "\u2028", "NULL", "ü" * 3000)),
]


def by_hand(k):
    what, start, edit = HAND[k]
    raw = lab.raw(start); text = lab.text(raw).decode()
    if edit:
        changed = edit(text); assert changed != text, what
        text = changed
    at = lab.WORK / "hand"; at.mkdir(parents=True, exist_ok=True)
    a, b = at / f"{k}.json", at / f"{k}.c"
    a.write_bytes(raw); b.write_bytes(text.encode())
    said = subprocess.run([sys.executable, HERE.parent / "textcheck.py", a, b], capture_output=True, text=True).stdout.strip()
    ran = lab.judge(raw, text.encode()) if len(text) < 10 ** 5 else {"ordinary": "evaluator's exit %s, image not run" % lab.reference(raw, "ordinary", 60)[0]}
    return what, edit is None, said[:90], "does not compile" if "compiler" in ran else ", ".join(dict.fromkeys(ran.values()))


# 2. Walks.

def odd(seed):
    """plain.py's program, then calls of any definition of the same arity, also of the entry and of an earlier one, leaves made calls, and loops of 70."""
    r = random.Random(seed * 7 + 1); d = plain.make(seed); D = d["program"]["definitions"]
    if seed % 3 == 0: return d
    if r.random() < .6: d["pool"]["v7"] = 70
    names = [n for n in D if D[n]["parameters"]]
    for n, q in D.items():
        S = q["sites"]
        for o, s in list(S.items()):
            if s[0] == "call" and r.random() < .35: s[1] = r.choice([x for x in names if len(D[x]["parameters"]) == len(D[s[1]]["parameters"])])
            if s[0] in ("literal", "local") and r.random() < (.12 if len(S) < 40 else .04):
                f, k = r.choice(names), []
                for j in range(len(D[f]["parameters"])):
                    m = "z%d" % len(S); S[m] = list(s) if j == 0 or r.random() < .5 else ["literal", "v1"]; k.append(m)
                S[o] = ["call", f, k]
    d["grant"] = {"W": r.choice((150, 300, 450)), "C": r.choice((300, 4000))}
    return d


def offers(d):
    free = {**d, "context": {**d["context"], "schedule": "no-external-interruption"}}
    return [d, free, *({**free, "grant": {"W": w, "C": c}} for w, c in ((3, 100), (9, 100), (17, 100), (40, 6), (100, 2)))]


def is_row(x): return x.startswith('{"') and x.count(",") >= 19 and x.endswith("},")
def is_body(x): return "(run *r" in x and x.startswith("static") and x.endswith("{")


def first_step(lines): return next((int(m[1]) for y in lines if (m := re.search(r"(?:step|open|enter)\(r,&f,([1-9]\d*)\)", y))), None)


def recell(L, name, new, size=None):
    """Rename the cells of one definition: in its rows, its arms and every body of it."""
    L, owner = list(L), [None]
    for i, x in enumerate(L):
        if is_row(x):
            p = x.split(","); owner.append(p[8])
            if p[8] == name and p[3] != "ENTRY":
                if p[3] in ("LET", "LOCAL"): p[11] = str(new(int(p[11])))
                p[12] = str(new(int(p[12]))); L[i] = ",".join(p)
    owner, body = owner[1:], None
    for i, x in enumerate(L):
        if (m := re.match(r"static const arm arms_(\d+)", x)) and owner[int(m[1])] == name: L[i] = re.sub(r"(\{\d+u?,)(\d+),", lambda m: f"{m[1]}{new(int(m[2]))},", x)
        if is_body(x): body = owner[first_step(L[i:])]
        elif x.startswith("m1_status a1_root"): body = None
        elif body == name:
            if x.startswith("cell frame"): L[i] = x if size is None else re.sub(r"^cell frame\[\d+\]", f"cell frame[{size}]", x)
            else: L[i] = re.sub(r"(release\(r,&f,|move\(r,&f,|return\(r,&f,|frame\[)(\d+)", lambda m: f"{m[1]}{new(int(m[2]))}", x if size is None else re.sub(r"size_t i=\d+;i-->0", f"size_t i={size};i-->0", x))
    return L


def change(r, g):
    L = g.split("\n"); rows = [i for i, x in enumerate(L) if is_row(x)][1:]
    names = [L[i].split(",")[8] for i in rows]; name = r.choice(sorted(set(names)))
    N = next((int(re.search(r"\d+", L[i + 1])[0]) for i, x in enumerate(L) if is_body(x) and names[first_step(L[i:]) - 1] == name), 0)
    if N < 2: return g
    a, b = r.sample(range(N), 2); k = r.random()
    if k < .75: return "\n".join(recell(L, name, lambda s: b if s == a else a if s == N - 1 else s, N - 1))
    if k < .85: return "\n".join(recell(L, name, lambda s: b if s == a else a if s == b else s))
    i = rows[r.choice([j for j, n in enumerate(names) if n == name])]; p = L[i].split(","); p[12] = str(r.randrange(N + 1)); L[i] = ",".join(p)
    return "\n".join(L)


def shrunk(raw, g):
    for t, off in (("subjects", 1), ("sets", 2), ("positions", 2), ("tickets", -1)):
        m = re.search(rf"loom_a1_{t}\[(\d+)\]", g)
        if not m: continue
        def at(n):
            y = g.replace(m[0], f"loom_a1_{t}[{n}]"); i = y.index("static const image program="); j = y.index("\n", i)
            p = y[i:j].split(","); q = p.index("loom_a1_" + t) + off; assert p[q] == m[1]; p[q] = str(n)
            return y[:i] + ",".join(p) + y[j:]
        lo, hi = 1, int(m[1])
        while lo < hi:
            mid = (lo + hi) // 2
            if accepted(raw, at(mid)): hi = mid
            else: lo = mid + 1
        g = at(lo)
    return g


def runs(start, text, sane=False, mode="production"):
    plain_cc = lab.CC
    if sane: lab.CC = plain_cc + SANE
    try: return collections.Counter("does not compile" if k == "compiler" else w for o in offers(start) for k, w in lab.judge(lab.raw(o), text.encode(), mode=mode).items())
    finally: lab.CC = plain_cc


def drawn(make, seed):
    d = make(seed) if seed else bank.start(); raw = lab.raw(d); g = lab.text(raw).decode()
    return (d, raw, g) if len(g) < 60000 and accepted(raw, g) else None


def walk(seed):
    c, bad, x = collections.Counter(), [], drawn(odd, seed)
    if x is None: return collections.Counter({"not used: too big or OUTSIDE": 1}), []
    d, raw, g = x; r = random.Random(seed); t = g
    for _ in range(150):
        y = change(r, t)
        if y != t: c["changes tried"] += 1
        if y != t and accepted(raw, y): t = y; c["changes accepted"] += 1
    t = shrunk(raw, t); c["texts run"] += 1
    for k, v in (("cells of the emitter", g), ("cells after the walk", t)): c[k] += sum(map(int, re.findall(r"cell frame\[(\d+)\]", v)))
    for build in ({}, {"mode": "development"}, {"sane": True})[:3 if seed % 4 == 0 else 1]:
        found = runs(d, t, **build); c.update({"runs: " + k: v for k, v in found.items()})
        if set(found) - FINE: bad.append((f"walk {seed} {build}", dict(found)))
    return c, bad


# 3. Edits.

def edit(r, g, end):
    L = g.split("\n")
    for _ in range(r.choice((1, 1, 2, 3))):
        i, j, k = r.randrange(end), r.randrange(end), r.random(); x = L[i]; m = list(re.finditer(r"\d+", x))
        if k < .4 and m:
            m, v = r.choice(m), 0; v = int(m[0]); L[i] = x[:m.start()] + str(max(0, r.choice((v + 1, v - 1, 0, v + 2, v * 2, r.randrange(12))))) + x[m.end():]
        elif k < .5: del L[i]; end -= 1
        elif k < .6: L.insert(i, x); end += 1
        elif k < .7: L[i], L[j] = L[j], L[i]
        elif k < .8 and i + 1 < end: L[i], L[i + 1] = L[i + 1], L[i]
        elif k < .88: L.insert(j, L.pop(i))
        elif k < .94: p = x.split(","); a, b = r.randrange(len(p)), r.randrange(len(p)); p[a], p[b] = p[b], p[a]; L[i] = ",".join(p)
        elif m:
            a, b = r.choice(m)[0], str(r.randrange(12)); q = r.choice((r"frame\[%s\]", r"release\(r,&f,%s,", r"arms_%s\b", r"definition_%s\b", r"formals_%s\b"))
            L = [re.sub(q % a, lambda m: m[0].replace(a, b), y) for y in L]
    return "\n".join(L)


def edits(seed):
    c, bad, x = collections.Counter(), [], drawn(odd, seed)
    if x is None: return collections.Counter({"not used: too big or OUTSIDE": 1}), []
    d, raw, g = x; r, kept = random.Random(seed), {}; end = g[:g.index("m1_status a1_root")].count("\n")
    for _ in range(500):
        t = edit(r, g, end)
        if t == g or t in kept: continue
        c["texts"] += 1
        if accepted(raw, t): kept[t] = 1
    c["accepted"] += len(kept)
    for t in r.sample(list(kept), min(6, len(kept))):
        if t.count(PROJECTION) != 1: c["accepted, but not one projection cell (known)"] += 1; continue
        found = runs(d, t); c["texts run"] += 1; c.update({"runs: " + k: v for k, v in found.items()})
        if set(found) - FINE: bad.append((f"edit {seed}", dict(found), [x for x in difflib.ndiff(g.split("\n"), t.split("\n")) if x[0] in "+-"][:6]))
    return c, bad


# 4. Offers.

def twist(d, r):
    d = copy.deepcopy(d); P, x = d["pool"], d["context"]; labels = list(P); some = lambda q: r.random() < q
    if some(.5): d["declarations"] = dict(d["declarations"])
    if some(.6): d["pool"] = {k: P[k] for k in r.sample(labels, len(labels))}
    for k in labels:
        if type(P[k]) is int and some(.3): d["pool"][k] = ["natural", max(1, P[k].bit_length()), bin(P[k])[:1:-1]]
    if some(.3): d["pool"][""] = ["tuple", ["e"]]
    if some(.3): d["pool"]["0"] = 5; d["admissions"]["zz"] = "0"
    if some(.3): x["program"], x["build"] = r.choice(["", "ü", "Q é"]), ""
    if some(.3): x["descriptors"] = {k: x["descriptors"][k] for k in r.sample(list(x["descriptors"]), 3)}
    if some(.3): d["batch"], d["start"] = "é/", "s@"
    if some(.5): d["selection"] = [d["selection"][0], r.choice([d["selection"][1], "entry", "nope", ""]), r.choice([0, 1, 2, 2 ** 64, 2 ** 64 + 1, 10 ** 30])]
    if some(.5): x["schedule"] = {"selection": [*d["selection"][:2], r.choice([0, 1, 2, 2 ** 64 + 1])], "after": r.choice(["before-quote", "hold", "commit"]), "cause": r.choice(["timer", "", "memory guard", "é", "no-external-interruption"])}
    if some(.4): d["grant"] = {"W": r.choice([0, 1, 50, 2 ** 63, 2 ** 64 - 1, 2 ** 64, 10 ** 40]), "C": r.choice([0, 1, 7, 2 ** 64, 10 ** 40])}
    if some(.2): d["builtin_pool"] = r.choice([[], ["none"], ["none", "e"]])
    if some(.2): d["offered"] = ["nope"]
    return d


def twists(seed):
    c, bad, r = collections.Counter(), [], random.Random(seed)
    for _ in range(3):
        d = twist(plain.make(seed) if seed else bank.start(), r); raw = lab.raw(d); text = lab.text(raw)
        c["digest " + ("right" if textcheck.Program(json.loads(raw)).subject() == a1_emit.digest(a2_subject.record(d)) else "WRONG")] += 1
        v = textcheck.check(raw, text); c[v[0]] += 1
        for o, w in lab.judge(raw, text).items():
            c["runs: " + w[:60]] += 1
            if w not in FINE: bad.append((f"offer {seed}", o, w))
        if v[0] == "REFUSE": bad.append((f"offer {seed}", v))
    return c, bad


# 5. Starts.

def starts(seed):
    c, bad, x = collections.Counter(), [], drawn(odd, seed)
    if x is None: return c, bad
    d, raw, g = x; r = random.Random(seed)
    for _ in range(60):
        e = copy.deepcopy(d); D = e["program"]["definitions"]; q = D[r.choice(list(D))]; s, k = q["sites"], r.random()
        if k < .1: q["parameters"].reverse()
        elif k < .2: r.choice(e["declarations"])[1] += 1
        elif k < .3: e["pool"][r.choice([v for v in e["pool"] if v not in ("e", "none")])] = r.choice([5, ["tuple", ["e"]]])
        elif k < .35: o = r.choice(list(s)); q["sites"] = {("Q" if a == o else a): b for a, b in s.items()}
        elif k < .4: q["sites"] = {a: s[a] for a in r.sample(list(s), len(s))}
        else:
            y = s[r.choice(list(s))]; i = r.randrange(len(y))
            if isinstance(y[i], list): r.shuffle(y[i])
            elif type(y[i]) is int: y[i] += 1
            else: y[i] = r.choice(["v0", "v1", "none", "add", "sub", "compare", "a", "b", "option", "d.p", *list(s)[:5], *D])
        w = lab.raw(e)
        if w == raw: continue
        c["changed starts"] += 1
        if accepted(w, g):
            c["accepted"] += 1
            if lab.text(w).decode() != g: bad.append((f"start {seed}", json.dumps(e)))
    return c, bad


if __name__ == "__main__":
    scale, t0 = float(sys.argv[1]) if sys.argv[1:] else 1, time.time()
    with ProcessPoolExecutor(2) as pool:
        for what, right, said, ran in pool.map(by_hand, range(len(HAND))):
            won = said.startswith("REFUSE") if right else said.startswith("ACCEPT") and ran not in FINE
            print("WIN " if won else "    ", what, "|", said, "|", ran, flush=True)
        for name, work, n in (("walks", walk, 26), ("edits", edits, 14), ("offers", twists, 24), ("starts", starts, 40)):
            total = collections.Counter()
            for c, bad in pool.map(work, range(round(n * scale))):
                total.update(c)
                for b in bad: print("WIN ", *b, flush=True)
            print(f"{name}, seeds 0 to {round(n * scale) - 1}:", dict(total), f"({time.time() - t0:.0f} s)", flush=True)
