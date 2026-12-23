import ReflectClosed
namespace Construct
theorem reflect_twice (n i:Nat) (h:InRange n i) : reflect n (reflect n i)=i := by
  change 1≤i ∧ i≤n at h
  change n+1-(n+1-i)=i
  omega

theorem reflect_injective (n x y:Nat) (hx:InRange n x) (hy:InRange n y) (he:reflect n x=reflect n y) : x=y := by
  have h:=congrArg (reflect n) he
  rwa [reflect_twice n x hx,reflect_twice n y hy] at h

#print axioms reflect_twice
#print axioms reflect_injective
end Construct
