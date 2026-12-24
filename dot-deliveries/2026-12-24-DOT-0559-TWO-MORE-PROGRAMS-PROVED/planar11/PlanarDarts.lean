import PlanarMath
namespace RotationCertificate

def opposite (d : Nat) : Nat := if d%2=0 then d+1 else d-1

theorem oppositeInvolutive (d : Nat) : opposite (opposite d)=d := by
  unfold opposite
  split <;> split <;> omega

theorem oppositeBound {m d : Nat} (h : d<2*m) : opposite d<2*m := by
  unfold opposite
  split <;> omega

theorem oppositeEdge (d : Nat) : opposite d/2=d/2 := by
  unfold opposite
  split <;> omega

def nextIndex (i n : Nat) := if i+1<n then i+1 else 0
def prevIndex (i n : Nat) := if i=0 then n-1 else i-1

theorem nextBound {i n : Nat} (h:i<n) : nextIndex i n<n := by
  unfold nextIndex
  split <;> omega

theorem prevBound {i n : Nat} (h:i<n) : prevIndex i n<n := by
  unfold prevIndex
  split <;> omega

theorem nextPrev {i n : Nat} (h:i<n) : prevIndex (nextIndex i n) n=i := by
  unfold nextIndex prevIndex
  split <;> split <;> omega

theorem prevNext {i n : Nat} (h:i<n) : nextIndex (prevIndex i n) n=i := by
  unfold nextIndex prevIndex
  split <;> split <;> omega

/-- Once table occurrence/location agreement and nonempty faces have been
    extracted, inverse positions prove each dart is in one rotation and face.
    This is a permutation theorem, not a topological embedding theorem. -/
structure DartSystem (m : Nat) where
  rotations : Positions (2*m)
  faces : Positions (2*m)
  rotSucc : Nat → Nat
  rotPred : Nat → Nat
  bounded : ∀ d<2*m, rotSucc d<2*m ∧ rotPred d<2*m
  inv : ∀ d<2*m, rotPred (rotSucc d)=d ∧ rotSucc (rotPred d)=d

def DartSystem.faceSucc {m} (S : DartSystem m) (d : Nat) := S.rotSucc (opposite d)
def DartSystem.facePred {m} (S : DartSystem m) (d : Nat) := opposite (S.rotPred d)

theorem DartSystem.faceInverse {m} (S : DartSystem m) {d : Nat} (hd:d<2*m) :
    S.facePred (S.faceSucc d)=d ∧ S.faceSucc (S.facePred d)=d := by
  unfold DartSystem.facePred DartSystem.faceSucc
  rw [(S.inv _ (oppositeBound hd)).1,oppositeInvolutive,oppositeInvolutive,(S.inv d hd).2]
  exact ⟨rfl,rfl⟩

#print axioms oppositeInvolutive
#print axioms oppositeBound
#print axioms oppositeEdge
#print axioms nextPrev
#print axioms prevNext
#print axioms DartSystem.faceInverse
end RotationCertificate
