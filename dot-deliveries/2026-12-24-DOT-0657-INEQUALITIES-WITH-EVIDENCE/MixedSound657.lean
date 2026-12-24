import MixedGraph657
import MixedWitness
namespace LoomE4.Linear651
open LinearGraph651 LinearSigned651
open Signed641 (S Good value)
set_option maxRecDepth 100000
set_option maxHeartbeats 70000000
set_option linter.unusedSimpArgs false

def IntRow (t:Nat)(a b:Int):Prop := (t=0 ∧ a≤b) ∨ (t=1 ∧ a<b) ∨ (t=2 ∧ a=b)
theorem zero_good : Good zeroS := by simp [Good,zeroS]
theorem zero_value : value zeroS=0 := rfl

theorem pass_math (t:Nat)(a b:S)(ht:t≤2)(ha:Good a)(hb:Good b)(h:pass t a b=1):IntRow t (value a) (value b) := by
 unfold pass at h
 rw [Signed641.compare_value a b ha hb] at h
 unfold Signed641.orderInt at h
 unfold IntRow
 by_cases hlt:value a<value b
 · by_cases ht2:t=2
   · simp [hlt,ht2] at h
   · have ht01:t=0 ∨ t=1:=by omega
     rcases ht01 with h0|h1
     · exact Or.inl ⟨h0,by omega⟩
     · exact Or.inr (Or.inl ⟨h1,hlt⟩)
 · by_cases heq:value a=value b
   · by_cases ht1:t=1
     · simp [hlt,heq,ht1] at h
     · have ht02:t=0 ∨ t=2:=by omega
       rcases ht02 with h0|h2
       · exact Or.inl ⟨h0,by omega⟩
       · exact Or.inr (Or.inr ⟨h2,heq⟩)
   · simp [hlt,heq] at h

theorem yes_mixed_math (rs:List (List S))(ts:List Nat)(w:List S)(n d i:Nat)
 (ht:∀ j<i,nthT ts j≤2)(h:yesMixed rs ts w n d i=1):
 ∀ j<i,IntRow (nthT ts j) (LinearWitness.sumN n (fun k=>value (nthS (nthR rs j) k)*value (nthS w k))) ((d:Int)*value (nthS (nthR rs j) n)) := by
 induction i with
 | zero=>intro j hj;omega
 | succ i ih=>
   let a:=rowAcc (nthR rs i) w n zeroS
   let b:=Signed641.multiply (nthS (nthR rs i) n) (Signed641.fromNat d)
   have hc:pass (nthT ts i) a b=1:=by
     by_cases hc:pass (nthT ts i) a b=1
     · exact hc
     · simp [yesMixed,a,b,hc] at h
   have hi:=ih (fun j hj=>ht j (by omega)) (by simpa [yesMixed,a,b,hc] using h)
   intro j hj
   by_cases he:j=i
   · subst j
     have hrow:=pass_math (nthT ts i) a b (ht i (by omega)) (row_good _ _ _ _ zero_good) (Signed641.multiply_good _ _) hc
     dsimp [a,b] at hrow
     rw [row_math,zero_value,Int.zero_add,Signed641.multiply_value,Signed641.fromNat_value,Int.mul_comm] at hrow
     exact hrow
   · exact hi j (by omega)

theorem weight_math (t:Nat)(a:S)(ht:t≤2)(ha:Good a)(h:weight t a≠0):t≠2→0≤value a := by
 intro ht2
 unfold weight at h
 rw [Signed641.compare_value a zeroS ha zero_good] at h
 unfold Signed641.orderInt at h
 by_cases hl:value a<0
 · simp [zero_value,hl,ht2] at h
 · omega

theorem weight_strict_math (t:Nat)(a:S)(ht:t≤2)(ha:Good a)(h:weight t a=2):t=1 ∧ 0<value a := by
 unfold weight at h
 rw [Signed641.compare_value a zeroS ha zero_good] at h
 unfold Signed641.orderInt at h
 by_cases h2:t=2
 · simp [h2] at h
 · by_cases hl:value a<0
   · simp [zero_value,hl,h2] at h
   · by_cases he:value a=0
     · simp [zero_value,hl,he,h2] at h
     · by_cases h1:t=1
       · exact ⟨h1,by omega⟩
       · simp [zero_value,hl,he,h1,h2] at h

theorem flags_math (ts:List Nat)(w:List S)(i:Nat)(ht:∀ j<i,nthT ts j≤2)(hw:∀ j<i,Good (nthS w j))(h:flags ts w i≠0):
 (∀ j<i,nthT ts j≠2→0≤value (nthS w j)) ∧ (flags ts w i=2→∃ j<i,nthT ts j=1 ∧ 0<value (nthS w j)) := by
 induction i with
 | zero=>constructor;intro j hj;omega;intro hs;simp [flags] at hs
 | succ i ih=>
   let a:=weight (nthT ts i) (nthS w i)
   let b:=flags ts w i
   have ha:a≠0:=by intro ha;simp [flags,a,b,ha] at h
   have hb:b≠0:=by intro hb;simp [flags,a,b,ha,hb] at h
   have prev:=ih (fun j hj=>ht j (by omega)) (fun j hj=>hw j (by omega)) hb
   constructor
   · intro j hj ht2
     by_cases he:j=i
     · subst j;exact weight_math _ _ (ht i (by omega)) (hw i (by omega)) ha ht2
     · exact prev.1 j (by omega) ht2
   · intro he
     by_cases h2:a=2
     · exact ⟨i,by omega,weight_strict_math _ _ (ht i (by omega)) (hw i (by omega)) h2⟩
     · have hb2:b=2:=by simpa [flags,a,b,ha,hb,h2] using he
       obtain ⟨j,hj,hs⟩:=prev.2 hb2
       exact ⟨j,by omega,hs⟩

theorem contra_math (a:S)(f:Nat)(ha:Good a)(h:contra a f=2):value a<0 ∨ (value a=0 ∧ f=2) := by
 unfold contra at h
 rw [Signed641.compare_value a zeroS ha zero_good] at h
 unfold Signed641.orderInt at h
 by_cases hl:value a<0
 · exact Or.inl hl
 · by_cases he:value a=0
   · by_cases hf:f=2
     · exact Or.inr ⟨he,hf⟩
     · simp [zero_value,hl,he,hf] at h
   · simp [zero_value,hl,he] at h

#print axioms pass_math
#print axioms yes_mixed_math
#print axioms weight_math
#print axioms flags_math
#print axioms contra_math
end LoomE4.Linear651
