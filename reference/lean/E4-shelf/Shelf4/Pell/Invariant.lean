import Shelf4.Pell.Input
/-
What the loop of program 10 holds after i rows.
-/
namespace LoomE4.ShelfPell
open LoomE3.Pell LoomE3.Pell501
set_option maxRecDepth 30000
def before (d a0 i:Nat) : Nat×Nat×Nat×Nat :=
 match i with | 0 => (0,1,1,0) | j+1 => let u:=state d a0 j; (u.r,u.p,u.s,u.q)
def stateArgs (d a0 x y mode:Nat) (per:List Value) (i:Nat) : List Value :=
 let u:=state d a0 i
 let (p2,p1,q2,q1):=before d a0 i
 loopArgs d a0 per i u.m u.z u.a p2 p1 q2 q1 (i%2) mode x y
theorem convergentUpdate (d a0 i:Nat) :
 let u:=state d a0 i
 let (p2,p1,q2,q1):=before d a0 i
 u.a*p1+p2=u.p ∧ u.a*q1+q2=u.q := by
  cases i <;> simp [state,next,LoomE3.Pell.start,before]
theorem before_zero (d a0 x y mode:Nat) (per:List Value) :
    stateArgs d a0 x y mode per 0 = loopArgs d a0 per 0 0 1 a0 0 1 1 0 0 mode x y := rfl
theorem parityNext (i:Nat) : 1-i%2=(i+1)%2 := by omega
theorem stateArgs_step (d a0 x y mode:Nat) (per:List Value) (i m z a:Nat)
 (hf:floorBound d a0) (hr:rowOK d a0 (state d a0 i) (m,z,a)) :
    let u:=state d a0 i
    let (p2,p1,q2,q1):=before d a0 i
    loopArgs d a0 per (i+1) m z a p1 (u.a*p1+p2) q1 (u.a*q1+q2) (1-i%2) mode x y =
      stateArgs d a0 x y mode per (i+1) := by
  have hrow:=rowMatches d a0 i (m,z,a) hf hr
  have hprev : (before d a0 i).2.1=(state d a0 i).r ∧ (before d a0 i).2.2.2=(state d a0 i).s := by
    cases i <;> simp [before,state,next,LoomE3.Pell.start]
  have hconv:=convergentUpdate d a0 i
  rcases hb:before d a0 i with ⟨p2,p1,q2,q1⟩
  rw [hb] at hconv hprev
  simp only at hconv hprev
  simp only [stateArgs,before,parityNext]
  unfold data at hrow
  obtain ⟨hm,hz,ha⟩ := (show (state d a0 (i+1)).m=m ∧ (state d a0 (i+1)).z=z ∧ (state d a0 (i+1)).a=a from by simpa using hrow)
  rw [hm,hz,ha,hconv.1,hconv.2,hprev.1,hprev.2]
end LoomE4.ShelfPell
