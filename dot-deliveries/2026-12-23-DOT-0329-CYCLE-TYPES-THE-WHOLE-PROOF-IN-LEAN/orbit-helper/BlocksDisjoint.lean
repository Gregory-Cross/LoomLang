import RepsMem
import RepsNodup
import OrbitDisjoint
namespace Construct
theorem blocks_disjoint (n:Nat) (p:List Nat) (m:Nat) (hm:0<m) :
    (periodReps n p m).Pairwise (fun a b=>∀ x∈orbitList p m a,∀ y∈orbitList p m b,x≠y) := by
  apply List.Pairwise.imp_of_mem (p:=periodReps_nodup n p m)
  intro a b ha hb hab x hx y hy e
  subst y
  obtain ⟨_,hal,har⟩:=(periodReps_mem n p m a).mp ha
  obtain ⟨_,hbl,hbr⟩:=(periodReps_mem n p m b).mp hb
  exact hab (rep_orbits_disjoint p m a b x hm hal hbl har hbr hx hy)
#print axioms blocks_disjoint
end Construct
