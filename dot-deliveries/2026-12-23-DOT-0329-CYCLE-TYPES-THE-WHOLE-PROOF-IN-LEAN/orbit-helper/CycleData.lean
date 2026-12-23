import FindProps
namespace Construct
theorem cycleLen_data (p:List Nat) (x m:Nat)
    (hm:0<m) (h:cycleLen p x=m) :
    m≤p.length ∧ iter p m x=x ∧ ∀ k,0<k → k<m → iter p k x≠x := by
  unfold cycleLen at h
  rw [List.range_eq_range',← List.range'_succ_left] at h
  cases e : (List.range' 1 p.length).find? (fun k=>iter p k x == x) with
  | none => rw [e] at h; simp at h; omega
  | some z =>
    rw [e] at h
    change z=m at h
    subst z
    obtain ⟨_,hl,hh,he⟩ := range_find_props _ _ _ _ e
    refine ⟨by omega,beq_iff_eq.mp hh,?_⟩
    intro k hk hkm
    exact beq_eq_false_iff_ne.mp (he k (by omega) hkm)

#print axioms cycleLen_data
end Construct
