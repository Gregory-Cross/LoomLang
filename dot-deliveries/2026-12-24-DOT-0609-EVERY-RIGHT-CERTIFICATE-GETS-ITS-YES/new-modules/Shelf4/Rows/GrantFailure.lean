import Shelf4.Rows.MainUnsatCost
import Shelf4.Rows.GrantCounterexample
namespace LoomE4.ShelfRows.Price
open RowsMath
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option exponentiation.threshold 2048
def shiftChain (y:Nat):Nat→Nat
 | 0=>0
 | k+1=>(shrQuote y 1).price.C+shiftChain (y>>>1) k
theorem shiftChain_le (rs:List Nat) (n y i a:Nat) (hi:i≤rs.length):
    shiftChain y (rs.length-i)≤(unsatPrice rs n y i a).C := by
  rw [unsatPrice]
  by_cases h:i<rs.length
  · rw [dite_eq_left h,show rs.length-i=rs.length-(i+1)+1 by omega,shiftChain]
    have ih:=shiftChain_le rs n (y>>>1) (i+1) (if y.testBit 0 then a^^^rs[i] else a) (by omega)
    simp only [Pair.add_C,ur,cp,primEvent] at *
    omega
  · rw [dite_eq_right h,show rs.length-i=0 by omega,shiftChain]
    exact Nat.zero_le _
termination_by rs.length-i
decreasing_by omega
theorem right_shift_ones (k:Nat): (2^(k+1)-1 : Nat)>>>1=2^k-1 := by
  rw [Nat.shiftRight_eq_div_pow,Nat.pow_succ]
  simp only [Nat.pow_one]
  have hp:=Nat.two_pow_pos k
  omega
theorem shiftChain_ones (k:Nat):shiftChain (2^k-1) k=(List.range k |>.map fun j=>max 1 j).sum := by
  induction k with
  | zero=>rfl
  | succ k ih=>
    rw [shiftChain,right_shift_ones,ones_shift_quote,ih,List.range_succ,List.map_append,List.sum_append]
    simp [Nat.add_comm]
theorem cost_exceeds_reader :
    4*(1024+1)*(0+2)*(1+40) <
      (entryQuote.price+mainUnsatPrice 1 (2::List.replicate 1023 0) (2^1024-1)).C := by
  let rs:=2::List.replicate 1023 0
  let w:=2^1024-1
  have h:=shiftChain_le rs 1 w 0 0 (Nat.zero_le _)
  change shiftChain (2^1024-1) 1024≤_ at h
  rw [shiftChain_ones,exact_shift_subtotal] at h
  change _ < (entryQuote.price+mainUnsatPrice 1 rs w).C
  simp only [mainUnsatPrice,Pair.add_C]
  omega
theorem good_rows : Valid 1 (2::List.replicate 1023 0) := by
  intro r hr
  rcases List.mem_cons.mp hr with h|h
  · subst r; decide
  · have hh:=List.eq_of_mem_replicate h
    subst r;decide
theorem reader_grant_cuts :
    ∃ o, Runs program none (question 1 (2::List.replicate 1023 0) 1 (2^1024-1))
      ⟨10*(1024+1)*(0+2)*(1+40),4*(1024+1)*(0+2)*(1+40)⟩ o ∧ ∃ r,o.result=.cut r := by
  let rs:=2::List.replicate 1023 0
  let w:=2^1024-1
  have h:=mainUnsatReturns 1 rs w good_rows (by change (2^1024-1:Nat)<2^1024;exact genuine_selector)
  let grant:Pair:=⟨10*(1024+1)*(0+2)*(1+40),4*(1024+1)*(0+2)*(1+40)⟩
  obtain ⟨o,ho,_,_,hc⟩:=h grant
  have hsmall:¬(entryQuote.price+mainUnsatPrice 1 rs w)≤grant:=fun hle=>Nat.not_le_of_lt cost_exceeds_reader hle.2
  obtain ⟨r,hr,_⟩:=hc hsmall
  exact ⟨o,ho,r,hr⟩
#print axioms shiftChain_le
#print axioms shiftChain_ones
#print axioms cost_exceeds_reader
#print axioms reader_grant_cuts
end LoomE4.ShelfRows.Price
