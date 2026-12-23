# Independent simulated proof reader, first result (source-only)

Before opening patches I wrote PRE.md and froze its digest; it describes
the claim I would require (domain, existence, uniqueness, result, grants,
shortage, divergence). Used only card and SHA-verified bound Lean base
modules and peer patches. No author delivery, no peer OWN-WORDS or
review narrative read. No Lean kernel run, build, fault planting or
trust/axiom inspection (NOT RUN). This is independent paper reasoning,
not human proof review or a claim of checked compilation.

## Exact theorem available from bound patch (SOURCE)

lean-text.patch adds in Refused.lean:

  Behaves P σ x e p := ∀ k, ∃ o, Runs P σ x k o ∧
    (∀ o', Runs P σ x k o' → o' = o) ∧
    (p ≤ k → o.result = e ∧ total o.trace = p ∧ k = p + o.bal) ∧
    (¬ p ≤ k → ∃ r, o.result = .cut r ∧
      ((r.axis = .work ∧ k.W < p.W) ∨
       (r.axis = .construction ∧ k.C < p.C))).

Here x is a resolved model Value, k=(W,C) is a pair of finite natural
allowances, ≤ is componentwise, p is the proposed exact price, and σ
is one fixed optional interrupt marker, not a quantification over physical
machine schedules. Outcome has End, remaining pair and list of committed
events (latest first). Runs is finite reachability from the start to a stop;
base Run.lean 320–332. The statement says exactly one such outcome exists
for every pair k. If sufficient in both components, the end e is
obtained and total charges exactly p, leaving k-p componentwise (equation
avoids truncated subtraction ambiguity). If insufficient in either
component, actual run ends in an allowance cut, naming a component
that is deficient relative to full price. One short axis with other
ample forces correct axis; both short does not prescribe which axis
this definition must choose. No condition limiting k to previously
sampled, generous or known sufficient grants.

Rules.lean additions specialize the claim: Returns P x v p is
Behaves P none x (.returned v) p, with schedule none. Theorem
program_returns_whole imports the exact prior result program_returns
from proved Computes of a particular plain entry, then applies
behaves_of_price. A successful body computation at per-body pair p
gives program Returns with entry charged (1,0) once, not second entry
fee at body. Similarly program_fails_whole uses .failed f args.
This is not a statement about all possible End being valid answers.

## In my own words: what a strengthened program theorem would mean

For each permitted mathematical argument in the theorem, first resolve
the particular input value x and the stated expected return v(x), exact
two-component price p(x), and program P. Under no scheduled interruption:
for any work/construction grant supplied to this resolved Lean run,
there is one and only one finite terminal outcome. If both allowances
are at least the stated price, the outcome is precisely v(x), the
trace's committed charges total that price, and the unused allowances
are the respective differences. Otherwise the outcome is not a
mathematical answer, but an allowance refusal; it identifies an axis
short relative to the exact price. Grant exactly p is allowed and
necessarily yields v(x) with both balances zero. Thus no existential
vacuity about successful terminating runs and no condition that only
the grants the author chose are considered.

For illustration from the bound base, Sum.correct (Programs/Sum.lean
53–56) quantifies every natural n, x=.nat n, v=.nat(sumTo n),
p=entryQuote.price+price n. sumTo n is 0+1+...+n, with proved
two_sumTo n identity 2*sumTo n=n(n+1). Applying the patch's
returns_of_price to Sum.correct n would immediately yield the
Returns statement above. For n=0 the program still must pay entry,
comparison/reads and base literal; it is not a free empty result.
This is a concrete independent corollary, not an assertion that this
is the missing peer theorem consumer.

Scope blocker: proved-general.patch is a diff against
cloud-deliveries/2026-12-23-program-proved-in-lean/lean/Proved/General.lean
(the exact preimage or the files containing the two named result theorems
were not among the card's bound file list). This patch deletes duplicated
general helpers in that file, retains shared compare/digit sum helpers,
and imports Rules. It does not itself give the two individual result
statements. Parent confirms General/Parity/TupleSum exact files are
unbound. Actual first theorem NOT AVAILABLE: I cannot state its exact
quantified argument domain, price, or check consumer files typecheck
unchanged from these bytes alone. Do not equate the Sum example or a
generic corollary with a verified exact missing result.
The bound base also has analogous old Gcd.correct and Search.correct;
their admitted input shapes differ.

## Old vs new, precise strengthening (INFERENCE)

The old base program_returns conclusion already has Price (existence of
a finished run at exact total) and an implication for all Runs with
grant covering the price (correct return and total). Price is not just
a numerical prediction: Allowance.lean 276 existentially binds k,o
with Runs and End.finished true and trace total p. Base
run_exactly_one (Total.lean 245) already proves existence/uniqueness for
each finite k, finishes_iff_covers already connects covering grant to
finished existence and account gives spent + left. price_independent
(Allowance.lean 169) proves identical end AND trace for finished runs.
So new Behaves is not entirely new mathematical content: it packages
existing lemmas and additional short-grant cut and deficient-axis
consequences into a single stronger-looking user contract. The explicit
cut equivalence excludes alternatives (e.g. a malformed stop or
interruption) for any grant of a program with a Price in the fixed
schedule, and short-axis proof must be supplied. A generic theorem
behaves_of_finished obtains a Price from an actual returned or
unmatched-call failure run, then lifts to all grants. It doesn't
create that successful/failure witness from a cut or interruption.

## Limits a visitor might miss

* Admission: Behaves itself never mentions Program.admitted, Value.ok,
  Program.screened, scheduleOk, profile or a reader start. Admission.lean
  198 Program.enters checks admitted, input choice correctness, screen,
  schedule. A raw Runs relation does not call these before the entry
  event. To say all legal source starts of a particular program obey it,
  separately bind reader correspondence and exact admission facts for
  the domain (e.g. natural Value.ok always true; Sum.admitted is a separate
  theorem as text, not executed here). No claim about excluded/malformed
  documents, emitted pre-entry report bytes or arbitrary textual input.
* End may be returned, failed (unmatched-rule failure including definition
  and ordered args), cut, interrupted or malformed (Run.lean 120–132).
  End.finished true only for returned or failed. Raw Behaves does NOT
  require e.finished. Price and the generic constructors that use it do;
  Returns fixes returned and simple no-marker schedule. End equality is
  not explicit exact public JSON byte serialization or a proof of
  compiled agreement. Per-grant uniqueness applies to abstract Outcome;
  across sufficient grants only total and end explicit in Behaves itself,
  equal trace additionally follows from price_independent if finished.
* A finite allowance can cut, so run_exactly_one is finite-run existence,
  not proof that a recursive program terminates with unlimited resources.
  An always-cut program has no finite Price for successful termination.
  runFor n is a different bounded step-counter simulation: none
  means no terminal found within n, not semantic shortage, failure or
  divergence. runFor_ends proves any some is an actual Ends derivation.
  not_returns_of_cut refutes a candidate price only when computed cut
  occurs with a grant covering that candidate; a cut below the proposed
  threshold does not refute. One cut at one grant cannot prove
  unbounded divergence. A nontermination claim would quantify
  all finite grants (or supply separate unmetered divergence evidence).
* Neither storage/delivery failures nor operating-system time/memory
  bounds are represented (Run.lean End comments). No wall-time
  guarantee. The theorem is about Lean model runs, not the OCaml
  reader, compiler or machine process without explicit correspondence.

## Three paper counter-controls to the raw definition (PROPOSED checks)

1. P with absent entry (defs=[]). No schedule, any x. Under work<1,
   entry quote refuses work; with work≥1, entry pays (1,0) then
   transfer fails to find a definition and halts .malformed (Run.lean
   plan 220–260). Hence raw Behaves P none x .malformed (1,0) is true
   by inspection, though P is not admitted and no math answer exists.
   This does not imply Price, because e.finished is false. The theorem
   Behaves.price correctly asks hf : e.finished=true (the default tactic
   rfl isn't a proof for arbitrary e).
2. Any wrong program with a schedule hitting its entry at visit 1,
   beforeQuote. pay tests this marker before affordability (295–310).
   For all grants, same .interrupted with outstanding zero, no charge,
   balance all k. Raw Behaves can hold with p=(0,0), e interrupted;
   again not Price/Returns. Thus the informal "whole behaviour" should
   not be misread as every Behaves claim being a terminating-price
   theorem. Could rename the broad predicate or require a separate
   FinishedBehaves wrapper.
3. An admitted plain unary function that always returns pooled natural
   0 regardless of a nonzero input. No marker. Its entry/read charge
   p=(2,0); if short work cut, if covered returns zero. It satisfies
   Returns with its actual constant result but cannot satisfy Returns
   with e.g. sumTo(2)=3 on x=2: at grant p either claimed value would
   have to equal the unique actual .returned 0. It is not a logical
   weakness that a program doing the wrong mathematics can satisfy a
   truthful theorem about what it actually does. The separate
   mathematical v(x) in a program-specific result carries the task.

These are direct symbolic controls, not executed Lean proof plants.
Recommend document e.finished distinction explicitly or expose a
finished-only wrapper for visitor-facing theorem claims. Preserve raw
Behaves for a general incomplete-outcome contract if intentionally useful.

## Attribution supplement after independent analysis freeze

Parent permitted reading bound OWN-WORDS.md now; its exact digest
ddb4534506a170f5e9ab635cb16518663638e7a1adc4f48acd0f3f4835e95806
matched. This is a peer's report based on the absent PAGE.md, NOT the
missing Lean consumer Parity.lean. It identifies first program as parity
by repeated subtraction of 2, with natural n result n mod 2, and a
closed-form W/C invoice. I can interpret that claimed theorem while
still not claiming to have seen its exact Lean premises.

In own words: with each natural n, let m be number of times subtracting
2 from n until it is a single bit (0 or 1). The claimed exact-meter
return for the resolved parity program should deliver 0 for even n and
1 for odd n, with the same recursively determined price for either
n=2m or n=2m+1. No allowance premise for the whole Returns statement:
if either grant axis is below the price, the model yields a cut on a
deficient axis, not a parity value. Covering the exact price returns
the parity and leaves the surplus. It also reportedly has a separate
wrong-kind input result none, at (6,0). That does not mean arbitrary
malformed source documents are admitted or pre-entry refusal is a
none return. Exact theorem, actual premises (e.g. any separate
admission/shape facts) and its compilation remain NOT AVAILABLE/NOT RUN.

Hand arithmetic consistency check of reported prices, independent of
a Lean proof: assume the parity graph is exactly this skeleton:
entry compare(n,1); less returns literal0, equal returns literal1,
greater tail calls itself on sub(n,2). This agrees with the abstract
reported program but not necessarily graph node identities of the unseen
consumer. On n=0 or1 widths1,1, compare work24/construction2 (pw=4),
two paid reads, paid result literal and entry, total (28,2).
For n=2j or2j+1 with j≥1 let a=bits(j)+1=bits(n)≥2.
Compare to1 different-width quote a+5+4 bits(2a+6); two reads make
a+7+4 bits(2a+6). Subtract2 quote 4a+4+4 bits(2a+8), two reads and
ordinary call make 4a+7+4 bits(2a+8). Thus each recursive round adds
5a+14+4 bits(2a+6)+4 bits(2a+8) W. Sum j=1..m plus base 28.
For construction: compare builds2 each recursive round, subtraction
builds bits(n−2); j=1 result 0/1 width1, j≥2 width bits(j−1)+1.
Hence C=3m+2+Σ_{j=1..m−1}bits(j) for m≥1. With L=bits(m), count
integers at each shorter width in blocks, so the digit sum is
m*L−2^L+1; C=m*L+3m+3−2^L. This matches the reported formula.
For m=0 use base C=2. Sample n=2 or3: m=1, a=2, recursive work56
and total W84; C5. For n=4 or5: m=2, a2=3 so next round adds61,
total W145; C=2*2+6+3−4=9. (Base + one additional round C=5,
then compare2+sub2=9.) This checks the price formula conditionally
on the skeleton and E3 price semantics, not the missing Lean proof.
For non-natural input of h=1, comparison wrong-kind has work3 and
construction0, operand reads2 + entry1 gives6; order analysis of
the returned option.none structurally yields none (base Run.lean
analyse 203–214, Price.lean compare wrong-kind route). This matches
the claimed (6,0), for such resolved model values. It says nothing
about validity of arbitrary choice tags under admission.

The initial independent explanation and its generic counter-controls
are unchanged and frozen separately in PRE-PEER-SUMMARY.md. This
supplement uses the attributed peer synopsis only after deriving the
generic theorem's meaning; no exact Parity or TupleSum Lean content
was invented or verified.
