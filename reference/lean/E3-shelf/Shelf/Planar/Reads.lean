import Shelf.Planar.Rotation
import Shelf.Planar.Program
/-
What the helpers of program 11 accept, as statements about the numbers in the lists of the certificate.
-/
namespace LoomE3.ShelfPlanar

theorem eq_value (x y) : program.value 9 [x, y] = ask 0 1 0 x y := by rw [value_plain rfl rfl]; exact ev_ask
theorem le_value (x y) : program.value 20 [x, y] = ask 1 1 0 x y := by rw [value_plain rfl rfl]; exact ev_ask
theorem lt_value (x y) : program.value 21 [x, y] = ask 1 0 0 x y := by rw [value_plain rfl rfl]; exact ev_ask

/-- A body as comparisons and calls. -/
macro "open_body" b:ident : tactic => `(tactic| (rw [value_plain (e := $b) rfl rfl, $b:ident]; reads; try simp only [eq_value, le_value, lt_value]))
/-- Its yes as a statement. -/
macro "judge" loc:(Lean.Parser.Tactic.location)? : tactic => `(tactic| simp only [is_cmp not_yes_none, is_if not_yes_none, is_some, not_yes_no, yes_yes,
  eq_yes, lt_yes, le_yes, eq_no, lt_no, add_nat, Value.nat.injEq, exists_and_left, exists_eq_left', exists_eq_left, and_false, and_true, false_or, or_false,
  Option.bind_some, length_nat, Nat.zero_le, true_and] $[$loc]?)

/-! ## Entries -/

/-- The number that v is, and 0 for other values. -/
def num : Value → Nat
  | .nat n => n
  | _ => 0
/-- Two values that are the same number. -/
theorem num_eq {x y : Value} {n : Nat} (h : x = .nat n) (h' : y = .nat n) : num x = num y := by rw [h, h']

/-- An edge and the list of edges, as the program gets them. -/
def edge (e : Nat × Nat) : Value := .tuple [.nat e.1, .nat e.2]
def graph (E : List (Nat × Nat)) : Value := .tuple (E.map edge)

theorem get_graph {E : List (Nat × Nat)} {i : Nat} (h : i < E.length) : (graph E)⟦i⟧ = edge E[i] := get_inside (by simp [h])
theorem edge_ends {E : List (Nat × Nat)} {i : Nat} (h : i < E.length) : tail E (2 * i) = E[i].1 ∧ tail E (2 * i + 1) = E[i].2 := by
  simp [tail, h, show (2 * i + 1) / 2 = i by omega]
theorem edge_first {e} : (edge e)⟦0⟧ = .nat e.1 := rfl
theorem edge_second {e} : (edge e)⟦1⟧ = .nat e.2 := rfl

/-- A field of a field of rows that is a number is an entry of one of the rows. -/
theorem entry {L : List (List Nat)} {u p d : Nat} (h : (rows L)⟦u⟧⟦p⟧ = .nat d) : ∃ r, L[u]? = some r ∧ r[p]? = some d := by
  rw [rows, get_nat, List.getElem?_map] at h
  cases hr : L[u]? with
  | none => rw [hr] at h; cases h
  | some r =>
    refine ⟨r, rfl, ?_⟩
    rw [hr, Option.map_some, Option.getD_some, row, get_nat, List.getElem?_map] at h
    cases hd : r[p]? with
    | none => rw [hd] at h; cases h
    | some e => rw [hd] at h; cases h; rfl

theorem natok_yes {x} : Is Yes (program.value 22 [x]) ↔ ∃ n, x = .nat n := by open_body natokBody; judge
theorem nextIndex_value (i n : Nat) : program.value 23 [.nat i, .nat n] = some (.nat (next i n)) := by
  open_body nextIndexBody
  simp only [add_nat, eq_ask, Option.bind_some, if_known, next]
  split <;> first | rfl | (split <;> first | rfl | omega)

/-! ## Edges and trees -/

theorem edges_yes {vs : List Value} {n m : Nat} (hl : vs.length = m) (h : Is Yes (program.value 8 [.tuple vs, .nat n, .nat m, .nat 0])) :
    ∃ E, Value.tuple vs = graph E ∧ E.length = m ∧ ∀ e ∈ E, e.1 < n ∧ e.2 < n := by
  have key := (loop_all (n := m) (F := fun i => Is Yes (program.value 8 [.tuple vs, .nat n, .nat m, .nat i]))
    (G := fun i => Is Yes (program.value 7 [(Value.tuple vs)⟦i⟧, .nat n])) fun i => by open_body edgesValidBody; judge).1 h
  obtain ⟨E, rfl, hE⟩ := list_of (vs := vs) (f := edge) (Q := fun _ e => e.1 < n ∧ e.2 < n) fun i hi => by
    have := key i (by omega)
    revert this
    generalize (Value.tuple vs)⟦i⟧ = x
    open_body edgeValidBody; judge
    rintro ⟨⟨_, ⟨ws, rfl, hw⟩, rfl⟩, ⟨a, ha, han⟩, b, hb, hbn⟩
    obtain ⟨x, y, rfl⟩ : ∃ x y, ws = [x, y] := by rcases ws with _ | ⟨a, _ | ⟨b, _ | ⟨c, vs⟩⟩⟩ <;> simp at hw ⊢
    rw [get_first] at ha; rw [get_second] at hb
    exact ⟨(a, b), by rw [ha, hb]; rfl, han, hbn⟩
  refine ⟨E, rfl, by simpa using hl, fun e he => ?_⟩
  obtain ⟨i, hi⟩ := List.mem_iff_getElem?.1 he
  exact hE i e hi

/-- The list `forest`: for each point its root, the number of steps to it, and an edge. -/
def root (A : Value) (u : Nat) : Nat := num A⟦u⟧⟦0⟧
def depth (A : Value) (u : Nat) : Nat := num A⟦u⟧⟦1⟧

theorem forest_yes {A : Value} {n m : Nat} (h : Is Yes (program.value 18 [A, .nat n, .nat m, .nat 0])) {u : Nat} (hu : u < n) :
    A⟦u⟧⟦0⟧ = .nat (root A u) ∧ A⟦u⟧⟦1⟧ = .nat (depth A u) ∧ root A u < n := by
  have key := (loop_all (n := n) (F := fun i => Is Yes (program.value 18 [A, .nat n, .nat m, .nat i]))
    (G := fun i => Is Yes (program.value 17 [A⟦i⟧, .nat n, .nat m])) fun i => by open_body forestRowsBody; judge).1 h u hu
  revert key
  open_body forestRowBody; judge
  rintro ⟨_, ⟨r, hr, hrn⟩, ⟨d, hd, _⟩, _⟩
  simp only [root, depth, hr, hd, num, hrn, and_self]

theorem parent_yes {A r d : Value} {u w : Nat} (h : Is Yes (program.value 29 [A, .nat u, r, d, .nat w])) : num A⟦w⟧⟦0⟧ = num r ∧ num A⟦w⟧⟦1⟧ + 1 = num d := by
  revert h
  open_body parentBody; judge
  rintro ⟨_, ⟨x, hx, rfl⟩, y, hy, rfl⟩
  refine ⟨by rw [hx], ?_⟩
  cases hw : A⟦w⟧⟦1⟧ <;> rw [hw] at hy <;> simp [primEvent, Value.none] at hy
  exact hy

theorem link_yes {A : Value} {E n} (hE : ∀ e ∈ E, e.1 < n ∧ e.2 < n) (h : Is Yes (program.value 16 [A, graph E, .nat n, .nat E.length, .nat 0]))
    {u : Nat} (hu : u < n) :
    depth A u = 0 ∧ root A u = u ∨ ∃ w, w < n ∧ ((u, w) ∈ E ∨ (w, u) ∈ E) ∧ root A w = root A u ∧ depth A w + 1 = depth A u := by
  have key := (loop_all (n := n) (F := fun i => Is Yes (program.value 16 [A, graph E, .nat n, .nat E.length, .nat i]))
    (G := fun i => Is Yes (program.value 15 [A, graph E, .nat E.length, .nat i])) fun i => by open_body forestLinksBody; judge).1 h u hu
  revert key
  open_body forestLinkBody; judge
  rintro (⟨_, ⟨p, hp, hpm⟩, h⟩ | ⟨⟨_, hd, rfl⟩, ⟨_, hr, rfl⟩, _⟩)
  · have hm : E[p] ∈ E := List.getElem_mem hpm
    simp only [hp, get_graph hpm, edge_first, edge_second, Value.nat.injEq, exists_eq_left'] at h
    rcases h with ⟨_, rfl, h⟩ | ⟨rfl, h⟩
    · exact .inr ⟨_, (hE _ hm).1, .inr hm, parent_yes h⟩
    · exact .inr ⟨_, (hE _ hm).2, .inl hm, parent_yes h⟩
  · exact .inl ⟨by simp [depth, hd, num], by simp [root, hr, num]⟩

/-! ## Darts, rotations and faces -/

/-- The list `darts`: dart d stands at place `pos` of its rotation, and at place `place` of face number `face`. -/
def pos (D : Value) (d : Nat) : Nat := num D⟦d⟧⟦1⟧
def face (D : Value) (d : Nat) : Nat := num D⟦d⟧⟦2⟧
def place (D : Value) (d : Nat) : Nat := num D⟦d⟧⟦3⟧

/-- Row d of `darts` is right: it gives the point u and the opposite dart t, and d stands where the row says. -/
def Placed (D R H : Value) (d u t : Nat) : Prop :=
  D⟦d⟧⟦0⟧ = .nat u ∧ D⟦d⟧⟦1⟧ = .nat (pos D d) ∧ D⟦d⟧⟦4⟧ = .nat t ∧ R⟦u⟧⟦pos D d⟧ = .nat d ∧ H⟦face D d⟧⟦place D d⟧ = .nat d

theorem meta_yes {D R H : Value} {d u t : Nat} (h : Is Yes (program.value 5 [D, R, H, .nat d, .nat u, .nat t])) : Placed D R H d u t := by
  revert h
  open_body dartMetaBody; judge
  rintro ⟨_, ⟨_, h0, rfl⟩, ⟨_, h4, rfl⟩, ⟨p, hp, _⟩, hr, ⟨h, hh, _⟩, ⟨q, hq, _⟩, hf⟩
  simp only [hp, hh, hq] at hr hf
  simp only [Placed, pos, face, place, hp, hh, hq, num]
  exact ⟨h0, trivial, h4, by obtain ⟨_, h, rfl⟩ := hr; exact h, by obtain ⟨_, h, rfl⟩ := hf; exact h⟩

theorem darts_yes {E : List (Nat × Nat)} {A D R H : Value} (h : Is Yes (program.value 6 [graph E, A, D, R, H, .nat E.length, .nat 0])) :
    (∀ e ∈ E, root A e.1 = root A e.2) ∧ ∀ d, d < 2 * E.length → Placed D R H d (tail E d) (opposite d) := by
  have key := (loop_all (n := E.length) (F := fun i => Is Yes (program.value 6 [graph E, A, D, R, H, .nat E.length, .nat i]))
    (G := fun i => (∃ n, A⟦tail E (2 * i)⟧⟦0⟧ = .nat n ∧ A⟦tail E (2 * i + 1)⟧⟦0⟧ = .nat n) ∧
      Is Yes (program.value 5 [D, R, H, .nat (2 * i), .nat (tail E (2 * i)), .nat (2 * i + 1)]) ∧
      Is Yes (program.value 5 [D, R, H, .nat (2 * i + 1), .nat (tail E (2 * i + 1)), .nat (2 * i)])) fun i => by
        open_body edgeDartsBody; judge
        by_cases hi : i < E.length
        · simp only [get_graph hi, edge_first, edge_second, edge_ends hi, ← Nat.two_mul, and_assoc]
        · simp only [hi, false_and]).1 h
  constructor
  · intro e he
    obtain ⟨i, hi⟩ := List.mem_iff_getElem?.1 he
    obtain ⟨hl, rfl⟩ := List.getElem?_eq_some_iff.1 hi
    obtain ⟨⟨_, h, h'⟩, _⟩ := key i hl
    rw [← (edge_ends hl).1, ← (edge_ends hl).2]; exact num_eq h h'
  · intro d hd
    obtain ⟨_, h, h'⟩ := key (d / 2) (by omega)
    by_cases hp : d % 2 = 0
    · rw [show 2 * (d / 2) = d by omega] at h
      rw [opposite, ite_eq_left hp]; exact meta_yes h
    · rw [show 2 * (d / 2) = d - 1 by omega, show d - 1 + 1 = d by omega] at h'
      rw [opposite, ite_eq_right hp]; exact meta_yes h'

theorem rotations_yes {vs : List Value} {D : Value} {n nd : Nat} (hl : vs.length = n)
    (h : Is Yes (program.value 35 [.tuple vs, D, .nat nd, .nat n, .nat 0])) :
    ∃ R, Value.tuple vs = rows R ∧ R.length = n ∧ ∀ u r i d, R[u]? = some r → r[i]? = some d → d < nd ∧ D⟦d⟧⟦0⟧ = .nat u ∧ D⟦d⟧⟦1⟧ = .nat i := by
  have key := (loop_all (n := n) (F := fun u => Is Yes (program.value 35 [.tuple vs, D, .nat nd, .nat n, .nat u]))
    (G := fun u => (∃ l, (lengthEvent (Value.tuple vs)⟦u⟧).2 = .nat l) ∧
      Is Yes (program.value 34 [(Value.tuple vs)⟦u⟧, D, .nat nd, .nat u, .nat 0, (lengthEvent (Value.tuple vs)⟦u⟧).2])) fun i => by
        open_body rotationsBody; judge; simp only [natok_yes, length_nat, and_assoc]).1 h
  obtain ⟨R, rfl, hR⟩ := list_of (vs := vs) (f := row) (Q := fun u r => ∀ i d : Nat, r[i]? = some d → d < nd ∧ D⟦d⟧⟦0⟧ = .nat u ∧ D⟦d⟧⟦1⟧ = .nat i)
    fun u hu => by
      obtain ⟨⟨l, hw⟩, h⟩ := key u (by omega)
      rw [hw] at h
      obtain ⟨ws, hw, hl⟩ := length_nat.1 hw
      rw [hw] at h ⊢
      have key := (loop_all (n := l) (F := fun i => Is Yes (program.value 34 [.tuple ws, D, .nat nd, .nat u, .nat i, .nat l]))
        (G := fun i => (∃ m, (Value.tuple ws)⟦i⟧ = .nat m ∧ m < nd) ∧ (∃ n, (getEvent D (Value.tuple ws)⟦i⟧).2⟦0⟧ = .nat n ∧ u = n) ∧
          (∃ n, (getEvent D (Value.tuple ws)⟦i⟧).2⟦1⟧ = .nat n ∧ i = n)) fun i => by
            open_body rotationPositionsBody; judge; simp only [and_assoc]).1 h
      obtain ⟨r, rfl, hr⟩ := list_of (vs := ws) (f := .nat) (Q := fun i d => d < nd ∧ D⟦d⟧⟦0⟧ = .nat u ∧ D⟦d⟧⟦1⟧ = .nat i) fun i hi => by
        obtain ⟨⟨d, hd, hn⟩, ⟨_, h0, rfl⟩, _, h1, rfl⟩ := key i (by omega)
        rw [hd] at h0 h1
        exact ⟨d, hd, hn, h0, h1⟩
      exact ⟨r, rfl, hr⟩
  exact ⟨R, rfl, by simpa using hl, fun u r i d hr hd => hR u r hr i d hd⟩

/-- The dart that the program finds after d on a face. -/
theorem faceNext_value {E : List (Nat × Nat)} {R : List (List Nat)} {D H : Value} (hD : ∀ d, d < 2 * E.length → Placed D (rows R) H d (tail E d) (opposite d))
    {d : Nat} (hd : d < 2 * E.length) :
    ∃ r, R[tail E (opposite d)]? = some r ∧ program.value 12 [rows R, D, .nat d] = some (row r)⟦next (pos D (opposite d)) r.length⟧ := by
  obtain ⟨h0, h1, _, hr, _⟩ := hD _ (opposite_lt hd)
  obtain ⟨r, hr, _⟩ := entry hr
  refine ⟨r, hr, ?_⟩
  have hr' : (rows R)⟦tail E (opposite d)⟧ = row r := get_inside (by simp [hr])
  open_body faceNextBody
  simp only [(hD _ hd).2.2.1, h0, h1, hr', row, length_tuple, List.length_map, nextIndex_value, Option.bind_some]

theorem faces_yes {E : List (Nat × Nat)} {R : List (List Nat)} {D : Value} {vs : List Value} {nh : Nat} (hl : vs.length = nh)
    (hD : ∀ d, d < 2 * E.length → Placed D (rows R) (.tuple vs) d (tail E d) (opposite d))
    (h : Is Yes (program.value 14 [.tuple vs, rows R, D, .nat (2 * E.length), .nat nh, .nat 0])) :
    ∃ H, Value.tuple vs = rows H ∧ H.length = nh ∧ (∀ f ∈ H, 0 < f.length) ∧ ∀ h f i d, H[h]? = some f → f[i]? = some d →
      d < 2 * E.length ∧ face D d = h ∧ place D d = i ∧
        ∃ d' r, f[next i f.length]? = some d' ∧ R[tail E (opposite d)]? = some r ∧ r[next (pos D (opposite d)) r.length]? = some d' := by
  have key := (loop_all (n := nh) (F := fun h => Is Yes (program.value 14 [.tuple vs, rows R, D, .nat (2 * E.length), .nat nh, .nat h]))
    (G := fun h => (∃ l, (∃ ws, (Value.tuple vs)⟦h⟧ = .tuple ws ∧ ws.length = l) ∧ 0 < l) ∧
      Is Yes (program.value 13 [(Value.tuple vs)⟦h⟧, rows R, D, .nat (2 * E.length), .nat h, .nat 0, (lengthEvent (Value.tuple vs)⟦h⟧).2])) fun i => by
        open_body facesBody; judge; simp only [and_assoc]).1 h
  obtain ⟨H, rfl, hH⟩ := list_of (vs := vs) (f := row) (Q := fun h f => 0 < f.length ∧ ∀ i d : Nat, f[i]? = some d →
      d < 2 * E.length ∧ face D d = h ∧ place D d = i ∧
        ∃ d' r, f[next i f.length]? = some d' ∧ R[tail E (opposite d)]? = some r ∧ r[next (pos D (opposite d)) r.length]? = some d') fun h hh => by
      obtain ⟨⟨l, ⟨ws, hw, hl⟩, h0⟩, h'⟩ := key h (by omega)
      rw [hw, length_tuple, hl] at h'
      rw [hw]
      have key := (loop_all (n := l) (F := fun i => Is Yes (program.value 13 [.tuple ws, rows R, D, .nat (2 * E.length), .nat h, .nat i, .nat l]))
        (G := fun i => (∃ m, (Value.tuple ws)⟦i⟧ = .nat m ∧ m < 2 * E.length) ∧ (∃ n, (getEvent D (Value.tuple ws)⟦i⟧).2⟦2⟧ = .nat n ∧ h = n) ∧
          (∃ n, (getEvent D (Value.tuple ws)⟦i⟧).2⟦3⟧ = .nat n ∧ i = n) ∧
          ∃ x, program.value 12 [rows R, D, (Value.tuple ws)⟦i⟧] = some x ∧ ∃ n, x = .nat n ∧ (Value.tuple ws)⟦next i l⟧ = .nat n) fun i => by
            open_body facePositionsBody; judge
            simp only [nextIndex_value, Option.bind_some, and_assoc]
            refine or_congr_left (and_congr_right fun _ => and_congr_right fun _ => and_congr_right fun _ => and_congr_right fun _ => and_congr_left fun _ => ?_)
            cases program.value 12 [rows R, D, (Value.tuple ws)⟦i⟧] with
            | none => simp [is_none]
            | some x => simp only [Option.bind_some, eq_value, eq_yes, Option.some.injEq, exists_eq_left']).1 h'
      obtain ⟨f, rfl, hf⟩ := list_of (vs := ws) (f := .nat) (Q := fun i d => d < 2 * E.length ∧ D⟦d⟧⟦2⟧ = .nat h ∧ D⟦d⟧⟦3⟧ = .nat i ∧
          ∃ n, program.value 12 [rows R, D, .nat d] = some (.nat n) ∧ (Value.tuple ws)⟦next i l⟧ = .nat n) fun i hi => by
        obtain ⟨⟨d, hd, hn⟩, ⟨_, h2, rfl⟩, ⟨_, h3, rfl⟩, _, hx, n, rfl, he⟩ := key i (by omega)
        rw [hd] at h2 h3 hx
        exact ⟨d, hd, hn, h2, h3, n, hx, he⟩
      simp only [List.length_map] at hl
      refine ⟨f, rfl, by omega, fun i d hd => ?_⟩
      obtain ⟨hn, h2, h3, n, hx, he⟩ := hf i d hd
      refine ⟨hn, by simp [face, h2, num], by simp [place, h3, num], n, ?_⟩
      obtain ⟨r, hr, hv⟩ := faceNext_value hD hn
      rw [hv, Option.some.injEq] at hx
      have one : ∀ (w : List Nat) (j : Nat), (row w)⟦j⟧ = .nat n → w[j]? = some n := fun w j h => by
        obtain ⟨r, hr, h⟩ := entry (L := [w]) (u := 0) (p := j) (d := n) h
        cases hr; exact h
      exact ⟨r, one f _ (hl ▸ he), hr, one r _ hx⟩
  exact ⟨H, rfl, by simpa using hl, fun f hf => let ⟨i, hi⟩ := List.mem_iff_getElem?.1 hf; (hH i f hi).1, fun h f i d hf hd => (hH h f hf).2 i d hd⟩

/-! ## Euler's count -/

section
variable {A : Value} {n : Nat} (hA : ∀ u, u < n → A⟦u⟧⟦0⟧ = .nat (root A u)) {E : List (Nat × Nat)} (hE : ∀ e ∈ E, e.1 < n ∧ e.2 < n)
include hA

theorem countV_value (i : Nat) : program.value 4 [A, .nat n, .nat i, .nat 0, .nat 0] = some (.nat (count (fun v => root A v = i) n)) := by
  have h := loop_run (n := n) (F := fun k c => program.value 4 [A, .nat n, .nat i, .nat k, .nat c]) (st := count fun v => root A v = i) fun k hk => by
    open_body countVBody
    simp only [cmp_nat, hk, ite_true, hA k hk, eq_ask, Option.bind_some, if_known, add_nat, count_succ]
    split <;> rfl
  refine h.trans ?_
  open_body countVBody
  simp only [cmp_nat, Nat.lt_irrefl, ite_true, ite_false]

include hE
theorem countE_value (i : Nat) :
    program.value 2 [A, graph E, .nat E.length, .nat i, .nat 0, .nat 0] = some (.nat (count (fun e => root A (tail E (2 * e)) = i) E.length)) := by
  have h := loop_run (n := E.length) (F := fun k c => program.value 2 [A, graph E, .nat E.length, .nat i, .nat k, .nat c])
    (st := count fun e => root A (tail E (2 * e)) = i) fun k hk => by
      open_body countEBody
      simp only [cmp_nat, hk, ite_true, get_graph hk, edge_first, hA _ (hE _ (List.getElem_mem hk)).1, eq_ask, Option.bind_some, if_known, add_nat,
        count_succ, (edge_ends hk).1]
      split <;> rfl
  refine h.trans ?_
  open_body countEBody
  simp only [cmp_nat, Nat.lt_irrefl, ite_true, ite_false]

theorem countF_value {D R : Value} {H : List (List Nat)} (hD : ∀ d, d < 2 * E.length → Placed D R (rows H) d (tail E d) (opposite d))
    (hH : ∀ h, h < H.length → 0 < (H[h]?.getD []).length ∧ at_ (H[h]?.getD []) 0 < 2 * E.length) (i : Nat) :
    program.value 3 [A, rows H, D, .nat H.length, .nat i, .nat 0, .nat 0] =
      some (.nat (count (fun h => root A (tail E (at_ (H[h]?.getD []) 0)) = i) H.length)) := by
  have h := loop_run (n := H.length) (F := fun k c => program.value 3 [A, rows H, D, .nat H.length, .nat i, .nat k, .nat c])
    (st := count fun h => root A (tail E (at_ (H[h]?.getD []) 0)) = i) fun k hk => by
      obtain ⟨h0, h1⟩ := hH k hk
      have ht : tail E (at_ (H[k]?.getD []) 0) < n := by rcases dart_edge h1 with h | h; exact (hE _ h).1; exact (hE _ h).2
      open_body countFBody
      simp only [cmp_nat, hk, ite_true, get_rows hk, get_row h0, (hD _ h1).1, hA _ ht, eq_ask, Option.bind_some, if_known, add_nat, count_succ]
      split <;> rfl
  refine h.trans ?_
  open_body countFBody
  simp only [cmp_nat, Nat.lt_irrefl, ite_true, ite_false]

theorem euler_yes {D R : Value} {H : List (List Nat)} (hD : ∀ d, d < 2 * E.length → Placed D R (rows H) d (tail E d) (opposite d))
    (hH : ∀ h, h < H.length → 0 < (H[h]?.getD []).length ∧ at_ (H[h]?.getD []) 0 < 2 * E.length)
    (h : Is Yes (program.value 10 [A, graph E, rows H, D, .nat n, .nat E.length, .nat H.length, .nat 0])) {i : Nat} (hi : i < n) (hr : root A i = i) :
    count (fun e => root A (tail E (2 * e)) = i) E.length = 0 ∨
    count (fun v => root A v = i) n + count (fun h => root A (tail E (at_ (H[h]?.getD []) 0)) = i) H.length =
      count (fun e => root A (tail E (2 * e)) = i) E.length + 2 := by
  have key := (loop_all (n := n) (F := fun i => Is Yes (program.value 10 [A, graph E, rows H, D, .nat n, .nat E.length, .nat H.length, .nat i]))
    (G := fun i => (∃ m, A⟦i⟧⟦0⟧ = .nat m ∧ m ≠ i) ∨ (∃ n, A⟦i⟧⟦0⟧ = .nat n ∧ i = n) ∧
      Is Yes (program.value 11 [A, graph E, rows H, D, .nat n, .nat E.length, .nat H.length, .nat i])) fun i => by
        open_body eulerBody; judge; try simp only [and_assoc]).1 h i hi
  rcases key with ⟨m, hm, hne⟩ | ⟨_, key⟩
  · rw [hA i hi] at hm; cases hm; exact absurd hr hne
  · revert key
    open_body eulerRootBody
    simp only [countV_value hA, countE_value hA hE, countF_value hA hE hD hH, Option.bind_some]
    judge
    rintro (⟨_, h⟩ | ⟨h, _⟩)
    · exact .inr h.symm
    · exact .inl h.symm
end

end LoomE3.ShelfPlanar
