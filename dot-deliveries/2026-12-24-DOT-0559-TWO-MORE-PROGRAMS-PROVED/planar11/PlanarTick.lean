import PlanarFaces
namespace LoomE3.ShelfPlanar
open LoomE3.Invert
set_option maxRecDepth 20000
set_option maxHeartbeats 20000000

theorem eqBodyEval (x y : Nat) :
  Eval program [.nat x,.nat y] eqBody (tv (decide (x=y))) := by
  have hprim : Eval program [.nat x,.nat y] (.prim ⟨"eq","s001"⟩ .compare (.loc ⟨"eq","s002"⟩ 0) (.loc ⟨"eq","s003"⟩ 1)) (orderOf x y) :=
    .prim (.obtainCons (.loc rfl) (.obtainCons (.loc rfl) (.obtainNil rfl .ret)))
  by_cases hlt:x<y
  · have hp : Eval program [.nat x,.nat y] (.prim ⟨"eq","s001"⟩ .compare (.loc ⟨"eq","s002"⟩ 0) (.loc ⟨"eq","s003"⟩ 1)) (.case order 0 .empty) := by
      simpa [orderOf,hlt] using hprim
    have hne:x≠y := by omega
    have h : Eval program [.nat x,.nat y] eqBody (tv false) := .caseOf hp rfl .lit
    simpa [hne] using h
  · by_cases he:x=y
    · have hp : Eval program [.nat x,.nat y] (.prim ⟨"eq","s001"⟩ .compare (.loc ⟨"eq","s002"⟩ 0) (.loc ⟨"eq","s003"⟩ 1)) (.case order 1 .empty) := by
        simpa [orderOf,hlt,he] using hprim
      have h : Eval program [.nat x,.nat y] eqBody (tv true) := .caseOf hp rfl .lit
      simpa [he] using h
    · have hp : Eval program [.nat x,.nat y] (.prim ⟨"eq","s001"⟩ .compare (.loc ⟨"eq","s002"⟩ 0) (.loc ⟨"eq","s003"⟩ 1)) (.case order 2 .empty) := by
        simpa [orderOf,hlt,he] using hprim
      have h : Eval program [.nat x,.nat y] eqBody (tv false) := .caseOf hp rfl .lit
      simpa [he] using h

theorem eqCallVal {env : List Value} {s : Site} {l r : Expr} {x y : Nat}
    (hl:Eval program env l (.nat x)) (hr:Eval program env r (.nat y)) :
    Eval program env (.call s 9 [l,r]) (tv (decide (x=y))) :=
  .call (obtainVal (Args.cons hl (Args.cons hr Args.nil)) (by rfl) (.plain (by rfl) (by rfl) (eqBodyEval x y)))

theorem tickEval {env : List Value} {s se s0 s1 s2 s3 : Site} {l r : Expr} {x y c j : Nat}
    (hl:Eval program env l (.nat x)) (hr:Eval program env r (.nat y))
    (hc:(Value.empty::env)[j]?=some (.nat c)) :
    Eval program env (.caseOf s (.call se 9 [l,r]) truth
      [(0,.loc s0 j),(1,.prim s1 .add (.loc s2 j) (.lit s3 (.nat 1)))] none)
      (.nat (if x=y then c+1 else c)) := by
  have h := eqCallVal (s:=se) hl hr
  by_cases he:x=y
  · have h' : Eval program env (.call se 9 [l,r]) (tv true) := by simpa [he] using h
    have hh : Eval program env (.caseOf s (.call se 9 [l,r]) truth
      [(0,.loc s0 j),(1,.prim s1 .add (.loc s2 j) (.lit s3 (.nat 1)))] none) (.nat (c+1)) :=
      .caseOf h' rfl (plusVal hc)
    simpa [he] using hh
  · have h' : Eval program env (.call se 9 [l,r]) (tv false) := by simpa [he] using h
    have hh : Eval program env (.caseOf s (.call se 9 [l,r]) truth
      [(0,.loc s0 j),(1,.prim s1 .add (.loc s2 j) (.lit s3 (.nat 1)))] none) (.nat c) :=
      .caseOf h' rfl (.loc hc)
    simpa [he] using hh

def asNat : Value → Nat | .nat n => n | _ => 0
def field (v : Value) (i : Nat) : Value :=
  match v with
  | .tuple xs => (xs[i]?).getD .none
  | _ => .none
def rootOf (A : List Value) (i : Nat) := asNat (field (field (.tuple A) i) 0)
def edgeRoot (A G : List Value) (i : Nat) := rootOf A (asNat (field (field (.tuple G) i) 0))
def faceRoot (A H D : List Value) (i : Nat) := rootOf A (asNat (field (field (.tuple D) (asNat (field (field (.tuple H) i) 0))) 0))

def countFrom (f : Nat → Nat) (rt i : Nat) : Nat → Nat
  | 0 => 0
  | k+1 => (if f i=rt then 1 else 0)+countFrom f rt (i+1) k

#print axioms eqBodyEval
#print axioms tickEval
end LoomE3.ShelfPlanar
