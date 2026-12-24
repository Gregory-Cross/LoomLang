import Periodic604
namespace Fold604
def fold (z h N:Nat):Nat :=
 if 0<h ∧ h<N then
   let low:=Periodic604.repeatMask (2^h-1) (h+h) N
   fold ((z&&&low)+((z>>>h)&&&low)) (h+h) N
 else z
termination_by N-h
decreasing_by omega
end Fold604
