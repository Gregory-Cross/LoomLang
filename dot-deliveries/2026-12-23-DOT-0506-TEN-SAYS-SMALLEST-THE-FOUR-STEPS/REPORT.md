# Dot 0506 — Program 10 says smallest, the four steps

**PARTIAL — ONE remaining semantic premise.** Kernel checked actual natural multiplication, entry, complete interior turn, last transfer and finish/pair, and the actual forward join with the 0501 minimality theorem. The sole remaining backward premise is checkedRows inversion for the same typed mode0 positive-returning input; actual floor and nonemptiness inversion already kernel checked. It is not assumed as a new axiom. No unconditional soundness, existence, physical execution or general allowance claim.

SOURCE binding: only staged public files at card base 4f07c55f64c65d85cfdf6802b48e21183f93eb77 and the three previous sealed Dot output manifests at their named branch commits. Independently recomputed all 62 card-listed digests and all manifest member digests (221 total row bindings); all matched. Original nine resolved definitions come from the sealed program.json and sealed 0501 Shelf10.lean. Generated proof scripts use that graph's written scopes and actual E3 Computes/Passes rules. Lean 4.34.0 on Dot cloud Linux; no native image or OCaml run. No private event records delivered.

## 1 — Actual multiplication
PROVED in Ladder.lean; final LADDER-R5.log. For n,s,b naturals with s>0, actual ladder on [n,s,b*s] Computes [c,r] with an exact price p, and c+b*r=b*n, r<s. It terminates by decreasing n+1−s when s≤n. Base s>n returns [0,n]; otherwise recursive doubling of s,w obtains [c,r]; r≥s gives [c+b*s,r−s], preserving the invariant by (r−s)+s=r and r<2s. The r<s branch retains the pair. Both strict/equal comparisons select actual written arms; proof covers all. Proof506.multiply x y supplies an exact Computes price for actual mulDef returning x*y for every pair of natural operands, including zero. Positive operands select smaller n, larger b, start s=1, so r=0 and c=x*y.

Exact price is the constructive witness of Compute, not a bound. E.g. ladder base: two local reads + compareQuote(s,n) + literal 0 + local n + tupleQuote([0,n]). Recursive prefix: argument computation (read n, add s+s, add w+w), call price and recursive cost; then get remainder, compare s,r; then either two constructed calculations and tuple formation or retained local pair. The generated proofs give exact price expression for each subexpression and path. No closed physical-resource estimate.

## 2 — Interior turn
PROVED in Turn.lean; TURN-R1.log. For every typed natural parameter vector and list rs of model Value rows, row rs[i]?=some [M,Z,A], positive Z,A, M≤a0, M+mp=ap*dp, d=M²+dp*Z, A*Z≤a0+M and a0+M<(A+1)*Z, i+1<rs.length and 1<Z, Turn506.interior witnesses exact Passes between actual eval states at the same frame stack:

    (d,a0,rs,n,i,mp,dp,ap,p2,p1,q2,q1,odd,0,x,y)
      ->
    (d,a0,rs,n,i+1,M,Z,A,p1,ap*p1+p2,q1,ap*q1+q2,1-odd,0,x,y)

Here n=rs.length; old ap, not new A, updates the convergent. Four separately written paths (M<a0 or =a0; quotient lower bound strict or equal) proved. The joined parity invariant odd=i%2 makes 1−odd=(i+1)%2. Exact local paid price sums all selections, type and integer tests, helper invocations, operations, argument reads and end-site call. Free lets/analysis do not add charges. Per-branch price is explicit in the constructive witness.

## 3 — Last turn and coordinates
PROVED in Turn.lean, Finish.lean; TURN-R1 and FINISH-R3 logs. Turn506.lastTransfer under the same row checks, i+1=length, M=a0,Z=1,A=a0+a0, actual Passes into finish environment [x,y,ap*p1+p2,ap*q1+q2,1-odd,0]. Finish506.finishPositive with odd≤1 proves exact Computes: pell.0(empty) iff submitted (x,y) equals (p,q) for odd=0 or (p*p+p*p+1,p*q+p*q) for odd=1, else actual truth.0. Proof506.pairPositive proves all order combinations of both coordinates in mode 0. Both must agree. The exact last price composes transfer, actual duplicated multiplier calls in odd path, and pair comparisons/case formation. No hypothetical optimized price.

## 4 — Entry and refusals
PROVED Entry506.positiveEntry in Entry.lean (ENTRY-R2): for typed natural input [d,x,y,0,a0,tuple rs], a0>0, a0²<d<(a0+1)² and nonempty rs, actual Computes-based Passes to prescribed [d,a0,rs,len(rs),0,0,1,a0,0,1,1,0,0,0,x,y]. No row validity assumed by the successful entry. isnatNat proved for all naturals including actual orderNat rule selection. BadEntry506.badEntry in BadEntry.lean (BADENTRY-R1 exit0) proves universally on this typed mode0 domain that a0=0 OR d≤a0² OR (a0+1)²≤d OR row length=0 yields truth.0 at an exact price; all six written refusal paths proved.

SOURCE/INFERENCE for the entry graph more broadly: checks length six, reads fields, tests first five are naturals in written order, mode≤2, a0>0, a0²<d, d<(a0+1)², obtains period length, checks natural and nonzero. Each explicitly failed test chooses truth.0(empty). This is a source reading outside the typed natural mode0 domain, not a general operational theorem for malformed/ill-typed values or modes1/2. An unpaid event yields a cut, not a truth result. Entry price is a precise witness and excludes top entry fee; observed boundary sample below includes it.

## 5–6 — Backward premise and actual forward join
PROVED Join.lean and JoinRows.lean (JOIN-R3 and JOINROWS-R3 both exit0). The original 0501 entry, interior and final assumptions are discharged. checkedAt extracts the actual indexed row and its checks; mappedRow binds it to the encoded list. interiorFromChecks transports the recurrence's own state and before-vector into the sixteen actual updated parameters. lastFromChecks uses the actual final transfer and finish, extracting parity-adjusted mathematical answer. The theorem JoinRows506.smallestFromObserved used a single named inversion premise: for the SAME bound program, typed mode0 input and observed Returns of pell.0(empty) at actualPrice, infer floorBound d a0 and checkedRows d a0 (Pell495.start a0) rs. Returns.unique compares the forward-predicted answer against the observed positive return, proving the same submitted pair equals the mathematical first-hit answer and hence minimality. The remaining premise is not a new axiom or disguised result claim. A returned tag alone is not evidence of all checks. InverseEntry.lean then proves the actual backward entry implication: positiveEntryNecessary uses the badEntry theorem and Returns.unique to derive floorBound, a0>0 and nonempty rows from the same observed positive return. INVERSEENTRY-R1 exit0 audits both positiveEntryNecessary and smallestFromObservedRows with only propext, Classical.choice, Quot.sound. Thus the final single residual premise is ONLY rowInversion: observed positive mode0 Returns for that exact input/price entails checkedRows d a0 (Pell495.start a0) rs. Floor and nonemptiness now follow from the checked evaluator proof, not a premise.

Statement: For any naturals d,a0,x,y and list rs of triples of naturals encoded in original Shelf typed six-field mode0 input, if the actual observed Returns shelf (inputV d a0 x y rs) pell.0(empty) actualPrice and rowInversion for the same observed return holds, then 0<x,0<y and x²=d*y²+1; for every natural X,Y with Y>0 and X²=d*Y²+1, x≤X and y≤Y. floorBound is a0²<d<(a0+1)² (implies a0>0 and nonsquare d≥2). checkedRows means rs nonempty, every row M≤a0, Z>0,A>0, M+old_m=old_a*old_z, d=M²+old_z*Z, A*Z≤a0+M<(A+1)*Z, initial (0,1,a0), advance the same recurrence; nonfinal Z>1, final (M,Z,A)=(a0,1,2a0). The forward proof derives equality of actual supplied x,y with the first-hit pair, not merely existence. No claim about mode1/2, other input types, malformed inputs, refusal, interruption, arbitrary allowance, existence or eventual return. Root statement-only reader PASS on the earlier weaker floor+rows inversion version; final theorem has the same conclusion and exact same row premise with floor inversion now independently kernel checked.

All checked final local proof audits show only propext, Quot.sound and when necessary Classical.choice. No sorry in accepted source. Failed intermediate logs are diagnostic, never counted as checks passed; elaboration failure can mention sorryAx in those logs. No kernel proof of the remaining row inversion is claimed.

## 7 — Frozen actual model fault runs and duplicate period
Run on Linux by Dot in actual bound Lean E3 model, not a compiled/installed run. Faults.lean: 1,000,000 W/C allowance, step cap 100,000. All nine probes completed; no cap hit. One actual resolved node changed per fault; mul unit probe wraps original helper separately. Observed result and total paid Pair:

| Case | Normal | Single-node fault |
|---|---|---|
| mul 2,3 | nat 6 (464,38) | ladder s77 base 0→1: nat 7 (464,38) |
| d=3, x=2,y=1, rows (1,2,1),(1,1,2) | pell.0 (7200,575) | loop s570 uses old p2 instead of computed next p1: truth.0 (6907,550) |
| d=2, x=3,y=2, row (1,1,2) | pell.0 (5445,433) | finish s55 constant 1→0: truth.0 (5389,429) |
| same d=2 | pell.0 (5445,433) | main s124 p2 init 0→1: truth.0 (5760,467) |
| d=2, wrong x=4,y=2 | truth.0 (5387,429) | pair s24 wrong-x refusal becomes pell.0 (5387,429) |

Boundary.lean independently ran original d2 and d3; complete model value representation of actual loop entry vectors equals expected vectors, frame depth zero. Exact aggregate price samples, not universal constants:

| Start | Entry incl top | Interior | Final incl finish/pair |
|---|---:|---:|---:|
| d2 | (1377,108) | — | (4068,325) |
| d3 | (1377,109) | (2738,216) | (3085,250) |

Duplicate d=2 hand check: submit [(1,1,2),(1,1,2)] length=2. Initial (old_m,old_z,old_a)=(0,1,1), before pairs (0,1),(1,0). First row M=1≤a0=1, Z=1>0,A=2>0; M+old_m=1=old_a*old_z; d=2=1²+1*1; 2≤2<3. Computed P=1,Q=1, toggled odd=1. Since i+1=1<2, **nonfinal Z>1 test fails at first row** (Z=1); no second row checked, no positive finish. Observed truth.0 (3917,312). This defeats a period written twice; arithmetic row checks had passed.

## Reproduction and limits
See COMMANDS.md. Lean official version 4.34.0, core/Std only. Exclusive shared flock for each actual kernel/model run, one at a time, 8 GiB virtual-memory ceiling, 120 s limit per invocation (180 s dependency batch). No physical execution, native image, exact private event stream, resource-cap qualification or installed runtime run. No Git writes by worker. Root statement review separate. Output bindings written last.

Transport: large source/log files are exact UTF-8 line-boundary shards; reconstruct with reassemble.py and verify RECONSTRUCTION.json. This does not change proof bytes or standing. Original files retained in scratch.

Publication privacy: JOINROWS-R1.log and JOINROWS-R2.log have only the absolute scratch-root path replaced with [dot-scratch-path-redacted]. Original raw diagnostic logs retained privately; no source, diagnostics besides that path, verdict or successful check changed. These two public redacted diagnostic logs are bound as published.
