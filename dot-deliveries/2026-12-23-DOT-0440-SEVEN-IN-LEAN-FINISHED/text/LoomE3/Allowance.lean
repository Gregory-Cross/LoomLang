import LoomE3.Total
/-
What the allowance can change, and what it cannot.
-/
namespace LoomE3

instance : Add Pair := ⟨fun a b => ⟨a.W + b.W, a.C + b.C⟩⟩
instance : LE Pair := ⟨fun a b => a.W ≤ b.W ∧ a.C ≤ b.C⟩

@[simp] theorem Pair.add_W (a b : Pair) : (a + b).W = a.W + b.W := rfl
@[simp] theorem Pair.add_C (a b : Pair) : (a + b).C = a.C + b.C := rfl
theorem Pair.le_def {a b : Pair} : a ≤ b ↔ a.W ≤ b.W ∧ a.C ≤ b.C := Iff.rfl
theorem Pair.ext' {a b : Pair} (h : a.W = b.W) (h' : a.C = b.C) : a = b := by
  cases a; cases b; simp_all

theorem Pair.exists_add {a b : Pair} (h : a ≤ b) : ∃ d, b = a + d :=
  ⟨⟨b.W - a.W, b.C - a.C⟩, by
    obtain ⟨h₁, h₂⟩ := h
    exact Pair.ext' (by simp only [add_W]; omega) (by simp only [add_C]; omega)⟩

/-- The same state with more in both balances. -/
def Config.up (c : Config) (d : Pair) : Config := { c with bal := c.bal + d }
def Outcome.up (o : Outcome) (d : Pair) : Outcome := { o with bal := o.bal + d }

/-- The run ended for want of allowance. -/
def End.isCut : End → Bool
  | .cut _ => true
  | _ => false

/-! ## One step -/

/-- With more allowance a step that was not refused does the same. -/
theorem step_up_go {P σ c c'} (d : Pair) (h : step P σ c = .go c') :
    step P σ (c.up d) = .go (c'.up d) := by
  unfold step at h ⊢
  simp only [Config.up] at *
  split at h
  · cases h; rfl
  · rename_i s q c₁ k _
    obtain ⟨hw, hc, rfl⟩ := pay_go h
    unfold pay at h ⊢
    simp only at h ⊢
    repeat' split at h
    all_goals try (simp at h; done)
    simp_all only [Pair.add_W, Pair.add_C]
    rw [ite_eq_right (by simp), ite_eq_right (by omega), ite_eq_right (by omega), ite_eq_right (by simp), ite_eq_right (by simp)]
    simp only [Next.go.injEq, Config.mk.injEq, true_and, and_true]
    exact Pair.ext' (by simp only [Pair.add_W]; omega) (by simp only [Pair.add_C]; omega)
  · cases h

theorem step_up_stop {P σ c o} (d : Pair) (h : step P σ c = .stop o)
    (hc : o.result.isCut = false) : step P σ (c.up d) = .stop (o.up d) := by
  unfold step at h ⊢
  simp only [Config.up] at *
  split at h
  · cases h
  · rename_i s q c₁ k _
    unfold pay at h ⊢
    simp only at h ⊢
    cases σ with
    | none =>
      simp [Schedule.hits] at h
      repeat' split at h
      all_goals cases h
      all_goals simp [End.isCut] at hc
    | some i =>
      simp only at h ⊢
      split at h
      · rename_i h₁; cases h; rw [ite_eq_left h₁]; rfl
      · rename_i h₁
        rw [ite_eq_right h₁]
        split at h
        · cases h; simp [End.isCut] at hc
        · split at h
          · cases h; simp [End.isCut] at hc
          · rename_i hw hk
            simp only [Pair.add_W, Pair.add_C]
            rw [ite_eq_right (by omega), ite_eq_right (by omega)]
            split at h
            · rename_i h₂; cases h; rw [ite_eq_left h₂]; rfl
            · rename_i h₂
              rw [ite_eq_right h₂]
              split at h
              · rename_i h₃; cases h; rw [ite_eq_left h₃]
                simp only [Outcome.up, Next.stop.injEq, Outcome.mk.injEq, true_and, and_true]
                exact Pair.ext' (by simp only [Pair.add_W]; omega) (by simp only [Pair.add_C]; omega)
              · cases h
  · cases h; rfl

/-- What a run has paid and what it has left make up what it began with, at every step.
SOURCE docs/spec/evaluator/ENTRY.md: "With no outstanding hold, initial = committed + remaining for that account." -/
theorem step_account_go {P σ c c'} (h : step P σ c = .go c') :
    c'.bal + total c'.trace = c.bal + total c.trace := by
  unfold step at h
  split at h
  · cases h; rfl
  · obtain ⟨hw, hc, rfl⟩ := pay_go h
    exact Pair.ext' (by simp only [Pair.add_W, total]; omega) (by simp only [Pair.add_C, total]; omega)
  · cases h

theorem step_account_stop {P σ c o} (h : step P σ c = .stop o) :
    o.bal + total o.trace = c.bal + total c.trace := by
  unfold step at h
  split at h
  · cases h
  · unfold pay at h
    simp only at h
    cases σ <;> simp only at h
    all_goals
      repeat' split at h
      all_goals cases h
      all_goals first
        | rfl
        | exact Pair.ext' (by simp only [Pair.add_W, total]; omega) (by simp only [Pair.add_C, total]; omega)
  · cases h; rfl

/-! ## Whole runs -/

theorem reach_up {P σ c c'} (d : Pair) (h : Reach P σ c c') : Reach P σ (c.up d) (c'.up d) := by
  induction h with
  | refl => exact .refl _
  | step hs _ ih => exact .step (step_up_go d hs) ih

theorem reach_account {P σ c c'} (h : Reach P σ c c') :
    c'.bal + total c'.trace = c.bal + total c.trace := by
  induction h with
  | refl => rfl
  | step hs _ ih => rw [ih, step_account_go hs]

theorem ends_account {P σ c o} (h : Ends P σ c o) :
    o.bal + total o.trace = c.bal + total c.trace := by
  obtain ⟨c', hr, hs⟩ := h
  rw [step_account_stop hs, reach_account hr]

theorem ends_up {P σ c o} (d : Pair) (h : Ends P σ c o) (hc : o.result.isCut = false) :
    Ends P σ (c.up d) (o.up d) := by
  obtain ⟨c', hr, hs⟩ := h
  exact ⟨_, reach_up d hr, step_up_stop d hs hc⟩

theorem finished_not_cut {e : End} (h : e.finished = true) : e.isCut = false := by
  cases e <;> simp_all [End.finished, End.isCut]

/-- The account of a run: allowance = price paid + balance left. -/
theorem account {P σ x k o} (h : Runs P σ x k o) :
    k.W = (total o.trace).W + o.bal.W ∧ k.C = (total o.trace).C + o.bal.C := by
  have := ends_account h
  simp only [start, total] at this
  have hw := congrArg Pair.W this
  have hc := congrArg Pair.C this
  simp at hw hc
  omega

/-- THEOREM 3, first half. With a larger allowance a finished run gives the same result and the same
events. This holds for every run that did not end for want of allowance. -/
theorem larger_allowance {P σ x k k' o} (h : Runs P σ x k o) (hc : o.result.isCut = false)
    (hk : k ≤ k') : ∃ o', Runs P σ x k' o' ∧ o'.result = o.result ∧ o'.trace = o.trace := by
  obtain ⟨d, rfl⟩ := Pair.exists_add hk
  exact ⟨o.up d, ends_up d h hc, rfl, rfl⟩

theorem runs_unique {P σ x k o o'} (h : Runs P σ x k o) (h' : Runs P σ x k o') : o = o' := by
  rw [← runs_iff.1 h, ← runs_iff.1 h']

def Pair.sup (a b : Pair) : Pair := ⟨max a.W b.W, max a.C b.C⟩
theorem Pair.le_sup_left (a b : Pair) : a ≤ a.sup b := ⟨Nat.le_max_left .., Nat.le_max_left ..⟩
theorem Pair.le_sup_right (a b : Pair) : b ≤ a.sup b := ⟨Nat.le_max_right .., Nat.le_max_right ..⟩

/-- THEOREM 2. Two finished runs of one program on one input, with any two allowances, agree in their
result and in every event, so in particular in their price. -/
theorem price_independent {P σ x k k' o o'} (h : Runs P σ x k o) (h' : Runs P σ x k' o')
    (hf : o.result.finished = true) (hf' : o'.result.finished = true) :
    o.result = o'.result ∧ o.trace = o'.trace ∧ total o.trace = total o'.trace := by
  obtain ⟨o₁, h₁, hr₁, ht₁⟩ := larger_allowance h (finished_not_cut hf) (Pair.le_sup_left k k')
  obtain ⟨o₂, h₂, hr₂, ht₂⟩ := larger_allowance h' (finished_not_cut hf') (Pair.le_sup_right k k')
  obtain rfl := runs_unique h₁ h₂
  exact ⟨by rw [← hr₁, hr₂], by rw [← ht₁, ht₂], by rw [← ht₁, ht₂]⟩

/-! ## Taking away what was left over -/

theorem step_down_go {P σ c d c''} (h : step P σ (c.up d) = .go c'') (hd : d ≤ c''.bal) :
    ∃ c', step P σ c = .go c' ∧ c'' = c'.up d := by
  unfold step at h ⊢
  simp only [Config.up] at *
  split at h
  · cases h; exact ⟨_, rfl, rfl⟩
  · obtain ⟨hw, hc, rfl⟩ := pay_go h
    obtain ⟨h₁, h₂⟩ := hd
    simp only [Pair.add_W, Pair.add_C] at *
    unfold pay at h ⊢
    simp only at h ⊢
    repeat' split at h
    all_goals try (simp at h; done)
    simp_all only [Pair.add_W, Pair.add_C]
    rw [ite_eq_right (by simp), ite_eq_right (by omega), ite_eq_right (by omega), ite_eq_right (by simp), ite_eq_right (by simp)]
    refine ⟨_, rfl, ?_⟩
    simp only [Config.mk.injEq, true_and, and_true]
    exact Pair.ext' (by simp only [Pair.add_W]; omega) (by simp only [Pair.add_C]; omega)
  · cases h

theorem step_down_halt {P σ c d o} (h : step P σ (c.up d) = .stop o)
    (hf : o.result.finished = true) :
    ∃ o', step P σ c = .stop o' ∧ o'.result = o.result ∧ o'.trace = o.trace := by
  unfold step at h ⊢
  simp only [Config.up] at *
  split at h
  · cases h
  · exfalso
    unfold pay at h
    simp only at h
    cases σ <;> simp only at h
    all_goals
      repeat' split at h
      all_goals cases h
      all_goals simp [End.finished] at hf
  · cases h; exact ⟨_, rfl, rfl, rfl⟩

theorem step_bal_le {P σ c c'} (h : step P σ c = .go c') : c'.bal ≤ c.bal := by
  unfold step at h
  split at h
  · cases h; exact ⟨Nat.le_refl _, Nat.le_refl _⟩
  · obtain ⟨hw, hc, rfl⟩ := pay_go h; exact ⟨Nat.sub_le .., Nat.sub_le ..⟩
  · cases h

theorem reach_bal_le {P σ c c'} (h : Reach P σ c c') : c'.bal ≤ c.bal := by
  induction h with
  | refl => exact ⟨Nat.le_refl _, Nat.le_refl _⟩
  | step hs _ ih =>
    have := step_bal_le hs
    exact ⟨Nat.le_trans ih.1 this.1, Nat.le_trans ih.2 this.2⟩

theorem reach_down {P σ d e} : ∀ {c₀ c}, Reach P σ c₀ e → c₀ = Config.up c d → d ≤ e.bal →
    ∃ e', Reach P σ c e' ∧ e = e'.up d := by
  intro c₀ c h
  induction h generalizing c with
  | refl => rintro rfl _; exact ⟨c, .refl c, rfl⟩
  | step hs hr ih =>
    rintro rfl hd
    have hb := reach_bal_le hr
    obtain ⟨c', hs', rfl⟩ := step_down_go hs ⟨Nat.le_trans hd.1 hb.1, Nat.le_trans hd.2 hb.2⟩
    obtain ⟨e', hr', rfl⟩ := ih rfl hd
    exact ⟨e', .step hs' hr', rfl⟩

theorem finished_stop_bal {P σ c o} (h : step P σ c = .stop o) (hf : o.result.finished = true) :
    o.bal = c.bal := by
  obtain ⟨o', h', _⟩ := step_down_halt (c := c) (d := ⟨0, 0⟩) (o := o) (by
    have : c.up ⟨0, 0⟩ = c := by cases c; rfl
    rw [this]; exact h) hf
  unfold step at h
  split at h
  · cases h
  · exfalso
    unfold pay at h
    simp only at h
    cases σ <;> simp only at h
    all_goals
      repeat' split at h
      all_goals cases h
      all_goals simp [End.finished] at hf
  · cases h; rfl

/-- A finished run needs no more than it paid. -/
theorem exact_allowance {P σ x k o} (h : Runs P σ x k o) (hf : o.result.finished = true) :
    ∃ o', Runs P σ x (total o.trace) o' ∧ o'.result = o.result ∧ o'.trace = o.trace := by
  have ha := account h
  obtain ⟨e, hr, hs⟩ := h
  have hb := finished_stop_bal hs hf
  have hk : start x k = (start x (total o.trace)).up o.bal := by
    simp only [start, Config.up, Config.mk.injEq, true_and, and_true]
    exact Pair.ext' (by simp only [Pair.add_W]; omega) (by simp only [Pair.add_C]; omega)
  obtain ⟨e', hr', rfl⟩ := reach_down hr hk (by rw [hb]; exact ⟨Nat.le_refl _, Nat.le_refl _⟩)
  obtain ⟨o', hs', h₁, h₂⟩ := step_down_halt hs hf
  exact ⟨o', ⟨e', hr', hs'⟩, h₁, h₂⟩

/-! ## The price of a program on an input -/

/-- `Price P σ x p`: some allowance lets the run finish, and the events of that run cost p together. -/
def Price (P : Program) (σ : Schedule) (x : Value) (p : Pair) : Prop :=
  ∃ k o, Runs P σ x k o ∧ o.result.finished = true ∧ total o.trace = p

/-- The run with this allowance finishes. -/
def Finishes (P : Program) (σ : Schedule) (x : Value) (k : Pair) : Prop :=
  ∃ o, Runs P σ x k o ∧ o.result.finished = true

theorem price_unique {P σ x p p'} (h : Price P σ x p) (h' : Price P σ x p') : p = p' := by
  obtain ⟨k, o, hr, hf, rfl⟩ := h
  obtain ⟨k', o', hr', hf', rfl⟩ := h'
  exact (price_independent hr hr' hf hf').2.2

/-- THEOREM 4. If p is the price of the program on this input, then the run with allowance k finishes
exactly when k covers p in work and in construction. -/
theorem finishes_iff_covers {P σ x p} (hp : Price P σ x p) (k : Pair) :
    Finishes P σ x k ↔ p.W ≤ k.W ∧ p.C ≤ k.C := by
  constructor
  · rintro ⟨o, hr, hf⟩
    obtain rfl := price_unique hp ⟨k, o, hr, hf, rfl⟩
    have := account hr
    omega
  · intro hk
    obtain ⟨k₀, o, hr, hf, rfl⟩ := hp
    obtain ⟨o₁, hr₁, h₁, _⟩ := exact_allowance hr hf
    obtain ⟨o₂, hr₂, h₂, _⟩ :=
      larger_allowance hr₁ (by rw [h₁]; exact finished_not_cut hf) (show total o.trace ≤ k from hk)
    exact ⟨o₂, hr₂, by rw [h₂, h₁]; exact hf⟩

/-- The same without a price in hand: a run finishes exactly when there is a price and it is covered. -/
theorem finishes_iff {P σ x k} :
    Finishes P σ x k ↔ ∃ p, Price P σ x p ∧ p.W ≤ k.W ∧ p.C ≤ k.C := by
  constructor
  · rintro ⟨o, hr, hf⟩
    exact ⟨_, ⟨k, o, hr, hf, rfl⟩, by have := account hr; omega, by have := account hr; omega⟩
  · rintro ⟨p, hp, hk⟩; exact (finishes_iff_covers hp k).2 hk

end LoomE3
