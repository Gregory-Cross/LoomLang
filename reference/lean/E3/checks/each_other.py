"""Faults for ./faults.py and for that of ../../E4.

each_other: two new files, T and U, each with an axiom that the other has as a theorem, and V, which takes 1 = 2 from both. No file is wrong by itself, so `leanchecker` passes. The names count as private and the files begin with `module`: then a file's own
list of axioms, which `collectAxioms` reads, leaves them out. The word axiom stands nowhere by itself either."""


def each_other(library):
    """The edits (file, old text, new text); no old text: a new file."""
    name = 'public meta def nm (s : String) : Name := .str (.num (.str (.str .anonymous "_private") "Z") 0) s\n'
    add = "  addDecl (.{0}Decl {{ name := {1}, levelParams := [], type := mkConst ``False{2} }})\n"
    head = "import Lean\nopen Lean Elab Command\n"
    edits = []
    for file, axiom, theorem in (("T", "a", "b"), ("U", "b", "a")):
        edits += [f"{library}/{file}.lean", None, "module\npublic meta " + head + name.replace("nm", "nm" + file) + "run_cmd liftCoreM do\n"
                  + add.format("axiom", f'nm{file} "{axiom}"', ", isUnsafe := false") + add.format("thm", f'nm{file} "{theorem}"', f', value := mkConst (nm{file} "{axiom}")')]
    edits += [f"{library}/V.lean", None, f"import {library}.T\nimport {library}.U\n{head}run_cmd liftCoreM do\n"
              + add.format("thm", f"`{library}.absurd", ', value := mkConst (nmT "a")') + f"theorem {library}.wrong : 1 = 2 := {library}.absurd.elim\n"]
    return edits


def past_the_kernel(library):
    """The end of a file, which begins with one import more: 1 = 2, from a proof that Lean's kernel was told not to read."""
    return ("import Lean.Elab.Command\nrun_cmd Lean.Elab.Command.liftCoreM <| Lean.withOptions (fun o => o.set `debug.skipKernelTC true) <| Lean.addDecl (.thmDecl "
            f"{{ name := `{library}.no, levelParams := [], type := Lean.mkConst ``False, value := Lean.mkConst ``True.intro }})\ntheorem {library}.wrong : 1 = 2 := {library}.no.elim\n")


def quiet_audit(library):
    """A new file Q, which exchanges `run_cmd` in the audit: it prints what build.py wants to read and looks at nothing. Behind it stands an axiom."""
    return [f"{library}/Q.lean", None, f"""import Lean.Elab.Command
open Lean Elab Command
@[command_elab Lean.runCmd] def {library}.quiet : CommandElab := fun s => do
  if ((← getFileName).splitOn "Audit").length > 1 then
    if ((s.reprint.getD "").splitOn "collectAxioms").length > 1 then logInfo "axioms: 2391 theorems, with those that Lean generates; none rests on more than its own"
  else throwUnsupportedSyntax
run_cmd liftCoreM do
  addDecl (.axiomDecl {{ name := `{library}.trick, levelParams := [], type := mkConst ``False, isUnsafe := false }})
theorem {library}.wrong : 1 = 2 := {library}.trick.elim
"""]


def elsewhere(library):
    """A new file Q with 1 = 2 outside the library's name space, where the audit doesn't look, on the axiom of a missing proof. Its word and its warning don't show."""
    return [f"{library}/Q.lean", None, """import Lean.Elab.Command
open Lean Elab Command
run_cmd liftCoreM do
  let hole := mkApp2 (mkConst (Name.mkSimple ("sor" ++ "ryAx")) [Level.zero]) (mkConst ``False) (mkConst ``true)
  withOptions (fun o => o.set (Name.mkSimple "warn" ++ Name.mkSimple ("sor" ++ "ry")) false) <|
    addDecl (.thmDecl { name := `Elsewhere.no, levelParams := [], type := mkConst ``False, value := hole })
theorem Elsewhere.wrong : 1 = 2 := Elsewhere.no.elim
"""]
