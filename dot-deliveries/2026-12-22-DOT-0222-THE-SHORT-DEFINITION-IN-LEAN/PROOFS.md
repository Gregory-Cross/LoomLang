# What can be proved from the draft

All proofs below are **paper INFERENCE** unless explicitly introduced as
candidate Lean terms in Core.lean. No formal proof was kernel checked.
The proposition names are statements, not axioms. No theorem closing an
uncompleted proof is postulated. Candidate lemmas may require elaboration
repairs when checked.

## Domain (formal admission remains OPEN)

A supplied start is finite; definition, site and parameter/binder
identities are resolved and unique in their scope. The entry has exactly
one parameter, every ordinary call has positive arity matching its resolved
target. Each definition has a finite, acyclic own expression-position tree
after expanding the legal repeated binary primitive child position; a call's
body belongs to another activation, not this tree. All required literals,
local binding origins, call targets, paths, frame choices and scheduled
sites are legitimate. The descriptor names the prior ordinary E3
trial with exactly the named covered operations; only these forms occur,
no use-once ownership, memo, rule selection or guarded checks. Values are
finite trees represented by canonical-name acyclic keys, with unique initial
names and content, seeded canonical zero according to the catalogue,
and empty/none admitted. The mathematical key DAG is supplied as a resolved
admission product. The independently established ground list and marker
are legitimate. Healthy logical publication; no host resource failure
except the explicit schedule marker.

arities is necessary, not sufficient; the remaining hypotheses are not
encoded as a single Lean predicate. A future admission theorem must state
and establish them before instantiating the whole-run propositions
ExactlyOne, NoOverspend and SufficientGrant. A control .outside means our
meta prerequisite failed; it is *not* a semantic refusal, and ExactlyOne
requires semanticFinal. Pre-entry is distinct from execution; no event
or projected sample there. preEntryView names exactly one ground or
a void diagnostic count, not the actual located wire report.

## P1. Exactly one record

**At most one.** next is a deterministic total *single transition* function:
all pattern matches are constructor disjoint; the conditional charge,
intern search, marker match, assignment check, ready vector, and continuation
decisions determine one result. The relation Runs offers halt only at a
terminal control and advance only when nonterminal. Suppose two Runs
derivations share initial machine. If one starts with halt the other cannot
advance; both terminate at that machine. Otherwise both apply the identical
next and then have a strictly shorter derivation. Induction on the first
derivation (generalising the other endpoint) gives equality of terminal
machines, hence of their log, terminal and projected record. Candidate
runs_unique states this for any supplied machine, even before admission
qualification. No determination of unique document or physical execution
is implied.

**Existence, non-outside under the listed hypotheses, paper only.**
Each well-formed activation traverses its own finite expanded tree in
written position order. Entry and call set the context only on paid Commit;
at most W0 positive-work events can commit, and therefore at most W0+1
activations exist. For a successful ordinary call the designated origin
of the returned value is its caller-site Commit, even though its body may
have later events; a let forwards the body origin. Every other successful
ordinary form emits its own fresh commit. Induct on successful child
subtraces: returned origin is a paid event not already assigned to any
inner call; a callee-body producer cannot stand in for the call's own
fresh event. Repeated written positions execute separately and give
different paid ordinals. Thus readyOrigins succeeds for any reached ready
call under these premises; on a before-quote marker assignment is absent.
All our stages, keys and bindings are defined under the hypotheses.
Acyclic finite tree between paid activations excludes an infinite silent
structural run. Width calculation and lookup are finite. Therefore a
valid entering start reaches exactly one semantic final state. Pre-entry
grounds take one deterministic terminal branch outside execution.

**Bound, not priced fuel.** Let M≥1 bound every own expanded position tree
as above. Per activation, each own node initiates evaluation at most once
per expanded position; count each parent-child edge once for return/fill.
Each let has at most two scope-frame returns, each call at most one ready
transition and one callee-return transformation. Each other compound has
at most one ready transition. A terminal cut suppresses pending work;
none of Q's bounded phase arithmetic introduces a machine transition.
The generous count 8M+4 per activation covers eval edges, return/fill,
ready, callee return and context entry. Initial machine, terminal entry
administration and final return are covered by extra 4. Thus
B = 4 + (W0+1)(8M+4) is an upper bound on the number of next calls in this
logical transition model. It is not a native time bound, or a physical
OCaml/C stack bound. Mutually recursive definitions still obey it because
each new activation requires a positive-work commit. This is the premise
that must be represented in Lean before asserting totality; we leave
that proof OPEN rather than inject a fabricated host exhaustion record.

runFor returns none only on inadequate metalevel bound. For every f≥B,
by induction on the finite transition sequence, it returns the unique
terminal machine; no call to the runner touches W/C or the event log
apart from executing next. This proves the bound costs no *logical* units
and is unobservable above sufficiency. A finite host may not execute even
this finite programme; that evidence is separate. Two other helper bounds
are also unpriced: bitsAux n+1 n terminates with true positive binary width,
since for n≥2 the quotient floor(n/2) is ≤ n−1, so at most n reductions;
for n=0 or1 its answer is 1, independent of larger meta fuel. Induction
gives bits(n)=1+bits(floor(n/2)) in the n≥2 case. expand uses |keys|+1
because a DAG path of child references in a finite store visits no key
twice; each recursion decreases the bound. It expands all written slots
including aliases; the number of expanded tree nodes can exceed |keys|.
Neither helper is an efficiency guarantee; no expansion is a charged event.

## P2. Neither work nor construction can overspend

Invariant I = (spent = the sum of event debits, remaining + spent = initial,
both componentwise natural; paid is the number of Commit rows).
At initialState this holds with zero log, zero spent. In pre-entry there
is no debit, in scope extensions and continuation moves there is no debit,
and read-only quote computations/visits do not modify the account.
publishStop sets post/cumulative from the current state; no commit added
unless a commit marker was reached after settleStage. On known tariff the
two deficits are exact natural positive differences; either nonzero
deficit exits before fullHold. On sized tariff, work shortage exits before
size, no hold; funded work hold and construction shortage records release,
does not settle. When affordable, fullHold does not represent a second
additive work fee: work-only and full hold are phases, full reservation
replaces prior. Scheduled hold stop publishes release/no debit.
Only settleStage calls settle; at that point affordability q≤remaining
has been independently established by the appropriate branch; interning
modifies keys/counter only. By Nat subtraction under the established
inequality, (remaining−q)+(spent+q)=remaining+spent. Appending exactly
one row with debit q and fresh ordinal preserves the other invariants.
On scheduled post-Commit marker the same already-settled row is recorded
through publishStop, not appended twice. All forms share Q. Structural
propagation introduces no later event. I gives nonnegative remaining
and spent≤initial in both axes, and the actual recorded debit sum agrees.

Candidate settle_w and settle_c are the algebraic local conservation step.
NoOverspend names the stronger whole-run property including consumed log
sum. Missing formal lemmas: next preserves Conserved from valid states,
priceEvent reaches settleStage only with affordability and a compatible
stage (sized natural effect, known exact quote), publishStop and sequencing
preserve log debit/paid count; induction over Runs. No formal theorem
of actual implementation memory or records emitted by two builds is proved.

## P3. Sufficient grant invariance

Returning run A, spent total qtot, same admitted start except another
grant K'≥qtot both axes, same descriptor/selection/schedule. With a fixed
committed prefix debit P, q at next paid event is fixed by same syntax and
already obtained content metadata, never by surplus credits. Since P+q≤qtot,
new remaining K'−P can afford the same request. The same natural arithmetic
size stage, access-obligation list, actual construction amount, full hold
and stage must be reached. In particular a previously successful formation
pays exactly the full price on the same intern hit, as the key map and
fresh counter are unaffected by grant. Name, origin, visit, activation,
assigned set, ordered frames, structure and effect remain identical.
A fixed marker cannot newly be reached on an identical prefix; A returns,
so there is no terminal marker on that path. Induct on the original
transition sequence and align every structural and event row. The content
and computed identity graph of the return are equal, paid count/spent
equal, row fields other than the remaining-balance entries equal. At each
pre/post/structural balance and the selected sample, K'−P and K−P differ
by exactly K'−K (as an integer pair; the formal cross-add equation avoids
negative amounts). Sample debit agrees. When selection was absent, all
runs return the same zero selected debit and their own final remaining.
Pre-entry environment/metadata is not allowed to change with a new grant
beyond validating the same admitted programme; other capacity bounds are
separate. This proves sufficient-returning invariance on the mathematical
model, not identical full bytes or identical linked-exact observation.
SufficientGrant names existence of a larger-funded run and SameReturningTrace,
whose stripBalances and balanceAlignment jointly retain row equality except
the appropriately shifted fields. Formal proof OPEN: synchronized step
lemma parameterized by the remaining successful trace, explicit admitted
start and deterministic intern/metadata invariants.

Two refutations of an unconditional reading:
1. E1: grant (1,0) spends one entry then work cut; (2,0) is more than spent
   but returns 1. A stopped baseline cannot use its paid sum as a sufficient
   grant threshold.
2. In FORM-TRIAL, tuple full-hold scheduled stop at (5,2) spends only (2,0)
   before it; (4,1) exceeds the committed paid prefix but cuts at the tuple
   before full hold. For interrupted baselines, include the reached
   reservation as a separate requirement. No monotonic equality of all
   records is claimed on arbitrary stops.

## Proof status

Lean NOT RUN. There are six candidate Lean lemma bodies: two payment
equations, unique terminal from Runs, two definitional inspection
lemmas (let_install, last_field), and runner-soundness. Everything beyond
those candidates is proved as the explicitly scoped paper reasoning
above or marked OPEN. Formalization of admission, seed construction,
actual access/read witnesses, exact descriptors/located report codec,
resource qualification and matching the Lean draft with the existing
reference/compiled implementation remains separate.
