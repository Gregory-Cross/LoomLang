# Final statement (actual Lean declarations)

Namespace LoomE3.Poly12.IntList (exact Generated.program of shelf12). Defined ans j = Value.case ⟨"answer",3⟩ j .empty. pl is the 0573 exact linked list of signed rows (tag0(n) means n, tag1(n) means −(n+1)), low coefficient first. coeffZ [] i=0; coeffZ (a::as) 0=a; coeffZ (a::as) (i+1)=coeffZ as i. shiftP is the bound source arithmetic (formal Horner substitution by X+1): shiftP []=[]; shiftP (a::as)=addP (consP a []) (mulP [1,1] (shiftP as)). shifted as s = if s=0 then as else shiftP as.

```lean
def eisCert (p s : Nat) : Value :=
  .case ⟨"claim",3⟩ 1 (.tuple [.nat p,.nat s])
def eisenInput (as : List Int) (p s : Nat) : Value :=
  .tuple [pl as,eisCert p s]
def EisenCertGood (as : List Int) (p s : Nat) : Prop :=
  2≤as.length ∧ as.getLastD 0=1 ∧
  (p=2∨p=3∨p=5∨p=7) ∧ (s=0∨s=1) ∧
  (∀ i, i+1<as.length → Int.ofNat p ∣ coeffZ (shifted as s) i) ∧
  ¬ Int.ofNat (p*p) ∣ coeffZ (shifted as s) 0
```

Namespace LoomE3.Poly12.MathGauss coefficient list and convolution:
```lean
def coeff : List Int → Nat → Int
  | [],_ => 0
  | a::_,0 => a
  | _::as,i+1 => coeff as i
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
coeffZ_eq, shiftP_eq bind bound arithmetic to this coefficient view; arbitrary numerator lists may be zero padded, degree is genuinely highest nonzero coefficient; denominators are positive, numerator signs unrestricted. No point evaluation. Every rational polynomial has a finite integer numerator list and positive common denominator, by taking product of its denominators.

Theorem (the result is a precise representation of the exact submitted value, not merely an equivalent polynomial):
```lean
theorem ordinaryEisenYes {x : Value} {σ : Schedule} {k : Pair} {o : Outcome}
    (h : Runs program σ x k o) (hr : o.result=.returned (ans 1)) :
    ∃ as : List Int, ∃ p s : Nat,
    x=eisenInput as p s ∧ EisenCertGood as p s ∧ MathGauss.IrreducibleQ as
```
There is no admitted/typed input premise, fixed grant, or restriction to schedule none. Shape/guard are conclusions. Ordinary returned answer.1 only; no conclusion on cuts, other outcomes, or answer.2.

Separate exact converse and price:
```lean
theorem ordinaryEisenPrice (x : Value) :
    (∃ as p s, x=eisenInput as p s ∧ EisenCertGood as p s) ↔
    ∃ price, Returns program x (ans 1) price ∧
      ∀ q, Returns program x (ans 1) q → q=price
```
Bound Returns P x v p abbreviates Behaves P none x (.returned v) p, with exact same-run result under any sufficient allowance:
```lean
def Behaves (P : Program) (σ : Schedule) (x : Value) (e : End) (p : Pair) : Prop :=
  ∀ k, ∃ o, Runs P σ x k o ∧ (∀ o', Runs P σ x k o' → o' = o) ∧
    (p ≤ k → o.result = e ∧ total o.trace = p ∧ k = p + o.bal) ∧
    (¬ p ≤ k → ∃ r, o.result = .cut r ∧
      ((r.axis = .work ∧ k.W < p.W) ∨ (r.axis = .construction ∧ k.C < p.C)))
```
Pair order coordinatewise. Thus exact certificate condition iff an uncut success at its unique price; all and only grants covering both components return answer.1 under schedule none. Arbitrary scheduled interrupted outcomes are not promised to finish. This is not complete for all irreducible polynomials, and is not native compiler/record/admission qualification.
