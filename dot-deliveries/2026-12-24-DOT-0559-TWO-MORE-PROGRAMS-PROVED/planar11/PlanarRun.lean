import PlanarProgram
import LoomE3.Run
namespace LoomE3
namespace FiniteRun
def finish (P : Program) (σ : Schedule) : Nat → Config → Option Outcome
  | 0, _ => none
  | k+1, c => match step P σ c with
    | .stop o => some o
    | .go c' => finish P σ k c'

theorem sound {P σ k c o} (h: finish P σ k c=some o) : Ends P σ c o := by
  induction k generalizing c with
  | zero => simp [finish] at h
  | succ k ih =>
    simp only [finish] at h
    split at h
    · rename_i o' he
      cases h
      exact ⟨c,.refl c,he⟩
    · rename_i c' he
      obtain ⟨z,hr,hs⟩ := ih h
      exact ⟨z,.step he hr,hs⟩

def yesResult (o : Outcome) : Bool :=
  match o.result with
  | .returned (.case c 0 (.tuple [])) => decide (c=⟨"planar",3⟩)
  | _ => false

theorem yesResultSound {o : Outcome} (h:yesResult o=true) :
    o.result=.returned (.case ⟨"planar",3⟩ 0 .empty) := by
  unfold yesResult at h
  split at h
  · rename_i c he
    have hc := of_decide_eq_true h
    subst c
    exact he
  · contradiction

def finishedYes (P : Program) (σ : Schedule) (fuel : Nat) (c : Config) : Bool :=
  match finish P σ fuel c with
  | none => false
  | some o => yesResult o

theorem finishedYesSound {P σ fuel c} (h : finishedYes P σ fuel c=true) :
    ∃ o, Ends P σ c o ∧ o.result=.returned (.case ⟨"planar",3⟩ 0 .empty) := by
  unfold finishedYes at h
  split at h
  · contradiction
  · rename_i o he
    exact ⟨o,sound he,yesResultSound h⟩
#print axioms finishedYesSound
end FiniteRun
end LoomE3
