#!/usr/bin/env python3
"""Change one place of a shelf program, in its JSON file and in the Lean text alike, and see which proof breaks.

    mutate.py list
    mutate.py json  REPO MUTANT OUT.json          the changed program
    mutate.py build REPO MUTANT FOLDER            copy REPO's reference/lean/E3 with its build to FOLDER, change, `lake build`

REPO holds the proofs, built. The Lean text of the program is made anew by resolve.py from the changed JSON file; the mutant
`same09` or `same10` changes nothing and is the control."""
import json, re, shutil, subprocess, sys, os, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "program-equality")); import resolve

W, P = "09-shortest-walk", "10-pell-least-solution"
YES = ["literal", "true"]
M = {   # name: (program, definition, {site: new content}, words)
 "same09": (W, "ineq", {}, "control: nothing changed"),
 "same10": (P, "pair", {}, "control: nothing changed"),
 "w1": (W, "ineq", {"s000": ["call", "le", ["s012", "s001"]]}, "the inequality along an edge turned round"),
 "w2": (W, "finiteEdge", {"s015": YES}, "left out: T is closed backward along an edge"),
 "w3": (W, "walk", {"s020": YES}, "left out: the next edge begins where the walk stands"),
 "w4": (W, "boundedWalk", {"s004": YES}, "left out: the walk has at most n-1 edges"),
 "w5": (W, "finite", {"s070": YES}, "left out: the first half of P(s) is 0"),
 "w6": (W, "negative", {"s076": ["call", "lt", ["s080", "s077"]]}, "the sign of the closed walk's cost turned round"),
 "w7": (W, "noPath", {"s025": YES}, "left out: t is not marked"),
 "p1": (P, "pair", {"s9": ["local", "pair.y"]}, "left out: y is the computed y"),
 "p2": (P, "main", {"s90": ["prim", "add", ["s91", "s94"]], "s91": ["local", "main.s10"], "s94": ["literal", "one"]}, "left out: d < (a0+1)^2"),
 "p3": (P, "loop", {"s553": ["literal", "zero"]}, "left out: before the last row z > 1 (where m = a0)"),
 "p4": (P, "finish", {"s17": ["literal", "one"]}, "even and odd period exchanged"),
 "p5": (P, "loop", {"s80": ["local", "loop.d"]}, "left out: d = m^2 + z'z (where m < a0)"),
 "p6": (P, "loop", {"s592": ["local", "loop.s22"]}, "left out: the last row has a = 2*a0"),
 "p7": (P, "finish", {"s69": ["literal", "zero"]}, "mode 1, x^2-dy^2 = -1: even period asked for instead of odd"),
}

def changed(repo, m):
    prog, d, edits, _ = M[m]
    doc = json.load(open(Path(repo) / "examples" / prog / "program.json", encoding="utf-8"))
    df = doc["program"]["definitions"][d]
    for s, e in edits.items(): assert s in df["sites"]; df["sites"][s] = e
    live = set()                                            # drop the sites that nothing reaches any more
    def go(s):
        live.add(s); e = df["sites"][s]; k = e[0]
        for c in {"let": lambda: e[1:3], "call": lambda: e[2], "tuple": lambda: e[1], "case": lambda: [e[3]], "prim": lambda: e[2],
                  "case_of": lambda: [e[1]] + [b for _, b in e[3]] + ([e[4]] if e[4] else []), "length": lambda: [e[1]],
                  "get": lambda: e[1:3]}.get(k, lambda: [])(): go(c)
    if "root" in df:
        go(df["root"]); df["sites"] = {s: e for s, e in df["sites"].items() if s in live}
    return prog, doc

def lean(prog, doc, text):
    defs = list(doc["program"]["definitions"].items()); index = {n: i for i, (n, _) in enumerate(defs)}
    n = 0
    for name, d in defs:
        full = resolve.Def(doc, index, name, d).run()[0]
        if prog == W:
            body = re.fullmatch(r'⟨"\w+", \d+, \(\.plain (.*)\)⟩', full, re.S).group(1)
            text, k = re.subn(rf"(?ms)^def {name}Body : Expr :=\n.*?(?=\n\n)", lambda _: f"def {name}Body : Expr :=\n  {body}", text)
        else:
            text, k = re.subn(rf"(?m)^def {name}Def : Def := .*$", lambda _: f"def {name}Def : Def := {full}", text)
        assert k == 1, (name, k); n += 1
    return text

def main():
    if sys.argv[1] == "list":
        for m, x in M.items(): print(m, x[0], x[1], "-", x[3])
        return
    mode, repo, m, out = sys.argv[1:5]
    prog, doc = changed(repo, m)
    text = json.dumps(doc, ensure_ascii=False)
    if mode == "json": Path(out).write_text(text, encoding="utf-8"); return
    out = Path(out); E = out / "reference/lean/E3"
    shutil.copytree(Path(repo) / "reference/lean/E3", E); shutil.copytree(Path(repo) / "examples", out / "examples")
    (out / "examples" / prog / "program.json").write_text(text, encoding="utf-8")
    f = E / "LoomE3/Programs" / ("Shortest/ShortestShelf.lean" if prog == W else "Pell10/Shelf10.lean")
    f.write_text(lean(prog, doc, f.read_text(encoding="utf-8")), encoding="utf-8")
    t = time.time()
    r = subprocess.run(["lake", "build"], cwd=E, capture_output=True, text=True, env={**os.environ, "LEAN_NUM_THREADS": "1"})
    log = r.stdout + r.stderr; (out / "log.txt").write_text(log)
    broken = re.findall(r"✖ \[\d+/\d+\] Building (\S+)", log)
    a = subprocess.run(["lake", "env", "lean", "checks/Audit.lean"], cwd=E, capture_output=True, text=True) if not broken else None
    first = [re.sub(r"^error: ", "", l)[:170] for l in log.splitlines() if l.startswith("error: LoomE3/")]
    print(f"{m}: {M[m][3]}\n  {time.time()-t:.0f} s; broken files: {', '.join(broken) or 'none'}" + (f"; audit {'passed' if a.returncode == 0 else 'failed'}" if a else ""))
    for l in first[:3]: print("   ", l)

if __name__ == "__main__": main()
