import Shelf4.Cost.PrimeInternal
import Shelf4.Cost.EntryPrimeBound
/-
The entry on every other input.
-/
namespace LoomE4.Cost
open Numeric Generated LoomE4.ShelfPrime
set_option maxRecDepth 100000
set_option maxHeartbeats 15000000
set_option linter.unusedSimpArgs false

def rootCalls (d:Nat) (f:Nat):Pair:=if f=0 then (components d).mul else ⟨0,0⟩
theorem root_nonprime_ce (x:Value) (hx:x.ok Generated.program=true)
    (hroute:(size x).route≠0) :
    let d:=D x
    let L:=localLimits d (rootCalls d) ⟨"check","s27"⟩ (size x).route
    Defined581 (ce L (boundedOracle Generated.program L) [x] Generated.body_check) := by
  let d:=D x
  have hd:3≤d:=D_min x
  have hw:width x≤d:=width_le_D x
  dsimp only
  rw [Generated.body_check]
  rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
  simp only [ce_len,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
  rw [checked_len hd (by decide) hw]
  simp only [Option.bind_some]
  rw [keep_cmp hd (by decide) (length_width_result d x hd hw) (width_const d 2 hd (by decide))]
  cases x with
  | nat n=>exact defined_some .none
  | case ch j v=>exact defined_some .none
  | tuple xs=>
    simp only [lengthEvent,test_nat,tag_eq]
    by_cases hl:xs.length=2
    · obtain ⟨n,c,rfl⟩:∃n c,xs=[n,c] := by
        rcases xs with _|⟨n,_|⟨c,_|⟨v,xs⟩⟩⟩ <;> simp at hl ⊢
      have hn:width n≤d:=width_field hw (by simp)
      have hc:width c≤d:=width_field hw (by simp)
      have hco:c.ok Generated.program=true:=Value.allOk_iff.1 hx _ (by simp)
      simp only [List.length_cons,List.length_nil,Nat.reduceAdd,ite_true]
      rw [ce_let]
      simp only [ce_get,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
      rw [checked_get hd (by decide) (width_const d 0 hd (by decide))]
      simp only [get_first,Option.bind_some]
      rw [ce_let]
      simp only [ce_get,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
      rw [checked_get hd (by decide) (width_const d 1 hd (by decide))]
      simp only [get_second,Option.bind_some]
      rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
      simp only [ce_len,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
      rw [keep_cmp hd (by decide) hn (width_const d 0 hd (by decide))]
      cases n with
      | tuple ns=>exact defined_some .none
      | case ch j v=>exact defined_some .none
      | nat n=>
        simp only [test_nat,tag_ge,Nat.zero_le,ite_true]
        rw [ce_on]
        simp only [ce_loc,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
        cases c with
        | nat a=>exact defined_some .none
        | tuple vs=>exact defined_some .none
        | case ch j v=>
          by_cases hch:ch=claimChoice
          · subst ch
            have hj:j<3:=by
              simp only [Value.ok,Bool.and_eq_true,Program.tagOk,decide_eq_true_eq] at hco
              exact hco.1.2
            have hj0:j≠0:=by
              intro h;subst j;exact hroute (by rfl)
            have hj12:j=1∨j=2:=by omega
            have hv:width v≤d:=by rwa [width] at hc
            rcases hj12 with rfl|rfl
            · simp only [onCase,claimChoice,ite_true,ite_false,Nat.reduceEqDiff,ceArms,show (size (.tuple [.nat n,.case ⟨"claim",3⟩ 1 v])).route=1 by rfl,show (localLimits (D (.tuple [.nat n,.case ⟨"claim",3⟩ 1 v])) (rootCalls (D (.tuple [.nat n,.case ⟨"claim",3⟩ 1 v]))) ⟨"check","s27"⟩ 1).mask ⟨"check","s27"⟩ 1=true by rfl]
              simp only [show D (.tuple [.nat n,.case ⟨"claim",3⟩ 1 v])=d from rfl]
              rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
              simp only [ce_len,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
              rw [keep_cmp hd (by decide) hn (width_const d 1 hd (by decide))]
              simp only [test_nat,tag_gt]
              by_cases hN:1<n
              · simp only [hN,ite_true]
                rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
                simp only [ce_len,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
                rw [checked_len hd (by decide) hv]
                simp only [Option.bind_some]
                rw [keep_cmp hd (by decide) (length_width_result d v hd hv) (width_const d 2 hd (by decide))]
                cases v with
                | nat a=>exact defined_some .none
                | case ch j v=>exact defined_some .none
                | tuple vs=>
                  simp only [lengthEvent,test_nat,tag_eq]
                  by_cases hlen:vs.length=2
                  · obtain ⟨a,b,rfl⟩:∃a b,vs=[a,b] := by
                      rcases vs with _|⟨a,_|⟨b,_|⟨v,vs⟩⟩⟩ <;> simp at hlen ⊢
                    have ha:width a≤d:=width_field hv (by simp)
                    have hb:width b≤d:=width_field hv (by simp)
                    simp only [List.length_cons,List.length_nil,Nat.reduceAdd,ite_true]
                    rw [ce_let]
                    simp only [ce_get,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
                    rw [checked_get hd (by decide) (width_const d 0 hd (by decide))]
                    simp only [get_first,Option.bind_some]
                    rw [ce_let]
                    simp only [ce_get,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
                    rw [checked_get hd (by decide) (width_const d 1 hd (by decide))]
                    simp only [get_second,Option.bind_some]
                    rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
                    simp only [ce_len,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
                    rw [keep_cmp hd (by decide) ha (width_const d 0 hd (by decide))]
                    cases a with
                    | tuple as=>exact defined_some .none
                    | case ch j v=>exact defined_some .none
                    | nat a=>
                      simp only [test_nat,tag_ge,Nat.zero_le,ite_true]
                      rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
                      simp only [ce_len,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
                      rw [keep_cmp hd (by decide) hb (width_const d 0 hd (by decide))]
                      cases b with
                      | tuple bs=>exact defined_some .none
                      | case ch j v=>exact defined_some .none
                      | nat b=>
                        simp only [test_nat,tag_ge,Nat.zero_le,ite_true]
                        rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
                        simp only [ce_len,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
                        rw [keep_cmp hd (by decide) ha (width_const d 1 hd (by decide))]
                        simp only [test_nat,tag_gt]
                        by_cases hA:1<a
                        · simp only [hA,ite_true]
                          rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
                          simp only [ce_len,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
                          rw [keep_cmp hd (by decide) hb (width_const d 1 hd (by decide))]
                          simp only [test_nat,tag_gt]
                          by_cases hB:1<b
                          · simp only [hB,ite_true]
                            rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
                            simp only [ce_len,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
                            rw [keep_cmp hd (by decide) ha hn]
                            simp only [test_nat,tag_lt]
                            by_cases hAN:a<n
                            · simp only [hAN,ite_true]
                              rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
                              simp only [ce_len,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
                              rw [keep_cmp hd (by decide) hb hn]
                              simp only [test_nat,tag_lt]
                              by_cases hBN:b<n
                              · simp only [hBN,ite_true]
                                rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
                                simp only [ce_call,ceList,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
                                have hwa:bits a≤d:=by rwa [width] at ha
                                have hwb:bits b≤d:=by rwa [width] at hb
                                have hmul:=mul_bound d a b hwa hwb
                                rw [mul_component] at hmul
                                have hcall : boundedOracle Generated.program (localLimits d (rootCalls d) ⟨"check","s27"⟩ 1) 0 [.nat a,.nat b]=some (.nat (a*b)) := oracle_yes (by rfl) (by rfl) hmul
                                rw [hcall]
                                simp only [Option.bind_some]
                                have hprod:bits (a*b)≤2*d:=mul_bits d a b hwa hwb
                                rw [keep_ok (site_product d (rootCalls d) ⟨"check","s27"⟩ _ 1 _ _ (by decide) hprod (by rwa [width] at hn))]
                                simp only [test_nat,tag_eq]
                                split <;> exact defined_some _
                              · simp only [hBN,ite_false];exact defined_some _
                            · simp only [hAN,ite_false];exact defined_some _
                          · simp only [hB,ite_false];exact defined_some _
                        · simp only [hA,ite_false];exact defined_some _
                  · simp only [hlen,ite_false];exact defined_some _
              · simp only [hN,ite_false];exact defined_some _
            · simp only [onCase,claimChoice,ite_true,ite_false,Nat.reduceEqDiff,ceArms,show (size (.tuple [.nat n,.case ⟨"claim",3⟩ 2 v])).route=2 by rfl,show (localLimits (D (.tuple [.nat n,.case ⟨"claim",3⟩ 2 v])) (rootCalls (D (.tuple [.nat n,.case ⟨"claim",3⟩ 2 v]))) ⟨"check","s27"⟩ 2).mask ⟨"check","s27"⟩ 2=true by rfl]
              simp only [show D (.tuple [.nat n,.case ⟨"claim",3⟩ 2 v])=d from rfl]
              rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
              simp only [ce_len,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
              rw [checked_len hd (by decide) hv]
              simp only [Option.bind_some]
              rw [keep_cmp hd (by decide) (length_width_result d v hd hv) (width_const d 0 hd (by decide))]
              cases v <;> simp [lengthEvent,test_nat,tag_eq] <;> try exact defined_some _
              split <;> exact defined_some _
          · simp only [onCase,claimChoice] at hch ⊢
            rw [ite_eq_right hch];exact defined_some .none
    · simp only [hl,ite_false];exact defined_some _

theorem route_le_two (x:Value) : (size x).route≤2 := by
  unfold size
  split
  · split
    · exact (by decide : 0≤2)
    · split
      · exact (by decide : 1≤2)
      · exact (by decide : 2≤2)
  · exact (by decide : 2≤2)
theorem nonprime_counts (x:Value) (h:(size x).route≠0) : (size x).counts=czero := by
  unfold size
  split
  ·
    simp only [size] at h
    split
    · rename_i hh
      simp only [hh,ite_true] at h
      exact False.elim (h rfl)
    · split <;> rfl
  · rfl
theorem nonprime_bound (x:Value) (hx:x.ok Generated.program=true) (hr:(size x).route≠0) :
    ∀ k:Pair, bound x≤k →
      ∃ v p o, Runs Generated.program none x k o ∧
      o.result=.returned v ∧ total o.trace=p ∧ p≤bound x ∧
      k=p+o.bal ∧ (∀ o',Runs Generated.program none x k o'→o'=o) := by
  let d:=D x
  let calls:=rootCalls d
  let L:=localLimits d calls ⟨"check","s27"⟩ (size x).route
  obtain ⟨v,hv⟩:=root_nonprime_ce x hx hr
  have hb:=ce_sound Generated.program L (boundedOracle Generated.program L) (oracle_sound _ _) _ _ _ hv
  obtain ⟨p,hp,hpB⟩:=hb
  have hPrice : entryQuote.price+p≤bound x := by
    unfold bound
    dsimp only
    rw [size_D,nonprime_counts x hr]
    have hR: (size x).route=1∨(size x).route=2:=by have h:=route_le_two x;omega
    have hA:=pair_add_le (pair_refl entryQuote.price) hpB
    rcases hR with h1|h2
    · have h1B:entryQuote.price+static (localLimits d calls ⟨"check","s27"⟩ 1) Generated.body_check≤(components d).check1 :=
        check1_static d calls (by change (components d).mul≤_;exact pair_refl _)
      have he:L=localLimits d calls ⟨"check","s27"⟩ 1:=by simp [L,h1]
      rw [he] at hA
      have ht:=pair_trans hA h1B
      constructor <;> have hw:=ht.1 <;> have hc:=ht.2 <;> simp [h1,czero,times,Pair.add_W,Pair.add_C,d] at hw hc ⊢ <;> omega
    · have h2B:=check2_static d calls
      have he:L=localLimits d calls ⟨"check","s27"⟩ 2:=by simp [L,h2]
      rw [he] at hA
      have ht:=pair_trans hA h2B
      constructor <;> have hw:=ht.1 <;> have hc:=ht.2 <;> simp [h2,czero,times,Pair.add_W,Pair.add_C,d] at hw hc ⊢ <;> omega
  intro k hk
  obtain ⟨o,ho,hu,hr,ht,hbal⟩:=entry_bound (P:=Generated.program) (x:=x) (by rfl) (by rfl) hp hPrice hk
  exact ⟨v,entryQuote.price+p,o,ho,hr,ht,hPrice,hbal,hu⟩
end LoomE4.Cost
