#!/usr/bin/env python3
"""Do what the pages say, in an empty folder, and compare the output byte for byte. usage: follow.py PATCHED-CLONE EMPTY-FOLDER [--plant KIND]
Commands and expected output are read from the pages. `git clone` of the public address is led to PATCHED-CLONE by git's own setting insteadOf.
KIND plants a fault: output (one character of the expected output), price (one unit in the model), count (one run more), example (one number of a table)."""
import copy, json, os, pathlib, random, re, subprocess, sys
import model
SRC, W = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve(); plant = sys.argv[4] if "--plant" in sys.argv else ""
model.PLANT = plant == "price"; assert not W.exists() or not any(W.iterdir()), "the folder must be empty"; W.mkdir(exist_ok=True)
S = SRC / "docs/start"; T = W / "LoomLang"; tally = {}; bad = []
def ok(kind, cond, what):
    tally.setdefault(kind, [0, 0])[not cond] += 1
    if not cond: bad.append(f"{kind}: {what}")
env = {**os.environ, "GIT_CONFIG_COUNT": "2", "GIT_CONFIG_KEY_0": f"url.{SRC}.insteadOf", "GIT_CONFIG_VALUE_0": "https://github.com/Gregory-Cross/LoomLang", "GIT_CONFIG_KEY_1": "safe.directory", "GIT_CONFIG_VALUE_1": "*"}
where = W
def sh(line):
    """one printed command, as printed; only apt-get install gets -y, because nobody is there to answer"""
    global where
    if line.startswith("cd "): where = where / line[3:]; return ""
    p = subprocess.run(["bash", "-c", line.replace("apt-get install", "apt-get install -y")], cwd=where, env=env, capture_output=True, text=True)
    ok("printed commands end with exit 0", p.returncode == 0, f"{line}: {p.returncode} {p.stderr[-300:]}"); return p.stdout
page = {p.stem: p.read_text() for p in S.glob("*.md")}
def blocks(name): return re.findall(r"```(\w+)\n(.*?)```", page[name], re.S)
def same(got, want, what):
    if plant == "output": want = want.replace("3", "4", 1)
    ok("shown output, byte for byte", got == want, f"{what}\n--- page\n{want}--- got\n{got}")
strip = lambda out: re.sub(r"^Record: .*\n", "", out, flags=re.M)       # the page describes this line in words: it holds a path
run = blocks("RUN"); cmds = [b.splitlines() for k, b in run if k == "sh"]; texts = [b for k, b in run if k == "text"]
for c in cmds[0]: sh(c)
for c in cmds[1]: last = sh(c)
same(strip(last), texts[0], "RUN: first.json"); ok("says where the record is", re.search(r"^Record: .*record\.jsonl", last, re.M), last)
Q = "python3 reference/ocaml/linux-quickstart.py ../loom-linux"; REC = W / "loom-linux/record.jsonl"
rec = blocks("RECORD"); same(sh(rec[0][1].strip()), rec[1][1], "RECORD: table")
first_record = REC.read_text()
out = sh(cmds[2][0]).splitlines(); runs = sum(int(x.split()[1]) for x in out)
said = [int(x) for x in re.search(r"Expect (\d+) lines.*?\((\d+) in all\)", page["RUN"]).groups()]
if plant == "count": said[1] += 1
ok("sets and runs", len(out) == said[0] and all(x.endswith(" PASS") for x in out) and runs == said[1], f"{len(out)} {runs} {said}")
import runpy; sys.dont_write_bytecode = True
r = runpy.run_path(str(T / "reference/ocaml/run.py")); names = {n: os_ for g, _ in r["SUITES"].values() for n, os_, *a in g({})}
ref = sum(len(o) for n, o in names.items() if n in r["REFUSALS"]); ok("sets and runs", ref == 10 and "Ten of the runs must be refused" in page["RUN"], ref)
end = blocks("ENDINGS")
for i in (0, 2): same(strip(sh(end[i][1].strip())), end[i + 1][1], "ENDINGS " + end[i][1])
# --- own starts: model and evaluator must both give what the page says
load = lambda n: json.loads((T / "docs/start" / n).read_text())
def go(d, *obs):
    f = W / "own.json"; f.write_text(json.dumps(d, ensure_ascii=False)); p = subprocess.run([*Q.split(), "run", str(f), *obs], cwd=T, capture_output=True, text=True)
    return (p.stdout + p.stderr).splitlines(), [json.loads(x) for x in REC.read_text().splitlines()]
def both(what, d, W_=None, C_=None, line=None):
    out, rows = go(d); kind, text, paid, steps = model.run(d)
    ev = [[x["event"], x["site"], x["event_debit"], x["settled"]] for x in rows if "settled" in x]
    ok("model and evaluator, step by step", ev == [list(s) for s in steps], f"{what}: {ev[:9]} {steps[:9]}")
    mine = {"result": lambda: f"Result: {text}", "stop": lambda: f"Stopped: {text[0]} ran out at {text[1]}", "failure": lambda: "No rule fits:", "cut": lambda: "Ended:"}[kind]()
    ok("model and evaluator, ending and sum", out[0].startswith(mine) and out[1] == f"Paid in all: {paid[0]} work and {paid[1]} construction.", f"{what}: {out[:2]} {mine} {paid}")
    if W_ is not None: ok("numbers on the pages", out[0] == line and paid == [W_, C_], f"{what}: {out[:2]}, page {line} {W_} {C_}")
    return out, rows
(T / "my.json").write_text((T / "docs/start/first.json").read_text()); line, = re.findall(r"`(python3 [^`]* my\.json)`", page["WRITE"]); where = T; same(strip(sh(line)), texts[0], "WRITE: my.json"); (T / "my.json").unlink()
F = load("first.json"); readme = (T / "README.md").read_text()
def grant(d, w, c): d = copy.deepcopy(d); d["grant"] = {"W": w, "C": c}; return d
def num(pat, text): m = re.search(pat, text, re.S); assert m, pat; return [int(x) for x in m.groups()]
w, c = num(r"It costs (\d+) units of \*\*work\*\*.*?and (\d+) of \*\*construction", readme); both("README x+2", F, w, c, "Result: 7")
w, = num(r"With (\d+) units of work allowed, the run stops before", readme); out, rows = both("README less", grant(F, w, 5)); ok("numbers on the pages", rows[-2]["site"] == "main.sum" and out[0].startswith("Stopped"), out)
for l in re.findall(r"^\| (\d+) \| (\d+) \| `(.*?)` \| (\d+) work, (\d+) construction \|$", page["ENDINGS"], re.M):
    if plant == "example": l = (*l[:3], str(int(l[3]) + 1), l[4])
    both(f"ENDINGS {l}", grant(F, int(l[0]), int(l[1])), int(l[3]), int(l[4]), l[2])
w, c = num(r"gives 42 and costs (\d+) work and (\d+) construction", page["WRITE"]); both("times", load("times.json"), w, c, "Result: 42")
N = load("no-solution.json"); w, c = num(r"It costs (\d+) work and (\d+) construction", page["RUN"]); both("equations", N, w, c, "Result: contradiction.0(⟨⟩)")
text = (T / "docs/start/no-solution.json").read_text(); i = text.index('"multipliers"'); j = text.index("\n", i); l = text[i:j]; k = l.rindex('"+1"'); worse = json.loads(text[:i] + l[:k] + '"+2"' + l[k + 4:] + text[j:]); out, _ = both("changed certificate", worse); ok("numbers on the pages", out[0] == "Result: truth.0(⟨⟩)", out)
X = json.loads((T / "docs/start/first.json").read_text().replace('"five": 5,', '"five": 5,\n    "twelve": 12,').replace('{"input": "five"}', '{"input": "twelve"}'))
out, rows = both("twelve", X); same(out[0] + "\n", blocks("WRITE")[1][1], "WRITE: twelve"); ask, = num(r"gives (\d+) work for this addition", page["WRITE"]); w, res = num(r"Set `W` to (\d+) and run it again: (\d+)", page["WRITE"]); ok("numbers on the pages", rows[3]["requested"][0] == ask, rows[3]["requested"])
out, _ = both("twelve again", grant(X, w, 5)); ok("numbers on the pages", out[0] == f"Result: {res}" and out[1].startswith(f"Paid in all: {w} "), out)
out, _ = both("twelve, one less", grant(X, w - 1, 5)); ok("numbers on the pages", out[0].startswith("Stopped"), out)
for f in ("unmatched.json", "interrupted.json"): both(f, load(f))
# --- RECORD
L = json.loads(first_record.splitlines()[3])
for names_, val in re.findall(r"^\| ((?:`\w+`(?:, )?)+) \| (.*?) \|", page["RECORD"], re.M):
    for n, v in zip(re.findall(r"`(\w+)`", names_), json.loads("[" + val.replace("`", "") + "]")): ok("members of line 4", L[n] == v, (n, v, L[n]))
pub = [f["publication"] for f in L["fragments"] if "publication" in f]; ok("members of line 4", pub[0]["reference"] == ["formed", 1] and '`["formed",1]`' in page["RECORD"], pub)
go(grant(F, 35, 5)); tab = subprocess.run(["python3", "docs/start/read_record.py", str(REC)], cwd=T, capture_output=True, text=True).stdout.splitlines()
ok("shown output, byte for byte", [b for k, b in rec if k == "text"][1].rstrip("\n") in tab, tab); ok("numbers on the pages", '"deficits":[1,0]' in REC.read_text().splitlines()[3], "deficits")
go(F); ok("same start, same record", REC.read_text() == first_record, "differs")
bad_copy = W / "copy.jsonl"; assert first_record.count('"event_debit":[33,3]') == 1; bad_copy.write_text(first_record.replace('"event_debit":[33,3]', '"event_debit":[32,3]'))
p = subprocess.run(["python3", "docs/start/read_record.py", str(bad_copy)], cwd=T, capture_output=True, text=True); ok("changed record is noticed", p.returncode == 1 and "is not" in p.stdout, p.stdout)
E = copy.deepcopy(F); E["program"]["definitions"]["main"].update(root="t", sites={"t": ["tuple", ["p", "q", "g"]], "p": ["tuple", []], "q": ["tuple", []], "g": ["get", "u", "z"], "u": ["tuple", ["x5"]], "x5": ["local", "main.x"], "z": ["literal", "two"]}); E["pool"]["zero"] = 0; E["program"]["definitions"]["main"]["sites"]["z"] = ["literal", "zero"]; E["selection"] = ["main", "t", 1]; E["grant"] = {"W": 99, "C": 99}
_, rows = go(E); refs = [f["publication"].get("reference") for x in rows for f in x.get("fragments", []) if "publication" in f]
ok("names", [x for x in refs if x and x[0] == "formed"] == [["formed", k] for k in range(1, 5)] and refs.count("five") == 2 and ["canonical", "natural-zero"] in refs and "interned" not in REC.read_text(), refs)
# --- refused starts leave the record alone; one refused before the run doesn't
go(F); before = REC.read_bytes(); B = copy.deepcopy(F); B["grnat"] = B.pop("grant"); out, _ = go(B); ok("refused starts", out[0].startswith("Refused: ") and REC.read_bytes() == before, out)
B = copy.deepcopy(F); del B["grant"]["C"]; out, rows = go(B); ok("refused starts", out[0].startswith("Refused before the run: missing-required-grant") and len(rows) == 1, out)
for a, b in (("canonical", "K"), ("hash", "H")):
    B = copy.deepcopy(F); B["context"]["descriptors"][a] = b + "1"; out, _ = go(B); ok("refused starts", f"this edition defines the label {b}0 only at " in out[0], out)
inf = load("times.json"); inf["program"]["definitions"]["times"]["sites"]["less"] = ["prim", "add", ["n2", "o"]]; inf["grant"] = {"W": 10**12, "C": 10**12}; out, _ = go(inf); ok("a loop without end", out[0].startswith("No answer: "), out)
inf["grant"] = {"W": 5000, "C": 5000}; out, _ = go(inf); ok("a loop without end", out[0].startswith("Stopped: "), out)
# --- SHEET: two worked prices, the binary form, linked-exact, 1500 random expressions
ok("numbers on the pages", "Work 3 + 2 + 12 + 16 = 33" in page["SHEET"] and L["requested"] == [33, 3], "33")
def expr(op, *v):
    d = copy.deepcopy(F); d["pool"] = {}; d["grant"] = {"W": 10**6, "C": 10**6}
    def put(x):
        form = x if isinstance(x, int) else ["tuple", [put(y) for y in x[1]]] if x[0] == "t" else ["case", x[1], {"option": 2, "order": 3, "truth": 2}[x[1]], x[2], put(x[3])]
        for k, y in d["pool"].items():
            if y == form and type(y) is type(form): return k
        k = f"p{len(d['pool'])}"; d["pool"][k] = form; return k
    s = {f"a{i}": ["literal", put(x)] for i, x in enumerate(v)}; A = list(s)
    s["r"] = ["prim", op, A] if op in ("add", "sub", "compare") else ["tuple", A] if op == "tuple" else ["case", "truth", 1, *A] if op == "case" else ["case_of", "a0", "option", [[1, "a1"]], "a2"] if op == "case_of" else [op, *A]
    if not d["pool"]: put(0)
    d["admissions"] = {"input": next(iter(d["pool"]))}; d["program"]["definitions"]["main"].update(root="r", sites=s); d["selection"] = ["main", "r", 1]; return d
out, rows = both("5 to 6", expr("compare", 5, 6)); ok("numbers on the pages", rows[-2]["requested"] == [36, 2] and "= 36 work, and 2 construction" in page["SHEET"], rows[-2]["requested"])
d = copy.deepcopy(F); form, val = re.search(r'`(\["natural", 3, "\d+"\])` is (\d+)', page["SHEET"]).groups(); d["pool"]["five"] = json.loads(form); both("binary", d); ok("numbers on the pages", go(d)[0][0] == f"Result: {int(val) + 2}", go(d)[0])
_, rows = go(F, "linked-exact"); ok("linked-exact, last line", rows[-1]["projection"]["selected_debit"] == [33, 3] and rows[-1]["projection"]["available"] == [4, 2], rows[-1])
random.seed(3)
def rnd(depth=2):
    k = random.random()
    if k < .55 or not depth: return random.choice([0, 1, 2, 5, random.getrandbits(random.randrange(1, 90))])
    if k < .8: return ("t", tuple(rnd(depth - 1) for _ in range(random.randrange(5))))
    c = random.choice([("option", 2), ("order", 3), ("truth", 2)]); return ("c", c[0], random.randrange(c[1]), rnd(depth - 1))
for _ in range(int(os.environ.get("LOOPS", "1500"))):
    op = random.choice(["add", "sub", "compare", "length", "get", "tuple", "case", "case_of"]); n = {"length": 1, "case": 1, "tuple": random.randrange(6), "case_of": 3}.get(op, 2); v = [rnd() for _ in range(n)]
    if op == "get" and random.random() < .7: v[0] = ("t", tuple(rnd(1) for _ in range(4))); v[1] = random.randrange(6)
    both(f"{op} {v}", expr(op, *v))
for k, (g, b) in tally.items(): print(f"{k}: {g} as expected, {b} not")
print("in all:", sum(g for g, b in tally.values()), "as expected,", len(bad), "not"); print("\n".join(bad[:6])); sys.exit(bool(bad))
