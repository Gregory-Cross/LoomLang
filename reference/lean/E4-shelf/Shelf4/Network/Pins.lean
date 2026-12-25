import Shelf4.Network.Answered
/-
The theorems and every word in them, said once more in plain Lean, with a true and a false case for each word. The files before this one
would still build if a definition or a statement were emptied; this one doesn't. `one` and `after` are its own copies of `step` and `run`.
What the program is, `checks/Audit.lean` compares. `Shelf4.lean` does not name this file: `checks/check.py` builds it after the rest.
-/
namespace LoomE4.Network.Pins

abbrev Net := List (Nat × Nat)
abbrev Sorted (xs : List Nat) : Prop := List.Pairwise (fun a b => a ≤ b) xs

/-! ## The words of the mathematics -/

/-- Every comparator (i,j) has i < j < n. -/
example (n : Nat) (cs : Net) : valid n cs ↔ ∀ c ∈ cs, c.1 < c.2 ∧ c.2 < n := Iff.rfl
example : valid 3 [(0,2)] := by intro c h; simp at h; subst h; decide
example : ¬ valid 3 [(2,0)] := fun h => absurd (h _ (List.mem_singleton.2 rfl)).1 (by decide)
example : ¬ valid 2 [(0,2)] := fun h => absurd (h _ (List.mem_singleton.2 rfl)).2 (by decide)

/-- One comparator: the smaller number to place i, the larger to place j, both read before. -/
def one (c : Nat × Nat) (xs : List Nat) : List Nat :=
  (xs.set c.1 (min (xs.getD c.1 0) (xs.getD c.2 0))).set c.2 (max (xs.getD c.1 0) (xs.getD c.2 0))

/-- The comparators in written order. -/
def after : Net → List Nat → List Nat
  | [], xs => xs
  | c :: cs, xs => after cs (one c xs)
example (c : Nat × Nat) (xs : List Nat) : step c xs = one c xs := rfl
theorem run_after (cs : Net) (xs : List Nat) : run cs xs = after cs xs := by
  induction cs generalizing xs with | nil => rfl | cons c cs ih => exact ih _
example : run [(0,1),(1,2)] [3,1,2] = [1,2,3] := by decide
example : run [(0,1)] [3,1,2] ≠ [1,2,3] := by decide

example (xs : List Nat) : SortedN xs ↔ ∀ i, i + 1 < xs.length → xs.getD i 0 ≤ xs.getD (i+1) 0 := Iff.rfl
theorem sortedN (xs : List Nat) : SortedN xs ↔ Sorted xs := sorted_pairwise xs
example : SortedN [1,1,2] := (sortedN _).2 (by decide)
example : ¬ SortedN [1,0] := fun h => absurd ((sortedN _).1 h) (by decide)

example (xs : List Nat) : binary xs ↔ ∀ x ∈ xs, x ≤ 1 := Iff.rfl
example : binary [0,1] := by intro x h; simp at h; omega
example : ¬ binary [2] := fun h => absurd (h 2 (List.mem_singleton.2 rfl)) (by decide)

example (n : Nat) (cs : Net) : sorts n cs ↔
    ∀ xs : List Nat, xs.length = n → SortedN (run cs xs) := Iff.rfl
example : sorts 2 [(0,1)] := by
  intro xs h
  match xs, h with
  | [a,b], _ => exact (sortedN _).2 (by simp [run, step, read]; omega)
example : ¬ sorts 2 [] := fun h => absurd ((sortedN _).1 (h [1,0] rfl)) (by decide)

/-- Wire i of question j holds binary place i of j. -/
example (n j : Nat) : inputBits n j = (List.range n).map fun i => if j.testBit i then 1 else 0 := rfl
example : inputBits 3 6 = [0,1,1] := by decide
example : inputBits 3 6 ≠ [1,1,0] := by decide

/-! ## The words of the program's side -/
example (n : Nat) (cs : Net) : question n cs =
    .tuple [.nat n, .tuple (cs.map fun c => .tuple [.nat c.1, .nat c.2])] := rfl
example : yes = .case ⟨"sorting", 2⟩ 0 (.tuple []) := rfl
example (j : Nat) : no j = .case ⟨"sorting", 2⟩ 1 (.nat j) := rfl
example : yes ≠ no 0 := by simp [yes, no]
example : program.entry = 16 ∧ program.defs.length = 17 ∧ program.declared = [⟨"sorting", 2⟩] := ⟨rfl, rfl, rfl⟩
theorem net_inj {cs ds : Net} (h : cs.map cmpVal = ds.map cmpVal) : cs = ds := by
  induction cs generalizing ds with
  | nil => cases ds <;> simp_all
  | cons c cs ih => cases ds with
    | nil => simp at h
    | cons d ds =>
      simp only [List.map_cons, List.cons.injEq, cmpVal, Value.tuple.injEq, Value.nat.injEq, and_true] at h
      rw [Prod.ext h.1.1 h.1.2, ih h.2]

/-- A question has one reading. -/
theorem question_inj {n m : Nat} {cs ds : Net} (h : question n cs = question m ds) : n = m ∧ cs = ds := by
  simp only [question, netVal, Value.tuple.injEq, List.cons.injEq, Value.nat.injEq, and_true] at h
  exact ⟨h.1, net_inj h.2⟩

/-! ## What a run is -/
example (P : Program) (σ : Schedule) (x : Value) (k : Pair) (o : Outcome) :
    Runs P σ x k o ↔ ∃ c, Reach P σ ⟨.enter x, [], k, []⟩ c ∧ LoomE4.step P σ c = .stop o := Iff.rfl
example (P : Program) (x v : Value) (p : Pair) : Returns P x v p ↔
    ∀ k, ∃ o, Runs P none x k o ∧ (∀ o', Runs P none x k o' → o' = o) ∧
      (p ≤ k → o.result = .returned v ∧ total o.trace = p ∧ k = p + o.bal) ∧
      (¬ p ≤ k → ∃ r, o.result = .cut r ∧ ((r.axis = .work ∧ k.W < p.W) ∨ (r.axis = .construction ∧ k.C < p.C))) := Iff.rfl

/-! ## The theorems -/

example : program.admitted = true ∧ program.screened = true := ⟨admitted, screened⟩

/-- Zeros and ones are enough. -/
example (n : Nat) (cs : Net) : (∀ xs : List Nat, xs.length = n → Sorted (after cs xs)) ↔
    ∀ xs : List Nat, xs.length = n → (∀ x ∈ xs, x ≤ 1) → Sorted (after cs xs) := by
  have h := zeroOne n cs
  simp only [sorts, binary, sortedN, run_after] at h
  exact h

/-- Any run whatever: input, allowance and interruption are arbitrary. -/
theorem any_run (σ : Schedule) (v : Value) (k : Pair) (out : Outcome) (h : Runs program σ v k out) (o : Value)
    (ho : out.result = .returned o) (ht : o = .case ⟨"sorting", 2⟩ 0 (.tuple []) ∨ ∃ j, o = .case ⟨"sorting", 2⟩ 1 (.nat j)) :
    ∃ (n : Nat) (cs : Net), v = .tuple [.nat n, .tuple (cs.map fun c => .tuple [.nat c.1, .nat c.2])] ∧
      (∀ c ∈ cs, c.1 < c.2 ∧ c.2 < n) ∧
      ((o = .case ⟨"sorting", 2⟩ 0 (.tuple []) ∧
          ∀ xs : List Nat, xs.length = n → (after cs xs).Perm xs ∧ Sorted (after cs xs)) ∨
       ∃ j, o = .case ⟨"sorting", 2⟩ 1 (.nat j) ∧ j < 2 ^ n ∧
          ¬ Sorted (after cs ((List.range n).map fun i => if j.testBit i then 1 else 0))) := by
  obtain ⟨n, cs, hv, hc, h⟩ := check_run_sound σ v k out h o ho ht
  refine ⟨n, cs, hv, hc, ?_⟩
  simp only [run_after] at h
  exact h.imp id fun ⟨j, hj, hl, _, _, hn⟩ => ⟨j, hj, hl, fun hs => hn ((sortedN _).2 hs)⟩

/-- A well formed question has a price from which on every uninterrupted run returns one of the two right answers. -/
theorem answered (n : Nat) (cs : Net) (hc : ∀ c ∈ cs, c.1 < c.2 ∧ c.2 < n) :
    ∃ o p, Returns program (.tuple [.nat n, .tuple (cs.map fun c => .tuple [.nat c.1, .nat c.2])]) o p ∧
      ((o = .case ⟨"sorting", 2⟩ 0 (.tuple []) ∧
          ∀ xs : List Nat, xs.length = n → (after cs xs).Perm xs ∧ Sorted (after cs xs)) ∨
       ∃ j, o = .case ⟨"sorting", 2⟩ 1 (.nat j) ∧ j < 2 ^ n ∧
          ¬ Sorted (after cs ((List.range n).map fun i => if j.testBit i then 1 else 0))) := by
  obtain ⟨o, p, hr, h⟩ := typed_returns n cs hc
  refine ⟨o, p, hr, ?_⟩
  simp only [run_after] at h
  exact h.imp id fun ⟨j, hj, hl, _, _, hn⟩ => ⟨j, hj, hl, fun hs => hn ((sortedN _).2 hs)⟩

/-- No answer about sorting for anything but a well formed question. -/
example (σ : Schedule) (v : Value) (k : Pair) (out : Outcome) (h : Runs program σ v k out)
    (hb : ∀ (n : Nat) (cs : Net), v = .tuple [.nat n, .tuple (cs.map fun c => .tuple [.nat c.1, .nat c.2])] →
      ¬ ∀ c ∈ cs, c.1 < c.2 ∧ c.2 < n) :
    ¬ ∃ o, out.result = .returned o ∧ (o = .case ⟨"sorting", 2⟩ 0 (.tuple []) ∨ ∃ j, o = .case ⟨"sorting", 2⟩ 1 (.nat j)) :=
  malformed_no_claim σ v k out h hb

/-! ## Both directions -/

/-- A valid network gets its yes, from some price on, exactly if it sorts every input; otherwise it gets a no. -/
theorem yes_iff (n : Nat) (cs : Net) (hc : ∀ c ∈ cs, c.1 < c.2 ∧ c.2 < n) :
    (∃ p, Returns program (question n cs) yes p) ↔
      ∀ xs : List Nat, xs.length = n → Sorted (after cs xs) := by
  obtain ⟨o, p, hr, h⟩ := answered n cs hc
  constructor
  · rintro ⟨q, hq⟩
    obtain ⟨rfl, _⟩ := Returns.unique hq hr
    rcases h with h | ⟨j, h, _⟩
    · exact fun xs hx => (h.2 xs hx).2
    · simp [yes] at h
  · intro hs
    rcases h with h | ⟨j, _, _, hn⟩
    · exact ⟨p, by have := h.1; subst this; exact hr⟩
    · exact absurd (hs _ (by simp)) hn
theorem no_iff (n : Nat) (cs : Net) (hc : ∀ c ∈ cs, c.1 < c.2 ∧ c.2 < n) :
    (∃ j p, Returns program (question n cs) (no j) p) ↔
      ¬ ∀ xs : List Nat, xs.length = n → Sorted (after cs xs) := by
  obtain ⟨o, p, hr, h⟩ := answered n cs hc
  constructor
  · rintro ⟨j, q, hq⟩ hs
    obtain ⟨p', hy⟩ := (yes_iff n cs hc).2 hs
    have := (Returns.unique hq hy).1
    simp [yes, no] at this
  · intro hs
    rcases h with h | ⟨j, h, _⟩
    · exact absurd (fun xs hx => (h.2 xs hx).2) hs
    · exact ⟨j, p, by subst h; exact hr⟩

/-- On a well formed question any run that returns, interrupted plan or not, returns one of the two answers. -/
theorem only_two (n : Nat) (cs : Net) (hc : ∀ c ∈ cs, c.1 < c.2 ∧ c.2 < n) (σ : Schedule) (k : Pair) (out : Outcome)
    (h : Runs program σ (question n cs) k out) (o : Value) (ho : out.result = .returned o) :
    o = yes ∨ ∃ j, o = no j := by
  obtain ⟨o', p, hr, hs⟩ := answered n cs hc
  obtain ⟨out', hq, _, hp, _⟩ := hr p
  have he := (value_of_run h ho).symm.trans (value_of_run hq (hp ⟨Nat.le_refl _, Nat.le_refl _⟩).1)
  rw [Option.some.inj he]
  exact hs.imp And.left fun ⟨j, h, _⟩ => ⟨j, h⟩
/-! ## No axiom beyond Lean's three -/

/-- info: 'LoomE4.Network.Pins.any_run' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms any_run
/-- info: 'LoomE4.Network.Pins.answered' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms answered
/-- info: 'LoomE4.Network.Pins.yes_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms yes_iff
/-- info: 'LoomE4.Network.Pins.no_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms no_iff
/-- info: 'LoomE4.Network.Pins.only_two' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms only_two
/-- info: 'LoomE4.Network.malformed_no_claim' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms malformed_no_claim
/-- info: 'LoomE4.Network.zeroOne' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in #print axioms zeroOne

end LoomE4.Network.Pins
