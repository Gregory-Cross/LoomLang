import ColourWhole631
import ColourGraphFacts631
namespace LoomE4.Colour631
open PackedColour Colour631Graph
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false
theorem cRange (C:Value)(K I:Nat):coloursCode C K I=1 ∨ coloursCode C K I=2 ∨ coloursCode C K I=4 := by
 induction I with
 | zero=>simp [coloursCode]
 | succ i ih=>
   cases he:getV C i <;> simp [coloursCode,he]
   rename_i c
   by_cases h:c<K <;> simp [h,ih]
theorem mRange (Q:Value)(N I:Nat):membersCode Q N I=1 ∨ membersCode Q N I=2 ∨ membersCode Q N I=5 := by
 induction I with
 | zero=>simp [membersCode]
 | succ i ih=>
   cases he:getV Q i <;> simp [membersCode,he]
   rename_i c
   by_cases h:c<N <;> simp [h,ih]
theorem eRange (G C:Value)(I J:Nat):edgesCode G C I J=1 ∨ edgesCode G C I J=4 := by
 induction J with
 | zero=>simp [edgesCode]
 | succ j ih=>unfold edgesCode;split <;> simp_all
theorem cgRange (G C:Value)(I:Nat):colourGraphCode G C I=1 ∨ colourGraphCode G C I=4 := by
 induction I with
 | zero=>simp [colourGraphCode]
 | succ i ih=>
   simp only [colourGraphCode]
   by_cases h:edgesCode G C i i=1
   · simp [h,ih]
   · simp [h,(eRange G C i i).resolve_left h]
theorem pRange (G Q:Value)(I J:Nat):pairsCode G Q I J=1 ∨ pairsCode G Q I J=5 := by
 induction J with
 | zero=>simp [pairsCode]
 | succ j ih=>unfold pairsCode;split <;> simp_all
theorem qgRange (G Q:Value)(I:Nat):cliqueGraphCode G Q I=1 ∨ cliqueGraphCode G Q I=5 := by
 induction I with
 | zero=>simp [cliqueGraphCode]
 | succ i ih=>
   simp only [cliqueGraphCode]
   by_cases h:pairsCode G Q i i=1
   · simp [h,ih]
   · simp [h,(pRange G Q i i).resolve_left h]
theorem tail_range (n k:Nat)(G C Q:Value):
 tailCode n k G C Q=1 ∨ tailCode n k G C Q=2 ∨ tailCode n k G C Q=3 ∨ tailCode n k G C Q=4 ∨ tailCode n k G C Q=5 := by
 simp only [tailCode]
 rcases rows_range G n n with h|h|h <;> simp [h]
 rcases graph_range G n with h|h <;> simp [h]
 rcases cRange C k n with h|h|h <;> simp [h]
 rcases cgRange G C n with h|h <;> simp [h]
 rcases mRange Q n k with h|h|h <;> simp [h]
 rcases qgRange G Q k with h|h <;> simp [h]
theorem main_range (x:Value):mainCode x=1 ∨ mainCode x=2 ∨ mainCode x=3 ∨ mainCode x=4 ∨ mainCode x=5 := by
 unfold mainCode
 split
 · split
   · dsimp
     split
     · exact tail_range _ _ _ _ _
     · simp
   · simp
 · simp
theorem actual_code (x:Value)(e:Nat):
 (∃ σ p o, Runs program σ x p o ∧ o.result=.returned (.nat e)) ↔ mainCode x=e := by
 constructor
 · rintro ⟨σ,p,o,h,hr⟩
   have hv:=every_return x h hr
   simpa using hv.symm
 · intro he
   simpa [he] using returning_exact x
theorem tail_graph_error (n k:Nat)(G C Q:Value) :
 tailCode n k G C Q=3 ↔ rowsCode G n n=3 ∨ rowsCode G n n=1 ∧ graphCode G n=3 := by
 simp only [tailCode]
 rcases rows_range G n n with h|h|h <;> simp [h]
 rcases graph_range G n with h|h <;> simp [h]
 rcases cRange C k n with h|h|h <;> simp [h]
 rcases cgRange G C n with h|h <;> simp [h]
 rcases mRange Q n k with h|h|h <;> simp [h]
 rcases qgRange G Q k with h|h <;> simp [h]
theorem tail_colour_error (n k:Nat)(G C Q:Value) :
 tailCode n k G C Q=4 ↔ rowsCode G n n=1 ∧ graphCode G n=1 ∧
 (coloursCode C k n=4 ∨ coloursCode C k n=1 ∧ colourGraphCode G C n=4) := by
 simp only [tailCode]
 rcases rows_range G n n with h|h|h <;> simp [h]
 rcases graph_range G n with h|h <;> simp [h]
 rcases cRange C k n with h|h|h <;> simp [h]
 rcases cgRange G C n with h|h <;> simp [h]
 rcases mRange Q n k with h|h|h <;> simp [h]
 rcases qgRange G Q k with h|h <;> simp [h]
theorem tail_clique_error (n k:Nat)(G C Q:Value):
 tailCode n k G C Q=5 ↔ rowsCode G n n=1 ∧ graphCode G n=1 ∧
 coloursCode C k n=1 ∧ colourGraphCode G C n=1 ∧
 (membersCode Q n k=5 ∨ membersCode Q n k=1 ∧ cliqueGraphCode G Q k=5) := by
 simp only [tailCode]
 rcases rows_range G n n with h|h|h <;> simp [h]
 rcases graph_range G n with h|h <;> simp [h]
 rcases cRange C k n with h|h|h <;> simp [h]
 rcases cgRange G C n with h|h <;> simp [h]
 rcases mRange Q n k with h|h|h <;> simp [h]
theorem tail_shape_error (n k:Nat)(G C Q:Value):
 tailCode n k G C Q=2 ↔ rowsCode G n n=2 ∨ (rowsCode G n n=1 ∧ graphCode G n=1 ∧
 (coloursCode C k n=2 ∨ coloursCode C k n=1 ∧ colourGraphCode G C n=1 ∧ membersCode Q n k=2)) := by
 simp only [tailCode]
 rcases rows_range G n n with h|h|h <;> simp [h]
 rcases graph_range G n with h|h <;> simp [h]
 rcases cRange C k n with h|h|h <;> simp [h]
 rcases cgRange G C n with h|h <;> simp [h]
 rcases mRange Q n k with h|h|h <;> simp [h]
 rcases qgRange G Q k with h|h <;> simp [h]
#print axioms main_range
#print axioms actual_code
#print axioms tail_graph_error
#print axioms tail_colour_error
#print axioms tail_clique_error
#print axioms tail_shape_error
end LoomE4.Colour631
