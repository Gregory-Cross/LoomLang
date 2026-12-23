/- Arithmetic alone, with E3-b quote formulae restated. This file does not import
   the peer model and therefore does not prove the run correspondence. -/
namespace DotParityPure
structure Budget where
  W : Nat
  C : Nat
deriving DecidableEq, Repr
def plus (a b : Budget) : Budget := ⟨a.W+b.W,a.C+b.C⟩
def bits (n : Nat) : Nat := if n=0 then 1 else Nat.log2 n + 1
def qcmp (n : Nat) : Budget :=
  let a := bits n
  let b := bits 1
  let p := bits (2*(a+b+2))
  ⟨a+b+3+4*p+1+(if a=b then 2*max a b else 0),2⟩
def qsub (n : Nat) : Budget :=
  let a := bits n
  let b := bits 2
  let p := bits (2*(a+b+2))
  ⟨a+b+a+4*p+2*(max a b+1),bits (n-2)⟩
def testPrice (n : Nat) : Budget := plus ⟨2,0⟩ (qcmp n)
def stepPrice (n : Nat) : Budget := plus (plus ⟨2,0⟩ (qsub n)) ⟨1,0⟩
def price : Nat → Budget
 | 0 => plus (testPrice 0) ⟨1,0⟩
 | 1 => plus (testPrice 1) ⟨1,0⟩
 | n+2 => plus (testPrice (n+2)) (plus (stepPrice (n+2)) (price n))
def fullPrice (n : Nat) : Budget := plus ⟨1,0⟩ (price n)
def answer : Nat → Nat
 | 0 => 0
 | 1 => 1
 | n+2 => answer n

theorem answer_eq (n : Nat) : answer n = n % 2 := by
  match n with
  | 0 => rfl
  | 1 => rfl
  | n+2 =>
    rw [answer,answer_eq n]
    omega
termination_by n
theorem bodyPrice_posC (n : Nat) : 0 < (price n).C := by
  match n with
  | 0 => exact by decide
  | 1 => exact by decide
  | n+2 =>
    change 0 < 2 + ((stepPrice (n+2)).C + (price n).C)
    omega
theorem total_posW (n : Nat) : 0 < (fullPrice n).W := by
  change 0 < 1 + (price n).W
  omega
theorem total_posC (n : Nat) : 0 < (fullPrice n).C := by
  change 0 < 0 + (price n).C
  have h := bodyPrice_posC n
  omega
theorem p0 : fullPrice 0 = ⟨28,2⟩ := by decide
theorem p1 : fullPrice 1 = ⟨28,2⟩ := by decide
theorem p2 : fullPrice 2 = ⟨84,5⟩ := by decide
#print axioms answer_eq
#print axioms bodyPrice_posC
#print axioms total_posW
#print axioms total_posC
#print axioms p0
#print axioms p1
#print axioms p2
end DotParityPure
