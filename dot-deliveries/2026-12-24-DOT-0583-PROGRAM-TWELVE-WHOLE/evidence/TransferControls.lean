import Shelf.Poly.MathInt
namespace LoomE3.Poly12.MathGauss
open LoomE3.Poly12.IntList

/-- Fault: list length rather than actual positive degree. A padded constant
is now mistaken for a proper factor. -/
def BadLengthFactor (f : List Int) : Prop :=
  ∃ a b : List Int,2≤a.length ∧ 2≤b.length ∧ ∀ i,conv a b i=coeff f i

theorem badLength_witness : BadLengthFactor [2,0,1] := by
  refine ⟨[1,0],[2,0,1],by decide,by decide,?_⟩
  intro i
  cases i with
  | zero=>decide
  | succ i=>cases i <;> simp [conv,coeff]

theorem correct_irreducible : IrreducibleQ [2,0,1] := by
  apply eisen_shift_irreducible [2,0,1] 2 0 <;> try decide
  intro i hi
  cases i with
  | zero=>decide
  | succ i=>cases i with
    | zero=>decide
    | succ i=>simp at hi;omega

theorem badLength_separates : BadLengthFactor [2,0,1] ∧ IrreducibleQ [2,0,1] :=
  ⟨badLength_witness,correct_irreducible⟩

theorem degree_pair (a b : Int) (hb : b≠0) : Degree [a,b] 1 := by
  refine ⟨hb,?_⟩
  intro i hi
  cases i with
  | zero=>omega
  | succ i=>cases i <;> simp [coeff] at *

theorem degree_three (a b c : Int) (hc : c≠0) : Degree [a,b,c] 2 := by
  refine ⟨hc,?_⟩
  intro i hi
  cases i with
  | zero=>omega
  | succ i=>cases i with
    | zero=>omega
    | succ i=>cases i <;> simp [coeff] at *

/-- Fault: omit monicity. -/
theorem lack_monic : RationalFactor [2,4,2] ∧
    (∀ i,i<2 → (2:Int)∣coeff [2,4,2] i) ∧ ¬(4:Int)∣coeff [2,4,2] 0 := by
  refine ⟨⟨[2,2],[1,1],1,1,1,1,by decide,by decide,by decide,by decide,degree_pair 2 2 (by decide),degree_pair 1 1 (by decide),?_⟩,?_,by decide⟩
  · intro i; cases i with
    | zero=>decide
    | succ i=>cases i with
      | zero=>decide
      | succ i=>cases i <;> simp [conv,coeff]
  · intro i hi; cases i with
    | zero=>decide
    | succ i=>cases i with
      | zero=>decide
      | succ i=>omega

/-- Fault: p composite. -/
theorem modulus4 : RationalFactor [4,4,1] ∧
    (∀ i,i<2 → (4:Int)∣coeff [4,4,1] i) ∧ ¬(16:Int)∣coeff [4,4,1] 0 := by
  refine ⟨⟨[2,1],[2,1],1,1,1,1,by decide,by decide,by decide,by decide,degree_pair 2 1 (by decide),degree_pair 2 1 (by decide),?_⟩,?_,by decide⟩
  · intro i; cases i with
    | zero=>decide
    | succ i=>cases i with
      | zero=>decide
      | succ i=>cases i <;> simp [conv,coeff]
  · intro i hi; cases i with
    | zero=>decide
    | succ i=>cases i with
      | zero=>decide
      | succ i=>omega

/-- Fault: omit p² constant test. -/
theorem square3 : RationalFactor [9,6,1] ∧
    (∀ i,i<2 → (3:Int)∣coeff [9,6,1] i) ∧ (9:Int)∣coeff [9,6,1] 0 := by
  refine ⟨⟨[3,1],[3,1],1,1,1,1,by decide,by decide,by decide,by decide,degree_pair 3 1 (by decide),degree_pair 3 1 (by decide),?_⟩,?_,by decide⟩
  · intro i; cases i with
    | zero=>decide
    | succ i=>cases i with
      | zero=>decide
      | succ i=>cases i <;> simp [conv,coeff]
  · intro i hi; cases i with
    | zero=>decide
    | succ i=>cases i with
      | zero=>decide
      | succ i=>omega

/-- Nonvacuity for smaller-factor choice: numerator degree2 arrives first. -/
theorem bigger_first : RationalFactor [1,1,1,1] := by
  refine ⟨[1,0,1],[1,1],2,1,1,1,by decide,by decide,by decide,by decide,degree_three 1 0 1 (by decide),degree_pair 1 1 (by decide),?_⟩
  intro i
  cases i with
  | zero=>decide
  | succ i=>cases i with
    | zero=>decide
    | succ i=>cases i with
      | zero=>decide
      | succ i=>cases i with
        | zero=>decide
        | succ i=>simp [conv,coeff]

theorem transfer_smaller_test :
    ∃ g h : List Int,g.getLastD 0=1 ∧ g.length=2 ∧ h.getLastD 0=1 ∧ 2≤h.length ∧
      [1,1,1,1]=mulP g h := by
  obtain ⟨g,h,hg,hgl,hh,hhl,hprod,hsmall⟩:=rational_transfer_core [1,1,1,1] (by decide) (by decide) bigger_first
  have hlen:g.length=2:=by simp at hsmall;omega
  exact ⟨g,h,hg,hlen,hh,hhl,hprod⟩

/-- Fault: exact source-list equality is NOT coefficient equality without
canonical trailing-zero condition. -/
theorem padding_separates : EqP [2,1,0] [2,1] ∧ [2,1,0]≠([2,1]:List Int) := by
  refine ⟨?_,by decide⟩
  intro i;cases i with
  | zero=>rfl
  | succ i=>cases i with
    | zero=>rfl
    | succ i=>cases i <;> rfl

/-- Shift sign is checked formally. -/
theorem shift_sign_control : shiftP [1,1,1]=[3,3,1] ∧
    ¬(3:Int)∣coeff (translate (-1) [1,1,1]) 1 ∧ IrreducibleQ [1,1,1] := by
  refine ⟨by decide,by decide,?_⟩
  apply eisen_shift_irreducible [1,1,1] 3 1 <;> try decide
  intro i hi
  cases i with
  | zero=>decide
  | succ i=>cases i with
    | zero=>decide
    | succ i=>simp at hi;omega

/-- Signed, nonunit rational denominators and padding must remain in domain. -/
theorem signed_nonunit_witness : RationalFactor [2,3,1] := by
  refine ⟨[-2,-2,0],[-6,-3,0],1,1,2,3,by decide,by decide,by decide,by decide,?_,?_,?_⟩
  · refine ⟨by decide,?_⟩
    intro i hi;cases i with
    | zero=>omega
    | succ i=>cases i with
      | zero=>omega
      | succ i=>cases i <;> simp [coeff]
  · refine ⟨by decide,?_⟩
    intro i hi;cases i with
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

#print axioms badLength_separates
#print axioms lack_monic
#print axioms modulus4
#print axioms square3
#print axioms transfer_smaller_test
#print axioms padding_separates
#print axioms shift_sign_control
#print axioms signed_nonunit_witness
end LoomE3.Poly12.MathGauss
