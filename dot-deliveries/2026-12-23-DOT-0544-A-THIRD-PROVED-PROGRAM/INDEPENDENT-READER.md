# Independent theorem / program statement reader

PASS on the disclosed mathematical proposition and AST correspondence, with scope nits below. Read only Shelf/DoubleStatement.lean, THEOREM-WORDS.md and PROGRAM.json. No lead proof, Lean imports or evaluator tests consulted. This is a hand audit; not a kernel proof or actual evaluator run.

## AST correspondence and results

The exact resolved JSON and Lean statement agree site-by-site: plain unary main, root let occurrence n obtains readN=get(main.p,0); its body let q obtains readQ=get(main.p,1); its body look analyzes compare(calc=add(main.q,main.q),main.n), order alternative1 selects pooled true else pooled false. In Lean de Bruijn environment: first p is index0; after binding n, p index1; after binding q, q index0 and n index1. Yes branch just literal true; else literal false; payload binder has no effect. Source uses distinct q1 and q2 local sites, not one reused payment. Literals zero, one and truth cases match source. No call or search for q. The result is true iff first two fields are both natural and n=q+q, independent of extra fields. A wrong q may fail for even n, so no parity/compositeness conclusion.

Malformed mathematical Value cases: a non-tuple or short tuple gets none at the bad index; if q wrong-kind, addition gives none; if n or q wrong-kind, comparison gives option.none (outside order), hence analysis itself returns none with no output literal. If q natural but n wrong-kind, doubling nevertheless runs and forms its result before compare returns none. This does not become truth.false. Extra fields, even other Value kinds, do not change arithmetic or price; the external admission contract may independently reject malformed/undeclared values in unused extra fields. Negative integers cannot inhabit Nat (nor admitted E3 natural input); signed negative literal/document refusal is not a mathematical no result. No external admission sufficiency follows just from equation.

## Hand-derived paired prices

For first two natural fields, both in-range gets have local1+literal1+get(2+bits(index)=3)=5 work; entry1, q reads2, n read1, selected truth literal1. Fixed non-arithmetic work 15. For a=bits(q) (zero1), addition price 2a+3(a+1)+4pw(a,a)=5a+3+4pw(a,a), construction b=bits(2q). Compare work b+c+4+4pw(b,c) plus 2max(b,c) if equal width, construction2. Thus closed price formula W and C=b+2 matches the statement's composition. Both truth outcomes cost same fixed output read, but operand widths determine quote; e.g. wrong candidate can be cheaper.

| input (n,q) | expected | add W,C | compare W,C | total W,C |
|---|---|---|---|---|
| (0,0) | yes | 24,1 | 24,2 | 63,3 |
| (2,1) | yes | 24,2 | 28,2 | 67,4 |
| (3,1) | no | 24,2 | 28,2 | 67,4 |
| (4,1) | no (n even, wrong q) | 24,2 | 25,2 | 64,4 |
| (4,2) | yes | 29,3 | 36,2 | 80,5 |
| (1,0) | no | 24,1 | 24,2 | 63,3 |
| (2,1,other admitted tail) | yes | 24,2 | 28,2 | 67,4 |

The six distinct pair cases include equal-width false and unequal-width false, zero-width convention, and tail control. Example (4,2): a2,b3,c3, pw(2,2)=bits12=4, pw(3,3)=bits16=5; add29, compare3+3+4+20+6=36. For typed result no theorem of minimal program price is intended.

Applying assumed E3 wrong-kind/outside rows, consistent with statement's primEvent/getEvent price expressions: non-tuple natural4 (width3) obtains none twice via get work5 plus two local/literal reads per get, then two wrong-kind primitives costing3 each, q reads/n read, no output literal: W=1+7+7+2+3+1+3=24,C=0. Empty tuple obtains none twice via get work3 plus two reads; W=1+5+5+2+3+1+3=20,C=0. Singleton tuple [nat2] obtains n2,qnone: W=1+5+5+2+3+1+4=21,C=0. Tuple [non-natural case, nat1] obtains both, doubles 1 to 2, then wrong-kind compare (h2/h1, w4), analysis none: W=1+5+5+2+24+1+4=42,C=2. These numbers depend on imported E3 row functions not inspected in this task, so are hand predictions, not claimed independent kernel facts. In particular malformed inputs can consume construction before none.

## Grant and schedule checks

For (2,1), entry1+gets10+q reads2=13 work precedes Add. With total grant (13,0), Add reaches WorkCheck and refuses work, no arithmetic construction. With total (37,1), Add's requested (24,2) has funding for work but not measured construction: after prefix W24,C1 it refuses construction, no Add commit. With (37,2), Add commits and creates doubled 2, then next n-read refuses work (price1), not truth.no. With (66,4), every step through compare can be paid but final yes literal needs work1 and refuses. Sufficient (67,4) permits full yes with no schedule. At same grant an interruption before/at hold of Compare doesn't return yes and leaves earlier paid prefix; at after-Commit Compare, its payment/result order-case exists but final selected literal/return has not happened. A stop at final literal Commit may have paid full price and even formed no new value, yet a stopped run is not a successful returned yes. This separates a model outcome from a privately staged or committed intermediate value.

## What ThirdTheorem's displayed statement does and does not encompass

- (∀x, Returns program x (answer x) (fullPrice x)): universal Value-level operational summary, conditional on imported meaning of Returns. THEOREM-WORDS says Returns characterizes no-schedule exact funding and cuts; imported definition not among permitted inputs, so I cannot independently attest to exact quantified refusal semantics from header alone. The statement defines answer/lookAnswer transparently and has no assumed fabricated q witness.
- (∀x, answer x=yes ↔ YesOn x): YesOn existential tail makes exact first-two-natural criterion, ensures malformed values never true; does not assert all non-YesOn become no (none case exists). 
- (∀x σ k o v, Runs ... ∧ o.result=.returned v → ...): returned result and exact total paid pair only; no premise on schedule, so any returned run agrees even under another schedule. Does not assert that arbitrary schedule/grant returns; does not pin each paid event, terminal cut locus, private origins or full record projection. A schedule-induced cut, incomplete run, resource failure or pre-entry refusal is not evidence of mathematical false/no.
- (∀n q, program.enters none (input n q)=true ∧ fullPrice=closedPrice): intended exact two-natural internal Value enters no schedule. Not external canonical JSON/admission/descriptor, actual storage or installation theorem. Additional tail semantics follow earlier clauses, not this particular enters clause.
- Last iff n=q+q ↔ ∃k o, Runs ... none ... returned yes: existence only for intended typed pair under no schedule, does not promise yes at every grant; earlier price clause establishes expense if returned; if Returns has the stated sufficiency meaning, also at exact grant. For broader malformed/extra fields, YesOn/answer/Returns provide Value-level result, not an explicit external admission theorem.
- No bound on minimality or faster host, actual storage, stack limits, external stdout/stderr/exit, canonical record witnesses, independent compiled implementation correctness. Compare and Add may be modeled exactly without proving actual digit reads in a build. Body uses exact unbounded naturals, not machine-width overflow assumption.

No mathematical counterexample found in stated natural domain. Main review nit is to retain conditions "successful returned model run" and "no schedule / admitted two-natural input" at any external claim that sufficient grant yields yes/no, and distinguish the theorem's imported Returns semantics from merely the displayed return implication. Page words already substantially make these limitations explicit.
