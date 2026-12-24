import Shapes13
namespace LoomE3.ShelfCode
open Invert CodeMath

theorem natNotFalse (x:Nat) : Value.nat x≠tv false := by intro h;cases h
theorem natNotNone (x:Nat) : Value.nat x≠Value.none := by intro h;cases h

theorem encGet {xs:List Nat} {i:Nat} (hi:i<xs.length) :
    (xs.map Value.nat)[i]?=some (.nat (bitAt xs i)) := by
  simp [List.getElem?_map,bitAt,List.getElem?_eq_getElem hi]

theorem encMatGet {G:List (List Nat)} {i:Nat} (hi:i<G.length) :
    (G.map encVec)[i]?=some (encVec (G[i]'hi)) := by simp [List.getElem?_map,List.getElem?_eq_getElem hi]

theorem weightInv (xs:List Nat) (n i w:Nat) (hn:xs.length=n) (hi:i≤n)
    {v:Value} (h:Eval program [encVec xs,.nat n,.nat i,.nat w] weightBody v) :
    v=.nat (w+(xs.drop i).sum) := by
  have all : ∀ d i w v, n-i=d → i≤n →
      Eval program [encVec xs,.nat n,.nat i,.nat w] weightBody v →
      v=.nat (w+(xs.drop i).sum) := by
    intro d
    induction d using Nat.strongRecOn with
    | ind d ih =>
      intro i w v hd hi h
      by_cases hl:i<n
      · have h := orderKnown h (.loc rfl) (.loc rfl) (by simp [kOrder,hl,findArm] <;> rfl)
        have hidx:i<xs.length := by omega
        have hc := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) (.cons (primKnown (.loc rfl) (getLocNatVal rfl rfl (encGet hidx))) .nil)))) (d:=weightDef) rfl rfl h
        have he := ih (n-(i+1)) (by omega) (i+1) (w+bitAt xs i) v rfl (by omega) hc
        rw [he,List.drop_eq_getElem_cons hidx,List.sum_cons]
        simp [bitAt,List.getElem?_eq_getElem hidx,Nat.add_assoc]
      · have heq : i=n := by omega
        have h := orderKnown h (.loc rfl) (.loc rfl) (by simp [kOrder,heq,findArm] <;> rfl)
        have he := knownLoc h rfl
        simpa [heq,←hn] using he
  exact all (n-i) i w v rfl hi h

/-- Recover list from complete component facts. -/
theorem eqMapOfElems (vs : List Value) (xs:List Nat) (hl:vs.length=xs.length)
    (h:∀ j,j<xs.length→vs[j]?=some (.nat (bitAt xs j))) : vs=xs.map Value.nat := by
  apply List.ext_getElem?
  intro i
  by_cases hi:i<xs.length
  · rw [h i hi,encGet hi]
  · have hi' : vs.length≤i := by omega
    rw [List.getElem?_eq_none hi',List.getElem?_eq_none (by simpa using Nat.le_of_not_gt hi)]

/-- Actual plainWord numeric result universally recovers xor suffix and sum,
without assuming the candidate result words were binary. -/
theorem plainWordInv (X Y:List Nat) (Z:List Value) (n i w out:Nat)
    (hx:Good n X) (hy:Good n Y) (hz:Z.length=n) (hi:i≤n)
    (h:Eval program [encVec X,encVec Y,.tuple Z,.nat n,.nat i,.nat w] plainWordBody (.nat out)) :
    (∀ j,i≤j→j<n→Z[j]?=some (.nat (bitAt (wordXor X Y) j))) ∧
    out=w+((wordXor X Y).drop i).sum := by
  have hxy := goodXor hx hy
  have all : ∀ d i w out, n-i=d → i≤n →
    Eval program [encVec X,encVec Y,.tuple Z,.nat n,.nat i,.nat w] plainWordBody (.nat out) →
    (∀ j,i≤j→j<n→Z[j]?=some (.nat (bitAt (wordXor X Y) j))) ∧ out=w+((wordXor X Y).drop i).sum := by
    intro d
    induction d using Nat.strongRecOn with
    | ind d ih =>
      intro i w out hd hi h
      by_cases hl:i<n
      · have h := orderKnown h (.loc rfl) (.loc rfl) (by simp [kOrder,hl,findArm] <;> rfl)
        have hiz:i<Z.length := by omega
        have hfield:Z[i]?=some (Z[i]'hiz) := List.getElem?_eq_getElem hiz
        have h := letKnown (getLocNatVal rfl rfl hfield) h
        have hix:i<X.length := by rw [hx.1]; exact hl
        have hiy:i<Y.length := by rw [hy.1]; exact hl
        obtain ⟨a,b,ha,hb,he,h⟩ := eqGuard h (natNotFalse out) (natNotNone out)
        have ha' := knownLoc ha rfl
        have hb' := valUnique hb (callEval (.cons (getLocNatVal rfl rfl (encGet hix)) (.cons (getLocNatVal rfl rfl (encGet hiy)) .nil)) (d:=xorDef) rfl rfl (xorVal (bitAt X i) (bitAt Y i)))
        have hb'' := Value.nat.inj hb'
        have hebit : a=bitAt (wordXor X Y) i := by rw [xorAt hx hy hl]; omega
        rw [←ha',hebit] at hfield
        rw [←ha'] at h
        have ht := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) (.cons (primKnown (.loc rfl) (.loc rfl)) .nil)))))) (d:=plainWordDef) rfl rfl h
        obtain ⟨hall,hout⟩ := ih (n-(i+1)) (by omega) (i+1) (w+a) out rfl (by omega) ht
        refine ⟨?_,?_⟩
        · intro j hj hjn
          by_cases heq:j=i
          · subst j; exact hfield
          · exact hall j (by omega) hjn
        · have hiw:i<(wordXor X Y).length := by rw [hxy.1];exact hl
          rw [hout,hebit,List.drop_eq_getElem_cons hiw,List.sum_cons]
          simp [bitAt,List.getElem?_eq_getElem hiw,Nat.add_assoc]
      · have heq:i=n := by omega
        have h := orderKnown h (.loc rfl) (.loc rfl) (by simp [kOrder,heq,findArm] <;> rfl)
        have he := Value.nat.inj (knownLoc h rfl)
        refine ⟨by intro j hj hjn; omega,?_⟩
        simpa [heq,←hxy.1] using he
  exact all (n-i) i w out rfl hi h

#print axioms weightInv
#print axioms plainWordInv
end LoomE3.ShelfCode
