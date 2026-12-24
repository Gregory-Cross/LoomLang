import Kit608
namespace LoomE4.Kit608
theorem weak_rank (S : Type) (r:S→Nat) (p:S→Prop)
    (step:∀ s,(∀ t,r t≤r s→p t)→p s) (s:S):p s :=
  (measure r).wf.induction s fun s ih=>step s ih
end LoomE4.Kit608
