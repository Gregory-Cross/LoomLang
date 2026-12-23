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
- `REPORT.md` takes its numbers from the logs of one run of all scripts. Do not type a number by hand.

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
| `compare/small_cases.py` | the bounds of the walks, the unclear rules and the new sentences of the pages, one small document each |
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

The scripts of the review are on the branch `review-tools`. They need this folder's `compare/` and the
repository's `compiler/` beside them, so use a copy of that branch outside the repository, with links to
both. Set `LOOM_RUST` to this evaluator. For `campaign.py` the review took the seeds from 31 to 34
million, and this update those from 81 to 84 million, so take others.

## State

The first version, commit `289d934`, was reviewed (`REVIEW.md`). The update that the owner of this folder
asked for is done, on the branch `evaluator-rust-update`. It starts from the finished review and holds
`main` of Gregory-Cross/LoomLang at `93fdc26`, whose pages of edition 3 changed. The reference was rebuilt
from it.

| Point | Commit |
|---|---|
| Finding 1: ⟨x,x⟩, ⟨x,x,x⟩ and ⟨x,0,x⟩ with 200,000 levels and a stack of 1 MiB | `dcb4cc9` |
| Finding 2: more than 64 open arrays and objects are refused | `041155f` |
| Only the labels `K0` and `H0` | `6730c26` |
| Findings 3 and 5: each name kept once, the byte and the pointer of a refusal | `34eb492` |
| Every other new sentence of the pages has a small document. All of them already held | `a2e6023` |

Findings 4, 6, 7 and 8 are noted in `REPORT.md` and not changed, as asked.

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
- Refusals name their kind (reader, document, walk, grounds, operand). Compared are the kind, the exact
  number of grounds and, for the reader, the byte and the JSON Pointer. The wording is not. For a document
  that the reader accepts, E3 85 leaves the place open.
- The reader judges the bytes strictly in order, so the first fault is the one it names. A repeated name
  is refused at its closing quote.
- A tuple that holds a tuple or a case is always freed through the list in `free`, whoever else holds the
  part. Asking whether it is held once was the mistake of finding 1.
- The comparison calls a program accepted when the reference enters its run.

## Unclear rules

`REPORT.md` has the twelve questions of the first version, and the sentence that settles each. One half of
one is open: whether the limit of 8,000,000 bytes binds every evaluator. It is not applied. That is a
question for Gregory, and `REPORT.md` gives both sides.

## Pitfalls

- The reference takes minutes to check a definition with 100,000 sites, and its records grow with
  the number of waiting operands. Keep compared programs small, or give them a grant of zero.
- The reference wants the document's batch and start on its command line.
- A planted bug can make a loop endless, so the scripts give up on a run after a while.
- The reference needs 40 seconds for the start `deep` of `compiler/m2/development` with a grant of 5,000,
  so `compare/starts.py` gives it 1,000.
- The model of the review is older than the rule about the labels. It accepts labels that both evaluators
  refuse.
- Times on the cloud machine change by half from one minute to the next. To compare two versions, run them
  in turns.

## What is left

Nothing that was asked. If the work goes on:

1. Gregory's answer on the 8,000,000 bytes.
2. The event record, once its new format is fixed. `src/machine.rs` has one function, `event`, that
   every priced step goes through.
3. Findings 4, 6, 7 and 8.
4. A review of this version by someone else. `REVIEW.md` is about the first.
5. A build and a run on Windows, or on any system other than Linux x86-64.
