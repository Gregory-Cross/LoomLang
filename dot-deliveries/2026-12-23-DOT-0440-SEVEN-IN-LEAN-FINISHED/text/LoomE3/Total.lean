import LoomE3.Run
/-
Every run comes to an end, and to only one: the total function `run`.
-/
namespace LoomE3

/-! ## A size that every free step makes smaller -/

/-- Weight of a list of children that are still to be obtained. -/
noncomputable def todoSize : List Expr → Nat
  | [] => 0
  | e :: es => 3 * sizeOf e + 2 + todoSize es

noncomputable def Frame.size : Frame → Nat
  | .letBody _ b => 3 * sizeOf b + 1
  | .child _ _ _ _ es => todoSize es + 1
  | .arms _ _ bs d => 3 * (sizeOf bs + sizeOf d) + 1

noncomputable def stackSize : List Frame → Nat
  | [] => 0
  | f :: k => f.size + stackSize k

/-- Size of the control. A transfer counts the whole program, since it enters a body. -/
noncomputable def Control.size (P : Program) : Control → Nat
  | .enter _ => 0
  | .eval _ e => 3 * sizeOf e
  | .obtain _ _ _ _ es => todoSize es
  | .transfer _ _ => 3 * sizeOf P.defs + 1
  | .ret _ => 0

theorem todoSize_le (es : List Expr) : todoSize es ≤ 3 * sizeOf es := by
  induction es with
  | nil => simp [todoSize]
  | cons e es ih => simp [todoSize]; omega

theorem Site.size_pos (s : Site) : 1 ≤ sizeOf s := by cases s; simp; omega

theorem findArm_size {j : Nat} {arms : List (Nat × Expr)} {e : Expr} :
    findArm j arms = some e → sizeOf e < sizeOf arms := by
  induction arms with
  | nil => simp [findArm]
  | cons a rest ih =>
    obtain ⟨i, e'⟩ := a
    simp only [findArm]
    split
    · intro h; cases h; simp; omega
    · intro h; have := ih h; simp; omega

theorem firstMatch_size {rs : List Rule} {vs bs : List Value} {e : Expr} :
    firstMatch rs vs = some (bs, e) → sizeOf e < sizeOf rs := by
  induction rs with
  | nil => simp [firstMatch]
  | cons r rest ih =>
    simp only [firstMatch]
    split
    · intro h; cases h; cases r; simp; omega
    · intro h; have := ih h; simp; omega

/-- Size of a control together with everything that waits. -/
noncomputable def measureOf (P : Program) (c : Control) (k : List Frame) : Nat := c.size P + stackSize k

theorem move_smaller {P : Program} {c c' : Control} {k k' : List Frame}
    (h : plan P c k = .move c' k') : measureOf P c' k' < measureOf P c k := by
  unfold plan at h
  split at h
  all_goals try (simp at h; done)
  all_goals try (simp only [Plan.move.injEq] at h; obtain ⟨rfl, rfl⟩ := h;
                 simp only [measureOf, Control.size, stackSize, Frame.size, todoSize]
                 first
                   | omega
                   | (simp; done)
                   | (simp; omega)
                   | (simp; have := Site.size_pos ‹Site›; omega)
                   | (simp; have := Site.size_pos ‹Site›; have := todoSize_le ‹List Expr›; omega))
  · split at h <;> simp at h
  · split at h <;> simp at h
  · -- transfer
    split at h
    · simp at h
    · rename_i d hd
      have hd := List.sizeOf_lt_of_mem (List.mem_of_getElem? hd)
      split at h
      · rename_i e he
        simp only [Plan.move.injEq] at h; obtain ⟨rfl, rfl⟩ := h
        cases d; simp only at he; subst he
        simp [measureOf, Control.size] at *; omega
      · rename_i rs hr
        split at h
        · rename_i bs e hm
          have := firstMatch_size hm
          simp only [Plan.move.injEq] at h; obtain ⟨rfl, rfl⟩ := h
          cases d; simp only at hr; subst hr
          simp [measureOf, Control.size] at *; omega
        · simp at h
  · -- analysis
    rename_i v env c arms els k
    split at h
    · rename_i c'' ha
      simp only [Plan.move.injEq] at h; obtain ⟨rfl, rfl⟩ := h
      unfold analyse at ha
      split at ha
      · split at ha
        · split at ha
          · rename_i e _ hf
            have := findArm_size hf
            cases ha; simp only [measureOf, Control.size, stackSize, Frame.size]; omega
          · cases ha; simp [measureOf, Control.size, stackSize, Frame.size]; omega
          · simp at ha
        · cases ha; simp only [measureOf, Control.size, stackSize, Frame.size]; omega
      · cases ha; simp only [measureOf, Control.size, stackSize, Frame.size]; omega
    · simp at h

/-! ## Every event costs work -/

theorem Op.priced_work {op : Op} {vs : List Value} {q : Quote} {c : Control}
    (h : op.priced vs = some (q, c)) : 1 ≤ q.work := by
  unfold Op.priced at h
  split at h
  all_goals try (simp at h; done)
  all_goals
    simp only [Option.some.injEq, Prod.mk.injEq] at h
    obtain ⟨rfl, _⟩ := h
  · simp [callQuote, Quote.known]
  · simp [tupleQuote, Quote.known]
  · simp [caseQuote, Quote.known]
  · unfold primEvent; split <;> simp [addQuote, subQuote, compareQuote, wrongQuote, Quote.known] <;>
      (try split) <;> (try simp) <;> omega
  · unfold lengthEvent; split <;> simp [Quote.known]
  · unfold getEvent; split
    · split <;> simp [Quote.known] <;> omega
    · simp [Quote.known]

theorem Op.event_priced {op : Op} {vs : List Value} {q : Quote} {c : Control}
    (h : op.event vs = some (q, c)) : ∃ q', op.priced vs = some (q', c) ∧
      q.work = q'.work ∧ q.cons = q'.cons ∧ q.lo = q'.lo ∧ q.hi = q'.hi := by
  unfold Op.event at h
  cases hp : op.priced vs with
  | none => simp [hp] at h
  | some r => simp only [hp, Option.map_some, Option.some.injEq, Prod.mk.injEq] at h
              obtain ⟨rfl, rfl⟩ := h; exact ⟨_, rfl, rfl, rfl, rfl, rfl⟩

theorem Op.event_work {op : Op} {vs : List Value} {q : Quote} {c : Control}
    (h : op.event vs = some (q, c)) : 1 ≤ q.work := by
  obtain ⟨_, h', hw, _⟩ := Op.event_priced h
  rw [hw]; exact Op.priced_work h'

theorem plan_work {P : Program} {c c' : Control} {k k' : List Frame} {s : Site} {q : Quote}
    (h : plan P c k = .pay s q c' k') : 1 ≤ q.work := by
  unfold plan at h
  split at h
  all_goals try (simp at h; done)
  · cases h; decide
  · split at h
    · cases h; decide
    · simp at h
  · cases h; decide
  · split at h
    · rename_i q' c'' ho
      cases h; exact Op.event_work ho
    · simp at h
  · split at h
    · simp at h
    · split at h
      · simp at h
      · split at h <;> simp at h
  · split at h <;> simp at h

theorem pay_go {σ : Schedule} {s : Site} {q : Quote} {c : Control} {k : List Frame} {b : Pair}
    {t : List Event} {c' : Config} (h : pay σ s q c k b t = .go c') :
    q.work ≤ b.W ∧ q.cons ≤ b.C ∧
    c' = ⟨c, k, ⟨b.W - q.work, b.C - q.cons⟩, ⟨s, visitOf s t, q.row, q.work, q.cons⟩ :: t⟩ := by
  unfold pay at h
  simp only at h
  repeat' split at h
  all_goals simp at h
  exact ⟨by omega, by omega, h.symm⟩

/-- One step leads to less work, or to equal work and a smaller size. -/
theorem step_down {P : Program} {σ : Schedule} {c c' : Config} (h : step P σ c = .go c') :
    Prod.Lex (· < ·) (· < ·) (c'.bal.W, measureOf P c'.control c'.stack)
      (c.bal.W, measureOf P c.control c.stack) := by
  unfold step at h
  split at h
  · rename_i hp; cases h; exact .right _ (move_smaller hp)
  · rename_i hp
    obtain ⟨hw, _, rfl⟩ := pay_go h
    have := plan_work hp
    exact .left _ _ (by simp only; omega)
  · cases h

/-! ## The run as a function -/

/-- The run from a state, computed step by step. Lean accepts the definition because of `step_down`. -/
def run (P : Program) (σ : Schedule) (c : Config) : Outcome :=
  match _h : step P σ c with
  | .stop o => o
  | .go c' => run P σ c'
termination_by (c.bal.W, measureOf P c.control c.stack)
decreasing_by exact step_down (by assumption)

theorem run_stop {P σ c o} (h : step P σ c = .stop o) : run P σ c = o := by
  rw [run]; split
  · rename_i h'; rw [h] at h'; cases h'; rfl
  · rename_i h'; rw [h] at h'; cases h'

theorem run_go {P σ c c'} (h : step P σ c = .go c') : run P σ c = run P σ c' := by
  rw [run]; split
  · rename_i h'; rw [h] at h'; cases h'
  · rename_i h'; rw [h] at h'; cases h'; rfl

theorem run_reach {P σ c c'} (h : Reach P σ c c') : run P σ c = run P σ c' := by
  induction h with
  | refl => rfl
  | step hs _ ih => rw [run_go hs, ih]

theorem Reach.trans {P σ c₁ c₂ c₃} (h : Reach P σ c₁ c₂) (h' : Reach P σ c₂ c₃) :
    Reach P σ c₁ c₃ := by
  induction h with
  | refl => exact h'
  | step hs _ ih => exact .step hs (ih h')

theorem ends_run (P : Program) (σ : Schedule) (c : Config) : Ends P σ c (run P σ c) := by
  match h : step P σ c with
  | .stop o => rw [run_stop h]; exact ⟨c, .refl c, h⟩
  | .go c' =>
    obtain ⟨d, hr, hs⟩ := ends_run P σ c'
    rw [run_go h]
    exact ⟨d, .step h hr, hs⟩
termination_by (c.bal.W, measureOf P c.control c.stack)
decreasing_by exact step_down (by assumption)

theorem ends_iff {P σ c o} : Ends P σ c o ↔ run P σ c = o := by
  constructor
  · rintro ⟨d, hr, hs⟩; rw [run_reach hr, run_stop hs]
  · rintro rfl; exact ends_run P σ c

/-- The run of a program on an input with an allowance. -/
def outcome (P : Program) (σ : Schedule) (input : Value) (k : Pair) : Outcome :=
  run P σ (start input k)

theorem runs_iff {P σ x k o} : Runs P σ x k o ↔ outcome P σ x k = o := ends_iff

/-- THEOREM 1. A run has exactly one result, whatever the program, the schedule, the input and the
allowance. -/
theorem run_exactly_one (P : Program) (σ : Schedule) (x : Value) (k : Pair) :
    ∃ o, Runs P σ x k o ∧ ∀ o', Runs P σ x k o' → o' = o :=
  ⟨outcome P σ x k, runs_iff.2 rfl, fun _ h => (runs_iff.1 h).symm⟩

/-! ## Single runs, computed by the kernel -/

/-- The outcome from c if it comes within n steps. `run` recurses on a size, which `rfl` doesn't unfold; this
recursion on n it does, so it can settle a single run. -/
def runFor (P : Program) (σ : Schedule) : Nat → Config → Option Outcome
  | 0, _ => none
  | n + 1, c => match step P σ c with
    | .stop o => some o
    | .go c' => runFor P σ n c'

theorem runFor_ends {P σ} : ∀ {n c o}, runFor P σ n c = some o → Ends P σ c o
  | 0, _, _, h => by cases h
  | n + 1, c, o, h => by
    simp only [runFor] at h
    split at h
    · rename_i hs; cases h; exact ⟨c, .refl _, hs⟩
    · rename_i hs
      obtain ⟨d, hr, hd⟩ := runFor_ends h
      exact ⟨d, .step hs hr, hd⟩

end LoomE3
