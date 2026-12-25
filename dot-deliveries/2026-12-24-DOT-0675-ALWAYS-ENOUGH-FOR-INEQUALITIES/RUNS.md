# Execution and replay evidence

**Verdict.** Paper proof of a sufficient allowance for typed ordinary program
24; independent arithmetic check of the cheapest-food bound; nine Lean
arithmetic checks, and 4/4 healthy reference runs on Linux by Dot.
**NOT RUN:** a whole universal E4 `Returns` theorem in Lean; proof that the
adapter or native executable implements the model on every input; compiled
production program, Windows, installed/accepted run, schedule probes.
This proof does not change an evaluator, price or acceptance predicate.

## Source and binding

**SOURCE.** Files read from the card's SHA-verified public staging of LoomLang
base `e2c7b8b8788e181c22b5c64bac4867cfd2c03094` and
three-for-math `a79e14898bbf668aff9f5b90739d5fbf0b07ac2e`. No input
outside those verified paths and named prior output bundles was used.
Extracting additions for the y-1 `reference/lean/E4-shelf/data/24-linear-inequalities.json`
and y-2 `examples/24-linear-inequalities/program.json` gives byte-identical SHA-256
`a16061e3a011f91beb25c884921cace228b4f75328bc139ec979baaaae0beb2b`.
These are the same source, not just equal sizes. The signed widths and
count vector are computed from that source; no edits to it. The nearest
allowance method is the 0668 Ramsey checker with E4: this one uses
bounded column/row recursion and product widths, not an exponential
search-tree bound. The 0657 branch is the earlier, different program.
The three-for-math y-1 proof covers truth of evidence; it did not give
a sufficient number of work or construction units.

**SOURCE.** Read E4/EDITION and unchanged E3-b prices, plus the bound
`reference/ocaml/linux-quickstart.py` and `examples/run.py` before use.
The whole y-2 patch expects earlier draft shelf additions: applying to
the bound base with zero fuzz refuses the README, catalogue and adapter
contexts (logs/runner-patch.log). No failed patch was used. The authoritative
card permits these public draft inputs. For the standalone replay, copy
the **unchanged** inequalities adapter branch from y-2 into the base
launcher's `adapt` at its unique failure tail, and bring in its two standard
library imports. Use the base `make_start`, `acquire`, `observe` directly to
avoid signalling that the draft shelf catalogue is installed. The replay
script records the base, hunk, resulting scratch launcher, program and
Linux image hashes. No classifier, comparison or test is weakened;
the three old source cases and one new ordinary case only were exercised.

## Healthy measured four

| Offer | Result | Sufficient W/C | Linux paid W/C | Paid events | Raw stdout bytes | Child seconds |
|---|---|---:|---:|---:|---:|---:|
| Cheapest meal, original rational offer | system.2 | 79,255 / 6,835 | 18,185 / 1,412 | 2,026 | 6,677,078 | 0.329 |
| Two groups of voters | system.1 | 14,197 / 1,056 | 7,018 / 379 | 1,344 | 4,438,886 | 0.231 |
| Council | system.0 | 10,503 / 919 | 3,058 / 215 | 503 | 1,632,823 | 0.174 |
| 10×10, 10 unit-bound rows, largest sum | system.2 | 121,297 / 10,287 | 40,691 / 2,049 | 6,907 | 22,864,257 | 1.046 |

The original three starts use their supplied 10M/10M allowances, not a
boundary test. The new 10×10 start uses **exactly** its sufficient cap;
the point and multiplier vector are the ten ones. Each row holds with
equality, and their sum is the offered upper bound 10. Unknowns and
rows are 10; (b=4) (the objective value 10), (a=11,J=11,H=12,p=6).
Static event caps including top entry:
`[5033,372,806,18,265,1,256,286,329,264]` in the formula's order.
The four R5 Linux runs exit 0 with complete recognized endings, zero
stderr and no cap hit. Recorded digest, not retained raw large JSONL.
Exact price-model results separately match all four measured W/C pairs.
The model calculates prices at each reached JSON graph site; it is not an
admission/wire/record evaluator and isn't used to define expected source
rank, result shape or the universal theorem. The model's three historically
known prices, new mathematical result and adequacy hypotheses were
frozen before execution. Before the native measurement the fourth
exact model price and exact grant were frozen separately.

**INFERENCE, independent reader.** Reading only FORMULA.md, not the source
or model results, the second reader recomputed the meal event vector and
prices and got (79255,6835), then checked the listed weighted combination
and objective point numerator. This verifies those calculations given
the adapted inputs and source table, not the source premises, model or
adapter or a native qualification. See READER.md.

## Lean and resource standing

`Bounds24.lean` is core-only Lean 4.34.0: product and partial-sum width,
product construction, monotone price caps for add/sub/compare/multiply,
and sum-of-event envelope. It imports only Init and Init.Omega. All nine
printed audits are among the allowed axioms (propext and Quot.sound).
No sorry or extra axiom. This confirms the arithmetic used by the source
argument, not its call counts' connection to the Lean evaluator
`Returns` relation. The first Lean process could not create a thread at
4 GiB virtual address limit; not a proof pass. The final run uses 8 GiB
virtual address limit for Lean only; 0.91 s wall time once it had the lock.
Early elaboration diagnostics were fixed without changing any formula
or measured expectation.

**SOURCE.** Linux x86-64 6.18.64; Python 3.12.16; OCaml and GCC versions
in logs/linux-reference.log. No added compiler package or source change
beyond the exact base Linux quickstart's documented Compat module. The
quickstart locked source and staged-source bytes before building. The
quickstart itself limits virtual memory to 1 GiB and regular-file writes
to 64,000,000 bytes. The runner uses 1 GiB limits on each child, 64 MiB
stdout and 1 MiB stderr caps; all observed below cap. A 4 GiB outer VAS
and 120 s CPU cap cover that sequence, plus 150 s build and 90 s runner
wall deadlines. Model: 4 GiB VAS, 60 s CPU, 90 s wall per phase. All
commands serialized with a shared blocking lock and no other user
machine action. The generated Linux scratch build path was omitted from
the published log; measurements and digests are unchanged.
