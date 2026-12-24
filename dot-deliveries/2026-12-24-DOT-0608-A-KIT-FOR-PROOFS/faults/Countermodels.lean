import Kit608
namespace LoomE4.Kit608
example : onOrder (primEvent .compare (.nat 0) (.nat 1)).2 (fun _ => some (.nat 5)) (some (.nat 6)) ≠ some (.nat 5) := by intro h; cases h
example : (primEvent .bor (.nat 2) (.nat 1)).2≠.nat 0 := by intro h; cases h
example : (getEvent (.tuple [.nat (7/3),.nat (7%3)]) (.nat 0)).2≠.nat 1 := by intro h; cases h
example : ¬ (∀ S:Type,∀ (r:S→Nat) (p:S→Prop), (∀ s,(∀ t,r t≤r s→p t)→p s)→∀ s,p s) := by
 intro h
 exact h Unit (fun _=>0) (fun _=>False) (fun s ih=>ih s (Nat.le_refl _)) ()
end LoomE4.Kit608
