#!/usr/bin/env python3
"""Twenty planted faults of the reviewer, chosen from the page and the evaluator's text before the author's list was opened.
    python3 plant20.py BUILD_FOLDER TESTS_FOLDER OUT.tsv
BUILD_FOLDER is what linux-quickstart.py build leaves. Each fault is one or more exact replacements in program.ml, each found once."""
import shutil, subprocess, sys, os, tempfile, json
F = [
 ("01 S of shr near: the lower end isn't raised to 1", [("else interval (n (max 1 (a - (1 lsl b - 1)))) (n r) }", "else interval (n (max 0 (a - (1 lsl b - 1)))) (n r) }")]),
 ("02 the certified stop begins one width later, b >= bits(W)+3", [("(Nat.add (Nat.bits available_work) (n 2)) >= 0 ->", "(Nat.add (Nat.bits available_work) (n 3)) >= 0 ->")]),
 ("03 S of xor at equal widths goes up to a", [("| Xor when a = b -> interval Nat.one (n (max 1 (a - 1)))", "| Xor when a = b -> interval Nat.one (n a)")]),
 ("04 the emission of a product goes over all columns, also if a factor is 0", [("Nat.of_int count, (fun read keep -> columns a b count read keep; false)", "Nat.of_int count, (fun read keep -> columns a b (a + b) read (fun i d -> if i < count then keep i d); false)")]),
 ("05 a divisor is zero only by the name of the standing zero", [("Some (lazy (B8.is_zero (digits numbers right)))", "Some (lazy (right = Canonical_zero))")]),
 ("06 p of shr is counted from a+b", [("{ price = price (n r) (n a) (n (if wide", "{ price = price (n r) (n (a + b)) (n (if wide")]),
 ("07 S of a division refused for work begins at a-b+3", [("(bound (max 5 (x-y+4))", "(bound (max 5 (x-y+3))")]),
 ("08 the size pass of and, or, xor goes down to place 0", [("      let width = top (", "      let rec sweep_down index = if index >= 0 then (ignore (digit read index); sweep_down (index - 1)) in\n      let width = top ("), ("      Nat.of_int width, (fun read keep -> for index = 0 to width - 1", "      sweep_down (width - 1);\n      Nat.of_int width, (fun read keep -> for index = 0 to width - 1")]),
 ("09 the remainder takes its number before the quotient", [("""let qr,qs = stage_natural "quotient" qbits in let rr,rs = stage_natural "remainder" rbits in""", """let rr,rs = stage_natural "remainder" rbits in let qr,qs = stage_natural "quotient" qbits in""")]),
 ("10 the second slot of a division by zero is a standing zero if x is 0 by a computed name", [("tuple ~edges [Canonical_zero;left]", "tuple ~edges [Canonical_zero;(if B8.is_zero (digits numbers left) then Canonical_zero else left)]")]),
 ("11 point and interval become one interval as soon as the point is 0", [("if Nat.equal point Nat.zero && is_zero low then", "if Nat.equal point Nat.zero then")]),
 ("12 the image of a power is an object also where it is exactly 0", [("Nat.compare (Nat.add (two_to power) plus) minus > 0", "Nat.compare (Nat.add (two_to power) plus) minus >= 0")]),
 ("13 shl of 0: its emission shows the digit as copied", [("""      if a = 1 && read "zero-test" 1 0 = 0 then Nat.one, (fun _ _ -> true)""", """      if a = 1 && read "zero-test" 1 0 = 0 then Nat.one, (fun read _ -> ignore (read "copy" 1 0); true)""")]),
 ("14 xor forgets the right digit at place 64 and above", [("        combine op left right in", "        combine op left (if op = Xor && index >= 64 then 0 else right) in")]),
 ("15 a division forgets the borrow at place 32", [("          borrow := if cell<0 then 1 else 0\n        done", "          borrow := if cell<0 && place <> 32 then 1 else 0\n        done")]),
 ("16 and at a <> b: S is the set of 1 and the lesser width", [("else interval Nat.one (n r)", "else Widths.Set (List.sort_uniq Nat.compare [Nat.one; n r])")]),
 ("17 a short division that lacks construction alone is refused for work", [("""refuse phase (if affordable then "construction" else "work")""", """refuse phase (if affordable && plan.route <> B8.Short then "construction" else "work")""")]),
 ("18 the size pass of a refused shr isn't made if C = 0", [("    let construction, emit_digits = measure digit in", """    let construction, emit_digits = if available_construction = Nat.zero && route = "shr.natural" then Nat.one, (fun _ _ -> true) else measure digit in""")]),
 ("19 the zero test of shl comes before the digits of the amount", [("      let shift = amount b read in\n      if a = 1 && read \"zero-test\" 1 0 = 0", "      let tested = a = 1 && read \"zero-test\" 1 0 = 0 in\n      let shift = amount b read in\n      if tested")]),
 ("20 a certified stop shows the work left less one", [("""["available",Json.Num available_work;""", """["available",Json.Num (Nat.sub_trunc available_work Nat.one);""")]),
]
MODS = "nat json json_in probe_switch core resolved_graph arithmetic program admission driver"
def main():
    build, tests, out = sys.argv[1:4]; rows = []
    text = open(os.path.join(build, "program.ml")).read()
    for name, edits in F:
        t = text
        for old, new in edits:
            assert t.count(old) == 1, (name, t.count(old), old)
            t = t.replace(old, new)
        d = tempfile.mkdtemp(); 
        for f in os.listdir(build): shutil.copy(os.path.join(build, f), d)
        open(os.path.join(d, "program.ml"), "w").write(t)
        cmd = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "relink.sh")).read()
        q = subprocess.run(["bash", "-c", cmd], cwd=d, capture_output=True, text=True)
        if q.returncode: rows.append((name, "DOESN'T BUILD " + q.stderr[-300:], "")); print(rows[-1]); continue
        r = []
        for s in ("small", "large"):
            q = subprocess.run([sys.executable, "-B", os.path.join(tests, "run.py"), "--set", s, "--jobs", "4", "--show", "1", "--cmd", d + "/evaluator {key} {observer} program-stdin {bytes}"], capture_output=True, text=True)
            last = q.stdout.strip().splitlines(); r.append(last[-1].split(":", 1)[1].strip()); first = last[0][:230]
        rows.append((name, r[0], r[1], first)); print("\t".join(rows[-1]), flush=True); shutil.rmtree(d)
    open(out, "w").write("".join("\t".join(r) + "\n" for r in rows))
main()
