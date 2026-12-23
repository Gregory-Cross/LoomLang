import OrbitBasics
namespace Construct
theorem orbit_has_min (p:List Nat) (m x:Nat) (hm:0<m) :
    ∃ y,y∈orbitList p m x ∧ ∀ z,z∈orbitList p m x→y≤z := by
  cases e:(orbitList p m x).min? with
  | none =>
    have h := List.min?_eq_none_iff.mp e
    have hs:=orbit_self p m x hm
    rw [h] at hs; simp at hs
  | some y =>
    refine ⟨y,?_⟩
    apply (List.min?_eq_some_iff Nat.le_refl (fun a b => ?_) (fun _ _ _=>Nat.le_min)).mp e
    by_cases hab:a≤b
    · exact Or.inl (Nat.min_eq_left hab)
    · exact Or.inr (Nat.min_eq_right (by omega))
#print axioms orbit_has_min
end Construct
