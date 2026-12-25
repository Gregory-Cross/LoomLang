"""Plant one fault at a time in a scratch copy of the staged evaluator sources and hold each against the sets.
usage: faults.py CLONE BUILD SCRATCH.   The pins of linux-quickstart.py cover the clone's sources; the copy of the staged ones is linked again as a4_limit.py does it."""
import pathlib, shutil, subprocess, sys
from collections import Counter
C, B, W = map(pathlib.Path, sys.argv[1:4]); W.mkdir(parents=True, exist_ok=True)
import runpy; ORDER = runpy.run_path(str(C/"reference/ocaml/run.py"))["MODULES"]
FAULTS = [
 ("none", None, None),
 ("mul: price 1 too high", "let gamma = Nat.add (B8.scale a (n b)) (Nat.add r r) in", "let gamma = Nat.add Nat.one (Nat.add (B8.scale a (n b)) (Nat.add r r)) in"),
 ("shr: no far row in the quote", "let wide = Nat.compare (n b) (Nat.bits (n a)) > 0 in", "let wide = false in"),
 ("divmod: the labels quotient and remainder swapped", 'let qr,qs = stage_natural "quotient" qbits in let rr,rs = stage_natural "remainder" rbits in', 'let qr,qs = stage_natural "remainder" qbits in let rr,rs = stage_natural "quotient" rbits in'),
 ("divmod: the remainder takes its number first", 'let qr,qs = stage_natural "quotient" qbits in let rr,rs = stage_natural "remainder" rbits in', 'let rr,rs = stage_natural "remainder" rbits in let qr,qs = stage_natural "quotient" qbits in'),
 ("divmod: the tuple is (r, q)", "let r,fields = tuple ?parts:(if mixed then Some [|qr;rr|] else None) [qr;rr]", "let r,fields = tuple ?parts:(if mixed then Some [|rr;qr|] else None) [rr;qr]"),
 ("or gives xor", "Or -> x lor y", "Or -> x lxor y"),
 ("xor gives or", "Xor -> x lxor y", "Xor -> x lor y"),
 ("divmod by 0 gives (x, 0)", "let edges = if mixed then [|0; (operand_bodies 2).(0)|] else [||] in\n        let r,fields = tuple ~edges [Canonical_zero;left]", "let edges = if mixed then [|(operand_bodies 2).(0); 0|] else [||] in\n        let r,fields = tuple ~edges [left;Canonical_zero]"),
 ("shl.zero: price 4 too high", "let p = Nat.bits (Nat.of_int 6) in", "let p = Nat.bits (Nat.of_int 8) in"),
 ("a long division costs 1 less", "List.fold_left Nat.add (Nat.of_int (b+bound))", "List.fold_left Nat.add (Nat.of_int (b+bound-1))"),
]
text = (B/"program.ml").read_text(encoding="utf-8")
for k, (name, old, new) in enumerate(FAULTS):
    d = W/f"f{k:02}"; shutil.rmtree(d, ignore_errors=True); shutil.copytree(B, d); (d/"evaluator").unlink()
    if old:
        assert text.count(old) == 1, (name, text.count(old)); (d/"program.ml").write_text(text.replace(old, new), encoding="utf-8")
        for m in ORDER[ORDER.index("program"):]:
            if (d/(m+".mli")).exists(): subprocess.run(["ocamlopt", "-open", "Compat", "-c", m+".mli"], cwd=d, check=True)
            subprocess.run(["ocamlopt", "-open", "Compat", "-c", m+".ml"], cwd=d, check=True)
    subprocess.run(["ocamlopt", "-o", "evaluator", "compat.cmx", *(m+".cmx" for m in ORDER)], cwd=d, check=True)
    row = [name]
    for which in ("small", "large"):
        out = W/"out.tsv"; q = subprocess.run([sys.executable, "-B", str(C/"compiler/m2/editions/E4/tests/run.py"), "--set", which, "--jobs", "4", "--show", "0", "--out", str(out), "--cmd", f"{d}/evaluator {{key}} {{observer}} program-stdin {{bytes}}"], capture_output=True, text=True)
        lines = [l.split("\t") for l in out.read_text(encoding="utf-8").splitlines()]; o = Counter(l[2] for l in lines); v = Counter(l[0] for l in lines)
        row.append(f"{which}: exit {q.returncode}, ordinary {o['ordinary']}, linked-exact {o['linked-exact']}, different {v['different']}, incomplete {v['incomplete']}")
        if which == "large" and lines: row.append("first: " + " ".join(lines[0][1:4])[:230])
    print("\t".join(row), flush=True)
