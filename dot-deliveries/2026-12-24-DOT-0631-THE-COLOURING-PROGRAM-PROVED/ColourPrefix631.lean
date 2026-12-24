import ColourLoops631
namespace LoomE4.Colour631
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
theorem prefix_succ {P:Nat→Prop} (i:Nat) : (∀ j,j<i+1→P j) ↔ P i ∧ ∀ j,j<i→P j := by
 constructor
 · intro h; exact ⟨h i (by omega),fun j hj=>h j (by omega)⟩
 · rintro ⟨ht,hp⟩ j hj
   by_cases he:j=i
   · simpa [he] using ht
   · exact hp j (by omega)
theorem colours_success (C:Value)(K I:Nat):
 coloursCode C K I=1 ↔ ∀ i,i<I→∃ c,getV C i=.nat c ∧ c<K := by
 induction I with
 | zero=>simp [coloursCode]
 | succ i ih=>
   rw [prefix_succ]
   simp only [coloursCode]
   cases h:getV C i <;> simp [h,ih]
   rename_i c
   by_cases hc:c<K <;> simp [hc,ih]
theorem members_success (Q:Value)(N I:Nat):
 membersCode Q N I=1 ↔ ∀ i,i<I→∃ c,getV Q i=.nat c ∧ c<N := by
 induction I with
 | zero=>simp [membersCode]
 | succ i ih=>
   rw [prefix_succ]
   simp only [membersCode]
   cases h:getV Q i <;> simp [h,ih]
   rename_i c
   by_cases hc:c<N <;> simp [hc,ih]
theorem edges_success (G C:Value)(I J:Nat):
 edgesCode G C I J=1 ↔ ∀ j,j<J→ (eq626 (ed G I j) (.nat 0)=true ∨ eq626 (getV C I) (getV C j)=false) := by
 induction J with
 | zero=>simp [edgesCode]
 | succ j ih=>
   rw [prefix_succ]
   simp only [edgesCode]
   by_cases ha:eq626 (ed G I j) (.nat 0)=true <;> by_cases hb:eq626 (getV C I) (getV C j)=true <;> simp [ha,hb,ih]
theorem colourGraph_success (G C:Value)(I:Nat):
 colourGraphCode G C I=1 ↔ ∀ i,i<I→ ∀ j,j<i→ (eq626 (ed G i j) (.nat 0)=true ∨ eq626 (getV C i) (getV C j)=false) := by
 induction I with
 | zero=>simp [colourGraphCode]
 | succ i ih=>
   rw [prefix_succ]
   simp only [colourGraphCode]
   by_cases h:edgesCode G C i i=1
   · simp [h,ih,← edges_success]
   · simp [h,← edges_success]
theorem pairs_success (G Q:Value)(I J:Nat):
 pairsCode G Q I J=1 ↔ ∀ j,j<J→lt626 (getV Q j) (getV Q I)=true ∧ eq626 (rawEd G (getV Q j) (getV Q I)) (.nat 1)=true := by
 induction J with
 | zero=>simp [pairsCode]
 | succ j ih=>
   rw [prefix_succ]
   simp only [pairsCode]
   by_cases ha:lt626 (getV Q j) (getV Q I)=true <;> by_cases hb:eq626 (rawEd G (getV Q j) (getV Q I)) (.nat 1)=true <;> simp [ha,hb,ih]
theorem cliqueGraph_success (G Q:Value)(I:Nat):
 cliqueGraphCode G Q I=1 ↔ ∀ i,i<I→∀ j,j<i→lt626 (getV Q j) (getV Q i)=true ∧ eq626 (rawEd G (getV Q j) (getV Q i)) (.nat 1)=true := by
 induction I with
 | zero=>simp [cliqueGraphCode]
 | succ i ih=>
   rw [prefix_succ]
   simp only [cliqueGraphCode]
   by_cases h:pairsCode G Q i i=1
   · simp [h,ih,← pairs_success]
   · simp [h,← pairs_success]
#print axioms colours_success
#print axioms members_success
#print axioms edges_success
#print axioms colourGraph_success
#print axioms pairs_success
#print axioms cliqueGraph_success
end LoomE4.Colour631
