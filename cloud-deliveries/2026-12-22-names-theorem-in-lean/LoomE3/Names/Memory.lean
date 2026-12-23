import LoomE3.Names.Faithful
/-
What a run under the decided rule has to remember.

A state has five parts: what is being evaluated, what waits, the two balances, the record so far, and what
the naming rule keeps. The record is an output. The theorems say that the run needs of it only how often
each site was visited, and that a value which lost its last holder is never named again; so its memory may
be given back at that moment. The rule of today has neither property, and two small runs show it.
-/
namespace LoomE3.Names

/-- The part of a state on which the rest of the run depends: the control and the waiting frames, whose
values are the held ones; the balances; the counter; and for each site the number of its next visit. -/
structure Core where
  control : NControl
  stack : List NFrame
  bal : Pair
  counter : Nat
  visits : Site → Nat

def NConfig.core (c : NConfig Nat) : Core :=
  ⟨c.control, c.stack, c.bal, c.names, fun s => visitOf s (c.trace.map NEvent.base)⟩

/-- Two results of one step agree but for the records t and u from before. -/
def Agree (t u : List NEvent) : NNext Nat → NNext Nat → Prop
  | .go c, .go d => c.core = d.core ∧ ∃ new, c.trace = new ++ t ∧ d.trace = new ++ u
  | .stop o, .stop o' => o.result = o'.result ∧ o.bal = o'.bal ∧ o.names = o'.names ∧
      ∃ new, o.trace = new ++ t ∧ o'.trace = new ++ u
  | _, _ => False

theorem visits_cons {t u : List NEvent} {x : NEvent}
    (h : ∀ s, visitOf s (t.map NEvent.base) = visitOf s (u.map NEvent.base)) (s : Site) :
    visitOf s ((x :: t).map NEvent.base) = visitOf s ((x :: u).map NEvent.base) := by
  have := h s
  simp only [visitOf, List.map_cons, List.countP_cons] at *; omega

theorem step_core {D : Catalogue} {P : Program} {σ : Schedule} {c d : NConfig Nat} (h : c.core = d.core) :
    Agree c.trace d.trace (nstep newRule D P σ c) (nstep newRule D P σ d) := by
  obtain ⟨c1, c2, c3, t, c5⟩ := c
  obtain ⟨d1, d2, d3, u, d5⟩ := d
  simp only [NConfig.core, Core.mk.injEq] at h
  obtain ⟨rfl, rfl, rfl, rfl, hv⟩ := h
  have hv := congrFun hv
  unfold nstep
  dsimp only
  cases nplan D P c1 c2 with
  | move c' k => exact ⟨by simp [NConfig.core, funext hv], [], rfl, rfl⟩
  | halt e => exact ⟨rfl, rfl, rfl, [], rfl, rfl⟩
  | pay s q ops e k =>
    unfold npay
    simp only [hv s]
    cases σ <;> dsimp only <;> (repeat' split) <;>
      first
        | exact ⟨rfl, rfl, rfl, [], rfl, rfl⟩
        | exact ⟨rfl, rfl, rfl, [_], rfl, rfl⟩
        | exact ⟨by simp only [NConfig.core, Core.mk.injEq, true_and]; exact funext (visits_cons hv), [_], rfl, rfl⟩

/-- THE CORE DECIDES. Under the decided rule two states with one core, however different their pasts, have
the same rest of the run: the same end, balances and counter, and the same further events with the same
names. So nothing about a past value has to be kept. -/
theorem core_decides {D : Catalogue} {P : Program} {σ : Schedule} {c d : NConfig Nat} (h : c.core = d.core) :
    let o := nrun newRule D P σ c
    let o' := nrun newRule D P σ d
    o.result = o'.result ∧ o.bal = o'.bal ∧ o.names = o'.names ∧
      ∃ new, o.trace = new ++ c.trace ∧ o'.trace = new ++ d.trace := by
  have hs := step_core (D := D) (P := P) (σ := σ) h
  match hc : nstep newRule D P σ c, hd : nstep newRule D P σ d with
  | .stop o, .stop o' => rw [hc, hd] at hs; rw [nrun_stop hc, nrun_stop hd]; exact hs
  | .go c', .go d' =>
    rw [hc, hd] at hs
    obtain ⟨h1, new, e1, e2⟩ := hs
    rw [nrun_go hc, nrun_go hd]
    obtain ⟨r1, r2, r3, new', f1, f2⟩ := core_decides h1
    exact ⟨r1, r2, r3, new' ++ new, by simp [f1, e1], by simp [f2, e2]⟩
  | .go _, .stop _ | .stop _, .go _ => rw [hc, hd] at hs; exact hs.elim
termination_by (c.erase.bal.W, measureOf P c.erase.control c.erase.stack)
decreasing_by exact step_down (nstep_go (by assumption))

/-! ## A value without a holder is gone for good -/

/-- The name `["formed",m]` occurs in no value that the state holds, at no depth. -/
def Dead (m : Nat) (c : NConfig Nat) : Prop := ∀ v ∈ c.holders, Name.formed m ∉ v.names

theorem plan_operands {D : Catalogue} {P : Program} {c k s q ops e k'} (h : nplan D P c k = .pay s q ops e k') :
    ∀ a ∈ ops, ∃ v ∈ c.holders, v.name = a := by
  unfold nplan at h
  split at h
  all_goals try (simp at h; done)
  · simp only [NPlan.pay.injEq] at h; obtain ⟨_, _, rfl, _⟩ := h; simp [NControl.holders]
  · split at h
    · simp only [NPlan.pay.injEq] at h; obtain ⟨_, _, rfl, _⟩ := h; simp
    · simp at h
  · simp only [NPlan.pay.injEq] at h; obtain ⟨_, _, rfl, _⟩ := h; simp
  · split at h
    · simp only [NPlan.pay.injEq] at h; obtain ⟨_, _, rfl, _⟩ := h
      intro a ha; obtain ⟨v, hv, rfl⟩ := List.mem_map.1 ha
      exact ⟨v, by simp [NControl.holders, hv], rfl⟩
    · simp at h
  · split at h
    · simp at h
    · split at h
      · simp at h
      · split at h <;> simp at h
  · split at h <;> simp at h

theorem not_formed_doc (m : Nat) (d : DocName) : Name.doc d ≠ Name.formed m := by simp

theorem dead_ok {D : Catalogue} {m : Nat} {c : NConfig Nat} (h : Dead m c) : c.OK D (Among (· ≠ .formed m)) := by
  have hv : ∀ v ∈ c.holders, Among (· ≠ .formed m) v := fun v hv a ha he => h v hv (he ▸ ha)
  exact ⟨⟨fun v h => hv v (by simp [NConfig.holders, h]), fun v _ => among_dress (not_formed_doc m) v⟩,
    fun f hf => ⟨fun v h => hv v (List.mem_append_right _ (List.mem_flatMap.2 ⟨f, hf, h⟩)),
      fun v _ => among_dress (not_formed_doc m) v⟩⟩

/-- A name occurs in one event: as an operand, as the value formed or selected, or in the key. -/
def NEvent.mentions (m : Nat) (x : NEvent) : Prop :=
  .formed m ∈ x.operands ∨
    match x.act with
    | .formed k a _ => a = .formed m ∨ (match k with
        | .nat _ => False
        | .tuple as => .formed m ∈ as
        | .case _ _ b => b = .formed m)
    | .chose a => a = .formed m
    | .entered => False

theorem name_mem (v : NValue) : v.name ∈ v.names := by cases v <;> simp [NValue.name, NValue.names]

theorem effect_chose {D : Catalogue} {op : Op} {vs : List NValue} {a c}
    (h : effect D op vs = some (.go a c)) : a = .entered ∨ ∃ v, a = .chose v.name ∧ c = .ret v := by
  unfold effect at h
  split at h <;> simp only [Option.some.injEq, reduceCtorEq] at h
  · cases h; exact .inl rfl
  · unfold primEffect at h; split at h <;> simp [Effect.choose] at h
    obtain ⟨rfl, rfl⟩ := h; exact .inr ⟨_, rfl, rfl⟩
  · unfold lengthEffect at h; split at h <;> simp [Effect.choose] at h
    obtain ⟨rfl, rfl⟩ := h; exact .inr ⟨_, rfl, rfl⟩
  · unfold getEffect at h; split at h
    · split at h <;> (simp [Effect.choose] at h; obtain ⟨rfl, rfl⟩ := h; exact .inr ⟨_, rfl, rfl⟩)
    · simp [Effect.choose] at h; obtain ⟨rfl, rfl⟩ := h; exact .inr ⟨_, rfl, rfl⟩

theorem plan_chose {D : Catalogue} {P : Program} {c k s q ops a c' k'}
    (h : nplan D P c k = .pay s q ops (.go a c') k') : a = .entered ∨ ∃ v, a = .chose v.name ∧ c' = .ret v := by
  unfold nplan at h
  split at h
  all_goals try (simp at h; done)
  · simp at h; exact .inl h.2.2.2.1.1.symm
  · split at h
    · simp [Effect.choose] at h; exact .inr ⟨_, h.2.2.2.1.1.symm, h.2.2.2.1.2.symm⟩
    · simp at h
  · simp [Effect.choose] at h; exact .inr ⟨_, h.2.2.2.1.1.symm, h.2.2.2.1.2.symm⟩
  · split at h
    · rename_i q' e he
      simp only [NPlan.pay.injEq] at h
      obtain ⟨_, _, _, rfl, _⟩ := h
      unfold event at he
      split at he
      · rename_i he'
        simp only [Option.some.injEq, Prod.mk.injEq] at he; obtain ⟨_, rfl⟩ := he
        exact effect_chose he'
      · simp at he
    · simp at h
  · split at h
    · simp at h
    · split at h
      · simp at h
      · split at h <;> simp at h
  · split at h <;> simp at h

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
      exact fun v hv ha => this.held v hv _ ha rfl
    · cases e with
      | go a c1 => exact hm
      | form w => exact Nat.lt_succ_of_lt hm
  · cases h

/-- A value that is formed and has no holder never has one again, and no later event names it. -/
theorem dead_stays_dead {D : Catalogue} {P : Program} {σ : Schedule} {m n : Nat} {c c' : NConfig Nat}
    (hd : Dead m c) (hm : m < c.names) (h : after newRule D P σ n c = some c') :
    Dead m c' ∧ ∃ new, c'.trace = new ++ c.trace ∧ ∀ x ∈ new, ¬ x.mentions m := by
  induction n generalizing c with
  | zero => cases h; exact ⟨hd, [], rfl, by simp⟩
  | succ n ih =>
    simp only [after] at h
    split at h
    · rename_i c1 hg
      obtain ⟨h1, h2, new, h3, h4⟩ := dead_step hd hm hg
      obtain ⟨h5, new', h6, h7⟩ := ih h1 h2 h
      refine ⟨h5, new' ++ new, by simp [h6, h3], fun x hx => ?_⟩
      rcases List.mem_append.1 hx with hx | hx
      · exact h7 x hx
      · exact h4 x hx
    · simp at h

/-- The end of the run does not name it either: neither the result, nor the arguments of a failure, nor the
operands of a refusal, nor a last event stopped at its commit. -/
theorem dead_at_end {D : Catalogue} {P : Program} {σ : Schedule} {m : Nat} {c : NConfig Nat}
    (hd : Dead m c) (hm : m < c.names) :
    let o := nrun newRule D P σ c
    (∀ v ∈ o.result.holders, Name.formed m ∉ v.names) ∧
    (∀ r ops, o.result = .cut r ops → Name.formed m ∉ ops) ∧
    ∃ new, o.trace = new ++ c.trace ∧ ∀ x ∈ new, ¬ x.mentions m := by
  match h : nstep newRule D P σ c with
  | .go c' =>
    obtain ⟨h1, h2, new, h3, h4⟩ := dead_step hd hm h
    obtain ⟨e1, e2, new', e3, e4⟩ := dead_at_end (D := D) (P := P) (σ := σ) h1 h2
    rw [nrun_go h]
    refine ⟨e1, e2, new' ++ new, by simp [e3, h3], fun x hx => ?_⟩
    rcases List.mem_append.1 hx with hx | hx
    · exact e4 x hx
    · exact h4 x hx
  | .stop o =>
    rw [nrun_stop h]
    have hok := plan_ok (P := P) (among_closed (not_formed_doc m))
      (fun v _ => among_dress (not_formed_doc m) v) (dead_ok (D := D) hd).1 (dead_ok (D := D) hd).2
    unfold nstep at h
    split at h
    · cases h
    · rename_i s q ops e k hp
      have hops : Name.formed m ∉ ops := fun ho => by
        obtain ⟨v, hv, he⟩ := plan_operands hp _ ho
        exact hd v (by simp [NConfig.holders, hv]) (he ▸ name_mem v)
      have hx := fun b => event_silent b hd hm hp
      unfold npay at h
      cases σ <;> dsimp only at h <;> (repeat' split at h) <;> cases h <;>
        refine ⟨by simp [NEnd.holders], ?_, ?_⟩ <;>
        first
          | (intro r ops' h'; cases h'; done)
          | (intro r ops' h'; cases h'; exact hops)
          | exact ⟨[], rfl, by simp⟩
          | exact ⟨[_], rfl, by simpa using hx _⟩
    · rename_i e hp
      rw [hp] at hok; cases h
      refine ⟨fun v hv ha => hok v hv _ ha rfl, ?_, [], rfl, by simp⟩
      intro r ops he; cases he
      unfold nplan at hp
      split at hp <;> (try (simp at hp; done)) <;> (repeat' split at hp) <;> simp at hp
termination_by (c.erase.bal.W, measureOf P c.erase.control c.erase.stack)
decreasing_by exact step_down (nstep_go (by assumption))

/-! ## The rule of today has neither property -/

namespace Example

def at' (d o : String) : Site := ⟨d, o⟩
/-- 0, 4 and 5 are the naturals of the document. -/
def D : Catalogue := ⟨[(.nat 0, .zero), (.nat 4, .label "four"), (.nat 5, .label "five")]⟩
/-- main(x) = last(drop(tuple(x))), drop(y) = 0, last(z) = tuple(4). When the body of `last` begins, the
tuple formed first has no holder. -/
def P : Program := ⟨[], [
  ⟨"main", 1, .plain (.call (at' "main" "l") 2 [.call (at' "main" "d") 1 [.tup (at' "main" "t") [.loc (at' "main" "x") 0]]])⟩,
  ⟨"drop", 1, .plain (.lit (at' "drop" "z") (.nat 0))⟩,
  ⟨"last", 1, .plain (.tup (at' "last" "t") [.lit (at' "last" "four") (.nat 4)])⟩], 0⟩

/-- The state after n steps of the run of today on the natural x. -/
def old (x n : Nat) : Option (NConfig Table) := after oldRule D P none n (nstart D D.table (.nat x) ⟨100, 100⟩)
def new (x n : Nat) : Option (NConfig Nat) := after newRule D P none n (nstart D 1 (.nat x) ⟨100, 100⟩)

/-- What a state holds, by names: enough to see whether a value is there. -/
def held {S : Type} (c : Option (NConfig S)) : List Name := (c.map fun c => namesAll c.holders).getD []

/-- The old rule brings a name back: `["formed",1]` is held after 11 steps, held by nothing after 17, and
held again after 23. Under the decided rule the second tuple is value 2. -/
theorem old_name_returns :
    Name.formed 1 ∈ held (old 4 11) ∧ Name.formed 1 ∉ held (old 4 17) ∧ Name.formed 1 ∈ held (old 4 23) ∧
    Name.formed 1 ∉ held (new 4 23) ∧ Name.formed 2 ∈ held (new 4 23) := by decide

/-- The old rule needs the dead: after 17 steps the runs on 4 and on 5 hold the same values, wait for the
same frames, and have the same balances, counter and events, sites and prices alike; and 6 steps later one
has formed a value of the old name 1 and the other one of the new name 2. No state that keeps only what is
held, with the balances, the counter and the visits, can tell which name to give. -/
theorem old_needs_the_dead :
    (old 4 17).map NConfig.control = (old 5 17).map NConfig.control ∧
    (old 4 17).map NConfig.stack = (old 5 17).map NConfig.stack ∧
    (old 4 17).map NConfig.bal = (old 5 17).map NConfig.bal ∧
    (old 4 17).map (fun c => c.names.next) = (old 5 17).map (fun c => c.names.next) ∧
    (old 4 17).map (fun c => c.trace.map NEvent.base) = (old 5 17).map (fun c => c.trace.map NEvent.base) ∧
    held (old 4 23) = [.formed 1, .doc (.label "four")] ∧
    held (old 5 23) = [.formed 2, .doc (.label "four")] :=
  ⟨rfl, rfl, by decide, by decide, by decide, by decide, by decide⟩

/-- The document of the example is in order. -/
theorem good : Good D P (.nat 4) ∧ Good D P (.nat 5) :=
  ⟨Catalogue.good_sound (by decide), Catalogue.good_sound (by decide)⟩

end Example

end LoomE3.Names
