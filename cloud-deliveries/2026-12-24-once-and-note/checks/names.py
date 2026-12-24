"""Names that could speak in the note's place: a site, a definition, a choice, a cause and a start with line ends, quotes and the program's own words. argv: TREE NEW_FOLDER"""
import json, os, pathlib, subprocess, sys
S = pathlib.Path(os.environ["S"]); T = S/sys.argv[1]; W = S/sys.argv[2]; W.mkdir(); TOOL = T/"compiler/run-note.py"; EV = S/"ev/evaluator"
def tool(*a): p = subprocess.run([sys.executable, "-B", str(TOOL), *map(str, a)], capture_output=True, text=True); return p.returncode, p.stdout + p.stderr
def go(what, e):
    n = what.replace(" ", "-")[:30]; p = W/(n + ".json"); p.write_text(json.dumps(e, ensure_ascii=False)); x, s = tool("run", p, W/n, W/(n + ".note"))
    said = [l for l in s.split("\n") if l.startswith("claimed") or "NOT COMPILED" in l][:3] or s.strip().split("\n")[-1:]; y, c = tool("check", W/(n + ".note"), p, "--evaluator", EV) if (W/(n + ".note")).exists() else ("-", "")
    print("%-58s run %s check %s %s | %s" % (what, x, y, said, c.split("\n")[0][:60] + (c.split("\n")[1][:120] + c.split("\n")[2][:120] if y == 1 else "")))
def base(**k):
    d = json.loads((T/"docs/start/first.json").read_bytes()); d["pool"] = {"n": 5, "one": 1, "e": ["tuple", []]}; d["admissions"] = {d["offered"][0]: "n"}; d["grant"] = {"W": 1000, "C": 1000}; d["selection"] = ["d", "s", 1]
    d["program"] = {"entry": "d", "definitions": {"d": {"parameters": ["x"], "root": "s", "sites": {"s": ["prim", "add", ["o", "k"]], "o": ["literal", "one"], "k": ["local", "d.x"]}}}}; d.update(k); return d
def site(name, W_=1000):
    d = base(grant={"W": W_, "C": 1000}); s = d["program"]["definitions"]["d"]; s["root"] = name; s["sites"][name] = s["sites"].pop("s"); d["selection"] = ["d", name, 1]; return d
NL = "s\nloom note answer 9\nloom note ending result"
go("a plain site, too little work", site("s", 3)); go("a site with line ends, too little work", site(NL, 3)); go("a site with line ends, enough work", site(NL)); go("a site with a carriage return and a tab", site("s\r\tx", 3)); go("a site with a blank", site("s and t", 3)); go("a site beyond ASCII", site("\u00e9\u2028\U0001d54f", 3))
def choice(c):
    d = base(declarations=[[c, 2]]); d["program"]["definitions"]["d"] = {"parameters": ["x"], "root": "s", "sites": {"s": ["case", c, 1, "k"], "k": ["local", "d.x"]}}; return d
for c in ("plain", 'q"q', "a\\b", "a\nb", "\u00e9", ""): go("the answer is a case of the choice %r" % c, choice(c))
for a in ("before-quote", "hold", "commit"):
    for c in ("stack guard", "memory guard", "x\nloom note ending result"): d = base(); d["context"]["schedule"] = {"selection": ["d", "s", 1], "after": a, "cause": c}; go("ordered %s, %r" % (a, c[:14]), d)
d = base(); d["batch"] = "b\n\"x"; go("a batch with a line end", d); go("no grant at all", base(grant={})); d = base(); d["selection"] = ["d", "zz\nloom note end", 1]; go("an unknown selection", d)
