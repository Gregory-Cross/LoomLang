# Where to pick up

Loom rests in this form, partway through the first slice of its design. This page is for anyone who wants to continue it, fork it, or take one part of it.

## Make it runnable for others (small, and most useful first)

1. **Configurable paths.** `compiler/build.py:25-28` hard-codes the toolchain folder, the build root and a build-lock helper (`slot.py`) that is not in this repository. Read the paths from environment variables, and make the lock optional. `compiler/m1/machine/production_profile.py:5` and `reference/ocaml/tools/source-gate/compiler_tree.py:13` also pin the toolchain path.
2. **Drop the memory-cap wrapper.** The commands in `compiler/m1/**/README.md` run under a local memory-cap script (`run_capped.py`), which is not in this repository either. Make it optional.
3. **Publish the M1 input packet.** M1's five test programs (P1, P2, P4, P01 and P02) and their expected results come from a sealed packet that lives outside the repository (`compiler/m1/runtime/tests/make_inputs.py:24-28`). Without it, M1 cannot be rerun from a clone.
4. **Readable expected outputs.** Expected results are bound by SHA-256 (`reference/ocaml/BASELINE.json`, `run.py`). A few human-readable expected outcomes next to the program starts would help newcomers.
5. **Other platforms.** The compiler assumes Windows x64 and MinGW. The reference evaluator [builds on Linux](../start/RUN.md#the-reference-evaluator-on-linux) and gives the recorded output of all 13 suites there, but its own runner, `run.py`, works only on Windows.
6. **`compiler/README.md` is out of date.** It still describes only the bootstrap.

## What remains after the first native slice (M1)

The [M1 gate ledger](../../compiler/m1/OPEN-ITEM.md#m1-gate-closure-at-the-partial-tier) records PARTIAL closure for one bound edition.
- The development good twin shows the internal ownership transfers. The separate Stage witness counts for cleanup at PARTIAL. Production 076 remains **UNRESOLVED**.
- The independent comparer and decoder cover 95 production and three development captures. Of those 98, 97 agree and one remains unresolved.
- The ten recorded reader checks are met, with the COFF check limited to linked layout and extent. Physical decoding, live OS checks and full independent qualification remain separate work.

## Continue the reference evaluator

The evaluator specification (`docs/spec/`) is written in batches. The OCaml reference pilots I1 to I4 cover B2 to B4, B6, B8 and B14 to B16. [I5](../../reference/ocaml/README.md#text-first-i5-candidate) adds partial B13 certificate checks and bounded runs, with author evidence only. Its 16 extra author controls are separate from the case pages.

The [suite table](../../reference/ocaml/README.md#suites) lists fixed starts and runs. The [program input contract](../../reference/ocaml/PROGRAM-INPUT.md#tuple-inputs-and-tuple-operations) lists reader profiles such as `a2-pair`, which is not a separate suite. Neither list is a claim of independent review or whole-batch conformance; see the [receipt and standing](../../reference/ocaml/README.md#receipt-and-standing).

The [source-coverage backlog](../../reference/ocaml/OPEN-ITEM.md#i5-guard-flow-closure) still tracks the I3b candidates. Codex C reviewed the gate rules and identity edits that closed the 77 inherited guard-flow findings. The patched stage has zero guard-flow rows against both I4 and I5. Other candidates remain open (8,815 against I4 and 2,073 against I5). First-reported error order remains open despite the evaluator's local use of written order.

## Open design questions

DESIGN.md tags every open question `[open]` and indexes them in §24. The most important ones for a newcomer:
- **Surface syntax.** None has been chosen. Slice 1 planned a provisional notation, to be reviewed before anything was built on it (§19.4). The reference evaluator's tests use resolved JSON graphs; the milestone B driver reads a small bootstrap notation (`compiler/READER.md`).
- **The two theorems in §14.** Both are owed. The proofs in [reference/lean](../../reference/lean/E3/README.md) are about the rules of the editions and about programs, and take neither theorem's place.
- **The Structural Representation Explorer (SRE).** It is shared by the optimizer and SkeinLab, and its build was deliberately deferred.

The compiler choice is settled for now. Use GCC 16.2.0 for generated C ([DESIGN §19.3](../design/DESIGN.md)). [Revisit the choice](../design/DECISIONS.md) if a milestone needs another compiler or version. This choice alone does not establish qualification.

## Ideas that need no Loom at all

See [Ideas worth taking](IDEAS.md). Several of those ideas can be tried in an existing language or compiler. The gauge-and-loss test for caches, evidence-derived status, and the two-part lock are examples.

## Taking it further

The code and documents are MIT-licensed. If you build on any of it, an issue or a link back would be appreciated. Anyone willing to maintain the project is welcome to say so in the issues.
