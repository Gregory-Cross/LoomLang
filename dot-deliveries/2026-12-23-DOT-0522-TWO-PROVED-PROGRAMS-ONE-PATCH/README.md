# Edition 3 in Lean

This folder says in Lean 4 what a run of edition 3 is: which events it has, in which order, what each costs, how it ends and what its values are called. It proves theorems about these runs, and has a program, `e3run`, that is compared with the reference evaluator.

**Standing.** This text has no authority. What edition 3 means is said by its pages (`compiler/m2/editions/E3/EDITION.md` and what it cites) and by the reference evaluator (`reference/ocaml`). Where this text differs from them, that is a finding to report.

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
| `Names/Old`, `Names/Translate` | the earlier rule for names, that of editions 1 and 2, only for the comparison of the two |
| `Decode`, `../Main` | the reader of start documents (JSON) and the program `e3run` |

Each definition has the sentence of the page beside it, marked SOURCE. `CHOICES.md` lists the places where the pages left a choice, and which of them are settled.

## What is proved

For all programs of these definitions, admitted or not, unless it says otherwise; `THEOREMS.md` has each statement in words.

- Every run ends, in exactly one way (`run_exactly_one`).
- A run *finishes* if it returns or ends at a call that no rule matches. Finished runs with different allowances have the same result, events and price, and a run finishes exactly if its allowance covers the price in both kinds (`price_independent`, `finishes_iff_covers`). A larger allowance passes through the state of a refusal (`refused_agrees`).
- With a price at hand a run is refused exactly if its allowance doesn't cover it, and the kind it names is short (`cut_iff_short`, `cut_axis`). So one finished run tells what the program does on this input with every allowance (`Behaves`, `behaves_of_finished`).
- Allowance = paid + left (`account`). The request of a refused `get` doesn't tell its route (`get_route_hidden`).
- An admitted program never gets stuck on an input made of its choices (`admitted_never_malformed`).
- The k-th forming event makes value k (`kth_forming_event`). One name means one value, at every depth and at any two moments of a run, if the document's own names are in order (`one_name_one_value`).
- At every moment a number that the run made and still holds has at most as many digits as construction was paid so far (`made_number_paid`). The held formed values, each counted once, cost no more construction than was paid (`held_cost_paid`).
- The later events and the end don't need a formed value that is no longer held (`core_decides`, `dead_stays_dead`). This is said of the runs defined here: not of evidence already written or a sample already taken, and not of the store of a compiled run.
- Under the earlier rule for names a run has the same events, prices, balances and end, up to names (`two_ways_one_run`).
- Sound rules for proving what a program computes at what price (`Rules`), for runs without interruption, used for six programs (`Programs/`): the remainder by two, the sum of a tuple, the sum of the first numbers, a greatest common divisor, a search, and the check of a list of edges. For each, one statement `solves` about all its inputs: the edition lets program and input in, a covering allowance gives this value at exactly this price, and any other is refused. Under a schedule the run may be interrupted, but no other value comes out (`Solves.any_run`). Seven wrong versions of the first two are proved not to satisfy it.
- A lemma for loops by a call in last place (`Programs/Loop.lean`). To be proved for a use: that each of finitely many turns leads back to the start of the body with the same frames waiting, and at which price; and the answer and the price of the last stay in the body. The lemma gives this answer at the sum of the prices (`loop`). For an allowance given at the start of the body that is too small, `which_turn`, `loop_cut` and `loop_cut_last` say in which turn, or that in the last stay, it is refused. For a run of a whole program this is proved only if the allowance pays the way in and not all the turns that lead back (`program_loop_cut`). The lemma is used for the sum of a tuple, a second time beside the first proof, and for the loop over all edges in the shelf's program 09, helpers included (`Edges.edgesValid_computes`).

- First-hit minimality for the positive Pell equation, as an arithmetic theorem only: the first +1 convergent has both coordinates least among solutions with positive denominator (`Pell.firstHit_minimal`). No existence or program claim.

## What is only compared

That the definitions say what the pages say is no theorem. It rests on the quotations, on `CHOICES.md`, and on check 4: on 132 documents `e3run` gives the stored reference answers (`checks/expected.jsonl`), put into the new names, for events, rows, prices, balances, operands, names, ends, samples, and for refusals the cause or the number of grounds. The check also puts wrong and right forms of UTF-8 into a document and cuts files into lines in several ways. The reader, the cutting and the printing are not proved. Proved is only that the reader replaces no byte of the line it is given (`documentOfBytes_ok`). `e3run` also checks for each start that its names are in order, which `one_name_one_value` assumes. The audit in check 3 reads the six programs as documents (`checks/programs.jsonl`) and finds the programs of the theorems; it also finds the seven definitions of `Programs/Edges.lean` in the shelf's own document (`examples/09-shortest-walk/program.json`). The layout of that file is free; the order of its definitions is not, since a definition is looked for at its place.

## What is left out

The whole record: section E3-h of the edition describes it, and this text has none of it. It has events, end and sample, but no activations, no lines between the events, no fragments, origins, pending frames or start context. Failures of storage and delivery, and all limits of a machine. The place that a report or a message names. The check that arguments were paid for, and the binding check of the descriptor. Values are trees here, so `e3run` can take exponential time where a document shares values heavily. `CHOICES.md` has the details (4, 5, 6, 16, 17).

## Build and check

Needed: a clone of this repository, Python 3.9 or later, and `elan`, Lean's installer, which fetches the Lean that `lean-toolchain` names (4.34.0). There is no library besides Lean's own. Work in this folder. The commands are the same on Linux, macOS and Windows; where `python3` is unknown, write `py` or `python`. Run the checks after every change of the pages, the evaluator or this folder.

~~~
lake build                                  builds the theorems and .lake/build/bin/e3run
python3 -B checks/quotes.py                 1  every quotation stands in its page
python3 -B checks/pins.py                   2  EDITION.md and descriptor.json are the ones this text was read against
python3 -B checks/build.py [--fresh]        3  builds without a warning; no sorry, no axiom beyond Lean's three; the kernel again
python3 -B checks/compare.py                4  the stored answers for 132 documents (after a build)
python3 -B checks/faults.py                 plants faults in copies; each must be noticed by its check
~~~

Checks 1 and 2 only read files, need no Lean and take a second. Check 3 from nothing takes one to three minutes on one thread, check 4 a second after a build, the faults about a quarter of an hour one after the other; 2.5 GB of memory is enough for each. `checks/build.py` and `checks/faults.py` give Lean one thread; for `lake build` by hand set the environment variable `LEAN_NUM_THREADS` to 1 if memory is short. Each check ends with exit code 0 if it passes and 1 if not, and says what it found.

`compare.py --evaluator PROGRAM` also asks a built reference evaluator, and with `--starts checks/programs.jsonl` it does so for the six programs; `checks/build_reference.py FOLDER` builds one on Linux with OCaml 4.14 or later. An evaluator that still has the earlier rule for names is compared with `e3run --earlier`. When the pages change: read the change, bring text and quotations up to it, then pin the new digests in `checks/pins.json`.

## Shelf proofs

The complete typed finite shortest-walk return and positive mode-zero Pell return have separately stated soundness theorems; the latter has a conditional converse with correct rows. See THEOREMS.md.

- `LoomE3/Programs/Inverse.lean`: decomposes successful computations into exact priced constituents.
- `LoomE3/Programs/InverseExample.lean`: one example client of the inversion interface.
- `LoomE3/Programs/LocalEval.lean`: bounded local computation proof helper.
- `LoomE3/Programs/Pell.lean`: integer recurrence, adjacency and minimality mathematics.
- `LoomE3/Programs/Pell10/BadEntry.lean`: proves actual entry rejection when prerequisites fail.
- `LoomE3/Programs/Pell10/Converse.lean`: joins correct rows to a positive exact-priced return.
- `LoomE3/Programs/Pell10/Entry.lean`: proves successful entry initialization.
- `LoomE3/Programs/Pell10/Finish.lean`: proves the two recurrence answer formulas.
- `LoomE3/Programs/Pell10/InverseEntry.lean`: Inverseproves successful entry initialization.
- `LoomE3/Programs/Pell10/Join.lean`: composes typed certificates and loop results with mathematics.
- `LoomE3/Programs/Pell10/JoinRows.lean`: joins checked row prefixes to operational turns.
- `LoomE3/Programs/Pell10/Ladder.lean`: proofs of elementary multiplication and arithmetic helpers.
- `LoomE3/Programs/Pell10/LoopBridge.lean`: typed value encoder and exact loop invariant.
- `LoomE3/Programs/Pell10/PellLocal.lean`: instantiates the bounded local evaluator.
- `LoomE3/Programs/Pell10/PellWhole.lean`: complete typed positive return soundness.
- `LoomE3/Programs/Pell10/Period.lean`: first return period and row characterization.
- `LoomE3/Programs/Pell10/Reject0.lean`: actual rejection for first order case.
- `LoomE3/Programs/Pell10/Reject1.lean`: actual rejection for second order case.
- `LoomE3/Programs/Pell10/Reject2.lean`: actual rejection for third order case.
- `LoomE3/Programs/Pell10/RejectSites.lean`: named resolved expressions used in local guards.
- `LoomE3/Programs/Pell10/RoadComparison.lean`: compares backward and forward proof interfaces.
- `LoomE3/Programs/Pell10/Shelf10.lean`: complete resolved program 10 constructor.
- `LoomE3/Programs/Pell10/ShelfAudit.lean`: decoder agreement for complete program 10.
- `LoomE3/Programs/Pell10/SiteSearch.lean`: bounded expression-site selector.
- `LoomE3/Programs/Pell10/Turn.lean`: interior transfer and terminal transfer.
- `LoomE3/Programs/Shortest/ArrayGuards.lean`: mask and potential array guards.
- `LoomE3/Programs/Shortest/ConverseGuards.lean`: conditional forward bridge from finite tail.
- `LoomE3/Programs/Shortest/Fields.lean`: typed checks of finite input fields.
- `LoomE3/Programs/Shortest/FiniteGuards.lean`: sound finite-mode guard decomposition.
- `LoomE3/Programs/Shortest/FiniteLoop.lean`: edge iteration and finite inequalities.
- `LoomE3/Programs/Shortest/Helpers.lean`: local comparison and edge helpers.
- `LoomE3/Programs/Shortest/Join.lean`: typed graph input, potential certificate and join interface.
- `LoomE3/Programs/Shortest/JoinR1.lean`: conditional soundness using local evidence.
- `LoomE3/Programs/Shortest/JoinR2.lean`: strengthened conditional soundness.
- `LoomE3/Programs/Shortest/LocalEdge.lean`: exact computation of local edge predicates.
- `LoomE3/Programs/Shortest/MaskLocal.lean`: closure and mask test computations.
- `LoomE3/Programs/Shortest/OuterGuards.lean`: outer branch and guard composition.
- `LoomE3/Programs/Shortest/ShelfSound.lean`: whole finite shortest-walk return soundness.
- `LoomE3/Programs/Shortest/ShortestShelf.lean`: complete resolved program 09 constructor.
- `LoomE3/Programs/Shortest/WalkInvariant.lean`: indexed walk traversal invariant.
- `LoomE3/Programs/Shortest/WalkLoop.lean`: bounded walk loop semantics.
- `LoomE3/Programs/Shortest/WalkMath.lean`: graph walk costs and potential inequality mathematics.
