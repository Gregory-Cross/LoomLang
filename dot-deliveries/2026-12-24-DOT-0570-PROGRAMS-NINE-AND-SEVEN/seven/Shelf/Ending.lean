import Shelf.Meaning

namespace LoomE3

/-- A finite path of plans, taking every paid event, retaining the final End. No allowance or host choice. -/
inductive Intrinsic (P : Program) : Control → List Frame → End → Prop where
  | halt {c k e} : plan P c k = .halt e → Intrinsic P c k e
  | move {c k c' k' e} : plan P c k = .move c' k' → Intrinsic P c' k' e → Intrinsic P c k e
  | pay {c k s q c' k' e} : plan P c k = .pay s q c' k' → Intrinsic P c' k' e → Intrinsic P c k e

theorem Intrinsic.unique {P c k e e'} (h : Intrinsic P c k e) (h' : Intrinsic P c k e') : e = e' := by
  induction h generalizing e' <;> cases h' <;> grind

/-- Real paid steps erase to a path of plans. -/
theorem Intrinsic.of_reach {P σ a b e} (h : Reach P σ a b) (he : Intrinsic P b.control b.stack e) :
    Intrinsic P a.control a.stack e := by
  induction h with
  | refl => exact he
  | step hs _ ih =>
    have z := ih he
    unfold step at hs
    split at hs
    · rename_i hp; cases hs; exact .move hp z
    · rename_i hp; obtain ⟨_, _, rfl⟩ := pay_go hs; exact .pay hp z
    · contradiction

theorem Intrinsic.of_ends {P a o} (h : Ends P none a o) (hc : o.result.isCut = false) :
    Intrinsic P a.control a.stack o.result := by
  obtain ⟨b, hr, hs⟩ := h
  apply Intrinsic.of_reach hr
  unfold step at hs
  split at hs
  · contradiction
  · unfold LoomE3.pay at hs
    simp only [Schedule.hits, Bool.false_eq_true, ite_false] at hs
    repeat' split at hs
    all_goals cases hs <;> contradiction
  · rename_i hp; cases hs; exact .halt hp

/-- A finite path is realizable at some price, above any reserve and after any trace. -/
theorem Intrinsic.funded {P c k e} (h : Intrinsic P c k e) :
    ∃ p : Pair, ∀ b t, ∃ t', Ends P none ⟨c,k,b+p,t⟩ ⟨e,b,t'⟩ := by
  induction h with
  | halt hp =>
    refine ⟨⟨0,0⟩, fun b t => ⟨t, _, .refl _, ?_⟩⟩
    have hz : b + (⟨0,0⟩ : Pair) = b := Pair.ext' (by simp) (by simp)
    simp only [step, hp, hz]
  | move hp _ ih =>
    obtain ⟨p, ih⟩ := ih
    refine ⟨p, fun b t => ?_⟩
    obtain ⟨t', d, hr, hs⟩ := ih b t
    exact ⟨t', d, reach_move hp hr, hs⟩
  | @pay c k s q c' k' e hp _ ih =>
    obtain ⟨p, ih⟩ := ih
    refine ⟨q.price+p, fun b t => ?_⟩
    obtain ⟨u, hu⟩ := reach_paid (b := b+p) (t := t) hp
    obtain ⟨t', d, hr, hs⟩ := ih b u
    exact ⟨t', d, by rw [Pair.split]; exact hu.trans hr, hs⟩

theorem plan_intrinsic_end {P c k e} (h : plan P c k = .halt e) :
    e.isCut = false ∧ (∀ i out, e ≠ .interrupted i out) := by
  unfold plan at h
  split at h
  all_goals repeat' split at h
  all_goals cases h <;> simp [End.isCut]

theorem Intrinsic.not_cut {P c k e} (h : Intrinsic P c k e) : e.isCut = false := by
  induction h with
  | halt hp => exact (plan_intrinsic_end hp).1
  | move _ _ ih => exact ih
  | pay _ _ ih => exact ih

theorem Intrinsic.not_interrupted {P c k e} (h : Intrinsic P c k e) : ∀ i out, e ≠ .interrupted i out := by
  induction h with
  | halt hp => exact (plan_intrinsic_end hp).2
  | move _ _ ih => exact ih
  | pay _ _ ih => exact ih

open Classical in
/-- Intrinsic ending of a definition. None means no finite all-paid path, not a cut. -/
noncomputable def Program.ending (P : Program) (f : Nat) (vs : List Value) : Option End :=
  if h : ∃ e, Intrinsic P (.transfer f vs) [] e then some h.choose else none

theorem ending_iff {P : Program} {f vs e} : P.ending f vs = some e ↔ Intrinsic P (.transfer f vs) [] e := by
  unfold Program.ending
  split
  · rename_i h; rw [Option.some.injEq]; exact ⟨fun eq => eq ▸ h.choose_spec, fun z => h.choose_spec.unique z⟩
  · rename_i h; exact ⟨nofun, fun z => absurd ⟨e,z⟩ h⟩

theorem ending_iff_ends {P : Program} {f vs e} : P.ending f vs = some e ↔
    e.isCut = false ∧ ∃ b o, Ends P none ⟨.transfer f vs,[],b,[]⟩ o ∧ o.result = e := by
  rw [ending_iff]
  constructor
  · intro h
    obtain ⟨p,hp⟩ := h.funded
    obtain ⟨t,ht⟩ := hp ⟨0,0⟩ []
    exact ⟨h.not_cut, _, _, ht, rfl⟩
  · rintro ⟨hc,b,o,h,he⟩
    exact he ▸ Intrinsic.of_ends h (he.symm ▸ hc)

theorem ending_returned_iff {P : Program} {f vs v} :
    P.ending f vs = some (.returned v) ↔ P.value f vs = some v := by
  rw [ending_iff_ends, value_iff]
  constructor
  · rintro ⟨_, b,o,⟨d,hr,hs⟩,he⟩
    have a : Answer P d.control d.stack v := by
      unfold step at hs
      split at hs
      · contradiction
      · unfold LoomE3.pay at hs
        simp only [Schedule.hits, Bool.false_eq_true, ite_false] at hs
        repeat' split at hs
        all_goals cases hs <;> contradiction
      · rename_i hp; cases hs; exact back_halt (he ▸ hp)
    obtain ⟨w, hw, hwv⟩ := back_reach hr a
    exact hwv ▸ hw
  · intro h
    obtain ⟨p,hp⟩ := h.reach
    obtain ⟨t,ht⟩ := hp [] ⟨0,0⟩ []
    exact ⟨rfl,_,_,⟨_,ht,rfl⟩,rfl⟩

theorem ending_of_run {P σ x b o} (h : Runs P σ x b o) (hf : o.result.finished = true) :
    P.ending P.entry [x] = some o.result := by
  rcases runs_without_schedule h with ⟨i,out,he⟩ | h'
  · rw [he] at hf; contradiction
  · have z := Intrinsic.of_ends h' (finished_not_cut hf)
    rw [ending_iff]
    cases z with
    | pay hp z => cases hp; exact z
    | halt hp => contradiction
    | move hp _ => contradiction

theorem runs_of_ending {P : Program} {x e} (h : P.ending P.entry [x] = some e) :
    ∃ b o, Runs P none x b o ∧ o.result = e := by
  have z : Intrinsic P (.enter x) [] e := .pay rfl (ending_iff.1 h)
  obtain ⟨p,hp⟩ := z.funded
  obtain ⟨t,ht⟩ := hp ⟨0,0⟩ []
  exact ⟨_,_,ht,rfl⟩

open Classical in
/-- The same finite ending for any current control and pending stack. -/
noncomputable def Program.endingAt (P : Program) (c : Control) (k : List Frame) : Option End :=
  if h : ∃ e, Intrinsic P c k e then some h.choose else none

theorem endingAt_iff {P c k e} : P.endingAt c k = some e ↔ Intrinsic P c k e := by
  unfold Program.endingAt
  split
  · rename_i h; rw [Option.some.injEq]; exact ⟨fun eq => eq ▸ h.choose_spec, fun z => h.choose_spec.unique z⟩
  · rename_i h; exact ⟨nofun, fun z => absurd ⟨e,z⟩ h⟩

theorem endingAt_move {P c k c' k'} (h : plan P c k = .move c' k') :
    P.endingAt c k = P.endingAt c' k' := by
  ext e
  rw [endingAt_iff,endingAt_iff]
  refine ⟨fun z => ?_, .move h⟩
  cases z <;> grind

theorem endingAt_pay {P c k c' k' s q} (h : plan P c k = .pay s q c' k') :
    P.endingAt c k = P.endingAt c' k' := by
  ext e
  rw [endingAt_iff,endingAt_iff]
  refine ⟨fun z => ?_, .pay h⟩
  cases z <;> grind

theorem endingAt_halt {P c k e} (h : plan P c k = .halt e) :
    P.endingAt c k = some e := endingAt_iff.2 (.halt h)

theorem endingAt_transfer (P : Program) (f : Nat) (vs : List Value) :
    P.ending f vs = P.endingAt (.transfer f vs) [] := by
  ext e; rw [ending_iff,endingAt_iff]

theorem ending_plain {P : Program} {f vs d e} (hd : P.defs[f]? = some d) (hb : d.body = .plain e) :
    P.ending f vs = P.endingAt (.eval vs e) [] := by
  rw [endingAt_transfer]; exact endingAt_move (by simp only [plan,hd,hb])

theorem ending_ruled {P : Program} {f vs d rs} (hd : P.defs[f]? = some d) (hb : d.body = .ruled rs) :
    P.ending f vs = match firstMatch rs vs with
      | some (bs,e) => P.endingAt (.eval bs e) []
      | none => some (.failed f vs) := by
  rw [endingAt_transfer]
  cases hm : firstMatch rs vs with
  | none => exact endingAt_halt (by simp only [plan,hd,hb,hm])
  | some r => cases r; exact endingAt_move (by simp only [plan,hd,hb,hm])

end LoomE3
