"""Runs what LONG-LOOPS.md says and check_pages.py doesn't type. loops.py TREE BUILD"""
import json, pathlib, subprocess, sys, tempfile, concurrent.futures as cf
T, B = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve(); D = T/"docs/start"
base = json.loads((D/"sum-4.json").read_text()); big = json.loads((D/"loops/sum-2000.json").read_text()); tmp = pathlib.Path(tempfile.mkdtemp())
def cp(x): return json.loads(json.dumps(x))
def lst(n):  # the first n entries of the list of sum-2000.json
    d = cp(base); p = big["pool"]; name = big["admissions"][big["offered"][0]]; e = [p[x] for x in p[name][1]][:n]
    d["pool"] = {"zero": 0, "one": 1, **{f"n{v}": v for v in sorted(set(e) - {0, 1})}, "empty": ["tuple", []]}
    nm = {0: "zero", 1: "one"}; d["pool"]["list"] = ["tuple", [nm.get(v, f"n{v}") for v in e]]; d["grant"] = {"W": 10**7, "C": 10**6}; return d
def wait(d):
    w = d["program"]["definitions"]["walk"]; w["parameters"] = ["i", "list", "n"]; s = w["sites"]
    for k in ("sum1", "newsum", "field", "list2", "i3"): s.pop(k)
    s["done"] = ["literal", "zero"]; s["look"] = ["case_of", "test", "order", [[0, "both"]], "done"]
    s["both"] = ["prim", "add", ["field", "again"]]; s["field"] = ["get", "list2", "i3"]; s["list2"] = ["local", "walk.list"]; s["i3"] = ["local", "walk.i"]; s["again"] = ["call", "walk", ["next", "list1", "n2"]]
    m = d["program"]["definitions"]["main"]["sites"]; m.pop("sum0"); m["go"] = ["call", "walk", ["i0", "list1", "count"]]; return d
def paired(d):
    w = d["program"]["definitions"]["walk"]; w["parameters"] = ["state", "list", "n"]; s = w["sites"]
    for site, i in (("i1", 0), ("i2", 0), ("i3", 0), ("done", 1), ("sum1", 1)):
        s[site] = ["get", site + "s", site + "p"]; s[site + "s"] = ["local", "walk.state"]; s[site + "p"] = ["literal", ["zero", "one"][i]]
    s["both"] = ["tuple", ["next", "newsum"]]; s["again"] = ["call", "walk", ["both", "list1", "n2"]]
    m = d["program"]["definitions"]["main"]["sites"]; m["first"] = ["tuple", ["i0", "sum0"]]; m["go"] = ["call", "walk", ["first", "list1", "count"]]; return d
def equal(start, inp, grant=None):      # the loop that asks i = n, beginning at `start`
    d = cp(base); s = d["program"]["definitions"]["walk"]["sites"]; s["look"] = ["case_of", "test", "order", [[1, "done"]], "again"]
    d["program"]["definitions"]["main"]["sites"]["i0"] = ["literal", start]; d["admissions"] = {"input": inp}; d["grant"] = grant or d["grant"]; return d
above = cp(base); s = above["program"]["definitions"]["walk"]["sites"]
for k in ("newsum", "sum1", "field", "list2", "i3"): s.pop(k)
page = (D/"LONG-LOOPS.md").read_text(); i = page.index('"newsum": ["case_of"'); s.update(json.loads("{" + page[i:page.index("```", i)].rstrip().rstrip(",") + "}"))
def edit(f): d = cp(base); f(d); return d
def entry(d): m = d["program"]["definitions"]["walk"]["sites"]; m["entry"] = m.pop("field"); m["newsum"][2][1] = "entry"
def dot(d): m = d["program"]["definitions"]["walk"]["sites"]; m["a.b"] = m.pop("field"); m["newsum"][2][1] = "a.b"
def outside(d): d["program"]["definitions"]["main"] = {"parameters": ["list"], "root": "g", "sites": {"g": ["get", "l", "n"], "l": ["local", "main.list"], "n": ["length", "k"], "k": ["local", "main.list"]}}; d["program"]["definitions"].pop("walk")
def operand(d): m = d["program"]["definitions"]["walk"]["sites"]; m["done"] = ["prim", "add", ["q", "z"]]; m["q"] = ["case_of", "u", "order", [], "v"]; m["u"] = ["literal", "one"]; m["v"] = ["literal", "one"]; m["z"] = ["literal", "zero"]
def twice(d): m = d["program"]["definitions"]["walk"]["sites"]; m["again"][2][2] = "list2"; m.pop("list1")
jobs = {"sum-4": base, "empty list": edit(lambda d: d.update(admissions={"input": "empty"})), "above 1": above, "200 carried": lst(200), "200 waiting": wait(lst(200)), "200 in a tuple": paired(lst(200)), "sum of 10": lst(10), "sum of 40": lst(40), "sum of 100": lst(100),
  "i = n from 1, empty": equal("one", "empty"), "i = n from 1, list": equal("one", "list"), "same, large grant": equal("one", "empty", {"W": 10**9, "C": 10**9}), "site entry": edit(entry), "site with dot": edit(dot), "get outside": edit(outside),
  "two names one value": edit(lambda d: d["pool"].update(uno=1)), "case_of as operand": edit(operand), "site used twice": edit(twice)}
def run(k, tool):
    f = tmp/(k.replace(" ", "_") + ".json"); f.write_text(json.dumps(jobs[k])); b = B
    cmd = [sys.executable, "-B", str(D/"stream-loop.py"), str(b), str(f)] if tool else [sys.executable, "-B", str(T/"reference/ocaml/linux-quickstart.py"), str(b), "run", str(f)]
    p = subprocess.run(cmd, capture_output=True, text=True); return k, " | ".join((p.stdout + p.stderr).split("\n"))[:230]
with cf.ThreadPoolExecutor(3) as ex:
    for r in ex.map(lambda k: run(k, True), [k for k in jobs if k != "same, large grant"]): print(*r, sep=": ")
print(*run("same, large grant", False), sep=": ")   # the quick start keeps the record; alone, since it writes 64 MB
