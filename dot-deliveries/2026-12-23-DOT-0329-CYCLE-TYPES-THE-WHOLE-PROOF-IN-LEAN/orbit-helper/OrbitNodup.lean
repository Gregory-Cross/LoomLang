import OrbitDef
import ShiftPeriod
namespace Construct
theorem distinct_orbit_iter (p:List Nat) (n m x a b:Nat)
    (hp:IsPermutation n p) (hx:InRange n x) (hm:0<m) (h:cycleLen p x=m)
    (ha:a<m) (hb:b<m) (hab:a<b) : iter p a x≠iter p b x := by
  intro he
  obtain ⟨_,_,early⟩ := cycleLen_data p x m hm h
  apply early (b-a) (by omega) (by omega)
  apply iter_inj p n a _ _ hp (iter_closed p n (b-a) x hp hx) hx
  rw [← iter_add,show a+(b-a)=b by omega]
  exact he.symm
theorem orbit_nodup (p:List Nat) (n m x:Nat)
    (hp:IsPermutation n p) (hx:InRange n x) (hm:0<m) (h:cycleLen p x=m) :
    (orbitList p m x).Nodup := by
  unfold orbitList List.Nodup
  rw [List.pairwise_map]
  apply List.Pairwise.imp_of_mem (p:=List.nodup_range (n:=m))
  intro a b ha hb hne
  rcases Nat.lt_or_gt_of_ne hne with hlt|hgt
  · exact distinct_orbit_iter p n m x a b hp hx hm h (List.mem_range.mp ha) (List.mem_range.mp hb) hlt
  · exact fun e => distinct_orbit_iter p n m x b a hp hx hm h (List.mem_range.mp hb) (List.mem_range.mp ha) hgt e.symm
#print axioms distinct_orbit_iter
#print axioms orbit_nodup
end Construct
