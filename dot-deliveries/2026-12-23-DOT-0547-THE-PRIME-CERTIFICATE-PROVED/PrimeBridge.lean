import PrimeMath
import PrimeProgram
namespace LoomE3.ShelfPrime
open _root_.ShelfPrime
def yes : Value := .case ⟨"prime",1⟩ 0 .empty
def question (n : Nat) (c : Value) : Value :=
  .tuple [.nat n,.case ⟨"claim",3⟩ 0 c]

/-- This is the precise OPEN evaluator bridge, not asserted as a theorem.
It must extract the finite accepted arithmetic tree from a successful actual
run, with the matching input number. No correctness promise of the received
certificate, and no arbitrary-grant return. -/
def Extraction : Prop :=
  ∀ v σ grant out, Runs program σ v grant out → out.result = .returned yes →
    ∃ n c, v = question n c ∧ Accepted n

theorem programSoundConditional (extract : Extraction) :
    ∀ v σ grant out, Runs program σ v grant out → out.result = .returned yes →
      ∃ n c, v = question n c ∧ PrimeNat n := by
  intro v σ grant out hrun hy
  obtain ⟨n,c,hv,htree⟩ := extract v σ grant out hrun hy
  exact ⟨n,c,hv,acceptedPrime htree⟩

/-- Converse statement alone, excluding arbitrary grants and real host caps. -/
def Converse : Prop :=
  ∀ n, PrimeNat n → ∃ c grant out, Runs program none (question n c) grant out ∧
    out.result = .returned yes

#print axioms programSoundConditional
end LoomE3.ShelfPrime
