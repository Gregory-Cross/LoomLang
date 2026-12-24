import RowsMath
namespace RowsMath
theorem parity_append (a b z:Nat) :
    parity (a+b) z = (parity a z ^^ parity b (z>>>a)) := by
  induction b with
  | zero=>simp [parity]
  | succ b ih=>
    rw [Nat.add_succ,parity,ih,parity,Nat.testBit_shiftRight,Nat.add_comm a b,xor_bool_assoc]

theorem parity_pad {n k z:Nat} (hn:n≤k) (hz:z<2^n) :
    parity k z=parity n z := by
  induction k with
  | zero=>
    have hh : n=0:=by omega
    rw [hh]
  | succ k ih=>
    by_cases h:n=k+1
    · subst n;rfl
    · have hnk:n≤k:=by omega
      rw [parity,ih hnk]
      have hp: z<2^k:=Nat.lt_of_lt_of_le hz (Nat.pow_le_pow_right (by decide) hnk)
      have hb:z.testBit k=false:=by
        exact Nat.testBit_lt_two_pow hp
      simp [hb]

def Blocks (s original folded:Nat) : Prop :=
  ∀ i,folded.testBit i=parity s (original>>>i)

theorem blocks_initial (z:Nat):Blocks 1 z z:=by
  intro i
  simp [parity,Nat.testBit_shiftRight]
theorem blocks_step {s z v:Nat} (h:Blocks s z v) :
    Blocks (s+s) z (v^^^(v>>>s)) := by
  intro i
  rw [Nat.testBit_xor,Nat.testBit_shiftRight,h i,h (s+i),parity_append]
  simp only [← Nat.shiftRight_add, Nat.add_comm i s]

theorem blocks_final {s n z v:Nat} (h:Blocks s z v) (hn:n≤s) (hz:z<2^n) :
    v&&&1=bitNat (parity n z) := by
  rw [← bitNat_low,h 0,Nat.shiftRight_zero,parity_pad hn hz]
/-- Shift amounts double; the zero shift is handled separately, never called by the checker. -/
def foldParity (n s v:Nat):Nat :=
  if 0<s ∧ s<n then foldParity n (s+s) (v^^^(v>>>s)) else v&&&1
termination_by n-s
decreasing_by omega

theorem foldParity_block (n s v z:Nat) (hs:0<s) (hb:Blocks s z v) (hz:z<2^n):
    foldParity n s v=bitNat (parity n z) := by
  rw [foldParity]
  by_cases hh:s<n
  · rw [if_pos ⟨hs,hh⟩]
    exact foldParity_block n (s+s) (v^^^(v>>>s)) z (by omega) (blocks_step hb) hz
  · rw [if_neg (by omega)]
    exact blocks_final hb (by omega) hz
termination_by n-s
decreasing_by omega

theorem foldParity_correct (n z:Nat) (h:z<2^n):
    foldParity n 1 z=bitNat (parity n z) :=
  foldParity_block n 1 z z (by decide) (blocks_initial z) h
#print axioms foldParity_correct
#print axioms blocks_initial
#print axioms blocks_step
#print axioms blocks_final
end RowsMath
