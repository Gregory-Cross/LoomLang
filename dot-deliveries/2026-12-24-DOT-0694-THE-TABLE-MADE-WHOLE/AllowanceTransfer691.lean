import LoomE4.Edition3.Same
namespace LoomE4.Edition3
theorem total_up691 (t : List Event) : LoomE4.total (t.map Event.up) = total t := by
  induction t with
  | nil => rfl
  | cons e t ih =>
    simp only [List.map_cons,LoomE4.total,total,ih,Event.up]

/-- A sufficient ordinary allowance for the unchanged old expression graph
    remains sufficient for the exact lifted graph, with the same paid pair. -/
theorem funded_up691 (P : Program) (x : LoomE4.Value) (v : LoomE4.Value)
    (k p : LoomE4.Pair)
    (h : ∃ o, Runs P none x k o ∧ o.result = .returned v ∧ total o.trace = p) :
    ∃ o, LoomE4.Runs P.up none x k o ∧ o.result = .returned v ∧ LoomE4.total o.trace = p := by
  obtain ⟨o, hr, hv, hp⟩ := h
  refine ⟨o.up, (same_run P none x k o).2 hr, ?_, ?_⟩
  · change o.result.up = .returned v
    rw [hv]
    rfl
  · change LoomE4.total (o.trace.map Event.up) = p
    rw [total_up691,hp]

theorem all_funded_up691 (P : Program) (x : LoomE4.Value) (v : LoomE4.Value)
    (k p : LoomE4.Pair)
    (h : ∀ o, Runs P none x k o → o.result = .returned v ∧ total o.trace = p) :
    ∀ o, LoomE4.Runs P.up none x k o → o.result = .returned v ∧ LoomE4.total o.trace = p := by
  intro o ho
  obtain ⟨o₀,hr,rfl⟩ := (same_runs P none x k o).1 ho
  obtain ⟨hv,hp⟩ := h o₀ hr
  constructor
  · change o₀.result.up = .returned v
    rw [hv]
    rfl
  · change LoomE4.total (o₀.trace.map Event.up) = p
    rw [total_up691,hp]
end LoomE4.Edition3
#print axioms LoomE4.Edition3.funded_up691
#print axioms LoomE4.Edition3.all_funded_up691
