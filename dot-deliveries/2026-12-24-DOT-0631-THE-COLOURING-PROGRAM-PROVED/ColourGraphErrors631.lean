import ColourGraphFacts631
namespace LoomE4.Colour631Graph
theorem row_shape_error (G:Value)(N i:Nat):rowCode G N i=2 ↔ ¬∃ r:Nat,rowVal G i=.nat r := by
 unfold rowCode
 cases rowVal G i <;> simp [eq626,primEvent] <;> split <;> decide
theorem row_bits_error (G:Value)(N i:Nat):rowCode G N i=3 ↔ ∃ r:Nat,rowVal G i=.nat r ∧ 2^N≤r := by
 have h:=row_good G N i
 have h2:=row_shape_error G N i
 have hr:=rowCode_range G N i
 cases he:rowVal G i with
 | nat r =>
   simp [he] at h h2 ⊢
   omega
 | tuple a =>simp [he] at h2 ⊢;omega
 | case a b c=>simp [he] at h2 ⊢;omega
theorem rows_first_error (G:Value)(N I e:Nat)(he:e≠1):
 rowsCode G N I=e ↔ ∃ j<I,rowCode G N j=e ∧ ∀ k,I>k→j<k→rowCode G N k=1 := by
 induction I with
 | zero=>simp [rowsCode,Ne.symm he]
 | succ i ih=>
   unfold rowsCode
   by_cases h:rowCode G N i=1
   · simp only [h,ite_true]
     rw [ih]
     constructor
     · rintro ⟨j,hj,hc,hall⟩
       refine ⟨j,by omega,hc,?_⟩
       intro k hk hjk
       by_cases hk':k=i
       · simpa [hk'] using h
       · exact hall k (by omega) hjk
     · rintro ⟨j,hj,hc,hall⟩
       have hj':j<i:=by
         by_cases hh:j=i
         · subst j;exact (he (hc.symm.trans h)).elim
         · omega
       exact ⟨j,hj',hc,fun k hk hjk=>hall k (by omega) hjk⟩
   · simp only [h,ite_false]
     constructor
     · intro hc;exact ⟨i,by omega,hc,by intro k hk hik;omega⟩
     · rintro ⟨j,hj,hc,hall⟩
       have hj':j=i:=by
         by_cases hh:j=i
         · exact hh
         · exact (h (hall i (by omega) (by omega))).elim
       simpa [hj'] using hc
#print axioms row_shape_error
#print axioms row_bits_error
#print axioms rows_first_error
end LoomE4.Colour631Graph
