# Staged OCaml probe source gate

A finding is a token occurrence and the source locations that justify inspecting it.
An effect path is a finite sequence of call occurrences ending at a reporter access
or pattern. A manifest binds a finite collection of named byte sequences by length
and SHA-256. A scope rule gives a named reason and exact source witness for excluding
an interval.

Run the gate under the host memory cap on the staged probe directory produced by the OCaml runner. Both modes
check the 18 source files of the probe build against their manifest bindings. The
tool compiles the verified bytes in a fresh directory and writes one JSON report to standard output.

```text
python -B C:\Users\grego\mods\memcap\run_capped.py --mb 1024 -- python -B reference/ocaml/tools/source-gate/source_gate.py --sources STAGED_PROBE
python -B C:\Users\grego\mods\memcap\run_capped.py --mb 1024 -- python -B reference/ocaml/tools/source-gate/source_gate.py --sources SUBJECT_PROBE --base BASE_PROBE
```

Set `LOOM_OCAML_TOOLCHAIN` to the distribution directory containing
`ocaml/bin`, or pass it as `--ocaml-root`. The shared Windows host defaults
to its installed `ocaml-check-20261117-1500` distribution. Use the build
and run slots for the compiler process on that host. Both editions use the
same compiler and helper. Set `LOOM_GATE_SCRATCH` to an existing directory
to retain each edition's copy, annotations and compilation products there.
With this variable unset, the gate uses a temporary directory for each edition.
An unavailable compiler, an unsupported version, a dependency or typing error,
or an incomplete compiler-evidence response gives exit 2. After successful typing,
a guard passed to an opaque function is a finding.
The refusal report contains an error and omits the findings array.

Each directory defaults to its own `build.json`. Use `--manifest` and
`--base-manifest` to point to separate copies of those exact bindings. A missing
source member, repeated or unexpected path, wrong profile, byte or digest mismatch,
or lexical scan error refuses the run. A changed edition must still provide the
complete staged source profile. A change to the profile itself requires updating
the scanner's source set.

| Exit | Meaning |
| --- | --- |
| 0 | Every supplied edition compiled. Full mode retained zero rows, or changed mode retained zero guard-flow rows. |
| 1 | Full mode retained at least one row, or changed mode retained at least one guard-flow row. |
| 2 | Input refused or the scan reached a bound. |

The report includes the source and manifest digests, recognized guard-call count,
scope-rule audit, and the retained finding rows with their source coordinates.
Lines and columns start at one and columns count decoded source characters. Full
mode emits every retained subject finding. Its lexical rules recognize the
closed Guard sorts, including `Optional_bool`, and look for uncovered comparisons,
patterns, short circuits, helper calls, and reporter accesses and call paths.

Changed mode inventories both editions. A guard-flow row concerns a discarded or
unproven guard answer, an unrecognized call, an indirect capability or metadata
reference, an unresolved identity, or a previously accepted consumer whose
nonlocal proof has reopened. Every row carries a disposition. The
`findings_by_kind` field counts all emitted rows. The `in_scope_count` and
`in_scope_by_kind` fields count the rows that determine the exit. In changed
mode they count guard flow. `open_item_count` counts the rows carried for
closure by area before I10. Full mode continues to inventory all retained kinds.

A closure contains every source unit that may supply the guard capability or
consume its answer. The gate uses the complete set of 18 bound staged units as
a conservative upper bound. Equality of all 18 digests proves both source
closures unchanged. Any differing unit reopens every inherited guard-flow
finding, including those whose local expression has identical bytes. Calls
with a nonlocal consumer certificate can also reopen. New findings and
changed scope witnesses still enter the report. This edition uses no narrower
direct-call certificate. An option, tuple, mutable cell, higher-order function
or package can connect units with different local names. An incomplete
traversal gives no exemption. A reached scan limit that prevents an inventory
returns exit 2.

Open-item rows retain the existing difference calculation. The gate aligns
ordered tokens and checks each root, lexical owner, operator, comparison site
and reporter effect path. Interface edits and source relocations can reopen
these candidates. A changed run can therefore emit open-item rows and exit 0.
That exit leaves their area review open. A changed comment or unused marker
can also reopen guard rows with unchanged behavior. The report identifies
these conservative reopenings for review.

## Guard references and branch evidence

The gate checks honest staged source alongside a source reviewer. A direct, full
application of the compiler-resolved `Probe_switch.Guard.test` passes the guard
check only when its answer provably selects a branch. The ordinary sort and
relation constructors in that application are its operands. A resolved use through a
module alias, package, functor argument, partial application or function value
produces an `indirect-guard-reference` at the reference. A guard-related use
with missing or conflicting declaration identity produces an
`unresolved-guard-identity` finding at that occurrence.

A guard answer is the boolean returned by a fully applied `Probe_switch.Guard.test`.
A consumer is the operation that receives that answer. A reader is one occurrence
of a bound value. The gate compiles all ten implementations and eight interfaces
in dependency order with OCaml 5.5.2, using `ocamlc -bin-annot -bin-annot-occurrences -c`.
The resulting typed annotations identify the guard, the boolean primitives and
individual readers through the compiler’s resolved declaration identities. These
compilations use fresh copies of the manifest-bound source. They never execute the evaluator.

| Context for the answer | Evidence that discharges the guard |
| --- | --- |
| Condition of `if` or `while` | Its truth value selects the arm or decides whether to enter the loop. |
| A case’s `when` condition | Its truth value decides whether that case proceeds. |
| Boolean `match` scrutinee | The first value pattern distinguishes the built-in `true` or `false` constructor. An irrefutable wildcard and a single `true \| false` arm each accept both possibilities and leave the guard open. |
| Whole-value variable or `as` pattern in a match arm | Every read of the bound scrutinee must reach a branch. A single variable-only arm can transport the whole answer to such a branch. The pattern, its reads in `when` and its reads in the arm body are checked by compiler identity. |
| Operand of built-in `&&`, `\|\|` or `not` | The primitive’s result must itself reach a permitted consumer. A locally defined function with the same spelling receives ordinary arguments. |
| An immutable binding of the whole answer | There must be a reader. Every read must lead to one of these branches, directly or through more such bindings. An unproven read, open export or cycle leaves the initializer open. |
| Argument of a function literal applied directly to it | The literal has n unlabelled parameters, a body that is not a case list, and receives exactly n unlabelled arguments. By OCaml’s evaluation rule, `(fun p1 … pn -> body) e1 … en` evaluates the arguments, binds their values to the parameters and yields the value of `body`, as nested `let` bindings do. The binding rule then applies to each parameter, and the value of `body` has the surrounding consumer. |
| Value of an arm of `if` or `match` | The value of a conditional or of a match is the value of the selected arm, so each arm’s value, including an `exception` arm’s, has the surrounding consumer. Effect handlers keep the ordinary context. |
| Component of a tuple scrutinee | When a syntactic tuple is matched only by unlabelled tuple patterns of its width, or by wildcards, each component is matched by its column of subpatterns, and the whole-value pattern rule applies to each component and its column. A case that tests a component can fail on another component first, so a later case may be selected with the component unexamined. The component therefore discharges the guard only when every case up to the first one that tests it with all other components irrefutable (a wildcard or variable) also tests it with `true` or `false`; when no such case exists, every case must test it. `match false, g with true, true -> 1 \| _ -> 0` stays open; a complete table of boolean cases discharges both components. |
| Value of a local function’s body | The body of a function literal bound to an immutable name yields the value of every full call through that name. A full call is a direct application whose result is not a function. Every read of the name must be such a call with a permitted consumer, or must pass the function to another such name, for example a parameter, which then needs a read of its own under the same condition. A call that returns into a function already under inspection adds no consumer, and the greatest fixed point accepts it, because every finished evaluation returns to an outside call, which is inspected. An exported name, a name with no read, or any other read leaves the function open. |
| Argument of a full or partial call of a local function literal | The argument reaches the matching unlabelled variable parameter of the let-bound literal, and the binding rule applies to that parameter inside the body. A full call runs the body at once. A partial call supplies the first parameters only; its value is the function with them bound, the body runs only when that value is fully called, and so the argument reaches its parameter only when the value is bound to immutable names whose every read is the callee of a full call. A discarded partial call, one stored in data, one passed on as a callback or one forwarded to another name stays open. |
| Labelled argument of the pinned `Option.fold` | In a full call with both labels, OCaml 5.5.2’s `option.ml` defines `fold ~none ~some = function Some v -> some v \| None -> none`, so the result of the `some` function, whenever it runs, is the call’s value and has the surrounding consumer. The `none` argument is evaluated before the choice and is discarded when the option holds a value, so an answer there stays open. A partial call stays open, and so does a fold not named through a library path. |
| Predicate of a pinned standard-library consumer | `List.exists`, `List.for_all` and `List.for_all2` combine the predicate’s answer with `\|\|` or `&&` into the call’s value, so the call’s value must reach a permitted consumer. `List.find`, `List.find_opt`, `List.filter`, `List.find_all`, `String.exists` and `String.for_all` use the answer as an `if` condition. The table is fixed to the OCaml 5.5.2 sources and names each function by compiler identity through a library path, or through an immutable name bound once to such a path and resolved by the compiler to that binder. |
| Third argument of a full call of the admission read-site observer | The observer is the `admission.ml` value binding whose staged text is exactly the pinned `site_value` declaration. Every name it reads resolves, by compiler identity, to one of its own parameters or locals, to a value of a unit outside the staged set named through a library path, to one of the two pinned helpers `num` and `object_`, or to a staged declaration whose exact text is pinned by its BLAKE2b-256 (`sink_pins` in `guard_tree.ml`). The same condition applies, recursively, to every declaration so reached, in `probe_switch.ml`, `json.ml` and `nat.ml` alike, so no code the observer reaches can keep or reuse the witness. The pinned body yields its third argument. Its only other use of that argument is a witness that `object_` places in a `Probe_switch.admission_step` record, which returns unit. The call’s value therefore has the surrounding consumer. Any other text, or a name that resolves elsewhere, leaves the call an ordinary application. |

A library path is a value path that starts at a compilation unit outside the staged set and continues through named components only. The type check’s load path holds just the staged units and the pinned toolchain’s library, so such a unit is the library’s own and supplies the value. The compiler identity of a value reached through a local module, a package, an opened or included package or a functor parameter is the identity in its signature, which does not say which implementation supplies the value; none of these is a library path, so the observer, fold and library predicate rules do not apply to it. A local alias of a library module is not a library path either, so a call through one stays open.

Grouping, a type ascription and a local open preserve the value already
identified by the compiler. By OCaml’s evaluation rule, a `let … in body`
expression produces the value of its body and a sequence produces its right
operand’s value. In either case that final value has the surrounding consumer.
The built-in application operators apply the same function to the same argument
as ordinary application. Direct aliases of these primitives denote the same
compiler-identified operation. Nested module fields can escape through a packed
module or a functor, so their reader inventory remains open.

Each rule transports the answer to the reads it credits: a value bound, a
function body run by a full call, an arm selected, a scrutinee component
examined. The rules read the program syntactically and make no reachability
claim: a credited read inside code that never runs still counts, and an
exception that ends the evaluation before a read is outside the claim.

Every other immediate use gives `unproven-guard-consumer` at the guard.
For example, when `choose b x y = if b then x else y` is a let-bound literal,
a full call `choose g x y` passes the guard to `b`, which branches. A function
that is exported, received as a parameter or labelled, or a partial call whose
value is not fully called through immutable names, still produces a finding at
that guard. Other function arguments, aggregate fields
and definite discards all require inspection. A partial application or escaping reference to the guard function
also remains open when the eventual call cannot be checked. A function alias is flagged at the reference that initializes it. A call through
a known alias retains its answer and discard checks and gains an indirect
reference finding even when it branches. A statically identified field of a
locally packed and unpacked guard module also has an indirect reference.
An ordinary module with a locally defined function named `test` has its own
compiler identity.

The `use` field describes the open consumer. A binding can have several
readers, including readers in another unit. Its `path` lists the source
locations used to compare editions. Definite discards also retain their
existing `discarded-guard-answer` rows, including their original
`operator` and reader evidence. Compiler byte offsets are mapped to
one-based character coordinates in the staged text. Guard-flow findings remain
in scope under every bundled exclusion. The lexical `recognized_guard_calls`
tally keeps its earlier definition. A typed guard can therefore have a finding
even when its spelling falls outside that lexical tally.

The proof concerns the consumer’s source structure. Reachability on a measured
run, equivalence of branch bodies, and discovery of arbitrary dynamically
supplied functions require separate evidence. The changed-mode closure rule above applies to these findings. [Open item](../../OPEN-ITEM.md)

## Typed inventory and missing identities

A declaration identity denotes one compiler declaration. An occurrence is a source interval for a use of a name. A package provider is an expression or module binding from which a module value can reach a guard use.

The consumer analysis keeps its branch and all-reader rules. A second pass delegates traversal of the entire implementation or interface to OCaml 5.5.2's default `Tast_iterator`. Its typed environments locate the compiler's identifier occurrences in lexical scope. Explicit path fields supply evidence for constructor patterns, pattern opens, sort annotations, package sorts, module equations and substitutions. The inventory includes children of applications that the consumer analysis already recognized. A direct five-argument application may exempt its unique callee and its two literal sort and relation operands. Its result must still satisfy the consumer rules.

An occurrence that can refer to the guard and lacks a unique declaration identity yields `unresolved-guard-identity`. The public path remains evidence when projecting the public test field yields no identity. Indirect uses with resolved provenance retain their reference finding. An unpack recovers the origin of a stored package or a function result when available. A first-class package, abstract functor parameter or application result can hide a guard under multiple modules. The checker follows normalized compiler module paths and expands aliases. For an unresolved origin it uses OCaml module inclusion on the public guard signature, individual signature projections and nested module signatures. For example, a field with the signature `val clear : string` cannot implement the staged guard operation. The lexer ignores a same-spelled public operation only when its typed occurrence resolves to a concrete local shadow. A mixed opaque interface with a compatible component can conservatively implicate other references through the same opaque prefix. Per-file `typed_inventory` counters record expressions, patterns, sorts, module expressions, module sorts, signature items and compiler identifier occurrences visited. The final counter includes ordinary identifiers without a unique identity, so its total can exceed the number of unresolved guard candidates. The per-file `unresolved_source_spans` list records the zero-based, half-open byte intervals for non-ghost unresolved occurrences in the supplied staged source. A ghost is a compiler-generated location with no corresponding written name.

A guard capability is the guard module or an exported guard function used as a
value. A direct application that supplies every declared argument of a guard
function leaves no capability-as-value finding at the callee. A fully applied
guard test still has to satisfy the result-use rule. Partial application keeps
the function as a value. An open, include or alias that exposes names in the
enclosing probe module supplies names for identity resolution. The same applies to\nlocal pattern and annotation opens and to signature equations for the enclosing\nmodule. Transferring the
guard itself still produces a finding. Module packing, functor application, renaming an export, function
aliases and storage in record fields can carry the capability to another
site. The compiler inventory retains supply and reference occurrences. A
callable projection through a package with guard provenance can be retained
under a different member name. Label identities summarize record storage
across instances, so a read from a different instance can be a conservative
finding. An unresolved compatible projection also requires inspection.
The report does not establish the runtime value of each field.

Attribute and extension payloads are examined as OCaml tokens in the enclosing
compiler scope. Guard module paths and names of their members can appear
unqualified after an open, under an alias, or under another path. Where the
scope opens or aliases the guard module, a matching member spelling produces
a guard-payload-reference even through a different module path. Each such row
carries the JSON field `conservative` set to true. Strings
and comments have no identifier tokens. Typing refusal still has exit 2.

Changed mode starts from the retained findings of the current full inventory.
The baseline comparison decides whether those findings enter the changed report.
When any bound staged unit differs, the gate reopens the inherited guard-flow
findings in that inventory. A corrected consumer with zero current findings at
its call contributes zero changed-mode findings there. An older unresolved
consumer can keep a current finding in scope.

The comparison records that conservative reopening as
`guard-closure-not-proven-unchanged`. Definition and reader edges identify
where to inspect a guard. Inspect the full report to see the complete
inherited inventory.


## Scope witnesses

The bundled [scope rules](scope-rules.json) preserve the twelve named dispositions
from the sealed R11 final source assessment. These cover the witnessed decoder,
wire-format, and post-affordability regions. Every bundled rule applies only while
its listed whole-file dependencies and exact witness match. Dependency drift leaves
the candidates open. Reporter paths, helper comparisons, and short-circuit operands
keep the original cross-boundary checks. The gate accepts no in-scope allowlist.

To replace a rule, pass a separate JSON object containing `manifest`, the SHA-256 of
the current `build.json`, and `rules`, a sequence of replacements with the same fields
as the bundled entries. Use exact current source bytes for the witness and dependency
digests, and exact current coordinates for the witness, selected interval, and source
anchors. Replacements preserve the original rule name, owning file and minimum
dependency set. Rules omitted from the replacement retain their bundled bindings.
For a current rule file, the tool checks its independently pinned digest, manifest
digest, required dependencies, witness, and anchors. The review establishing the
scope rationale and caller boundary precedes that pin.

```text
python -B C:\Users\grego\mods\memcap\run_capped.py --mb 1024 -- python -B reference/ocaml/tools/source-gate/source_gate.py --sources STAGED_PROBE --rules REVIEWED_RULES.json --rules-sha256 RULES_SHA256
```

Apply the corresponding `--base-rules` and `--base-rules-sha256` options if the
baseline has a reviewed rule file of its own.

## Bounds and controls

The scanner bounds each input file at 2,000,000 bytes. Its exclusive state
limit is 845,297, defined in `compiler_tree.py` and passed to the OCaml
helper. The maximum admitted count is four times the 211,324 typed traversal
steps observed on the I5 trial. The memory evidence for that bound binds the
I4 and I5 staged subjects and the approach to the limit under a 1 GiB process
tree cap.

The same limit applies independently to the staged token total, typed traversal,
each typed inventory category in a unit, typed response lines, scope anchors
per rule, module-alias chains, reporter searches and their visit totals, and
finding rows. Reaching it returns exit 2. Each JSON report gives `state_limit`,
`state_count` (the largest observed counter) and `state_counts` by edition
and counter. A counted stop also gives `limited_counter` with the edition,
counter and count. On lexical refusal, the source-token counter includes tokens
already counted in the failing unit and in earlier units. Other early refusals
report the counters recorded before stopping. A refusal before any observation
can report zero. Keep the host memory cap when running the scanner.

Run `selftest.py` under the same cap. The token controls check one below the
limit, exactly at the limit and one past it. They also check counts when the
first or a later unit refuses on a delimiter. Fixtures use a fresh directory under
the system temporary directory or the directory passed to `--scratch`. The controls cover the inherited lexical cases, the
`Optional_bool` guard, malformed or stale bindings, scope rule drift and replacement,
same-edition equality, shifts, changed and deleted findings, changed and removed
reporter effects, loss of a semantic consumer, relocations, and the token bound. Additional compiler controls exercise grouped callees, application operators in branches, protected expressions, local opens, shadowed names, source coordinates, all-read branch proofs, unproven ordinary and opaque arguments, and compiler, syntax or typing failure.
