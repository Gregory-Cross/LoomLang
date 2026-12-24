import ColourPrefix631
import ColourGraphFacts631
import ColourMath
namespace LoomE4.Colour631
open Colour631Graph (graphVal bit row_get edge_bit)
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
theorem get_nat (xs:List Nat)(i:Nat)(hi:i<xs.length):getV (graphVal xs) i=.nat (xs.getD i 0) := row_get xs i hi
theorem ed_nat (rs:List Nat)(i j:Nat)(hi:i<rs.length):ed (graphVal rs) i j=.nat (if bit rs i j then 1 else 0) := edge_bit rs i j hi
theorem rawEd_nat (rs:List Nat)(i j:Nat)(hi:i<rs.length):rawEd (graphVal rs) (.nat i) (.nat j)=.nat (if bit rs i j then 1 else 0) := edge_bit rs i j hi
theorem mem_iff_getD (xs:List Nat)(x:Nat):x∈xs ↔ ∃ i<xs.length,xs.getD i 0=x := by
 rw [List.mem_iff_getElem]
 constructor
 · rintro ⟨i,hi,he⟩
   exact ⟨i,hi,by simpa [List.getD_eq_getElem?_getD,List.getElem?_eq_getElem hi]⟩
 · rintro ⟨i,hi,he⟩
   exact ⟨i,hi,by simpa [List.getD_eq_getElem?_getD,List.getElem?_eq_getElem hi] using he⟩
theorem colours_typed (cs:List Nat)(k n:Nat)(hc:cs.length=n):
 coloursCode (graphVal cs) k n=1 ↔ ∀ c∈cs,c<k := by
 rw [colours_success]
 constructor
 · intro hh c hm
   obtain ⟨i,hi,he⟩:=(mem_iff_getD cs c).1 hm
   obtain ⟨r,hr,hrk⟩:=hh i (by omega)
   rw [get_nat cs i hi,he] at hr
   cases hr;exact hrk
 · intro hh i hi
   have hi':i<cs.length:=by omega
   exact ⟨cs.getD i 0,get_nat cs i hi',hh _ ((mem_iff_getD cs _).2 ⟨i,hi',rfl⟩)⟩
theorem members_typed (qs:List Nat)(n k:Nat)(hq:qs.length=k):
 membersCode (graphVal qs) n k=1 ↔ ∀ q∈qs,q<n := by
 rw [members_success]
 constructor
 · intro hh q hm
   obtain ⟨i,hi,he⟩:=(mem_iff_getD qs q).1 hm
   obtain ⟨r,hr,hrn⟩:=hh i (by omega)
   rw [get_nat qs i hi,he] at hr
   cases hr;exact hrn
 · intro hh i hi
   have hi':i<qs.length:=by omega
   exact ⟨qs.getD i 0,get_nat qs i hi',hh _ ((mem_iff_getD qs _).2 ⟨i,hi',rfl⟩)⟩
theorem colourGraph_typed (rs cs:List Nat)(n:Nat)(hr:rs.length=n)(hc:cs.length=n)
 (hd:∀ i<n,bit rs i i=false)(hs:∀ i j,i<n→j<n→bit rs i j=bit rs j i):
 colourGraphCode (graphVal rs) (graphVal cs) n=1 ↔
 ∀ i j,i<n→j<n→bit rs i j=true→cs.getD i 0≠cs.getD j 0 := by
 rw [colourGraph_success]
 have aux : ∀ i j, i<n→j<n→ (
   (eq626 (ed (graphVal rs) i j) (.nat 0)=true ∨ eq626 (getV (graphVal cs) i) (getV (graphVal cs) j)=false) ↔
    (bit rs i j=true→cs.getD i 0≠cs.getD j 0)) := by
   intro i j hi hj
   rw [ed_nat rs i j (by omega),get_nat cs i (by omega),get_nat cs j (by omega)]
   cases he:bit rs i j <;> simp [he,eq_nat]
 constructor
 · intro hh i j hi hj he
   by_cases h:i=j
   · subst j;have :=hd i hi;rw [he] at this;contradiction
   · by_cases hlt:j<i
     · exact (aux i j hi hj).1 (hh i hi j hlt) he
     · have hji:bit rs j i=true:=by rw [hs j i hj hi,he]
       exact Ne.symm ((aux j i hj hi).1 (hh j hj i (by omega)) hji)
 · intro hh i hi j hj
   exact (aux i j hi (by omega)).2 (hh i j hi (by omega))
theorem cliqueGraph_typed (rs qs:List Nat)(n k:Nat)(hr:rs.length=n)(hq:qs.length=k)(hm:∀ q∈qs,q<n):
 cliqueGraphCode (graphVal rs) (graphVal qs) k=1 ↔ qs.Pairwise (fun i j=>i<j∧bit rs i j=true) := by
 rw [cliqueGraph_success,List.pairwise_iff_getElem]
 have aux : ∀ i j,i<qs.length→j<qs.length→ (
   (lt626 (getV (graphVal qs) j) (getV (graphVal qs) i)=true ∧
    eq626 (rawEd (graphVal rs) (getV (graphVal qs) j) (getV (graphVal qs) i)) (.nat 1)=true) ↔
   (qs.getD j 0 < qs.getD i 0 ∧ bit rs (qs.getD j 0) (qs.getD i 0)=true)) := by
   intro i j hi hj
   have hrow:qs.getD j 0<rs.length:=by rw [hr];exact hm _ ((mem_iff_getD qs _).2 ⟨j,hj,rfl⟩)
   rw [get_nat qs i hi,get_nat qs j hj,rawEd_nat rs _ _ hrow]
   cases he:bit rs (qs.getD j 0) (qs.getD i 0) <;> simp [he,eq_nat,lt_nat]
 constructor
 · intro hh j i hj hi hji
   have h:=(aux i j hi hj).1 (hh i (by omega) j hji)
   simpa [List.getD_eq_getElem?_getD,List.getElem?_eq_getElem hi,List.getElem?_eq_getElem hj] using h
 · intro hh i hi j hj
   have hi':i<qs.length:=by omega
   have hj':j<qs.length:=by omega
   apply (aux i j hi' hj').2
   simpa [List.getD_eq_getElem?_getD,List.getElem?_eq_getElem hi',List.getElem?_eq_getElem hj'] using hh j i hj' hi' hj
#print axioms colours_typed
#print axioms members_typed
#print axioms colourGraph_typed
#print axioms cliqueGraph_typed
end LoomE4.Colour631
