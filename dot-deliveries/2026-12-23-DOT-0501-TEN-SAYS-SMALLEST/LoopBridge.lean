import LoomE3.Programs.Loop
import Shelf10
import Period
open LoomE3 Pell495 Pell501
namespace Shelf10
def loopRoot : Expr :=
  match loopDef.body with
  | .plain e => e
  | .ruled _ => .lit ⟨"loop","unreachable"⟩ .empty
def mainRoot : Expr :=
  match mainDef.body with
  | .plain e => e
  | .ruled _ => .lit ⟨"main","unreachable"⟩ .empty
def pv (r : Pell501.Row) : Value := .tuple [.nat r.1,.nat r.2.1,.nat r.2.2]
def periodV (rs : List Pell501.Row) : Value := .tuple (rs.map pv)
def inputV (d a0 x y : Nat) (rs : List Pell501.Row) : Value :=
  .tuple [.nat d,.nat x,.nat y,.nat 0,.nat a0,periodV rs]
def before (d a0 i : Nat) : Nat × Nat × Nat × Nat :=
  match i with
  | 0 => (0,1,1,0)
  | j+1 =>
    let s:=state d a0 j
    (s.r,s.p,s.s,s.q)
def env (d a0 x y : Nat) (rs : List Pell501.Row) (i : Nat) : List Value :=
  let s:=state d a0 i
  let (p2,p1,q2,q1):=before d a0 i
  [.nat d,.nat a0,periodV rs,.nat rs.length,.nat i,.nat s.m,.nat s.z,.nat s.a,
   .nat p2,.nat p1,.nat q2,.nat q1,.nat (i%2),.nat 0,.nat x,.nat y]
def positiveReturn (d a0 x y : Nat) (rs : List Pell501.Row) : Value :=
  if answer d a0 rs.length=(x,y) then .case ⟨"pell",3⟩ 0 .empty
  else .case truth 0 .empty

theorem convergentUpdate (d a0 i : Nat) :
    let s := state d a0 i
    let (p2,p1,q2,q1) := before d a0 i
    s.a*p1+p2=s.p ∧ s.a*q1+q2=s.q := by
  cases i <;> simp [state,next,Pell495.start,before]

/-- Explicit residual semantic premises: one main entry, every successful
interior turn, and the complete final turn with finish/pair helper. The
joined mathematical conclusion is not assumed as an actual evaluator fact. -/
theorem joinedReturns (d a0 x y : Nat) (rs : List Pell501.Row) (n : Nat)
    (hn : n+1=rs.length)
    (entryPrice finalPrice : Pair) (cost : Nat → Pair)
    (entry : Passes shelf [inputV d a0 x y rs] mainRoot (env d a0 x y rs 0) loopRoot entryPrice)
    (turn : ∀ j, j<n → Passes shelf (env d a0 x y rs j) loopRoot
          (env d a0 x y rs (j+1)) loopRoot (cost j))
    (last : Computes shelf (env d a0 x y rs n) loopRoot
        (positiveReturn d a0 x y rs) finalPrice) :
    Returns shelf (inputV d a0 x y rs) (positiveReturn d a0 x y rs)
        (entryQuote.price + (entryPrice + (upTo cost n + finalPrice))) := by
  have hloop := loop turn last
  have hmain := entry.computes hloop
  exact program_returns_whole (d:=mainDef) rfl rfl hmain

theorem joinedSmallest (d a0 x y : Nat) (rs : List Pell501.Row) (n : Nat)
    (hn : n+1=rs.length)
    (h : floorBound d a0) (hc : checkedRows d a0 (Pell495.start a0) rs)
    (entryPrice finalPrice : Pair) (cost : Nat → Pair) (actualPrice : Pair)
    (entry : Passes shelf [inputV d a0 x y rs] mainRoot (env d a0 x y rs 0) loopRoot entryPrice)
    (turn : ∀ j, j<n → Passes shelf (env d a0 x y rs j) loopRoot
          (env d a0 x y rs (j+1)) loopRoot (cost j))
    (last : Computes shelf (env d a0 x y rs n) loopRoot
        (positiveReturn d a0 x y rs) finalPrice)
    (observed : Returns shelf (inputV d a0 x y rs) (.case ⟨"pell",3⟩ 0 .empty) actualPrice) :
    0<x ∧ 0<y ∧ x*x=d*y*y+1 ∧
      ∀ X Y : Nat, 0<Y → X*X=d*Y*Y+1 → y≤Y ∧ x≤X := by
  have expected := joinedReturns d a0 x y rs n hn entryPrice finalPrice cost entry turn last
  have he := (Returns.unique expected observed).1
  unfold positiveReturn at he
  split at he
  · rename_i hanswer
    exact checkedAnswerSmallest d a0 x y rs h hc hanswer
  · simp [truth] at he

#print axioms convergentUpdate
#print axioms joinedReturns
#print axioms joinedSmallest
end Shelf10
