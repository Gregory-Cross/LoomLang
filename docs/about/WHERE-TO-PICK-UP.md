# Where to pick up

Loom is partway through its first slice. This page is for anyone who wants to continue it, fork it, or take one part of it.

## Make it runnable for others (small, and most useful first)

1. **Configurable paths.** `compiler/build.py:25-28` hard-codes the toolchain folder, the build root and a build-lock helper (`slot.py`) that is not in this repository. Read the paths from environment variables, and make the lock optional. `compiler/m1/machine/production_profile.py:5` and `reference/ocaml/tools/source-gate/compiler_tree.py:13` also pin the toolchain path.
2. **Drop the memory-cap wrapper.** The commands in `compiler/m1/**/README.md` run under a local memory-cap script (`run_capped.py`), which is not in this repository either. Make it optional.
3. **Publish the M1 input packet.** M1's five test programs (P1, P2, P4, P01 and P02) and their expected results come from a sealed packet that lives outside the repository (`compiler/m1/runtime/tests/make_inputs.py:24-28`). Without it, M1 cannot be rerun from a clone.
4. **Readable expected outputs.** Expected results are bound by SHA-256 (`reference/ocaml/BASELINE.json`, `run.py`). A few human-readable expected outcomes next to the program starts would help newcomers.
5. **Other platforms.** Everything assumes Windows x64 and MinGW. The reference evaluator is plain OCaml and is probably the easiest part to port. That has not been tried.
6. **`compiler/README.md` is out of date.** It still describes only the bootstrap.

## Finish the first native slice (M1)

`compiler/m1/OPEN-ITEM.md` lists what is owed before M1's final sign-off:
- **Cleanup witness:** evidence that the allocation-failure path releases everything it owns (cleanup to zero), and the internal transfers in the early-drop case;
- a **separate comparer and decoder** for compiled-versus-reference runs, independent of the code that produced the runs;
- **ten reader checks** on recorded structures, such as truncated relocation blocks and partial stream reads.

## Continue the reference evaluator

The evaluator specification (`docs/spec/`) is written in batches. The OCaml reference text ("text-first" pilots I1 to I4) has ported batches B2 to B4, B6, B8 and B14 to B16. The other batches are specified but not yet in the OCaml text.

The [source-coverage backlog](../../reference/ocaml/OPEN-ITEM.md#i5-guard-flow-closure) still tracks the I3b candidates. Codex C reviewed the gate rules and identity edits that closed the 77 inherited guard-flow findings. The patched stage has zero guard-flow rows against both I4 and I5. First-reported error order remains open despite the evaluator's local use of written order.

## Open design questions

DESIGN.md tags every open question `[open]` and indexes them in §24. The most important ones for a newcomer:
- **Surface syntax.** None has been chosen. Slice 1 planned a provisional notation, to be reviewed before anything was built on it (§19.4). The reference evaluator's tests use resolved JSON graphs; the milestone B driver reads a small bootstrap notation (`compiler/READER.md`).
- **The two theorems in §14.** Both are owed, and nothing is proved.
- **The Structural Representation Explorer (SRE).** It is shared by the optimizer and SkeinLab, and its build was deliberately deferred.
- **The C compiler and its version** for the generated-C backend (§19.3).

## Ideas that need no Loom at all

See [Ideas worth taking](IDEAS.md). Several of those ideas can be tried in an existing language or compiler. The gauge-and-loss test for caches, evidence-derived status, and the two-part lock are examples.

## Taking it further

The code and documents are MIT-licensed. If you build on any of it, an issue or a link back would be appreciated. Anyone willing to maintain the project is welcome to say so in the issues.
