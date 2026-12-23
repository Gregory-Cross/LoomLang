# Source-only independent paper reader: three borders

The card and bound E3 EDITION.md, PROGRAM-INPUT.md, program.ml,
json_in.ml and driver.ml read; each used file's SHA-256 verified against
public-inputs.json before use. No author delivery consulted. All statements
are SOURCE or INFERENCE, not executed. No evaluator/build, allocation stress,
or actual giant inputs (NOT RUN). The following compact families provide
independent predictions for the eventual author test. Each uses a regular
E3 start with context scope serial-root/export b/schedule
no-external-interruption, profile a3a-pair unless said otherwise, no modes,
ordinary observer, selection ["main","entry",1], empty builtin_pool,
one handle H→pool two=2, declarations {}, main(p)=local main.p at site r,
and grant W=0,C=0. With a healthy admitted input, expected paid prefix 0,
refused entry and ordinary work-stop projection. No paid action.

## 1. Nesting depth (reader border; not program execution depth)

SOURCE: reference/ocaml/src/json_in.ml:5 sets depth_bound=64.
open_container at 78–81 checks depth>=64 before incrementing position.
Objects (86–111) and arrays (112–127) recurse with depth+1; initial
value [] 0 (148–152), scalar/string does not call open_container.
PROGRAM-INPUT.md lines 16–18 names and explains this limit.
The 65th opener is rejected at its own byte/path; this is a reader
error, wrapped at program.ml:687–689 then caught as Malformed at
6970–6972, stderr diagnostic and exit 2. Zero canonical event lines.

INFERENCE: A *legal* nesting family (not arbitrary malformed JSON)
is a3b-pair, an unused ruled definition d, parameters ["q"], one
rule with patterns [P_n], body r, sites r=["local","d.r0.x"], and
declaration c:1. P_0=["var","x"]; P_(n+1)=["con","c",0,[P_n]].
Entry is unchanged. Seven open containers before the pattern (top
object, program, definitions, d, rules, first rule, patterns).
P_n uses 2n+1 open containers counting the final variable array.
Thus maximum depth=8+2n. n=28 gives exactly 64 (the final variable
array); its scalar x is legal at depth 64. n=29 first attempts
opener 65 (the last constructor's child-list array).
Predicted inside: readable, all-written patterns valid and no call to
d, entry refuses only work; outside: reader rejection "nesting bound
reached (reader tool limit)" before program checking. The document
may still hit a separate structural validation error if the chosen
binder spellings are wrong; that would not invalidate the reader-depth
count. The family is small, despite the maximum open containers.

## 2. Tuple arity as rooted pool path count (not an independent universal tuple cap)

SOURCE: program.ml:1275 walk_bound=100_000. In E3 choice root checking
2458–2536, a fresh Enter increments steps (2490) and rejects if
steps>walk_bound (2491–2497) before lookup. Tuple_entry uses ordered
Slots child iteration (2481–2482,2502); naturals have no descendants.
Offered and literal roots run walk false at 2526–2533 (no memo, even
if labels repeat); only then reset steps for separate builtin roots
2534–2536 (memoized). Thus total inspected occurrences is not just
the number of distinct pool entries. Source diagnostics say "the
walk of the admitted roots reached its bound of %d entries" (2462–64).
E3 EDITION.md 17 requires path multiplicity; the B8-style statement
of a site/scope bound at PI line 56 is not this E3 root traversal.
No general numerical tuple arity bound was identified here.

INFERENCE: pool two=2 and t=["tuple", ["two" repeated k times]],
handle H→t. Main still local p, grant zero, no literals and no
builtin roots. Exactly k+1 uncached visits (t then k paths to two).
For k=99,999, 100,000 visits are allowed by the strict > comparison;
for k=100,000, the last child of t is attempted at 100,001, and a
tool error at /pool/two is expected before event/quote; stderr
mentions the 100000 entry bound, exit 2, zero stdout. The inside
is conditional on other host limits and all document checks passing,
not an actual proved machine capacity. The expected inside ordinary
projection is a work stop with no value expansion because grant W=0.
This family has two labels and no case nodes, so distinct root
closure is tiny; repeated reserved labels would not be the same
test since E3 separately memoizes reserved roots. This is an ordinary
boundary shape, not a request to execute giant output.

## 3. Parameter arity (entry domain border vs non-entry)

SOURCE: program.ml:1719–1732 resolves entry and rejects ruled
entry; then entry_count must be exactly 1, separately offered
count exactly 1. "this increment defines a unary entry with one
offered handle only" via fail at /program/definitions/main/parameters
for the arity, or /offered for handle count. Same language in PI
30,114 and E3-a 15. This is a declared domain, not a measured
storage limit. For non-entry calls E3-a 19 gives positive matching
arity; program.ml 1621 onward compares argument and parameter
counts. A non-entry empty parameter list is allowed as a declaration
but a call to it, even dead, is not legal under E3. No fixed general
positive maximum follows from this gate.

INFERENCE: baseline main(p) at grant zero is the inside; keep the
offered vector unchanged and change entry parameters to ["p","q"]
with the same main.p local. All names distinct and no dangling
reference; expect exit 2 before entry with unary diagnostic at
/program/definitions/main/parameters. Also 0 parameters with a
literal root (not dangling p) is outside, but this changes two fields.
Distinguish this fixed entry-only border from machines running a
non-entry high-arity function. A valid f(q0,...,q_(k−1)), all
distinct, may be called with k separately written local-read nodes
of main.p; the ordinary entry remains unary, and B04 producer
distinctness is satisfied by distinct reached local read commits.
Any maximum k in actual host runs is an empirical limit or a different
document/admission bound, not the unary-entry rule.

No empirical last-success/first-failure or actual byte offsets were
determined. All expected exit/record states are source-derived and
preconditions explicit. No independent review of finished author
delivery performed.
