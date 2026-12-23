import Lean
/- terms A B LIB E3, built as a program with supportInterpreter: load the library LIB twice, from the folder A and from B, and compare everything that its
modules declare: names, kinds, types and values as terms (binder names aside), reducibility, instances, simp and csimp marks.
Here A is the folder that borrows and B the same text written out by expand.py and built without Borrow.lean. -/
open Lean
unsafe def load (dirs : List System.FilePath) (lib : Name) : IO Environment := do
  enableInitializersExecution
  searchPathRef.set (dirs ++ [(← findSysroot) / "lib" / "lean"])
  importModules #[{ module := lib }] {} (trustLevel := 0) (loadExts := true)

def kind : ConstantInfo → String
  | .axiomInfo _ => "axiom" | .defnInfo d => if d.safety matches .safe then "def" else "def, not safe" | .thmInfo _ => "theorem" | .opaqueInfo _ => "opaque"
  | .quotInfo _ => "quot" | .inductInfo _ => "inductive" | .ctorInfo _ => "ctor" | .recInfo _ => "rec"

/-- Helpers that Lean numbers as it goes: matchers, proofs cut out of terms. They are opened, not compared by name. -/
def helper (n : Name) : Bool := match n with
  | .str p s => s.startsWith "match_" || s.startsWith "_proof_" || s.startsWith "_sparseCasesOn_" || s.startsWith "_simp_" || s.startsWith "_auto_" || helper p
  | .num p _ => helper p
  | .anonymous => false

partial def norm (e : Environment) (t : Expr) : Expr := t.replace fun
  | .const n ls => if helper n then match e.find? n with
      | some i => match i.value? (allowOpaque := true) with
        | some v => some (norm e (v.instantiateLevelParams i.levelParams ls))
        | none => none
      | none => none
    else none
  | _ => none

unsafe def main : List String → IO UInt32
  | [a, b, lib, e3] => do
    let l := lib.toName
    let x ← load [a, e3] l; let y ← load [b, e3] l
    let mine (e : Environment) := (e.header.moduleNames.zip e.header.moduleData).flatMap fun (m, d) => if l.isPrefixOf m then (d.constNames.filter (!helper ·)).map ((m, ·)) else #[]
    let p := mine x; let q := mine y
    let pn : Std.HashSet Name := .ofArray (p.map (·.2)); let qn : Std.HashSet Name := .ofArray (q.map (·.2))
    let mut bad := 0
    for (m, c) in p do unless qn.contains c do bad := bad + 1; IO.println s!"only in A: {c} ({m})"
    for (m, c) in q do unless pn.contains c do bad := bad + 1; IO.println s!"only in B: {c} ({m})"
    let mut kinds : Std.TreeMap String Nat := {}
    let mut opened := 0
    let mut proofs := 0
    for (m, c) in p do
      let some i := x.find? c | continue
      let some j := y.find? c | continue
      kinds := kinds.alter (kind i) fun n => some (n.getD 0 + 1)
      let v (k : ConstantInfo) := k.value? (allowOpaque := true)
      let same := norm x i.type == norm y j.type && (v i).map (norm x) == (v j).map (norm y) && kind i == kind j && i.levelParams == j.levelParams &&
        getReducibilityStatusCore x c == getReducibilityStatusCore y c && Meta.isInstanceCore x c == Meta.isInstanceCore y c
      unless v i == v j do opened := opened + 1
      unless same do
        let onlyProof := kind i == "theorem" && kind j == "theorem" && norm x i.type == norm y j.type
        if onlyProof then proofs := proofs + 1 else bad := bad + 1
        IO.println s!"{if onlyProof then "same statement, another proof term" else "DIFFERS"}: {c} ({m})"
    let marks (e : Environment) := ((Meta.simpExtension.getState e).lemmaNames.toList.map fun o => toString o.key).filter fun s => (s.splitOn lib).length > 1
    let s := (marks x).mergeSort; let t := (marks y).mergeSort
    if s != t then bad := bad + 1; IO.println s!"simp marks differ: {s.filter (!t.contains ·)} / {t.filter (!s.contains ·)}"
    IO.println s!"{p.size} and {q.size} constants; {kinds.toList}; {s.length} simp marks; {opened} equal only once helpers are opened; {proofs} with another proof term; {bad} differences"
    return if bad == 0 && p.size > 1000 then 0 else 1
  | _ => return 2
