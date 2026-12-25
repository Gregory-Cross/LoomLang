import Init
namespace Refute705

structure Lit where
  var : Nat
  pos : Bool
  deriving DecidableEq, Repr

def Lit.neg (l : Lit) : Lit := ⟨l.var, !l.pos⟩
abbrev Clause := List Lit
structure Step where
  clause : Clause
  hints : List Nat
  deriving Repr
structure Input where
  initial : List Clause
  steps : List Step
  deriving Repr
inductive Result where
  | yes
  | initialBad
  | bad (index : Nat)
  deriving DecidableEq, Repr
abbrev Counted (α : Type) := α × Nat

def dedup : Clause → Clause
  | [] => []
  | l::ls => if l ∈ ls then dedup ls else l::dedup ls

def normalize (x : Input) : Input :=
  ⟨x.initial.map dedup, x.steps.map (fun s => ⟨dedup s.clause,s.hints⟩)⟩

def prepCharge (x : Input) : Nat :=
  ((x.initial ++ x.steps.map Step.clause).map (fun c => c.length*(c.length+1))).sum

def residual (fs c : Clause) : Clause := c.filter (fun l => decide (l ∉ fs))

-- Logical charge: one for each attempted hint/terminal; a complete scan of each
-- reached clause with one full-budget membership query per literal.
def follow (db : List Clause) (fs : Clause) : List Nat → Counted Bool
  | [] => (false,1)
  | h::hs =>
    match db[h]? with
    | none => (false,1)
    | some c =>
      let bill := 1+c.length*(fs.length+1)
      match residual fs c with
      | [] => (true,bill)
      | [l] => let q := follow db (l.neg::fs) hs; (q.1,bill+q.2)
      | _ => (false,bill)

-- The database contains only original and already proved clauses.
def checkSteps (db : List Clause) : List Step → Counted Result
  | [] => (.bad db.length,1)
  | s::ss =>
    let q := follow db s.clause s.hints
    if q.1 then
      if s.clause.isEmpty then (.yes,1+q.2)
      else let r := checkSteps (db++[s.clause]) ss; (r.1,1+q.2+r.2)
    else (.bad db.length,1+q.2)

def check (x : Input) : Counted Result :=
  let y := normalize x
  let k := prepCharge x + y.initial.length + 1
  if y.initial.all (fun c => !c.isEmpty) then
    let r := checkSteps y.initial y.steps; (r.1,k+r.2)
  else (.initialBad,k)
end Refute705
