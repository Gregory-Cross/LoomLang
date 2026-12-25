import LoopKit703
namespace LoomE3.LoopKit703

-- Uniform cap for a returning countdown; the result and environment can vary.
theorem countdown_uniform {S : Type} (P : Program) (e : Expr)
    (I : Nat → S → Prop) (env : Nat → S → List Value) (value : Nat → S → Value)
    (z step : Pair)
    (base : ∀ s, I 0 s → Bound P (env 0 s) e (value 0 s) (z + scale 0 step))
    (next : ∀ n s, I (n+1) s → ∃ t, I n t ∧
      (Bound P (env n t) e (value n t) (z + scale n step) →
       Bound P (env (n+1) s) e (value (n+1) s) (step + (z + scale n step)))) :
    ∀ n s, I n s → Bound P (env n s) e (value n s) (z+scale n step) := by
  apply countdown I (fun n s => Bound P (env n s) e (value n s) (z+scale n step)) base
  intro n s hs
  obtain ⟨t,ht,hn⟩ := next n s hs
  refine ⟨t,ht,fun ih => ?_⟩
  simpa only [uniform_step] using hn ih

-- Uniform cap for consuming exactly one list element, at any invariant state.
theorem list_uniform {A S : Type} (P : Program) (e : Expr)
    (I : List A → S → Prop) (env : List A → S → List Value) (value : List A → S → Value)
    (z step : Pair)
    (base : ∀ s, I [] s → Bound P (env [] s) e (value [] s) (z+scale 0 step))
    (next : ∀ a xs s, I (a::xs) s → ∃ t, I xs t ∧
      (Bound P (env xs t) e (value xs t) (z+scale xs.length step) →
       Bound P (env (a::xs) s) e (value (a::xs) s) (step+(z+scale xs.length step)))) :
    ∀ xs s, I xs s → Bound P (env xs s) e (value xs s) (z+scale xs.length step) := by
  apply list_loop I (fun xs s => Bound P (env xs s) e (value xs s) (z+scale xs.length step)) base
  intro a xs s hs
  obtain ⟨t,ht,hn⟩ := next a xs s hs
  refine ⟨t,ht,fun ih => ?_⟩
  simpa only [List.length_cons,uniform_step] using hn ih

#print axioms countdown_uniform
#print axioms list_uniform
end LoomE3.LoopKit703
