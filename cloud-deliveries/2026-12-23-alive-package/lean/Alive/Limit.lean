import LoomE3.Alive.Count
/-
PROPOSED, an addition: the run with a limit L on what is alive, as a wrapper of the old run.

Before each step of the old run the wrapper looks at the step's LiveCheck. If the check passes, or there is none,
the old step is taken as it is; if not, the run ends there, before anything is paid, formed or named.
So nothing about old runs has to be proved again.
-/
namespace LoomE3.Names

/-- An end with a limit: an old one, or the refusal, with its check and the state in which it happened. -/
inductive LEnd where
  | old (o : NOutcome Nat)
  | live (l : LiveCheck) (c : NConfig Nat)
deriving Repr

/-- The next check, if L doesn't cover it. -/
def tooMuch (L : Nat) (l : LiveCheck) : Bool := decide (L < l.total)

/-- The run with the limit L from a state with its open calls. -/
def lrun (D : Catalogue) (P : Program) (σ : Schedule) (L : Nat) (c : NConfig Nat) (as : List Activation) : LEnd :=
  match (liveCheck D P σ c as).filter (tooMuch L) with
  | some l => .live l c
  | none =>
    match _h : nstep newRule D P σ c with
    | .stop o => .old o
    | .go c' => lrun D P σ L c' (follow D P c as)
termination_by (c.erase.bal.W, measureOf P c.erase.control c.erase.stack)
decreasing_by exact step_down (nstep_go (by assumption))

/-- The run of a program with the three grants W, C and L. -/
def liveRun (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) (L : Nat) : LEnd :=
  lrun D P σ L (nstart D 1 x k) []

theorem lrun_live {D P σ L} {c : NConfig Nat} {as l} (h : (liveCheck D P σ c as).filter (tooMuch L) = some l) :
    lrun D P σ L c as = .live l c := by rw [lrun]; simp [h]

theorem lrun_stop {D P σ L} {c : NConfig Nat} {as o} (h : (liveCheck D P σ c as).filter (tooMuch L) = none)
    (hs : nstep newRule D P σ c = .stop o) : lrun D P σ L c as = .old o := by
  rw [lrun]; simp only [h]; split
  · rename_i h'; rw [hs] at h'; cases h'; rfl
  · rename_i h'; rw [hs] at h'; cases h'

theorem lrun_go {D P σ L} {c c' : NConfig Nat} {as} (h : (liveCheck D P σ c as).filter (tooMuch L) = none)
    (hs : nstep newRule D P σ c = .go c') : lrun D P σ L c as = lrun D P σ L c' (follow D P c as) := by
  rw [lrun]; simp only [h]; split
  · rename_i h'; rw [hs] at h'; cases h'
  · rename_i h'; rw [hs] at h'; cases h'; rfl

/-- What the limited run is, said by the old run and its checks alone. -/
def Limited (D : Catalogue) (P : Program) (σ : Schedule) (L : Nat) (c : NConfig Nat) (as : List Activation) : LEnd → Prop
  | .old o => (checks D P σ c as).find? (tooMuch L) = none ∧ o = nrun newRule D P σ c
  | .live l d => (checks D P σ c as).find? (tooMuch L) = some l ∧
      (∃ n, after newRule D P σ n c = some d) ∧ ∃ new, (nrun newRule D P σ c).trace = new ++ d.trace

theorem find_check {o : Option LiveCheck} {p : LiveCheck → Bool} : o.toList.find? p = o.filter p := by
  cases o with
  | none => rfl
  | some l => cases h : p l <;> simp [h, Option.filter]

/-- THEOREM (the limit decides by the first check that is too much). The limited run is the old run if L covers
every check of it. Otherwise it ends at the first check that L doesn't cover, in the very state that the old run
passes through there; so all it paid are the first events of the old run. -/
theorem lrun_limited (D : Catalogue) (P : Program) (σ : Schedule) (L : Nat) (c : NConfig Nat) (as : List Activation) :
    Limited D P σ L c as (lrun D P σ L c as) := by
  cases hl : (liveCheck D P σ c as).filter (tooMuch L) with
  | some l =>
    rw [lrun_live hl]
    refine ⟨?_, ⟨0, rfl⟩, ?_⟩
    · match hs : nstep newRule D P σ c with
      | .stop o => rw [checks_stop hs, find_check, hl]
      | .go c' => rw [checks_go hs, List.find?_append, find_check, hl]; rfl
    · obtain ⟨_, _, _, new, h, _⟩ := core_decides (D := D) (P := P) (σ := σ) (c := c) (d := c) rfl
      exact ⟨new, h⟩
  | none =>
    match hs : nstep newRule D P σ c with
    | .stop o => rw [lrun_stop hl hs]; exact ⟨by rw [checks_stop hs, find_check, hl], (nrun_stop hs).symm⟩
    | .go c' =>
      have ih := lrun_limited D P σ L c' (follow D P c as)
      have hf : (checks D P σ c as).find? (tooMuch L) = (checks D P σ c' (follow D P c as)).find? (tooMuch L) := by
        rw [checks_go hs, List.find?_append, find_check, hl]; rfl
      rw [lrun_go hl hs]
      cases hr : lrun D P σ L c' (follow D P c as) with
      | old o => rw [hr] at ih; exact ⟨hf.trans ih.1, by rw [nrun_go hs]; exact ih.2⟩
      | live l d =>
        rw [hr] at ih
        obtain ⟨h1, ⟨n, h2⟩, h3⟩ := ih
        exact ⟨hf.trans h1, ⟨n + 1, by simp only [after, hs]; exact h2⟩, by rw [nrun_go hs]; exact h3⟩
termination_by (c.erase.bal.W, measureOf P c.erase.control c.erase.stack)
decreasing_by exact step_down (nstep_go (by assumption))

theorem no_check_too_much {l : List LiveCheck} {L : Nat} : l.find? (tooMuch L) = none ↔ largest l ≤ L := by
  rw [largest_le, List.find?_eq_none]; simp [tooMuch]

/-- THEOREM (a large limit changes nothing). If L is at least the largest A + g of the old run, the limited run
is the old run; and without names it is the run of `LoomE3/Run.lean`. -/
theorem limit_enough {D : Catalogue} {P : Program} {σ : Schedule} {x : Value} {k : Pair} {L : Nat}
    (h : largest (liveChecks D P σ x k) ≤ L) :
    liveRun D P σ x k L = .old (newRun D P σ x k) ∧ (newRun D P σ x k).erase = outcome P σ x k := by
  refine ⟨?_, newRun_erase D P σ x k⟩
  have := lrun_limited D P σ L (nstart D 1 x k) []
  unfold liveRun
  cases hr : lrun D P σ L (nstart D 1 x k) [] with
  | old o => rw [hr] at this; rw [this.2]; rfl
  | live l d => rw [hr] at this; have h' := no_check_too_much.2 h; simp only [liveChecks] at h'; rw [this.1] at h'; cases h'

/-- THEOREM (a smaller limit refuses). If L is below it, the run ends at the first check that L doesn't cover. -/
theorem limit_short {D : Catalogue} {P : Program} {σ : Schedule} {x : Value} {k : Pair} {L : Nat}
    (h : L < largest (liveChecks D P σ x k)) :
    ∃ l d, liveRun D P σ x k L = .live l d ∧ (liveChecks D P σ x k).find? (tooMuch L) = some l ∧ L < l.total ∧
      ∃ new, (newRun D P σ x k).trace = new ++ d.trace := by
  have := lrun_limited D P σ L (nstart D 1 x k) []
  unfold liveRun
  cases hr : lrun D P σ L (nstart D 1 x k) [] with
  | old o => rw [hr] at this; have h' := no_check_too_much.1 this.1; simp only [liveChecks] at h; omega
  | live l d =>
    rw [hr] at this
    exact ⟨l, d, rfl, this.1, by simpa [tooMuch] using List.find?_some this.1, this.2.2⟩

/-- With one cell less than the largest, the refused check is one that asked for just the largest. -/
theorem limit_one_less {D : Catalogue} {P : Program} {σ : Schedule} {x : Value} {k : Pair} {L : Nat}
    (h : largest (liveChecks D P σ x k) = L + 1) :
    ∃ l d, liveRun D P σ x k L = .live l d ∧ l.total = L + 1 := by
  obtain ⟨l, d, h1, h2, h3, _⟩ := limit_short (L := L) (by omega : L < largest (liveChecks D P σ x k))
  have := largest_le.1 (Nat.le_of_eq h) l (List.mem_of_find?_eq_some h2)
  exact ⟨l, d, h1, by omega⟩

/-- The checks that pass: those before the first that L doesn't cover. -/
def passed (L : Nat) (l : List LiveCheck) : List LiveCheck := l.takeWhile fun x => !tooMuch L x

theorem passed_le (L : Nat) : ∀ l : List LiveCheck, ∀ x ∈ passed L l, x.total ≤ L
  | [], x, h => by simp [passed] at h
  | a :: l, x, h => by
    simp only [passed, List.takeWhile_cons] at h
    split at h
    · rename_i ha
      rcases List.mem_cons.1 h with rfl | h
      · simpa [tooMuch] using ha
      · exact passed_le L l x h
    · simp at h

theorem passed_all {L : Nat} : ∀ {l : List LiveCheck}, (∀ x ∈ l, x.total ≤ L) → passed L l = l
  | [], _ => rfl
  | a :: l, h => by
    have ha : (!tooMuch L a) = true := by simp [tooMuch, h a (List.mem_cons_self ..)]
    simp only [passed, List.takeWhile_cons, ha, ite_true, List.cons.injEq, true_and]
    exact passed_all fun x hx => h x (List.mem_cons_of_mem _ hx)

/-- The member `largest_alive` of a limited run: the largest A + g over the checks that passed. -/
def largestAlive (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) (L : Nat) : Nat :=
  largest (passed L (liveChecks D P σ x k))

theorem largestAlive_le (D P σ x k L) : largestAlive D P σ x k L ≤ L := largest_le.2 (passed_le L _)

/-- It is the same for every L that is large enough. -/
theorem largestAlive_enough {D P σ x k L} (h : largest (liveChecks D P σ x k) ≤ L) :
    largestAlive D P σ x k L = largest (liveChecks D P σ x k) := by
  rw [largestAlive, passed_all (largest_le.1 h)]

end LoomE3.Names
