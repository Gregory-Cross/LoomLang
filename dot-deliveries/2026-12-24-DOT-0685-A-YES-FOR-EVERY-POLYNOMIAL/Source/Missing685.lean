import PolyFinal685
import Lift685
namespace LoomE4.Poly682.Missing
open LoomE4.Poly682 LoomE4.Poly682.Subsets LoomE4.Poly682.Main LoomE4.Poly682.Final LoomE4.Poly682.CenterJoin

/-- Uninhabited obligations are named propositions, NOT axioms. A future proof can inhabit them. -/
def lowDigits (P T:Nat):Nat→List Int
 | 0 => []
 | k+1 => ((P%T:Nat):Int)::lowDigits (P/T) T k
def liftPoly (T:Nat)(g:Nat×Nat) : Poly685.Poly :=
  Poly685.coeffs (lowDigits g.2 T (g.1+1))
def onePoly : Poly685.Poly := fun j=>if j=0 then 1 else 0
def productPoly (T:Nat) : List (Nat×Nat)→Poly685.Poly
 | [] => onePoly
 | g::gs => Poly685.prodCoeff (liftPoly T g) (productPoly T gs)
def MonicDegree (d:Nat)(f:Poly685.Poly):Prop :=
  f d=1 ∧ ∀ j,d<j→f j=0
def PrimeByTrial (p:Nat):Prop := 2≤p ∧ ∀ d,2≤d→d*d≤p→p%d≠0
def IrreducibleMod (p:Nat)(f:Poly685.Poly)(d:Nat):Prop :=
  ∀ u v:Poly685.Poly,∀ a b:Nat,0<a→0<b→a+b=d→MonicDegree a u→MonicDegree b v→
    ¬Poly685.Cong p (Poly685.prodCoeff u v) f
def FieldData (p T:Nat)(gs:List (Nat×Nat)):Prop :=
  PrimeByTrial p ∧
  (∀ g∈gs,0<g.1 ∧ MonicDegree g.1 (liftPoly T g) ∧ IrreducibleMod p (liftPoly T g) g.1) ∧
  gs.Pairwise (fun g h=>¬Poly685.Cong p (liftPoly T g) (liftPoly T h))

/-- Exact existing H, not the coarse alternative bound. -/
def TightBoundClaim : Prop :=
  ∀ n p a Fp Fm:Nat, ∀ gs:List (Nat×Nat),
  mainFacts n p a Fp Fm (gs.map fval) →
  ∀ q r:List Int, Factors (fcoeff Fp Fm (sourceT n p a) (n+1)) q r →
  q.length≤r.length →
  ∀ c∈q, -(sourceH n p a Fp Fm:Int)≤c ∧ c≤sourceH n p a Fp Fm

/-- Validation source-to-polynomial join. The prime and modular trial source coverage and
basic digit meanings are checked, but this whole proposition is not established. -/
def ValidationModClaim : Prop :=
  ∀ n p a Fp Fm:Nat, ∀ gs:List (Nat×Nat), mainFacts n p a Fp Fm (gs.map fval) →
    let T:=sourceT n p a
    let M:=sourceM p a
    let f:=Poly685.coeffs (fcoeff Fp Fm T (n+1))
    MonicDegree n f ∧ FieldData p T gs ∧
      (gs.map Prod.fst).sum=n ∧
      Poly685.Cong M (productPoly T gs) f

inductive SplitChoice : List (Nat×Nat)→List (Nat×Nat)→List (Nat×Nat)→Prop
 | nil : SplitChoice [] [] []
 | leftC : SplitChoice xs ys zs→SplitChoice (x::xs) (x::ys) zs
 | rightC : SplitChoice xs ys zs→SplitChoice (x::xs) ys (x::zs)

/-- Field factorization/coprime lower-degree cancellation bridge. Constructive Hensel existence
is absent. The actual integer induction in Lift685.uniqueness starts only after this proposition. -/
def BaseGroupingClaim : Prop :=
  ∀ p T:Nat, ∀ gs:List (Nat×Nat), ∀ q r:List Int,
  FieldData p T gs →
  ProperMonic q → ProperMonic r →
  Poly685.Cong p (Poly685.prodCoeff (Poly685.coeffs q) (Poly685.coeffs r)) (productPoly T gs) →
  ∃ left right:List (Nat×Nat), SplitChoice gs left right ∧
    Subsets.Choice gs left ∧
    (left.map Prod.fst).sum=q.length-1 ∧
    (right.map Prod.fst).sum=r.length-1 ∧
    Poly685.Cong p (Poly685.coeffs q) (productPoly T left) ∧
    Poly685.Cong p (Poly685.coeffs r) (productPoly T right) ∧
    (∀ i,q.length-1≤i→Poly685.coeffs q i=productPoly T left i) ∧
    (∀ i,r.length-1≤i→Poly685.coeffs r i=productPoly T right i) ∧
    Poly685.Cancellation p (productPoly T left) (productPoly T right) (q.length-1) (r.length-1)

/-- Selected source packed product equals the mathematical grouped product modulo M. -/
def PackedSubsetClaim : Prop :=
  ∀ n p a Fp Fm:Nat, ∀ gs chosen:List (Nat×Nat), mainFacts n p a Fp Fm (gs.map fval) →
    Subsets.Choice gs chosen →
    let T:=sourceT n p a
    let M:=sourceM p a
    let z:=selected T M 0 1 chosen
    z.1=(chosen.map Prod.fst).sum ∧ Poly685.Cong M (liftPoly T z) (productPoly T chosen)

/-- Centered coefficient + exact source evaluation bridge for an actual true-factor candidate.
The mathematical factor's product identity implies divisibility; no nonfactor remainder bound. -/
def LiftedCandidateBridge : Prop :=
  ∀ n p a Fp Fm:Nat, ∀ gs chosen:List (Nat×Nat), ∀ q r:List Int,
  mainFacts n p a Fp Fm (gs.map fval) →
  Factors (fcoeff Fp Fm (sourceT n p a) (n+1)) q r →
  Subsets.Choice gs chosen →
  let T:=sourceT n p a
  let M:=sourceM p a
  let H:=sourceH n p a Fp Fm
  let B:=sourceB n p a Fp Fm
  let N:=sourceN n p a Fp Fm
  let z:=selected T M 0 1 chosen
  z.1=q.length-1 →
  (∀ c∈q,-(H:Int)≤c ∧ c≤H) →
  Poly685.Cong M (Poly685.coeffs q) (liftPoly T z) →
  goodDigits z.2 T M H (z.1+1) ∧ signedEval z.2 T M B (z.1+1) ∣ (N:Int)

/-- The one remaining bridge expected by the actual conditional end-to-end theorem. -/
def SourceAppearanceClaim : Prop :=
  ∀ n p a Fp Fm:Nat, ∀ gs:List (Nat×Nat),
    mainFacts n p a Fp Fm (gs.map fval) → Appears n p a Fp Fm gs
end LoomE4.Poly682.Missing
