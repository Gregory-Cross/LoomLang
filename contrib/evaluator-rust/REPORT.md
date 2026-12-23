# Report: an evaluator for edition 3 of Loom, in Rust

Unless a line says otherwise, every result comes from one run of the scripts in `compare/` on commit
`6182e0f9cf4e`, started on 2026-12-23 05:30:26 UTC on Linux x86-64 with 4 processors and Rust
1.97.0. These are the author's own tests. Nobody else has reviewed them.

## Words

- *Start document*: a JSON text that fixes one run: a program, its input and a grant.
- *Grant*: the two naturals that a run may spend at most, one of *work* and one of *construction*.
- *Event*: one priced step of a run, such as one addition. What a run has *paid* is the sum of the
  prices of its events.
- *Cut*: the end of a run whose next event costs more than is left of the grant.
- *Ground*: one independent reason not to enter a run. One ground gives a report. Several give a
  refusal with their number.
- *Observer*: `ordinary`, or `linked-exact`, which also gives the price of one selected event and
  what was left right after it.
- *Reference*: the OCaml evaluator in `reference/ocaml`, built here for Linux.
- *Accepted*: the reference enters the run of the program.
- *Levels*: a text is nested *n* levels deep when at most *n* of its brackets are open at once.
- *Process stack*: the memory in which a program keeps its unfinished function calls. Code that
  calls itself once per level of a deep value can run out of it.
- *SOURCE*: a rule says it, or a run showed it. *INFERENCE*: my own conclusion. *PROPOSED*: a
  suggestion. Results without a label are SOURCE.

## In short

- The evaluator runs both profiles of edition 3, `a3a-pair` and `a3b-pair`. It prints how the run
  ended, the result, and the work and construction paid.
- It gave the reference's answer in all 47,829 runs that were compared.
- A loop of 70,000,007 events takes 1.3 seconds and 11 MiB.
- It is about 3,700 lines of Rust, tests included, without other libraries or floating point. No
  function recurses over a document, a program or a value. The only unsafe code counts the memory in
  use (`src/memory.rs`).
- At twelve places the rules were unclear. They are listed below with the reading chosen.

## Use

```
$ cargo build --release
$ target/release/loom-e3 ../../compiler/m2/editions/E3/mixed/MixA.json
{"end":"returned","paid":{"construction":4,"work":56},"result":"order.0(⟨⟩)"}
```

`--linked-exact` chooses the other observer. Without a file name, the document is read from standard
input. The exit code is 0 when the run ended or has a report, 1 when the command or a file failed, 2
when the document is refused, and 3 when a limit of this program was reached.

To repeat the tests, build the reference with `compare/build_reference.py`, set `LOOM_REFERENCE` to
the executable that it prints, and run the other scripts in `compare/`. That takes about 5 minutes.
`NOTES.md` has the commands and what a new session needs to go on from here.

## What works

### Test 1: the examples and predictions of the edition

All 180 examples, 20 derived predictions, 38 witnesses, 26 reports and 12 interruptions come out as
predicted, in every part that this evaluator prints. 438 runs were also compared with the reference,
without a difference.

### Tests 2 and 3: random programs

| Profile | Programs made | Accepted | Runs compared | Differences |
|---|---|---|---|---|
| `a3a-pair` | 5,000 | 5,000 | 11,667 | 0 |
| `a3b-pair` | 5,000 | 4,984 | 11,665 | 0 |

Every program ran with both observers. Some ran once more with an interruption at their last event.
The grant is often exactly what the run needs, or one less. The outcomes with the ordinary observer:

| Outcome | `a3a-pair` | `a3b-pair` |
|---|---|---|
| returned a natural | 807 | 809 |
| returned a tuple | 642 | 488 |
| returned a case | 1,174 | 1,454 |
| failed: a call that no rule matches | 0 | 125 |
| cut for work | 1,727 | 1,529 |
| cut for construction | 400 | 330 |
| interrupted by the schedule | 250 | 249 |
| refused, because a call has the wrong number of arguments | 0 | 16 |

In both profiles the programs paid all 18 priced rows of the edition. In `a3b-pair` they also
reached every outcome of an analysis (a branch, the else, the built-in none) and of a definition by
rules (a match, no match).

To show that the comparison can fail, `planted_bugs.py` planted 20 bugs, one at a time, in temporary
copies of the source. All 20 were found. The copy without a bug gave no difference. No bug was ever
planted in the source itself.

The edition also has 147 controls: which start must notice a price that is off by one, and how. 146
came out as predicted. The last one changes only the event record, which this evaluator does not
print.

### Test 4: deep values, long loops and large numbers

These ran with a process stack of 256 KiB, and gave the answers and prices that `deep_and_long.py`
works out from E3-b on its own. They are NOT COMPARED with the reference. The same programs in a
small size are, without a difference. A control run by hand shows that the stack is small enough: a
Rust program that calls itself 100,000 times overflows it.

| Program | Size *n* | Events | Seconds | Peak MiB |
|---|---|---|---|---|
| a loop: *n* calls in the last position | 10,000,000 | 70,000,007 | 1.30 | 11 |
| two definitions that call each other *n* times, chosen by rules | 1,000,000 | 10,000,007 | 0.20 | 11 |
| 1 + 2 + … + *n*, where all *n* sums wait for the innermost call | 1,000,000 | 9,000,007 | 0.20 | 79 |
| a value nested 2*n* levels deep, printed in full | 1,000,000 | 11,000,008 | 0.52 | 201 |
| the same value in a call that no rule matches | 1,000,000 | 11,000,010 | 0.53 | 201 |
| the same value, taken apart again by rules | 1,000,000 | 20,000,011 | 0.55 | 140 |
| a number doubled *n* times | 100,000 | 1,000,008 | 0.12 | 11 |
| a number of *n* digits, read and printed | 1,000,000 | 2 | 0.58 | 11 |
| *n* tuples written inside each other, under *n* lets | 100,000 | 200,002 | 0.20 | 134 |
| a pattern of *n* constructors inside each other | 99,999 | 4 | 0.09 | 75 |

The last document is JSON nested 200,006 levels deep. With 28 constructors it has 64 levels, and
both evaluators accept it and agree. With 29 it has 66 levels, and only this evaluator accepts it.

### More than was asked

- 12,000 random documents, nearly all of them with one to three faults, gave the same refusal,
  report or run on both evaluators, with both observers. Each of the 21 causes in the table of E3-d
  was seen as the only ground.
- 49 small documents test the limits of 100,000 on the walks, the order of the steps of an event,
  and all but the last two of the unclear rules below. Both evaluators give the answer that I worked
  out from the rules.

## What was not run or not compared

- JSON nested over 64 levels, and the large sizes of test 4: NOT COMPARED, as said above.
- The wording of refusals: NOT COMPARED. Compared were the kind of refusal and the number of
  grounds.
- The event record: left out, as asked. So the predictions about it are NOT RUN for this evaluator:
  the number of events, the last event, `S_interval` and `suffix` in `checks.json`. The reference
  does give all 20 predicted numbers of events.
- Profiles of other editions: NOT RUN. This evaluator refuses their names.
- Compiled Loom programs, and any system other than Linux x86-64: NOT RUN.

## How the OCaml build was adapted

`compare/build_reference.py` copies `reference/ocaml` to a new folder outside the repository and
uses the copied `run.py` as it is.

- Kept: how `run.py` prepares the 18 sources and their hashes, the compile flags, the link order,
  the suites, and the recorded size and SHA-256 of what each suite prints.
- Replaced: the locks on the files of the Windows toolchain, the Windows link flags, the check of
  the Windows file format, and the comparison with the hash of the Windows executable.
- Compilers: OCaml 5.5.2 and GCC 16.2.0, the versions that the Windows build pins, from the nixpkgs
  channel `nixos-27.05pre1143916.23bf3288d87f`.

The logic of the evaluator did not change: the prepared sources have the hashes in `run.py`. All 13
recorded suites match, 904 runs with exit code 0 and the recorded bytes on both output streams. The
same holds for the second image of `run.py`, the probe, which prints more diagnostics. The build
also gives every prediction of test 1. The executable cannot have the hash of the Windows one, so
nothing replaces that check.

No agent read `reference/ocaml/src` or a copy of it. The build script never shows the compiler's
messages, because they can quote the source.

## Where the rules were unclear

E3 is `compiler/m2/editions/E3/EDITION.md`, PI is `reference/ocaml/PROGRAM-INPUT.md`, and the number
is the line. The readings are INFERENCE. In the last column, *agrees* means that the reference was
seen to do the same.

| Question | What the rules say | Chosen | Reference |
|---|---|---|---|
| A declaration has the name of a built-in choice and repeats an earlier one. Is that one ground or two? | E3 104 counts "each built-in redeclaration and each declaration repeating an earlier name separately". PI 62 names both in one item. | Two. My first draft counted one, the comparison showed the difference, and E3 104 decided it. | agrees |
| May `builtin_pool` name a label twice? | E3 13 keeps "path multiplicity" and does not mention the list itself. | Yes. Its grounds count each time. | agrees |
| Must `builtin_pool` hold the empty tuple and the built-in none? | E3 13: "Reserve empty tuple and option.0(empty)". E3 11: "possibly empty". | No. | agrees |
| May a definition have no parameters? | E3 15 asks for a "positive matching call arity", which is about calls. | Yes, if nothing calls it. | agrees |
| May a definition or a variable of a pattern be named `entry`? | E3 15 forbids it for sites and parameters. | Yes. | agrees |
| A site is reached again while its own operands are evaluated. Which visit comes first? | E3 3: "A visit counts reaches of one site across the run". | The inner one. An event gets its number when its operands are done. | agrees |
| An interruption "after full hold", when the work can be paid and the construction cannot | E3 122 does not mention the case. | The run is cut, because there never is a full hold. | agrees |
| Does a natural count in the walk over input and literals, which stops at 100,000? | `descriptor.json`, contract 36, says "visits". PI 68 says "entries". | Yes. | agrees |
| White space and a byte order mark in the JSON | PI 18 lists what the reader accepts and mentions neither. | Space, tab, CR and LF may stand between tokens. A mark is refused. | agrees |
| Must the document end with a line feed? | E3 11 asks for one in the framing for compiled programs, with "No corresponding new reference limit". | No. | agrees |
| Do the limits of 64 levels and 8,000,000 bytes belong to the language? | PI 18: "A provisional tool limit". PI 10 and E3 11 give the bytes. | No. This evaluator has neither. | differs on purpose |
| A result shares parts so often that its full text is enormous. | E3 116 wants "every repeated path expanded" and gives no limit. | The end and the prices are printed, the result is left out, and the exit code is 3. | not compared |

## Speed on a long loop

The loop counts down from 10,000,000 to 0 by calling itself. Each round is a comparison, an
analysis, a subtraction and a call.

| Evaluator | Events | Seconds | Events per second |
|---|---|---|---|
| this one, three runs | 70,000,007 | 1.29, 1.31, 1.30 | 54, 54, 54 million |
| the reference | 7,007 | 0.63 | 11,100 |
| the reference | 14,007 | 1.20 | 11,700 |
| the reference | 28,007 | 2.38 | 11,800 |

The two are not alike: the reference writes a detailed record of every event, and this evaluator
writes none. At the reference's speed the long loop would take about 2 hours (INFERENCE).

The time grows with the number of rounds and the memory does not: a loop from 100,000,000, with
700,000,007 events, took 13.00 seconds and 11 MiB.

## Limits of this evaluator

- A run stops when it holds more than 4096 MiB (`--memory-limit`), and a result is left out when its
  text is longer than 1024 MiB (`--result-limit`). The answer then says that it is incomplete, and
  the exit code is 3. After a stop at the memory limit it says nothing about how the program ends.
  When only the result is left out, the end and the prices still hold. On a machine with less
  memory, give a lower limit, or the system may stop the program first.
- Reading a document takes memory in proportion to its length, about 15 times its bytes in test 4,
  and has no limit of its own.
- The time to read and print a natural grows with the square of its number of digits. For a million
  digits it is 0.58 seconds.

## Lessons and new ideas

- Lesson: a crash of the tested program has to count as a fault. My random comparison first listed
  it as "not compared". I found that on rereading. No run was affected.
- PROPOSED: PI 20 wants to revisit the limit of 64 levels when "a reader without a fixed limit has a
  measured cost". This reader has no limit. It reads, checks and runs a document of 5,078,428 bytes,
  nested 200,006 levels deep, in 0.09 seconds.
- PROPOSED: one sentence in the rules for each unclear place above. `compare/small_cases.py` has
  small documents for them that the edition's own checks could use.
- PROPOSED: `run.py` could take the toolchain as an option, so that the recorded suites also run on
  Linux. `build_reference.py` shows that only the locks on Windows files are in the way.
