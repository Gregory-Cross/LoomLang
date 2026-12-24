import Init
namespace LoomCertificateHints
/-- Use before destructing a certificate list when a length check gave 3. -/
theorem length_three {α : Type u} (xs : List α) (h : xs.length = 3) :
    ∃ a b c, xs = [a,b,c] := by
  cases xs with
  | nil => simp at h
  | cons a xs =>
    cases xs with
    | nil => simp at h
    | cons b xs =>
      cases xs with
      | nil => simp at h
      | cons c xs =>
        cases xs with
        | nil => exact ⟨a,b,c,rfl⟩
        | cons d ds => simp at h
#print axioms length_three
end LoomCertificateHints
