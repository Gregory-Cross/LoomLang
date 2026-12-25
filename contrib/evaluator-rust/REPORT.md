# Report: an evaluator for edition 3 of Loom, in Rust

Made by [nnevess](https://github.com/nnevess) with Claude Code.

Unless a line says otherwise, every result comes from one run of the scripts in `compare/` on commit
`9d71fd1a472b`, started on 2026-12-24 15:03:40 UTC on Linux x86-64 with 4 processors and Rust 1.97.0.
*By hand* means a run of the same source that none of these scripts repeats. The rules and the
reference are those of commit `8ba9ad834246` of Gregory-Cross/LoomLang. These are the author's own
tests.

There are two reviews. What changed after them has none yet.

- [`REVIEW.md`](https://github.com/nnevess/LoomLang/blob/4516bea51b8f3814b5ca9dbfc77491e4f34cb919/contrib/evaluator-rust/REVIEW.md)
  reviews the first version, commit `289d934`, which printed no event record.
- [`RECORD-REVIEW.md`](https://github.com/nnevess/LoomLang/blob/7586dc1fc1360c0735910a2ec95713b8f79c19b1/contrib/evaluator-rust/RECORD-REVIEW.md)
  reviews the event record, on commit `22c0fe1`.

## Words

- *Start document*: a JSON text that fixes one run: a program, its input and a grant.
- *Reader*: the part that turns the bytes of a document into JSON values, before any rule about
  programs applies.
- *Grant*: the two naturals that a run may spend at most, one of *work* and one of *construction*.
- *Event*: one priced step of a run, such as one addition. What a run has *paid* is the sum of the
  prices of its events.
- *Cut*: the end of a run whose next event costs more than is left of the grant.
- *Ground*: one independent reason not to enter a run. One ground gives a report. Several give a
  refusal with their number.
- *Observer*: `ordinary`, or `linked-exact`, which also gives the price of one selected event and what
  was left right after it.
- *Event record*, or *record*: lines of JSON, one for each event of a run and for each step between
  two events, and a last one for its end. The tests of the edition compare them byte for byte.
- *Reference*: the OCaml evaluator in `reference/ocaml`, built here for Linux.
- *Accepted*: the reference enters the run of the program.
- *Levels*: a text is nested *n* levels deep when at most *n* of its brackets are open at once.
- *Process stack*: the memory in which a program keeps its unfinished function calls. Code that calls
  itself once per level of a deep value can run out of it.
- *Finding n*: entry *n* in the table of findings in `REVIEW.md`. *Record finding n*: finding *n* of
  `RECORD-REVIEW.md`.
- *SOURCE*: a rule says it, or a run showed it. *INFERENCE*: my own conclusion. *PROPOSED*: a
  suggestion. Results without a label are SOURCE.

E3 is `compiler/m2/editions/E3/EDITION.md`, PI is `reference/ocaml/PROGRAM-INPUT.md`, and the number
is the line.

## In short

- The evaluator runs both profiles of edition 3, `a3a-pair` and `a3b-pair`. It prints how the run
  ended, the result, and the work and construction paid. Called in a second way it prints the event
  record instead.
- It passes the tests of the edition: `PASS` on all 434 documents, and `PASS, renamed` when their
  batches and starts get other names. It also passes Gregory Cross's second set of tests,
  `contrib/second-set`.
- It gave the reference's answer in all 71,549 runs of my own tests, and in all 34,046 of the first
  review's scripts. It gave the right record in all 32,154 cases of `compare/record.py`.
- Findings 1, 2, 3 and 5 are corrected, and so are the record findings. Findings 4, 6, 7 and 8 are
  noted and not changed.
- A loop of 70,000,007 events takes about 1.6 to 2.1 seconds and 3 MiB.
- It is about 6,400 lines of Rust, tests included, about 2,300 of them for the record. It uses no
  other libraries and no floating point. No function recurses over a document, a program or a value.
  The only unsafe code is in `src/memory.rs`. It counts the memory in use, and ends a run that prints
  the record when there is none left.
- Of the twelve questions on which the rules had seemed unclear, none is open any more. About the
  record four points are open, in [`RECORD-QUESTIONS.md`](RECORD-QUESTIONS.md).
- It was not run on Windows itself. A build for Windows gave the right records under Wine.

## What changed since the reviews

| What | First version | Now | Commit |
|---|---|---|---|
| Finding 1: a deep value with one part in two places | The program crashed when it let the value go. | Freed without recursion. | `dcb4cc9` |
| Finding 2: more than 64 open arrays and objects | The document was run. | Refused, at the byte of opener 65. | `041155f` |
| New rule, E3 15: the labels `canonical` and `hash` | Any text was accepted. | Only `K0` and `H0`. | `6730c26` |
| Finding 3: long choice names | The name was kept again for every case number. The review's document `names` took 1,053 MiB. | It is kept once: 10 MiB. | `34eb492` |
| Finding 5: refusals by the reader | Some named the wrong byte, and none gave the place. | The byte and the JSON Pointer that PI 68 asks for. | `34eb492` |

A test for each row was written first, and the version before failed it. Every other new sentence of
the pages that concerns the answer already held. `compare/small_cases.py` has a small document for
each.

Findings 4, 6, 7 and 8 are under "Limits of this evaluator".

The event record came later. Its review led to these changes:

| Record finding | In the reviewed version | Now | Commit |
|---|---|---|---|
| 1: too little memory for a record | A signal ended the run. | Exit code 3, a message, and nothing on standard output. A record now needs little more memory than its own size, not up to twice as much. | `654f57d`, `2177df0` |
| 2: standard output that is open only for reading | On Unix the answer or the record was lost, with exit code 0. | A message and exit code 1. On Windows that needed no change. | `3b3088e` |
| 3: planted bugs that `compare/record.py` did not find | 3 of the review's 98. | It finds these too. | `d39ee77` |
| 4: an index of 2^32 or more, in a build for 32 bits | `get` gave a wrong field. | It gives the built-in none. | `627f5bb` |
| 5: more bytes on standard input than BYTES says | All of them were read first. | At most one byte more than BYTES is read. BYTES has to be in plain digits. | `e224031` |

Record findings 6, 7 and 8 were about `RECORD-QUESTIONS.md`, this report and comments in the code.

## Use

```
$ cargo build --release
$ target/release/loom-e3 ../../compiler/m2/editions/E3/mixed/MixA.json
{"end":"returned","paid":{"construction":4,"work":56},"result":"order.0(⟨⟩)"}
```

`--linked-exact` chooses the other observer. Without a file name, the document is read from standard
input.

The second way is that of the tests of the edition. It prints the event record:

```
$ target/release/loom-e3 KEY OBSERVER program-stdin BYTES < START.json
```

BYTES is the number of bytes of the document, OBSERVER is `ordinary` or `linked-exact`, and KEY is not
used.

Standard output has to be open for writing (see "Limits of this evaluator"). If a write to it fails
midway, as on a full disk, a part of the answer or of the record can be left there, with exit code 1.

| Exit code | When |
|---|---|
| 0 | the run ended, or has a report |
| 1 | the command, a file or a write failed |
| 2 | the document is refused, or BYTES is not its number of bytes in plain digits |
| 3 | a limit of this program was reached, or the memory was too small for the record |

## Repeating the tests

The scripts need Linux. The commands below were run on x86-64 with Rust 1.97.0, Python 3.13 and `nix`
2.34.

**Build the evaluator** and run its unit tests, in this folder:

```
cargo build --release
cargo test --release
```

**Build the reference** in an empty folder outside the repository. OCaml 5.5.2 and GCC 16.2.0 are the
versions that the Windows build pins.

```
NAME=nixos-27.05pre1143916.23bf3288d87f
curl -sSL -o nixexprs.tar.xz https://releases.nixos.org/nixos/unstable/$NAME/nixexprs.tar.xz
mkdir tree && tar -xJf nixexprs.tar.xz -C tree --strip-components=1
nix-build tree -A ocaml-ng.ocamlPackages_5_5.ocaml -o ocaml
nix-build tree -A stdenv.cc -o cc
python3 -B <this folder>/compare/build_reference.py --ocaml $PWD/ocaml --cc $PWD/cc --out $PWD/reference
```

The archive has SHA-256 `843be4a22baeb71fda45ec93862ce05c074301eb61d21e93f0c36809f20abff1`. The last
command takes about 5 seconds, checks all 13 recorded suites, and prints the path of the executable.
With `--probe` it builds the image with diagnostics instead. The repository has a way of its own by
now, in `docs/start/RUN.md`. It was not used here.

**Run the tests** in this folder, with the arguments that this report is based on. They take about 14
minutes.

```
export LOOM_REFERENCE=<the executable that build_reference.py prints>
python3 -B compare/edition.py                      # test 1
python3 -B compare/random_programs.py 5000 0       # tests 2 and 3
python3 -B compare/planted_bugs.py                 # test 3: the planted bugs and the controls
python3 -B compare/exact_grant.py 1500 95000000    # exactly enough, and one unit less
python3 -B compare/deep_and_long.py                # test 4 and the speed
python3 -B compare/refusals.py 12000 0             # documents with faults
python3 -B compare/reader.py 10000 0               # refusals by the reader
python3 -B compare/small_cases.py                  # the small documents
python3 -B compare/command.py                      # the command line, standard output and memory
python3 -B compare/record.py                       # the event record
python3 -B compare/test_evaluators.py              # how the scripts read a refusal
```

Each script ends with exit code 0 only when all of it passes and nothing that it should count is
missing.

## What works

### Test 1: the documents of the edition

All 180 examples, 20 derived predictions, 38 witnesses, 26 reports and 12 interruptions come out as
predicted. 438 runs were also compared with the reference, both the answer and the record, without a
difference. Predictions about the record are the number of events and the last event of the derived
predictions, the last row of the witnesses, and `S_interval`, the widths that a sum or a difference
can have before its size is known.

The repository keeps 1,070 more start documents of edition 3, under `compiler/m2/development`,
`reference/lean` and `reference/ocaml`. They ran 2,140 times on both evaluators, without a difference.
The Lean checks record the answer to 132 of them, and all 264 runs gave it.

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

In both profiles the programs paid all 18 priced rows of the edition. In `a3b-pair` they also reached
every outcome of an analysis (a branch, the else, the built-in none) and of a definition by rules (a
match, no match).

To show that the comparison can fail, `planted_bugs.py` planted 33 bugs, one at a time, in temporary
copies of the source. All 33 were found. The copy without a bug gave no difference. No bug was ever
planted in the source itself.

The edition also has 147 controls: which start must notice a price that is off by one, and how. 146
came out as predicted. The last one changes only the event record, which this script does not look at.

### Exactly enough, and one unit less

Every start of edition 3 in the repository and 3,000 new random programs ran with a grant of 20,000 of
each amount, the ordinary observer and no scheduled interruption. For 3,674 of them the run came to
its own end, having paid (*w*, *c*). These ran again on both evaluators, without a difference:

| Grant | Runs | What happened in all of them |
|---|---|---|
| (*w*, *c*) | 3,674 | the same end, result and amounts |
| (*w* − 1, *c*) | 3,674 | cut for work at the last event |
| (*w*, *c* − 1), if *c* > 0 | 2,690 | cut for construction at the last event that needs some |
| (*w* − 1, *c* − 1), if *c* > 0 | 2,690 | cut at that event too, for work if no event comes after it |

What each cut run has paid was worked out from the events of the reference's first run. A test of the
balance that is one unit too strict or too lax, planted by hand in copies, makes this comparison fail.

### Test 4: deep values, long loops and large numbers

These ran with a process stack of 256 KiB, and gave the answers and prices that `deep_and_long.py`
works out from E3-b on its own. They are NOT COMPARED with the reference. The same programs in a small
size are, without a difference. The three rows marked † also ran with 1 MiB. The first version crashes
on these three, and on the row after them, with either stack.

| Program | Size *n* | Events | Seconds | Peak MiB |
|---|---|---|---|---|
| a loop: *n* calls in the last position | 10,000,000 | 70,000,007 | 1.56 | 3 |
| two definitions that call each other *n* times, chosen by rules | 1,000,000 | 10,000,007 | 0.29 | 3 |
| 1 + 2 + … + *n*, where all *n* sums wait for the innermost call | 1,000,000 | 9,000,007 | 0.25 | 79 |
| a value nested 2*n* levels deep, printed in full | 1,000,000 | 11,000,008 | 0.65 | 201 |
| the same value in a call that no rule matches | 1,000,000 | 11,000,010 | 0.64 | 201 |
| the same value, taken apart again by rules | 1,000,000 | 20,000,011 | 0.66 | 140 |
| *x* becomes ⟨*x*,*x*⟩, *n* times, and is let go † | 200,000 | 2,000,008 | 0.08 | 21 |
| *x* becomes ⟨*x*,*x*,*x*⟩, *n* times, and is let go † | 200,000 | 2,200,008 | 0.09 | 24 |
| *x* becomes ⟨*x*,0,*x*⟩, *n* times, and is let go † | 200,000 | 2,200,008 | 0.08 | 24 |
| *x* becomes ⟨*x*,*x*⟩ without end, and is cut after *n* times | 200,000 | 800,002 | 0.05 | 21 |
| a number doubled *n* times | 100,000 | 1,000,008 | 0.14 | 3 |
| a number of *n* digits, read and printed | 1,000,000 | 2 | 0.66 | 9 |
| *n* tuples written inside each other, under *n* lets | 100,000 | 200,002 | 0.37 | 134 |
| a value of *n* cases inside each other, written in the document | 99,999 | 2 | 0.11 | 52 |
| an analysis with *n* branches, for a choice whose name has 10*n* letters | 10,000 | 9 | 0.02 | 10 |

Four of these ran at a time. The memory is that of the evaluator itself. (The first report gave 11 MiB
for small runs. That was the size of the Python process that started them.)

The review's two programs for finding 1, `lost` and `double`, were also run by hand on the reference.
It took 59 and 20 seconds, and gave the same answers and amounts. Their values are 66,000 and 74,999
levels deep.

No document of the table has more than 64 levels. Both evaluators accept 64 levels and refuse more, at
the same byte.

### The event record

`record.py` first starts the runner of the edition's tests, `compiler/m2/editions/E3/tests/run.py`. It
compares every record with the stored one, under both observers. It says `PASS` for all 434 documents,
and `PASS, renamed` when each gets another batch and start name.

Then `record.py` compares the exit code and every byte of the output with the stored record, or with
what the reference gives:

| Documents | Cases | Differences |
|---|---|---|
| the documents of the tests | 868 | 0 |
| the same, ended in every way at each of their first events | 16,870 | 0 |
| the start documents kept elsewhere, and again with odd labels and another end | 4,078 | 0 |
| random programs, and again in the same way | 8,000 | 0 |
| sums and differences of many widths, heads of rules on arguments of all sorts, and constants in and out of reach | 2,303 | 0 |
| very deep values, very long tuples and naturals, very deep heads, and wrong values of BYTES | 35 | 0 |

They end in every way that a start can. In copies of the source it planted 114 bugs, one at a time,
and found all of them.

`command.py` tries the command itself, in 24 cases: FILE, a name that is not UTF-8, wrong numbers for
BYTES, an input without end, standard output that is full or open only for reading, and too little
memory for a record.

By hand:

- Gregory Cross's second set of tests, `contrib/second-set`, has 70 more programs. Its `run.py` says
  `PASS`, since all 140 records are the stored ones. Its `public.py` says `ANSWERS ONLY`, the best
  that it can say, since all 140 answers of the first way are right too.
- With 1 GiB of address space, a loop without end that may spend 500,000 units of work gives its whole
  record of 977,001,678 bytes, the same as the reference's. With 1,000,000 units it ends with exit
  code 3 and nothing on standard output. The script is `limited.py` of the review of the record.
- Values nested 5,000 levels deep gave the same record as on the reference, of up to 339,077,323
  bytes, with a process stack of 128 KiB.
- In a build for 32 bits, `get` gave the right field or none for indices around 2^32 and 2^64.

### More than was asked

- 12,000 random documents, nearly all of them with one to three faults, gave the same refusal, report
  or run on both evaluators, with both observers. Each of the 21 causes in the table of E3-d was seen
  as the only ground.
- 97 texts written from the rule about the reader's refusals, and 8,659 different random texts, were
  refused at the same byte, with the same JSON Pointer, or read by both.
- 140 small documents test the limits of 100,000 on the walks, the order of the steps of an event, the
  new sentences of the pages, and the unclear rules below. Others are for what the random programs are
  too small for: fields up to index 65,536, heads of 7 and 28 constructors, and naturals of about
  4,000 binary digits that differ only at the end. Both evaluators give the answer that I worked out
  from the rules, this one also when the document is a file.

### With the tools of the first review

The scripts are those of the branch
[`review-tools`](https://github.com/nnevess/LoomLang/tree/78e7695ceb5b2dfaa7849e83af9ddf4c296cede0/contrib/evaluator-rust/review),
unchanged. They ran on the same commit. To run them, copy that folder here, next to `compare/`. Its
README has the commands.

| Script | Documents | Rust and reference differ |
|---|---|---|
| `campaign.py`, seeds from 81,000,000, 82,000,000, 83,000,000 and 84,000,000, 2,500 each | 10,000 new programs, 9,997 of them different | 0 |
| `bytes.py`: a byte or a piece damaged | 8,000 | 0 |
| `grid.py`: interruptions | 2,349 | 0 |
| `big.py`: numbers of up to 2,500 digits | 600 | 0 |
| `walks.py`: the limits of the walks | 10 | 1, in the words alone |
| `wide.py`: numbers near 2^64, 2^128 and 10^30 | 15 | 0 |
| `branches.py`: one document for each rare refusal, exit codes only | 29 | 0 |

The one difference that `walks.py` shows is a start with 100,001 grounds from `builtin_pool`. Both
evaluators refuse it for the same limit of 100,000. The reference now says so in other words, which
the script does not know. `compare/evaluators.py` knows them, and `small_cases.py` has such a start.

`campaign.py` now counts 0 documents under "nesting limit". Its programs include 4 with more than 64
levels, and both evaluators refuse them. They also refuse the 49 such programs among the 50,000 that
the review made with its own generator.

These scripts also ask a third evaluator, a model that the reviewer wrote before the rule about the
labels. It differs from both others on 1 program of `campaign.py` and 27 documents of `bytes.py`. In
each of them a label is not `K0` or `H0`, and both others refuse it for that.

## What was not run or not compared

- Windows itself, macOS, and processors other than x86-64: NOT RUN. A build for Windows was run by
  hand under Wine. It gave the right record in all 3,204 cases, 868 of them those of the edition's
  documents and the others from `record.py`. The runs with a process stack of 1 MiB copy the size that
  a program usually gets on Windows, and nothing else of Windows.
- The large sizes of test 4: NOT COMPARED, as said above. The reference would need hours for the
  longest (INFERENCE).
- The wording of refusals: NOT COMPARED. Compared were the kind of refusal, the number of grounds,
  and, if the reader refuses, the byte and the JSON Pointer. For other faults E3 89 leaves the place
  open.
- `suffix` in `checks.json`: NOT RUN. It has no start document. It tests a program that judges the
  last lines of a record.
- Records of more than 1 GiB: not printed, so NOT COMPARED.
- Profiles of other editions: NOT RUN. This evaluator refuses their names.
- Compiled Loom programs: NOT RUN.

## How the OCaml build was adapted

`compare/build_reference.py` copies `reference/ocaml` to a new folder outside the repository and uses
the copied `run.py` as it is.

- Kept: how `run.py` prepares the 18 sources and their hashes, the compile flags, the link order, the
  suites, the recorded size and SHA-256 of what each suite prints, and the starts that must be
  refused, with their messages.
- Replaced: the locks on the files of the Windows toolchain, the Windows link flags, the check of the
  Windows file format, and the comparison with the hash of the Windows executable.
- Compilers: OCaml 5.5.2 and GCC 16.2.0, the versions that the Windows build pins, from the nixpkgs
  channel `nixos-27.05pre1143916.23bf3288d87f`.

The logic of the evaluator did not change: the prepared sources have the hashes in `run.py`. All 13
recorded suites match in all 936 runs: 926 with exit code 0 and the recorded bytes on both output
streams, and 10 refused with the message that `run.py` asks for. The same holds for the second image
of `run.py`, the probe, which prints more diagnostics. The build also gives all predictions of test 1
above. The executable cannot have the hash of the Windows one, so nothing replaces that check.

No agent read `reference/ocaml/src` or a copy of it. The build script never shows the compiler's
messages, because they can quote the source.

## Where the rules were unclear

These are the twelve questions of the first report. *New* is a sentence that the pages got since then,
*old* one that was there and that I had missed or not cited. The reference was seen to do the same,
except for the bytes of row 11. For row 12 nothing enormous was compared.

| # | Question | This evaluator | Settled by |
|---|---|---|---|
| 1 | A declaration has the name of a built-in choice and repeats an earlier one. Is that one ground or two? | Two. | new, E3 118: "A declaration that does both gives two grounds" |
| 2 | May `builtin_pool` name a label twice? | Yes. Its grounds count each time. | new, E3 15: "A label may stand in it more than once, and each place is a root of its own." |
| 3 | Must `builtin_pool` hold the empty tuple and the built-in none? | No. | old, E3 15: "possibly empty", and "install any absent constant" |
| 4 | May a definition have no parameters? | Yes, if nothing calls it. | new, E3 19: "A definition other than the entry may have an empty parameter list." |
| 5 | May a definition or a variable of a pattern be named `entry`? | Yes. | old, PI 56 forbids it for sites and parameters, right after a sentence that names all four |
| 6 | A site is reached again while its own operands are evaluated. Which visit comes first? | The inner one. | new, E3 3: "the inner event has the lower number" |
| 7 | An interruption "after full hold", when the work can be paid and the construction cannot | The run is cut. | old, PI 137: "A stage never reached cannot fire." |
| 8 | Does a natural count in the walk over input and literals, which stops at 100,000? | Yes. | new, E3 118: "100,000 visits for the offered and literal roots together, with repetitions" |
| 9 | White space and a byte order mark in the JSON | Space, tab, LF and CR may stand around tokens. A mark is refused. | new, PI 18: "the reader skips spaces, tabs, LF and CR" |
| 10 | Must the document end with a line feed? | No, and more white space may follow. | new, E3 15: "spaces, tabs, LF and CR after the document are allowed and not needed" |
| 11 | Do the limits of 64 levels and 8,000,000 bytes belong to the language? | 64 levels: yes. The bytes: no, only to the input of a compiled program, so they are not applied. | 64 levels: old, PI 18: "Opener 65 gives a reader tool error." I had read it wrong (finding 2). The bytes: old, E3 15: "No corresponding new reference limit", confirmed by Gregory Cross on 2026-12-23. |
| 12 | A result shares parts so often that its full text is enormous. | The end and the prices are printed, the result is left out, and the exit code is 3. | new, E3 134: "A tool that can't write the answer ends the run as incomplete." |

So new sentences settle eight questions, and old ones settle four, row 11 with a clarification by
Gregory Cross.

## The limit of 8,000,000 bytes

This limit is not part of the language. Gregory Cross answered on 2026-12-23 that only the input of a
compiled program has it, that the words "No corresponding new reference limit" in E3 15 say so, and
that this evaluator is correct without it. The reference refuses longer documents, but by a limit of
its own tool: its argument `program-stdin` allows at most that many bytes (PI 10).

In runs by hand on the same source, the reference ran a document of 8,000,000 bytes and refused one of
8,000,001. This evaluator runs both, and one of 9,156,156 bytes in test 4.

## Speed on a long loop

The loop counts down from 10,000,000 to 0 by calling itself. Each round is a comparison, an analysis,
a subtraction and a call.

| Evaluator | Events | Seconds | Events per second |
|---|---|---|---|
| this one, three runs | 70,000,007 | 1.63, 1.67, 2.07 | 43, 42, 34 million |
| the reference | 7,007 | 0.76 | 9,200 |
| the reference | 14,007 | 1.02 | 13,700 |
| the reference | 28,007 | 2.60 | 10,800 |

The two are not alike: the reference writes a record of every event, and this evaluator writes none
here. At the reference's speed the long loop would take more than an hour (INFERENCE). If this
evaluator writes the record too, the last of these loops takes it 0.69 seconds (by hand).

Times on this machine are not steady. The first report gives 1.30 seconds for the long loop, and the
first review 1.04 to 1.34. Run by hand 14 times each, in turns, the first version took 1.29 to 2.22
seconds, the version before the record 1.24 to 2.79, and this one 1.36 to 3.16. So the clock can't
tell them apart. Counted with valgrind on a loop from 100,000, this one executes 0.4 % more
instructions than either.

The time grows with the number of rounds and the memory does not: a loop from 100,000,000, with
700,000,007 events, took 15.87 seconds and 3 MiB.

## Limits of this evaluator

The times for the first review's documents come from runs by hand.

- **Event record.** It is kept in memory until the run has ended, so that nothing of it is printed too
  early. `--memory-limit` does not hold for it. A record of more than 1024 MiB is not printed: the
  exit code is 3, with nothing on standard output. The same happens when an allocation of memory
  fails. But if the system itself ends the program for lack of memory, as Linux does in a container
  with a limit, it does so with a signal and without a message.
- **Standard output.** If it is closed (`>&-`), Rust opens `/dev/null` in its place. The answer or the
  record is lost, and the exit code is 0. On Windows the program still writes through Rust's own
  standard output, since a console there shows no signs such as ⟨ otherwise. An output that is open
  only for reading ends it with exit code 1 there too (by hand, under Wine).
- **Memory.** A run stops when it holds more than 4096 MiB (`--memory-limit`), with exit code 3, and
  says nothing about how the program ends. This is tested at each event. So it does not cover what is
  needed before the first event. And a list that is full is doubled in one step before the next test,
  so a run can take more than the limit for a moment (finding 4). On a machine with less memory, give
  a limit that leaves room for this, or the system may stop the program first.
- **Long results.** A result is left out when its text could be longer than 1024 MiB
  (`--result-limit`). The answer then says that it is incomplete, and the exit code is 3. The end and
  the prices still hold, also for the deep values of finding 1. The estimate counts some naturals one
  digit too long, so a result just below the limit can be left out too (finding 6).
- **Reading.** Reading and checking a document takes memory in proportion to its length, about 16
  times its bytes in the two largest documents of test 4. It has no limit of its own, but in the
  second way at most one byte more than BYTES is read.
- **Lets that a call never reaches.** Every call sets up places for the deepest nest of lets in its
  definition, also in branches that it does not take (finding 4). The review's document `dead`, with
  50,000 rounds and 20,000 such lets, takes 0.85 seconds. The review measured 0.01 with 10 of them.
- **Long names of definitions.** The name is copied for every parameter and rule (finding 7). A name
  of 1,000,000 letters with 20,000 parameters takes 1.05 seconds.
- **Long naturals.** A natural is converted to decimal each time it is printed (finding 8). One of
  100,000 digits, 500 times in a tuple, takes 6.75 seconds, and 0.03 if it is there once.
- **Length of naturals.** Twice as many digits take about 3 times as long to read and print: 0.08,
  0.23, 0.91 and 2.25 seconds for 250,000, 500,000, 1,000,000 and 2,000,000 digits.

## Lessons and new ideas

- Lesson: a test of deep values needs a value that holds one part in two places. Mine had none, so it
  missed finding 1, although the rules price "repetitions included".
- Lesson: Linux gives as the peak memory of a child process at least the size of the process that
  started it. `deep_and_long.py` now reads the peak of the evaluator itself, just before it ends.
- Lesson: on Unix, Rust takes a write to a standard output that is open only for reading for a
  success. If the program writes to it as to a file, it gets the error.
- PROPOSED: PI 20 wants to revisit the limit of 64 levels when "a reader without a fixed limit has a
  measured cost". The reader of the first version had none. It read, checked and ran a document of
  5,078,428 bytes, nested 200,006 levels deep, in 0.09 seconds (measured on commit `6182e0f`).
- PROPOSED: the second set of tests could use the small documents in `compare/small_cases.py`. It has
  no program with rules and none that is refused, and these have both, with the answer worked out from
  the rules.
