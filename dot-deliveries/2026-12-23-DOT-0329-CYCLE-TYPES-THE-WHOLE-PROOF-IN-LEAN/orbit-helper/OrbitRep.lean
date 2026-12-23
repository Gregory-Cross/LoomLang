import OrbitDef
import CycleData
import ModuloPeriod
namespace Construct
theorem rep_iff_orbit_min (p:List Nat) (m x:Nat)
    (hm:0<m) (h:cycleLen p x=m) :
    isCycleRep p x=true ↔ ∀ z,z∈orbitList p m x→x≤z := by
  obtain ⟨hl,hit,_⟩:=cycleLen_data p x m hm h
  unfold isCycleRep
  rw [List.all_eq_true]
  constructor
  · intro hh z hz
    obtain ⟨k,hk,rfl⟩ := (orbit_mem _ _ _ _).mp hz
    exact of_decide_eq_true (hh k (List.mem_range.mpr (by omega)))
  · intro hh k hk
    apply decide_eq_true
    rw [iter_mod_period p m k x hit]
    exact hh _ ((orbit_mem _ _ _ _).mpr ⟨k%m,Nat.mod_lt _ hm,rfl⟩)
#print axioms rep_iff_orbit_min
end Construct
