import ColourMain631
import ColourGraphFacts631
namespace LoomE4.Colour631
open PackedColour Colour631Graph
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false
theorem len_true (x:Value)(n:Nat):
 eq626 (lenV x) (.nat n)=true ↔ ∃ xs, x=.tuple xs ∧ xs.length=n := by
 cases x <;> simp [eq626,lenV,lengthEvent,Value.none,option]
theorem five_shape (xs:List Value)(h:xs.length=5):∃ a b c d e,xs=[a,b,c,d,e] := by
 cases xs with
 | nil => simp at h
 | cons a xs =>
   cases xs with
   | nil => simp at h
   | cons b xs =>
     cases xs with
     | nil => simp at h
     | cons c xs =>
       cases xs with
       | nil => simp at h
       | cons d xs =>
         cases xs with
         | nil => simp at h
         | cons e xs =>
           cases xs with
           | nil => exact ⟨a,b,c,d,e,rfl⟩
           | cons f xs => simp at h
theorem tail_yes (n k : Nat)(G C Q:Value):
 tailCode n k G C Q=1 ↔ rowsCode G n n=1 ∧ graphCode G n=1 ∧ coloursCode C k n=1 ∧
 colourGraphCode G C n=1 ∧ membersCode Q n k=1 ∧ cliqueGraphCode G Q k=1 := by
 unfold tailCode
 by_cases a:rowsCode G n n=1 <;> simp [a]
 by_cases b:graphCode G n=1 <;> simp [b]
 by_cases c:coloursCode C k n=1 <;> simp [c]
 by_cases d:colourGraphCode G C n=1 <;> simp [d]
 by_cases e:membersCode Q n k=1 <;> simp [e]
def RawGood (x:Value):Prop :=
 ∃ n k : Nat, ∃ gs cs qs : List Value,x=.tuple [.nat n,.nat k,.tuple gs,.tuple cs,.tuple qs] ∧
 gs.length=n ∧ cs.length=n ∧ qs.length=k ∧ k≤n ∧
 tailCode n k (.tuple gs) (.tuple cs) (.tuple qs)=1
theorem main_yes_raw (x:Value):mainCode x=1 ↔ RawGood x := by
 constructor
 · intro h
   unfold mainCode at h
   split at h
   · rename_i hlen
     obtain ⟨xs,hx,hl⟩:=(len_true x 5).1 hlen
     obtain ⟨a,b,c,d,e,hl⟩:=five_shape xs hl
     subst x;subst xs
     simp [getV,getEvent] at h
     cases a <;> cases b <;> simp at h
     rename_i n k
     split at h
     · rename_i hsh
       try simp only [Bool.and_eq_true,Bool.not_eq_true',decide_eq_false_iff_not] at hsh
       obtain ⟨⟨⟨hg,hc⟩,hq⟩,hnk⟩:=hsh
       obtain ⟨gs,rfl,hlenG⟩:=(len_true c n).1 hg
       obtain ⟨cs,rfl,hlenC⟩:=(len_true d n).1 hc
       obtain ⟨qs,rfl,hlenQ⟩:=(len_true e k).1 hq
       exact ⟨n,k,gs,cs,qs,rfl,hlenG,hlenC,hlenQ,by omega,h⟩
     · contradiction
   · simp at h
 · rintro ⟨n,k,gs,cs,qs,rfl,hg,hc,hq,hk,ht⟩
   simp [mainCode,lenV,getV,lengthEvent,getEvent,eq626,hg,hc,hq,Nat.not_lt.mpr hk,ht]
theorem returning_exact (x:Value) : (∃ σ p o, Runs program σ x p o ∧ o.result=.returned (.nat (mainCode x))) := by
 apply value_iff_run.mp
 exact main_value x
theorem every_return (x:Value) {σ p o v} (h:Runs program σ x p o)(hr:o.result=.returned v) :
 v=.nat (mainCode x) := by
 have hv:=value_of_run h hr
 change program.value 12 [x]=some v at hv
 rw [main_value] at hv
 exact Option.some.inj hv.symm
theorem adequate_exists (x:Value):∃ p, Returns program x (.nat (mainCode x)) p := by
 apply returns_of_value
 exact main_value x
theorem yes_iff_actual (x:Value):
 (∃ σ p o, Runs program σ x p o ∧ o.result=.returned (.nat 1)) ↔ RawGood x := by
 rw [←main_yes_raw]
 constructor
 · rintro ⟨σ,p,o,h,hr⟩
   have hv:=every_return x h hr
   simpa using hv.symm
 · intro h
   simpa [h] using returning_exact x
#print axioms main_yes_raw
#print axioms every_return
#print axioms adequate_exists
#print axioms yes_iff_actual
end LoomE4.Colour631
