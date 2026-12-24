import Borrow
import LoomE4.Names.Faithful
borrow "E3/LoomE3/Names/Memory.lean" until NEvent.mentions

/-- A name occurs in one event: as an operand, as the value formed or selected, or in the key. -/
def NEvent.mentions (m : Nat) (x : NEvent) : Prop :=
  .formed m ∈ x.operands ∨
    match x.act with
    | .formed k a => a = .formed m ∨ (match k with
        | .nat _ => False
        | .tuple as => .formed m ∈ as
        | .case _ _ b => b = .formed m)
    | .divided _ _ a b c => a = .formed m ∨ b = .formed m ∨ c = .formed m
    | .chose a => a = .formed m
    | .entered => False

theorem name_mem (v : NValue) : v.name ∈ v.names := by cases v <;> simp [NValue.name, NValue.names]

/-- The event that a payment writes does not name m, if m is dead and already given. -/
theorem event_silent {D : Catalogue} {P : Program} {c : NConfig Nat} {m : Nat} {s q ops e k} (b : Event)
    (hd : Dead m c) (hm : m < c.names) (hp : nplan D P c.control c.stack = .pay s q ops e k) :
    ¬ NEvent.mentions m ⟨b, ops, (e.commit newRule c.names).1⟩ := by
  have hok := plan_ok (P := P) (among_closed (not_formed_doc m))
    (fun v _ => among_dress (not_formed_doc m) v) (dead_ok (D := D) hd).1 (dead_ok (D := D) hd).2
  rw [hp] at hok
  rintro (h | h)
  · obtain ⟨v, hv, he⟩ := plan_operands hp _ h
    exact hd v (by simp [NConfig.holders, hv]) (he ▸ name_mem v)
  · cases e with
    | go a c' =>
      rcases plan_chose hp with rfl | ⟨v, rfl, rfl⟩
      · simp [Effect.commit] at h
      · simp only [Effect.commit] at h
        exact hok.1.1 v (by simp [NControl.holders]) _ (name_mem v) h
    | form w =>
      simp only [Effect.commit, newRule] at h
      rcases h with h | h
      · cases h; exact Nat.lt_irrefl _ hm
      · have hw : ∀ v ∈ w.children, v.name ≠ .formed m := fun v hv => hok.1 v hv _ (name_mem v)
        cases w with
        | nat n => exact h
        | tuple vs =>
          simp only [Shape.key, List.mem_map] at h
          obtain ⟨v, hv, he⟩ := h; exact hw v hv he
        | case c j v => exact hw v (by simp [Shape.children]) h
    | divide q r =>
      simp only [Effect.commit, newRule, Name.formed.injEq] at h; omega

/-- One step keeps a dead value dead, and its event does not name it. -/
theorem dead_step {D : Catalogue} {P : Program} {σ : Schedule} {m : Nat} {c c' : NConfig Nat}
    (hd : Dead m c) (hm : m < c.names) (h : nstep newRule D P σ c = .go c') :
    Dead m c' ∧ m < c'.names ∧ ∃ new, c'.trace = new ++ c.trace ∧ ∀ x ∈ new, ¬ x.mentions m := by
  have hok := plan_ok (P := P) (among_closed (not_formed_doc m))
    (fun v _ => among_dress (not_formed_doc m) v) (dead_ok (D := D) hd).1 (dead_ok (D := D) hd).2
  unfold nstep at h
  split at h
  · rename_i hp; rw [hp] at hok; cases h
    exact ⟨fun v hv ha => NConfig.OK.held (c := ⟨_, _, c.bal, c.trace, c.names⟩) hok v hv _ ha rfl, hm, [], rfl, by simp⟩
  · rename_i s q ops e k hp
    rw [hp] at hok
    have := npay_go h; subst this
    refine ⟨?_, ?_, [_], rfl, by simpa using event_silent _ hd hm hp⟩
    · have : NConfig.OK D (Among (· ≠ .formed m)) (⟨(e.commit newRule c.names).2.1, k, ⟨c.bal.W - q.work, c.bal.C - q.cons⟩,
          [], (e.commit newRule c.names).2.2⟩ : NConfig Nat) := by
        cases e with
        | go a c1 => exact hok
        | form w =>
          refine ⟨⟨?_, by simp [Effect.commit, NControl.lits]⟩, hok.2⟩
          simp only [Effect.commit, newRule, NControl.holders, List.mem_singleton]
          rintro v rfl
          exact among_named (fun h => by cases h; exact Nat.lt_irrefl _ hm) hok.1
        | divide q r =>
          refine ⟨⟨?_, by simp [Effect.commit, NControl.lits]⟩, hok.2⟩
          simp only [Effect.commit, newRule, NControl.holders, List.mem_singleton]
          rintro v rfl a ha rfl
          simp only [NValue.names, namesAll, List.mem_cons, List.append_nil, List.cons_append, List.nil_append, List.not_mem_nil, or_false,
            Name.formed.injEq] at ha
          omega
      exact fun v hv ha => this.held v hv _ ha rfl
    · cases e with
      | go a c1 => exact hm
      | form w => exact Nat.lt_succ_of_lt hm
      | divide q r => exact Nat.lt_succ_of_lt (Nat.lt_succ_of_lt (Nat.lt_succ_of_lt hm))
  · cases h

borrow "E3/LoomE3/Names/Memory.lean" from dead_stays_dead
