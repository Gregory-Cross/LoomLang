import OrbitMinimum
import OrbitValid
import OrbitRep
import OrbitReverse
import OrbitTransfer
namespace Construct
theorem orbit_cover (p:List Nat) (n m x:Nat) (hp:IsPermutation n p) (hx:InRange n x)
    (hm:0<m) (h:cycleLen p x=m) :
    ∃ y,InRange n y ∧ cycleLen p y=m ∧ isCycleRep p y=true ∧ x∈orbitList p m y := by
  obtain ⟨y,hy,hmin⟩:=orbit_has_min p m x hm
  obtain ⟨hyRange,hyLen⟩:=orbit_valid p n m x y hp hx hm h hy
  have hhit:iter p m x=x := (cycleLen_data p x m hm h).2.1
  refine ⟨y,hyRange,hyLen,?_,orbit_reverse p m x y hm hhit hy⟩
  apply (rep_iff_orbit_min p m y hm hyLen).mpr
  intro z hz
  exact hmin z (orbit_transfer p m x y z hm hhit hy hz)
#print axioms orbit_cover
end Construct
