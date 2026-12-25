import LoomE4.Rules
import Shelf4.Pell.Cap.Tariffs
namespace LoomE4.PellQuote
set_option linter.unusedVariables false
set_option linter.unusedSimpArgs false
open PellGrant
private theorem bits_agree (x:Nat): LoomE4.bits x=PellGrant.bits x:=by
  by_cases h:x=0 <;> simp [LoomE4.bits,PellGrant.bits,h]
theorem mul_cap {x y:Nat}{H:Size}(hx:LoomE4.bits x≤H)(hy:LoomE4.bits y≤H)(hs:min (LoomE4.bits x) (LoomE4.bits y)≤H.small): (mulQuote x y).price ≤ ⟨W H 1,C H 1⟩ := by
  rw [Pair.le_def]
  constructor
  · have h:=mul_work_le (H:=H) (a:=LoomE4.bits x) (b:=LoomE4.bits y) hx hy hs
    simp only [Quote.price,mulQuote,pw,bits_agree]
    rw [bits_agree] at hx hy
    rw [bits_agree,bits_agree] at h
    omega
  · simp only [Quote.price,mulQuote,bits_agree]
    rw [bits_agree] at hx hy
    rw [bits_agree,bits_agree] at hs
    exact mul_cons_le hx hy hs
theorem add_cap {x y:Nat}{H:Size}(hx:LoomE4.bits x≤H)(hy:LoomE4.bits y≤H): (addQuote x y).price ≤ ⟨W H 2,C H 2⟩ := by
  rw [Pair.le_def]
  constructor
  · have h:=add_work_le (H:=H) (a:=LoomE4.bits x) (b:=LoomE4.bits y) hx hy
    simp only [Quote.price,addQuote,pw,bits_agree] at *
    omega
  · simp only [Quote.price,addQuote,bits_agree] at *
    exact add_cons_le hx hy
theorem sub_cap {x y:Nat}{H:Size}(hx:LoomE4.bits x≤H)(hy:LoomE4.bits y≤H): (subQuote x y).price ≤ ⟨W H 2,C H 2⟩ := by
  rw [Pair.le_def]
  constructor
  · have h:=sub_work_le (H:=H) (a:=LoomE4.bits x) (b:=LoomE4.bits y) hx hy
    simp only [Quote.price,subQuote,pw,bits_agree] at *
    omega
  · simp only [Quote.price,subQuote,bits_agree] at *
    exact sub_cons_le (y:=y) hx
theorem cmp_cap {x y:Nat}{H:Size}(hx:LoomE4.bits x≤H)(hy:LoomE4.bits y≤H): (compareQuote x y).price ≤ ⟨W H 3,C H 3⟩ := by
  rw [Pair.le_def]
  have h:=cmp_work_le (H:=H) (a:=LoomE4.bits x) (b:=LoomE4.bits y) hx hy
  by_cases he:LoomE4.bits x=LoomE4.bits y
  · have h' := h
    rw [he] at h'
    simp only [compareQuote,he,ite_true,Quote.price,Quote.known,pw]
    constructor
    · simp only [bits_agree] at h' ⊢; omega
    · change 2≤2; omega
  · simp only [compareQuote,he,ite_false,Quote.price,Quote.known,pw]
    constructor
    · simp only [bits_agree] at *
      omega
    · change 2≤2; omega
theorem get_cap {vs:List Value} {i:Nat}{H:Size} (hi:i<vs.length)(hw:LoomE4.bits i≤H): (getEvent (.tuple vs) (.nat i)).1.price ≤ ⟨W H 4,C H 4⟩ := by
  rw [Pair.le_def]
  simp only [getEvent,List.getElem?_eq_getElem hi,Quote.price,Quote.known]
  change 2+LoomE4.bits i≤H+2 ∧ 0≤0
  omega
theorem len_cap {vs:List Value}{H:Size}(hw:LoomE4.bits vs.length≤H): (lengthEvent (.tuple vs)).1.price ≤ ⟨W H 5,C H 5⟩ := by
  rw [Pair.le_def]
  change 1+LoomE4.bits vs.length≤H+1 ∧ LoomE4.bits vs.length≤H
  omega
theorem case_cap {v:Value}{H:Size}(hv:v.h≤H): (caseQuote v).price ≤ ⟨W H 6,C H 6⟩ := by
  rw [Pair.le_def]
  change v.h+2≤H.wide+2 ∧ 2≤2
  omega
theorem kind_compare_tuple {vs:List Value}{H:Size}: (primEvent .compare (.tuple vs) (.nat 0)).1.price ≤ ⟨W H 3,C H 3⟩ := by
  rw [Pair.le_def]
  change 3≤4*H+4*PellGrant.bits (4*H+4)+4 ∧ 0≤2
  omega
end LoomE4.PellQuote
