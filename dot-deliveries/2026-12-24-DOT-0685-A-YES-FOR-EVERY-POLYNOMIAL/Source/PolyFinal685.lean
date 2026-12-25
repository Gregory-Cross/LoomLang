import PolyMain685
import PolySubsetJoin685
namespace LoomE4.Poly682.Final
open LoomE4.Poly682 LoomE4.Poly682.Arithmetic LoomE4.Poly682.Guards LoomE4.Poly682.Subsets
open LoomE4.Poly682.Main LoomE4.Poly682.CenterJoin LoomE4.Poly682.SubsetJoin
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

/-- Represent the polynomial read from the two packed coefficient naturals, low coefficient first. -/
def fcoeff (Fp Fm T:Nat) : Nat→List Int
 | 0 => []
 | k+1 => (((Fp%T:Nat):Int)-((Fm%T:Nat):Int)) :: fcoeff (Fp/T) (Fm/T) T k

def coeff (f:List Int)(i:Nat) : Int := f[i]?.getD 0
def convCoeff (q r:List Int)(i:Nat):Int :=
  ((List.range (i+1)).map fun j => coeff q j * coeff r (i-j)).sum
def ProperMonic (q:List Int) : Prop := 2≤q.length ∧ q.getLast?=some 1
def Factors (f q r:List Int):Prop :=
  ProperMonic q ∧ ProperMonic r ∧ ∀ i:Nat, convCoeff q r i=coeff f i

def sourceM (p a:Nat):Nat := p^a
def sourceT (n p a:Nat):Nat := (n+1)*(sourceM p a*sourceM p a)+1
def sourceA (n p a Fp Fm:Nat):Nat := maxDigCode Fp Fm (sourceT n p a) 1 (n+1)
def sourceH (n p a Fp Fm:Nat):Nat := (sourceA n p a Fp Fm+2)^(n/2)
def sourceD (n p a Fp Fm:Nat):Nat := sourceA n p a Fp Fm*(sourceH n p a Fp Fm+1)^n
def sourceB (n p a Fp Fm:Nat):Nat := 2*sourceD n p a Fp Fm+2*sourceH n p a Fp Fm+3
def sourceN (n p a Fp Fm:Nat):Nat :=
  evaluateCode Fp (sourceT n p a) (sourceB n p a Fp Fm) (n+1) -
  evaluateCode Fm (sourceT n p a) (sourceB n p a Fp Fm) (n+1)

/-- Explicit still-open mathematical/source correspondence obligation.
It is not an axiom: the final source theorem takes a proof of this proposition as a hypothesis.
It demands that any genuine factorization actually produces a covered subgroup with bounded
centered digits whose signed value divides the encoded original evaluation. -/
def Appears (n p a Fp Fm:Nat) (gs:List (Nat×Nat)) : Prop :=
  let T:=sourceT n p a
  let M:=sourceM p a
  let H:=sourceH n p a Fp Fm
  let B:=sourceB n p a Fp Fm
  let N:=sourceN n p a Fp Fm
  ∀ q r:List Int, Factors (fcoeff Fp Fm T (n+1)) q r →
    ∃ chosen:List (Nat×Nat), Subsets.Choice gs chosen ∧
      0<(selected T M 0 1 chosen).1 ∧
      2*(selected T M 0 1 chosen).1≤n ∧
      goodDigits (selected T M 0 1 chosen).2 T M H ((selected T M 0 1 chosen).1+1) ∧
      signedEval (selected T M 0 1 chosen).2 T M B ((selected T M 0 1 chosen).1+1) ∣ (N:Int)

/-- Actual typed-positive main result excludes every proper monic integer factorization,
conditional only on the explicit appearance statement. A proof of Appears from the actual
validation facts and the polynomial facts is the missing source-classical join. -/
theorem typedYesNoFactors (n p a Fp Fm:Nat)(gs:List (Nat×Nat))
  {σ:Schedule}{k:Pair}{o:Outcome}
  (hr:Runs program σ (.tuple [.nat n,.nat p,.nat a,.nat Fp,.nat Fm,fsval gs]) k o)
  (hy:o.result=.returned (.nat 1))
  (happear:mainFacts n p a Fp Fm (gs.map fval) → Appears n p a Fp Fm gs) :
  ¬ ∃ q r, Factors (fcoeff Fp Fm (sourceT n p a) (n+1)) q r := by
  have hv:=value_of_run hr hy
  change program.value 17 [.tuple [.nat n,.nat p,.nat a,.nat Fp,.nat Fm,.tuple (gs.map fval)]]=some (.nat 1) at hv
  have hm:=mainTyped n p a Fp Fm (gs.map fval) hv
  rintro ⟨q,r,hfactor⟩
  have ha:=happear hm
  obtain ⟨chosen,hc,hd,hs,hb,hdiv⟩:=ha q r hfactor
  rcases hm with ⟨_,_,_,_,_,_,_,_,_,_,hsub⟩
  exact noSubgroupDivides gs chosen n (sourceT n p a) (sourceM p a) (sourceH n p a Fp Fm)
    (sourceB n p a Fp Fm) (sourceN n p a Fp Fm) hc hd hs hb hdiv (by
      simpa [sourceT,sourceM,sourceH,sourceA,sourceD,sourceB,sourceN,fsval] using hsub)
#print axioms typedYesNoFactors
end LoomE4.Poly682.Final
