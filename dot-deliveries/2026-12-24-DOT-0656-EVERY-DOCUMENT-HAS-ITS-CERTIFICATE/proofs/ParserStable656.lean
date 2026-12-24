import LoomE4.Decode
namespace LoomE4.Reader656
open LoomE4.Decode
set_option maxHeartbeats 3000000
-- The only new parser sentinel which represents exhausting this internal
-- recursion argument. Stable means all results except that sentinel fixed.
def sentinel : String := "document: internal reader fuel"
def Stable {α:Type} (a b:Except String α):Prop := a=.error sentinel ∨ a=b
theorem stable_refl {α:Type}(a:R α):Stable a a := .inr rfl
theorem stable_zero {α:Type}(a:R α):Stable (.error sentinel) a := .inl rfl
theorem stable_bind {α β:Type}{a b:R α}{f g:α→R β}
    (h:Stable a b)(hfg:∀ x,Stable (f x) (g x)):
    Stable (a >>= f) (b >>= g) := by
  rcases h with h|h
  · subst a; exact stable_zero _
  · subst b
    cases a with
    | error msg=>exact stable_refl _
    | ok x=>exact hfg x

theorem stable_of_no_sentinel {α:Type}{a b:R α}(h:Stable a b)(hn:a≠.error sentinel):a=b :=
  h.resolve_left hn
theorem stable_success {α:Type}{a b:R α}{val:α}(h:Stable a b)(ha:a=.ok val):b=.ok val := by
  have e:=stable_of_no_sentinel h (by simp [ha]); rw [←e,ha]

-- Induct on the old fuel simultaneously for all three mutual functions.
def StableAll (fuel:Nat):Prop :=
 (∀ more, fuel≤more → ∀ room cs,Stable (readValueFuel fuel room cs) (readValueFuel more room cs)) ∧
 (∀ more, fuel≤more → ∀ room acc cs,Stable (readItemsFuel fuel room acc cs) (readItemsFuel more room acc cs)) ∧
 (∀ more, fuel≤more → ∀ room acc cs,Stable (readMembersFuel fuel room acc cs) (readMembersFuel more room acc cs))

theorem stable_all (fuel:Nat):StableAll fuel := by
  induction fuel with
  | zero=>
    constructor
    · intros; exact stable_zero _
    · constructor <;> intros <;> exact stable_zero _
  | succ f ih=>
    obtain ⟨hv,hi,hm⟩ := ih
    constructor
    · intro more hf room cs
      cases more with
      | zero=>omega
      | succ k=>
        have hk:f≤k:=by omega
        simp only [readValueFuel]
        split
        all_goals try exact stable_refl _
        all_goals try (
          split
          all_goals try exact stable_refl _
          all_goals split <;> first | exact stable_refl _ | exact hi k hk _ _ _ | exact hm k hk _ _ _ )
        all_goals trace_state
    · constructor
      · intro more hf room acc cs
        cases more with
        | zero=>omega
        | succ k=>
          have hk:f≤k:=by omega
          simp only [readItemsFuel]
          apply stable_bind (hv k hk room cs)
          rintro ⟨v,rest⟩
          split <;> first | exact stable_refl _ | exact hi k hk _ _ _
      · intro more hf room acc cs
        cases more with
        | zero=>omega
        | succ k=>
          have hk:f≤k:=by omega
          simp only [readMembersFuel]
          split
          all_goals try exact stable_refl _
          apply stable_bind (stable_refl _)
          intro x
          split
          · exact stable_refl _
          · split <;> try exact stable_refl _
            apply stable_bind (hv k hk room _)
            intro y
            split <;> first | exact stable_refl _ | exact hm k hk _ _ _
#print axioms stable_all
end LoomE4.Reader656
