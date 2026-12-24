import Kit608
namespace LoomE4.Kit608
theorem wrong_guard : onOrder (primEvent .compare (.nat 0) (.nat 1)).2 (fun _ => some (.nat 5)) (some (.nat 6)) = some (.nat 5) := by
  simpa using guard_nat 0 (some (.nat 5)) (some (.nat 6))
end LoomE4.Kit608
