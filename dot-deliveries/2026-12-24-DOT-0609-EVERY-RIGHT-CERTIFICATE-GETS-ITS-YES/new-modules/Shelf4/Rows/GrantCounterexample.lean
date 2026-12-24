import Shelf4.Rows.Converse
namespace LoomE4.ShelfRows
open RowsMath
set_option maxRecDepth 100000
set_option exponentiation.threshold 2048
theorem ones_shift_quote (k:Nat) : (shrQuote (2^(k+1)-1) 1).price.C=max 1 k := by
  simp [shrQuote,Quote.price,bits_ones]
theorem forty_thousand_is_not_a_universal_grant :
    4*(1024+1)*(0+2)*(1+40) < (List.range 1024 |>.map fun j=>max 1 j).sum := by decide +kernel
theorem exact_shift_subtotal :
    (List.range 1024 |>.map fun j=>max 1 j).sum = 523777 := by decide +kernel
theorem genuine_selector : (2^1024-1 : Nat)<2^1024 := by decide +kernel
theorem combine_zeros (rs:List Nat) (h:∀ r∈rs,r=0) (w:Nat):combine rs w=0 := by
  induction rs generalizing w with
  | nil=>rfl
  | cons r rs ih=>
    have hr:=h r (by simp)
    have ht:∀ r∈rs,r=0:=fun r hm=>h r (by simp [hm])
    rw [combine,hr,ih ht]
    split <;> rfl
theorem correct_witness_1024 :
    combine (2::List.replicate 1023 0) (2^1024-1)=2^1 := by
  rw [combine,combine_zeros _ (by intro r hr; exact List.eq_of_mem_replicate hr)]
  have h:(2^1024-1:Nat).testBit 0=true:=by decide +kernel
  simp [h]
#print axioms ones_shift_quote
#print axioms exact_shift_subtotal
#print axioms correct_witness_1024
end LoomE4.ShelfRows
