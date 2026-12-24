import Shelf.Planar.Reads
/-
Program 11 of the shelf: a yes means a rotation system with Euler's count. The statement is `rotationRun`; the examples at the end show for
its main definitions a case where it holds and one where it doesn't. That such a graph can be drawn without crossings is NOT IN LEAN (see `Rotation.lean`).
-/
namespace LoomE3.ShelfPlanar
set_option maxRecDepth 100000

/-! ## The program -/

/-- The answer `planar.0(⟨⟩)`. What it is proved to mean stands in `rotationRun`; it isn't proved that the graph can be drawn without crossings. -/
def yes : Value := .case ⟨"planar", 3⟩ 0 (.tuple [])
/-- The input of the program: n points, the edges E, the kind 0 of question, and a certificate that begins with the rotations R. -/
def question (n : Nat) (E : List (Nat × Nat)) (R : List (List Nat)) (darts faces forest : Value) : Value :=
  .tuple [.nat n, graph E, .nat 0, .tuple [rows R, darts, faces, forest]]

/-- The yes as a property of answers. -/
def Shown (w : Value) : Prop := w = yes
theorem shown {j p} : Shown (.case ⟨"planar", 3⟩ j p) ↔ j = 0 ∧ p = .tuple [] := by simp [Shown, yes]
theorem not_shown_none : ¬ Shown .none := by simp [Shown, yes, Value.none, option]
theorem not_shown_no {p} : ¬ Shown (.case ⟨"truth", 2⟩ 0 p) := by simp [Shown, yes]

/-- The checks for the two other kinds of question never give this answer. -/
theorem nonplan_not {a b c d e} : ¬ Is Shown (program.value 24 [a, b, c, d, e]) := by
  open_body nonplanBody
  simp only [is_if not_shown_none, is_bind, is_some, not_shown_no, shown, Nat.add_one_ne_zero, false_and, and_false, or_false, exists_false, not_false_eq_true]

/-- The certificate for this kind: its four lists are tables of a rotation system. -/
theorem plan_shown {n : Nat} {E : List (Nat × Nat)} {c : Value} (hE : ∀ e ∈ E, e.1 < n ∧ e.2 < n)
    (h : Is Shown (program.value 33 [graph E, .nat n, .nat E.length, c])) :
    ∃ R D F A, c = .tuple [rows R, D, F, A] ∧ EulerTwo n E R := by
  revert h
  open_body planBody
  simp only [is_if not_shown_none, is_some, not_shown_no, shown, and_false, false_or, eq_yes, le_yes, length_nat, natok_yes, add_nat]
  rintro ⟨⟨_, ⟨vs, rfl, hl⟩, h4⟩, hR, hD, hA, hn, -, hrows, hlinks, hdarts, hrot, hfaces, heuler, -⟩
  cases h4
  obtain ⟨R, D, H, A, rfl⟩ : ∃ R D H A, vs = [R, D, H, A] := by
    rcases vs with _ | ⟨a, _ | ⟨b, _ | ⟨c, _ | ⟨k, _ | ⟨e, vs⟩⟩⟩⟩⟩ <;> simp at hl ⊢
  simp only [getEvent, List.getElem?_cons_zero, List.getElem?_cons_succ] at hR hD hA hn hrows hlinks hdarts hrot hfaces heuler
  obtain ⟨_, ⟨rs, rfl, hR⟩, hx⟩ := hR
  cases hx
  obtain ⟨nh, hs, rfl, hH⟩ := hn
  simp only [length_tuple, ← Nat.two_mul] at hrot hfaces heuler
  obtain ⟨hroot, hD⟩ := darts_yes hdarts
  obtain ⟨R, hRr, hRl, hrot⟩ := rotations_yes hR hrot
  rw [hRr] at hD hfaces ⊢
  obtain ⟨H, hHr, hHl, hpos, hcircle⟩ := faces_yes rfl hD hfaces
  rw [hHr] at hD heuler
  rw [← hHl] at heuler
  refine ⟨R, D, _, A, rfl, Tables.eulerTwo (H := H) (pos := pos D) (face := face D) (place := place D) (root := root A) (depth := depth A)
    { inside := hE, rows := hRl, nonempty := hpos, circle := hcircle, edge_root := hroot
      rot := fun u r i d hr hi => ?_
      rot_all := fun d hd => entry (hD d hd).2.2.2.1
      face_all := fun d hd => entry (hD d hd).2.2.2.2
      root_lt := fun u hu => (forest_yes hrows hu).2.2
      link := fun u hu => link_yes hE hlinks hu
      euler := fun i hi hr => euler_yes (fun u hu => (forest_yes hrows hu).1) hE hD (fun h hh => ?_) heuler hi hr }⟩
  · obtain ⟨hd, h0, h1⟩ := hrot u r i d hr hi
    have := (hD d hd).1.symm.trans h0
    injection this with this
    exact ⟨hd, this, by simp [pos, h1, num]⟩
  · have hp := hpos _ (List.getElem_mem hh)
    simp only [List.getElem?_eq_getElem hh, Option.getD_some]
    exact ⟨hp, (hcircle h _ 0 _ (List.getElem?_eq_getElem hh) (by simp [at_, hp])).1⟩

theorem check_yes {v : Value} (hv : program.value 1 [v] = some yes) :
    ∃ n E R D F A, v = question n E R D F A ∧ (∀ e ∈ E, e.1 < n ∧ e.2 < n) ∧ EulerTwo n E R := by
  have h : Is Shown (program.value 1 [v]) := ⟨_, hv, rfl⟩
  revert h
  open_body checkBody
  simp only [is_if not_shown_none, is_some, not_shown_no, nonplan_not, and_false, false_or, eq_yes, le_yes, length_nat, natok_yes]
  rintro ⟨⟨_, ⟨vs, rfl, hl⟩, h4⟩, ⟨n, hn⟩, ⟨m, es, hG, hm⟩, -, hedges, ⟨_, hk, h0⟩, h⟩
  cases h4; cases h0
  obtain ⟨a, b, c, d, rfl⟩ : ∃ a b c d, vs = [a, b, c, d] := by
    rcases vs with _ | ⟨a, _ | ⟨b, _ | ⟨c, _ | ⟨k, _ | ⟨e, vs⟩⟩⟩⟩⟩ <;> simp at hl ⊢
  simp only [getEvent, List.getElem?_cons_zero, List.getElem?_cons_succ] at hn hG hedges hk h
  subst hn hG hk
  rw [length_tuple, hm] at hedges h
  obtain ⟨E, hE, rfl, hin⟩ := edges_yes hm hedges
  rw [hE] at h ⊢
  obtain ⟨R, D, F, A, rfl, hs⟩ := plan_shown hin h
  exact ⟨n, E, R, D, F, A, rfl, hin, hs⟩

/-- **A yes of program 11 means that the submitted rotations are a rotation system of the submitted graph in which points − edges + faces is 2
for every connected part that has an edge.** That such a graph can be drawn without crossings is not proved here. -/
theorem rotationRun (σ : Schedule) (v : Value) (k : Pair) (o : Outcome) (h : Runs program σ v k o) (hy : o.result = .returned yes) :
    ∃ n E R D F A, v = question n E R D F A ∧ (∀ e ∈ E, e.1 < n ∧ e.2 < n) ∧ EulerTwo n E R :=
  check_yes (value_of_run h hy)

/-! ## The edition lets the program in -/

theorem admitted11 : program.admitted = true := by decide +kernel
theorem screened11 : program.screened = true := by decide +kernel
/-- With every input whose cases are those of the program. -/
theorem enters_planar (x : Value) : program.enters none x = x.ok program := by
  simp [Program.enters, admitted11, screened11, Program.scheduleOk]

/-! ## The main definitions once true, once false -/

theorem graph_inj {E F : List (Nat × Nat)} (h : graph E = graph F) : E = F := by
  injection h with h
  refine (List.map_inj_right fun a b h => ?_).1 h
  simp only [edge, Value.tuple.injEq, List.cons.injEq, Value.nat.injEq, and_true] at h
  exact Prod.ext h.1 h.2

/-- What one run shows about its own question. -/
theorem euler_of_returns {n E R D F A p} (h : Returns program (question n E R D F A) yes p) : EulerTwo n E R := by
  obtain ⟨o, ho, _, h, _⟩ := h p
  obtain ⟨_, _, _, _, _, _, e, _, hs⟩ := rotationRun _ _ _ _ ho (h ⟨Nat.le_refl _, Nat.le_refl _⟩).1
  simp only [question, Value.tuple.injEq, List.cons.injEq, Value.nat.injEq] at e
  obtain ⟨rfl, hE, _, ⟨hR, _⟩, _⟩ := e
  rwa [graph_inj hE, rows_inj hR]

/-- The two inputs of the shelf, computed step by step by the kernel, with the shelf's answers and prices: a triangle, and the triangle with one
dart missing in a face. -/
def triangle (F : List (List Nat)) : Value := question 3 [(0, 1), (1, 2), (2, 0)] [[0, 5], [1, 2], [3, 4]]
  (rows [[0, 0, 0, 0, 1], [1, 0, 1, 0, 0], [1, 1, 0, 1, 3], [2, 0, 1, 2, 2], [2, 1, 0, 2, 5], [0, 1, 1, 1, 4]]) (rows F) (rows [[0, 0, 3], [0, 1, 0], [0, 1, 2]])
theorem returnsTriangle : Returns program (triangle [[0, 2, 4], [1, 5, 3]]) yes ⟨11210, 694⟩ :=
  returns_of_computed (n := 20000) (k := ⟨20000, 1000⟩) (by exact rfl)
theorem refusesTriangle : Returns program (triangle [[0, 2], [1, 5, 3]]) (.case truth 0 .empty) ⟨4815, 322⟩ :=
  returns_of_computed (n := 10000) (k := ⟨20000, 1000⟩) (by exact rfl)
example : EulerTwo 3 [(0, 1), (1, 2), (2, 0)] [[0, 5], [1, 2], [3, 4]] := euler_of_returns returnsTriangle

/-- A graph in three parts: a loop at 0, two edges from 1 to 2, and the single point 3. -/
theorem returnsParts : ∃ p, Returns program (question 4 [(0, 0), (1, 2), (1, 2)] [[0, 1], [2, 4], [3, 5], []]
    (rows [[0, 0, 0, 0, 1], [0, 1, 1, 0, 0], [1, 0, 2, 0, 3], [2, 0, 3, 0, 2], [1, 1, 3, 1, 5], [2, 1, 2, 1, 4]]) (rows [[0], [1], [2, 5], [3, 4]])
    (rows [[0, 0, 3], [1, 0, 3], [1, 1, 1], [3, 0, 3]])) yes p := ⟨_, returns_of_computed (n := 20000) (k := ⟨20000, 1000⟩) (by exact rfl)⟩
example : EulerTwo 4 [(0, 0), (1, 2), (1, 2)] [[0, 1], [2, 4], [3, 5], []] := let ⟨_, h⟩ := returnsParts; euler_of_returns h

/-- Two loops at one point that cross there: a drawing on a torus. All tables are right, only the count isn't: 1 − 2 + 1 = 0. -/
def crossed : List (Nat × Nat) := [(0, 0), (0, 0)]
theorem refusesCrossed : ∃ p, Returns program (question 1 crossed [[0, 2, 1, 3]]
    (rows [[0, 0, 0, 0, 1], [0, 2, 0, 2, 0], [0, 1, 0, 3, 3], [0, 3, 0, 1, 2]]) (rows [[0, 3, 1, 2]]) (rows [[0, 0, 2]])) (.case truth 0 .empty) p :=
  ⟨_, returns_of_computed (n := 20000) (k := ⟨20000, 1000⟩) (by exact rfl)⟩
/-- A row with a dart left out, or with one twice, is no rotation of a loop. -/
example : ¬ Rotation 1 [(0, 0)] [[0]] ∧ ¬ Rotation 1 [(0, 0)] [[0, 1, 0]] :=
  ⟨fun h => absurd (((h.each 0 _ rfl).2 1).2 (by decide)) (by decide), fun h => absurd (h.each 0 _ rfl).1 (by decide)⟩
theorem crossed_not : Rotation 1 crossed [[0, 2, 1, 3]] ∧ ¬ EulerTwo 1 crossed [[0, 2, 1, 3]] := by
  classical
  have all : ∀ d, tail crossed d = 0 := fun d => by
    match h : d / 2 with
    | 0 | 1 | k + 2 => simp [tail, crossed, h]
  refine ⟨⟨rfl, fun u r hr => ?_⟩, fun ⟨_, h⟩ => ?_⟩
  · match u with
    | 0 => cases hr; refine ⟨by decide, fun d => ?_⟩; rw [all]; simp [crossed]; omega
    | u + 1 => cases hr
  · -- one face: 0, 3, 1, 2 and back to 0
    have s {a b i} (hi : [0, 2, 1, 3][i]? = some (opposite a)) (hb : [0, 2, 1, 3][next i 4]? = some b) : Step crossed [[0, 2, 1, 3]] a b :=
      ⟨_, i, by rw [all]; rfl, hi, hb⟩
    have c2 : SameFace crossed [[0, 2, 1, 3]] 2 0 := Chain.refl.step (s (i := 3) rfl rfl)
    have c1 : SameFace crossed [[0, 2, 1, 3]] 1 0 := (Chain.refl.step (s (i := 0) rfl rfl)).trans c2
    have c3 : SameFace crossed [[0, 2, 1, 3]] 3 0 := (Chain.refl.step (s (i := 1) rfl rfl)).trans c1
    have hf : faces crossed [[0, 2, 1, 3]] 0 ≤ count (fun d => d = 0) (2 * 2) := count_le fun d hd ⟨_, h⟩ => by
      match d with
      | 0 => rfl
      | 1 => exact absurd (h 0 c1) (by omega)
      | 2 => exact absurd (h 0 c2) (by omega)
      | 3 => exact absurd (h 0 c3) (by omega)
    have he : edges crossed 0 = count (fun _ => True) 2 := count_congr fun e _ => by rw [all]; exact ⟨fun _ => trivial, fun _ => .refl⟩
    have hp : points 1 crossed 0 ≤ count (fun _ => True) 1 := count_le fun _ _ _ => trivial
    have := h 0 (by omega) (by rw [he]; decide)
    rw [he] at this
    have e1 : count (fun d => d = 0) (2 * 2) = 1 := by decide
    have e2 : count (fun _ => True) 2 = 2 := by decide
    have e3 : count (fun _ => True) 1 = 1 := by decide
    omega

end LoomE3.ShelfPlanar
