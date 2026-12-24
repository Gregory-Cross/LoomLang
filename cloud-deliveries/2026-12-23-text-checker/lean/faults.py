"""python3 faults.py E3_FOLDER : does the proof notice a weaker checker or another runtime? E3_FOLDER is a copy of reference/lean/E3 with Text.lean,
TextProof.lean and TextExamples.lean in LoomE3, built once. Plants one change at a time in a copy of Text.lean; each must break the proof."""
import os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
E3 = Path(sys.argv[1]).resolve()
TEXT = (E3 / "LoomE3/Text.lean").read_text()
F = [("checker: a let's variable may go into a full cell", "a.ok ap f false ρ F && !F.contains x && x != a.dest", "a.ok ap f false ρ F && x != a.dest"),
     ("checker: a jump anywhere", ".jump => last && g == f", ".jump => g == f"),
     ("checker: a jump into another definition", "last && g == f && ", "last && "),
     ("checker: a jump with a value left", "F.all (ρ.contains ·) && ", ""),
     ("checker: an operand's cell is not remembered", "as.ok ap f ρ (a.dest :: F)", "as.ok ap f ρ F"),
     ("checker: a branch's value in another cell", "&& a.dest == d && a.ok ap f last (x :: ρ)", "&& a.ok ap f last (x :: ρ)"),
     ("checker: a result may go into a full cell", "&& !(F.contains d) && (h != .value", "&& (h != .value"),
     ("checker: any number of arguments", "| .call g, .call => ap[g]?.map Prod.fst == some cs.length", "| .call g, .call => (ap[g]?).isSome"),
     ("text: a let's variable stays", "(b.lines (x :: ρ) ++ [.release x])", "(b.lines (x :: ρ))"),
     ("text: operands stay", ".op s o cs d :: cs.reverse.map .release", "[.op s o cs d]"),
     ("text: arguments from right to left", "| .cons a as => a.lines ρ ++ as.lines ρ", "| .cons a as => as.lines ρ ++ a.lines ρ"),
     ("runtime: a read costs two", "| some v, none => payT σ s localQuote c", "| some v, none => payT σ s { localQuote with work := 2 } c"),
     ("runtime: a jump keeps the old frame", ".go { c with code := code b, mem := params vs, bal := p, trace := t }", ".go { c with code := code b, bal := p, trace := t }"),
     ("runtime: no way for a value of another choice", "else if c.mem to = none then .go { c with code := r, mem := (c.mem.set to (some .none)).set d none } else .fault", "else .fault")]


def one(f):
    what, old, new = f
    assert TEXT.count(old) == 1, (what, TEXT.count(old))
    with tempfile.TemporaryDirectory() as at:
        at = Path(at); (at / "LoomE3").mkdir()
        (at / "LoomE3/Text.lean").write_text(TEXT.replace(old, new))
        (at / "LoomE3/TextProof.lean").write_text((E3 / "LoomE3/TextProof.lean").read_text())
        for x in (E3 / ".lake/build/lib/lean/LoomE3").glob("*.olean*"):           # the folder of edition 3, already built
            if not x.name.startswith("Text"): (at / "LoomE3" / x.name).symlink_to(x)
        env = dict(os.environ, LEAN_PATH=str(at))
        a = subprocess.run(["lean", "-R", at, "-o", at / "LoomE3/Text.olean", at / "LoomE3/Text.lean"], env=env, capture_output=True, text=True)
        b = subprocess.run(["lean", "-R", at, at / "LoomE3/TextProof.lean"], env=env, capture_output=True, text=True) if a.returncode == 0 else a
        line = next((x for x in (b.stdout + b.stderr).splitlines() if "error" in x), "")
        return what, ("Text.lean itself fails" if a.returncode else "proof fails" if b.returncode else "NOT NOTICED"), line.split("TextProof.lean:")[-1][:90]


with ThreadPoolExecutor(2) as pool: rows = list(pool.map(one, [("nothing changed", "end LoomE3.Text\n", "end LoomE3.Text\n"), *F]))
for r in rows: print(" | ".join(r))
sys.exit(rows[0][1] != "NOT NOTICED" or any(r[1] != "proof fails" for r in rows[1:]))
