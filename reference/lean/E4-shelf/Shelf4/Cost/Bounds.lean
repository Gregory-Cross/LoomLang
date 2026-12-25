import Init
/-
Upper bounds for the prices of the long multiplication and division, in the numbers of digits.
-/
set_option linter.unusedSimpArgs false
namespace LoomE4.Cost.Quote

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

end LoomE4.Cost.Quote
