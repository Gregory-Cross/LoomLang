import Shelf4.Cost.PrimeInternal
import Shelf4.Cost.Prod
/-
The rows of a node cost no more than theirs, if smaller certificates do.
-/
set_option linter.unusedSimpArgs false
namespace LoomE4.Cost
open Numeric Generated LoomE4.ShelfPrime
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000
def rowChildBudget (d:Nat) (w:Value) : Pair :=
  match w with
  | .tuple [_,_,_,c] => certBudget d c
  | _ => ⟨0,0⟩
theorem row_units (d:Nat) (w:Value) : units d (rowSize w) = (components d).row + rowChildBudget d w := by
  cases w with
  | nat n => apply Pair.ext' <;> simp [rowSize,units_row,rowChildBudget,Pair.add_W,Pair.add_C]
  | case ch j w => apply Pair.ext' <;> simp [rowSize,units_row,rowChildBudget,Pair.add_W,Pair.add_C]
  | tuple vs =>
    rcases vs with _|⟨a,_|⟨b,_|⟨c,_|⟨e,_|⟨f,vs⟩⟩⟩⟩⟩ <;>
      apply Pair.ext' <;> simp [rowSize,rowChildBudget,units_row,units_add,certBudget,Pair.add_W,Pair.add_C]
def rowCalls (d:Nat) (fs:List Value) (i:Nat) (w:Value) (f:Nat) : Pair :=
  if f=0 then (components d).mul
  else if f=2 then (components d).pow
  else if f=3 then (components d).prod
  else if f=4 then rowBudget d fs (i+1)
  else if f=5 then rowChildBudget d w
  else ⟨0,0⟩
theorem rowEnvelope (d:Nat) (fs:List Value) (i:Nat) (hi:i<fs.length) :
    static (localLimits d (rowCalls d fs i fs[i]) ⟨"rows","s0"⟩ 0) Generated.body_rows ≤ rowBudget d fs i := by
  apply pair_trans (rowsBody_static d (rowCalls d fs i fs[i]))
  have hsplit : rowBudget d fs i = (components d).rows_end+((components d).row+rowChildBudget d fs[i]+units d (rowsSize (fs.drop (i+1)))) := by
    unfold rowBudget
    rw [List.drop_eq_getElem_cons hi,rowsSize,units_add,row_units]
  rw [hsplit]
  constructor <;> simp [rowCalls,rowBudget,components,Pair.add_W,Pair.add_C] <;> omega
def PrimeCallback (d n:Nat) : Prop :=
  ∀ q c, q<n → bits q≤d → width c≤d → c.ok Generated.program=true →
    ∃ w, Safe (some w) ∧ Bounded Generated.program [.nat q,c] Generated.body_prime w (certBudget d c)
def RowNext (d n g:Nat) (fs:List Value) (i:Nat) : Prop :=
  ∀ q a, 1≤q → q<n → 1≤a → a≤n-1 →
    ∃ w, Safe (some w) ∧ Bounded Generated.program
      [.nat n,.nat (n-1),.nat g,.tuple fs,.nat (i+1),.nat q,.nat a,.nat fs.length]
      Generated.body_rows w (rowBudget d fs (i+1))
macro "readt" : tactic => `(tactic|
  (rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
   simp only [ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]))
macro "readv" : tactic => `(tactic|
  simp only [ce_loc,ce_lit,ceList,ce_call,ce_get,ce_len,ce_prim,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some])
theorem rows_body_ce (d n g:Nat) (fs:List Value) (i prev acc:Nat) (hi:i<fs.length)
    (hd:3≤d) (hn:bits n≤d) (hn1:1<n) (hg:g<n)
    (hp:1≤prev) (hpn:prev<n) (ha:1≤acc) (hal:acc≤n-1)
    (hfwidth:width (.tuple fs)≤d) (hf:Value.allOk Generated.program fs=true)
    (child:PrimeCallback d n) (next:RowNext d n g fs i) :
    let L:=localLimits d (rowCalls d fs i fs[i]) ⟨"rows","s0"⟩ 0
    Safe (ce L (boundedOracle Generated.program L) [.nat n,.nat (n-1),.nat g,.tuple fs,.nat i,.nat prev,.nat acc,.nat fs.length] Generated.body_rows) := by
  dsimp only
  have hlen:bits fs.length≤d := Nat.le_trans (width_arity fs) hfwidth
  have hiw:width (.nat i)≤d := by rw [width]; exact Nat.le_trans (bits_mono (Nat.le_of_lt hi)) hlen
  have hlw:width (.nat fs.length)≤d := by rw [width];exact hlen
  have hnw:width (.nat n)≤d := by rw [width];exact hn
  have hpw:width (.nat prev)≤d := by rw [width];exact Nat.le_trans (bits_mono (Nat.le_of_lt hpn)) hn
  have hlimw:width (.nat (n-1))≤d := by rw [width];exact Nat.le_trans (bits_mono (Nat.sub_le ..)) hn
  have haw:width (.nat acc)≤d := by rw [width];exact Nat.le_trans (bits_mono hal) (by simpa [width] using hlimw)
  rw [Generated.body_rows,ce_on,ce_prim]
  readv
  rw [checked_ok (site_cmp hd (by decide) hiw hlw)]
  simp only [Option.bind_some,primEvent,orderOf,hi,ite_true,order,onCase,ceArms,
    show (localLimits d (rowCalls d fs i fs[i]) ⟨"rows","s0"⟩ 0).mask ⟨"rows","s0"⟩ 0=true by rfl]
  rw [ce_let]
  readv
  rw [checked_get hd (by decide) hiw]
  simp only [Option.bind_some]
  have hw:(getEvent (.tuple fs) (.nat i)).2=fs[i] := by rw [get_nat,List.getElem?_eq_getElem hi];rfl
  rw [hw]
  have hwok:fs[i].ok Generated.program=true:=Value.allOk_iff.1 hf _ (List.getElem_mem hi)
  have hww:width fs[i]≤d:=width_field hfwidth (List.getElem_mem hi)
  generalize fs[i]=w at hwok hww ⊢
  readt
  simp only [ce_len,ce_loc,List.getElem?_cons_zero,Option.bind_some]
  rw [checked_len hd (by decide) hww]
  simp only [Option.bind_some]
  rw [keep_cmp hd (by decide) (length_width_result _ _ hd hww) (width_const d 4 hd (by decide))]
  cases w with
  | nat x=>exact safe_none
  | case ch j v=>exact safe_none
  | tuple vs=>
    simp only [lengthEvent,test_nat,tag_eq]
    by_cases hv:vs.length=4
    · obtain ⟨q,k,t,c,rfl⟩:∃q k t c,vs=[q,k,t,c] := by
        rcases vs with _|⟨q,_|⟨k,_|⟨t,_|⟨c,_|⟨w,vs⟩⟩⟩⟩⟩ <;> simp at hv ⊢
      have hqw:=width_field hww (show q∈[q,k,t,c] by simp)
      have hkw:=width_field hww (show k∈[q,k,t,c] by simp)
      have htw:=width_field hww (show t∈[q,k,t,c] by simp)
      have hcw:=width_field hww (show c∈[q,k,t,c] by simp)
      have hcok:=Value.allOk_iff.1 hwok c (by simp)
      simp only [List.length_cons,List.length_nil,Nat.reduceAdd,ite_true]
      rw [ce_let]
      readv
      rw [checked_get hd (by decide) (width_const d 0 hd (by decide))]
      simp only [Option.bind_some,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some]
      rw [ce_let]
      readv
      rw [checked_get hd (by decide) (width_const d 1 hd (by decide))]
      simp only [Option.bind_some,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some]
      rw [ce_let]
      readv
      rw [checked_get hd (by decide) (width_const d 2 hd (by decide))]
      simp only [Option.bind_some,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some]
      rw [ce_let]
      readv
      rw [checked_get hd (by decide) (width_const d 3 hd (by decide))]
      simp only [Option.bind_some,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some]
      readt
      rw [keep_cmp hd (by decide) hqw (width_const d 0 hd (by decide))]
      cases q with
      | tuple qs=>exact safe_none
      | case ch j x=>exact safe_none
      | nat q=>
        simp only [test_nat,tag_ge,Nat.zero_le,ite_true]
        readt
        rw [keep_cmp hd (by decide) hkw (width_const d 0 hd (by decide))]
        cases k with
        | tuple ks=>exact safe_none
        | case ch j x=>exact safe_none
        | nat k=>
          simp only [test_nat,tag_ge,Nat.zero_le,ite_true]
          readt
          rw [keep_cmp hd (by decide) htw (width_const d 0 hd (by decide))]
          cases t with
          | tuple ts=>exact safe_none
          | case ch j x=>exact safe_none
          | nat t=>
            simp only [test_nat,tag_ge,Nat.zero_le,ite_true]
            readt
            rw [keep_cmp hd (by decide) hqw hpw]
            simp only [test_nat,tag_gt]
            by_cases hq:prev<q
            · simp only [hq,ite_true]
              readt
              rw [keep_cmp hd (by decide) hqw hnw]
              simp only [test_nat,tag_lt]
              by_cases hqn:q<n
              · simp only [hqn,ite_true]
                readt
                rw [keep_cmp hd (by decide) hkw (width_const d 0 hd (by decide))]
                simp only [test_nat,tag_gt]
                by_cases hk:0<k
                · simp only [hk,ite_true]
                  readt
                  rw [keep_cmp hd (by decide) hkw hlimw]
                  simp only [test_nat,tag_le]
                  by_cases hkl:k≤n-1
                  · simp only [hkl,ite_true]
                    readt
                    rw [keep_cmp hd (by decide) htw (width_const d 0 hd (by decide))]
                    simp only [test_nat,tag_gt]
                    by_cases ht:0<t
                    · simp only [ht,ite_true]
                      readt
                      rw [keep_cmp hd (by decide) htw hlimw]
                      simp only [test_nat,tag_le]
                      by_cases htl:t≤n-1
                      · simp only [htl,ite_true]
                        readt
                        rw [ce_call]
                        readv
                        have hm:=mul_bound d q t (by simpa [width] using hqw) (by simpa [width] using htw)
                        rw [mul_component] at hm
                        have hcall : boundedOracle Generated.program (localLimits d (rowCalls d fs i (.tuple [.nat q,.nat k,.nat t,c])) ⟨"rows","s0"⟩ 0) 0 [.nat q,.nat t]=some (.nat (q*t)) := oracle_yes (by rfl) (by rfl) hm
                        rw [hcall]
                        simp only [Option.bind_some]
                        rw [keep_ok (site_product d _ _ _ 0 (q*t) (n-1) (by decide) (mul_bits d q t (by simpa [width] using hqw) (by simpa [width] using htw)) (by simpa [width] using hlimw))]
                        simp only [test_nat,tag_eq]
                        by_cases hprod:q*t=n-1
                        · simp only [hprod,ite_true]
                          rw [ce_on,ce_call]
                          readv
                          obtain ⟨v,hv,hvb⟩:=child q c hqn (by simpa [width] using hqw) hcw hcok
                          have hcall2 : boundedOracle Generated.program (localLimits d (rowCalls d fs i (.tuple [.nat q,.nat k,.nat t,c])) ⟨"rows","s0"⟩ 0) 5 [.nat q,c]=some v := oracle_yes (by rfl) (by rfl) hvb
                          rw [hcall2]
                          rcases hv with hh|hh|hh
                          · cases hh;exact safe_no
                          · cases hh
                            simp only [Option.bind_some,yesGuard581,onCase,ite_true,Nat.reduceEqDiff,ite_false,ceArms,
                              show (localLimits d (rowCalls d fs i (.tuple [.nat q,.nat k,.nat t,c])) ⟨"rows","s0"⟩ 0).mask ⟨"rows","s126"⟩ 1=true by rfl]
                            readt
                            rw [ce_call]
                            readv
                            have hpo:=pow_bound d g t n hd hn1 hg hn (by simpa [width] using htw)
                            rw [pow_component] at hpo
                            have hcall3 : boundedOracle Generated.program (localLimits d (rowCalls d fs i (.tuple [.nat q,.nat k,.nat t,c])) ⟨"rows","s0"⟩ 0) 2 [.nat g,.nat t,.nat n]=some (.nat (g^t%n)) := oracle_yes (by rfl) (by rfl) hpo
                            rw [hcall3]
                            simp only [Option.bind_some]
                            have hpw2:width (.nat (g^t%n))≤d := by rw [width];exact Nat.le_trans (bits_mono (Nat.le_of_lt (Nat.mod_lt _ (by omega)))) hn
                            rw [keep_cmp hd (by decide) hpw2 (width_const d 1 hd (by decide))]
                            simp only [test_nat,tag_ne]
                            by_cases hp2:g^t%n=1
                            · simp only [hp2,ite_false];exact safe_no
                            · rw [ite_eq_left hp2]
                              rw [ce_let,ce_call]
                              readv
                              have hprodB:=prod_bound d (n-1) acc q k hd ha hal (by omega) (by simpa [width] using hlimw) (by simpa [width] using hqw) (by simpa [width] using hkw)
                              rw [prod_component] at hprodB
                              have hcall4 : boundedOracle Generated.program (localLimits d (rowCalls d fs i (.tuple [.nat q,.nat k,.nat t,c])) ⟨"rows","s0"⟩ 0) 3 [.nat (n-1),.nat acc,.nat q,.nat k]=some (.nat (capped (n-1) acc q k)) := oracle_yes (by rfl) (by rfl) hprodB
                              rw [hcall4]
                              simp only [Option.bind_some]
                              have hcaple:capped (n-1) acc q k≤n-1 := by unfold capped;split <;> omega
                              have hcapw:width (.nat (capped (n-1) acc q k))≤d := by rw [width];exact Nat.le_trans (bits_mono hcaple) (by simpa [width] using hlimw)
                              readt
                              rw [keep_cmp hd (by decide) hcapw (width_const d 0 hd (by decide))]
                              simp only [test_nat,tag_gt]
                              by_cases hcpos:0<capped (n-1) acc q k
                              · simp only [hcpos,ite_true]
                                rw [ce_call]
                                readv
                                have hi1:bits (i+1)≤d:=Nat.le_trans (bits_mono (show i+1≤fs.length by omega)) hlen
                                rw [checked_add (by decide) (by simpa [width] using hiw) (Nat.le_trans (show bits 1≤3 by decide) hd) hi1]
                                simp only [Option.bind_some,ceList,ce_loc,List.getElem?_cons_zero,List.getElem?_cons_succ]
                                obtain ⟨u,hu,hub⟩:=next q _ (by omega) hqn (by omega) hcaple
                                have hcall5 : boundedOracle Generated.program (localLimits d (rowCalls d fs i (.tuple [.nat q,.nat k,.nat t,c])) ⟨"rows","s0"⟩ 0) 4 [.nat n,.nat (n-1),.nat g,.tuple fs,.nat (i+1),.nat q,.nat (capped (n-1) acc q k),.nat fs.length]=some u := oracle_yes (by rfl) (by rfl) hub
                                rw [hcall5]
                                exact hu
                              · simp only [hcpos,ite_false];exact safe_no
                          · cases hh;exact safe_none
                        · simp only [hprod,ite_false];exact safe_no
                      · simp only [htl,ite_false];exact safe_no
                    · simp only [ht,ite_false];exact safe_no
                  · simp only [hkl,ite_false];exact safe_no
                · simp only [hk,ite_false];exact safe_no
              · simp only [hqn,ite_false];exact safe_no
            · simp only [hq,ite_false];exact safe_no
    · simp only [hv,ite_false];exact safe_no

theorem rows_end_ce (d n g:Nat) (fs:List Value) (prev acc:Nat)
    (hd:3≤d) (hn:bits n≤d) (hal:acc≤n-1) (hfwidth:width (.tuple fs)≤d) :
    let L:=localLimits d noCalls ⟨"rows","s0"⟩ 1
    Safe (ce L (boundedOracle Generated.program L)
      [.nat n,.nat (n-1),.nat g,.tuple fs,.nat fs.length,.nat prev,.nat acc,.nat fs.length] Generated.body_rows) := by
  dsimp only
  have hlw:width (.nat fs.length)≤d := by rw [width];exact Nat.le_trans (width_arity fs) hfwidth
  have hlimw:width (.nat (n-1))≤d := by rw [width];exact Nat.le_trans (bits_mono (Nat.sub_le ..)) hn
  have haw:width (.nat acc)≤d := by rw [width];exact Nat.le_trans (bits_mono hal) (by simpa [width] using hlimw)
  rw [Generated.body_rows,ce_on,ce_prim]
  readv
  rw [checked_ok (site_cmp hd (by decide) hlw hlw)]
  simp only [Option.bind_some,primEvent,orderOf,Nat.lt_irrefl,ite_false,ite_true,order,onCase,ceArms,Nat.reduceEqDiff,
    show (localLimits d noCalls ⟨"rows","s0"⟩ 1).mask ⟨"rows","s0"⟩ 1=true by rfl]
  rw [ce_cmp] <;> try (solve | decide | simp [localLimits,limits,maskAt])
  readv
  rw [keep_cmp hd (by decide) haw hlimw]
  apply safe_cmp
  all_goals first | exact safe_no | exact safe_yes

theorem rows_bound (d n g:Nat) (fs:List Value) (i prev acc:Nat) (hi:i≤fs.length)
    (hd:3≤d) (hn:bits n≤d) (hn1:1<n) (hg:g<n)
    (hp:1≤prev) (hpn:prev<n) (ha:1≤acc) (hal:acc≤n-1)
    (hfwidth:width (.tuple fs)≤d) (hf:Value.allOk Generated.program fs=true)
    (child:PrimeCallback d n) :
    ∃ w, Safe (some w) ∧ Bounded Generated.program
      [.nat n,.nat (n-1),.nat g,.tuple fs,.nat i,.nat prev,.nat acc,.nat fs.length]
      Generated.body_rows w (rowBudget d fs i) := by
  by_cases h:i<fs.length
  · have next:RowNext d n g fs i := by
      intro q a hq hqn ha hal
      exact rows_bound d n g fs (i+1) q a (by omega) hd hn hn1 hg hq hqn ha hal hfwidth hf child
    let L:=localLimits d (rowCalls d fs i fs[i]) ⟨"rows","s0"⟩ 0
    have hce:=rows_body_ce d n g fs i prev acc h hd hn hn1 hg hp hpn ha hal hfwidth hf child next
    dsimp only at hce
    have hb:static L Generated.body_rows≤rowBudget d fs i := rowEnvelope d fs i h
    rcases hce with hh|hh|hh
    · exact ⟨noGuard581,safe_no,(ce_sound Generated.program L _ (oracle_sound _ _) _ _ _ hh).weaken hb⟩
    · exact ⟨yesGuard581,safe_yes,(ce_sound Generated.program L _ (oracle_sound _ _) _ _ _ hh).weaken hb⟩
    · exact ⟨Value.none,safe_none,(ce_sound Generated.program L _ (oracle_sound _ _) _ _ _ hh).weaken hb⟩
  · have he:i=fs.length:=by omega
    subst i
    let L:=localLimits d noCalls ⟨"rows","s0"⟩ 1
    have hce:=rows_end_ce d n g fs prev acc hd hn hal hfwidth
    dsimp only at hce
    have hb:static L Generated.body_rows≤rowBudget d fs fs.length := by
      apply pair_trans (rowsEnd_static d noCalls)
      simp only [rowBudget,List.drop_length,rowsSize,units_zero]
      exact pair_refl _
    rcases hce with hh|hh|hh
    · exact ⟨noGuard581,safe_no,(ce_sound Generated.program L _ (oracle_sound _ _) _ _ _ hh).weaken hb⟩
    · exact ⟨yesGuard581,safe_yes,(ce_sound Generated.program L _ (oracle_sound _ _) _ _ _ hh).weaken hb⟩
    · exact ⟨Value.none,safe_none,(ce_sound Generated.program L _ (oracle_sound _ _) _ _ _ hh).weaken hb⟩
termination_by fs.length-i

theorem rows_start_bound (d n g:Nat) (fs:List Value)
    (hd:3≤d) (hn:bits n≤d) (hn1:1<n) (hg:g<n)
    (hfwidth:width (.tuple fs)≤d) (hf:Value.allOk Generated.program fs=true)
    (child:PrimeCallback d n) : RowStartBound d n g fs :=
  rows_bound d n g fs 0 1 1 (by omega) hd hn hn1 hg (by omega) (by omega) (by omega) (by omega) hfwidth hf child
end LoomE4.Cost
