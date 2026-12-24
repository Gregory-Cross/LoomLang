import Shelf.Code.Distance
import Shelf.Code.Program
/-
What the helpers of program 13 accept or return, up to `plain`, the check of the list of all words.
-/
namespace LoomE3.ShelfCode

theorem eq_value (x y) : program.value 0 [x, y] = ask 0 1 0 x y := by rw [value_plain rfl rfl]; exact ev_ask
theorem le_value (x y) : program.value 1 [x, y] = ask 1 1 0 x y := by rw [value_plain rfl rfl]; exact ev_ask
theorem lt_value (x y) : program.value 2 [x, y] = ask 1 0 0 x y := by rw [value_plain rfl rfl]; exact ev_ask

/-- A body as comparisons and calls. -/
macro "open_body" b:ident : tactic => `(tactic| (rw [value_plain (e := $b) rfl rfl, $b:ident]; reads; try simp only [eq_value, le_value, lt_value]))
/-- Its yes as a statement. -/
macro "judge" loc:(Lean.Parser.Tactic.location)? : tactic => `(tactic| simp only [is_cmp not_yes_none, is_if not_yes_none, is_some, not_yes_no, yes_yes,
  eq_yes, lt_yes, le_yes, eq_no, lt_no, add_nat, Value.nat.injEq, exists_and_left, exists_eq_left', exists_eq_left, and_false, and_true, false_or, or_false,
  Option.bind_some, length_nat, Nat.le_add_left, Nat.zero_le, true_and] $[$loc]?)

theorem xor_value {a b : Nat} (ha : a < 2) (hb : b < 2) : program.value 3 [.nat a, .nat b] = some (.nat ((a + b) % 2)) := by
  open_body xorBody
  simp only [eq_ask, Option.bind_some, if_known]
  split <;> simp <;> omega

/-! ## Rows of 0 and 1 -/

theorem Binary.at_lt {n w} (h : Binary n w) (i : Nat) : at_ w i < 2 := by
  unfold at_
  cases e : w[i]? with
  | none => simp
  | some b => have := h.2 b (List.mem_of_getElem? e); simp; omega

theorem binary_of {n w} (hl : w.length = n) (h : ∀ i, i < n → at_ w i < 2) : Binary n w := by
  refine ⟨hl, fun b hb => ?_⟩
  obtain ⟨i, hi⟩ := List.mem_iff_getElem?.1 hb
  have := h i (by have := (List.getElem?_eq_some_iff.1 hi).1; omega)
  simp only [at_, hi, Option.getD_some] at this; omega

theorem vec_yes {X : Value} {n : Nat} (h : Is Yes (program.value 6 [X, .nat n])) : ∃ w, X = row w ∧ Binary n w := by
  revert h
  open_body vecBody; judge
  rintro ⟨⟨_, ⟨vs, rfl, hl⟩, rfl⟩, h⟩
  have key := (loop_all (n := n) (F := fun i => Is Yes (program.value 5 [.tuple vs, .nat n, .nat i]))
    (G := fun i => ∃ b, (Value.tuple vs)⟦i⟧ = .nat b ∧ b ≤ 1) fun i => by
      open_body vecScanBody; judge).1 h
  obtain ⟨w, rfl, hw⟩ := list_of (f := .nat) (Q := fun _ b => b ≤ 1) fun i hi => key i (by omega)
  refine ⟨w, rfl, by simpa using hl, fun b hb => ?_⟩
  obtain ⟨i, hi⟩ := List.mem_iff_getElem?.1 hb
  have := hw i b hi; omega

theorem matrix_yes {X : Value} {m n : Nat} (h : Is Yes (program.value 8 [X, .nat m, .nat n])) :
    ∃ G, X = rows G ∧ G.length = m ∧ ∀ w ∈ G, Binary n w := by
  revert h
  open_body matrixBody; judge
  rintro ⟨⟨_, ⟨vs, rfl, hl⟩, rfl⟩, h⟩
  have key := (loop_all (n := m) (F := fun i => Is Yes (program.value 7 [.tuple vs, .nat m, .nat n, .nat i]))
    (G := fun i => Is Yes (program.value 6 [(Value.tuple vs)⟦i⟧, .nat n])) fun i => by
      open_body matrixScanBody; judge).1 h
  obtain ⟨G, rfl, hG⟩ := list_of (f := row) (Q := fun _ => Binary n) fun i hi => vec_yes (key i (by omega))
  refine ⟨G, rfl, by simpa using hl, fun w hw => ?_⟩
  obtain ⟨i, hi⟩ := List.mem_iff_getElem?.1 hw
  exact hG i w hi

/-! ## The sum of rows and the witness -/

section
variable {n d : Nat} {G : List (List Nat)} (hG : ∀ w ∈ G, Binary n w)
include hG

theorem row_binary {j : Nat} (h : j < G.length) : Binary n (G[j]?.getD []) :=
  hG _ (by rw [List.getElem?_eq_getElem h]; exact List.getElem_mem h)

theorem colParity_value {c : List Nat} (hc : c.length = G.length) {i : Nat} (hi : i < n) :
    program.value 11 [rows G, row c, .nat G.length, .nat i, .nat 0, .nat 0] = some (.nat (part G (fun r => at_ c r = 1) i G.length)) := by
  have h := loop_run (n := G.length) (F := fun j p => program.value 11 [rows G, row c, .nat G.length, .nat i, .nat j, .nat p])
    (st := fun j => part G (fun r => at_ c r = 1) i j) (fun j hj => by
      have hr := row_binary hG hj
      open_body colParityBody
      simp only [cmp_nat, hj, ite_true, get_row (hc ▸ hj), eq_ask, Option.bind_some, if_known, get_rows hj,
        get_row (show i < (G[j]?.getD []).length by rw [hr.1]; exact hi), xor_value part_lt (hr.at_lt i), part_succ, add_nat]
      split <;> simp [*, Nat.mod_eq_of_lt part_lt])
  refine h.trans ?_
  open_body colParityBody
  simp only [cmp_nat, Nat.lt_irrefl, ite_true, ite_false]

theorem wordProof_nat {w : Value} {t : Nat} (h : program.value 13 [rows G, .nat G.length, .nat n, w] = some (.nat t)) :
    ∃ S, ones n G S = t := by
  have h : Is (· = .nat t) (program.value 13 [rows G, .nat G.length, .nat n, w]) := ⟨_, h, rfl⟩
  have n0 : ¬ (Value.none = .nat t) := nofun
  revert h
  open_body wordProofBody
  simp only [is_if (S := (· = .nat t)) n0, is_some, reduceCtorEq, and_false, false_or]
  rintro ⟨_, hc, hx, h⟩
  obtain ⟨c, hc, hcl, _⟩ := vec_yes hc
  obtain ⟨x, hx, hxl, _⟩ := vec_yes hx
  rw [hc, hx] at h
  refine ⟨fun r => at_ c r = 1, ?_⟩
  have key := (loop_end (n := n) (E := fun i => sumTo (at_ x) i = t)
    (F := fun i => Is (· = .nat t) (program.value 12 [rows G, row c, row x, .nat G.length, .nat n, .nat i, .nat (sumTo (at_ x) i)]))
    (G := fun i => part G (fun r => at_ c r = 1) i G.length = at_ x i) (fun i => by
      open_body wordScanBody
      simp only [is_cmp (S := (· = .nat t)) n0, is_if (S := (· = .nat t)) n0, is_some, reduceCtorEq, and_false, false_or, or_false, Value.nat.injEq,
        exists_and_left, exists_eq_left', add_nat]
      by_cases hi : i < n
      · simp only [get_row (hxl ▸ hi), colParity_value hG hcl hi, Option.bind_some, eq_value, eq_yes, Value.nat.injEq, exists_eq_left', add_nat, ← sumTo_succ]
      · simp only [hi, false_and]) 0).1 h
  rw [← key.2.1]
  exact sumTo_congr fun i hi => key.2.2 i (Nat.zero_le i) hi

end

end LoomE3.ShelfCode
