import NetComplete
/- PROPOSED. The statements about the sorting-network program and every definition under them, written out once more
   in plain Lean, with one true and one false case for each word. Nothing here uses the words of the proof files to
   say what they mean: `wires` and `after` below are this file's own copies. -/
open LoomE4
namespace NetPins
abbrev Net := List (Nat × Nat)
abbrev Sorted (xs : List Nat) : Prop := List.Pairwise (fun a b => a ≤ b) xs

/-! ## The words of the mathematics -/
/-- Every comparator (i,j) has i < j < n. -/
example (n : Nat) (cs : Net) : _root_.Net600.valid n cs ↔ ∀ c ∈ cs, c.1 < c.2 ∧ c.2 < n := Iff.rfl
example : _root_.Net600.valid 3 [(0,2)] := by intro c h; simp at h; subst h; decide
example : ¬ _root_.Net600.valid 3 [(2,0)] := fun h => absurd (h _ (List.mem_singleton.2 rfl)).1 (by decide)
example : ¬ _root_.Net600.valid 2 [(0,2)] := fun h => absurd (h _ (List.mem_singleton.2 rfl)).2 (by decide)

/-- One comparator: the smaller number to place i, the larger to place j, both read before. -/
def one (c : Nat × Nat) (xs : List Nat) : List Nat :=
  (xs.set c.1 (min (xs.getD c.1 0) (xs.getD c.2 0))).set c.2 (max (xs.getD c.1 0) (xs.getD c.2 0))
/-- The comparators in written order. -/
def after : Net → List Nat → List Nat
  | [], xs => xs
  | c :: cs, xs => after cs (one c xs)
example (c : Nat × Nat) (xs : List Nat) : _root_.Net600.step c xs = one c xs := rfl
theorem run_after (cs : Net) (xs : List Nat) : _root_.Net600.run cs xs = after cs xs := by
  induction cs generalizing xs with | nil => rfl | cons c cs ih => exact ih _
example : _root_.Net600.run [(0,1),(1,2)] [3,1,2] = [1,2,3] := by decide
example : _root_.Net600.run [(0,1)] [3,1,2] ≠ [1,2,3] := by decide

example (xs : List Nat) : _root_.Net600.SortedN xs ↔ ∀ i, i + 1 < xs.length → xs.getD i 0 ≤ xs.getD (i+1) 0 := Iff.rfl
theorem sortedN (xs : List Nat) : _root_.Net600.SortedN xs ↔ Sorted xs := _root_.Net600.sorted_pairwise xs
example : _root_.Net600.SortedN [1,1,2] := (sortedN _).2 (by decide)
example : ¬ _root_.Net600.SortedN [1,0] := fun h => absurd ((sortedN _).1 h) (by decide)

example (xs : List Nat) : _root_.Net600.binary xs ↔ ∀ x ∈ xs, x ≤ 1 := Iff.rfl
example : _root_.Net600.binary [0,1] := by intro x h; simp at h; omega
example : ¬ _root_.Net600.binary [2] := fun h => absurd (h 2 (List.mem_singleton.2 rfl)) (by decide)

example (n : Nat) (cs : Net) : _root_.Net600.sorts n cs ↔
    ∀ xs : List Nat, xs.length = n → _root_.Net600.SortedN (_root_.Net600.run cs xs) := Iff.rfl
example : _root_.Net600.sorts 2 [(0,1)] := by
  intro xs h
  match xs, h with
  | [a,b], _ => exact (sortedN _).2 (by simp [_root_.Net600.run, _root_.Net600.step, _root_.Net600.read]; omega)
example : ¬ _root_.Net600.sorts 2 [] := fun h => absurd ((sortedN _).1 (h [1,0] rfl)) (by decide)

/-- Wire i of question j holds binary place i of j. -/
example (n j : Nat) : _root_.Net600.inputBits n j = (List.range n).map fun i => if j.testBit i then 1 else 0 := rfl
example : _root_.Net600.inputBits 3 6 = [0,1,1] := by decide
example : _root_.Net600.inputBits 3 6 ≠ [1,1,0] := by decide

/-! ## The words of the program's side -/
example (n : Nat) (cs : Net) : Net600.question n cs =
    .tuple [.nat n, .tuple (cs.map fun c => .tuple [.nat c.1, .nat c.2])] := rfl
example : Net600.yes = .case ⟨"sorting", 2⟩ 0 (.tuple []) := rfl
example (j : Nat) : Net600.no j = .case ⟨"sorting", 2⟩ 1 (.nat j) := rfl
example : Net600.yes ≠ Net600.no 0 := by simp [Net600.yes, Net600.no]
example : Net600.program.entry = 16 ∧ Net600.program.defs.length = 17 ∧ Net600.program.declared = [⟨"sorting", 2⟩] := ⟨rfl, rfl, rfl⟩
theorem net_inj {cs ds : Net} (h : cs.map Net600.cmpVal = ds.map Net600.cmpVal) : cs = ds := by
  induction cs generalizing ds with
  | nil => cases ds <;> simp_all
  | cons c cs ih => cases ds with
    | nil => simp at h
    | cons d ds =>
      simp only [List.map_cons, List.cons.injEq, Net600.cmpVal, Value.tuple.injEq, Value.nat.injEq, and_true] at h
      rw [Prod.ext h.1.1 h.1.2, ih h.2]
/-- A question has one reading. -/
theorem question_inj {n m : Nat} {cs ds : Net} (h : Net600.question n cs = Net600.question m ds) : n = m ∧ cs = ds := by
  simp only [Net600.question, Net600.netVal, Value.tuple.injEq, List.cons.injEq, Value.nat.injEq, and_true] at h
  exact ⟨h.1, net_inj h.2⟩

/-! ## What a run is -/
example (P : Program) (σ : Schedule) (x : Value) (k : Pair) (o : Outcome) :
    Runs P σ x k o ↔ ∃ c, Reach P σ ⟨.enter x, [], k, []⟩ c ∧ LoomE4.step P σ c = .stop o := Iff.rfl
example (P : Program) (x v : Value) (p : Pair) : Returns P x v p ↔
    ∀ k, ∃ o, Runs P none x k o ∧ (∀ o', Runs P none x k o' → o' = o) ∧
      (p ≤ k → o.result = .returned v ∧ total o.trace = p ∧ k = p + o.bal) ∧
      (¬ p ≤ k → ∃ r, o.result = .cut r ∧ ((r.axis = .work ∧ k.W < p.W) ∨ (r.axis = .construction ∧ k.C < p.C))) := Iff.rfl

/-! ## The theorems -/
/-- Zeros and ones are enough. -/
example (n : Nat) (cs : Net) : (∀ xs : List Nat, xs.length = n → Sorted (after cs xs)) ↔
    ∀ xs : List Nat, xs.length = n → (∀ x ∈ xs, x ≤ 1) → Sorted (after cs xs) := by
  have h := _root_.Net600.zeroOne n cs
  simp only [_root_.Net600.sorts, _root_.Net600.binary, sortedN, run_after] at h
  exact h

/-- Any run whatever: input, allowance and interruption are arbitrary. -/
theorem any_run (σ : Schedule) (v : Value) (k : Pair) (out : Outcome) (h : Runs Net600.program σ v k out) (o : Value)
    (ho : out.result = .returned o) (ht : o = .case ⟨"sorting", 2⟩ 0 (.tuple []) ∨ ∃ j, o = .case ⟨"sorting", 2⟩ 1 (.nat j)) :
    ∃ (n : Nat) (cs : Net), v = .tuple [.nat n, .tuple (cs.map fun c => .tuple [.nat c.1, .nat c.2])] ∧
      (∀ c ∈ cs, c.1 < c.2 ∧ c.2 < n) ∧
      ((o = .case ⟨"sorting", 2⟩ 0 (.tuple []) ∧
          ∀ xs : List Nat, xs.length = n → (after cs xs).Perm xs ∧ Sorted (after cs xs)) ∨
       ∃ j, o = .case ⟨"sorting", 2⟩ 1 (.nat j) ∧ j < 2 ^ n ∧
          ¬ Sorted (after cs ((List.range n).map fun i => if j.testBit i then 1 else 0))) := by
  obtain ⟨n, cs, hv, hc, h⟩ := Net600.check_run_sound σ v k out h o ho ht
  refine ⟨n, cs, hv, hc, ?_⟩
  simp only [run_after] at h
  exact h.imp id fun ⟨j, hj, hl, _, _, hn⟩ => ⟨j, hj, hl, fun hs => hn ((sortedN _).2 hs)⟩

/-- A well formed question has a price from which on every uninterrupted run returns one of the two right answers. -/
theorem answered (n : Nat) (cs : Net) (hc : ∀ c ∈ cs, c.1 < c.2 ∧ c.2 < n) :
    ∃ o p, Returns Net600.program (.tuple [.nat n, .tuple (cs.map fun c => .tuple [.nat c.1, .nat c.2])]) o p ∧
      ((o = .case ⟨"sorting", 2⟩ 0 (.tuple []) ∧
          ∀ xs : List Nat, xs.length = n → (after cs xs).Perm xs ∧ Sorted (after cs xs)) ∨
       ∃ j, o = .case ⟨"sorting", 2⟩ 1 (.nat j) ∧ j < 2 ^ n ∧
          ¬ Sorted (after cs ((List.range n).map fun i => if j.testBit i then 1 else 0))) := by
  obtain ⟨o, p, hr, h⟩ := Net600.typed_returns n cs hc
  refine ⟨o, p, hr, ?_⟩
  simp only [run_after] at h
  exact h.imp id fun ⟨j, hj, hl, _, _, hn⟩ => ⟨j, hj, hl, fun hs => hn ((sortedN _).2 hs)⟩

/-- No answer about sorting for anything but a well formed question. -/
example (σ : Schedule) (v : Value) (k : Pair) (out : Outcome) (h : Runs Net600.program σ v k out)
    (hb : ∀ (n : Nat) (cs : Net), v = .tuple [.nat n, .tuple (cs.map fun c => .tuple [.nat c.1, .nat c.2])] →
      ¬ ∀ c ∈ cs, c.1 < c.2 ∧ c.2 < n) :
    ¬ ∃ o, out.result = .returned o ∧ (o = .case ⟨"sorting", 2⟩ 0 (.tuple []) ∨ ∃ j, o = .case ⟨"sorting", 2⟩ 1 (.nat j)) :=
  Net600.malformed_no_claim σ v k out h hb

/-! ## Both directions, which B leaves to the reader -/
/-- A valid network gets its yes, from some price on, exactly if it sorts every input; otherwise it gets a no. -/
theorem yes_iff (n : Nat) (cs : Net) (hc : ∀ c ∈ cs, c.1 < c.2 ∧ c.2 < n) :
    (∃ p, Returns Net600.program (Net600.question n cs) Net600.yes p) ↔
      ∀ xs : List Nat, xs.length = n → Sorted (after cs xs) := by
  obtain ⟨o, p, hr, h⟩ := answered n cs hc
  constructor
  · rintro ⟨q, hq⟩
    obtain ⟨rfl, _⟩ := Returns.unique hq hr
    rcases h with h | ⟨j, h, _⟩
    · exact fun xs hx => (h.2 xs hx).2
    · simp [Net600.yes] at h
  · intro hs
    rcases h with h | ⟨j, _, _, hn⟩
    · exact ⟨p, by have := h.1; subst this; exact hr⟩
    · exact absurd (hs _ (by simp)) hn
theorem no_iff (n : Nat) (cs : Net) (hc : ∀ c ∈ cs, c.1 < c.2 ∧ c.2 < n) :
    (∃ j p, Returns Net600.program (Net600.question n cs) (Net600.no j) p) ↔
      ¬ ∀ xs : List Nat, xs.length = n → Sorted (after cs xs) := by
  obtain ⟨o, p, hr, h⟩ := answered n cs hc
  constructor
  · rintro ⟨j, q, hq⟩ hs
    obtain ⟨p', hy⟩ := (yes_iff n cs hc).2 hs
    have := (Returns.unique hq hy).1
    simp [Net600.yes, Net600.no] at this
  · intro hs
    rcases h with h | ⟨j, h, _⟩
    · exact absurd (fun xs hx => (h.2 xs hx).2) hs
    · exact ⟨j, p, by subst h; exact hr⟩
/-- On a well formed question any run that returns, interrupted plan or not, returns one of the two answers. -/
theorem only_two (n : Nat) (cs : Net) (hc : ∀ c ∈ cs, c.1 < c.2 ∧ c.2 < n) (σ : Schedule) (k : Pair) (out : Outcome)
    (h : Runs Net600.program σ (Net600.question n cs) k out) (o : Value) (ho : out.result = .returned o) :
    o = Net600.yes ∨ ∃ j, o = Net600.no j := by
  obtain ⟨o', p, hr, hs⟩ := answered n cs hc
  obtain ⟨out', hq, _, hp, _⟩ := hr p
  have he := (value_of_run h ho).symm.trans (value_of_run hq (hp ⟨Nat.le_refl _, Nat.le_refl _⟩).1)
  rw [Option.some.inj he]
  exact hs.imp And.left fun ⟨j, h, _⟩ => ⟨j, h⟩
#print axioms any_run
#print axioms only_two
#print axioms answered
#print axioms yes_iff
#print axioms no_iff
#print axioms question_inj
end NetPins
