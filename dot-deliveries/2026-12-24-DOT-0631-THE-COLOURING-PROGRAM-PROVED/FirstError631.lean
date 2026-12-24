import ColourErrors631
namespace LoomE4.Colour631
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
def colourAt (C:Value)(K i:Nat):Nat :=
 match getV C i with | .nat c=>if c<K then 1 else 4 | _=>2
def memberAt (Q:Value)(N i:Nat):Nat :=
 match getV Q i with | .nat q=>if q<N then 1 else 5 | _=>2
def scanCode (f:Nat→Nat):Nat→Nat
 | 0=>1
 | i+1=>if f i=1 then scanCode f i else f i
theorem colour_scan (C:Value)(K I:Nat):coloursCode C K I=scanCode (colourAt C K) I := by
 induction I with
 | zero=>rfl
 | succ i ih=>cases h:getV C i <;> simp [coloursCode,scanCode,colourAt,h,ih]
              rename_i c
              by_cases hc:c<K <;> simp [hc,ih]
theorem member_scan (Q:Value)(N I:Nat):membersCode Q N I=scanCode (memberAt Q N) I := by
 induction I with
 | zero=>rfl
 | succ i ih=>cases h:getV Q i <;> simp [membersCode,scanCode,memberAt,h,ih]
              rename_i c
              by_cases hc:c<N <;> simp [hc,ih]
theorem scan_first (f:Nat→Nat)(I e:Nat)(he:e≠1):
 scanCode f I=e ↔ ∃ j<I,f j=e ∧ ∀ k,k<I→j<k→f k=1 := by
 induction I with
 | zero=>simp [scanCode,Ne.symm he]
 | succ i ih=>
   unfold scanCode
   by_cases h:f i=1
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
theorem colour_first (C:Value)(K I e:Nat)(he:e≠1):
 coloursCode C K I=e ↔ ∃ j<I,colourAt C K j=e ∧ ∀ h,h<I→j<h→colourAt C K h=1 := by
 rw [colour_scan,scan_first _ _ _ he]
theorem member_first (Q:Value)(N I e:Nat)(he:e≠1):
 membersCode Q N I=e ↔ ∃ j<I,memberAt Q N j=e ∧ ∀ h,h<I→j<h→memberAt Q N h=1 := by
 rw [member_scan,scan_first _ _ _ he]
theorem colour_kind (C:Value)(K i:Nat):
 colourAt C K i=2 ↔ ¬∃ c:Nat,getV C i=.nat c := by
 cases h:getV C i <;> simp [colourAt,h]
 rename_i c
 by_cases hc:c<K <;> simp [hc]
theorem colour_bounds (C:Value)(K i:Nat):
 colourAt C K i=4 ↔ ∃ c:Nat,getV C i=.nat c ∧ K≤c := by
 cases h:getV C i <;> simp [colourAt,h]
theorem member_kind (Q:Value)(N i:Nat):
 memberAt Q N i=2 ↔ ¬∃ c:Nat,getV Q i=.nat c := by
 cases h:getV Q i <;> simp [memberAt,h]
 rename_i c
 by_cases hc:c<N <;> simp [hc]
theorem member_bounds (Q:Value)(N i:Nat):
 memberAt Q N i=5 ↔ ∃ c:Nat,getV Q i=.nat c ∧ N≤c := by
 cases h:getV Q i <;> simp [memberAt,h]
#print axioms colour_first
#print axioms member_first
#print axioms colour_kind
#print axioms colour_bounds
#print axioms member_kind
#print axioms member_bounds
end LoomE4.Colour631
