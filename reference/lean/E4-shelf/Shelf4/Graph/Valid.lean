import Shelf4.Graph.Threshold
namespace RamseyMath
theorem graph_fin (n:Nat)(rs:List Nat):
 Graph n rs ↔ rs.length=n ∧ ∀ i:Fin n,read rs i<2^n ∧ adj rs i i=false ∧ ∀ j:Fin n,adj rs i j=adj rs j i := by
 constructor
 · rintro ⟨hl,h⟩
   refine ⟨hl,fun i=>?_⟩
   obtain ⟨h1,h2,h3⟩:=h i i.isLt
   exact ⟨h1,h2,fun j=>h3 j j.isLt⟩
 · rintro ⟨hl,h⟩
   refine ⟨hl,fun i hi=>?_⟩
   obtain ⟨h1,h2,h3⟩:=h ⟨i,hi⟩
   exact ⟨h1,h2,fun j hj=>h3 ⟨j,hj⟩⟩
end RamseyMath
