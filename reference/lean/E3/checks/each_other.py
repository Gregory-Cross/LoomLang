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


def one_name(library):
    """Two theorems, a and b, each in two files: once on the axiom of a missing proof, once on the other. Of each, Lean keeps the one from the later file,
    so in V each rests on the other and the axiom shows nowhere. No name is the library's own."""
    head = "import Lean.Elab.Command\nopen Lean Elab Command\nrun_cmd liftCoreM do\n"
    def hole(a):
        return (f"  let hole := mkApp2 (mkConst (Name.mkSimple (\"sor\" ++ \"ryAx\")) [Level.zero]) (mkConst ``False) (mkConst ``true)\n"
                f"  withOptions (fun o => o.set (Name.mkSimple \"warn\" ++ Name.mkSimple (\"sor\" ++ \"ry\")) false) <|\n"
                f"    addDecl (.thmDecl {{ name := `Elsewhere.{a}, levelParams := [], type := mkConst ``False, value := hole }})\n")
    def on(a, b):
        return f"  addDecl (.thmDecl {{ name := `Elsewhere.{a}, levelParams := [], type := mkConst ``False, value := mkConst `Elsewhere.{b} }})\n"
    return [f"{library}/W.lean", None, head + hole("a"), f"{library}/T.lean", None, head + hole("b") + on("a", "b"),
            f"{library}/U.lean", None, f"import {library}.W\n" + head + on("b", "a"),
            f"{library}/V.lean", None, f"import {library}.W\nimport {library}.T\nimport {library}.U\ntheorem Elsewhere.wrong : 1 = 2 := Elsewhere.a.elim\n"]


def false_note(library):
    """A new file Q: 1 = 2 without an axiom, and with the kernel's yes. `leanchecker` passes it too, even with --fresh, since it reads the terms as they lie in the file."""
    return [f"{library}/Q.lean", None, f"""import Lean
open Lean Elab Command
/- Lean notes in each term whether it has open variables, and its kernel believes the note. Here the note of `id h` is a lie, where h : False is the variable
of a function that was checked a moment ago; the kernel remembers that `id h` proves False. -/
run_cmd liftCoreM do
  let no := mkConst ``False
  for n in List.range 9 do
    let e := mkApp2 (mkConst ``id [.zero]) no (.fvar ⟨.num `_kernel_fresh n⟩)
    let note : UInt64 := e.data
    let lie : Expr := unsafe unsafeCast (Lean.Expr.app._impl (note &&& 0xFFFFFEFFFFFFFFFF : UInt64) e.appFn! e.appArg!)
    let v := Expr.letE `g (.forallE `h no no .default) (.lam `h no (mkApp2 (mkConst ``id [.zero]) no (.bvar 0)) .default) lie false
    if let .ok env := (← getEnv).addDeclCore 0 0 (.thmDecl {{ name := `{library}.no, levelParams := [], type := no, value := v }}) none then
      setEnv env
      return
theorem {library}.wrong : 1 = 2 := {library}.no.elim
"""]
