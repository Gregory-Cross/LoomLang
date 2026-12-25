import LoomE4.Width
namespace LoomE4.PellRowWidth676
/-- The seven arithmetic relations checked by the mathematical period row,
    plus the previous row bounds used in the local allowance. -/
theorem checked_row_products {d a0 mp dp ap m z a:Nat}
 (hm:m≤a0)(hmp:mp≤a0)(hdp:1≤dp)
 (he:m+mp=ap*dp)(hd:d=m*m+dp*z)(ha:a*z≤a0+m):
  m+mp≤2*a0 ∧ ap*dp≤2*a0 ∧ m*m≤d ∧ dp*z≤d ∧ z≤d ∧
  a*z≤2*a0 ∧ (a+1)*z≤2*a0+d := by
  have hz:z≤dp*z:=by simpa using Nat.mul_le_mul_right z hdp
  rw [Nat.add_mul]
  omega
/-- Explicit actual width bound for all checked-row products, before the
    separate convergent update. This uses checked equalities and is not a
    claim about arbitrary rejected rows. -/
theorem checked_row_widths {B d a0 mp dp ap m z a:Nat}
 (hB:1≤B)(hdB:bits d≤B)(haB:bits a0≤B)
 (hm:m≤a0)(hmp:mp≤a0)(hdp:1≤dp)
 (he:m+mp=ap*dp)(hd:d=m*m+dp*z)(ha:a*z≤a0+m):
  bits (m+mp)≤B+2 ∧ bits (ap*dp)≤B+2 ∧ bits (m*m)≤B+2 ∧
  bits (dp*z)≤B+2 ∧ bits (a*z)≤B+2 ∧ bits ((a+1)*z)≤B+2 := by
  obtain ⟨h1,h2,h3,h4,hz,h5,h6⟩:=checked_row_products hm hmp hdp he hd ha
  have hd':d<2^B:=(lt_two_pow_iff_bits_le hB).mpr hdB
  have ha':a0<2^B:=(lt_two_pow_iff_bits_le hB).mpr haB
  have hpow:2^(B+2)=4*2^B:=by rw [Nat.pow_add]; omega
  have hh (u:Nat)(hu:u≤2*a0+d):bits u≤B+2:=
    (lt_two_pow_iff_bits_le (by omega)).mp (by rw [hpow]; omega)
  exact ⟨hh _ (by omega),hh _ (by omega),hh _ (by omega),hh _ (by omega),hh _ (by omega),hh _ h6⟩
#print axioms checked_row_products
#print axioms checked_row_widths
end LoomE4.PellRowWidth676
