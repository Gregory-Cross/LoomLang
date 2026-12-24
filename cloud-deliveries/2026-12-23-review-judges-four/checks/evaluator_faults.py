"""evaluator_faults.py TREE BUILD WORK SECOND : my own faults in the evaluator, one at a time, in a scratch copy of the staged sources of BUILD (linux-quickstart.py build).
For each: which kept tests see it (the set of E4, all 564; the set of E3; the 13 older suites; a4_ends.py --reference), and do my own 2,000 starts?"""
import sys, subprocess, shutil, pathlib, re, hashlib, json
from concurrent.futures import ThreadPoolExecutor
P = pathlib.Path; TREE, BUILD, WORK, SECOND = map(lambda x: P(x).resolve(), sys.argv[1:5]); HERE = P(__file__).resolve().parent
F = [
 ("a short division never meets the limit of digits", "| B8.Short -> ignore (Bits.grown ~site ~visit (Nat.of_int x))", "| B8.Short -> ()"),
 ("the remainder of a funded division never meets the limit", "ignore (Bits.grown ~site ~visit (Nat.of_int rw))", "ignore rw"),
 ("the quotient never meets the limit", "ignore (Bits.grown ~site ~visit (Nat.of_int qw));", "ignore qw;"),
 ("the limit is met before a planned stop at hold", "    let ready = prepare_stop definition occurrence visit q (fun cause stop ->\n      let saved", "    ignore (if e4 s.profile then Bits.grown ~site ~visit construction else 0);\n    let ready = prepare_stop definition occurrence visit q (fun cause stop ->\n      let saved"),
 ("an end of D that is exactly 0 stays an expression", "|| Nat.compare (Nat.add (two_to power) plus) minus > 0", "|| Nat.compare (Nat.add (two_to power) plus) minus >= 0"),
 ("the certificate looks at the grant, not at what is left", "Bits.quote op left_width right_width available_work", "Bits.quote op left_width right_width (fst grant)"),
 ("the certificate comes one width late", "(Nat.add (Nat.bits available_work) (n 2)) >= 0 ->", "(Nat.add (Nat.bits available_work) (n 2)) > 0 ->"),
 ("two divisions share a number of a body", "let id = -(Array.length parts * w.count + k) in", "let id = -(w.count + k) in"),
 ("x of <0,x> isn't kept alive by the pair", "let edges = if mixed then [|0; (operand_bodies 2).(0)|] else [||] in", "let edges = if mixed then [|0; 0|] else [||] in"),
 ("the standing zero isn't stored if the pool has none", "if mixed && not (Values.holds (private_root ()).store Canonical_zero) then begin", "if false && not (Values.holds (private_root ()).store Canonical_zero) then begin"),
 ("0 shifted by a tuple is priced as shl.zero", None, None),
 ("the size pass of a product is done before the work is paid for", "let naturals = Option.get (current ()).nums in\n    let definition = env.d.name in", "let naturals = Option.get (current ()).nums in\n    let definition = env.d.name in\n    (if row = `Mul then for i = 1 to 2000 do ignore (Nat.mul (Nat.of_int i) (Nat.of_int i)) done);"),
 ("the least construction of a funded division is 4", "bound (max 5 (x-y+4))", "bound (max 4 (x-y+4))"),
 ("a range is written although a digit in it wasn't read", "| Some _ -> failwith \"Program: the digits of a pass are no range\"", "| Some r -> r.last <- index"),
 ("the far shift is taken one width early", "let wide = Nat.compare (n b) (Nat.bits (n a)) > 0 in", "let wide = Nat.compare (n b) (Nat.bits (n a)) >= 0 in"),
 ("a4 has no manifest of its heads", "if not s.rule_mode && not (e3_rules s.profile) then []", "if not s.rule_mode && s.profile <> \"a3b-pair\" then []"),
]
def sh(*a, cwd=None, t=100): return subprocess.run([str(x) for x in a], cwd=cwd, capture_output=True, text=True, timeout=t)
def one(job):
    k, (name, old, new) = job; d = WORK / ("f%d" % k)
    if old is None: return name, "NOT PLANTED"
    shutil.rmtree(d, ignore_errors=True); shutil.copytree(BUILD, d); t = (d / "program.ml").read_bytes().decode()
    if t.count(old) != 1: return name, "the text stands %d times" % t.count(old)
    (d / "program.ml").write_bytes(t.replace(old, new).encode()); mods = re.findall(r"'(\w+)'|\"(\w+)\"", "")
    for a in (["-open", "Compat", "-c", "program.ml"], ["-open", "Compat", "-c", "driver.ml"]):
        p = sh("ocamlopt", *a, cwd=d)
        if p.returncode: return name, "doesn't compile: " + p.stderr[-300:]
    import runpy; M = runpy.run_path(str(TREE / "reference/ocaml/run.py"))["MODULES"]
    p = sh("ocamlopt", "-o", "evaluator", "compat.cmx", *(m + ".cmx" for m in M), cwd=d)
    if p.returncode: return name, "doesn't link: " + p.stderr[-300:]
    ev = d / "evaluator"; out = {}
    p = sh("python3", TREE / "compiler/m2/editions/E4/tests/run.py", "--set", "large", "--jobs", "1", "--seconds", "5", "--show", "1", "--cmd", f"{ev} {{key}} {{observer}} program-stdin {{bytes}}"); out["set of E4"] = p.stdout.strip().split("\n")[-1] if p.returncode else ""
    sha = sh("python3", "-I", "-B", TREE / "compiler/m2/editions/E3/tests/run.py", "digest", ev).stdout.split()[0]
    p = sh("python3", "-I", "-B", TREE / "compiler/m2/editions/E3/tests/run.py", "evaluator", ev, sha); out["set of E3"] = "seen" if p.returncode else ""
    p = sh("python3", TREE / "reference/ocaml/linux-quickstart.py", d, "suites"); out["older suites"] = (p.stderr.strip().split("\n")[-1][:60]) if p.returncode else ""
    p = sh("python3", TREE / "compiler/m2/development/a4_ends.py", "--reference", ev); out["a4_ends --reference"] = "seen" if p.returncode else ""
    p = sh("python3", HERE / "starts.py", ev, SECOND, 500, "faults", t=170); out["my 500 starts"] = "seen" if p.returncode else ""
    return name, out
if __name__ == "__main__":
    WORK.mkdir(exist_ok=True); pick = [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else range(-1, len(F))
    jobs = [(k, ("no fault", "(* E4 is read as E3", "(* E4 is read as E3") if k < 0 else F[k]) for k in pick]
    with ThreadPoolExecutor(3) as ex:
        for (k, _), (n, o) in zip(jobs, ex.map(one, jobs)):
            kept = [a + ": " + b if b != "seen" else a for a, b in o.items() if b and not a.startswith("my")] if type(o) is dict else o
            print("%2d  %s\n      kept tests: %s\n      my starts:  %s" % (k, n, ("; ".join(kept) or "NOT SEEN") if type(o) is dict else o, (o["my 500 starts"] or "not seen") if type(o) is dict else "-"), flush=True)
