# The Lean text of edition 3 for the repository

**Done.** `reference/lean/E3` is one text with the rule for names, Lean 4.34.0, no outside library, no `sorry`, no axiom beyond Lean's three. All corrections of the task are in. The third point came out in full: the held formed values, each counted once, cost no more construction than was paid (`held_cost_paid`). The four checks pass, and each of 24 planted faults is noticed by the check named for it.

**Still open.**
1. For the owner: does a formed value get the next number also if it equals a value *of the document*, or is zero, none or the empty tuple? The text says yes (PROPOSED, CHOICES.md 1), as the 132 expected records do.
2. For the pages: line 59 of EDITION.md, line 11 (K0 and H0) and `names` in descriptor.json still have the earlier rule. When they change, check 2 fails on purpose; then bring the quotations up to the new text and pin the new digests.
3. The whole record isn't in the text; README.md and CHOICES.md 16 say what is missing.
4. `e3run` holds values as trees. A small document with 40 nested pairs of one shared value gets no answer in 10 s; the reference evaluator answers at once (ran). The definitions aren't touched; a store of names would mend the program (CHOICES.md 17).
5. Apart from the fresh reader below, this work has had no independent review.

Labels: what this report says it ran is SOURCE (logs in `logs/`), what it says about pages is INFERENCE unless quoted.

## What changed against the two branches

| Point of the task | Where |
|---|---|
| 1 One text, the k-th value formed is value k, no `interned` | `Names/Named.lean`, `Names/Run.lean`; the earlier rule only in `Names/Old.lean`, `Translate.lean`, `Compare.lean`, and printed by `e3run --earlier` |
| 1 K0 and H0 only; nothing kept about a dead value | `Decode.lean`; `core_decides`, `dead_stays_dead` in `Names/Memory.lean` |
| 2 Digits of a made number ≤ construction paid | `made_number_paid`, `Names/Paid.lean`, at every moment and depth, no hypothesis on the document |
| 2 The k-th forming event makes value k | `kth_forming_event`, `Names/Paid.lean` |
| 2 One name, one value, at every depth | `one_name_one_value`, `Names/Faithful.lean`, also between two moments of a run |
| 2 Sites assumed distinct | words at `Program.admitted`, CHOICES.md 3 |
| 2 Visits; the route of a refused `get` | CHOICES.md 8 and 7, settled. A refusal now lists the rows still possible, and `get_route_hidden` proves the rest alike |
| 3 Held values were paid for | `held_cost_paid`, `Names/Paid.lean` |
| 4 Quotations | two had changed since; all are in their pages at the base commit |

**Three faults of the earlier reader of documents, found by the 132 documents and mended:** the reserved roots shared the walk of the other roots; the grounds below a reserved label need a count for each path; a second `option` is two grounds, not one (new sentence of the edition).

## What was run

| Check | Result |
|---|---|
| Build from nothing, one thread on one processor | 52 s, at most 706 MB; the audit of the axioms 925 MB (`logs/build.txt`) |
| Axioms | 1,151 theorems, with those that Lean generates |
| `checks/compare.py`, 132 documents | no difference |
| The same against the reference evaluator of today, earlier rule for names | no difference; it accepts 2 documents with other labels than K0 and H0, as expected |
| The same evaluator on 10,882 further starts (`logs/wider-*.txt`) | 474,662 events, no difference |
| A trial evaluator with the rule for names built in, 1,387 further starts (`logs/trial-*.txt`) | 41,862 events, no difference |
| `checks/faults.py` | 24 of 24 noticed, the control passes (`logs/faults.txt`) |

The further starts are the generated ones of the two branches, the starts of the repository, and `more/` of the tests for the freeze. The trial evaluator is the reference evaluator with the five edits of that branch's `tools/frozen-evaluator.jsonl`; it isn't in this delivery.
`tools/make_expected.py` made `checks/starts.jsonl` and `checks/expected.jsonl` from that branch: it checks the digests of the full records, then keeps what the text models. The records themselves are translations by that branch's author, confirmed there by a trial evaluator and here again.

## The fresh reader

A subagent saw only the pages and the folder, without the expected answers. It found no definition of a price, an order, a visit, a match, a refusal, a ground or a sample that says something else than the pages. I judged its findings myself:

| Finding | What was done |
|---|---|
| The accesses of a failure argument lacked their `failure_argument`, and check 4 dropped it silently | mended in `Main.lean` and `compare.py`; a planted fault for it |
| THEOREMS.md claimed the proof rules and the three programs for every schedule; they hold without an interruption | words mended |
| `e3run` is exponential in shared values | confirmed, written down, open point 4 |
| Left out without saying so: the binding check of the descriptor, documents over several lines | CHOICES.md 17 and 20 |
| "A refused `get` doesn't tell its route" is proved of the request, while a refusal keeps the operands | words mended |
| README left out two hypotheses: the input's choices, and that both runs finish | words mended |
| A value formed by the event after whose commit a run is stopped is at no moment held | said in THEOREMS.md |

These mendings were not read again by a fresh reader; all four checks and the wider comparisons were run again after them.

## Limits

- Lean came from its release on GitHub (SHA-256 of the archive caaa98356098c85dc0fcbbd28e1ec66f39eb6551829972b752ff20e1286b646b).
- The reference evaluator was built with OCaml 4.14 on Linux from the locked sources; a small module supplies the library functions that this version lacks. So it isn't the recorded image.
- The faults were written by the author of the checks, so they aren't blind.
- `held_cost_paid` counts what the price table asks. It says nothing about bytes of a compiled run.
- NOT RUN: the checks on Windows; compiled programs; a document that isn't UTF-8 (`e3run` stops on the whole file); the desk predictions of `checks.json` as such, though the 286 starts of the repository were compared with the evaluator.

Lessons: a theorem about what is held follows quickly once the invariant says which event made each value; look for that sentence before the arithmetic (`Books` in `Names/Paid.lean`).
New ideas: (PROPOSED) use `held_cost_paid` as the check of a compiled run's store: at every moment the live formed blocks, each once, cost at most the construction paid; when the evaluator gets the rule for names, run `compare.py --evaluator` on it before touching its records; give the pages' new sentences on the record their Lean definitions one transition line at a time, `rule-selection` first.
