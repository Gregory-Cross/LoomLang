# 0222 — The short definition written in Lean 4

**NOT RUN · PARTIAL.** No Lean executable was on the cloud PATH. This is a
core-only Lean 4 *source draft*, with six candidate lemma proofs, three
whole-run propositions and ten complete predicted logical records. It has
not been parsed, elaborated, compiled, reduced or checked by Lean. The
independent desk schedules contain 35 logical lines; their exact debit
conservation and nine independent numerical/record assertions passed in a
new Python script, not a Lean evaluator run. No actual Loom evaluator,
native compiler or E3 capture was used.

**Recommendation (PROPOSED):** use Lean for an explicitly scoped and
reviewable metatheory of the numbered mathematical rules, first proving
the payment kernel and the relation between the mathematical evaluation
and an executable transition model. Do not replace the short mathematical
page by this entire executable listing. It is 680 physical lines up to the
last form/codec boundary versus 34 physical (134 wrapped) on the prior
page and 249 Python lines. The extra types make arity, identity, ordering,
paid-origin and cut obligations much harder to accidentally forget, but
the representation scaffolding obscures the ten elementary evaluation
clauses. A compact relational specification plus a separate verified
translation to this kind of machine is more readable. Require an actual
Lean parse and proof run, independent source derivation, admission-domain
proof and trace comparison before adopting any text as defining authority.

## 1. Bound scope and method

SOURCE: technical public pin **1ed640407fbb42eec97961bb06c82008104670e8**,
and the 13 listed public author artifacts of 0207 at
**8e5e881fdf7f7456d0b32d7c6c3db67124ef81bb**. The 20 technical and 13 prior
blob digests match the sealed lists. Root verified each local input on the
owner's read-only machine, then acquired the two exact public commits in
a separate bare scratch copy. Each public file's SHA-256 was checked again
after extraction at its own pin. I independently rechecked all 33 hashes
before use and again at packaging. INPUT_BINDINGS.json has its commit per
file. The prior Python is a read-only description and line-count baseline;
it was never executed or imported. No unlisted project input or native
toolchain, no installation, no code changes outside this delivery.

The supplied prior 0207 definition is restricted to a resolved entering
start or independently established pre-entry ground list. It excludes new
case formation, match, labelled analysis, guarded calls, memo calls,
use-once values and physical tail-jump replacement. The Lean draft covers
the same elementary fragment: entry, literal, local, let, ordered args,
positive-arity call, tuple, get, length, truncated subtraction and
addition, with admitted opaque choice values and wrong-kind none. It does
not silently add the advanced forms of 0221. All arithmetic and counters
are mathematical Nat. External input, choice identity and ordinary key
resolution are premises, not code able to decode or validate a raw
document. This is not a replacement for the earlier typed-reader or E3
delivery work.

### Amended sentence (exact owner card direction, PROPOSED text of this trial)

0207 DEFINITION-CORRECTED.md R3 originally reads:
"A resolved definition maps its ordered parameters and finite rooted
occurrence tree to a root expression." Add immediately after it:
**The entry takes one parameter, and each call has as many arguments as
its target has parameters.** Preserve R4's positive-arity condition.

This is source-grounded, not a new price policy: E3 EDITION.md L15 binds
resolved scope/tree/positive matching call arity; PROGRAM-INPUT.md L56
tests each call's target/parameter length and binds literal and local
names; CALL.md L3 says the unmarked call keeps declared arity, L11 uses
the ordered vector of k parameters; ENTRY.md L3,7–13 describes a unary
entry. Core.lean arities (L98–109) checks the entry and every listed call
before passing to initialMachine, and call/entry check arity again in
their own clause. Equal-valued parameters still occupy every separate
written position. The malformed cases are meta outside, not a guessed
semantic stop. The rest of 0207's admitted-domain contract is not an
executable checker here.

## 2. Choice of form

FORM-TRIAL.md gives the direct compositional evaluation function and
the transition relation on the same funded and stopped let/tuple case.
A direct recursive evaluator in Lean has to solve termination through
recursive named calls and mutual list/tree traversal. Choosing the
explicit continuation machine makes one transition computationally
total without smuggling in a physical metering cap. Runs is the graph of
that total function with a distinct terminal constructor; runFor is
only bounded finite iteration at the metalevel. Reduction lemmas
let_install and last_field make the first binding and last collected
argument explicit. A paper proof identifies the let's function
composition with push/pop and forwarding in this machine. Another proves
runner-soundness and the converse with a sufficient transition count.
They are not installed or checked theorems. PROOFS.md supplies a generous
bound 4+(W0+1)(8M+4) on steps in this model, where M bounds each finite
own expanded position tree (excluding callee bodies). Sufficient extra
metalevel fuel cannot alter a stored observation or debit. The typed
admission predicate required to state the formal totality theorem is
still OPEN.

## 3. Rule and source correspondence

SOURCE citations refer only to the sealed pages. E3 = compiler/m2/editions/
E3/EDITION.md; PI = reference/ocaml/PROGRAM-INPUT.md; other evaluator
basenames under docs/spec/evaluator/. D/REF labels inside the quoted
pages remain opaque, not new input permission. Use the numbered 0207
rule IDs as stable anchors; Core.lean repeats those IDs in comments and
gives one entry point per syntax form with shared helper declarations.
The following spans include type/helpers needed by that rule group.

|Prior rule|Source / standing|Lean text lines, meaning|
|---|---|---|
|1–3 sorts, names, resolved syntax|0207 R1–3, E3 L13–15,59; PI L56|11–54: names are a disjoint union, keys exact naturals/slot-name vectors/tag+payload; definition table; paired naturals. No duplicate-content premise bypass.|
|4–5 start and admission|E3 L9–15,75–77; ENTRY 15; PI L56; 0207 R4–5|55–109,269–273: start includes descriptor/context/selection/hook/ground list, unary and positive matching arity. Resolved premise only, independently established grounds; no byte reader.|
|6–7 state, pool|E3 L59,65; 0207 R6–7; STORE-IDENTITY and OWNERSHIP scope as qualified in prior text|110–253: explicit obtained origin, contexts, pending frames, quote/stop rows, store, accounted pair, fresh counter; admitted seeded store, exact-key lookup/insert on paid miss only.|
|8–9 result, visit, Quote entry|ARGS L3–13; E3 L25,65,67; prior R8–9|254–293: final controls and frame snapshots; run-wide per-site visit, selection vs schedule, actual earlier paid-origin assignment. Before-quote marker assigns nothing.|
|10–12 phased payment/record|E3 L51,53,55; ADD L7–11; SUB L11–39; prior R10–12|294–419: known quote, widths and symbolic evidence, work-only sizing, exact construction refusal, full hold, stage/commit or marker releases, one common accounting update, sample on commit.|
|13 entry|ENTRY L7–18; E3 L46|420–441: bind input once, quote 1/0, no second fee; no body on refusal.|
|14 literal/local|LITERAL L13–19, LOCAL L7–19; E3 L39–40|442–457: resolved source label/binder and pooled reference, 1/0 per reach.|
|15 arguments/call|CALL L9–33; ARGS L3–13; E3 L26,65,69–71|458–483; returnTo L487–504: separate reaches left to right, full assignment before paid transfer; new callee activation, return with caller-site ordinal.|
|16 let|LET L5–13; E3 L38,67|484–505: extension in same activation and scope restored, no priced event.|
|17 tuples|TUPLE L9–21; E3 L19,47,49,59|506–522: h(width) or 1, repeated positions counted, exact quote, full formation even if hit.|
|18 get|GET L19–44; E3 L33–35,51|523–539 (includes indexed select helper at 518–522): quote common amount, position check and slot under funded stage, wrong kinds none.|
|19 length|LENGTH L11–38; E3 L36–37|540–549: header-known size, wrong-kind none.|
|20–21 natural arithmetic|ADD L7–11; SUB L11–39; E3 L23,44,53|550–578: header-based work, possible width image, funded exact size, no overspend, truncated result.|
|22 wrong kinds + dispatch|WRONG-KIND L3–14; E3 L24,45,49|579–628: no natural arithmetic emission on wrong types, next matches each syntax constructor.|
|23 observation|PI L87; OUTCOME L32–48,67–84; E3 L116,124,128|629–679: logical DAG expansion, ordinary cause/axis/value and linked sample. Correctly distinguishes pre-entry from execution projection.|
|24 byte encoding|E3 L110,116,124,128; prior R24|680: codec expressly OPEN, Lean Repr is not E3 canonical output.|

The implementation-independent rank/interning operation is more elementary
with a graph key than a recursive Value equality procedure; under seeded
canonical children, two keys are equal precisely when their finite
contents are equal. Parents refer only to earlier available names, so
formation of a fresh key preserves an acyclic expansion graph. In
0207 Python the value trees expand directly. Here output projection
expands the same admitted store into logical Val. It costs nothing in the
mathematical metering, but could cost considerable host storage; a bound
on expansion is not a native proof.

### CHOSEN representation distinctions and outstanding formal obligations

- 0207 R5–7 placed admission outside the evaluator. Here prior seed
  construction and ground discovery are proof premises as well. start.seeds
  is a list of resolved canonical keys, not arbitrary raw pool entries;
  empty and none names reference the independently admitted seeds. Zero
  canonicalization is an admission responsibility; with no seed, first
  computed zero gets formed.1. Lean admission formalization OPEN.
- Row.access is a sequence of *logical* phase obligations, not evidence
  that implementation data was untouched. Mathematical operations on
  exact natural contents do not constitute a physical header/digit trace.
  For get a delayed stage/access computation avoids recording a slot
  before held selection. For sized arithmetic, a successful read-only
  mathematical size computation gives exact width, not a native scan
  certificate. Physical reservations, record delivery/cancellation, actual
  machine accesses and resource ceilings remain outside.
- The draft intentionally preserves 0207 R7's CHOSEN entry activation 1
  and R10–12's normalized phase list (including ConstructionCheck on funded
  arithmetic); the reviews reported differences from actual reference
  records, including no activation on entry and recording the construction
  check only when refusing. These are **not** asserted equivalent to
  reference wire bytes. This replacement card asks 0207 plus the arity
  sentence, not to choose the later record normalization silently. A
  separately agreed transport/observation codec must reconcile the two
  before comparison. For example, entry-only funded prefix followed by
  a local work cut is already enough to expose entry activation in a
  private record, without changing the public result. Likewise a returning
  add distinguishes the hypothetical presence/absence of successful
  ConstructionCheck. The get of E5 records headers/index-check/slot;
  missing explicit reference position fields remain a codec/access-evidence
  gap, not a change of result.
- 0207 represents names with arrays, while this text uses VName variants
  and resolved bindings directly; its Row.effect explicitly includes
  selected name or formed Key, with resultName additionally carried on a
  paid read. This is redundant logical data, not a new observed field.
  Its PendingPosition arguments carry natural indices; no strings are
  used to choose identities. The prior normalized nested vectors become
  typed lists. Pair is {W,C}, Request holds optional construction, and
  Evidence stores endpoints of possible widths/deficits, shape, term and
  operands; absence of Size in fragments means the size pass was not
  reached. Empty later-readable state is represented by empty list,
  equivalent as an empty state, not the same JSON spelling as {}.
- For a ready call, before-quote marker takes priority and no origin is
  assigned; E3 L65 names this explicitly, and prior Python L100–104 took
  that branch before assignment. The earlier prose placed ready-call
  responsibility next to quote; we preserve the executable prior meaning
  and its source. This is a chosen resolution of wording, not a changed
  permission to evaluate calls. Entry marker phase precedes any binding.
- Terminal records distinguish returned, cut, pre-entry and outer
  meta outside. A pre-entry ground is supplied as a string, a multiple
  diagnostic is an exact count; actual cause/locus/mode/report JSON,
  descriptor digests and recorded samples are not established by this
  type. Meta outside is never accepted as a Loom semantic record. No form
  of actual tool-error formatting or earlier refusal priority is claimed.
- Finite host bound, exact byte codec, actual origin authority/cleanup
  and machine-specific capacity (finite work, stack, copied bytes,
  immutable logical backing) are OPEN. These are not filled in by a
  Lean proof of the arithmetic debit or determinism. No source
  code compilation is asserted.

## 4. Ten examples and complete logical records

The final namespace in Core.lean L801–860 names these ten resolved programs
and a function returning their logical log, terminal, spent, remaining and
ordinary/linked projection. Its final comment contains **the entire
predicted record for each** in compact JSON notation, all 35 logical
lines. PREDICTED-RECORDS.json is the identical readable pretty form.
These are predictions by hand, then expanded by desk_records.py, not
actual Lean/Repr/JSON wire output. A later reviewer can uncomment the
stated #eval exampleRecords invocation and compare a separately specified
representation conversion, rather than accept similarity of final totals.

|ID|Programme and grant (W,C)|Whole log length|Spent|Remaining|Outcome, chosen paid ordinal/sample|
|---|---|---:|---|---|---|
|E1|top(p)=local p, p=1; (1,0)|2|(1,0)|(0,0)|work cut at local, sample 0/0; entry paid|
|E2|literal 3; (2,0)|2|(2,0)|(0,0)|3, origin 2; selected debit (1,0)|
|E3|let l=local p in f(local l), f(q)=local q, p=1; (5,0)|6|(5,0)|(0,0)|1, call origin 4 not callee origin 5; selected call leaves (1,0)|
|E4|tuple(lit 1, lit 1), admitted T=(1,1) offered; (8,3)|4|(8,3)|(0,0)|T hit but full (5,3), origin 4|
|E5|get(local p, literal 0), p=(1,3); (6,0)|4|(6,0)|(0,0)|1 at ordinal 4, (3,0); index/slot|
|E6|length(local p), p=(1,3); (5,0)|3|(2,0)|(3,0)|construction cut, request (3,2), deficits (0,2), no hold|
|E7|add(lit 1 at same site twice), (27,2)|4|(27,2)|(0,0)|2, fresh formed.1; q (24,2); visits 1/2|
|E8|sub(lit 1 at same site twice), (26,1)|4|(26,1)|(0,0)|0, fresh formed.1 without seed; q (23,1)|
|E9|add(local tuple, lit 1), p=(1,3); (6,0)|4|(6,0)|(0,0)|admitted none, q (3,0), no size stage|
|E10|empty tuple with marker at commit; (2,1)|2|(2,1)|(0,0)|host cause ordinary-stop, paid hit, selected (1,1), outstanding zero|

Calculation example: E7 uses a=b=m=1, p=bits(8)=4. Add works at
1+1+3(2)+4(4)=24; result bit width 2. Entry and two literal reads cost
3. E8 same widths: 1+1+1+4(4)+2(2)=23; result 0 width 1. E4 two
contributions of 1 and two positions charge (1+1+2+1,2+1)=(5,3).
E5 common get quote (1+1+1,0)=(3,0). Counted checked 10 schedules and
35 logical lines, not tests of actual function execution. For the same
E7 programme at grant (27,1) — extra separating desk control not a new
program — prefix spent (3,0), remaining (24,1); sized Add holds (24,0),
measures width 2, then releases work hold and cuts construction with
deficits (0,1), no extra debit or new name. This distinguishes
construction refusal after work-held sizing from E6's no-hold known size.

## 5. The three facts, what has actually been proved

PROOFS.md gives the complete paper proof on the admitted ordinary
scope. Core.lean L693–743 states ExactlyOne, NoOverspend (includes relation
between spend and actual log-debit sum) and SufficientGrant. Candidate
lemma bodies L745–797 give two componentwise payment equalities,
determinism of finite Runs derivations, two definitional control equations
and the forward bridge from runFor to Runs. Not a single kernel-checked
lemma: **NOT RUN**, and the theorem statements are not adopted axioms.

The biggest proof burden is not the local arithmetic. It is showing the
admission premises are actual supplied invariants, that the assignment
and stage are always defined on that domain, and that positive work
bounds the number of activations while finite visible trees bound silent
transitions. The separate formal existence proof, lifted conservation
with exact log and prefix, and synchronized induction of grants with
complete record balance alignment remain OPEN. The direct small-step
proof is short once that termination measure is isolated; proving merely
one possible run exists without uniqueness would not fix the page.

Grant invariance must be restricted to sufficient **returning** runs.
A larger-than-spent grant can change a stopped result (E1 with W=2).
The prior let/tuple interrupted-hold example also needs the reached
reservation, not only the spent prefix. On a returning run, both grants
afford each fixed quote of its paid prefix; identity, operation,
parent-child order, origin, cumulative spend, phase and selected debit
agree. Initial/remaining and per-row balances, and linked available
sample, move by the exact grant difference. Whole bytes and linked-exact
observations need not be equal. SameReturningTrace says precisely this
in the typed representation, with cross-add equations for the remaining
pairs. An unavailable Lean kernel check cannot upgrade that definition to
a proven theorem.

## 6. Comparative size and readability

SOURCE: prior 0207 LINES.md, measured text counts and Core.lean.
Count physical splitlines including blanks/comments; prior wrapped maths
count at 96 columns is its own LINES.md measurement, 134 vs 34 physical.
Lean spans below are physical, not declarations and not pretty-printed
page counts. This is a draft, not a compiled or optimized length.

|Rule group|Prior math (physical / wrapped)|Prior corrected Python listed spans, approx lines|Lean physical spans|Lean lines|
|---|---:|---:|---|---:|
|1–7 sorts/state/admission|7/39|54|11–253|243|
|8–12 result, marker, Q, record|5/35|81|254–419|166|
|13 entry|1/2|5|420–441|22|
|14 literal/local|1/3|4|442–457|16|
|15 args/call|1/7|18|458–483|26|
|16 let+return dispatcher|1/3|8|484–505|22|
|17 tuple/key helpers|1/3|3|506–522|17|
|18 get|1/4|10|523–539|17|
|19 length|1/2|4|540–549|10|
|20–21 arithmetic/widths|2/8|8|550–578|29|
|22 wrong kind + generic machine next|1/2|2 (dispatch included earlier)|579–628|50|
|23–24 projections, codec marker|2/10|14|629–680|52|
|Relation/runner, statements, lemma bodies|separate proof paper|not in prior 249|681–799|119|
|Ten examples/expected comments|previous separate trials|prior comparison separate|801–876|76|

Total full draft **876** lines incl examples, comments and six proposed
proof bodies. Up to logical evaluator/codec boundary 680; prior complete
Python core 249 lines, math document 34 physical including headings/limits.
Counts are not proof-effort or run cost. Remarks on clarity:
- Lean reveals the difference between Pair, Request, Evidence, Effect and
  QEnd. A refused quote cannot be mistaken for a returned reference at
  the type level. The two name forms (seeded canonical zero vs fresh
  formed count) and the call's actual producing origin are explicit.
- Arithmetic clauses are straightforward; the funding state and
  bookkeeping is the largest shared kernel, not “mathematics.” Let
  is local and readable until one has to unpack the continuation stack.
  A mathematical reader without Lean will need to understand
  Option, inductive types, pattern matching, record updates, proof
  indexing and termination measures. Those are not the mathematics of
  truncated arithmetic or tuples.
- A direct relational presentation is a stronger *readability* rival:
  separate inductive E(e,ctx,H,state,result,state') constructors for each
  form and a shared typed Q relation; exact premises shown on paper
  and Lean in the same order. Prove exclusivity and metering there and
  prove one executable implementation refines it. Recursion/argument
  termination still needs an acyclic-position and paid-call argument,
  but the record kernel need not be expressed as a large dispatcher.
  A universal defining-text role should be decided only after this
  simpler version and an independent checker have both been compared.
  Strongest reason against implementing the current transition text as
  *the* short definition: it moves the language's promises into a new
  proof author's choice of names and administrative frames, creating a
  new semantic fork smaller than the code but larger than the page.

HOW-WE-SPECIFY.md L29–45 distinguishes defining text, numbered rule and
declaration; L50 says a rule and text disagreement does not decide itself.
That is the appropriate standing here. Retain the numbered mathematical
explanations and bind the checked formalization to specific results and
rule coverage, not mere agreement on ten successful predictions.

## 7. Execution and replay conditions

SOURCE TOOLCHAIN.log: no lean on PATH; Python 3.12.16, Git 2.56.1. No
installation, network toolchain download, native or project execution.
See COMMANDS.md for exact command equivalents and bound. The new desk
ledger and static text/package check used a serialized 1 GiB virtual
memory cap, finite inputs (ten schedules/35 lines, 33 public blobs).
No search cap reached. The text scan confirms import Init and no
axiom/sorry/partial/unsafe keywords outside comments. It is not a Lean
parser or trust audit. No compilation/Lean output exists and no assertion
that the candidate terms are accepted. Even after actual Lean execution,
proofs still need independent review of the hypotheses and the
correspondence to the earlier normative page and whole actual returned
records.

**Finish:** useful formalization trial and concrete open proof obligations,
ready as PARTIAL author evidence only. Strongest next step is compile
and inspect this *standalone* small fragment with an installed Lean 4
core, then formalize the admitted domain and falsify the claimed relation
using a separately authored interpreter of the numbered paper rules.
No repository integration, owner decision or closure of the larger
compiler project.
