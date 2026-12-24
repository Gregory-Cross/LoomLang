import LoomE3.Programs.ProofTools
namespace LoomE3
namespace ProofCompact

def siteOf : Expr → Site
  | .loc s _ | .lit s _ | .letIn s _ _ | .call s _ _ | .tup s _ |
    .cas s _ _ _ | .caseOf s _ _ _ _ | .prim s _ _ _ | .len s _ | .get s _ _ => s

def children : Expr → List Expr
  | .loc .. | .lit .. => []
  | .letIn _ a b | .prim _ _ a b | .get _ a b => [a,b]
  | .call _ _ xs | .tup _ xs => xs
  | .cas _ _ _ x | .len _ x => [x]
  | .caseOf _ x _ arms fallback => x :: (arms.map Prod.snd ++ fallback.toList)

/-- Bounded occurrence search; no proof is manufactured when the occurrence is absent. -/
def seek : Nat → Expr → Site → Option Expr
  | 0, _, _ => none
  | fuel+1, e, s =>
    if siteOf e = s then some e else (children e).findSome? (fun child => seek fuel child s)

/-- This is only a term abbreviation. Each use still checks against the actual program term
by kernel reduction; missing sites resolve to a deliberately impossible-looking sentinel.
No theorem says the sentinel computes what a missing site would have computed. -/
def atSite (e : Expr) (s : Site) : Expr :=
  (seek 128 e s).getD (.lit ⟨"missing","missing"⟩ .empty)

def descend (e : Expr) : List Nat → Option Expr
  | [] => some e
  | j::js => (children e)[j]?.bind (fun x => descend x js)

/-- Checked positional route to a named site; no reconstruction of syntax. -/
def atPath (e : Expr) (path : List Nat) (s : Site) : Expr :=
  match descend e path with
  | some x => if siteOf x = s then x else .lit ⟨"missing","missing"⟩ .empty
  | none => .lit ⟨"missing","missing"⟩ .empty

/-- Price-preserving argument-list construction. Uses the same obtains_cons/one/two
assembly as the expanded proof; the kernel checks the expansion. -/
syntax "got%[" term,* "]" : term
macro_rules
 | `(got%[]) => `(obtains_nil)
 | `(got%[$a]) => `(obtains_one $a)
 | `(got%[$a,$b]) => `(obtains_two $a $b)
 | `(got%[$a,$rest:term,*]) => `(obtains_cons $a (got%[$rest,*]))

/-- Ordinary plain helper call, whose definition and body lookup reduce in the kernel. -/
macro "call%[" args:term,* "]" "using" h:term : term =>
  `(computes_call (got%[$args,*]) rfl rfl $h)

macro "loc%" : term => `(computes_loc rfl)
macro "lit%" : term => `(computes_lit)
macro "field%" : term => `(computes_get_inside loc% lit% rfl)

end ProofCompact
end LoomE3
