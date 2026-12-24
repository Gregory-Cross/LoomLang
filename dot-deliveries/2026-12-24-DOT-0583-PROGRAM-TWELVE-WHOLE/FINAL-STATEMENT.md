# Final joined mathematical statement

LoomE3.Poly12 uses the exact generated program12 (53 definitions, source identity verified). Define pl to encode the low-first integer coefficient list as a linked empty tuple or two-tuple [signed coefficient, tail], where zrow/2 tag0(n) is integer n, tag1(n) is −(n+1). ans j = case answer/3 tag j emptyTuple.

MathGauss definitions (same exact 0579):
```lean
def coeff : List Int → Nat → Int
  | [],_ => 0
  | a::_,0 => a
  | _::as,n+1 => coeff as n
def conv : List Int → List Int → Nat → Int
  | [],_,_ => 0
  | a::as,b,0 => a*coeff b 0
  | a::as,b,i+1 => a*coeff b (i+1)+conv as b i
def Degree (a : List Int) (m : Nat) : Prop :=
  coeff a m ≠ 0 ∧ ∀ i, m < i → coeff a i = 0
def RationalFactor (f : List Int) : Prop :=
  ∃ a b : List Int, ∃ m n d e : Nat, 0<m ∧ 0<n ∧ 0<d ∧ 0<e ∧
    Degree a m ∧ Degree b n ∧ ∀ i, conv a b i=(d:Int)*(e:Int)*coeff f i
def IrreducibleQ (f : List Int) : Prop := ¬ RationalFactor f
```
Fractions of arbitrary signed numerator lists, positive common denominators, actual highest nonzero degree (padding permitted in factor witnesses). Coefficientwise equality, no point evaluation. Every rational polynomial admits positive common denominator; actual positive degrees exclude constant factors. The conclusion also explicitly requires monic nonconstant input.

EisenCertGood as p s requires 2≤as.length, as.getLastD 0=1, p∈{2,3,5,7}, s∈{0,1}, every coefficient below top in f(X+s) divisible by p, and constant not divisible by p². Formally:
```lean
def EisenCertGood (as : List Int) (p s : Nat) : Prop :=
  2≤as.length ∧ as.getLastD 0=1 ∧
  (p=2∨p=3∨p=5∨p=7) ∧ (s=0∨s=1) ∧
  (∀ i, i+1<as.length → Int.ofNat p ∣ coeffZ (shifted as s) i) ∧
  ¬ Int.ofNat (p*p) ∣ coeffZ (shifted as s) 0
```
shifted as s := if s=0 then as else shiftP as; shiftP is formal coefficient Horner substitution of X+1, same length/last for monic as. eisCert p s = case claim/3 tag1 (tuple [nat p,nat s]); eisenInput as p s = tuple [pl as,eisCert p s].

For mode2, nl is linked list of ordinary natural residues; fl is linked list of such polynomials; rl is linked list of rows, each exact tuple [nat p, fl factors]. intRes a p = (a % Int.ofNat p).toNat. factorProd uses exact integer lifted polynomial multiplication of supplied factor positions (including repeated copies). PolyMath.Factor p f g := exists q, formal coefficient equality modulo p of f and (mul q g). PolyMath.Reduced p f := every coefficient <p. `allDegree rs j` is Boolean: all rows have a positional subset of listed factor degrees summing to j (degree = length−1 for monic nonconstant). `allowDegree` recurses by taking/skipping each written position separately. No collapsing equal values.
```lean
def IrGuard (p : Nat) (fs : List Nat) : Prop :=
  2 ≤ fs.length ∧ fs.getLastD 0 = 1 ∧ PolyMath.Reduced p fs ∧
  ∀ d : List Nat, 0<d.length → 2*d.length≤fs.length-1 → PolyMath.Reduced p d →
    ¬ PolyMath.Factor p fs (d++[1])
def RowGood (as : List Int) (r : Nat × List (List Nat)) : Prop :=
  PrimeList r.1 ∧ r.2 ≠ [] ∧ (∀ f∈r.2,IrGuard r.1 f) ∧
  as.map (fun a => intRes a r.1) = (factorProd r.2).map (fun a => intRes a r.1)
def ModCertGood (as : List Int) (rs : List (Nat×List (List Nat))) : Prop :=
  2≤as.length ∧ as.getLastD 0=1 ∧ rs≠[] ∧ as.length<8 ∧
    (∀ r∈rs,RowGood as r) ∧ ∀ j,1≤j → 2*j≤as.length-1 → allDegree rs j=false
```
PrimeList p is p=2∨p=3∨p=5∨p=7. modInput as rs = tuple [pl as, case claim/3 tag2 (rl rs)]. The IrGuard is genuine absence of all smaller monic divisors; using prime-field properties and normalization, the kernel proof relates it to irreducibility of the nonconstant residue polynomial. The degree cap applies only to answer2. Equality of product residue list is exact, not up to discarded leading zeros (monic product). Both certificate modes may fail to establish some genuinely irreducible input; not a complete decision procedure.

```lean
theorem ordinaryEitherYes {x : Value} {σ : Schedule} {k : Pair} {o : Outcome} {j : Nat}
    (h : Runs program σ x k o) (hr : o.result=.returned (ans j)) (hj : j=1 ∨ j=2) :
    ∃ as : List Int, ∃ cert : Value,
      x=.tuple [pl as,cert] ∧ 2≤as.length ∧ as.getLastD 0=1 ∧
      MathGauss.IrreducibleQ as ∧
      ((j=1 ∧ ∃ p s, cert=eisCert p s ∧ EisenCertGood as p s) ∨
       (j=2 ∧ ∃ rs, cert=.case ⟨"claim",3⟩ 2 (rl rs) ∧ ModCertGood as rs))

theorem ordinaryEitherPrice (x : Value) (j : Nat) (hj:j=1∨j=2) :
    ((j=1 ∧ ∃ as p s, x=eisenInput as p s ∧ EisenCertGood as p s) ∨
     (j=2 ∧ ∃ as rs, x=modInput as rs ∧ ModCertGood as rs)) ↔
    ∃ price, Returns program x (ans j) price ∧
      ∀ q, Returns program x (ans j) q → q=price
```
First theorem arbitrary schedule/grant; no named rational transfer premise or typed input premise. Second theorem exact uncut schedule none, Returns P x v p means Behaves P none x (.returned v) p: for every grant k, unique Runs outcome; p≤k means specified result and total exactly p, k=p+balance; otherwise a cut with deficient W or C axis. This exact threshold is unique finite derivation price, not numeric formula for arbitrary input and not a promise to complete under scheduled interruption. Returned nat0/cut/other result doesn't prove reducibility. answer.0 separate factorization certificate, not a generic no. Source admission, physical host limits, compiler, record bytes, Windows and installation separate.

Page sentence: **Whenever program 12 returns either answer.1(empty) or answer.2(empty), the submitted monic polynomial has positive degree and cannot be written as a product of two polynomials of positive degree with rational coefficients.**
