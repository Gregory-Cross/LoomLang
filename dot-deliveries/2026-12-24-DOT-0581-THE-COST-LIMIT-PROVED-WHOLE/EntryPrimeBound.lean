import CertificateBound
namespace LoomE4.Cost581
open Numeric Generated LoomE4.ShelfPrime
set_option maxRecDepth 100000
set_option maxHeartbeats 15000000
def checkPrimeCalls (d:Nat) (c:Value) (f:Nat) : Pair :=
  if f=5 then certBudget d c else ⟨0,0⟩

/-- Conditional root join: a bounded actual prime call suffices for the
    frozen WHOLE allowance on a submitted prime-claim pair. -/
theorem check_prime_entry (n:Nat) (c:Value)
    (hprime:∃v,Safe (some v) ∧ Bounded Generated.program [.nat n,c] Generated.body_prime v
      (certBudget (D (.tuple [.nat n,.case claimChoice 0 c])) c)) :
    ∀ k:Pair, bound (.tuple [.nat n,.case claimChoice 0 c])≤k →
      ∃ v p o, Runs Generated.program none (.tuple [.nat n,.case claimChoice 0 c]) k o ∧
      o.result=.returned v ∧ total o.trace=p ∧ p≤bound (.tuple [.nat n,.case claimChoice 0 c]) ∧
      k=p+o.bal ∧ (∀ o',Runs Generated.program none (.tuple [.nat n,.case claimChoice 0 c]) k o'→o'=o) := by
  let x:=Value.tuple [.nat n,.case claimChoice 0 c]
  let d:=D x
  let calls:=checkPrimeCalls d c
  let L:=localLimits d calls ⟨"check","s27"⟩ 0
  have hD:3≤d := D_min x
  have hx:width x≤d := width_le_D x
  have hn:width (.nat n)≤d:=Nat.le_trans (width_mem (xs:=[.nat n,.case claimChoice 0 c]) (by simp)) hx
  obtain ⟨pv,hpv,hpb⟩:=hprime
  have hpCall : boundedOracle Generated.program L 5 [.nat n,c]=some pv :=
    oracle_yes (by rfl) (by rfl) hpb
  have hCE : Defined581 (ce L (boundedOracle Generated.program L) [x] Generated.body_check) := by
    rw [Generated.body_check,ce_test] <;> try (solve | decide | simp [L,localLimits,limits,maskAt])
    simp only [ce_len,ce_loc,ce_lit,List.getElem?_cons_zero,Option.bind_some]
    rw [checked_len hD (by decide) hx]
    simp only [Option.bind_some]
    rw [keep_cmp hD (by decide) (length_width_result d x hD hx) (width_const d 2 hD (by decide))]
    simp only [x,lengthEvent,test_nat,tag_eq,List.length_cons,List.length_nil,Nat.reduceAdd,ite_true]
    rw [ce_let]
    simp only [ce_get,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
    rw [checked_get hD (by decide) (width_const d 0 hD (by decide))]
    simp only [get_first,Option.bind_some]
    rw [ce_let]
    simp only [ce_get,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
    rw [checked_get hD (by decide) (width_const d 1 hD (by decide))]
    simp only [get_second,Option.bind_some]
    rw [ce_test] <;> try (solve | decide | simp [L,localLimits,limits,maskAt])
    simp only [ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
    rw [keep_cmp hD (by decide) hn (width_const d 0 hD (by decide))]
    simp only [test_nat,tag_ge,Nat.zero_le,ite_true]
    rw [ce_on]
    simp only [ce_loc,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,onCase,claimChoice,ite_true,ceArms,
      show L.mask ⟨"check","s27"⟩ 0=true by rfl]
    rw [ce_on,ce_call]
    simp only [ceList,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
    rw [hpCall]
    rcases hpv with h|h|h
    all_goals
      simp only [Option.some.injEq] at h
      subst pv
      exact defined_some _
  obtain ⟨v,hv⟩:=hCE
  have hb:=ce_sound Generated.program L (boundedOracle Generated.program L) (oracle_sound _ _) _ _ _ hv
  obtain ⟨p,hp,hpB⟩:=hb
  have hPrice : entryQuote.price+p≤bound x := by
    rw [show x=.tuple [.nat n,.case claimChoice 0 c] from rfl,bound_prime]
    change entryQuote.price+p≤(components d).check0+times (certSize c).leaves (components d).leaf+
        times (certSize c).internals (components d).internal+times (certSize c).rows (components d).row
    have hl:=check0_static d calls
    have ht:=pair_trans (pair_add_le (pair_refl _) hpB) hl
    constructor <;> have hw:=ht.1 <;> have hc:=ht.2 <;>
      simp [calls,checkPrimeCalls,certBudget,units,Pair.add_W,Pair.add_C] at hw hc ⊢ <;> omega
  intro k hk
  obtain ⟨o,ho,hu,hr,ht,hbal⟩:=entry_bound (P:=Generated.program) (x:=x) (by rfl) (by rfl) hp hPrice hk
  exact ⟨v,entryQuote.price+p,o,ho,hr,ht,hPrice,hbal,hu⟩

/-- Complete sufficient-fuel statement for the leaf certificate subtree
    (including a wrong-kind/malformed would-be leaf). -/
theorem check_leaf_entry (n:Nat) (c:Value) (hok:c.ok Generated.program=true)
    (hleaf:certSize c=coneLeaf) :
    ∀ k:Pair, bound (.tuple [.nat n,.case claimChoice 0 c])≤k →
      ∃ v p o, Runs Generated.program none (.tuple [.nat n,.case claimChoice 0 c]) k o ∧
      o.result=.returned v ∧ total o.trace=p ∧ p≤bound (.tuple [.nat n,.case claimChoice 0 c]) ∧
      k=p+o.bal ∧ (∀ o',Runs Generated.program none (.tuple [.nat n,.case claimChoice 0 c]) k o'→o'=o) := by
  apply check_prime_entry
  let x:=Value.tuple [.nat n,.case claimChoice 0 c]
  have hn : width (.nat n)≤D x := field_le_D (by simp [x])
  have hc0 : width (.case claimChoice 0 c)≤D x := field_le_D (by simp [x])
  have hc : width c≤D x := by rw [width] at hc0;exact hc0
  rw [width] at hn
  exact prime_leaf_bound (D x) n c (D_min x) hn hc hok hleaf
#print axioms check_prime_entry
#print axioms check_leaf_entry
end LoomE4.Cost581
