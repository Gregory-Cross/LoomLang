import Shelf4.Cost.CertificateBound
import Shelf4.Cost.Pow
/-
A node of a certificate costs no more than its line, if its rows do.
-/
set_option linter.unusedSimpArgs false
namespace LoomE4.Cost
open Numeric Generated LoomE4.ShelfPrime
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000

def primeCalls (d:Nat) (v:Value) (f:Nat) : Pair :=
  if f=2 then (components d).pow
  else if f=4 then (components d).rows_end+units d (payloadSize v)
  else ⟨0,0⟩

def RowStartBound (d n g:Nat) (fs:List Value) : Prop :=
  ∃ w, Safe (some w) ∧ Bounded Generated.program
    [.nat n,.nat (n-1),.nat g,.tuple fs,.nat 0,.nat 1,.nat 1,.nat fs.length]
    Generated.body_rows w (rowBudget d fs 0)

theorem prime_internal_ce (d n:Nat) (v:Value) (hd:3≤d) (hn:bits n≤d) (hv:width v≤d)
    (hok:v.ok Generated.program=true)
    (row:∀ g fs,n>2→1<g→g<n→0<fs.length→width (.tuple fs)≤d→Value.allOk Generated.program fs=true→RowStartBound d n g fs) :
    let L:=localLimits d (primeCalls d v) ⟨"prime","s18"⟩ 1
    Safe (ce L (boundedOracle Generated.program L) [.nat n,.case pcertChoice 1 v] Generated.body_prime) := by
  dsimp only
  rw [Generated.body_prime]
  rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
  simp only [ce_loc,ce_lit,List.getElem?_cons_zero,Option.bind_some]
  rw [keep_cmp hd (by decide) (show width (.nat n)≤d by rw [width];exact hn) (width_const d 0 hd (by decide))]
  simp only [test_nat,tag_ge,Nat.zero_le,ite_true]
  rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
  simp only [ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
  rw [keep_cmp hd (by decide) (show width (.nat n)≤d by rw [width];exact hn) (width_const d 1 hd (by decide))]
  simp only [test_nat,tag_gt]
  by_cases hn1:1<n
  · simp only [hn1,ite_true]
    rw [ce_on]
    simp only [ce_loc,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,onCase,pcertChoice,
      ite_true,ite_false,Nat.reduceEqDiff,ceArms,
      show (localLimits d (primeCalls d v) ⟨"prime","s18"⟩ 1).mask ⟨"prime","s18"⟩ 1=true by rfl]
    rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
    simp only [ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
    rw [keep_cmp hd (by decide) (show width (.nat n)≤d by rw [width];exact hn) (width_const d 2 hd (by decide))]
    simp only [test_nat,tag_gt]
    by_cases hn2:2<n
    · simp only [hn2,ite_true]
      rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
      simp only [ce_len,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
      rw [checked_len hd (by decide) hv]
      simp only [Option.bind_some]
      rw [keep_cmp hd (by decide) (length_width_result d v hd hv) (width_const d 2 hd (by decide))]
      cases v with
      | nat a=>exact safe_none
      | case c j v=>exact safe_none
      | tuple vs=>
        simp only [lengthEvent,test_nat,tag_eq]
        by_cases hlen:vs.length=2
        · obtain ⟨g,fs,rfl⟩:∃g fs,vs=[g,fs] := by
            rcases vs with _|⟨g,_|⟨fs,_|⟨w,vs⟩⟩⟩ <;> simp at hlen ⊢
          have hgw:width g≤d:=width_field hv (by simp)
          have hfsw:width fs≤d:=width_field hv (by simp)
          have hfsok:fs.ok Generated.program=true:=Value.allOk_iff.1 hok _ (by simp)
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
          simp only [ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
          rw [keep_cmp hd (by decide) hgw (width_const d 0 hd (by decide))]
          cases g with
          | tuple gs=>exact safe_none
          | case ch j u=>exact safe_none
          | nat g=>
            simp only [test_nat,tag_ge,Nat.zero_le,ite_true]
            rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
            simp only [ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
            rw [keep_cmp hd (by decide) hgw (width_const d 1 hd (by decide))]
            simp only [test_nat,tag_gt]
            by_cases hg1:1<g
            · simp only [hg1,ite_true]
              rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
              simp only [ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
              rw [keep_cmp hd (by decide) hgw (show width (.nat n)≤d by rw [width];exact hn)]
              simp only [test_nat,tag_lt]
              by_cases hgn:g<n
              · simp only [hgn,ite_true]
                rw [ce_let]
                simp only [ce_len,ce_loc,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
                rw [checked_len hd (by decide) hfsw]
                simp only [Option.bind_some]
                rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
                simp only [ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
                rw [keep_cmp hd (by decide) (length_width_result _ _ hd hfsw) (width_const d 0 hd (by decide))]
                cases fs with
                | nat a=>exact safe_none
                | case ch j u=>exact safe_none
                | tuple fs=>
                  simp only [lengthEvent,test_nat,tag_ge,Nat.zero_le,ite_true]
                  rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
                  simp only [ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
                  have hfslen:=Nat.le_trans (width_arity fs) hfsw
                  rw [keep_cmp hd (by decide) (show width (.nat fs.length)≤d by rw [width];exact hfslen) (width_const d 0 hd (by decide))]
                  simp only [test_nat,tag_gt]
                  by_cases hpos:0<fs.length
                  · simp only [hpos,ite_true]
                    rw [ce_let]
                    simp only [ce_prim,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
                    rw [checked_sub (by decide) hn (by exact Nat.le_trans (show bits 1≤3 by decide) hd)]
                    simp only [Option.bind_some]
                    rw [ce_on,ce_call]
                    simp only [ceList,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
                    obtain ⟨w,hw,hwb⟩:=row g fs hn2 hg1 hgn hpos hfsw hfsok
                    have hcall : boundedOracle Generated.program (localLimits d (primeCalls d (.tuple [.nat g,.tuple fs])) ⟨"prime","s18"⟩ 1)
                        4 [.nat n,.nat (n-1),.nat g,.tuple fs,.nat 0,.nat 1,.nat 1,.nat fs.length] = some w := by
                      apply oracle_yes (by rfl) (by rfl)
                      change Bounded _ _ Generated.body_rows w ((components d).rows_end+units d (payloadSize (.tuple [.nat g,.tuple fs])))
                      rw [payloadSize]
                      simpa [rowBudget] using hwb
                    rw [hcall]
                    rcases hw with h|h|h
                    · cases h;exact safe_no
                    · cases h
                      simp only [Option.bind_some,onCase,yesGuard581,ite_true,Nat.reduceEqDiff,ite_false,ceArms,
                        show (localLimits d (primeCalls d (.tuple [.nat g,.tuple fs])) ⟨"prime","s18"⟩ 1).mask ⟨"prime","s116"⟩ 1=true by rfl]
                      rw [ce_cmp] <;> try (solve | decide | simp [localLimits,limits,maskAt])
                      simp only [ce_call,ceList,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
                      have heW:bits (n-1)≤d := Nat.le_trans (bits_mono (Nat.sub_le ..)) hn
                      have hgW:bits g≤d := by rwa [width] at hgw
                      have hpow:=pow_bound d g (n-1) n hd hn1 hgn hn heW
                      rw [pow_component] at hpow
                      have hcall2 : boundedOracle Generated.program (localLimits d (primeCalls d (.tuple [.nat g,.tuple fs])) ⟨"prime","s18"⟩ 1) 2 [.nat g,.nat (n-1),.nat n] = some (.nat (g^(n-1)%n)) := oracle_yes (by rfl) (by rfl) hpow
                      rw [hcall2]
                      simp only [Option.bind_some]
                      rw [keep_cmp hd (by decide) (show width (.nat (g^(n-1)%n))≤d by rw [width];exact Nat.le_trans (bits_mono (Nat.le_of_lt (Nat.mod_lt _ (by omega)))) hn) (width_const d 1 hd (by decide))]
                      apply safe_cmp
                      all_goals first | exact safe_no | exact safe_yes
                    · cases h;exact safe_none
                  · simp only [hpos,ite_false];exact safe_no
              · simp only [hgn,ite_false];exact safe_no
            · simp only [hg1,ite_false];exact safe_no
        · simp only [hlen,ite_false];exact safe_no
    · simp only [hn2,ite_false];exact safe_no
  · simp only [hn1,ite_false];exact safe_no

theorem prime_internal_bound (d n:Nat) (v:Value) (hd:3≤d) (hn:bits n≤d) (hv:width v≤d)
    (hok:v.ok Generated.program=true)
    (row:∀ g fs,n>2→1<g→g<n→0<fs.length→width (.tuple fs)≤d→Value.allOk Generated.program fs=true→RowStartBound d n g fs) :
    ∃ w, Safe (some w) ∧ Bounded Generated.program [.nat n,.case pcertChoice 1 v] Generated.body_prime w (certBudget d (.case pcertChoice 1 v)) := by
  let L:=localLimits d (primeCalls d v) ⟨"prime","s18"⟩ 1
  have h := prime_internal_ce d n v hd hn hv hok row
  dsimp only at h
  have hB : static L Generated.body_prime≤certBudget d (.case pcertChoice 1 v) := by
    apply pair_trans (prime1_static d (primeCalls d v))
    rw [certBudget,certSize]
    simp only [ite_true,and_self]
    rw [units_add,units_internal]
    constructor <;> simp [primeCalls,components,Pair.add_W,Pair.add_C] <;> omega
  rcases h with h|h|h
  · exact ⟨noGuard581,safe_no,(ce_sound Generated.program L _ (oracle_sound _ _) _ _ _ h).weaken hB⟩
  · exact ⟨yesGuard581,safe_yes,(ce_sound Generated.program L _ (oracle_sound _ _) _ _ _ h).weaken hB⟩
  · exact ⟨Value.none,safe_none,(ce_sound Generated.program L _ (oracle_sound _ _) _ _ _ h).weaken hB⟩
end LoomE4.Cost
