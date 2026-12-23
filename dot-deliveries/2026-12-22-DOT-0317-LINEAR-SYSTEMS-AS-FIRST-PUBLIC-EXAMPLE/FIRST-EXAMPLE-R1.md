# A small program that checks a linear-system certificate

Suppose somebody claims to have solved linear equations. Can we check their answer without doing their search?
Loom is an unfinished research language. This example uses its reference evaluator, which charges exact logical work and construction
and emits a record of the run. The checker solves nothing by itself: another person or program must supply a certificate, a small piece of evidence.

## Begin with one equation

Take 1x=1. The claimed solution is x=1; checking requires only equality.
Now take 0x=1. Multiplying by y=1 leaves 0x=1, impossible. That is a certificate of contradiction.
Here the coefficient a is required to be 0 or 1, b and the solution witness are natural numbers (0,1,2,...).
This is a small but genuine family of linear systems, not two preloaded answers. The checker examines both supplied coefficients and the supplied witness. This is the smallest nonempty dimension and nonzero magnitude we tried, not a global minimal program claim.

Readable notation for the actual restricted program (not Loom surface syntax):

```text
check(input):
  require exactly 3 fields, a,b,cert
  require a is 0 or 1, b natural
  match certificate:
    solution(x):
      require x natural
      if a=0 require b=0 else require x=b
      return solution
    contradiction(y):
      require y=1 and a=0 and b>0
      return contradiction
```

The generated program uses only comparisons, natural reads, calls and structural choices. The full resolved file is
[PROGRAM-SCALAR.json](PROGRAM-SCALAR.json), its short written definitions [PROGRAM.md, Restricted scalar](PROGRAM.md#restricted-scalar-four-definitions).
The test data are [starts/scalar-unit.json](starts/scalar-unit.json) and [starts/scalar-contradiction.json](starts/scalar-contradiction.json).
The old checker returned truth.1 (Boolean true). Now solution.0(⟨⟩) and contradiction.0(⟨⟩) are distinct named choice cases, each alternative 0 with empty-tuple payload.
They are not Booleans. truth.0 (false) or option.0 (none) refuses the supplied evidence, not the opposite conclusion.
An allowance stop is not evidence for either alternative.

## Generalize to integer matrices

For an m by n integer matrix A and RHS b, ask whether Ax=b has a solution over the rationals, not just integers or naturals.
Exactly one of the following certificate kinds exists for any such system:
- Solution: integers z, d>0 with Az=d b. Divide by d to get x=z/d.
- Contradiction: an integer row vector y with yA=0 and yb≠0. If Ax=b, then yAx=0 would imply yb=0. Impossible.

Rational row reduction either gives a rational x (clear denominators) or a zero-coefficient nonzero-RHS row (clear its combination denominators). Never both.
Example: 2x=1, choose d=2,z=(1), proving rational solution 1/2.
Example: x=0 and x=1, choose y=(1,−1): yA=0, yb=−1. There is no rational solution.
The whole input (m,n,A,b,certificate) must be well formed; each row has length n, the RHS and contradiction vector length m,
the solution vector length n and strictly positive denominator. All signed numbers are checked; negative zero is rejected.
Before a positive conclusion every input field is validated and all equations for that alternative checked; a malformed input may short-circuit.

Readable outline of the actual full checker:
```text
validate dimensions, rows, signed numbers, lengths
match certificate:
  solution(d,z):
    validate d,z
    for each row i: require dot(A[i],z) = d*b[i]
    return solution
  contradiction(y):
    validate y
    for each column j: require dot(y,A[:,j]) = 0
    require dot(y,b) != 0
    return contradiction
```
The [18 written definitions](PROGRAM.md#full-checker-all-18-definitions) expand the loops and signed products to this edition's natural operations.
The program performs products by repeated addition, so cost grows with the value of the smaller factor, not just its digit count.
These are the actual [full program](PROGRAM-FULL.json) and [solution](starts/full-half.json) and [contradiction](starts/full-contradiction.json) starts.

## What we measured

Each paid step commits exact work W and logical construction C, not seconds or RAM. Pairs are always [work,construction].
The restricted checker makes one positive conclusion only after all required checks; even its conclusion costs one literal read.

| Actual start | Answer | W,C paid | Paid events |
|---|---|---:|---:|
| 1x=1, restricted | solution.0(⟨⟩) | 201,14 | 50 |
| 0x=1, restricted | contradiction.0(⟨⟩) | 201,14 | 50 |
| 2x=1, full | solution.0(⟨⟩) | 1503,101 | 361 |
| x=0,x=1, full | contradiction.0(⟨⟩) | 2434,157 | 570 |

The tiny restricted family avoids signed-number tagging and multiplication, so it has a much shorter first trace.
For 1x=1, six comparisons cost 148 work/12 construction; length costs 3/2, three selections cost 10/0, 40 entry/read/call events cost 40/0.
It is not a checker for arbitrary natural/integer systems: 2x=1 lies outside its input domain.

One event in the record, from the final selected literal in the successful restricted run:
The actual event is check.s046, visit 1 (first ready attempt at this written priced site), activation 1 (entry invocation), before [1,0].
The linked-exact observer adds the selected event's paid debit and available balance; ordinary sees the result/stop. Excerpt from [EVENT.json](EVENT.json), reflowed:
```json
{"phase":"Quote","requested":[1,0]}
{"affordable":true,"phase":"WorkCheck"}
{"pair":[1,0],"phase":"FullHold","unreserved":[0,0]}
{"phase":"Stage","reference":"solution"}
{"debit":[1,0],"phase":"Commit"}
```
Each line: quote one work; check it is affordable; reserve it; stage the pooled conclusion;
then publish value and debit together. A pooled literal reads a value already supplied; no construction. The paid prefix grows 49→50, total [201,14].
The Commit excerpt omits its actual publication and paid_event members; see EVENT.json for the full line.
The selected debit is (1,0) and balance after that event is (0,0). A Commit publishes payment and the value together.
The full record includes the actual input binding, selected site and visit, earlier paid prefix and access evidence.

With one less W, preceding validation has passed but the reached final literal read cannot pay; no conclusion is published.
Actual [scalar-unit-W-minus-one](starts/scalar-unit-W-minus-one.json) run:
```text
scalar-unit-W-minus-one linked-exact: work-stop {'axis': 'work'}, paid [200, 14], commits 49; MATCH
```
The selected debit is [0,0] and no result appears, because the final literal's work was not paid.

## Wrong certificates and the wrong system

A failed late row, late column, wrong sign, wrong vector length or malformed last row was refused in the actual panel.
A changed system with a correct new certificate was accepted, as it should be for the data it received.
For instance, 1x=2 and 1x=3 both have witnesses and both return solution, yet are different systems.
The caller must independently bind intended A,b and dimensions; replay compares exact ordered structures of the two frozen starts and gives distinct SHA-256 audit IDs. The checker alone cannot know which system you intended.
A false witness does not prove the opposite conclusion. A digest alone is not mathematical equality.
No assertion that a compiler has been independently qualified: these are actual runs of the reference evaluator.

## Run it yourself

Download ZIP from [this LoomLang branch](https://github.com/Gregory-Cross/LoomLang/tree/dot/0317-linear-systems-as-first-public-example) and extract the folder
dot-deliveries/2026-12-22-DOT-0317-LINEAR-SYSTEMS-AS-FIRST-PUBLIC-EXAMPLE.
Read [Your first Loom program](https://github.com/Gregory-Cross/LoomLang/blob/d792b867b08b381315fa38de1f5d9bf52577144b/dot-deliveries/2026-12-22-DOT-0311-YOUR-FIRST-LOOM-PROGRAM/FIRST-PROGRAM.md) for the verified Linux build route.
The base for this card is e674e4593585ad6bb6077faea7a2de9600e10587; its regular evaluator sources are identical to the workshop pin.
The captured executable SHA-256 is c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad. The evaluator still uses the old formed-name spelling. The proposed new names are not implemented by this run.

You need Linux and Python 3, the regular evaluator from the linked tutorial (not probe/native), and the extracted packet directory.
Replace these variable placeholders by your absolute paths; use the workshop lock if sharing it. replay-run must not exist.

```sh
EVALUATOR="/absolute/path/to/workshop/build/evaluator"
LOCK="/absolute/path/to/workshop/build.lock"
TUTORIAL="/absolute/path/to/dot-deliveries/2026-12-22-DOT-0317-LINEAR-SYSTEMS-AS-FIRST-PUBLIC-EXAMPLE"
cd "$TUTORIAL"
python -B replay.py "$EVALUATOR" --lock "$LOCK" --out replay-run
```

This reproduces all 30 supplied starts under both observers, compares actual summaries and raw byte hashes to EXPECTED.json,
and leaves results.json and original records in replay-run. MATCH means agreement with a frozen expectation, including refusal or stop; not mathematical success.
It prints DIFF for a named start/observer and exits nonzero on a difference. Digests bind this captured environment, not portability. Windows/native and outside review NOT RUN.
On a finite budget stop, timeout or stream limit no success is claimed. No compiler or external solver needed.

## Known mathematics
The general alternative is the rational-integer Fredholm alternative (rank form: Rouché/Kronecker–Capelli).
Cramer's rule gives determinant expressions for solutions of nonsingular square systems; no claim of a new theorem.
Exact consistency/inconsistency certificates already appear in Mulders–Storjohann, *Certified Dense Linear System Solving*.
This is a small reference-language checker in the sense of certifying algorithms: the certificate producer and checker differ.
Read [SOURCES.md](SOURCES.md) for the actual sources, theorem numbers, scope and access date.
