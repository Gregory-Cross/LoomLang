import Kit608
namespace LoomE4.Kit608
example : onOrder (primEvent .compare (.nat 0) (.nat 1)).2 (fun _ => some (.nat 5)) (some (.nat 6)) = some (.nat 6) := by simpa using guard_nat 0 (some (.nat 5)) (some (.nat 6))
example : (primEvent .bor (.nat 2) (.nat 1)).2=.nat 3 := bor_nat 2 1
example : (getEvent (.tuple [.nat (7/3),.nat (7%3)]) (.nat 1)).2=.nat 1 := rem_get 7 3
example (S : Type) (r:S→Nat) (p:S→Prop) (step:∀ s,(∀ t,r t<r s→p t)→p s) (s:S):p s := decreasing r p step s
end LoomE4.Kit608
