import QuoteRead
import Oracle581
import Total581
namespace LoomE4.Cost581
open Numeric Generated LoomE4.ShelfPrime
set_option maxRecDepth 100000
set_option maxHeartbeats 15000000

def units (d:Nat) (s:Counts) : Pair :=
    times s.leaves (components d).leaf+times s.internals (components d).internal+
      times s.rows (components d).row
def certBudget (d:Nat) (v:Value) : Pair := units d (certSize v)
def rowBudget (d:Nat) (fs:List Value) (i:Nat) : Pair :=
    (components d).rows_end + units d (rowsSize (fs.drop i))

theorem units_add (d:Nat) (a b:Counts) : units d (cadd a b)=units d a+units d b := by
  apply Pair.ext' <;> simp [units,cadd,times,Pair.add_W,Pair.add_C,Nat.add_mul,Nat.add_assoc,Nat.add_comm,Nat.add_left_comm]
theorem units_leaf (d:Nat) : units d coneLeaf=(components d).leaf := by
  apply Pair.ext' <;> simp [units,coneLeaf,times,Pair.add_W,Pair.add_C]
theorem units_internal (d:Nat) : units d coneInternal=(components d).internal := by
  apply Pair.ext' <;> simp [units,coneInternal,times,Pair.add_W,Pair.add_C]
theorem units_row (d:Nat) : units d coneRow=(components d).row := by
  apply Pair.ext' <;> simp [units,coneRow,times,Pair.add_W,Pair.add_C]
theorem units_zero (d:Nat) : units d czero=⟨0,0⟩ := by apply Pair.ext' <;> simp [units,czero,times,Pair.add_W,Pair.add_C]

theorem width_const (d n:Nat) (hd:3≤d) (h:n≤4) : width (.nat n)≤d := by
  rw [width]
  have hb:=bits_mono h
  have hc:bits 4=3 := by decide
  omega
theorem width_field {d:Nat} {fs:List Value} {v:Value} (h:width (.tuple fs)≤d) (hm:v∈fs) : width v≤d :=
  Nat.le_trans (width_mem hm) h

def noCalls (_:Nat) : Pair := ⟨0,0⟩
theorem safe_keep {L s q o} (h:q.price≤L.quote s) (ho:Safe o) : Safe (keepQuote L s q o) := by
  rw [keep_ok h]; exact ho

-- Initial route proof: one body, no child call, exact frozen leaf envelope.
theorem prime_leaf_ce (d n:Nat) (c:Value) (hd:3≤d) (hn:bits n≤d) (hc:width c≤d)
    (hok:c.ok Generated.program=true)
    (hleaf:certSize c=coneLeaf) :
    let L:=localLimits d noCalls ⟨"prime","s18"⟩ 0
    Safe (ce L (boundedOracle Generated.program L) [.nat n,c] Generated.body_prime) := by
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
  by_cases h:n>1
  · simp only [h,ite_true]
    rw [ce_on]
    simp only [ce_loc,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
    cases c with
    | nat x=>exact safe_none
    | tuple xs=>exact safe_none
    | case ch j v=>
      by_cases hch:ch=pcertChoice
      · subst ch
        have hj:j<2 := by
          simp only [Value.ok,Bool.and_eq_true,Program.tagOk,decide_eq_true_eq] at hok
          exact hok.1.2
        have hj1:j≠1 := by
          intro h1;subst j
          rw [certSize] at hleaf
          simp only [pcertChoice,ite_true,and_self] at hleaf
          have hh:=congrArg Counts.internals hleaf
          simp [cadd,coneInternal,coneLeaf] at hh
        have hj0:j=0 := by omega
        subst j
        have hv:width v≤d := by rwa [width] at hc
        simp only [onCase,pcertChoice,ite_true,ceArms,Option.bind_some,show (localLimits d noCalls ⟨"prime","s18"⟩ 0).mask ⟨"prime","s18"⟩ 0 = true by rfl]
        rw [ce_test] <;> try (solve | decide | simp [localLimits,limits,maskAt])
        simp only [ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
        rw [keep_cmp (s:=⟨"prime","s22"⟩) hd (by decide) (show width (.nat n)≤d by rw [width]; exact hn) (width_const d 2 hd (by decide))]
        simp only [test_nat,tag_eq]
        by_cases he:n=2
        · simp only [he,ite_true]
          rw [ce_cmp] <;> try (solve | decide | simp [localLimits,limits,maskAt])
          simp only [ce_len,ce_loc,ce_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some]
          rw [checked_len hd (by decide) hv]
          simp only [Option.bind_some]
          rw [keep_cmp hd (by decide) (length_width_result d v hd hv) (width_const d 0 hd (by decide))]
          apply safe_cmp
          all_goals first | exact safe_no | exact safe_yes
        · simp only [he,ite_false]; exact safe_no
      · simp only [onCase,pcertChoice] at hch ⊢
        rw [if_neg hch]; exact safe_none
  · simp only [h,ite_false]
    exact safe_no
theorem prime_leaf_bound (d n:Nat) (c:Value) (hd:3≤d) (hn:bits n≤d) (hc:width c≤d)
    (hok:c.ok Generated.program=true) (hleaf:certSize c=coneLeaf) :
    ∃ v, Safe (some v) ∧ Bounded Generated.program [.nat n,c] Generated.body_prime v (certBudget d c) := by
  let L:=localLimits d noCalls ⟨"prime","s18"⟩ 0
  have h := prime_leaf_ce d n c hd hn hc hok hleaf
  dsimp only at h
  rcases h with h|h|h
  · refine ⟨noGuard581,safe_no,?_⟩
    have hb:=ce_sound Generated.program L (boundedOracle Generated.program L) (oracle_sound _ _) _ _ _ h
    rw [certBudget,hleaf,units_leaf]
    exact hb.weaken (prime0_static d noCalls)
  · refine ⟨yesGuard581,safe_yes,?_⟩
    have hb:=ce_sound Generated.program L (boundedOracle Generated.program L) (oracle_sound _ _) _ _ _ h
    rw [certBudget,hleaf,units_leaf]
    exact hb.weaken (prime0_static d noCalls)
  · refine ⟨Value.none,safe_none,?_⟩
    have hb:=ce_sound Generated.program L (boundedOracle Generated.program L) (oracle_sound _ _) _ _ _ h
    rw [certBudget,hleaf,units_leaf]
    exact hb.weaken (prime0_static d noCalls)

#print axioms prime_leaf_ce
#print axioms prime_leaf_bound
end LoomE4.Cost581
