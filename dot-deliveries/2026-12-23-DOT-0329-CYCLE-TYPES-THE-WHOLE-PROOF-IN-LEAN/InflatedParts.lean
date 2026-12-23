import WitnessCycleLenActual
import ReflectedLabels
namespace Construct

def inflated (parts:List Nat) : List Nat := parts.flatMap (fun m=>List.replicate m m)

theorem map_allParts_constant (f:Point→Nat) (parts:List Nat) (base:Nat)
    (hh:∀ (i m:Nat), parts[i]?=some m → ∀ p∈partPoints m (base+i), f p=m) :
    (allPoints parts base).map f=inflated parts := by
  induction parts generalizing base with
  | nil => rfl
  | cons m ms ih =>
    change (partPoints m base ++ allPoints ms (base+1)).map f=List.replicate m m ++ inflated ms
    rw [List.map_append]
    have headEq : (partPoints m base).map f=List.replicate m m := by
      have h : (partPoints m base).map f=List.replicate (partPoints m base).length m :=
        List.map_eq_replicate_iff.mpr (fun p hp => hh 0 m rfl p (by simpa using hp))
      rwa [partPoints_length] at h
    have tailEq : (allPoints ms (base+1)).map f=inflated ms := by
      apply ih
      intro i a hi p hp
      apply hh (i+1) a hi p
      have e:base+(i+1)=(base+1)+i := by omega
      rwa [e]
    rw [headEq,tailEq]
#print axioms map_allParts_constant
end Construct
