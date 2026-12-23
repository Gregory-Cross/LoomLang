# 0401 rework of 0365: detour measurement and better baseline

**PARTIAL:** exact arithmetic recheck of all 40 saved site/bucket/start
ledgers, exact retained 52 operands under two authored E3 baselines,
113/113 actual old-bound reference checks. The original 40 full programs
and peer A/B/D variant scripts are not supplied in this card, so their
model/native replays and exact all-462 operand rerun are NOT RUN. The
peer's whole-panel results are attributed. No E4 multiplication executed,
no adopted prices, no compilation or exact observer trace equivalence.

## Binding

47 inputs verified: all 45 original 0365 and peer review/patch files,
current E3 EDITION and workshop evaluator DEPENDENCIES. Review read
before patch. Prior 0365 source revision 3208040f034c5e68302cc7f29de4a9c4fd25dd5a,
19/19 exact regular OCaml source locks and binary
c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad
match. Current base dcb7e1195994d6e46c964d49a40f652890a6df68 has 16/19
unchanged (run.py, driver.ml, program.ml differ). Thus actual runs use
older regular reference on Linux by Dot, never current changed build.
Source bytes only hash-compared, not additional graph inputs. The seven
earlier delivery manifests are nested in old provenance but their files
are not supplied in this card; no reading of them or unbound 0373.

## Recount and exclusion (SOURCE/INFERENCE)

R1-RECOUNT verifies compressed site ledger raw/gzip/chunk hashes and row,
definition, category, start totals. All 40 site totals agree with
earlier matched W/C/E and old reports; exact totals 731802 W,
56667 C, 136141 events. For all 40, old−removed+proposed = stored
counterfactual. 462 products old removed total 244234W/23085C/29135E,
new hypothetical 35976W/2251C/462E. Price on 52 individual retained
operands independently checked with formula W=4(a+b)+8 bits(2(a+b+2))
+2ab, C=bits(xy); remaining 410 individual operands unavailable,
so their precise quote sums accepted only as stored aggregate evidence.
Whole hypothetical 523544 W,35833 C,107468 E; saving 208258 W
(28.458%), not measured native Multiply.
Excluding all six 0353 (Pell) starts: 480628→445486 W, 35142=7.3117%.
Pell accounts for 173116/208258 W saved and 201688/289078 arithmetic W;
without Pell, comparison/kind wrappers 144621 > arithmetic87390 among
attributed non-algorithm buckets. Leaving any other one domain out
preserves these top-two's original order. Median per-start saving
2.84977%; 19 of 40 have no product. Full seven leave-one-out combined
totals, rank vectors and denominators retained in R1-RECOUNT.json.

Peer A/B/D aggregate baselines 671721 / 632052 / 606589 W respectively
(variant scripts and exact per-start variant costs absent). Subtracting
same proposed whole-panel 523544 gives 148177=22.0593%,108508=17.1676%,
83045=13.6905%. These percentages are independently checked arithmetic
on attributed inputs, not reproductions of those variants. Peer
without-Pell 1.2%,0.9%,0.6% reported respectively, exact per-domain
variant totals absent; do not infer precise numerator from rounded
percentage. Peer natural-only D costs601490 W with −91 W benefit
without Pell (reported, not rerun). Thus original 28.5% is very
baseline-sensitive and dominated by a single workload.

## Better E3 small-factor design (PROPOSED; executed isolated graph)

r1-small-mul.py constructs a complete resolved E3 graph. First compare
x to1, distinguishing 0,1,greater; for either 0 or1 still compare y
against0 to ensure natural kind (order analysis of wrong-kind none
returns none). For x>1, compare y to1 (zero→zero, one→x, otherwise
positive helper). positive compares x,y and sends larger factor as a,
smaller as n to rep. Both natural and n≥2 at entry of rep. Base n=2:
add a,a; n>2: add a to rep(a,sub(n,1)). Since n strictly decreases to2,
induction proves value a*n on natural inputs. Non-natural first or
second gets wrong-kind compare and structural none before arithmetic.
All actual reads/calls charged, no host mul primitive in graph. No
binary bit operation is introduced. The caller's segment is the paid
ordinary call and computation afterward; wrapper costs 11 W, seven
events for entry and two obtained get expressions, 0 C. Compare segment
at same boundary by subtracting those wrapper costs only; preserve all
argument producer work in original panel. This repeated-add method is
deliberately small-factor oriented, not scalable/optimal for wide n
or a proof of universal improvement. Guards may make zero cases more
expensive than specialized existing code.

For separately proved both-natural caller, r1-trusted-mul.py removes
only redundant y-kind check in x=0/1 arms; direct return. This is a
specialization obligation, not a replacement for the general function.
The actual control x=0, y=empty on the specialized graph returns 0
rather than guarded none, demonstrating why precondition matters.
All other invariants unchanged. Retain actual producer identities
and exact reference tariffs on the chosen graph, not silent optimization
of older records.

All 52 retained operand pairs (13 Pell positive-2,27 SNF P07,12 harmonic;
47 have at least one 0/1 factor) are deliberately tiny. Model computed
product and exact prices, then all 52 actual independent old-reference
wrapper runs matched result/W/C/E. Seven wrong-kind controls returned
none and one zero/one control returned zero (60/60). Specialized 52
natural runs and one intentionally out-of-domain control 53/53 match
their respective expectations. The latter is a counter-control, not
a certification of unrestricted semantics. No actual whole-start graph
replacement; below is hand/ledger substitution of the isolated paid
segment while keeping all other events fixed. Scope is one retained
sample, not all forty.

| complete start estimate | Old W | Guarded E3 | Trusted E3 | Draft mul |
|---|---:|---:|---:|---:|
| Pell positive-2 | 5445 | 2526 | 2266 | 2304 |
| SNF P07 | 21406 | 18750 | 18236 | 18517 |
| harmonic | 8678 | 5822 | 5617 | 4883 |
| Sum | 35529 | 27098 | 26119 | 25704 |
| omit Pell positive-2 (only this subpanel) | 30084 | 24572 | 23853 | 23400 |

Additional draft W benefit against guarded sample only 1394/27098=5.14%,
against natural-only only 415/26119=1.59%. In two of three entire-start
estimates draft loses against natural-only candidate; on 38/52 individual
products draft quote is greater than natural-only candidate. Removing
Pell positive-2 from this small subpanel yields 453/23853=1.90%, NOT
peer full-panel exclusion rate. Segment totals W/C/E old12261/1032/1920,
guarded3830/292/536, trusted2851/216/422, draft2436/81/52. For the
retained 1*1, old 290W, guarded54, trusted28, draft42: the baseline
alone reverses local comparison. For 11*4, old690, guarded391, draft92:
wide-enough factors still favor a true primitive, although this example
is not asymptotic or a hardware claim. See exact per-operand values and
plans in R1-SMALL-MUL-* and R1-TRUSTED-*.

## Answer to every reviewer finding

1. Agree. 28.5% measured against poor written ladder, not inevitability.
   Our own exact E3 graph demonstrates baseline effect; peer D aggregate
   best they found, not proven optimum or reproduced here.
2. Agree. Rank and dominant savings rederived above. No universal
   operation priority from one problem family's six starts.
3. Agree conditional on source correspondence: peer's 4170 repeated
   sites and 1799 0/1 retests are reported, exact rewrites unbound.
   Else can avoid repetition when original body/binders are compatible;
   replacing numeric protocol by truth cases changes values/records
   (not proved equivalent as visible interface). No language feature
   needed merely to avoid repeated testing in that setting.
4. Disambiguate rather than dispute: canonical sugar into the same
   graph cannot reduce dynamic charges, but inlining a wrapper can
   avoid the paid call and two reads (peer reports 11322 W). This
   changes graph/records and site count, not mere pretty printing.
   Compare itself stays charged, 132510 W of the 149245 W bucket.
5. Agree the attribution is narrow: bridge body216 W but 216 paid
   caller W live in other buckets; peer nextIndex192 W extra. The
   all-tail call/removable unchanged reads envelope1647+7135=8782 W
   is not a promised net counted-loop gain (actual turn/index fees
   and control constraints unresolved).
6. Agree shape bucket includes mathematical work and structural
   access/conversion; peer 15128 W split and 21803 W wrapper overlap
   not rederived from unavailable graphs. Preserve original exclusive
   ledger, no adding overlapping secondary counts or deleting proofs.
7. Agree named field notation concerns fixed fields; peer 8460 W
   fixed vs15642 W computed residual get separate (not independently
   reclassified here), not a blanket dynamic price saving.
8. Agree corrections of names and dead definitions in peer patch;
   exact original graphs needed to rerun static classification,
   unavailable. Original STATIC metadata and report totals retained.
Other gaps (Boolean guard chain, signed carriers, divmod not counterfactual,
writer choices) worthwhile separate experiments, not evidence they
are best new primitives. No new feature adopted.

## Practical next choice

Improve shared E3 arithmetic with valid preconditions and source-level
authoring first. Revisit multiplication with wide-factor stratification
and stronger E3 baseline, retain cases where losing small products
would change exact price. Do not generalize a Pell-heavy panel or a
small-factor-only retained subset. Native simulator price vs physical
CPU/time/space and proof/compiled-observation correspondence independent.
