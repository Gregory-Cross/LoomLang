# Method, proof obligations and standing

**SOURCE · The named input.** The comparison subject is the clock arm of card 0178 at
`d1988b927ddc3df83162f4247eb0c2347f87bcfe`, in
`dot-deliveries/2026-12-21-DOT-0178-ONE-PROGRAM-ANY-SIZE/` (below, **0178**).
`0178/PANEL.json` identifies the actual clock values, phase metrics and historical
exact-grant observations. `0178/RANK-ALTERNATIVES.json` and
`0178/cross/AUDIT-0178-RANK-REPLAY.txt` give the previous direct (k=1,2) review
and its scope. The source pages at the new named pin
`e16ecadc9603b60efedd6017fb4caf82bba72dd3` are the listed
`reference/ocaml/PROGRAM-INPUT.md` and `docs/spec/evaluator/` pages.
The exact original `PROFILE.md` is kept unchanged because the small written
subjects bind its SHA-256. It calls itself a **paper** A3b reading; it is not an
installed descriptor or reader. In particular, the installed A3a written
`case_of` row is a pre-entry refusal under `PROGRAM-INPUT.md`, E3.
The scope throughout is only three offered natural values (4,6,8).

## What is being counted

**SOURCE / INFERENCE.** The tariff is `PROFILE.md`, not an elapsed-time model.
`PROGRAM-INPUT.md`, **Prices and checks**, `TUPLE.md`, **Transition**, and
`CASE.md`, **Case contribution one**, set the per-formation charges. Every
tuple or case pays at its full quoted price on a content hit. Let and case
analysis have no paid events of their own, but give distinct structural
records (`LET.md`, **Transition**; `ANALYSIS.md`, **Transition**). Each
ordinary positive-arity call costs ((1,0)) after separately obtained, ordered
arguments, uses globally distinct earlier supplying Commits, and gets a fresh
modeled activation even when reusing its frame (`CALL.md`, **Prepayment
check**, especially lines 27–33; paper profile). A returning call supplies its
caller-site Commit. A selected Commit or end-of-run default is sampled as in
`LINKED-EXACT.md`; the first allowance refusal leaves the committed prefix.

**INFERENCE · Measurement.** `paper_meter.py` and `paper_measure.py` count paid
steps and total logical W/C exactly under those rules for these modeled runs.
Each logical event or structural row of this author encoding counts once;
its compact ASCII JSON plus newline is hashed and its byte length is added
to the corresponding count without writing the stream. This is not a count
of installed private rows or a memory measurement. At permissive grants,
the longer printed balances change those byte counts but not the paid steps.
The phase boundary includes descendants of the outer call, but not the
outer argument/quote itself; `matrix` setup outside that call is counted in
`entry-and-outer-work`. The same Python clock, memory ceiling and
interpretation apply across the declared panel; noisy elapsed time is
supplementary. `Let-only` is an explicitly counterfactual evaluator: the
body of a let transmits tail position, a case branch does not. The paper
control transmits it through the selected branch as well; only that direct
self-call can reuse a frame.

## Group cost and frame bound

**INFERENCE.** Let (m=3,15,105) be the number of pairings at (t=4,6,8).
The generated full matrix has one bit for each ordered pair of those
matchings; original row folds and direct groups have the same mathematical
XOR. In the dense direct arm `group`, after the pivot position has
been consumed the suffix length is at most (m-1). Each full group builds
(k) bits in order and recurses on the suffix as an argument to a
constructor. It keeps its caller frame open. A partial group builds only its
remaining bits and does not recurse again. A full group ending exactly on
the last bit still makes the nil-base call. The depth of the XOR chain,
including its initial frame, is therefore
(1+\lfloor L/k\rfloor) for (L) remaining cells. The covering bound for
these three completed dense starts is `max(5, 3 + floor((m-1)/k))`: the two
enclosing frames are `main` and `eliminate`; the original generator and
matrix prefix are unchanged from the five-frame desk control. The first
column has more than one 1 (row weight 2, 8 or 48), so the maximum XOR suffix
(L=m-1) is reached. `GROUPS.json` checks that expression for every
returned grouped row. The H8 (k=1) bound gives 107 without a frame cap; the
actual capped run reaches 64 and does **not** return a rank. The bound is
not an argument about native control-stack bytes. It is not used as
an equality for the later sparse or symmetry code shapes.

**INFERENCE · Source-size tradeoff.** Larger written groups trade more
resolved sites and JSON bytes for fewer reached quotient calls at a fixed
row length; construction does not fall merely by increasing (k) in the
dense direct arm. The row remains a persistent explicitly formed sequence
and tuple/case charges still apply. The let-only counterexample makes
branch-tail preservation an implementation obligation, not a tuning
preference. No row mask is hidden in the natural pool.

## Two rank attempts and a separate matrix attempt

**PROPOSED / INFERENCE · `skinny`.** The existing dense direct-group body
never reads its old output-accumulator parameter; it only forwarded it to
itself or passed it unused. Remove that ordered parameter and the matching
argument (including its paid nil creation on entry), everywhere. Induction
on suffix length shows the remaining arguments choose identical branches
and construct the same row. Paid work and witnesses are recomputed, not
assumed identical. This changes the run even when it does not change the
returned values.

**PROPOSED / INFERENCE · `trim`.** Interpret an early list end as an
all-zero remaining suffix in the current coordinates, not as a shifted
row. Build the XOR head on observed heads. If both tagged tails exist,
proceed cellwise; if either tail is exhausted, reuse the other tagged
sequence for the suffix. When building back, a zero followed by nil may
be dropped; a zero before a nonempty tail is a real position, not dropped.
Leaving explicit trailing zeros is also correct. These cases prove
pointwise equality by induction on the jointly represented length. An
all-zero nil row can occur before another nonzero row, so elimination
skips that one rather than returning global completion. In the compact
arm it avoids queuing such a nil result for the next column. Keeping the
pivot and XOR-elimination logic the same makes every omitted row a zero
vector and leaves the rank unchanged. The full compatibility matrix at the
phase boundary is **not** trimmed.

**INFERENCE · Draft failure and targeted check.** In the first trim
draft, the left-more/right-ended branch returned the raw `(head,tail)`
payload, not the left tagged sequence. The measured ranks/tables alone
could miss it. The `left-longer` fixture replays the corrected branch
and the `bad-left-tail-shape` fixture reconstructs that one defect on
the same inputs. `TRIM-REPLAY.json` is the corrected evidence.
`ALTERNATIVES.json` keeps the old trim/trim-sym rows for audit; they are
**rejected draft data** and not supported attempts. The skinny and sym
rows did not invoke that branch.

**PROPOSED / INFERENCE · `sym`.** The union of two matchings does not depend
on their order. A diagonal union at any of these (t\ge4) is a disjoint
union of two-edge components, so its bit is zero. For ordered pairings
(p_0,\ldots,p_{m-1}), compute each (i<j) bit once with the existing
paired-hop clock. Before processing row (i), keep for every future row (j)
the reversed prefix ((H_{j,i-1},\ldots,H_{j,0})). Prepend the new bit
to the appropriate future prefix as well as to row (i); restore the
order of the list of future prefixes before moving the outer index.
With diagonal zero inserted, the resulting current row is
((H_{i,m-1},\ldots,H_{i,0})). Prepending finished rows preserves the
historical reversal of both axes. This induction supplies all (m^2)
written entries; relying on a rank alone would not test it. The pass
adds list formation to save replaying walks, so its C can rise.

**PROPOSED / INFERENCE · `compact-trim`.** Combine symmetry and the fixed
sparse suffix rule, with a factored bit-and-tail constructor `emit`.
Specialize the finite written subject to the offered (t=8): the
already-resolved clock representation is selected, and its dormant slow
paths and unused transport parameters need not appear. The row-prefix
list always has exactly one element per remaining matching by the same
induction, so the specialised defensive lower-list fallback is unreachable
on the offered start. Shorten occurrence and eligible definition/parameter
labels by injective ordered renaming; the selected sites and scoped
references follow their own maps. `selected.py` independently
normalizes all graph targets to written positions and verifies agreement
before making an exact H8 document. The renaming changes trace strings,
not lexical binding or measured work. The small exact H4/H6 subjects are
not renamed or refactored. The recommended `sym-special` is a
shorter, nonsparse alternative at the same k=2. It changes neither the
dense row coordinates nor the standard elimination invariant.

**INFERENCE · Explicit rejection.** No termination rule is licensed by
arriving at a numerically expected rank. The adopted early decisions are
only on proved zero suffixes/rows; they explore no new rank algorithm.

## Independent finite values and controls

**INFERENCE.** `verify_values.py` does not call the fixture generator or
author meter. It constructs its labelled pairings by permutations,
deduplicates canonical sorted edge sets, and colors union components,
counting both prescribed copies of a shared edge. In this 2-regular union,
connected is exactly a single alternating component using every vertex.
It independently compares every entry of the captured matrix on its own
two labelled axes. The explicit set of at most 256 row combinations
gives independent ranks; any size above that hard cap stops the finite
checker. Exact H4/H6 preserve the 0178 program bytes and the named author
record digest. New exact H8 ships its own fresh records and bindings.

**INFERENCE.** In `probe_groups.py`, positive/negative diagnostics observe
the entire local XOR output via a prefixed-one binary encoding; thus even
a written leading zero has a visible position. A length-three row at
(k=2) uses one full group and a genuine one-cell last group. The
controls test dropping or repeating that last group and the changed
(1\oplus1) cell; they do not claim the final matrix rank would
detect all three. The same local checks are run on the preferred dense
shape. Separately, the full-program one-short controls change only W or
only C by one and must stop rather than emit a successful natural result.
Every named run here uses finite modeled
limits. Nothing runs a native reader, native compiler, installed A3b
descriptor, general solver, or width outside (4,6,8).
