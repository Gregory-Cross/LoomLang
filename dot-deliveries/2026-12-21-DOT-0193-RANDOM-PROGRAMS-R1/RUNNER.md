# Bounded logical runner and reducer

**INFERENCE · Standing.** This is a paper-model conformance client for already trusted, explicitly selected local adapters. The models distinguish among a3a-pair, proposed a3b-pair, and a restricted B8 island; they are not a combined edition. The transport below is **proposed for this runner only**. No installed compiler, native image or acquired historic code was run. No green result here qualifies a real descriptor, producer, admission checker, transport, or optimization.

## Try it

From the delivery directory on a POSIX host with Python 3.12, single process at a time:

~~~sh
(ulimit -v 1048576; python -B runner.py --seed 1937002 --count 6 --no-rare --   python -B runner_checks/standins.py right)
~~~

Select one route with `--profile a3a-pair`, `--profile a3b-pair`, or `--profile b8-pair`. Without the flag the generator may interleave individually distinct documents, never combine their rules. The CLI appends the fixed controls by default (or with explicit `--include-rare`) after the requested seeded count and accounts for them separately. With `--no-rare`, as in the short example above, you are doing a seeded smoke test only. The Python function’s optional `include_rare` flag defaults to false for small programmatic checks. `--count` is the number of seeded documents, not the number of subprocesses: every document has two fresh observer calls, plus any first-witness reductions. Earliest means that fixed order (ordinary before linked-exact per document), not fewest bytes globally.

## Adapter contract (PROPOSED)

Pass the adapter command as separate argv items after `--`. No shell expansion. The adapter receives one compact UTF-8 JSON object followed by LF and then EOF on stdin:

~~~json
{"observer":"ordinary","document":{ "...": "a complete generated document" }}
~~~

The child must return exit 0 with exactly one UTF-8 JSON object followed by LF on stdout. Keys may be ordered differently; array positions, JSON data types, and exact numbers are significant. Model response envelopes are:

- Admitted runtime result/stop/failure: `{"status":"classified","projection":{...}}` with the purchased logical projection. Linked-exact can include selected debit and availability. Ordinary never gains those fields from the comparison client.
- One pre-entry ground: `{"status":"pre-entry","projection":null,"report":{...}}`. There is still no bought event or projection at that boundary.
- A modeled tool disposition: `{"status":"tool-model","projection":null,"cause":"..."}` or `{"status":"tool-model","projection":null,"ground_count":2}`. This is a *reply by the adapter about the child operation*, not a claimed native pre-entry stdout format. The adapter itself must handle the underlying operation’s status.
- A paper-oracle cap or unclassified document is not passed to the child. It is not a detected defect or a pass.

Diagnostics on stderr are never parsed as a result. Reply objects with duplicate members, malformed UTF-8, multiple records, non-integer numbers, or a missing LF are malformed. The program is compared only with its paper projection or its scoped report: abstract private fragments, cumulative accounting, host backing, and successful E3 record bytes remain separate obligations. To run real Loom later, first separately specify and check an adapter to the relevant qualified offer, observer, image and capture format. This packet neither supplies nor executes such an adapter.

## Bounds and result classes (INFERENCE)

- Each invocation has a monotonic absolute timeout (default 1s), nonblocking writing of the bounded request and interleaved draining of stdout/stderr, counted separately. Request framing is capped at 270,336 bytes. Both channels default to 65,536 received bytes; overflow is detected on the first excess byte, keeping at most the stdout quota. The report includes byte counts, not stderr contents. `--timeout`, `--stdout-cap` and `--stderr-cap` select finite bounds. No environment secrets are copied into the child: only the ordinary executable search path and fixed locale/timezone/Python flags. Unrelated inherited file descriptors are closed.
- An owned process group is stopped on an interrupted delivery and the leader is reaped. This preserves progress after an ordinary hang, excess output, nonzero exit or malformed reply. This is not an OS security sandbox: do not use it to execute unknown or adversarial programs. An OS-level unconfirmed reap is a harness cap, not authority to start more children.
- Whole-run `--seconds` (default 120; checked between bounded model calls and passed to child/reducer deadlines) yields CAPPED if exhausted. `--shrink-attempts` defaults to 40. A process timing out because the total budget expired is separate from a per-child timeout. Exit 0 indicates only GREEN-LOGICAL-ONLY; exit 1 means differences/unclassified cases, exit 2 CAPPED (usage also exits nonzero). Python or kernel interruptions outside the claimed process protocol are not candidates for a green report.
- Per-child kinds include timeout, crash (nonzero exit or signal, if output was in budget), stdout-cap, stderr-cap, launch-error, transport-error, input-closed, malformed, wrong and pass. A malformed output is not a valid wrong projection. A modeled paper stop is not a timeout or crash. A wrong projection records differing JSON field names. The harness attempts to shrink each first reproducible testing difference, not an adapter setup error.

## Reduction (INFERENCE)

`shrinker.shrink(document,predicate)` tries deterministic, strictly smaller UTF-8 document candidates. It never mutates the caller’s object. Operations include dropping unreachable definitions, pruning unused catalogue roots, contracting a written expression to one legal simpler subtree/value, dropping compatible rule alternatives, and reducing naturals, grants or visits. It keeps the descriptor unchanged, checks both observations against the corrected bounded paper domain **before** calling the predicate, and keeps the original admission class in each lane. A missing initial witness stops without trying reductions. Only an explicit option lets an intentional singleton admission report participate; it must retain the same ground per observer. No credit is taken for malformed, multiply-ground or unclassified reductions. The B8 reserved roots stay bound; SOURCE `reference/ocaml/PROGRAM-INPUT.md` line 169 requires its installed empty tuple and none in the closure of the offer, retained literals or reserved roots.

Every generated candidate consumes one attempt, including invalid, duplicate and nondecreasing candidates. The initial predicate check counts separately; at most attempts+1 predicate calls. The harness predicate preserves the observed comparison category (and the differing field-name set for a wrong reply) and the author controls use the stronger requirement of both fixed paired answers for each original witness. Neither condition identifies the root cause of an error, especially timing-dependent failures. Cancellation/deadline is checked between operations; a callback should be bounded. A transform-fixpoint only rules out further reductions by this candidate order/grammar, not a globally smaller witness.

## Tests and claim boundary

Replay the checked evidence under the same serial limit:

~~~sh
flock ../check.lock bash -c 'ulimit -v 1048576; python -B runner_checks/checks.py'   > reproduction-runner-results.json
cmp reproduction-runner-results.json R1-RUNNER-RESULTS.json
~~~

The hand return of 9 exercises both reply modes without sharing a paper prediction. The right stand-in reuses the corrected paper oracle and tests comparison plumbing, not independent model correctness. The wrong stand-in deliberately changes purchased public actions; a Boolean-for-natural variant tests exact JSON type. The timed fixture sleeps without reporting a projection; a separate conditional hang tests that additional admitted observations still execute. Crash, both stream caps, malformed/duplicate/trailing output, valid nonruntime reports and overall budget expiry are also controlled. The six fresh replays plant only paper-model compiler-testing differences, including unreachable-definition and nested-expression reductions and the last legal Get index, not real faults. Replayed classifications and the final locally reduced documents are in R1-RUNNER-RESULTS.json.

If 10,000 seeded documents were green, it would show agreement of 20,000 tested observations with this bounded oracle under the chosen transport/limits, plus any separately counted fixed controls. It would not establish exhaustive syntax, native descriptor/profile equivalence, physical witness order, soundness under different allowances, unobserved internal behavior, or equality of all programs. This card tested small controlled runner populations; it did **not** run a 10,000-document image campaign.
