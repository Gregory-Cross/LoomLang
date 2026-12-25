import CompleteSource674
import Cover674
namespace LoomE3.ShelfCode

/-- Every true least-distance claim on a binary rectangular matrix has a
canonical plain certificate and an existential adequate exact logical pair.
The row count is exponential; no assertion of polynomial certificate length. -/
theorem complete674 {n G d} (hG:∀ r∈G,Binary n r) (h:Least n G d) :
    ∃ c w p, Binary G.length c ∧ Binary n w ∧
      (lower674 n G G.length).length=2^G.length ∧
      (∀ r∈lower674 n G G.length,Binary n r) ∧
      (∀ S, word n G S∈lower674 n G G.length) ∧
      Returns program (question n G d (rows [c,w]) (rows (lower674 n G G.length))) yes p := by
  obtain ⟨c,w,hc,hw,hv⟩:=check_complete674 hG h
  have hv' : program.value program.entry [question n G d (rows [c,w]) (rows (lower674 n G G.length))] = some yes := hv
  obtain ⟨p,hp⟩:=returns_of_value hv'
  exact ⟨c,w,p,hc,hw,lower674_length _ _ _,lower674_binary _ _ _,lower674_full_word _ _,hp⟩

#print axioms complete674
end LoomE3.ShelfCode
