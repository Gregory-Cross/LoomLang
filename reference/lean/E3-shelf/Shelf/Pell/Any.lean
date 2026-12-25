import Shelf.Pell.Least
/-
Program 10 on any input at all: exactly which inputs get the yes. That the input has the documented form is a conclusion here.
-/
namespace LoomE3.ShelfPell
open Shelf10 Pell Pell501
set_option maxRecDepth 100000
set_option maxHeartbeats 3000000

/-- The entry on anything else. -/
theorem main_bad (v : Value) (h : ∀ d x y mode a0 rs, v ≠ .tuple [.nat d, .nat x, .nat y, .nat mode, .nat a0, .tuple rs]) :
    shelf.value 6 [v] = some no := by
  rw [value_plain (d := mainDef) rfl rfl]
  read10
  simp only [eqtag_value, isnat_value, Option.bind_some, test_nat, tag_eq]
  iterate 6 refine ite_eq_right_iff.2 fun _ => ?_
  rename_i h6 hd hx hy hm ha
  cases v with
  | tuple vs =>
    obtain ⟨d, x, y, m, a, w, rfl⟩ : ∃ d x y m a w, vs = [d, x, y, m, a, w] := by
      rcases vs with _ | ⟨_, _ | ⟨_, _ | ⟨_, _ | ⟨_, _ | ⟨_, _ | ⟨_, _ | ⟨_, vs⟩⟩⟩⟩⟩⟩⟩ <;> simp [lengthEvent] at h6 ⊢
    cases d <;> first | (simp [getEvent] at hd; done) | skip
    cases x <;> first | (simp [getEvent] at hx; done) | skip
    cases y <;> first | (simp [getEvent] at hy; done) | skip
    cases m <;> first | (simp [getEvent] at hm; done) | skip
    cases a <;> first | (simp [getEvent] at ha; done) | skip
    cases w with
    | tuple rs => exact absurd rfl (h _ _ _ _ _ rs)
    | _ => simp [getEvent, lengthEvent, Value.none, mul_value, add_nat, test_nat]
  | _ => simp [lengthEvent, Value.none] at h6
/-- If the loop ends in "least" from turn i on, the question is the one with +1, and the rows from i on are triples of naturals. -/
theorem loop_shape (d a0 mode x y : Nat) (per : List Value) (i mp dp ap p2 p1 q2 q1 odd : Nat) (hi : i < per.length)
    (h : Is (· = least) (shelf.value 5 [.nat d, .nat a0, .tuple per, .nat per.length, .nat i, .nat mp, .nat dp, .nat ap, .nat p2, .nat p1,
      .nat q2, .nat q1, .nat odd, .nat mode, .nat x, .nat y])) : mode = 0 ∧ ∃ rs : List Pell501.Row, per.drop i = rs.map pv := by
  obtain ⟨M, Z, A, hw, _, h⟩ := (loop_iff (h0 := by simp [least, no]) ..).1 h
  have hr : per[i] = pv (M, Z, A) := by simpa [get_nat, List.getElem?_eq_getElem hi, pv] using hw
  rw [List.drop_eq_getElem_cons hi, hr]
  rcases h with ⟨hn, _, h⟩ | ⟨hn, _, _, _, h⟩
  · obtain ⟨hm, rs, hd⟩ := loop_shape d a0 mode x y per (i + 1) _ _ _ _ _ _ _ _ (by omega) h
    exact ⟨hm, (M, Z, A) :: rs, by rw [hd]; rfl⟩
  · refine ⟨Classical.byContradiction fun hm => ?_, [(M, Z, A)], by rw [hn, List.drop_length]; rfl⟩
    rw [finish_value, ite_eq_right hm] at h
    split at h
    · rw [pair_value, is_some] at h; split at h <;> simp [least, no] at h
    · rw [is_some] at h; split at h <;> simp [least, no] at h
termination_by per.length - i

/-- The program returns "least" exactly on ⟨d, x, y, 0, a0, rows⟩ with a0 the root, the rows the first period, and x, y the answer. -/
theorem yes_iff (v : Value) : shelf.value 6 [v] = some least ↔
    ∃ d a0 x y rs, v = inputV d a0 x y rs ∧ floorBound d a0 ∧ checkedRows d a0 (Pell.start a0) rs ∧ answer d a0 rs.length = (x, y) := by
  refine ⟨fun h => ?_, fun ⟨d, a0, x, y, rs, e, h⟩ => e ▸ (least_iff d a0 x y rs).2 h⟩
  by_cases hs : ∃ d x y mode a0 per, v = .tuple [.nat d, .nat x, .nat y, .nat mode, .nat a0, .tuple per]
  · obtain ⟨d, x, y, mode, a0, per, rfl⟩ := hs
    have h' := h
    rw [main_value] at h'
    split at h'
    · next hc =>
      obtain ⟨rfl, rs, hr⟩ := loop_shape d a0 mode x y per 0 _ _ _ _ _ _ _ _ hc.2.2.2.2 ⟨_, h', rfl⟩
      obtain rfl : per = rs.map pv := hr
      exact ⟨d, a0, x, y, rs, rfl, (least_iff d a0 x y rs).1 h⟩
    · simp [least, no] at h'
  · rw [main_bad v fun d x y mode a0 per e => hs ⟨d, x, y, mode, a0, per, e⟩] at h
    simp [least, no] at h

/-- **On any input**: if a run returns `pell.0(⟨⟩)`, with any allowance and under any schedule, the input is ⟨d, x, y, 0, a0, rows⟩ with the right
first period, and x, y is the least solution of x² = d·y² + 1. -/
theorem everyRun (v : Value) {σ : Schedule} {k : Pair} {o : Outcome} (hr : Runs shelf σ v k o) (hy : o.result = .returned least) :
    ∃ d a0 x y rs, v = inputV d a0 x y rs ∧ floorBound d a0 ∧ checkedRows d a0 (Pell.start a0) rs ∧
      0 < x ∧ 0 < y ∧ x * x = d * y * y + 1 ∧ ∀ X Y : Nat, 0 < Y → X * X = d * Y * Y + 1 → y ≤ Y ∧ x ≤ X := by
  obtain ⟨d, a0, x, y, rs, e, hf, hc, ha⟩ := (yes_iff v).1 (value_of_run hr hy)
  exact ⟨d, a0, x, y, rs, e, hf, hc, checkedAnswerSmallest d a0 x y rs hf hc ha⟩
end LoomE3.ShelfPell
