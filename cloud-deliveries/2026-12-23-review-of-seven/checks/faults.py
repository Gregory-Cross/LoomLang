"""faults.py BUILD AUTHOR_FOLDER SCRATCH : ten faults, one at a time, in the built program.ml of both patches. Who notices: the author's 580 starts
(their digests), the 28 starts of hand/, 1500 random programs of cross.py. Fault 0 is no fault. No fault touches how values are let go of."""
import re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
build, author, scratch = [Path(a).resolve() for a in sys.argv[1:4]]; here = Path(__file__).resolve().parent
F = [("none (control)", "", ""),
 ("mul: the carry keeps 6 digits", "carry := !sum lsr 1", "carry := (!sum lsr 1) land 63"),
 ("exact width missing where S is an interval with equal ends", "| Interval (Number low, Number high) -> equal low high", "| Interval (Number _, Number _) -> None"),
 ("divmod: a subtract sweep shown also when q = 0", "      let one = !relation>=0 in\n", "      let one = !relation>=0 in\n      if not one then for place=0 to b-1 do ignore (read 2 place \"subtract\") done;\n"),
 ("divmod, a < b: the tuple takes the first number", "let fresh = fresh_name in\n    if natural_domain", "let first = ref None in let fresh () = if mixed && plan.route = B8.Short && !first = None then (let k = fresh_name () in first := Some k; let q = fresh_name () in q) else if mixed && plan.route = B8.Short then (match !first with Some k when (private_root ()).number mod 3 = 0 -> k | _ -> fresh_name ()) else fresh_name () in\n    if natural_domain"),
 ("certificate: the width of the left operand", '"row",str price_row;"width",i right_width', '"row",str price_row;"width",i left_width'),
 ("the limit of the build is met before the refusal for construction", "let construction, emit_digits = measure digit in", "let construction, emit_digits = measure digit in\n    (match row with `Mul | `Bits Shl -> ignore (Bits.grown ~site ~visit construction) | _ -> ());"),
 ("divmod: S from 6 where b >= 2", "Widths.Interval (bound 5, bound plan.bound)", "Widths.Interval (bound 6, bound plan.bound)"),
 ("divmod: the operands of the deficit exchanged", '"operands",Json.Arr [reference_json left;reference_json right];"price_row",str route', '"operands",Json.Arr [reference_json right;reference_json left];"price_row",str route'),
 ("divmod by a number of one digit: requested keeps null", "requested := exact_width;", "requested := None;"),
 ("a4-pair: analysis and rules have no row", "| Some _ when e3_rules s.profile -> []", '| Some _ when s.profile = "a3b-pair" -> []')]
src = (build / "program.ml").read_text(encoding="utf-8"); objs = [m + ".cmx" for m in "early nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()]
def make(n):
    name, x, y = F[n]
    if x and src.count(x) != 1: return "NOT PLANTED: %d places" % src.count(x)
    f = scratch / ("f%d" % n); shutil.rmtree(f, ignore_errors=True); shutil.copytree(build, f); (f / "program.ml").write_text(src.replace(x, y) if x else src, encoding="utf-8")
    for s in (["-open", "Early", "-c", "program.ml"], ["-open", "Early", "-c", "admission.ml"], ["-open", "Early", "-c", "driver.ml"], ["-o", "evaluator", *objs]):
        c = subprocess.run(["ocamlopt", "-w", "-a", *s], cwd=f, capture_output=True, text=True)
        if c.returncode: return "NOT BUILT " + c.stderr[:400]
with ThreadPoolExecutor(4) as t: built = list(t.map(make, range(len(F))))
def ask(*a): return subprocess.run([sys.executable, "-B", *map(str, a)], capture_output=True, text=True).stdout
for n, (name, *_) in enumerate(F):
    if built[n]: print(n, name, built[n]); continue
    e = scratch / ("f%d" % n) / "evaluator"
    own = re.search(r"different (\d+)", ask(author / "checks/expected.py", e, author / "starts/starts.jsonl", author / "starts/expected.tsv"))[1]
    hand = re.search(r"different (\d+)", ask(here / "judge.py", e, here.parent / "hand/starts.jsonl", here.parent / "hand/expected.jsonl"))[1]
    c = ask(here / "cross.py", e, 1500, "f", "new"); odd = sum(int(l.split()[0]) for l in c.splitlines() if re.match(r" *\d+  (DIFFERENT|exit)", l))
    pre = sum(int(l.split()[0]) for l in c.splitlines() if "pre-entry" in l and "structural" not in l)
    print("%2d  author %4s of 1160   hand %2s of 56   random %4d of 1500   %s" % (n, own, hand, odd + pre, name), flush=True)
