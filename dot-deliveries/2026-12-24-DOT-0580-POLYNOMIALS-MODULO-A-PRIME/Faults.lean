import Join
namespace LoomE3.Poly12.Faults
open PolyMath Generated

-- F1. "modulus >1 suffices" is false: a nonzero product can vanish.
example : (0:Nat)<2 ∧ 2<4 ∧ (2*2)%4=0 := by decide
example (b:Nat) : (2*b)%4≠1 := by omega

-- F2. Dropping monicity allows degree loss under reduction.
-- [1,2] is degree 1 over Z but the normalized mod-2 list is constant.
example : normal 2 [1,2]=[1] := by decide

-- F3. Equal point evaluations are not equal formal polynomials.
-- X^2+X vanishes at both residues of F2.
example (x:Fin 2) : (x.val*x.val+x.val)%2=0 := by
  have hc:x.val=0∨x.val=1 := by omega
  rcases hc with h|h <;> rw [h] <;> decide
example : ¬Congruent 2 [0,1,1] [] := by
  intro h
  have hh:=h 1
  simp [coeff] at hh

-- F4. Listing reducible f itself as one irreducible would miss its degree-1 divisor.
example : allowDegree [[1,0,1]] 1=false := by decide
example : Factor 2 [1,0,1] [1,1] := by
  refine ⟨[1,1],?_⟩
  intro i
  cases i with
  | zero => rfl
  | succ i =>
    cases i with
    | zero => rfl
    | succ i =>
      cases i with
      | zero => rfl
      | succ i =>
        cases i <;> rfl

-- F5. A repeated linear factor in F2 (two written occurrences) is needed
-- for degree 2 against a further degree-3 factor; set-dedup loses it.
def row2 : List (List Nat) := [[1,1],[1,1],[1,1,0,1]]
def dedup2 : List (List Nat) := [[1,1],[1,1,0,1]]
example : allowDegree row2 2=true ∧ allowDegree dedup2 2=false := by decide
example : program.value 45 [fl row2,.nat 2]=some (.nat 1) := by rw [subsetVal];rfl
example : program.value 45 [fl dedup2,.nat 2]=some (.nat 0) := by rw [subsetVal];rfl

-- F6. Distinct analogous repeated-place control in F3:
-- (X-1)^2 and X^3-X+1, degree 2 reachable only using both linear copies.
def row3 : List (List Nat) := [[2,1],[2,1],[1,2,0,1]]
def dedup3 : List (List Nat) := [[2,1],[1,2,0,1]]
example : allowDegree row3 2=true ∧ allowDegree dedup3 2=false := by decide
example : program.value 45 [fl row3,.nat 2]=some (.nat 1) := by rw [subsetVal];rfl
example : program.value 45 [fl dedup3,.nat 2]=some (.nat 0) := by rw [subsetVal];rfl

-- F7. Omitting row-product equality: row [X^2+X+1] has no degree-1
-- subset, but is not a factorization of X^2+1 in F2.
example : allowDegree [[1,1,1]] 1=false := by decide
example : ¬Congruent 2 [1,0,1] [1,1,1] := by
  intro h
  have hh:=h 1
  simp [coeff] at hh

-- F8. Checking 2*k < n instead of ≤ n skips the only relevant degree
-- for n=2, although two linear factors permit the half-degree divisor.
example : ¬(2*1<2) ∧ 2*1≤2 := by decide
example : allDegree [(2,[[1,1],[1,1]])] 1=true := by decide
example : excludeDegree [(2,[[1,1],[1,1]])] 2 1=false := by
  rw [excludeDegree]
  decide

end LoomE3.Poly12.Faults
