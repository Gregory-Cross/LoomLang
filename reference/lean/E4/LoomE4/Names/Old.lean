import Borrow
import LoomE4.Names.Memory
borrow "E3/LoomE3/Names/Old.lean" until old_step

/-- The table of the earlier rule is in order. -/
structure TableOk (D : Catalogue) (T : Table) : Prop where
  doc : ∀ x ∈ D.keys, x ∈ T.keys
  oneKey : OneKey T.keys
  oneName : OneName T.keys
  below : ∀ k a, (k, a) ∈ T.keys → Below T.next a

/-- One formation under the earlier rule: the table stays in order, loses nothing, and has the new key under the name that was given. -/
theorem form_ok {T : Table} (h : TableOk D T) (key : Key) :
    TableOk D (oldRule.form T key).2 ∧ (∀ x ∈ T.keys, x ∈ (oldRule.form T key).2.keys) ∧
      (key, (oldRule.form T key).1) ∈ (oldRule.form T key).2.keys := by
  cases hl : T.keys.lookup key with
  | some a => simp only [oldRule, hl]; exact ⟨⟨h.doc, h.oneKey, h.oneName, h.below⟩, fun _ hx => hx, lookup_mem hl⟩
  | none =>
    simp only [oldRule, hl]
    have hm : ∀ x ∈ T.keys, x ∈ ((key, .formed T.next) :: T.keys : Log) := fun x hx => List.mem_cons_of_mem _ hx
    refine ⟨⟨fun x hx => hm x (h.doc x hx), oneKey_cons h.oneKey h.below, ?_, below_cons h.below⟩, hm, List.mem_cons_self ..⟩
    intro k a a' ha ha'
    rcases List.mem_cons.1 ha with ha | ha <;> rcases List.mem_cons.1 ha' with ha' | ha'
    · cases ha; cases ha'; rfl
    · cases ha; exact absurd ha' (lookup_not_mem hl _)
    · cases ha'; exact absurd ha (lookup_not_mem hl _)
    · exact h.oneName _ _ _ ha ha'

theorem old_step {P : Program} {x : Value} {σ : Schedule} {c c' : NConfig Table} (hD : Good D P x) (hc : OldInv D c)
    (h : nstep oldRule D P σ c = .go c') : OldInv D c' := by
  have up : ∀ {v}, NValue.In D.keys v → v.In c.names.keys := fun h => NValue.In.mono hc.doc _ h
  have hok := plan_ok (P := P) (in_closed (up hD.empty) (up hD.none)) (fun v hv => up (hD.literals v hv)) hc.held.1 hc.held.2
  unfold nstep at h
  split at h
  · rename_i hp; rw [hp] at hok; cases h
    exact ⟨hc.doc, hc.oneKey, hc.oneName, hc.below, hok⟩
  · rename_i s q ops e k hp
    rw [hp] at hok
    have := npay_go h; subst this
    cases e with
    | go a c1 => exact ⟨hc.doc, hc.oneKey, hc.oneName, hc.below, hok⟩
    | form w =>
      obtain ⟨h1, h2, h3⟩ := form_ok ⟨hc.doc, hc.oneKey, hc.oneName, hc.below⟩ w.key
      refine ⟨h1.doc, h1.oneKey, h1.oneName, h1.below, ⟨?_, by simp [Effect.commit, NControl.lits]⟩, fun f hf => (hok.2 f hf).mono fun v => NValue.In.mono h2 v⟩
      simp only [Effect.commit, NControl.holders, List.mem_singleton]
      rintro v rfl
      exact in_named h3 fun v hv => NValue.In.mono h2 v (hok.1 v hv)
    | divide q r =>
      obtain ⟨a1, a2, a3⟩ := form_ok ⟨hc.doc, hc.oneKey, hc.oneName, hc.below⟩ (.nat q)
      obtain ⟨b1, b2, b3⟩ := form_ok a1 (.nat r)
      obtain ⟨c1, c2, c3⟩ := form_ok b1 (.tuple [(oldRule.form c.names (.nat q)).1, (oldRule.form (oldRule.form c.names (.nat q)).2 (.nat r)).1])
      refine ⟨c1.doc, c1.oneKey, c1.oneName, c1.below, ⟨?_, by simp [Effect.commit, NControl.lits]⟩,
        fun f hf => (hok.2 f hf).mono fun v => NValue.In.mono (fun x hx => c2 x (b2 x (a2 x hx))) v⟩
      simp only [Effect.commit, NControl.holders, List.mem_singleton]
      rintro v rfl
      exact ⟨c3, c2 _ (b2 _ a3), c2 _ b3, trivial⟩
  · cases h

borrow "E3/LoomE3/Names/Old.lean" from old_names_are_contents
