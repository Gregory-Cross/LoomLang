import Shelf.Prime.Tree
/-
Program 08 of the shelf: a yes means prime. The statements are `primeRun`, `yes_iff_good` and `accepts`; the examples at the end show for
each definition in them a case where it holds and one where it doesn't.
-/
namespace LoomE3.ShelfPrime
set_option maxRecDepth 100000

theorem check_def (vs) : program.value 10 vs = ev program.value vs checkBody := value_plain rfl rfl

/-! ## The program -/

/-- The answer that says: n is prime. -/
def yes : Value := .case ⟨"prime", 1⟩ 0 (.tuple [])
/-- The input of the program: a number, and a certificate c offered for "it is prime". -/
def question (n : Nat) (c : Value) : Value := .tuple [.nat n, .case ⟨"claim", 3⟩ 0 c]

/-- The yes as a property of answers. -/
def Shown (w : Value) : Prop := w = yes

/-- Whatever the input v is: the program's value is the yes exactly if v is a question whose certificate `prime` accepts. -/
theorem check_iff (v : Value) : program.value 10 [v] = some yes ↔ ∃ n c, v = question n c ∧ Is Yes (program.value 9 [.nat n, c]) := by
  have h0 : ¬ Shown .none := by simp [Shown, yes, Value.none, option]
  have h1 {p} : ¬ Shown (.case ⟨"truth", 2⟩ 0 p) := by simp [Shown, yes]
  have h2 : ¬ Shown (.case ⟨"composite", 1⟩ 0 (.tuple [])) := by simp [Shown, yes]
  have h3 : ¬ Shown (.case ⟨"unknown", 1⟩ 0 (.tuple [])) := by simp [Shown, yes]
  have h4 : Shown (.case ⟨"prime", 1⟩ 0 (.tuple [])) := rfl
  rw [show program.value 10 [v] = some yes ↔ Is Shown (program.value 10 [v]) by simp [Is, Shown], check_def, checkBody]
  read
  simp only [is_test h0 (mt is_some.1 h1), is_onCase h0, tag_eq, length_nat, Value.nat.injEq]
  constructor
  · rintro ⟨_, _, ⟨vs, rfl, rfl⟩, rfl, hl, n, _, hn, _, _, j, c, hc, h⟩
    obtain ⟨a, b, rfl⟩ : ∃ a b, vs = [a, b] := by
      rcases vs with _ | ⟨a, _ | ⟨b, _ | ⟨c, vs⟩⟩⟩ <;> simp at hl ⊢
    cases hn; cases hc
    split at h
    · subst_vars
      exact ⟨n, c, rfl, ((is_guard h0 (mt is_some.1 h1)).1 h).1⟩
    · repeat' split at h
      · simp only [is_test h0 (mt is_some.1 h1), is_bind, is_some, h2, and_false, exists_false] at h
      · simp only [is_test h0 (mt is_some.1 h1), is_some, h3, and_false, exists_false] at h
      · exact absurd h is_none
  · rintro ⟨n, c, rfl, h⟩
    refine ⟨2, 2, ⟨_, rfl, rfl⟩, rfl, rfl, n, 0, rfl, rfl, by rw [tag_ge]; omega, 0, c, rfl, ?_⟩
    simp only [ite_true]
    exact (is_guard h0 (mt is_some.1 h1)).2 ⟨h, is_some.2 h4⟩

/-- **A yes of program 08 means prime.** -/
theorem primeRun (σ : Schedule) (v : Value) (k : Pair) (o : Outcome) (h : Runs program σ v k o) (hy : o.result = .returned yes) :
    ∃ n c, v = question n c ∧ PrimeNat n := by
  obtain ⟨n, c, hv, h⟩ := (check_iff v).1 (value_of_run h hy)
  exact ⟨n, c, hv, good_prime (good_of_yes n c h)⟩

/-- Exactly the right certificates get the yes, from some allowance. Which allowances are enough is said by `accepts`; below its price even a right
certificate gets none. -/
theorem yes_iff_good (v : Value) : (∃ σ k o, Runs program σ v k o ∧ o.result = .returned yes) ↔ ∃ n c, v = question n c ∧ Good n c := by
  rw [← value_iff_run]
  exact (check_iff v).trans ⟨fun ⟨n, c, h, h'⟩ => ⟨n, c, h, good_of_yes n c h'⟩, fun ⟨n, c, h, h'⟩ => ⟨n, c, h, yes_of_good h'⟩⟩

/-- With a right certificate the program returns the yes, at some price: every allowance that covers it is enough. -/
theorem accepts {n : Nat} {c : Value} (h : Good n c) : ∃ p, Returns program (question n c) yes p :=
  returns_of_value ((check_iff _).2 ⟨n, c, rfl, yes_of_good h⟩)

/-! ## The edition lets the program in -/

theorem admitted08 : program.admitted = true := by decide +kernel
theorem screened08 : program.screened = true := by decide +kernel

/-- With every input whose cases are those of the program. -/
theorem enters_prime (x : Value) : program.enters none x = x.ok program := by
  simp [Program.enters, admitted08, screened08, Program.scheduleOk]

theorem all_ok {P : Program} {vs : List Value} (h : ∀ (i : Nat) (v : Value), vs[i]? = some v → v.ok P = true) : Value.allOk P vs = true := by
  rw [Value.allOk_iff]; intro v hv
  obtain ⟨i, h'⟩ := List.mem_iff_getElem?.1 hv
  exact h i v h'

/-- So with every question that has a right certificate. -/
theorem enters_good {n c} (h : Good n c) : program.enters none (question n c) = true := by
  have key : c.ok program = true := by
    refine Good.rec (motive_1 := fun _ c _ => c.ok program = true)
      (motive_2 := fun _ _ fs i _ _ _ => ∀ j v, i ≤ j → fs[j]? = some v → v.ok program = true) rfl ?_ ?_ ?_ h
    · intro n g fs _ _ _ _ _ _ ih
      have : Value.allOk program fs = true := all_ok fun i v => ih i v (Nat.zero_le i)
      simp only [Value.ok, Value.allOk, this]; rfl
    · intro n g fs prev j v hj hv
      rw [List.getElem?_eq_none hj] at hv; cases hv
    · intro n g fs i prev acc q k t c hr _ _ _ _ _ _ _ ihc ihr j v hj hv
      by_cases h : j = i
      · subst h; rw [hr] at hv; cases hv; simp [Value.ok, Value.allOk, ihc]
      · exact ihr j v (by omega) hv
  rw [enters_prime]; simp only [question, Value.ok, Value.allOk, key]; rfl

/-! ## Each definition once true, once false -/

example : PrimeNat 7 := by
  refine ⟨by omega, fun d hd => ?_⟩
  have := Nat.le_of_dvd (by omega) hd
  have : ∀ d ≤ 7, d ∣ 7 → d = 1 ∨ d = 7 := by decide
  exact this d (by omega) hd
example : ¬ PrimeNat 0 ∧ ¬ PrimeNat 1 ∧ ¬ PrimeNat 9 :=
  ⟨fun h => absurd h.1 (by omega), fun h => absurd h.1 (by omega), fun h => absurd (h.2 3 ⟨3, rfl⟩) (by omega)⟩

/-- Certificates as the shelf writes them. -/
def leaf : Value := .case ⟨"pcert", 2⟩ 0 .empty
def node (g : Nat) (rows : List Value) : Value := .case ⟨"pcert", 2⟩ 1 (.tuple [.nat g, .tuple rows])
def row (q k t : Nat) (c : Value) : Value := .tuple [.nat q, .nat k, .nat t, c]

def cert3 : Value := node 2 [row 2 1 1 leaf]
/-- The certificates of the shelf's input-1 and input-2. The second has a wrong t. -/
def cert7 : Value := node 3 [row 2 1 3 leaf, row 3 1 2 cert3]
def wrong7 : Value := node 3 [row 2 1 2 leaf, row 3 1 2 cert3]
def cert1009 : Value := node 11 [row 2 4 504 leaf, row 3 2 336 cert3, row 7 1 144 cert7]

theorem good3 : Good 3 cert3 :=
  .node (by decide) (by decide) (by decide) (by decide) (.next rfl (by decide) (by decide) rfl (by decide) .leaf (by decide) .done) rfl
theorem good7 : Good 7 cert7 :=
  .node (by decide) (by decide) (by decide) (by decide) (.next rfl (by decide) (by decide) rfl (by decide) .leaf (by decide)
    (.next rfl (by decide) (by decide) rfl (by decide) good3 (by decide) .done)) rfl
theorem good1009 : Good 1009 cert1009 :=
  .node (by decide) (by decide) (by decide) (by decide) (.next rfl (by decide) (by decide) rfl (by decide +kernel) .leaf (by decide)
    (.next rfl (by decide) (by decide) rfl (by decide +kernel) good3 (by decide)
      (.next rfl (by decide) (by decide) rfl (by decide +kernel) good7 (by decide) .done))) (by decide +kernel)

/-- The two inputs of the shelf, computed step by step by the kernel, with the shelf's answers and prices. -/
theorem returns7 : Returns program (question 7 cert7) yes ⟨8626, 630⟩ :=
  returns_of_computed (n := 4900) (k := ⟨10000, 1000⟩) (by exact rfl)
theorem refuses7 : Returns program (question 7 wrong7) (.case truth 0 .empty) ⟨1124, 86⟩ :=
  returns_of_computed (n := 700) (k := ⟨10000, 1000⟩) (by exact rfl)
example : ¬ Good 7 wrong7 := fun h => by
  obtain ⟨_, h⟩ := accepts h
  have := (Returns.unique h refuses7).1; simp [yes, truth] at this

/-- For 1009 the run is too long for `examples/run.py`; the theorem answers without running. -/
example : ∃ p, Returns program (question 1009 cert1009) yes p := accepts good1009
example : PrimeNat 1009 := good_prime good1009
/-- No certificate gets a yes for 8, with any allowance and any schedule. -/
example (c : Value) : ¬ ∃ σ k o, Runs program σ (question 8 c) k o ∧ o.result = .returned yes := by
  rintro ⟨σ, k, o, h, hy⟩
  obtain ⟨n, c', e, hp⟩ := primeRun σ _ k o h hy
  injection e with e; injection e with e; injection e with e
  subst e
  exact absurd (hp.2 2 ⟨4, rfl⟩) (by omega)

end LoomE3.ShelfPrime
