import Predicates
namespace LoomE3.ShelfCode
open Invert CodeMath

theorem vecScanInv (vs : List Value) (n i : Nat) (hn:vs.length=n) (hi:i≤n) (p:Value)
    (h:Eval program [.tuple vs,.nat n,.nat i] vecScanBody (.case truth 1 p)) :
    (∀ j, i≤j → j<n → ∃ a : Nat, a≤1 ∧ vs[j]?=some (.nat a)) ∧ p=.empty := by
  have all : ∀ d i p, n-i=d → i≤n →
    Eval program [.tuple vs,.nat n,.nat i] vecScanBody (.case truth 1 p) →
    (∀ j, i≤j → j<n → ∃ a : Nat,a≤1 ∧ vs[j]?=some (.nat a)) ∧ p=.empty := by
    intro d
    induction d using Nat.strongRecOn with
    | ind d ih =>
      intro i p hd hi h
      have hf := truthTrueNotFalse p
      have hn0 := truthTrueNotNone p
      by_cases hl:i<n
      · have h := orderKnown h (.loc rfl) (.loc rfl) (by simp [kOrder,hl,findArm] <;> rfl)
        obtain ⟨a,b,ha,hb,hab,h⟩ := leGuard h hf hn0
        have hb' := Value.nat.inj (litInv hb)
        subst b
        have hivi:i<vs.length := by omega
        have hfield : vs[i]?=some (vs[i]'hivi) := List.getElem?_eq_getElem hivi
        have he := valUnique ha (getLocNatVal rfl rfl hfield)
        rw [←he] at hfield
        have ht := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) .nil))) (d:=vecScanDef) rfl rfl h
        obtain ⟨h',hp⟩ := ih (n-(i+1)) (by omega) (i+1) p rfl (by omega) ht
        refine ⟨?_,hp⟩
        intro j hj hjn
        by_cases heq:j=i
        · subst j; exact ⟨a,hab,hfield⟩
        · exact h' j (by omega) hjn
      · have heq:i=n := by omega
        have h := orderKnown h (.loc rfl) (.loc rfl) (by simp [kOrder,heq,findArm] <;> rfl)
        have he := litInv h
        exact ⟨by intro j h1 h2; omega,by cases he; rfl⟩
  exact all (n-i) i p rfl hi h

theorem extractNatList (vs : List Value)
    (h : ∀ j, j<vs.length → ∃ a:Nat,a≤1 ∧ vs[j]?=some (.nat a)) :
    ∃ xs : List Nat, vs=xs.map Value.nat ∧ ∀ a∈xs,a≤1 := by
  induction vs with
  | nil => exact ⟨[],rfl,by simp⟩
  | cons v vs ih =>
    obtain ⟨a,ha,hv⟩ := h 0 (by simp)
    simp at hv
    subst v
    obtain ⟨xs,he,hb⟩ := ih (by
      intro j hj; have hh := h (j+1) (by simp; omega)
      simpa using hh)
    exact ⟨a::xs,by simp [he],by intro b hb'; rcases List.mem_cons.mp hb' with rfl|hm; exact ha; exact hb b hm⟩

theorem vecInv (X : Value) (n : Nat) (p : Value)
    (h:Eval program [X,.nat n] vecBody (.case truth 1 p)) :
    ∃ xs : List Nat, X=encVec xs ∧ Good n xs ∧ p=.empty := by
  obtain ⟨a,b,ha,hb,he,h⟩ := eqGuard h (truthTrueNotFalse p) (truthTrueNotNone p)
  obtain ⟨vs,hvs,hlen⟩ := lengthNatural ha
  have hX := knownLoc hvs rfl
  subst X
  have hb' := Value.nat.inj (knownLoc hb rfl)
  subst b
  have hn:vs.length=n := by omega
  have hscan := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) (.cons .lit .nil))) (d:=vecScanDef) rfl rfl h
  obtain ⟨hall,hp⟩ := vecScanInv vs n 0 hn (by omega) p hscan
  obtain ⟨xs,he,hbits⟩ := extractNatList vs (fun j hj => hall j (by omega) (by omega))
  exact ⟨xs,by simp [encVec,he],⟨by simpa [he] using hn,hbits⟩,hp⟩

theorem matrixScanInv (vs : List Value) (m n i : Nat) (hm:vs.length=m) (hi:i≤m) (p:Value)
    (h:Eval program [.tuple vs,.nat m,.nat n,.nat i] matrixScanBody (.case truth 1 p)) :
    (∀ j, i≤j → j<m → ∃ a : List Nat, Good n a ∧ vs[j]?=some (encVec a)) ∧ p=.empty := by
  have all : ∀ d i p, m-i=d → i≤m →
    Eval program [.tuple vs,.nat m,.nat n,.nat i] matrixScanBody (.case truth 1 p) →
    (∀ j, i≤j → j<m → ∃ a : List Nat,Good n a ∧ vs[j]?=some (encVec a)) ∧ p=.empty := by
    intro d
    induction d using Nat.strongRecOn with
    | ind d ih =>
      intro i p hd hi h
      by_cases hl:i<m
      · have h := orderKnown h (.loc rfl) (.loc rfl) (by simp [kOrder,hl,findArm] <;> rfl)
        obtain ⟨payload,hv,h⟩ := guardInv h (truthTrueNotFalse p) (truthTrueNotNone p)
        have hivi:i<vs.length := by omega
        have hfield : vs[i]?=some (vs[i]'hivi) := List.getElem?_eq_getElem hivi
        have hvec := callBodyInv (.cons (getLocNatVal rfl rfl hfield) (.cons (.loc rfl) .nil)) (d:=vecDef) rfl rfl hv
        obtain ⟨a,he,ha,hp⟩ := vecInv _ n payload hvec
        subst payload
        rw [he] at hfield
        have ht := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) .nil)))) (d:=matrixScanDef) rfl rfl h
        obtain ⟨h',hp⟩ := ih (m-(i+1)) (by omega) (i+1) p rfl (by omega) ht
        refine ⟨?_,hp⟩
        intro j hj hjn
        by_cases heq:j=i
        · subst j; exact ⟨a,ha,hfield⟩
        · exact h' j (by omega) hjn
      · have heq:i=m := by omega
        have h := orderKnown h (.loc rfl) (.loc rfl) (by simp [kOrder,heq,findArm] <;> rfl)
        have he := litInv h
        exact ⟨by intro j h1 h2; omega,by cases he; rfl⟩
  exact all (m-i) i p rfl hi h

theorem extractMat (vs:List Value) (n:Nat)
    (h:∀ j,j<vs.length→∃ a:List Nat,Good n a∧vs[j]?=some (encVec a)) :
    ∃ G:List (List Nat),vs=G.map encVec ∧ ∀ a∈G,Good n a := by
  induction vs with
  | nil => exact ⟨[],rfl,by simp⟩
  | cons v vs ih =>
    obtain ⟨a,ha,hv⟩ := h 0 (by simp)
    simp at hv
    subst v
    obtain ⟨G,he,hb⟩ := ih (by
      intro j hj; have hh := h (j+1) (by simp; omega); simpa using hh)
    exact ⟨a::G,by simp [he],by intro b hb'; rcases List.mem_cons.mp hb' with rfl|hm; exact ha; exact hb b hm⟩

theorem matrixInv (X:Value) (m n:Nat) (p:Value)
    (h:Eval program [X,.nat m,.nat n] matrixBody (.case truth 1 p)) :
    ∃ G:List (List Nat), X=encMat G ∧ G.length=m ∧ (∀ r∈G,Good n r) ∧ p=.empty := by
  obtain ⟨a,b,ha,hb,he,h⟩ := eqGuard h (truthTrueNotFalse p) (truthTrueNotNone p)
  obtain ⟨vs,hvs,hlen⟩ := lengthNatural ha
  have hX := knownLoc hvs rfl
  subst X
  have hb' := Value.nat.inj (knownLoc hb rfl)
  subst b
  have hm:vs.length=m := by omega
  have hscan := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons .lit .nil)))) (d:=matrixScanDef) rfl rfl h
  obtain ⟨hall,hp⟩ := matrixScanInv vs m n 0 hm (by omega) p hscan
  obtain ⟨G,he,hbits⟩ := extractMat vs n (fun j hj => hall j (by omega) (by omega))
  exact ⟨G,by simp [encMat,he],by simpa [he] using hm,hbits,hp⟩

#print axioms vecInv
#print axioms matrixInv
end LoomE3.ShelfCode
