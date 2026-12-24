"""faults.py STAGE-A LEAN-PATH-A STAGE-B LEAN-PATH-B: plants my faults in copies of the built files of 0647 and 0646 and compiles what stands on them; each must stop the build."""
import os, pathlib, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
A, LA, B, LB = sys.argv[1:5]; ONLY = sys.argv[5] if len(sys.argv) > 5 else ""
F = [("A price: one read less in normalizeFrac", A, "FractionCore647", " U 17+absCost", " U 16+absCost", "FractionCore647"),
     ("A price: one unit of construction less for each round of the gcd", A, "FractionCore647", "else U 10+cmpP b 0+divP a b+gcdCost b (a%b)", "else U 10+cmpP b 0+(⟨(divP a b).W,(divP a b).C-1⟩:Pair)+gcdCost b (a%b)", "FractionCore647"),
     ("A missing case: fracDiv without its branch for 0", A, "FractionGraph647", '⟨"fracDiv", "s13"⟩', None, "FractionOption647"),
     ("A another program under the same name: fracSub adds", A, "FractionGraph647", '(.call ⟨"fracSub","s2"⟩ 6 ', '(.call ⟨"fracSub","s2"⟩ 5 ', "FractionOps647"),
     ("A statement: a fraction with any denominator is canonical", A, "FractionMath647", "Good f.1 ∧ 0<f.2 ∧ Nat.gcd", "Good f.1 ∧ 0≤f.2 ∧ Nat.gcd", "FractionMath647"),
     ("B price: the bound for a comparison one too small", B, "Tariff646", "⟨4*B+4+4*bits (4*B+4),2⟩", "⟨4*B+3+4*bits (4*B+4),2⟩", "Tariff646"),
     ("B bound: one round too few in the count of ones", B, "Weight646", "(sumB (n-i+1) (phaseWeight B)):=by\n induction", "(sumB (n-i) (phaseWeight B)):=by\n induction", "Weight646"),
     ("B missing case: a comparison with no truth value gets no bound in the main part", B, "Main646", "  | [.nat 0,_]=>some (Value.none,eqBill B)\n", "", "Main646"),
     ("B grant without the entry", B, "Allowance13_646", "entryQuote.price+mainBill (widthN n m d) m n\n", "mainBill (widthN n m d) m n\n", "Allowance13_646")]
def deps(d, k):
    out = [k]
    for x in re.findall(r"^import (\S+)", (pathlib.Path(d) / f"{k}.lean").read_text(), re.M):
        if (pathlib.Path(d) / f"{x}.lean").exists(): out = deps(d, x) + out
    return list(dict.fromkeys(out))
def one(f):
    title, d, file, old, new, goal = f
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t) / "s"; shutil.copytree(d, t); p = t / f"{file}.lean"; s = p.read_text()
        if new is None:                                    # the arm (1, …) of the comparison with 0 is taken out
            i = s.index('(.caseOf ⟨"fracDiv"', s.index('(.caseOf ⟨"fracDiv"') + 5); j = s.index("[(1,", i); k = s.index("(some ", j); s2 = s[:j] + "[] " + s[k:]
        else:
            if s.count(old) != 1: return title, f"NOT PLANTED: {s.count(old)} places"
            s2 = s.replace(old, new)
        p.write_text(s2); chain = deps(t, goal); chain = chain[chain.index(file):]
        for k in chain:
            q = subprocess.run(["lean", "-o", f"{k}.olean", f"{k}.lean"], cwd=t, env={**os.environ, "LEAN_PATH": f"{t}:{LA if d == A else LB}"}, capture_output=True, text=True)
            if q.returncode: return title, f"noticed in {k}: " + next(l for l in q.stdout.splitlines() if "error" in l)[:110]
        return title, "NOT NOTICED up to " + goal
with ThreadPoolExecutor(3) as ex:
    for t, r in ex.map(one, [f for f in F if ONLY in f[0]]): print(f"{t} | {r}", flush=True)
