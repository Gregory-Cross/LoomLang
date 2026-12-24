import Borrow
import LoomE4.Names.Count
borrow "E3/LoomE3/Names/Faithful.lean" until log

/-- What was named so far: the values of the document, and every formation in the record. -/
def log (D : Catalogue) : List NEvent → Log
  | [] => D.keys
  | x :: t => x.act.made.reverse ++ log D t

borrow "E3/LoomE3/Names/Faithful.lean" from keys_doc until new_step

theorem new_step {P : Program} {x : Value} {σ : Schedule} {c c' : NConfig Nat} (hD : Good D P x) (hc : NewInv D c)
    (h : nstep newRule D P σ c = .go c') : NewInv D c' := by
  have up : ∀ {v}, NValue.In D.keys v → v.In (log D c.trace) := fun h => NValue.In.mono hc.doc _ h
  have hok := plan_ok (P := P) (in_closed (up hD.empty) (up hD.none)) (fun v hv => up (hD.literals v hv)) hc.held.1 hc.held.2
  unfold nstep at h
  split at h
  · rename_i hp; rw [hp] at hok; cases h
    exact ⟨hc.doc, hc.oneKey, hc.below, hok⟩
  · rename_i s q ops e k hp
    rw [hp] at hok
    have := npay_go h; subst this
    cases e with
    | go a c1 =>
      have hl : ∀ b, log D (⟨b, ops, a⟩ :: c.trace) = log D c.trace := fun b => by simp [log, plan_go hp]
      refine ⟨?_, ?_, ?_, ?_⟩ <;> simp only [Effect.commit]
      · rw [hl]; exact hc.doc
      · rw [hl]; exact hc.oneKey
      · rw [hl]; exact hc.below
      · unfold NConfig.OK; simp only [hl]; exact hok
    | form w =>
      have hm : ∀ x ∈ log D c.trace, x ∈ ((w.key, .formed c.names) :: log D c.trace : Log) :=
        fun x hx => List.mem_cons_of_mem _ hx
      constructor <;> simp only [Effect.commit, newRule, log, Act.made, List.reverse_cons, List.reverse_nil, List.nil_append, List.singleton_append]
      · exact fun x hx => hm x (hc.doc x hx)
      · exact oneKey_cons hc.oneKey hc.below
      · exact below_cons hc.below
      · refine ⟨⟨?_, by simp [NControl.lits]⟩, fun f hf => (hok.2 f hf).mono fun v => NValue.In.mono hm v⟩
        simp only [NControl.holders, List.mem_singleton]
        rintro v rfl
        exact in_named (List.mem_cons_self ..) fun v hv => NValue.In.mono hm v (hok.1 v hv)
    | divide q r =>
      have h1 := oneKey_cons (k := .nat q) hc.oneKey hc.below
      have b1 := below_cons (k := .nat q) hc.below
      have h2 := oneKey_cons (k := .nat r) h1 b1
      have b2 := below_cons (k := .nat r) b1
      let l : Log := (.tuple [.formed c.names, .formed (c.names + 1)], .formed (c.names + 1 + 1)) :: (.nat r, .formed (c.names + 1)) ::
        (.nat q, .formed c.names) :: log D c.trace
      have hm : ∀ x ∈ log D c.trace, x ∈ l := fun x hx => by simp only [l, List.mem_cons]; exact .inr (.inr (.inr hx))
      have hl : ∀ b, log D (⟨b, ops, .divided q r (.formed c.names) (.formed (c.names + 1)) (.formed (c.names + 1 + 1))⟩ :: c.trace) = l :=
        fun b => rfl
      constructor <;> simp only [Effect.commit, newRule, hl]
      · exact fun x hx => hm x (hc.doc x hx)
      · exact oneKey_cons h2 b2
      · exact below_cons b2
      · refine ⟨⟨?_, by simp [NControl.lits]⟩, fun f hf => (hok.2 f hf).mono fun v => NValue.In.mono hm v⟩
        simp only [NControl.holders, List.mem_singleton]
        rintro v rfl
        simp [NValue.In, InAll, NValue.name, l]
  · cases h

borrow "E3/LoomE3/Names/Faithful.lean" from after_keeps until new_end

/-- What was named stays named, and at the end too one name has one key. -/
theorem new_end {P : Program} {x : Value} {σ : Schedule} {c : NConfig Nat} (hD : Good D P x) (hc : NewInv D c) :
    let o := nrun newRule D P σ c
    (∀ y ∈ log D c.trace, y ∈ log D o.trace) ∧ OneKey (log D o.trace) ∧ ∀ v ∈ o.result.holders, v.In (log D o.trace) := by
  match h : nstep newRule D P σ c with
  | .go c' =>
    have hc' := new_step hD hc h
    obtain ⟨h1, h2, h3⟩ := new_end hD hc' (σ := σ)
    rw [nrun_go h]
    refine ⟨fun y hy => h1 y ?_, h2, h3⟩
    unfold nstep at h
    split at h
    · cases h; exact hy
    · have := npay_go h; subst this
      exact List.mem_append_right _ hy
    · cases h
  | .stop o =>
    rw [nrun_stop h]
    have up : ∀ {v}, NValue.In D.keys v → v.In (log D c.trace) := fun h => NValue.In.mono hc.doc _ h
    have hok := plan_ok (P := P) (in_closed (up hD.empty) (up hD.none)) (fun v hv => up (hD.literals v hv)) hc.held.1 hc.held.2
    unfold nstep at h
    split at h
    · cases h
    · rename_i s q ops e k hp
      have hx : ∀ b, (∀ y ∈ log D c.trace, y ∈ log D (⟨b, ops, (e.commit newRule c.names).1⟩ :: c.trace)) ∧
          OneKey (log D (⟨b, ops, (e.commit newRule c.names).1⟩ :: c.trace)) := by
        intro b
        cases e with
        | go a c1 =>
          have hl : log D (⟨b, ops, a⟩ :: c.trace) = log D c.trace := by simp [log, plan_go hp]
          simp only [Effect.commit, hl]; exact ⟨fun _ h => h, hc.oneKey⟩
        | form w =>
          exact ⟨fun y hy => List.mem_cons_of_mem _ hy, oneKey_cons hc.oneKey hc.below⟩
        | divide q r =>
          exact ⟨fun y hy => List.mem_cons_of_mem _ (List.mem_cons_of_mem _ (List.mem_cons_of_mem _ hy)),
            oneKey_cons (oneKey_cons (oneKey_cons hc.oneKey hc.below) (below_cons hc.below)) (below_cons (below_cons hc.below))⟩
      unfold npay at h
      cases σ <;> dsimp only at h <;> (repeat' split at h) <;> cases h <;>
        first
          | exact ⟨fun _ h => h, hc.oneKey, by simp [NEnd.holders]⟩
          | exact ⟨(hx _).1, (hx _).2, by simp [NEnd.holders]⟩
    · rename_i e hp
      rw [hp] at hok; cases h
      exact ⟨fun _ h => h, hc.oneKey, hok⟩
termination_by (c.erase.bal.W, measureOf P c.erase.control c.erase.stack)
decreasing_by exact step_down (nstep_go (by assumption))

borrow "E3/LoomE3/Names/Faithful.lean" from after_run
