import Std
namespace Pell495
structure State where
  m : Nat
  z : Nat
  a : Nat
  p : Nat
  q : Nat
  r : Nat
  s : Nat
deriving Repr
def start (a0 : Nat) : State := ⟨0,1,a0,a0,1,1,0⟩
def next (d a0 : Nat) (u : State) : State :=
  let m := u.z*u.a-u.m
  let z := (d-m*m)/u.z
  let a := (a0+m)/z
  ⟨m,z,a,a*u.p+u.r,a*u.q+u.s,u.p,u.q⟩
def state (d a0 : Nat) : Nat → State
  | 0 => start a0
  | n+1 => next d a0 (state d a0 n)
def floorBound (d a0 : Nat) : Prop :=
  a0*a0 < d ∧ d < (a0+1)*(a0+1)
def hit (d : Nat) (u : State) : Prop := u.p*u.p = d*u.q*u.q+1
def invariant (d a0 : Nat) (u : State) : Prop :=
  0 < u.z ∧ u.m ≤ a0 ∧ u.z ≤ a0+u.m ∧ 1 ≤ u.a ∧
  u.a*u.z ≤ a0+u.m ∧ a0+u.m < (u.a+1)*u.z ∧
  u.z ∣ d-u.m*u.m ∧
  0 < u.p ∧ 0 < u.q ∧ 0 < u.r ∧ u.s ≤ u.q ∧
  ((u.p:Int)*(u.s:Int)-(u.r:Int)*(u.q:Int)=1 ∨
   (u.p:Int)*(u.s:Int)-(u.r:Int)*(u.q:Int)= -1) ∧
  ((next d a0 u).m:Int)*(u.p:Int)-(d:Int)*(u.q:Int)= -((next d a0 u).z:Int)*(u.r:Int) ∧
  (u.p:Int)-((next d a0 u).m:Int)*(u.q:Int)=((next d a0 u).z:Int)*(u.s:Int)
-- SCAFFOLD ONLY: not final kernel proof.
theorem loopInvariant (d a0 n : Nat) (h : floorBound d a0) :
    invariant d a0 (state d a0 n) := by sorry
theorem qMono (d a0 i j : Nat) (h : floorBound d a0) (hij : i ≤ j) :
    (state d a0 i).q ≤ (state d a0 j).q := by sorry
theorem solutionIndex (d a0 X Y : Nat) (h : floorBound d a0)
    (hy : 0 < Y) (eq : X*X = d*Y*Y+1) :
    ∃ i, (state d a0 i).p = X ∧ (state d a0 i).q = Y := by sorry
theorem smallest (d a0 n X Y : Nat) (h : floorBound d a0)
    (hn : hit d (state d a0 n))
    (first : ∀ j, j < n → ¬ hit d (state d a0 j))
    (hy : 0 < Y) (eq : X*X = d*Y*Y+1) :
    (state d a0 n).q ≤ Y ∧ (state d a0 n).p ≤ X := by
  obtain ⟨i, hp, hq⟩ := solutionIndex d a0 X Y h hy eq
  have hi : hit d (state d a0 i) := by simp [hit, hp, hq, eq]
  have hni : n ≤ i := by
    apply Nat.le_of_not_lt; intro hn'
    exact first i hn' hi
  have hql := qMono d a0 n i h hni
  rw [hq] at hql
  refine ⟨hql, ?_⟩
  unfold hit at hn
  apply Nat.le_of_not_lt; intro hpl
  have hq2 : (state d a0 n).q*(state d a0 n).q ≤ Y*Y := Nat.mul_le_mul hql hql
  have hq3 := Nat.mul_le_mul_left d hq2
  have hp2 : X*X < (state d a0 n).p*(state d a0 n).p :=
    Nat.mul_self_lt_mul_self hpl
  have hq4 : d*(state d a0 n).q*(state d a0 n).q ≤ d*Y*Y := by
    simpa [Nat.mul_assoc] using hq3
  omega
#print axioms smallest
end Pell495
