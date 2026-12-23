import LoomE3
/-
Which weaker texts of the definition would say less? `Weak ...` is `Returns` with single clauses switched off. For most the
theorems here show that nothing is lost, since the other clauses give the missing one back. For two kinds a wrong program
gets through.
-/
namespace LoomE3.Weaker

/-- All of `Returns` follows from one run: with the allowance p itself P returns v and pays p. -/
theorem core {P : Program} {x v : Value} {p : Pair} :
    Returns P x v p ↔ ∃ o, Runs P none x p o ∧ o.result = .returned v ∧ total o.trace = p := by
  constructor
  · intro h
    obtain ⟨o, ho, _, h₁, _⟩ := h p
    exact ⟨o, ho, (h₁ ⟨Nat.le_refl _, Nat.le_refl _⟩).1, (h₁ ⟨Nat.le_refl _, Nat.le_refl _⟩).2.1⟩
  · rintro ⟨o, ho, hr, rfl⟩
    have := behaves_of_finished ho (by rw [hr]; rfl)
    rwa [hr] at this

/-- `Returns` with a clause for the covered runs and one for the others, both free. -/
def Weak (covered : Pair → Outcome → Prop) (short : Pair → Outcome → Prop) (P : Program) (x : Value) (p : Pair) : Prop :=
  ∀ k, ∃ o, Runs P none x k o ∧ (p ≤ k → covered k o) ∧ (¬ p ≤ k → short k o)

/-- No loss: "exactly one outcome", the sentence on what is left, and everything on a short allowance are dropped at once. -/
theorem without_the_rest {P x v p} (h : Weak (fun _ o => o.result = .returned v ∧ total o.trace = p) (fun _ _ => True) P x p) :
    Returns P x v p := by
  obtain ⟨o, ho, h₁, _⟩ := h p
  exact core.2 ⟨o, ho, h₁ ⟨Nat.le_refl _, Nat.le_refl _⟩⟩

/-- No loss: "at most p is paid", or nothing at all on what is paid, if short runs are still said to be refused. -/
theorem without_the_price {P x v p} (h : Weak (fun _ o => o.result = .returned v) (fun _ o => o.result.isCut = true) P x p) :
    Returns P x v p := by
  obtain ⟨o, ho, h₁, _⟩ := h p
  have hr := h₁ ⟨Nat.le_refl _, Nat.le_refl _⟩
  have hf : o.result.finished = true := by rw [hr]; rfl
  have hp : Price P none x (total o.trace) := ⟨p, o, ho, hf, rfl⟩
  have hle := (finishes_iff_covers hp p).1 ⟨o, ho, hf⟩
  obtain ⟨o', ho', _, h₂⟩ := h (total o.trace)
  refine core.2 ⟨o, ho, hr, ?_⟩
  apply Classical.byContradiction
  intro hne
  have hc := h₂ (fun hk => hne (Pair.ext' (Nat.le_antisymm hle.1 hk.1) (Nat.le_antisymm hle.2 hk.2)))
  exact (cut_iff_short hp ho').1 hc ⟨Nat.le_refl _, Nat.le_refl _⟩

/-! ## Loss -/

def one (e : Expr) : Program := ⟨[], [⟨"f", 1, .plain e⟩], 0⟩
def constant : Program := one (.lit ⟨"f", "n"⟩ (.nat 0))

/-- If the value isn't named, a constant passes for the function n ↦ n. -/
theorem any_end (n : Nat) : Weak (fun k o => o.result.finished = true ∧ total o.trace = ⟨2, 0⟩ ∧ k = (⟨2, 0⟩ : Pair) + o.bal)
    (fun _ o => o.result.isCut = true) constant (.nat n) ⟨2, 0⟩ := fun k => by
  have h : Returns constant (.nat n) (.nat 0) ⟨2, 0⟩ := program_returns_whole rfl rfl computes_lit
  obtain ⟨o, ho, _, h₁, h₂⟩ := h k
  exact ⟨o, ho, fun hk => ⟨by rw [(h₁ hk).1]; rfl, (h₁ hk).2⟩, fun hk => by obtain ⟨r, hr, _⟩ := h₂ hk; rw [hr]; rfl⟩

/-- If "at most p is paid" stands and nothing is said of short runs, any price that is too high passes. -/
theorem any_higher_price (n d : Nat) : Weak (fun _ o => o.result = .returned (.nat 0) ∧ total o.trace ≤ (⟨2 + d, d⟩ : Pair))
    (fun _ _ => True) constant (.nat n) ⟨2 + d, d⟩ := fun k => by
  have h : Returns constant (.nat n) (.nat 0) ⟨2, 0⟩ := program_returns_whole rfl rfl computes_lit
  obtain ⟨o, ho, _, h₁, _⟩ := h k
  refine ⟨o, ho, fun hk => ?_, fun _ => trivial⟩
  have hk' : (⟨2, 0⟩ : Pair) ≤ k := ⟨Nat.le_trans (Nat.le_add_right 2 d) hk.1, Nat.zero_le _⟩
  exact ⟨(h₁ hk').1, by rw [(h₁ hk').2.1]; exact ⟨Nat.le_add_right 2 d, Nat.zero_le _⟩⟩

/-- `Solves` without its first clause: over a set without members every program solves everything. -/
theorem empty_set (P : Program) (f : Empty → Value) (p : Empty → Pair) (enc : Empty → Value) :
    ∀ a, P.enters none (enc a) = true ∧ Returns P (enc a) (f a) (p a) := fun a => nomatch a

#print axioms core
#print axioms without_the_rest
#print axioms without_the_price
#print axioms any_end
#print axioms any_higher_price
end LoomE3.Weaker
