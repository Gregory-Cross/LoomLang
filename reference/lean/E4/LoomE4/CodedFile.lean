import LoomE4.CodedRight
/-
The small tool. While Lean reads this text, `coded_file name "path"` reads a document (the path starts in the folder of the library) and defines

    name.tree        its tree, with numbers for names
    name.piece       its bytes, as one number and their count
    name.bytes       the bytes: what `name.piece` is the number of. This is the file of the theorems
    name.docPool     the pool of the document
    name.input       the value that the run gets, and name.allowance

Nothing that it does has to be believed but one thing: that `name.bytes` are the bytes of the file on the disk. `run_cmd sameFile name.bytes "path"` compares them once more. The rest is
proved by `by kernel`: Lean's kernel computes both sides and compares them. The tool stops if the document isn't written without spaces, has a letter that isn't ASCII, plans an
interruption, or doesn't follow the rules.
-/
namespace LoomE4.Written.Coded
open Lean Elab Command Meta

instance : Inhabited K := ⟨.null⟩

partial def code : Decode.J → K
  | .null => .null
  | .num n => .num n
  | .str s => .str (number s.toList)
  | .arr l => .arr (l.map code)
  | .obj l => .obj (l.map fun p => (number p.1.toList, code p.2))

def natKPair : Lean.Expr := mkApp2 (.const ``Prod [.zero, .zero]) (.const ``Nat []) (.const ``K [])
partial def K.quoted : K → Lean.Expr
  | .null => .const ``K.null []
  | .num n => .app (.const ``K.num []) (mkRawNatLit n)
  | .str s => .app (.const ``K.str []) (mkRawNatLit s)
  | .arr l => .app (.const ``K.arr []) (l.foldr (fun k e => mkApp3 (.const ``List.cons [.zero]) (.const ``K []) k.quoted e) (.app (.const ``List.nil [.zero]) (.const ``K [])))
  | .obj l => .app (.const ``K.obj []) (l.foldr (fun p e => mkApp3 (.const ``List.cons [.zero]) natKPair
      (mkApp4 (.const ``Prod.mk [.zero, .zero]) (.const ``Nat []) (.const ``K []) (mkRawNatLit p.1) p.2.quoted) e) (.app (.const ``List.nil [.zero]) natKPair))

partial def valueQuoted : Value → Lean.Expr
  | .nat n => .app (.const ``Value.nat []) (mkRawNatLit n)
  | .tuple xs => .app (.const ``Value.tuple []) (xs.foldr (fun x e => mkApp3 (.const ``List.cons [.zero]) (.const ``Value []) (valueQuoted x) e)
      (.app (.const ``List.nil [.zero]) (.const ``Value [])))
  | .case c j x => mkApp3 (.const ``Value.case []) (mkApp2 (.const ``Choice.mk []) (mkStrLit c.name) (mkRawNatLit c.count)) (mkRawNatLit j) (valueQuoted x)

/-- Closes `a = b` if the kernel computes the same on both sides. If it doesn't, the kernel refuses the theorem. -/
elab "kernel" : tactic => do
  let g ← Tactic.getMainGoal
  let some (_, l, _) := (← instantiateMVars (← g.getType)).eq? | throwError "no equation"
  g.assign (← mkEqRefl l)
  Tactic.replaceMainGoal []

def define (name : Name) (type value : Lean.Expr) : CommandElabM Unit :=
  liftCoreM <| addAndCompile <| .defnDecl { name, levelParams := [], type, value, hints := .abbrev, safety := .safe }

elab "coded_file " name:ident path:str : command => do
  let path := path.getString
  let bytes ← IO.FS.readBinFile path
  let some text := String.fromUTF8? bytes | throwError "{path} is not UTF-8"
  let k ← match Decode.read text with
    | .ok t => pure (code t)
    | .error e => throwError "{path}: {e}"
  let p := k.piece
  unless p.bytes == bytes do throwError "{path} has a space outside a string, or a letter that isn't ASCII"
  let some (_, input, allowance) := rest k | throwError "{path}: no start by the rules, or one with an interruption"
  let name := (← getCurrNamespace) ++ name.getId
  define (name ++ `tree) (.const ``K []) k.quoted
  define (name ++ `piece) (.const ``Piece []) (mkApp2 (.const ``Piece.mk []) (mkRawNatLit p.value) (mkRawNatLit p.size))
  define (name ++ `bytes) (.const ``ByteArray []) (.app (.const ``Piece.bytes []) (.const (name ++ `piece) []))
  let some (.obj pool) := part k w_pool | throwError "{path} has no pool"
  define (name ++ `docPool) (.app (.const ``List [.zero]) natKPair) (K.obj pool).quoted.appArg!
  define (name ++ `input) (.const ``Value []) (valueQuoted input)
  define (name ++ `allowance) (.const ``Pair []) (mkApp2 (.const ``Pair.mk []) (mkRawNatLit allowance.W) (mkRawNatLit allowance.C))

/-- `coded_program name "path"`: `name.program`, `name.declarations` and `name.pool` are these three members of a `program.json`. How the file is laid out doesn't matter. -/
elab "coded_program " name:ident path:str : command => do
  let path := path.getString
  let k ← match Decode.read (← IO.FS.readFile path) with
    | .ok t => pure (code t)
    | .error e => throwError "{path}: {e}"
  let .obj l := k | throwError "{path} is no object"
  let some p := find l w_program | throwError "{path} has no program"
  let some d := find l w_declarations | throwError "{path} has no declarations"
  let some (.obj pool) := find l w_pool | throwError "{path} has no pool"
  let name := (← getCurrNamespace) ++ name.getId
  define (name ++ `program) (.const ``K []) p.quoted
  define (name ++ `declarations) (.const ``K []) d.quoted
  define (name ++ `pool) (.app (.const ``List [.zero]) natKPair) (K.obj pool).quoted.appArg!

/-- Are these the members of that `program.json`? -/
def sameProgram (program declarations : K) (pool : List (Nat × K)) (path : String) : CommandElabM Unit := do
  match Decode.read (← IO.FS.readFile path) with
  | .ok (.obj l) =>
    unless l.lookup "program" == some program.dec && l.lookup "declarations" == some declarations.dec && l.lookup "pool" == some (K.obj pool).dec do
      throwError "{path} isn't the program of the theorems"
    logInfo m!"program: {path} is that of the theorems"
  | _ => throwError "{path} can't be read"

/-- Are these the bytes of that file? `run_cmd sameFile name.bytes "path"` -/
def sameFile (bytes : ByteArray) (path : String) : CommandElabM Unit := do
  unless (← IO.FS.readBinFile path) == bytes do throwError "{path} isn't the file of the theorems"
  logInfo m!"file: {path} is that of the theorems, {bytes.size} bytes"

end LoomE4.Written.Coded
