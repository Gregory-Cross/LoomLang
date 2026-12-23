import Loop

namespace LoomE3.Loop477

def prefixPrice {A : Type} (next : A → A) (turnP stopP : A → Pair) : Nat → A → Pair
  | 0,a => stopP a
  | n+1,a => turnP a + prefixPrice next turnP stopP n (next a)

/-- The more general fold rule: nested analyses/lets and calls before the tail
    call are allowed, provided the one-turn proof is continuation-parametric. -/
theorem context_countdown {A : Type} {P : Program} {body : Expr}
    (env : A → List Value) (I : Nat → A → Prop) (next : A → A)
    (result : A → Value) (turnP stopP : A → Pair)
    (h0 : ∀ a, I 0 a → Computes P (env a) body (result a) (stopP a))
    (hs : ∀ n a, I (n+1) a → I n (next a) ∧
      ∀ v p, Computes P (env (next a)) body v p → Computes P (env a) body v (turnP a + p)) :
    ∀ n a, I n a →
      Computes P (env a) body (result (finishState next n a)) (prefixPrice next turnP stopP n a) := by
  intro n
  induction n with
  | zero => exact h0
  | succ n ih =>
    intro a ha
    obtain ⟨hi, hturn⟩ := hs n a ha
    exact hturn _ _ (ih _ hi)

#print axioms context_countdown
end LoomE3.Loop477
