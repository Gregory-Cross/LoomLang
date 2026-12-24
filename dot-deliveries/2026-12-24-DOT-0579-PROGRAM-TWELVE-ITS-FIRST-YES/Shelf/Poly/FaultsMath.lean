import Shelf.Poly.Shift
namespace LoomE3.Poly12.MathGauss

-- Wrongly drop the constant-square condition: (X+2)^2.
theorem repeated_factor : RationalFactor [4,4,1] := by
  refine ⟨[2,1],[2,1],1,1,1,1,by decide,by decide,by decide,by decide,?_,?_,?_⟩
  · refine ⟨by decide,?_⟩
    intro i hi; cases i with
    | zero=>omega
    | succ i=>cases i <;> simp [coeff] at *
  · refine ⟨by decide,?_⟩
    intro i hi; cases i with
    | zero=>omega
    | succ i=>cases i <;> simp [coeff] at *
  · intro i
    cases i with
    | zero=>decide
    | succ i=>cases i with
      | zero=>decide
      | succ i=>cases i <;> simp [conv,coeff]

-- Composite p=4 is not a prime. Its defective Eisenstein test would accept the same polynomial.
theorem composite_modulus_control : (∀ i,i<2 → (4:Int)∣coeff [4,4,1] i) ∧
    ¬(16:Int)∣coeff [4,4,1] 0 ∧ RationalFactor [4,4,1] := by
  refine ⟨?_,by decide,repeated_factor⟩
  intro i hi
  cases i with
  | zero=>decide
  | succ i=>cases i with
    | zero=>decide
    | succ i=>omega

-- Wrongly ignore lower nonconstant coefficient: (X+1)(X+2).
theorem missing_lower_control : RationalFactor [2,3,1] ∧ (2:Int)∣coeff [2,3,1] 0 ∧
    ¬(4:Int)∣coeff [2,3,1] 0 ∧ ¬(2:Int)∣coeff [2,3,1] 1 := by
  refine ⟨?_,by decide,by decide,by decide⟩
  refine ⟨[1,1],[2,1],1,1,1,1,by decide,by decide,by decide,by decide,?_,?_,?_⟩
  · refine ⟨by decide,?_⟩
    intro i hi; cases i with
    | zero=>omega
    | succ i=>cases i <;> simp [coeff] at *
  · refine ⟨by decide,?_⟩
    intro i hi; cases i with
    | zero=>omega
    | succ i=>cases i <;> simp [coeff] at *
  · intro i
    cases i with
    | zero=>decide
    | succ i=>cases i with
      | zero=>decide
      | succ i=>cases i <;> simp [conv,coeff]

-- Without leading coefficient unit, p2 condition accepts 2(X+1)^2.
theorem missing_monic_control : RationalFactor [2,4,2] ∧
    (∀ i,i<2 → (2:Int)∣coeff [2,4,2] i) ∧ ¬(4:Int)∣coeff [2,4,2] 0 := by
  refine ⟨?_,?_,by decide⟩
  · refine ⟨[2,2],[1,1],1,1,1,1,by decide,by decide,by decide,by decide,?_,?_,?_⟩
    · refine ⟨by decide,?_⟩
      intro i hi; cases i with
      | zero=>omega
      | succ i=>cases i <;> simp [coeff] at *
    · refine ⟨by decide,?_⟩
      intro i hi; cases i with
      | zero=>omega
      | succ i=>cases i <;> simp [coeff] at *
    · intro i
      cases i with
      | zero=>decide
      | succ i=>cases i with
        | zero=>decide
        | succ i=>cases i <;> simp [conv,coeff]
  · intro i hi
    cases i with
    | zero=>decide
    | succ i=>cases i with
      | zero=>decide
      | succ i=>omega

-- Genuine rational numerator witness with negative leading coefficients and
-- nonunit positive common denominators, including trailing zero padding.
theorem signed_denominator_control : RationalFactor [2,3,1] := by
  refine ⟨[-2,-2,0],[-6,-3,0],1,1,2,3,by decide,by decide,by decide,by decide,?_,?_,?_⟩
  · refine ⟨by decide,?_⟩
    intro i hi; cases i with
    | zero=>omega
    | succ i=>cases i with
      | zero=>omega
      | succ i=>cases i <;> simp [coeff]
  · refine ⟨by decide,?_⟩
    intro i hi; cases i with
    | zero=>omega
    | succ i=>cases i with
      | zero=>omega
      | succ i=>cases i <;> simp [coeff]
  · intro i
    cases i with
    | zero=>decide
    | succ i=>cases i with
      | zero=>decide
      | succ i=>cases i with
        | zero=>decide
        | succ i=>cases i with
          | zero=>decide
          | succ i=>cases i <;> simp [conv,coeff]

-- Nonvacuity: irreducible shifted polynomial X²+2X+3, whose X→X+1
-- lower coefficients are 6 and 4; original constant 3 fails p2 lower divisibility.
theorem shifted_nonvacuity : IrreducibleQ [3,2,1] := by
  apply eisen_shift_irreducible [3,2,1] 2 1 <;> try decide
  intro i hi
  cases i with
  | zero=>decide
  | succ i=>cases i with
    | zero=>decide
    | succ i=>simp at hi; omega

-- Field points are not formal polynomials: X²−X vanishes at both residues mod 2.
theorem point_control : (∀ x : Nat, x<2 → ((x:Int)*(x:Int)-(x:Int))%2=0) ∧
    (coeff [0,-1,1] 2)%2≠0 := by
  refine ⟨?_,by decide⟩
  intro x hx
  cases x with
  | zero=>decide
  | succ x=>cases x with
    | zero=>decide
    | succ x=>omega

#print axioms repeated_factor
#print axioms composite_modulus_control
#print axioms missing_lower_control
#print axioms missing_monic_control
#print axioms signed_denominator_control
#print axioms shifted_nonvacuity
#print axioms point_control
end LoomE3.Poly12.MathGauss
