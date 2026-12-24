import Init
namespace Periodic604

def Block (p span v:Nat) (f:Nat→Bool):Prop :=
  ∀ j, v.testBit j=(decide (j<span) && f (j%p))

theorem period_sub {p span j:Nat} (hp:p∣span) (hj:span≤j) : (j-span)%p=j%p := by
  have he:span+(j-span)=j:=by omega
  have hz:span%p=0:=Nat.mod_eq_zero_of_dvd hp
  have ht:=Nat.add_mod span (j-span) p
  rw [he,hz,Nat.zero_add,Nat.mod_mod] at ht
  exact ht.symm

theorem block_expand {p span v:Nat} {f:Nat→Bool} (hp:p∣span) (h:Block p span v f):
    Block p (span+span) (v|||(v<<<span)) f := by
  intro j
  rw [Nat.testBit_or,Nat.testBit_shiftLeft,h j,h (j-span)]
  by_cases hj:j<span
  · simp [hj,show ¬span≤j by omega,show j<span+span by omega]
  · have hge:span≤j:=by omega
    by_cases hh:j<span+span
    · have hsub:j-span<span:=by omega
      simp [hj,hge,hh,hsub,period_sub hp hge]
    · have hsub:¬j-span<span:=by omega
      simp [hj,hge,hh,hsub]

def repeatMask (v span N:Nat):Nat :=
  if 0<span ∧ span<N then repeatMask (v|||(v<<<span)) (span+span) N else v
termination_by N-span
decreasing_by omega

theorem repeated (p span N v:Nat) (f:Nat→Bool) (hs:0<span) (hp:p∣span)
    (h:Block p span v f): ∃ final, N≤final ∧ p∣final ∧ Block p final (repeatMask v span N) f := by
  rw [repeatMask]
  by_cases hh:span<N
  · rw [if_pos ⟨hs,hh⟩]
    exact repeated p (span+span) N _ f (by omega) (Nat.dvd_add hp hp) (block_expand hp h)
  · exact ⟨span,by omega,hp,by simpa [hh] using h⟩
termination_by N-span
decreasing_by omega

theorem repeated_bits (p span N v:Nat) (f:Nat→Bool) (hs:0<span) (hp:p∣span)
    (h:Block p span v f) (j:Nat) (hj:j<N) :
    (repeatMask v span N).testBit j=f (j%p) := by
  obtain ⟨final,hN,_,hb⟩:=repeated p span N v f hs hp h
  rw [hb j]; simp [show j<final by omega]

theorem seed_multiple (p:Nat) (hp:0<p):Block p p 1 (fun r=>decide (r=0)) := by
  intro j
  change (2^0).testBit j=_
  rw [Nat.testBit_two_pow]
  by_cases hj:j<p
  · simp [hj,Nat.mod_eq_of_lt hj,eq_comm]
  · have hz:0≠j:=by omega
    simp [hj,hz]

theorem multiple_bits (p N j:Nat) (hp:0<p) (hj:j<N):
    (repeatMask 1 p N).testBit j=decide (j%p=0) :=
  repeated_bits p p N 1 _ hp (Nat.dvd_refl _) (seed_multiple p hp) j hj

theorem seed_low (h:Nat) (hh:0<h):Block (h+h) (h+h) (2^h-1) (fun r=>decide (r<h)) := by
  intro j
  rw [Nat.testBit_two_pow_sub_one]
  by_cases hj:j<h+h
  · simp [hj,Nat.mod_eq_of_lt hj]
  · simp [hj,show ¬j<h by omega]

theorem low_bits (h N j:Nat) (hh:0<h) (hj:j<N):
    (repeatMask (2^h-1) (h+h) N).testBit j=decide (j%(h+h)<h) :=
  repeated_bits (h+h) (h+h) N (2^h-1) _ (by omega) (Nat.dvd_refl _) (seed_low h hh) j hj

/-- Mask after shifting past p and clipping to exactly N positions. -/
def strike (p N:Nat):Nat := ((repeatMask 1 p N)<<<(p+p)) &&& (2^N-1)

theorem strike_bit (p N j:Nat) (hp:0<p):
    (strike p N).testBit j=(decide (j<N) && decide (p+p≤j) && decide (j%p=0)) := by
  rw [strike,Nat.testBit_and,Nat.testBit_shiftLeft,Nat.testBit_two_pow_sub_one]
  by_cases hj:j<N
  · by_cases hh:p+p≤j
    · rw [multiple_bits p _ _ hp (by omega)]
      rw [period_sub (Nat.dvd_add (Nat.dvd_refl _) (Nat.dvd_refl _)) hh]
      simp [hj,hh]
    · simp [hj,hh]
  · simp [hj]
#print axioms repeated_bits
#print axioms multiple_bits
#print axioms low_bits
#print axioms strike_bit
end Periodic604
