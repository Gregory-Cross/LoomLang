# 0270 · Linear systems with certificates

**PARTIAL — exact mathematical alternative proved; complete candidate program and small model checks pass.** Both certificate kinds have one finite, elementary verifier. The E3 candidate and a separately proposed future-Mul variant agreed with direct residual equations on all **606** educational systems (304 consistent, 302 inconsistent), refused all 50 well-formed false certificates, and did not accept 14 additional malformed-value controls. Their modeled work totals were 4,892,744 and 3,997,275 respectively. The actual E3 descriptor, compiler reader/admission, execution, native build, private evidence and exact wire are **not** checked; this is author evidence, not an installed checker or a qualification claim.

## 1. Mathematical alternative

**INFERENCE (elementary algebra).** Fix integers (A∈ℤ^{m× n}) and (b∈ℤ^m), including zero dimensions. One and only one of these statements holds:

- **Solution certificate:** an integer vector (z∈ℤ^n) and positive integer (d), with (Az=db). Then (x=z/d∈ℚ^n).
- **Contradiction certificate:** an integer row vector (y∈ℤ^{1× m}) with (yA=0) and (yb≠0).

They cannot both hold, since (Az=db) implies (0=yAz=d(yb)), impossible over the rationals with (d>0) and (yb≠0). Every rational solution has the first certificate by taking a common multiple of its denominators. To show exhaustion, apply elementary row operations over (ℚ) to the augmented array ([A |  b |  I_m]). Each operation left-multiplies by an invertible rational matrix; thus each reduced row in the first two blocks is the linear combination named by the same row of the third. If a row is zero on the coefficient columns but nonzero on the right, the corresponding row combination provides the second certificate on multiplication by its positive common denominator. Otherwise the reduced equations have a rational solution: assign zero to all free coordinates and read the pivot variables, then undo the invertible row operations. For (m=0), choose (d=1,z=0); for (n=0), the empty solution works iff every right-side entry is zero, else select a nonzero right-side row. This is a decision alternative over (ℚ), not over (ℤ).

The verifier below checks the certificate's equations only. It does not run elimination, trust a pivot list, optimize a system, or require the producer to exhibit its computation. The elimination in the replay script is a small, independent certificate generator for the finite educational panel.

## 2. Exact signed numbers and value contract

**PROPOSED.** Declare two choices `signed/2` and `certificate/2`. The signed value for an integer (a) is `signed.0(a)` for (a≥0) and `signed.1(-a)` for (a<0). The payload must be a natural; negative tag with payload zero is invalid. This gives one tagged value per integer, including precisely one zero. It does not introduce a signed primitive or host machine-integer limit.

The one unary input of `check` is a tuple of exactly five fields:

```text
(m, n, A, b, cert)
m,n : natural
A   : tuple of m tuples, each of n canonical signed values
b   : tuple of m canonical signed values
cert:
  certificate.0((d, tuple of n canonical signed values z))
      d : natural strictly > 0
  certificate.1(tuple of m canonical signed values y)
```

There is one structural encoding per specified tuple of certificate data (tag, denominator, integer entries). Distinct rational witnesses, scaled ((d,z)), and different row combinations need not share a value. Common-denominator reduction by the gcd of (d,z_1,…,z_n) can be used by a producer to get a primitive common denominator, but is not a requirement for soundness, and this checker does not enforce it. The small producer uses the lcm of the exact rational solution denominators. We do not claim uniqueness of a solution or of a certificate. Labels in a catalogue are document names, not alternative mathematical encodings.

**SOURCE.** E3-a supplies declared choices, tuple and case catalogue entries, path-resolved roots, case-number checks, and unary entry. E3-b specifies `get`/length return the admitted none on inappropriate inputs, plus natural comparison producing order cases or none. E3-c specifies outside analysis yields structural none. PI § "The document" supplies ordered members, strict UTF-8, resolved binder positions and tree constraints.

**INFERENCE.** The checker accepts **only** the complete normal return `truth.1(empty)`. The value-level malformed cases are:
- non-natural dimensions, non-tuple or wrong-length input, rows, right side, or vector;
- wrong choice, wrong signed magnitude type, negative zero;
- wrong certificate branch payload shape, non-natural or zero denominator;
- false equations.

A shape or equation failure returns either `truth.0(empty)` or the admitted none when outside analysis propagates a wrong kind. Neither counts as acceptance. A source-level invalid tag outside its declaration, invalid reference, malformed catalogue, or incomplete document is an admission/reader matter, not a rejected mathematical certificate execution. A fuel cut or incomplete execution is **unknown**, not evidence for the other alternative; see E3-d/e and OUTCOME O1/O2/O8. The model here implements full-funded value checking, not the E3 cut, hold, recovery, admission, or transport machinery. No hidden result checker or supplied result map is used.

## 3. Program and proof from its text

**SOURCE.** The bound E3-a accepts `local`, `literal`, `let`, `call`, `tuple`, `case`, `case_of`, `prim` add/sub/compare, length, get; E3-b prices them and states "Obtain children in written order." `MUL.md` is a proposed paired primitive row at b1-pair trial standing, not an E3 operation. DIVMOD.md is likewise outside E3-a. We use neither operation in the E3 candidate. E3-c says a written call is paid once before transfer and structural lets and selected bodies preserve their applicable origin. CALL.md and LET.md give the same distinction between a paid written call and structural binding.

**PROPOSED.** `START-SOLUTION.json` and `START-CONTRADICTION.json` each contain the whole candidate entry, all 18 definitions, their 407 unique written sites, a complete rooted catalogue and one offered handle. `experiment.py` constructs the text from a short written notation (the `fn` definitions before `compile_program`) and resolves parameter, let and branch binder names to E3 positions. The two complete programs are byte-equivalent at the program level. `FUTURE-PROGRAM.json` is the second whole program, marked outside E3, which changes just the body of `mul` to a natural Mul primitive and removes its unused helper. There is no claimed installed future descriptor.

All definitions have roots, with all branches of each named choice written. There is no use of first-match rules, guards, nullary calls, counted loops, divmod, shared expression sites, I/O or unpriced numerical step. Recursive scans are ordinary calls with decreasing bound; self calls through their selected result branches are in whole-result position. Each written call argument has its own priced root and distinct occurrence tree, as independently checked on 131 argument positions in each complete program. The logical model charges it once after the children; no new entry price occurs. This shows a syntactic condition for origin distinctness in full-funded successful calls, not a check of runtime tickets or assignment ledgers.

### Definition invariants (INFERENCE)

| Definition(s) | Exact assertion used in the proof |
|---|---|
| `natok,positive,eqn,neqn` | Compare with pooled 0 or another natural. Order tags 0/1/2 represent less/equal/greater. True for precisely the named natural predicate; a wrong kind cannot select an accepting order arm. |
| `signedok` | Only signed.0 with natural payload, or signed.1 with strictly positive natural payload, can return true. |
| `vecok,vecScan` | Require length (n); scan index (i=0… n-1) and validate every signed field. Invariant: every earlier examined position was valid, and all positions <n are checked once. |
| `rows` | Given outer length (m), verifies each row by vecok with (n). Increases index by one. |
| `mul,mulLoop` | Select the smaller factor as counter (k). Starting accumulator zero, after (j) iterations the accumulator is (ja), counter (k-j). Add (a), sub(remaining,1) only at positive counter. Zero returns accumulator (ka). This is a definition, not native multiplication. |
| `prod` | On validated signed cases returns two naturals ((p,q)) with (p-q=xy); the nonzero product magnitude occupies the sign-selected lane. A zero product yields ((0,0)). |
| `dot` | On validated vectors, at index (i), (p-q) is the sum of the first (i) signed products including the supplied initial difference. Adds the new positive and negative lanes separately, never truncating a signed value. End returns ((p,q)). |
| `dotcol` | Same invariant for matrix column (j) and row vector (y). |
| `sameDiff` | ((p-q)=(r-s)) iff (p+s=q+r), checked by natural addition and equality. No signed subtraction primitive. |
| `solveRows` | At row (i) all preceding rows obey (A_i z=d b_i); compare dot result to signed product of (b_i) and signed.0(d). A true end means every row checked. |
| `zeros` | Checks each column dot product (yA_j=0) by equality of positive/negative lanes. True iff every column was equal. |
| `witness` | First branch validates the denominator and vector then calls solveRows. Second validates (y), checks zeros, then checks `neqn` on lanes of (yb). Truth.1 in that branch entails (yb≠0). |
| `check` | Opens the exact 5-tuple only after length check; validates dimensions, outer matrix length, all rows and RHS, then witness. No truth.1 bypass. |

For each scan, the comparison's less branch performs the next test and increments (i); the equal branch finishes; the greater branch refuses. In fixed valid shape, induction on remaining index distance establishes termination and the scan invariant. MulLoop decreases the nonnegative counter. Nested per-row and per-column calls terminate by the already established inner loop invariants. Every true gate must select truth.1 on its preceding validation. Wrong-kind/outside values cannot select that branch. All arithmetic after validation uses natural operands; the two lanes account for signed quantities without cancellation mistakes. Thus full normal acceptance implies exactly the corresponding certificate equations. Conversely, on a well-formed certificate satisfying the equations and sufficient allowances, all gates succeed and the final value is truth.1(empty) under the ideal E3 reading. Future Mul uses its stated exact natural result in place of the multiplication induction; no other proof clause changes.

**UNSURE.** This is a proof against the candidate text and its ideal E3-b/c interpretation, not the installed evaluator's actual resolved document or compilation. The descriptor bytes, E3 fixtures, D695 PRICE tables, full S3, runtime source, independently installed captures, and native proofs needed to validate those bindings were not among the 19 named inputs. We have a candidate descriptor digest from E3-a, not its bytes. Context labels identify this paper purchase only. PI retains historical profile-specific wording; E3's explicit newer rules govern this candidate. The separate source check below is not a real E3 admission. No actual canonical record bytes, ticket map, storage/stack guard or optimized tail-jump evidence are claimed.

## 4. Logical price formula and the (10^9)-work question

**SOURCE.** E3-b price table: for widths (u,v), (p=β(2(u+v+2))), (M=max(u,v)) with (β(0)=1), the exact fully funded arithmetic rows are

```text
Add:      u+v+3(M+1)+4p          / beta(x+y)
Sub:      u+v+u+4p+2(M+1)        / beta(max(x-y,0))
Compare:  u+v+4+4p+[u=v]2M      / 2
Call, local, literal, entry: 1 / 0
Tuple:    s+j+1                 / j+1
Case:     h(payload)+2           / 2
Length:   1+beta(j)              / beta(j)
Get inside: 2+beta(i)           / 0
```

Here (s=Σ h) counts positions with repetitions, (h) is natural width or one on a case/tuple. Add/Sub are paid even on an intern hit. Analysis and lets are structural. `MUL.md` § Price and phases proposes natural multiplication (w=u+v+R+T+2(uv+R),c=β(xy)), where (R=u+v,T=8p). That simplifies to (4(u+v)+8p+2uv). Use of this row in the alternative arm is explicitly proposed, outside E3.

**INFERENCE.** Here is a conservative finite allowance formula, not an optimal threshold. Let (m,n) be the matrix dimensions, (a≥1) the maximum coefficient and RHS magnitude width, (k≥1) the maximum certificate numerator/denominator or row-combination width, (t=max(m,n)), (Q=m(n+1)), (T=mn+m+t), and (L=2^{min(a,k)}-1). All checked successful natural quantities and intermediate lane sums fit width

```text
B=a+k+β(t+1)+2.
```

Indeed each product has magnitude below (2^{a+k}), every lane sum has at most (t) such terms, and an equality cross-add uses at most (t+1) terms. Matrix indices, lengths, the constants 0 through 5 (including empty-system cases) and MulLoop's shrinking counter fit (B). No multiplication of two lane sums occurs. Consequently any non-Mul event in this program has work at most

```text
P(B)=max(5B+3+4β(4B+4), 4B+4+4β(4B+4), 2B+3)
```

and construction at most (max(B,3)); internal formed tuple arity is two. Pool and entry input are pre-existing values, not formed in the charged program.

Count maximum activations (F_d) of each definition (d) (an activation includes just its own expression, not nested bodies) as follows. The table also gives (e_d), the maximum number of charged sites on a selected path through one activation. The executable `local_event_cap` independently walks the generated tree: sum child costs at ordered arguments/lets, one own paid event where applicable, max rather than sum at selected branches. The caps overcount mutually exclusive arms intentionally.

| Definition | (F_d) cap | (e_d) |
|---|---:|---:|
| check | 1 | 41 |
| witness | 1 | 25 |
| natok | T+3 | 4 |
| positive | T+3 | 4 |
| eqn | m+5+t | 4 |
| neqn | 1 | 4 |
| signedok | T | 3 |
| vecok | m+2 | 8 |
| vecScan | T+m+2 | 13 |
| rows | m+1 | 15 |
| prod | Q | 7 |
| solveRows | m+1 | 28 |
| sameDiff | m | 15 |
| zeros | n+1 | 26 |
| dot | (n+1)(m+1) | 27 |
| dotcol | n(m+1) | 30 |
| mul | Q | 7 |
| mulLoop | Q(L+1) | 11 |

Justification: (T) bounds all signed input entries inspected (matrix, RHS, one certificate vector); each vector scan starts once and advances once per element. Row and column loops start once and advance once per item, with one end test. There are at most (m+2) validated vectors, at most two dimension natural checks and one denominator check. Equality helper visits include two initial lengths, (m+2) vector lengths, one solution-payload length and at most (t) dot equalities (one arm only). Solution uses (mn) matrix products plus (m) RHS products; contradiction uses (nm) for columns and (m) for (yb). Each product enters mul once, then its natural counter loop at most (L+1) activations. All other helper entries are bounded by the corresponding scans; there is no hidden body charge. On a full successful ideal run,

```text
N_E=1+Σ_d F_d e_d,qquad W_E≤ N_E P(B),;  C_E≤ N_Emax(B,3).
```

In the future arm omit both ordinary mul and mulLoop terms from the sum, obtaining (N_F). Each multiplication activation now has two natural local reads and one proposed Mul event, so

```text
U=4(a+k)+8β(2(a+k+2))+2ak,; 
W_F≤ N_FP(B)+Q(2+U),; 
C_F≤ N_Fmax(B,3)+Q(a+k).
```

The price formulas are logical bounds, not timings. They exclude producer elimination, admission, document transport, native backing, event records, verifier of actual trace, and any separate guard/check. The exactly (10^9)-work examples below are **symbolic sizing only**. They do not generate, run, or test a system above 6×6. Construction must independently fund the corresponding bound. The bound grows monotonically with square dimension and either width, so the integer crossing in `SYMBOLIC-CAPACITY.json` establishes the largest square dimension certified by this particular inequality, not the largest actually admissible input.

| coefficient width a | k ≤16, ordinary / future | k from determinant existence bound, ordinary / future |
|---:|---:|---:|
| 2 | 204 / 254 | 59 / 68 |
| 4 | 141 / 247 | 43 / 62 |
| 8 | 41 / 231 | 17 / 54 |
| 16 | 2 / 210 | 1 / 45 |

For example 6×6, (a=3,k=20), gives (W_E≤1,525,833,C_E≤249,844), versus (W_F≤854,547,C_F≤139,090). These are conditional educational price bounds, not plans for a larger experiment. The document's root-path/read limits, unique catalogue constraint, source admission, host capacity and the proposed descriptor could impose lower ceilings. E3-a/g and PI expressly keep them separate. In particular the square rows in the table are not an assurance of actual E3 admission or installed execution with one billion work units.

## 5. Certificate number bound (existence, not uniqueness)

**INFERENCE.** Set (s=rank_{ℚ} A) and (M=max(1,max|A_{ij}|,max|b_i|)). There exist certificates of the relevant kind with all integer magnitudes at most (s! M^s) (take (0!=1)). Each determinant of an (s)-square integer array with entries of magnitude at most (M) is bounded by (s!M^s): its Leibniz expansion has (s!) products, each magnitude at most (M^s).

Choose (s) independent columns (J) and (s) rows (I) whose minor (E=A_{I,J}) is nonsingular. If consistent, (b) lies in the span of these columns. Solve (E x_J=b_I) and set every other coefficient zero. Because the columns are independent and restriction to (I) is invertible, the resulting column combination equals (b) on all rows. Cramer's identity (multiply by the adjugate, so (EadjE=det E I)) gives (d=|det E|), numerators equal to the corresponding replaced-column determinants times the sign of (det E), all within the stated bound. For rank zero choose d=1, z=0.

If inconsistent, some row (r∉ I) violates the right-hand relation determined by the independent rows. Every row's coefficient vector lies in the row span of (A_I). Put (y_r=det E), (y_I=-A_{r,J}adjE), with other entries zero. This row equation vanishes on (J); because restriction to (J) is injective on the row span, it vanishes on every coefficient column. If all rows satisfied the corresponding (b) relation, solving the independent subsystem would satisfy the complete system, contradiction. Choose a violating row to obtain (yb≠0). Each entry of (A_{r,J}adjE) is a determinant formed by replacing the corresponding row of (E); expansion along that row proves the bound. For rank zero choose the unit row vector at a nonzero RHS.

This is a bound on a **possible** witness; arbitrary scaled valid certificates may be much larger. If (a) bounds the coefficient widths, (M≤ 2^a-1). Thus the existence sizing policy uses (k=β(s! (2^a-1)^s)), or for unknown rank on an (r)-square system (β(r!(2^a-1)^r)). No separate rational elimination price or solver-performance claim follows. Our producer did not enforce the existential determinant construction; it rechecked ordinary exact row-operation certificates, whose observed maximum magnitude width was 11.

## 6. Executed small model panel

**SOURCE (author replay).** `experiment.py` seed 27020261222 uses 300 random consistent starts with 1–6 rows/columns, coefficient base range −3…3 and planted integer or half-integer solution; 300 inconsistent starts with a planted zero-row/nonzero RHS or duplicate-row RHS conflict. Six extra deliberate cases include a nonintegral solution, a contradictory pair, and empty-side dimensions. These are a conditioned educational panel, not a statistical sample of all systems. Producer solves only these small samples by exact fractions while tracking the row combinations. An independent direct equation oracle ignores row operations. The E3-paper interpreter uses the generated document, exact integer values, priced forms and ordered child evaluation; Future-Mul alone uses the proposed row.

| Result | E3 definition | Proposed future-Mul |
|---|---:|---:|
| Valid systems accepted / tested | 606 / 606 | 606 / 606 |
| Well-formed false certs accepted / tested | 0 / 50 | 0 / 50 |
| Malformed value controls accepted / tested | 0 / 14 | 0 / 14 |
| Paid events on 606 valid systems | 960,838 | 787,319 |
| Total W on these systems | 4,892,744 | 3,997,275 |
| Total C | 352,896 | 267,692 |
| Maximum W | 36,043 | 19,859 |
| Maximum C | 3,598 | 1,752 |

Future-Mul was cheaper in modeled W on 604 of 606 cases; equal on two (no product; empty systems), never more expensive in this panel. This is not evidence of native performance or asymptotic speedup beyond the proved symbolic formulas. All 606 measured activation counts and prices satisfy their recorded caps. The 50 false certificates cover wrong numerator, wrong denominator, failed left annihilation, zero right-side dot, and wrong-sign numerator (ten each). The 14 separate controls cover negative zero, zero denominator, wrong dimensions, absent/short/wrong-type payload vectors, wrong matrix row, wrong choice, non-natural magnitude and other malformed value shapes. No user/host fault is induced.

Two self-contained starts:
- (2x=1), certificate solution (d=2,z=(1)) returns true. Full modeled allowance **(1502,101)**, 360 paid events, 42 activations. Selected top-entry debit (1,0); remaining immediately afterward (1501,101). Sum of the exact-grant prefix consumes both axes; linked available at final return is not the selected-entry sample.
- (x=0,x=1), certificate contradiction (y=(1,-1)) returns true. Full modeled allowance **(2433,157)**, 569 paid events, 64 activations. This checks both annihilation and nonzero RHS with a negative coordinate.

`TRACE-SOLUTION.jsonl` and `TRACE-CONTRADICTION.jsonl` list each modeled paid event in order with site, visit, activation, row, debit and remaining pair. The `result_model` field is a value/transfer marker, not a real E3 private record (call Commit has an empty transfer placeholder, not the callee's returned value). The eventual return is true over empty in both examples. No modeled unpaid structural records, real Hold/Release records or actual observer bytes accompany these traces. A full-funded pricing claim is scoped accordingly.

**Independent packet check (SOURCE).** `check_packet.py` imports neither producer nor model. It validates both candidate syntax trees, 407 sites and 131 written call positions each, binder resolution, catalogue uniqueness, builtins and entry shape. It checks that the entire future program differs only at Mul and removal of the dead loop; re-sums both traces including visits, account and easily visible construction rows; recomputes every system's integer residual equation; verifies both price sums and recorded caps; independently decodes the 64 negative inputs. `PACKET-CHECK.txt` gives the successful results. No native/E3 runtime or trusted descriptor check is implied.

Reproduction: with Python 3 standard library only, run `python -B experiment.py` in a capped scratch copy of this packet, then `python -B check_packet.py`. The execution here serialized those commands under a shared check lock and a 1 GiB virtual-memory cap. `COUNTS.json` summarizes results; `SYSTEMS-00.jsonl` through `SYSTEMS-06.jsonl` keep every generated system, exact certificate, each model's price and bound. The generated starts, traces, false/shape files and symbolic table are separate UTF-8 inputs to verification; model host time in RUN-LOG is informational only.

## Sources and standing

**SOURCE, all at the input commit in INPUT_BINDINGS.json** (file hashes checked before use). Exact locations refer only to the named public source files:

- `compiler/m2/editions/E3/EDITION.md` E3-a lines 5–16 (document, grammar, descriptor scope); E3-b lines 17–56 (pricing and phase); E3-c lines 57–72 (identity, branch/call transfer, structural none and jumps); E3-d lines 73–113 (pre-entry); E3-e lines 114–129 (observations and interruptions); E3-f/g lines 130 onward (trial evidence, gate).
- `reference/ocaml/PROGRAM-INPUT.md` "The document", "What is a start, a report and a tool error", "Prices and checks", "E3 publication and delivery" (actual binder/spelling context; no installed reader used).
- `docs/spec/evaluator/ADD.md`, `SUB.md`, `COMPARE.md`: paired natural operation and work-first quotation; `TUPLE.md`, `GET.md`, `LENGTH.md`, `CASE.md`: formation, field bounds and contribution; `ANALYSIS.md`: selected continuation; `CALL.md`, `LET.md`: priced transfer/structural binding. E3-b/c, not an extrapolated trial row, govern the candidate.
- `docs/spec/evaluator/MATCH.md`, `UNMATCHED.md`: ordered ruled selection and nearest failure; no rule definitions used here. `RESULT.md` RC0 describes separately supplied result maps, none used. `OUTCOME.md` O1/O2/O8, `OBSERVATION.md` V1–V8: a return, stop, admission and independently checked record are separate.
- `docs/spec/evaluator/MUL.md` "Price and phases" and "Resource account": candidate future operation and bounded work schedule, not E3. `DIVMOD.md` "Judgment and construction" and "Price row": available as separate proposed trial only; not used in either program.

**What is missing:** the bound descriptor itself, external E3 prerequisites and captures, real admission of both starts, real E3 execution/unfunded controls, runtime witness/record comparisons and native validation. The future row needs an approved edition and its own proof and descriptor to be more than proposed. Mathematical soundness of accepted certificates and the generated paper programs, residual checks and prices on these inputs stand separately.
