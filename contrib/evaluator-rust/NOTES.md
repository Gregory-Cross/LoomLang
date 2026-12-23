# Notes for continuing this work

These notes let a new session go on from here. The results are in `REPORT.md`.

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
- Commit and push only files in this folder, on the branch `evaluator-rust-update`. Leave the other
  branches alone. No pull request.
- `REVIEW.md` describes the version at commit `289d934`. Do not edit it.

## What is where

| File | Contents |
|---|---|
| `src/json.rs` | the JSON reader, at most 64 open arrays and objects |
| `src/document.rs` | document rules, names, scopes, slots |
| `src/admission.rs` | grounds, reports, walk bounds, the B14 screen |
| `src/prices.rs` | every price |
| `src/code.rs`, `src/machine.rs` | the program with numbers for names, and the run |
| `src/nat.rs`, `src/value.rs` | naturals without a size limit, values of any depth |
| `src/memory.rs` | a count of the memory in use, the only unsafe code |
| `compare/build_reference.py` | builds the reference on Linux and checks it against its suites |
| `compare/evaluators.py` | runs both evaluators, puts the answers in one form |
| `compare/edition.py`, `compare/starts.py` | test 1, with the starts of edition 3 that stand elsewhere in the repository |
| `compare/exact_grant.py` | runs with exactly the work and construction they need, and with one unit less |
| `compare/generate.py`, `compare/random_programs.py` | test 2 and the counts of test 3 |
| `compare/refusals.py` | documents with faults in them (more than was asked) |
| `compare/reader.py` | texts that the JSON reader refuses: the byte and the pointer |
| `compare/deep_and_long.py` | test 4 and the speed |
| `compare/small_cases.py` | the bounds of the walks and the unclear rules, one small document each |
| `compare/planted_bugs.py` | the planted bugs of test 3, in temporary copies, and the edition's price controls |
| `REPORT.md` | the results, the unclear rules, the speed |

To run everything, with the arguments that `REPORT.md` is based on:

```
cargo build --release
cargo test --release
export LOOM_REFERENCE=<the executable that build_reference.py prints>
python3 -B compare/edition.py
python3 -B compare/small_cases.py
python3 -B compare/exact_grant.py 1500 95000000
python3 -B compare/deep_and_long.py
python3 -B compare/random_programs.py 5000 0
python3 -B compare/refusals.py 12000 0
python3 -B compare/reader.py 10000 0
python3 -B compare/planted_bugs.py
```

Each script ends with exit code 0 only when all of it passes and nothing that it should count is
missing.

## State

The first version, commit `289d934`, is done and was reviewed (`REVIEW.md`). An update is under way
on the branch `evaluator-rust-update`. It starts from the finished review and holds `main` of
Gregory-Cross/LoomLang at `93fdc26`, whose pages of edition 3 changed. The reference is rebuilt from
it. The owner asked for one commit for each of these points:

1. Finding 1 of the review, tested with ⟨x,x⟩, ⟨x,x,x⟩ and ⟨x,0,x⟩, 200,000 levels and a stack of 1 MB.
2. Finding 2: refuse more than 64 open arrays and objects.
3. Accept only the labels `K0` and `H0`.
4. Findings 3 and 5.
5. Any other new rule that is not met yet.

Findings 4, 6, 7 and 8 are only noted. Then all tests are repeated, 10,000 new programs of the
scripts on the branch `review-tools` among them, and `REPORT.md` is brought up to date. The event
record is not begun.

## Rebuilding the reference

It needs `nix`, which the cloud container has, and a folder outside the repository. OCaml 5.5.2 and
GCC 16.2.0 are the versions that the Windows build pins.

```
NAME=nixos-27.05pre1143916.23bf3288d87f
curl -sSL -o nixexprs.tar.xz https://releases.nixos.org/nixos/unstable/$NAME/nixexprs.tar.xz
mkdir tree && tar -xJf nixexprs.tar.xz -C tree --strip-components=1
nix-build tree -A ocaml-ng.ocamlPackages_5_5.ocaml -o ocaml
nix-build tree -A stdenv.cc -o cc
python3 -B <this folder>/compare/build_reference.py --ocaml $PWD/ocaml --cc $PWD/cc --out $PWD/reference
```

The archive has SHA-256 `843be4a22baeb71fda45ec93862ce05c074301eb61d21e93f0c36809f20abff1`.
The last command takes about 5 seconds, checks all 13 recorded suites, and prints the path of the
executable. With `--probe` it builds the image with diagnostics instead. `REPORT.md` says what it
keeps from `run.py` and what it replaces.

## Decisions

- Tail calls replace their activation, so a loop runs in constant memory. No function recurses over
  a document, a program or a value.
- An event counts its visit first, then: stop before the quote, test work, test construction,
  stop at the hold, pay, take the linked-exact sample, stop after commit.
- Output is one JSON line with sorted names. Exit codes: 0 ended or reported, 1 usage or file
  error, 2 refused, 3 a limit of this program (memory, or the length of the printed result).
- The limits are options: 4096 MiB of memory, 1024 MiB of result text. At a limit the line says
  that it is incomplete. That is not an answer about the program.
- Refusals name their kind (reader, document, walk, grounds, operand). Only the kind and the exact
  number of grounds are compared, not the wording.
- The comparison calls a program accepted when the reference enters its run.

## Unclear rules

`REPORT.md` has the table: twelve places, what the rules say, the reading chosen, and whether the
reference was seen to agree. `compare/small_cases.py` tests the first ten, and
`compare/deep_and_long.py` the last two.

## Pitfalls

- The reference takes minutes to check a definition with 100,000 sites, and its records grow with
  the number of waiting operands. Keep compared programs small, or give them a grant of zero.
- The reference wants the document's batch and start on its command line.
- A planted bug can make a loop endless, so the scripts give up on a run after a while.

## What is left

Nothing that was asked. If the work goes on:

1. The event record, once its new format is fixed. `src/machine.rs` has one function, `event`, that
   every priced step goes through.
2. A review by someone else. These are the author's own tests.
3. A build and a run on another system than Linux x86-64.
