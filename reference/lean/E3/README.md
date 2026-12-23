# Edition 3 in Lean

This folder says in Lean 4 what a run of edition 3 is: which events it has, in which order, what each costs, how it ends and what its values are called. It proves theorems about these runs, and has a program, `e3run`, that is compared with the reference evaluator.

**Standing.** This text has no authority. What edition 3 means is said by its pages (`compiler/m2/editions/E3/EDITION.md` and what it cites) and by the reference evaluator (`reference/ocaml`). Where this text differs from them, that is a finding to report. One difference is known: the owner has decided a new rule for names, and this text has it, while the pinned pages and the evaluator still have the earlier one (CHOICES.md, 1).

## Loom in a few words

A *program* is a finite list of definitions, one of them the *entry* with one parameter. Values are naturals, tuples, and *cases* `c.j(v)`: a value v marked with number j of a *choice* c, which is a name with a count. An expression reads, forms and takes apart values, compares, adds, subtracts, calls, and analyses cases; a definition may also be given by rules with patterns.
A run gets an *allowance*, two naturals (work, construction). A *site* is a written expression, a *visit* the number of an arrival there. An *event* is one priced arrival: it is paid whole from both balances, or refused, which ends the run. A *schedule* may tell the host to interrupt one visit of one site; that ends the run too. Case analysis, let and matching are free. The *digits* of a natural are its binary ones.

## What is defined

| File in `LoomE3/` | Content |
|---|---|
| `Value`, `Program`, `Price` | values, programs with all names resolved, the price table |
| `Run` | the step function: `plan` says what comes next without seeing the balances, `pay` pays or refuses |
| `Admission` | what is refused before entry, for resolved programs |
| `Names/Named`, `Names/Run` | the same run with a name on every value: the k-th value formed is value k |
| `Names/Old`, `Names/Translate` | the earlier rule for names, only for the comparison of the two |
| `Decode`, `../Main` | the reader of start documents (JSON) and the program `e3run` |

Each definition has the sentence of the page beside it, marked SOURCE. `CHOICES.md` lists the places where the pages left a choice, and which of them are settled.

## What is proved

For all programs of these definitions, admitted or not, unless it says otherwise; `THEOREMS.md` has each statement in words.

- Every run ends, in exactly one way (`run_exactly_one`).
- A run *finishes* if it returns or ends at a call that no rule matches. Finished runs with different allowances have the same result, events and price, and a run finishes exactly if its allowance covers the price in both kinds (`price_independent`, `finishes_iff_covers`). A larger allowance passes through the state of a refusal (`refused_agrees`).
- Allowance = paid + left (`account`). The request of a refused `get` doesn't tell its route (`get_route_hidden`).
- An admitted program never gets stuck on an input made of its choices (`admitted_never_malformed`).
- The k-th forming event makes value k (`kth_forming_event`). One name means one value, at every depth and at any two moments of a run, if the document's own names are in order (`one_name_one_value`).
- A number made in a run has at most as many digits as construction was paid (`made_number_paid`). The held formed values, each counted once, cost no more construction than was paid (`held_cost_paid`).
- Nothing need be kept about a value that is no longer held (`core_decides`, `dead_stays_dead`).
- Under the earlier rule for names a run has the same events, prices, balances and end, up to names (`two_ways_one_run`).
- Sound rules for proving what a program computes at what price (`Rules`), for runs without interruption, used for a sum, a greatest common divisor and a search (`Programs/`).

## What is only compared

That the definitions say what the pages say is no theorem. It rests on the quotations, on `CHOICES.md`, and on check 4: on 132 documents `e3run` gives the answers of the reference evaluator, put into the new names, for events, rows, prices, balances, operands, names, ends, samples, and for refusals the cause or the number of grounds. The reader and the printing are not proved. `e3run` also checks for each start that its names are in order, which `one_name_one_value` assumes.

## What is left out

The whole record: this text has events, end and sample, but no activations, no lines between the events, no fragments, origins, pending frames or start context. Failures of storage and delivery, and all limits of a machine. The place that a report or a message names. The check that arguments were paid for, and the binding check of the descriptor. Values are trees here, so `e3run` can take exponential time where a document shares values heavily. `CHOICES.md` has the details (4, 5, 6, 16, 17).

## Build and check

Lean 4.34.0, no library besides Lean's own. The checks need Python 3.9 or later; run them after every change of the pages, the evaluator or this folder.

~~~
lake build                                  builds the theorems and .lake/build/bin/e3run
python3 -B checks/quotes.py                 1  every quotation stands in its page
python3 -B checks/pins.py                   2  EDITION.md and descriptor.json are the ones this text was read against
python3 -B checks/build.py [--fresh]        3  builds without a warning; no sorry, no axiom beyond Lean's three
python3 -B checks/compare.py                4  the 132 documents (after a build)
python3 -B checks/faults.py                 plants faults in copies; each must be noticed by its check
~~~

`compare.py --evaluator PROGRAM` also asks a built reference evaluator; `checks/build_reference.py FOLDER` builds one on Linux with OCaml 4.14 or later. While its rule for names is the earlier one, it is compared with `e3run --earlier`. When the pages change: read the change, bring text and quotations up to it, then pin the new digests in `checks/pins.json`.
