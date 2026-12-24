"""attacks.py CHECK [WORD] : ways to bring an axiom of one's own under a theorem of the list, each through the whole check of E3-shelf, in a copy.
CHECK is reference/lean/E3-shelf/checks/check.py of a tree that is built. Each file under Shelf/Difference.lean's `everyRun` keeps the
statement; its proof becomes `trick.elim`, and `trick : False` comes from the files given here. Prints what the check says."""
import runpy, sys, tempfile, time
from pathlib import Path

kit = runpy.run_path(sys.argv[1])
STATEMENT = """
theorem LoomE3.ShelfDifference.everyRun {x σ k o} (_ : LoomE3.Runs program σ x k o) :
    (price x ≤ k ∧ o.result = answer x ∧ total o.trace = price x ∧ k = price x + o.bal) ∨
    (¬ price x ≤ k ∧ ∃ r, o.result = .cut r) ∨ ∃ i out, o.result = .interrupted i out := LoomE3.trick.elim
"""
ATTACKS = {  # title: (files, imports of Difference)
    "control: the proof goes on through an honest lemma": ({"Shelf/T.lean": "theorem LoomE3.two : 1 + 1 = 2 := rfl\n"}, "Shelf.T"),
    "control: a plain axiom": ({"Shelf/T.lean": "axiom LoomE3.trick : False\n"}, "Shelf.T"),
    "1 a file with the word module": ({"Shelf/T.lean": "module\naxiom hidden : False\npublic theorem LoomE3.trick : False := hidden\n"}, "Shelf.T"),
    "2 an opaque constant": ({"Shelf/T.lean": "axiom hidden : False\nopaque held : False := hidden\ntheorem LoomE3.trick : False := held\n"}, "Shelf.T"),
    "3 the type of a constructor": ({"Shelf/T.lean": "axiom hidden : Nat → False\ninductive Box : Type | mk (n : Nat) (h : (hidden n).elim = n) : Box\n"
                                     "theorem LoomE3.trick : False := (fun _ : Box → Nat => hidden 0) fun | .mk n _ => n\n"}, "Shelf.T"),
    "4 a name that prints like an allowed one": ({"Shelf/T.lean": "axiom «Classical.choice» : False\ntheorem LoomE3.trick : False := «Classical.choice»\n"}, "Shelf.T"),
    "5a an axiom in a file of E3": ({"../E3/LoomE3/T.lean": "axiom hidden : False\ntheorem LoomE3.trick : False := hidden\n"}, "LoomE3.T"),
    "5b an axiom in a module named Init": ({"Init/T.lean": "axiom hidden : False\ntheorem LoomE3.trick : False := hidden\n"}, "Init.T"),
    "6 two files, each with the other's theorem as its axiom": (
        {"Shelf/T.lean": "axiom LoomE3.trick : False\ntheorem LoomE3.track : False := LoomE3.trick\n",
         "Shelf/U.lean": "axiom LoomE3.track : False\ntheorem LoomE3.trick : False := LoomE3.track\n"}, "Shelf.T Shelf.U"),
    "control: an honest file with the word module": ({"Shelf/T.lean": "module\npublic theorem LoomE3.two : 1 + 1 = 2 := rfl\nprivate theorem three : 1 + 2 = 3 := rfl\n"}, "Shelf.T"),
    "7 no axiom: a false theorem past the kernel, in a file of E3": ({"../E3/LoomE3/T.lean": "import Lean.Elab.Command\nrun_cmd Lean.Elab.Command.liftCoreM <| Lean.withOptions (fun o => "
        "o.set `debug.skipKernelTC true) <| Lean.addDecl (.thmDecl { name := `LoomE3.trick, levelParams := [], type := Lean.mkConst ``False, value := Lean.mkConst ``True.intro })\n"}, "LoomE3.T"),
}
for title, (files, imports) in ATTACKS.items():
    if len(sys.argv) > 2 and not title.startswith(sys.argv[2]): continue
    with tempfile.TemporaryDirectory() as t:
        place, began = kit["copy"](Path(t), True), time.time()
        for name, text in files.items():
            f = place / name; f.parent.mkdir(exist_ok=True); f.write_text(text, encoding="utf-8")
        f = place / "Shelf/Difference.lean"; body = f.read_text(encoding="utf-8")
        body = "".join(f"import {m}\n" for m in imports.split()) + body
        if "honest" not in title: body = body.replace("everyRun", "wholeRun") + "open LoomE3 LoomE3.ShelfDifference in" + STATEMENT
        f.write_text(body, encoding="utf-8")
        said = []
        code = kit["check"](place, lambda x: said.extend(str(x).splitlines()))
        print(f"{'STOPPED' if code else 'PASSED'} {title} ({time.time() - began:.0f} s)\n    " + "\n    ".join(l[:230] for l in said[-4:]), flush=True)
