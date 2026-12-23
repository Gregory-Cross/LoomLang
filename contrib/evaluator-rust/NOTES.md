# Notes for continuing this work

These notes let a new session go on from here. The final account will be `REPORT.md`.

Words used below:

- *event*: one reached, priced step of a run.
- *ground*: one independent reason not to enter a run.
- *reference*: the OCaml evaluator in `reference/ocaml`, built for Linux outside the repository.
- *slot*: a position in the list of values that one activation holds.

## The task in short

An evaluator for edition 3 in Rust, in `contrib/evaluator-rust/` only. No existing file changes.
It takes a start document and prints how the run ended, the result, and the work and construction
paid. It leaves out the event record.

Standing rules:

- Work from `EDITION.md` and `REFERENCE.md` of E3, `PROGRAM-INPUT.md`, and the pages in
  `docs/spec/evaluator/`. Open a page there when its rule is being written. Search
  `B21-COVERAGE-REGISTER.md`, do not read it whole.
- Nobody reads `reference/ocaml/src` or a copy of it, not even to explain a mismatch. The same
  goes for files that quote it: `reference/ocaml/tools/written-order`,
  `reference/ocaml/tools/source-gate`, and the build logs. On a mismatch, go back to the written
  rules. The reference's printed records and messages may be read.
- One rule area at a time: write it, test it, commit it.
- Commit and push only files in this folder, on the branch `claude/trusting-gates-5wseex`. No pull
  request.

## What is where

| File | Contents |
|---|---|
| `src/json.rs` | the JSON reader, any depth |
| `src/document.rs` | document rules, names, scopes, slots |
| `src/admission.rs` | grounds, reports, walk bounds, the B14 screen |
| `src/prices.rs` | every price |
| `src/code.rs`, `src/machine.rs` | the program with numbers for names, and the run |
| `src/nat.rs`, `src/value.rs` | naturals without a size limit, values of any depth |
| `src/memory.rs` | a count of the memory in use, the only unsafe code |
| `compare/build_reference.py` | builds the reference on Linux and checks it against its suites |
| `compare/evaluators.py` | runs both evaluators, puts the answers in one form |
| `compare/edition.py` | test 1 |
| `compare/generate.py`, `compare/random_programs.py` | test 2 and the counts of test 3 |
| `compare/refusals.py` | documents with faults in them (more than was asked) |
| `compare/small_cases.py` | the bounds of the walks and the unclear rules, one small document each |
| `compare/planted_bugs.py` | the planted bugs of test 3, in temporary copies |

To run: `cargo build --release`, `cargo test --release`, then
`LOOM_REFERENCE=<reference executable> python3 -B compare/<script>.py`.

## State

| Part | State |
|---|---|
| Step 0, the reference on Linux | done: all 13 recorded suites, 904 runs, match byte for byte, with no change to its logic |
| Evaluator | done for both profiles |
| Test 1 | passes: 200 examples and predictions with both observers, 26 reports, 12 interruptions |
| Test 2 | passes: 1,500 accepted programs for a3a-pair and 1,495 for a3b-pair, no difference |
| Test 3 | outcomes are counted; 20 of 20 planted bugs are found, none without a bug |
| Refusals | 12,000 documents with both observers, no difference, all 21 causes seen alone |
| Small cases | 46 of 46: both evaluators give the answer worked out from the rules |
| Test 4, speed, `REPORT.md` | not done |
| Push | refused by GitHub with 403: the Claude GitHub App has no write access. Commits are local |

## Rebuilding the reference

1. OCaml 5.5.2 and GCC 16.2.0, the versions that the Windows build pins, came from the nixpkgs
   channel `nixos-27.05pre1143916.23bf3288d87f`: unpack its `nixexprs.tar.xz`, then
   `nix-build TREE -A ocaml-ng.ocamlPackages_5_5.ocaml` and `nix-build TREE -A stdenv.cc`.
2. `python3 -B compare/build_reference.py --ocaml PREFIX --cc PREFIX --out NEW_FOLDER`. It copies
   `reference/ocaml` out of the repository and imports the copy's `run.py`. It keeps that file's
   preparation of the sources, hashes, compile flags, link order, suites and recorded hashes. It
   replaces only the Windows toolchain and link locks, the Windows link flags, the check of the
   Windows file format, and the comparison of the executable's own hash. With `--probe` it builds
   the image with diagnostics, whose recorded diagnostics match too.

## Decisions

- Tail calls replace their activation, so a loop runs in constant memory. No code recurses.
- An event counts its visit first, then: stop before the quote, test work, test construction,
  stop at the hold, pay, take the linked-exact sample, stop after commit.
- Output is one JSON line with sorted names. Exit codes: 0 ended or reported, 1 usage or file
  error, 2 refused, 3 a limit of this program (memory, or the length of the printed result).
- The limits are options: 4096 MiB of memory, 1024 MiB of result text. At a limit the line says
  that it is incomplete. That is not an answer about the program.
- Refusals name their kind (reader, document, walk, grounds, operand). Only the kind and the exact
  number of grounds are compared, not the wording.
- The comparison calls a program accepted when the reference enters its run.

## Unclear rules and the reading chosen

The last column says whether the comparison has shown the reference to agree.

| Question | Reading chosen | Reference |
|---|---|---|
| A declaration that redeclares a built-in and also repeats an earlier name | Two grounds. E3-d counts "each built-in redeclaration and each declaration repeating an earlier name separately". `PROGRAM-INPUT.md` line 62 reads more like one | agrees (my first draft counted one) |
| A label twice in `builtin_pool` | Allowed. Its grounds count once per occurrence | agrees |
| A definition without parameters that nothing calls | Allowed | agrees |
| When a visit is counted | At the event, after its operands | agrees |
| White space and byte order mark in the JSON | Space, tab, LF and CR between tokens. A mark is refused | agrees |
| The limits of 64 open containers and 8,000,000 bytes | Limits of the reference's reader, not of the language. Not applied here | differs on purpose |
| A stop at the hold when construction does not fit | The run is cut. There is no hold to stop at | agrees |
| Profile names other than the two of edition 3 | Refused as a document error, since other editions are out of scope | not compared for older profiles |
| A definition or a pattern variable named `entry` | Allowed. Only sites and parameters are excluded | agrees |
| Whether a natural counts as a visit in the walk over the roots | Yes | agrees |
| A result whose text is enormous because parts are shared | Prices and end are printed, the result is left out, exit 3 | not compared |
| The predicted number of events in `checks.json` | Not printed here. The reference gives all 20 predicted numbers | - |

## Pitfalls

- The reference takes minutes to check a definition with 100,000 sites, and its records grow with
  the number of waiting operands. Keep compared programs small, or give them a grant of zero.
- The reference wants the document's batch and start on its command line.
- A planted bug can make a loop endless, so the scripts give up on a run after a while.

## What is left

1. Test 4: JSON nested over 64 levels and deep values (Rust only, not compared), long loops, speed.
2. `REPORT.md`, with the output of one last run of every script.
3. Push, once GitHub access is repaired.
