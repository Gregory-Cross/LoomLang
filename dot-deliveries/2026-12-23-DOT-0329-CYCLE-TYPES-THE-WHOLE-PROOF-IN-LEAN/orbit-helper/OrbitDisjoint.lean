import OrbitRep
import OrbitReverse
import OrbitTransfer
namespace Construct
theorem rep_orbits_disjoint (p:List Nat) (m x y z:Nat) (hm:0<m)
    (hx:cycleLen p x=m) (hy:cycleLen p y=m)
    (hrx:isCycleRep p x=true) (hry:isCycleRep p y=true)
    (hzx:z∈orbitList p m x) (hzy:z∈orbitList p m y):x=y := by
  have hxhit:iter p m x=x := (cycleLen_data p x m hm hx).2.1
  have hyhit:iter p m y=y := (cycleLen_data p y m hm hy).2.1
  have hxz:=orbit_reverse p m x z hm hxhit hzx
  have hyz:=orbit_reverse p m y z hm hyhit hzy
  have hyx:=orbit_transfer p m x z y hm hxhit hzx hyz
  have hxy:=orbit_transfer p m y z x hm hyhit hzy hxz
  exact Nat.le_antisymm ((rep_iff_orbit_min p m x hm hx).mp hrx y hyx)
    ((rep_iff_orbit_min p m y hm hy).mp hry x hxy)
#print axioms rep_orbits_disjoint
end Construct
