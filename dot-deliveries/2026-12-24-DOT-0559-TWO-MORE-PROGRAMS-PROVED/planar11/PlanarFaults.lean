import PlanarRun
namespace LoomE3.FiniteRun
def finishedReject (P : Program) (σ : Schedule) (fuel : Nat) (c : Config) : Bool :=
  match finish P σ fuel c with
  | none => false
  | some o => !yesResult o

theorem finishedRejectSound {P σ fuel c} (h : finishedReject P σ fuel c=true) :
    ∃ o, Ends P σ c o ∧ o.result≠.returned (.case ⟨"planar",3⟩ 0 .empty) := by
  unfold finishedReject at h
  split at h
  · contradiction
  · rename_i o he
    refine ⟨o,sound he,?_⟩
    intro hy
    simp [yesResult,hy,Value.empty] at h
#print axioms finishedRejectSound
end LoomE3.FiniteRun
