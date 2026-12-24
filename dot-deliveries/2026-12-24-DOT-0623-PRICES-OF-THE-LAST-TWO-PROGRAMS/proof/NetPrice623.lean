import CostRun623
import Shelf4.Network.Answered
namespace LoomE4.Network
set_option linter.unusedSimpArgs false
open Price623
theorem typed_has_price (n:Nat)(cs:List Cmp)(hv:valid n cs):∃ v p,Returns program (question n cs) v p := by
 obtain ⟨v,p,h,_⟩:=typed_returns n cs hv
 exact ⟨v,p,h⟩
def price (n:Nat)(cs:List Cmp)(hv:valid n cs):Pair :=
 (Price623.exact program (question n cs) (typed_has_price n cs hv)).2
theorem exact_typed (n:Nat)(cs:List Cmp)(hv:valid n cs):
 ∃ v,Returns program (question n cs) v (price n cs hv) :=
 exact_returns _ _ _
theorem typed_meaning_and_price (n:Nat)(cs:List Cmp)(hv:valid n cs):
 ∃ o,Returns program (question n cs) o (price n cs hv) ∧
 ((o=yes ∧ (∀ xs:List Nat,xs.length=n→List.Perm (run cs xs) xs ∧ List.Pairwise (fun a b=>a≤b) (run cs xs))) ∨
 (∃ j,o=no j ∧ j<2^n ∧ (inputBits n j).length=n ∧ binary (inputBits n j) ∧ ¬SortedN (run cs (inputBits n j)))) := by
 obtain ⟨o,p,hp,hm⟩:=typed_returns n cs hv
 have he:=exact_eq program (question n cs) (typed_has_price n cs hv) o p hp
 refine ⟨o,?_,hm⟩
 unfold price;rw [he];exact hp
-- Totality of raw validator, including malformed comparator entries.
theorem validate_any (n:Nat)(vs:List Value)(i:Nat)(hi:i≤vs.length):
 ∃ b:Nat,b≤1 ∧ program.value 10 [.nat n,.tuple vs,.nat vs.length,.nat i]=some (.nat b) := by
 body_raw val_valid body_valid
 by_cases h:i=vs.length
 · simp [ebit_nat,h]
 · have hlt:i<vs.length:=by omega
   simp only [ebit_nat,h,ite_false,Nat.reduceEqDiff,get_inside_nat vs i hlt]
   split
   · split
     · split
       · exact validate_any n vs (i+1) (by omega)
       · exact ⟨0,by decide,rfl⟩
     · exact ⟨0,by decide,rfl⟩
   · exact ⟨0,by decide,rfl⟩
termination_by vs.length-i
decreasing_by omega
theorem every_value (x:Value): ∃ v,program.value 16 [x]=some v := by
 body_raw val_check body_check
 cases x with
 | nat n=>exact ⟨invalid,by rfl⟩
 | case c j p=>exact ⟨invalid,by rfl⟩
 | tuple vs=>
   have hlen : (lengthEvent (.tuple vs)).2=.nat vs.length:=rfl
   simp only [hlen,ebit_nat]
   by_cases h:vs.length=2
   · obtain ⟨a,b,rfl⟩:∃ a b,vs=[a,b] := by
       rcases vs with _|⟨a,_|⟨b,_|⟨c,rest⟩⟩⟩ <;> simp at h ⊢
     simp only [h,ite_true,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ]
     cases a with
     | tuple as=>exact ⟨invalid,rfl⟩
     | case c j p=>exact ⟨invalid,by simp [ebit,lengthEvent,Value.none,invalid]⟩
     | nat n=>
       cases b with
       | nat m=>exact ⟨invalid,by simp [ebit,lengthEvent,Value.none,invalid]⟩
       | case c j p=>exact ⟨invalid,by simp [ebit,lengthEvent,Value.none,invalid]⟩
       | tuple cs=>
         have hh:=validate_any n cs 0 (Nat.zero_le _)
         obtain ⟨z,hz,hv⟩:=hh
         have hcl : (lengthEvent (.tuple cs)).2=.nat cs.length:=rfl
         simp only [hcl,ebit_nat,ite_true,hv,Option.bind_some,guard_nat]
         by_cases hz1:z=1
         · subst z
           obtain ⟨net,hnet,hsize,hvalid⟩:=valid_extract n cs hv
           have he:=typed_returns n net hvalid
           obtain ⟨v,p,hr,_⟩:=he
           have hvalue:program.value 16 [question n net]=some v:=by
             obtain ⟨o,h,_,hgood,_⟩:=hr p
             exact value_of_run h (hgood ⟨Nat.le_refl _,Nat.le_refl _⟩).1
           rw [check_valid_eq n net hvalid] at hvalue
           exact ⟨v,by simpa [hnet,hsize] using hvalue⟩
         · exact ⟨invalid,by simp [hz1,invalid]⟩
   · exact ⟨invalid,by simp [h,invalid]⟩
theorem raw_has_price (x:Value):∃ v p,Returns program x v p := by
 obtain ⟨v,h⟩:=every_value x
 obtain ⟨p,hp⟩:=returns_of_value h
 exact ⟨v,p,hp⟩
def rawExact (x:Value):End×Pair := Price623.exact program x (raw_has_price x)
def rawPrice (x:Value):Pair := (rawExact x).2
theorem raw_exact (x:Value):∃ v, (rawExact x).1=.returned v ∧ Returns program x v (rawPrice x) := by
 obtain ⟨v,p,hp⟩:=raw_has_price x
 have he:=exact_eq program x (raw_has_price x) v p hp
 exact ⟨v,by unfold rawExact;rw [he],by unfold rawPrice rawExact;rw [he];exact hp⟩
theorem raw_returns (x:Value):∃ v,Returns program x v (rawPrice x) := exact_returns _ _ _
#print axioms exact_typed
#print axioms typed_meaning_and_price
#print axioms validate_any
#print axioms every_value
#print axioms raw_returns
#print axioms raw_exact
end LoomE4.Network
