namespace Generated
-- The identity bridge is valid for every Value, while q_order_eq is a real rule.
theorem bridge_identity (v : Value) : program.value 50 [v] = some v := by
  rw [f_bridge_value]
  rfl

theorem order_eq (n : Nat) : program.value 51 [orderOf n n] = some (.nat 1) := by
  rw [q_order_eq_value]
  have h : orderOf n n = .case order 1 .empty := by simp [orderOf]
  rw [h]
  rfl

theorem isnat_natural (n : Nat) : program.value 9 [.nat n] = some (.nat 1) := by
  rw [q_isnat_value]
  simp [body_q_isnat, ev, evs]
  rw [q_nat_eq_value]
  simp [body_q_nat_eq, ev, evs, primEvent]
  exact order_eq n

#print axioms bridge_identity
#print axioms order_eq
#print axioms isnat_natural
end Generated
