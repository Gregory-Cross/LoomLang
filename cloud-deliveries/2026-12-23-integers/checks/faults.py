"""Planted faults: change one line of the patched evaluator, build it, and see whether the comparison notices: a few drawn
programs first, and if these agree, the grid of small operands.
   faults.py TREE WORKFOLDER SECOND.py [PROGRAMS SEED]     TREE is edition 4 with 11-integers.patch; WORKFOLDER must not exist"""
import concurrent.futures as cf, os, pathlib, re, runpy, shutil, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
FAULTS = [
 ("the quotient isn't raised for a negative dividend", "(if rest && !lowest_zero >= width then width + 1 else width)", "width"),
 ("Q+1 is written as Q", "(if not f.rest || round > f.lowest_zero then", "(if true then"),
 ("the digit of Q+1 at place K is left out", "| Some f when f.rest && f.lowest_zero = rounds -> keep_quotient rounds 1", "| Some f when f.rest && f.lowest_zero = -1 -> keep_quotient rounds 1"),
 ("one step fewer in funded-negative", "(Nat.add steps Nat.one) (interval low high)", "steps (interval low high)"),
 ("8 fields in place of 10", '(a + 5) 10 span', '(a + 5) 8 span'),
 ("S of funded-negative always goes to a+5", "if b > 1 && a <= 2 * b - 3 then a + 5 else a + 4", "if b > 1 then a + 5 else a + 4"),
 ("S of funded-negative begins at 5 for a = b+1", "else if a = b then 5 else 6 in", "else 5 in"),
 ("the sign of the quotient ignores the divisor", "Division ((not b_negative, quotient)", "Division ((true, quotient)"),
 ("short-negative gives +1 always", "Division ((not b_negative, [|true|])", "Division ((false, [|true|])"),
 ("isub doesn't turn the sign", "if op = Iadd then b_negative else not b_negative in", "b_negative in"),
 ("a difference has the sign of the left operand", "(if left_larger then a_negative else right_negative)", "a_negative"),
 ("a difference is priced with m+1 columns", '"difference" ~expression widest 4 0 (n (2 * widest))', '"difference" ~expression widest 4 0 (n (2 * widest + 2))'),
 ("two negatives compare like their magnitudes", "if a_negative then 2 - ordinal else ordinal", "ordinal"),
 ("iabs keeps the sign", "op = Ineg && not a_negative", "(op = Ineg) <> a_negative"),
 ("undefined is none", "constant (Option.get c.c_undefined)", "constant c.c_none"),
 ("a formed negative is called natural", 'header = (if Core.negative value then Negative_node else Natural_node)', 'header = (ignore Negative_node; Natural_node)'),
 ("the range complement isn't written when s = 0 in the emission", 'let y = read "complement" 2 place in\n      let cell = y - buffer', 'let y = (match second with Some f when not f.rest -> 0 | _ -> read "complement" 2 place) in\n      let cell = y - buffer'),
 ("a unary operation drops two operands", "stage_action (Make (reference,[||],count));\n        (reference, shown_ranges", "stage_action (Make (reference,[||],1));\n        (reference, shown_ranges"),
 ("remainder before quotient", "compound (Tuple_node 2) [first; second]", "compound (Tuple_node 2) [second; first]"),
 ("the names of a drop-in negative access", '"negative-payload" | _', '"natural-payload" | _'),
]
def build(tree, out, fault):
    shutil.copytree(tree / "reference/ocaml", out / "t/reference/ocaml")
    p = out / "t/reference/ocaml/src/program.ml"; s = p.read_text(encoding="utf-8")
    if fault: assert s.count(fault[1]) == 1, (s.count(fault[1]), fault[0]); s = s.replace(fault[1], fault[2]); p.write_text(s, encoding="utf-8")
    r = runpy.run_path(str(out / "t/reference/ocaml/run.py")); b = out / "b"; b.mkdir()
    locks = r["lock_entries"](r["SOURCE_LOCK"] + r["SWITCH_LOCKS"]["regular"], 18)
    data = p.read_bytes(); locks[pathlib.Path("program.ml")] = {"path": "program.ml", "bytes": len(data), "sha256": r["sha256"](data)}
    r["stage_sources"](b, False, locks)
    q = (out / "t/reference/ocaml/linux-quickstart.py").read_text(); (b / "compat.ml").write_text(q.split('write_text("""', 1)[1].split('""")', 1)[0])
    cc = lambda *a: subprocess.run(["ocamlopt", "-w", "-a", *a], cwd=b, check=True, capture_output=True)
    cc("-c", "compat.ml")
    for m in r["MODULES"]:
        if (b / (m + ".mli")).exists(): cc("-open", "Compat", "-c", m + ".mli")
        cc("-open", "Compat", "-c", m + ".ml")
    cc("-o", "evaluator", "compat.cmx", *(m + ".cmx" for m in r["MODULES"])); return b / "evaluator"
def main():                            # FAULT_FROM and FAULT_TO in the environment take a part of the list
    tree, folder, second = map(pathlib.Path, sys.argv[1:4]); count, seed = (sys.argv[4:6] + ["250", "7"][len(sys.argv) - 4:])[:2] if len(sys.argv) > 4 else ("250", "7")
    folder.mkdir()
    def one(k):
        fault = None if k == 0 else FAULTS[k - 1]
        e = build(tree, folder / str(k), fault)
        run = lambda *a: subprocess.run([sys.executable, str(HERE / "compare.py"), str(e), str(second), *a, "--jobs", "1"], capture_output=True, text=True)
        p = run(count, seed)
        if p.returncode == 0: p = run("4", seed, "--grid")          # what the few drawn programs miss, the grid of small operands must see
        return k, "no fault" if k == 0 else fault[0], p.returncode, (p.stdout.splitlines() or [p.stderr[-300:]])[0]
    lo, hi = int(os.environ.get("FAULT_FROM", 0)), int(os.environ.get("FAULT_TO", len(FAULTS))); wanted = range(lo, hi + 1); planted = sum(k > 0 for k in wanted); seen = 0
    with cf.ThreadPoolExecutor(4) as pool:
        for k, name, code, line in pool.map(one, wanted):
            good = code == (0 if k == 0 else 1) and " runs, " in line; seen += good and k > 0
            print(f"{'ok ' if good else 'BAD'} {k:2} {'agrees ' if code == 0 else 'noticed'}  {name} | {line}", flush=True)
    print(f"{seen} of {planted} faults noticed"); return 0 if seen == planted else 1
sys.exit(main())
