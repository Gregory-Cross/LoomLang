import Init
/- Core arithmetic/proof obligations for 0577 E4 08 static bound.
   No admitted axiom. The bridge from actual Loom Runs to these counting
   premises is described in PROOF.md, not asserted by this module. -/
namespace CheckerCost
structure Cost where
  w : Nat
  c : Nat
  deriving DecidableEq, Repr
def le (x y : Cost) : Prop := x.w ≤ y.w ∧ x.c ≤ y.c
def add (x y : Cost) : Cost := ⟨x.w+y.w,x.c+y.c⟩
def scale (n : Nat) (x : Cost) : Cost := ⟨n*x.w,n*x.c⟩
def total : List Cost → Cost
  | [] => ⟨0,0⟩
  | x::xs => add x (total xs)
theorem add_mono {a b c d : Cost} (h:le a b) (k:le c d) : le (add a c) (add b d) := by
  rcases h with ⟨h1,h2⟩; rcases k with ⟨k1,k2⟩
  exact ⟨Nat.add_le_add h1 k1,Nat.add_le_add h2 k2⟩
theorem le_trans {a b c : Cost} (h:le a b) (k:le b c) : le a c :=
  ⟨Nat.le_trans h.1 k.1,Nat.le_trans h.2 k.2⟩
theorem total_append (xs ys : List Cost) : total (xs++ys)=add (total xs) (total ys) := by
  induction xs with
  | nil => change total ys=add ⟨0,0⟩ (total ys)
           cases total ys; simp [add]
  | cons x xs ih => simp [total,add,ih,Nat.add_assoc]
/-- Call: children evaluate once in order, then fee, then body. Refusal is a prefix. -/
theorem call_bound {xs : List Cost} {fee body : Cost} {X F B : Cost}
    (hx:le (total xs) X) (hf:le fee F) (hb:le body B) :
    le (total (xs++[fee,body])) (add X (add F B)) := by
  rw [total_append]
  apply add_mono hx
  simpa [total,add] using add_mono hf hb
/-- A bounded turn price covers all prefixes, including zero turns. -/
theorem turn_bound (xs : List Cost) (n : Nat) (u : Cost)
    (hlen:xs.length≤n) (h:∀ x∈xs, le x u) : le (total xs) (scale n u) := by
  induction xs generalizing n with
  | nil => exact ⟨Nat.zero_le _,Nat.zero_le _⟩
  | cons x xs ih =>
    cases n with
    | zero => simp at hlen
    | succ n =>
      have ht : ∀ y∈xs, le y u := fun y hy => h y (List.mem_cons_of_mem x hy)
      have hh := ih n (by simpa using hlen) ht
      have hx := h x (by simp)
      have zz := add_mono hx hh
      simpa [total,add,scale,Nat.succ_mul,Nat.add_comm] using zz
theorem loop_bound (xs : List Cost) (n : Nat) (u z e E Z : Cost)
    (hn:xs.length≤n) (h:∀x∈xs,le x u) (he:le e E) (hz:le z Z) :
    le (add e (add (total xs) z)) (add E (add (scale n u) Z)) :=
  add_mono he (add_mono (turn_bound xs n u hn h) hz)

theorem mul_growth (a b k:Nat) (ha:1≤a) (hb:2≤b) : 2^k ≤ a*b^k := by
  induction k with
  | zero => simpa using ha
  | succ k ih =>
    simp only [Nat.pow_succ]
    rw [← Nat.mul_assoc]
    exact Nat.mul_le_mul ih hb

/-- Cap and q≥2 jointly imply at most D multiplying attempts.
    The final overshooting attempt may be the Dth. -/
theorem cap_turns (a q k D lim:Nat) (ha:1≤a) (hq:2≤q)
    (hcap: a*q^k ≤ lim) (hwidth:lim<2^D) : k<D := by
  have hpow : 2^k < 2^D := Nat.lt_of_le_of_lt (mul_growth a q k ha hq) (Nat.lt_of_le_of_lt hcap hwidth)
  by_cases h:k<D
  · exact h
  · have hn : D≤k := by omega
    have hle := Nat.pow_le_pow_right (by decide : 0<2) hn
    omega

theorem halving (e D:Nat) (h:e<2^(D+1)) : e/2<2^D := by
  apply (Nat.div_lt_iff_lt_mul (by decide : 0<2)).2
  simpa [Nat.pow_succ,Nat.mul_comm] using h

/-- For funded division: a≤2D, b≤D, b≤a. Max N at a=2D,b=D.
    Uses the schedule N = K(B+1) + B + b + R, hence K(B+2)+3B+1. -/
theorem div_schedule (D a b:Nat) (ha:a≤2*D) (hb:b≤D) (hab:b≤a) :
    (a-b+1)*(b+3)+3*(b+1)+1 ≤ D*D+7*D+7 := by
  have hk : a-b+1≤2*D-b+1 := by omega
  have hprod := Nat.mul_le_mul_right (b+3) hk
  obtain ⟨t,ht⟩ : ∃ t,D=b+t := ⟨D-b,by omega⟩
  have he : 2*D-b+1=b+2*t+1 := by omega
  calc
    _ ≤ (2*D-b+1)*(b+3)+3*(b+1)+1 := by omega
    _ = (b+2*t+1)*(b+3)+3*(b+1)+1 := by rw [he]
    _ ≤ D*D+7*D+7 := by
      rw [ht]
      simp only [Nat.add_mul,Nat.mul_add,Nat.one_mul,Nat.mul_one,Nat.mul_assoc]
      rw [Nat.mul_comm t b]
      omega

theorem mul_bound_arith (D a b p P:Nat) (ha:a≤D) (hb:b≤D) (hp:p≤P) :
    a+b + (a+b) + ((a+b)+8*p) + (a*b+2*(a+b)) ≤ D*D+10*D+8*P := by
  have hm := Nat.mul_le_mul ha hb
  omega

theorem div_bound_arith (D a b p P:Nat) (ha:a≤2*D) (hb:b≤D) (hab:b≤a) (hp:p≤P) :
    3*a+b+6+8*p+((a-b+1)*(b+3)+3*(b+1)+1) ≤ D*D+14*D+13+8*P := by
  have h := div_schedule D a b ha hb hab
  omega

/-- Number-of-uses envelope: local overhead plus all potential recursive child costs.
    The actual trace may have any subset of recorded child costs, but a used child
    must have a distinct structural occurrence, represented by one list position. -/
theorem node_bound (localCost localLimit : Cost) (children : List Cost) (n : Nat) (childLimit : Cost)
    (hl:le localCost localLimit) (hn:children.length≤n)
    (hh:∀c∈children, le c childLimit) :
    le (add localCost (total children)) (add localLimit (scale n childLimit)) :=
  add_mono hl (turn_bound children n childLimit hn hh)

#print axioms call_bound
#print axioms loop_bound
#print axioms cap_turns
#print axioms halving
#print axioms div_schedule
#print axioms div_bound_arith
#print axioms node_bound
end CheckerCost
