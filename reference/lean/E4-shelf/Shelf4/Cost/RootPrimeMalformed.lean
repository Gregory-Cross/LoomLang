import Shelf4.Cost.RootNonprime
/-
The entry on a question about something that is no number.
-/
set_option linter.unusedSimpArgs false
namespace LoomE4.Cost
open Numeric Generated LoomE4.ShelfPrime
set_option maxRecDepth 100000
set_option maxHeartbeats 15000000
theorem prime_non_nat (n c:Value) (h:∀ a,n≠.nat a) :
    ∀ k:Pair, bound (.tuple [n,.case claimChoice 0 c])≤k →
      ∃ v p o, Runs Generated.program none (.tuple [n,.case claimChoice 0 c]) k o ∧
      o.result=.returned v ∧ total o.trace=p ∧ p≤bound (.tuple [n,.case claimChoice 0 c]) ∧
      k=p+o.bal ∧ (∀ o',Runs Generated.program none (.tuple [n,.case claimChoice 0 c]) k o'→o'=o) := by
  let x:=Value.tuple [n,.case claimChoice 0 c]
  let d:=D x
  let L:=localLimits d noCalls ⟨"check","s27"⟩ 0
  have hd:3≤d:=D_min x
  have hw:width x≤d:=width_le_D x
  have hn:width n≤d:=field_le_D (by simp [x])
  have hCE:ce L (boundedOracle Generated.program L) [x] Generated.body_check=some .none := by
    rw [Generated.body_check,ce_test] <;> try (solve | decide | simp [L,localLimits,limits,maskAt])
    simp only [ce_len,ce_loc,ce_lit,List.getElem?_cons_zero,Option.bind_some]
    rw [checked_len hd (by decide) hw]
    simp only [Option.bind_some]
    rw [keep_cmp hd (by decide) (length_width_result d x hd hw) (width_const d 2 hd (by decide))]
    simp only [x,lengthEvent,test_nat,tag_eq,List.length_cons,List.length_nil,Nat.reduceAdd,ite_true]
    rw [ce_let]
    simp only [ce_get,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
    rw [checked_get hd (by decide) (width_const d 0 hd (by decide))]
    simp only [get_first,Option.bind_some]
    rw [ce_let]
    simp only [ce_get,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
    rw [checked_get hd (by decide) (width_const d 1 hd (by decide))]
    simp only [get_second,Option.bind_some]
    rw [ce_test] <;> try (solve | decide | simp [L,localLimits,limits,maskAt])
    simp only [ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
    rw [keep_cmp hd (by decide) hn (width_const d 0 hd (by decide))]
    cases n with
    | nat a=>exact False.elim (h a rfl)
    | tuple vs=>rfl
    | case ch j v=>rfl
  obtain ⟨p,hp,hpB⟩:=ce_sound Generated.program L _ (oracle_sound _ _) _ _ _ hCE
  have hPrice:entryQuote.price+p≤bound x := by
    rw [show x=.tuple [n,.case claimChoice 0 c] from rfl,bound_prime]
    have hh:=pair_trans (pair_add_le (pair_refl _) hpB) (check0_static d noCalls)
    constructor <;> have hW:=hh.1 <;> have hC:=hh.2 <;> simp [d,x,noCalls,Pair.add_W,Pair.add_C] at hW hC ⊢ <;> omega
  intro k hk
  obtain ⟨o,ho,hu,hr,ht,hbal⟩:=entry_bound (P:=Generated.program) (x:=x) (by rfl) (by rfl) hp hPrice hk
  exact ⟨.none,entryQuote.price+p,o,ho,hr,ht,hPrice,hbal,hu⟩
end LoomE4.Cost
