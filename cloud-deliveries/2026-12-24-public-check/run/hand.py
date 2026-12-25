"""Follow by hand what check_pages.py does not: the edits that docs/start tells a reader to make. usage: hand.py CLONE BUILD SCRATCH"""
import json, subprocess, sys, pathlib, re, shutil
C, B, W = map(pathlib.Path, sys.argv[1:4]); W.mkdir(parents=True, exist_ok=True); bad = n = 0
Q = [sys.executable, str(C/"reference/ocaml/linux-quickstart.py"), str(B), "run"]
def doc(name): return json.loads((C/"docs/start"/name).read_text(encoding="utf-8"))
def go(d, *more):
    p = W/"my.json"
    if isinstance(d, str): p.write_text(d, encoding="utf-8")
    elif isinstance(d, bytes): p.write_bytes(d)
    else: p.write_text(json.dumps(d), encoding="utf-8")
    q = subprocess.run(Q+[str(p), *more], capture_output=True, text=True); return q.stdout + q.stderr
def ck(where, want, got):
    global n, bad; n += 1; ok = want in got; bad += not ok
    print("ok  " if ok else "DIFFERS", where, "|", want, "" if ok else "| got: " + got[:300].replace("\n", " / "))
src = (C/"docs/start/no-solution.json").read_text(encoding="utf-8")
line = next(l for l in src.splitlines() if '"multipliers"' in l); i = line.rindex('"+1"')
ck("RUN multipliers +2", "Result: truth.0(⟨⟩)", go(src.replace(line, line[:i] + '"+2"' + line[i+4:])))
ck("RUN refused before the run replaces record", "Refused before the run:", go({**doc("first.json"), "grant": {"W": 40}}))
ck("  one-line report", "1", str(len((B/"record.jsonl").read_text().splitlines())))
d = doc("first.json"); d["grnat"] = 1; ck("RUN Refused keeps old record", "Refused:", go(d)); ck("  old record stays", "pre-entry", (B/"record.jsonl").read_text())
d = doc("first.json"); d["pool"]["twelve"] = 12; d["admissions"]["input"] = "twelve"; ck("WRITE x=12", "Stopped: work ran out at main.sum", go(d)); d["grant"]["W"] = 44; o = go(d); ck("WRITE W 44", "Result: 14", o); ck("WRITE 41+3 work, 4 construction", "44 work and 4 construction", o)
# RECORD: change one debit
go(doc("first.json")); r = (B/"record.jsonl").read_text(encoding="utf-8")
def rr(t): (W/"copy.jsonl").write_text(t, encoding="utf-8"); q = subprocess.run([sys.executable, str(C/"docs/start/read_record.py"), str(W/"copy.jsonl")], capture_output=True, text=True); return f"exit {q.returncode} " + q.stdout + q.stderr
assert '"event_debit":[33,3]' in r; o = rr(r.replace('"event_debit":[33,3]', '"event_debit":[32,3]')); print("     RECORD changed debit says:", o[-200:].replace("\n", " / ")); ck("RECORD changed debit is noticed", "exit 1", o)
l4 = json.loads(r.splitlines()[3])
for k, v in dict(event="add", site="main.sum", visit=1, balances_before=[37,5], requested=[33,3], event_debit=[33,3], settled=[4,2], committed_pair=[36,3]).items(): ck("RECORD line 4 " + k, json.dumps(v), json.dumps(l4[k]))
ck("RECORD publication.reference", '["formed", 1]', json.dumps([f["publication"] for f in l4["fragments"] if "publication" in f][0]["reference"]))
d = doc("first.json"); d["grant"]["W"] = 35; go(d); ck("RECORD deficits [1,0]", '"deficits":[1,0]', (B/"record.jsonl").read_text().splitlines()[3])
# LONG-LOOPS
page = (C/"docs/start/LONG-LOOPS.md").read_text(encoding="utf-8"); d = doc("sum-4.json"); s = d["program"]["definitions"]["walk"]["sites"]
new = json.loads("{" + re.search(r'```json\n("newsum": .*?),\n```', page, re.S)[1] + "}")
for k in ("newsum", "sum1", "field", "list2", "i3"): del s[k]
s.update(new); ck("LONG-LOOPS only above 1", "Result: 5", go(d))
d = doc("sum-4.json"); d["admissions"]["input"] = "empty"; ck("LONG-LOOPS empty", "Result: 0", go(d))
d = doc("sum-4.json"); d["pool"]["list"] = ["tuple", []]; ck("LONG-LOOPS empty list twice is refused", "Refused:", go(d))
ck("LONG-LOOPS equal-10", "Result: truth.", go(doc("loops/equal-10.json")))
ck("LONG-LOOPS sum-2000 with run: No answer", "No answer", go(doc("loops/sum-2000.json")))
for k in (4, 40, 200):   # entries from 0; the page has about 100, 145, 180 for each
    d = doc("sum-4.json"); d["grant"] = {"W": 10**7, "C": 10**6}; d["pool"] = {"zero": 0, "one": 1, "two": 2, "empty": ["tuple", []]}; names = ["zero", "one", "two"]
    for j in range(3, k): d["pool"][f"n{j}"] = j; names.append(f"n{j}")
    d["pool"]["list"] = ["tuple", names[:k]]; o = go(d); w = int(re.search(r"(\d+) work", o)[1]) if "work" in o else 0; print(f"     LONG-LOOPS {k} entries 0..{k-1}: {w} work, {w/k:.0f} each, record {(B/'record.jsonl').stat().st_size} bytes")
# SHEET
d = doc("first.json"); g = d["program"]["definitions"]["main"]["sites"]; g["sum"] = ["tuple", ["left", "right"]]; d["pool"]["three"] = 3; d["admissions"]["input"] = "three"; o = go(d); ck("SHEET tuple <3,2>", "Result: ⟨3,2⟩", o); ck("SHEET tuple 7/3 + 3 reads", "10 work and 3 construction", o)
d = doc("first.json"); d["pool"].pop("two", 0); d["pool"]["six"] = 6; g = d["program"]["definitions"]["main"]["sites"]; g["sum"] = ["prim", "compare", ["left", "right"]]; g["right"] = ["literal", "six"]; o = go(d); ck("SHEET compare 5,6 costs 36/2 (+3)", "39 work and 2 construction", o); ck("SHEET compare", "Result: order.0", o)
d = doc("first.json"); d["program"]["definitions"]["main"]["sites"]["sum"] = ["length", "left"]; d["program"]["definitions"]["main"]["sites"].pop("right"); ck("SHEET length of a number: none", "option.0(⟨⟩)", go(d))
d = doc("first.json"); d["program"]["definitions"] = {"main": {"parameters": ["x"], "root": "c", "sites": {"c": ["call", "f", ["a"]], "a": ["case", "option", 1, "l"], "l": ["local", "main.x"]}}, "f": json.loads("{" + re.search(r'```json\n("f": .*?)```', (C/"docs/start/SHEET.md").read_text(encoding="utf-8"), re.S)[1] + "}")["f"]}; ck("SHEET rules", "Result: 5", go(d)); d["selection"] = ["main", "l", 1]; ck("SHEET linked-exact", "Result: 5", go(d, "linked-exact"))
# MESSAGES: one start per row
F = (C/"docs/start/first.json").read_text(encoding="utf-8")
def m(want, f):
    d = doc("first.json"); x = f(d); ck("MESSAGES", want, go(d if x is None else x))
M = lambda d: d["program"]["definitions"]["main"]; S = lambda d: M(d)["sites"]; X = lambda d: d["context"]["descriptors"]
def se(o, k, v): o[k] = v
raw = lambda t: t
m("expected ',' or '}' at byte", lambda d: F.replace('"W": 40', '"W": 4.5') if '"W": 40' in F else re.sub(r'("W":\s*\d+)', r'\1.5', F))
m("expected '\"' at byte", lambda d: '{"a": 1, }'); m("unexpected byte at byte", lambda d: re.sub(r'("W":\s*)\d+', r'\1-1', F)); m("noncanonical natural at byte", lambda d: re.sub(r'("W":\s*)\d+', r'\g<1>020', F))
m("repeated member five at byte", lambda d: re.sub(r'("five":\s*5)', r'\1, "five": 5', F))
m("unknown member grnat at", lambda d: se(d, "grnat", 1)); m("missing member grant at", lambda d: se(d, "x", d.pop("grant")) or d.pop("x") and None)
m('the profile "a3b-pari" is unknown, check its spelling', lambda d: se(X(d), "profile", "a3b-pari")); m("unknown B8 primitive", lambda d: X(d).pop("profile") and None)
m("this edition defines the label K0 only at", lambda d: se(X(d), "canonical", "K1")); m("H0 only at", lambda d: se(X(d), "hash", "H1"))
m("expected a natural at", lambda d: se(d["grant"], "W", "40")); m("expected a string at", lambda d: se(S(d), "right", ["literal", 2])); m("expected reserved roots at /builtin_pool", lambda d: d.pop("builtin_pool", 0) and None or None)
m("expected 3 elements, found 4 at", lambda d: se(S(d), "sum", ["prim", "add", "left", "right"])); m("unknown pool entry form at", lambda d: se(d["pool"], "z", ["list", []]))
m("two pool references hold one natural: ", lambda d: se(d["pool"], "z", 5)); m("hold one value: ", lambda d: d["pool"].update(a=["tuple", []], b=["tuple", []]))
m("admission to an unknown pool reference", lambda d: se(d["admissions"], "input", "nix")); m("literal outside the pool at", lambda d: se(S(d), "right", ["literal", "nix"]))
m("unknown site main.lft at", lambda d: se(S(d), "sum", ["prim", "add", ["lft", "right"]])); m("unknown definition tims at", lambda d: se(d["program"], "entry", "tims"))
m("unbound local x at main.left at", lambda d: se(S(d), "left", ["local", "x"])); m("a unary entry with one offered handle only at", lambda d: se(M(d), "parameters", ["x", "y"]))
m("argument count at", lambda d: se(S(d), "sum", ["call", "main", ["left", "right"]])); m("unknown site form at", lambda d: se(S(d), "sum", ["add", ["left", "right"]]))
m("unknown E3 primitive at", lambda d: se(S(d), "sum", ["prim", "mul", ["left", "right"]])); m("site main.left has two parents at", lambda d: se(S(d), "sum", ["tuple", ["left", "left"]]) or se(S(d), "sum", ["tuple", ["left", "left", "right"]]))
m('parameter name "x" in main at', lambda d: (se(S(d), "x", S(d).pop("left")), se(S(d), "sum", ["prim", "add", ["x", "right"]]))[0])
m("analysis as a live primitive operand at", lambda d: S(d).update(left=["case_of", "t", "order", [], "u"], t=["local", "main.x"], u=["local", "main.x"])); m("unreachable site in main at", lambda d: se(S(d), "more", ["local", "main.x"]))
m("definition main has either a root site or a list of rules at", lambda d: M(d).pop("root") and None); m("the entry must be a definition with a root, not one by rules at", lambda d: (M(d).pop("root"), se(M(d), "rules", [{"patterns": [["var", "v"]], "body": "sum"}]), se(S(d), "left", ["local", "main.r0.v"]))[2])
m("unknown pattern form at", lambda d: se(d["program"]["definitions"], "f", {"parameters": ["p"], "rules": [{"patterns": [["any", "v"]], "body": "b"}], "sites": {"b": ["literal", "two"]}}) or se(S(d), "left", ["call", "f", ["l"]]) or se(S(d), "l", ["local", "main.x"]))
m("the start has 2 pre-entry faults", lambda d: (d["grant"].pop("C"), se(d, "offered", ["other"]))[1])
m("unadmitted-handle", lambda d: se(d, "offered", ["other"])); m("missing-required-grant", lambda d: d["grant"].pop("C") and None)
m("missing-operation-row", lambda d: (se(X(d), "profile", "a3a-pair"), S(d).update(sum=["case_of", "left", "order", [], "right"]))[1])
m("undeclared-choice", lambda d: S(d).update(sum=["tuple", ["c", "right"]], c=["case", "colour", 1, "left"])); m("undeclared-analysis-choice", lambda d: S(d).update(sum=["case_of", "left", "colour", [], "right"]))
m("case-number-out-of-range", lambda d: S(d).update(sum=["tuple", ["c", "right"]], c=["case", "option", 2, "left"])); m("branch-number-out-of-range", lambda d: S(d).update(sum=["case_of", "left", "option", [[2, "z"]], "right"], z=["local", "main.x"])); m("incomplete-case-coverage", lambda d: S(d).update(sum=["case_of", "left", "option", [[1, "right"]], None]))
for want, sel in (("unknown-occurrence", ["main", "nix", 1]), ("visit-zero", ["main", "sum", 0])): d = doc("first.json"); d["selection"] = sel; ck("MESSAGES linked-exact", want, go(d, "linked-exact")); ck("  ordinary ignores it", "Result: 7", go(d))
# the links of the visitor pages
import urllib.parse
def anchors(p): return {re.sub(r"[^\w\- ]", "", re.sub(r"[`*]|\]\([^)]*\)|\[", "", h).strip().lower()).replace(" ", "-") for h in re.findall(r"^#+ (.*)$", p.read_text(encoding="utf-8"), re.M)} | set(re.findall(r"""(?:id|name)=["']([^"']+)""", p.read_text(encoding="utf-8")))
for p in [C/"README.md", C/"reference/ocaml/README.md", C/"compiler/README.md", C/"playground/README.md", *(C/"docs/start").glob("*.md"), *(C/"docs/about").glob("*.md"), *(C/"examples").rglob("*.md"), *(C/"compiler/m2/editions/E3").rglob("*.md"), *(C/"compiler/m2/editions/E4").rglob("*.md"), *(C/"contrib").rglob("*.md")]:
    t = re.sub(r"```.*?```", "", p.read_text(encoding="utf-8"), flags=re.S)
    for ln in re.findall(r"\]\(([^)\s]+)\)", t):
        if ln.startswith(("http", "mailto")): continue
        f, _, a = ln.partition("#"); q = (p.parent/urllib.parse.unquote(f)).resolve() if f else p; n += 1
        if not q.exists(): bad += 1; print("DEAD LINK", p.relative_to(C), ln)
        elif a and q.suffix == ".md" and a not in anchors(q): bad += 1; print("DEAD ANCHOR", p.relative_to(C), ln)
print(f"{n} checks, {bad} differ")
