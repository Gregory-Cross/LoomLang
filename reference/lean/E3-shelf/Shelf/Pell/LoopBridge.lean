import Shelf.Pell.Shelf10
import Shelf.Pell.Period

namespace LoomE3
open LoomE3 Pell Pell501
namespace Shelf10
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
theorem convergentUpdate (d a0 i : Nat) :
    let s := state d a0 i
    let (p2,p1,q2,q1) := before d a0 i
    s.a*p1+p2=s.p ∧ s.a*q1+q2=s.q := by
  cases i <;> simp [state,next,Pell.start,before]

end Shelf10

end LoomE3
