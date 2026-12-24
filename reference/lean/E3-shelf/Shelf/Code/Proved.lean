import Shelf.Code.Reads
/-
Program 13 of the shelf: a yes means the least distance. The statement is `distanceRun`; the examples at the end show for its main definitions
a case where it holds and one where it doesn't.
-/
namespace LoomE3.ShelfCode
set_option maxRecDepth 100000

/-! ## The list of all words -/

/-- From p on the program doubles p for each further row. -/
theorem pow2_value (m : Nat) : program.value 14 [.nat m, .nat 0, .nat 1] = some (.nat (2 ^ m)) := by
  have h := loop_run (n := m) (F := fun i p => program.value 14 [.nat m, .nat i, .nat p]) (st := fun i => 2 ^ i) fun i hi => by
    open_body pow2Body
    simp only [cmp_nat, hi, ite_true, add_nat, Nat.pow_succ, Nat.mul_two]
  refine h.trans ?_
  open_body pow2Body
  simp only [cmp_nat, Nat.lt_irrefl, ite_true, ite_false]

theorem weight_value {n : Nat} {w : List Nat} (hw : w.length = n) :
    program.value 9 [row w, .nat n, .nat 0, .nat 0] = some (.nat (sumTo (at_ w) n)) := by
  have h := loop_run (n := n) (F := fun i p => program.value 9 [row w, .nat n, .nat i, .nat p]) (st := sumTo (at_ w)) fun i hi => by
    open_body weightBody
    simp only [cmp_nat, hi, ite_true, add_nat, get_row (hw ▸ hi), sumTo_succ]
  refine h.trans ?_
  open_body weightBody
  simp only [cmp_nat, Nat.lt_irrefl, ite_true, ite_false]

/-- Row Z of the list passes against X and Y: it is their sum, and has no one or at least d. -/
theorem plainPair_yes {n d : Nat} {x y : List Nat} {Z : Value} (hx : Binary n x) (hy : Binary n y)
    (h : Is Yes (program.value 16 [row x, row y, Z, .nat n, .nat d])) :
    ∃ z, Z = row z ∧ z.length = n ∧ (∀ i, i < n → at_ z i = (at_ x i + at_ y i) % 2) ∧ (sumTo (at_ z) n = 0 ∨ d ≤ sumTo (at_ z) n) := by
  revert h
  open_body plainPairBody
  simp only [is_if not_yes_none, is_bind, is_some, not_yes_no, yes_yes, and_false, false_or, eq_yes, le_yes, eq_no, length_nat]
  rintro ⟨⟨_, ⟨vs, rfl, hl⟩, h⟩, v, hv, ⟨_, t, h0, rfl, _⟩, hd, _⟩
  cases h; cases h0
  have h : Is (· = .nat t) (program.value 15 [row x, row y, .tuple vs, .nat n, .nat 0, .nat 0]) := ⟨_, hv, rfl⟩
  have n0 : ¬ (Value.none = .nat t) := nofun
  let g i := (at_ x i + at_ y i) % 2
  obtain ⟨_, ht, key⟩ := (loop_end (n := n) (E := fun i => sumTo g i = t)
    (F := fun i => Is (· = .nat t) (program.value 15 [row x, row y, .tuple vs, .nat n, .nat i, .nat (sumTo g i)]))
    (G := fun i => (Value.tuple vs)⟦i⟧ = .nat (g i)) (fun i => by
      open_body plainWordBody
      simp only [is_cmp (S := (· = .nat t)) n0, is_if (S := (· = .nat t)) n0, is_some, reduceCtorEq, and_false, false_or, or_false, Value.nat.injEq,
        exists_and_left, exists_eq_left']
      by_cases hi : i < n
      · simp only [get_row (hx.1 ▸ hi), get_row (hy.1 ▸ hi), xor_value (hx.at_lt i) (hy.at_lt i), Option.bind_some, eq_value, eq_yes, Value.nat.injEq,
          exists_eq_right']
        exact or_congr_left (and_congr_right fun _ => and_congr_right fun e => by rw [e, sumTo_succ]; rfl)
      · simp only [hi, false_and]) 0).1 h
  obtain rfl : vs = ((List.range n).map g).map .nat := List.ext_getElem (by simp [hl]) fun i h₁ h₂ => by
    have := key i (Nat.zero_le i) (by omega)
    rw [get_nat, List.getElem?_eq_getElem h₁] at this
    simpa using this
  have e : ∀ i, i < n → at_ ((List.range n).map g) i = g i := fun i hi => by simp [at_, hi]
  refine ⟨_, rfl, by simp, e, ?_⟩
  rw [sumTo_congr e, ht]
  rcases hd with ⟨⟨_, _, h, h', _⟩, _, _, h1, h2, h3⟩ | ⟨⟨_, h, h'⟩, _⟩
  · cases h1; cases h2; exact .inr h3
  · cases h; cases h'; exact .inl rfl

/-- Up to row p of the list: all are binary words, and each choice S among the first j rows of G has its sum there, with no one or at least d. -/
def Listed (n d : Nat) (G : List (List Nat)) (W : Value) (j p : Nat) : Prop :=
  (∀ k, k < p → ∃ z, W⟦k⟧ = row z ∧ Binary n z) ∧
  ∀ S, ∃ k, k < p ∧ ∃ z, W⟦k⟧ = row z ∧ (∀ i, i < n → at_ z i = part G S i j) ∧ (sumTo (at_ z) n = 0 ∨ d ≤ sumTo (at_ z) n)

theorem pairLoop_yes {n d p : Nat} {W Y : Value} (h : Is Yes (program.value 17 [W, Y, .nat p, .nat p, .nat n, .nat d, .nat 0])) :
    ∀ k, k < p → Is Yes (program.value 16 [W⟦k⟧, Y, W⟦p + k⟧, .nat n, .nat d]) :=
  (loop_all (n := p) (F := fun k => Is Yes (program.value 17 [W, Y, .nat p, .nat p, .nat n, .nat d, .nat k])) fun k => by
    open_body pairLoopBody; judge).1 h

/-- One more row of G: the second half of the list is the first half plus this row. -/
theorem listed_next {n d j p : Nat} {G : List (List Nat)} {W : Value} (hG : ∀ w ∈ G, Binary n w) (hj : j < G.length) (h : Listed n d G W j p)
    (hp : Is Yes (program.value 17 [W, row (G[j]?.getD []), .nat p, .nat p, .nat n, .nat d, .nat 0])) : Listed n d G W (j + 1) (p + p) := by
  have hr := row_binary hG hj
  have new : ∀ k, k < p → ∀ x, W⟦k⟧ = row x → Binary n x → _ := fun k hk x hx hb => plainPair_yes hb hr (hx ▸ pairLoop_yes hp k hk)
  constructor
  · intro k hk
    by_cases h' : k < p
    · exact h.1 k h'
    · obtain ⟨x, hx, hb⟩ := h.1 (k - p) (by omega)
      obtain ⟨z, hz, hl, hs, _⟩ := new (k - p) (by omega) x hx hb
      rw [show p + (k - p) = k by omega] at hz
      exact ⟨z, hz, binary_of hl fun i hi => by rw [hs i hi]; exact Nat.mod_lt _ (by omega)⟩
  · intro S
    obtain ⟨k, hk, x, hx, hs, hd⟩ := h.2 S
    by_cases hS : S j
    · obtain ⟨x', hx', hb⟩ := h.1 k hk
      rw [← row_inj (hx.symm.trans hx')] at hb
      obtain ⟨z, hz, _, hs', hd'⟩ := new k hk x hx hb
      exact ⟨p + k, by omega, z, hz, fun i hi => by rw [hs' i hi, hs i hi, part_succ]; simp [hS], hd'⟩
    · exact ⟨k, by omega, x, hx, fun i hi => by rw [hs i hi, part_succ]; simp [hS, Nat.mod_eq_of_lt part_lt], hd⟩

theorem blocks_yes {n d : Nat} {G : List (List Nat)} {W : Value} (hG : ∀ w ∈ G, Binary n w) (j p : Nat) (h : Listed n d G W j p)
    (hb : Is Yes (program.value 18 [W, rows G, .nat n, .nat G.length, .nat d, .nat j, .nat p])) (S : Nat → Bool) :
    ones n G S = 0 ∨ d ≤ ones n G S := by
  revert hb
  open_body blocksBody; judge
  rintro (⟨hj, h', hb⟩ | ⟨rfl, _⟩)
  · rw [get_rows hj] at h'
    exact blocks_yes hG (j + 1) (p + p) (listed_next hG hj h h') hb S
  · obtain ⟨k, _, z, _, hs, hd⟩ := h.2 S
    rwa [sumTo_congr hs] at hd
termination_by G.length - j

theorem plain_shown {n d : Nat} {G : List (List Nat)} {W : Value} (hG : ∀ w ∈ G, Binary n w) {S : Value → Prop} (h0 : ¬ S .none)
    (h1 : ∀ {p}, ¬ S (.case ⟨"truth", 2⟩ 0 p)) (h : Is S (program.value 19 [rows G, .nat n, .nat G.length, .nat d, W])) :
    ∀ T, ones n G T = 0 ∨ d ≤ ones n G T := by
  revert h
  open_body plainBody
  simp only [pow2_value, Option.bind_some, is_if h0, is_some, h1, and_false, false_or]
  rintro ⟨_, hv, hw, hb, _⟩
  obtain ⟨z, hz, hbz⟩ := vec_yes hv
  rw [hz, weight_value hbz.1, Option.bind_some, Option.bind_some, eq_value, eq_yes] at hw
  obtain ⟨_, h, h'⟩ := hw
  cases h'; injection h with h
  refine blocks_yes hG 0 1 ⟨fun k hk => ?_, fun S => ⟨0, by omega, z, hz, fun i hi => sumTo_eq_zero.1 h i hi, .inl h⟩⟩ hb
  rw [show k = 0 by omega]; exact ⟨z, hz, hbz⟩

/-! ## The whole program -/

/-- The answer that says: d is the least distance. -/
def yes : Value := .case ⟨"code", 4⟩ 0 (.tuple [])
/-- The input of the program: words of n places, the rows G, the number d offered, the kind 0 of question, and a certificate of two parts. -/
def question (n : Nat) (G : List (List Nat)) (d : Nat) (witness lower : Value) : Value := .tuple [.nat n, rows G, .nat d, .nat 0, witness, lower]

def Shown (w : Value) : Prop := w = yes

theorem shown {j p} : Shown (.case ⟨"code", 4⟩ j p) ↔ j = 0 ∧ p = .tuple [] := by simp [Shown, yes]
theorem not_shown_none : ¬ Shown .none := by simp [Shown, yes, Value.none, option]
theorem not_shown_no {p} : ¬ Shown (.case ⟨"truth", 2⟩ 0 p) := by simp [Shown, yes]

/-- The check for the other kind of certificate never gives this answer. -/
theorem strong_not {a b c d e} : ¬ Is Shown (program.value 36 [a, b, c, d, e]) := by
  open_body strongBody
  simp only [is_if not_shown_none, is_bind, is_some, not_shown_no, shown, Nat.add_one_ne_zero, false_and, and_false, or_false, not_false_eq_true]

theorem check_yes {v : Value} (h : program.value 37 [v] = some yes) :
    ∃ n G d w l, v = question n G d w l ∧ (∀ r ∈ G, Binary n r) ∧ Least n G d := by
  have h : Is Shown (program.value 37 [v]) := ⟨_, h, rfl⟩
  revert h
  open_body checkBody
  simp only [is_if not_shown_none, is_bind, is_some, not_shown_no, shown, strong_not, Nat.add_one_ne_zero, false_and, and_false, false_or, or_false,
    eq_yes, le_yes, lt_yes, eq_no, length_nat]
  rintro ⟨⟨_, ⟨vs, rfl, hl⟩, h6⟩, ⟨_, n, _, hn, _⟩, -, ⟨_, d, _, hd, _⟩, -, hG, -, ⟨_, _, h0, hd', hp⟩, w, hw, -, -, ⟨t, rfl, ht⟩, ⟨_, hk, h'⟩, h''⟩
  cases h6; cases h'; cases h0
  obtain ⟨a, b, c, k, e, f, rfl⟩ : ∃ a b c k e f, vs = [a, b, c, k, e, f] := by
    rcases vs with _ | ⟨a, _ | ⟨b, _ | ⟨c, _ | ⟨k, _ | ⟨e, _ | ⟨f, _ | ⟨g, vs⟩⟩⟩⟩⟩⟩⟩ <;> simp at hl ⊢
  simp only [getEvent, List.getElem?_cons_zero, List.getElem?_cons_succ] at hn hd hd' hG hw ht hk h''
  subst hn hd hk
  cases hd'; cases ht
  cases b with
  | nat _ | «case» _ _ _ =>
    revert hG; open_body matrixBody; judge
    rintro ⟨⟨_, ⟨_, h, _⟩, _⟩, _⟩; cases h
  | tuple vs =>
    obtain ⟨G, h, hl, hb⟩ := matrix_yes hG
    rw [h] at hw h''
    simp only [rows, lengthEvent, List.length_map] at hw h''
    obtain ⟨S, hS⟩ := wordProof_nat hb hw
    exact ⟨n, G, d, e, f, by rw [h]; rfl, hb, least_of_ones hp hS (plain_shown hb not_shown_none not_shown_no h'')⟩

/-- **A yes of program 13 means that d is the least distance of the code.** -/
theorem distanceRun (σ : Schedule) (v : Value) (k : Pair) (o : Outcome) (h : Runs program σ v k o) (hy : o.result = .returned yes) :
    ∃ n G d w l, v = question n G d w l ∧ (∀ r ∈ G, Binary n r) ∧ Least n G d :=
  check_yes (value_of_run h hy)

/-! ## The edition lets the program in -/

theorem admitted13 : program.admitted = true := by decide +kernel
theorem screened13 : program.screened = true := by decide +kernel
/-- With every input whose cases are those of the program. -/
theorem enters_code (x : Value) : program.enters none x = x.ok program := by
  simp [Program.enters, admitted13, screened13, Program.scheduleOk]

/-! ## The main definitions once true, once false -/

example : word 3 [[1, 1, 0], [0, 1, 1]] (fun _ => true) = [1, 0, 1] ∧ word 3 [[1, 1, 0], [0, 1, 1]] (fun _ => false) = [0, 0, 0] := by decide
example : distance [1, 0, 1] [1, 1, 0] = 2 ∧ distance [1, 0, 1] [1, 0, 1] = 0 := by decide
example : Binary 2 [0, 1] ∧ ¬ Binary 2 [0, 1, 1] ∧ ¬ Binary 2 [0, 2] := by simp [Binary]

/-- The two inputs of the shelf, computed step by step by the kernel, with the shelf's answers and prices. -/
theorem returns3 : Returns program (question 3 [[1, 1, 1]] 3 (rows [[1], [1, 1, 1]]) (rows [[0, 0, 0], [1, 1, 1]])) yes ⟨4115, 256⟩ :=
  returns_of_computed (n := 6000) (k := ⟨10000, 1000⟩) (by exact rfl)
theorem refuses4 : Returns program (question 3 [[1, 1, 1]] 4 (rows [[1], [1, 1, 1]]) (rows [[0, 0, 0], [1, 1, 1]])) (.case truth 0 .empty) ⟨2293, 143⟩ :=
  returns_of_computed (n := 4000) (k := ⟨10000, 1000⟩) (by exact rfl)

/-- A code with two equal rows: the list has each word twice. And the same with one place of the list changed. -/
def twice (b : Nat) : Value := question 3 [[1, 1, 0], [1, 1, 0]] 2 (rows [[1, 0], [1, 1, 0]]) (rows [[0, 0, 0], [1, 1, 0], [1, 1, 0], [0, 0, b]])
theorem returnsTwice : ∃ p, Returns program (twice 0) yes p := ⟨_, returns_of_computed (n := 9000) (k := ⟨10000, 1000⟩) (by exact rfl)⟩
theorem refusesTwice : ∃ p, Returns program (twice 1) .none p := ⟨_, returns_of_computed (n := 9000) (k := ⟨10000, 1000⟩) (by exact rfl)⟩

theorem least_of_returns {n G d w l p} (h : Returns program (question n G d w l) yes p) : Least n G d := by
  obtain ⟨o, ho, _, h, _⟩ := h p
  obtain ⟨_, _, _, _, _, e, _, hl⟩ := distanceRun _ _ _ _ ho (h ⟨Nat.le_refl _, Nat.le_refl _⟩).1
  simp only [question, Value.tuple.injEq, List.cons.injEq, Value.nat.injEq] at e
  obtain ⟨rfl, hG, rfl, _⟩ := e
  rwa [rows_inj hG]
example : Least 3 [[1, 1, 1]] 3 := least_of_returns returns3
example : Least 3 [[1, 1, 0], [1, 1, 0]] 2 := let ⟨_, h⟩ := returnsTwice; least_of_returns h

/-- A code has at most one least distance; with no row, or with words of no place, it has none. So there is no yes then. -/
theorem Least.unique {n G d e} (h : Least n G d) (h' : Least n G e) : d = e := by
  obtain ⟨⟨S, T, hne, rfl⟩, h⟩ := h
  obtain ⟨⟨S', T', hne', rfl⟩, h'⟩ := h'
  exact Nat.le_antisymm (h _ _ hne') (h' _ _ hne)
example : ¬ Least 3 [[1, 1, 1]] 2 := fun h => absurd (h.unique (least_of_returns returns3)) (by decide)
theorem least_pos {n G d} (h : Least n G d) : 0 < d ∧ 0 < n ∧ G ≠ [] := by
  obtain ⟨⟨S, T, hne, rfl⟩, _⟩ := h
  refine ⟨Nat.pos_of_ne_zero fun h => hne (same_word.1 (distance_ones ▸ h)), Nat.pos_of_ne_zero ?_, ?_⟩
  · rintro rfl; exact hne rfl
  · rintro rfl; exact hne rfl
/-- No certificate gets a yes for the distance 4, with any allowance and any schedule. -/
example (w l : Value) : ¬ ∃ σ k o, Runs program σ (question 3 [[1, 1, 1]] 4 w l) k o ∧ o.result = .returned yes := by
  rintro ⟨σ, k, o, h, hy⟩
  obtain ⟨_, _, _, _, _, e, _, hl⟩ := distanceRun σ _ k o h hy
  simp only [question, Value.tuple.injEq, List.cons.injEq, Value.nat.injEq] at e
  obtain ⟨rfl, hG, rfl, _⟩ := e
  rw [← rows_inj hG] at hl
  exact absurd (hl.unique (least_of_returns returns3)) (by decide)

end LoomE3.ShelfCode
