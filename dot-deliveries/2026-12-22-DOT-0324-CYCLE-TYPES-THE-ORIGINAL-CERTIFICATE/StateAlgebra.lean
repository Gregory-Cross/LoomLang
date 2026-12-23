import Std

namespace StateAlgebra

-- Consequences of the already-specified arithmetic inputs; no wrapping law asserted.
theorem xTransport (N d L delta x : Int) (hx : x = N-2*d) :
    (N+L)-2*(d+delta) = x+L-2*delta := by omega

theorem zTransport (N d D h z L a A C : Int)
    (hd : 2*D = h*N+z) :
    2*(D+A*N-a*d+C) = (h+2*A-a)*(N+L) +
      (z+a*(N-2*d)+2*C-(h+2*A-a)*L) := by
  simp only [Int.mul_add, Int.add_mul, Int.mul_sub, Int.sub_mul, Int.mul_assoc]
  have heq : a*(2*d) = 2*(a*d) := by
    rw [← Int.mul_assoc, Int.mul_comm a 2, Int.mul_assoc]
  rw [heq]
  omega

#print axioms xTransport
#print axioms zTransport
end StateAlgebra
