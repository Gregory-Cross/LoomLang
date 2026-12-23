# Loom

**New here?** This is a research prototype, not a finished language or compiler. [What actually runs](#a-first-result) · [Recorded Windows route](#recorded-windows-toolchain) · [Explore the design](docs/about/IDEAS.md).

Linux: [Build and run in ten minutes](LINUX-QUICKSTART.md). Writing a document: [Edit the actual first fixture](B2-T03.json) · [Own E3 start](START-E3.json) · [Edition 3 on one page](SHEET.md) · [Full edition](EDITION.md) · [Common error messages](QUICK-ERRORS.md).

Loom is an unfinished research language and compiler. In Loom, programs, theorems and compiled output are all entries in one store. Every fact about them is a *claim* that carries its own evidence. Loom has no types. What other languages pack into "type" is split into five separate views, called **facets**: meaning, effects, usage, representation and evidence. The design requires a plain reference way to run each definition, including a defined stop when resources are exhausted. A faster way to run it is allowed only when it brings evidence that it gives the same answers where it is used.

For a Python programmer: the focus here is not new numerical syntax; it is checking that a proposed alternative implementation preserves the declared meaning and observations, including resource accounting. For a proof-oriented reader: Loom aims to carry evidence alongside executable claims; it does not yet provide proved Loom theorems. Python and Lean can also model or reason about resource-limited computations; this is a difference in project focus, not a claim of superiority or replacement.

The longer-term aim, called **SkeinLab**, is to use the same representation machinery to fit hard problems to other structures, such as a geometry, and look for the mathematical signals and connections a fit reveals. A fit is a proposed description of a problem in another mathematical structure; finding one may reveal a useful connection even without a speedup. Exact reference semantics come first, the plain compiler second, and the optimizer last.

Loom is the work of one person, Gregory Cross, directing AI agents. No human wrote this version's code or its specification. It has gone through several iterations: the earlier ones took about a year, and this one, a clean-slate redesign run by a team of agents (Claude Code coordinating OpenAI Codex agents), took about ten weeks. This repository is published so the ideas and the work can be read, reused or continued. See [How Loom was built](docs/about/HOW-IT-WAS-BUILT.md) for the process, including what did not work.

The folder [playground](playground/README.md) is the exception: it is an outside contribution, and the paragraph above does not speak for it.

## Status

| Part | State |
|---|---|
| Design ([DESIGN.md](docs/design/DESIGN.md)) | Large and detailed. Every item is tagged `[decided]`, `[proposed]` or `[open]`. |
| Specification ([docs/spec](docs/spec/README.md)) | Evaluator rules written batch by batch, with fixed test cases. Draft. |
| Reference evaluator ([reference/ocaml](reference/ocaml/README.md)) | Runs. Covers natural numbers, calls, let, tuples and cases, rules, guards, admission, and division and comparison. PARTIAL: its README says which edition and starts were independently reviewed and which suites are the author's evidence only. |
| Native compiler, first slice ([compiler/m1](compiler/m1/README.md)) | Compiles five tiny test programs into Windows x64 programs, whose output matches the reference byte for byte. PARTIAL, with open items. |
| Native compiler, milestone 2 ([compiler/m2 ledger](compiler/m2/OPEN-ITEM.md)) | A-1a adds metered addition, subtraction and reads; A-1b adds ordinary calls and let. Both exited at PARTIAL for their measured scope. The ledger records their inherited nonpasses and evidence limits. |
| Playground ([playground](playground/README.md)), by SpysyWeeb on GitHub | A page that steps through runs of edition 3 in the browser. It is a second evaluator, for looking and learning: the edition's pages and the reference evaluator decide. |
| Surface syntax | **None chosen yet.** The reference evaluator reads programs as resolved JSON graphs, and the milestone B driver reads a small provisional notation. Illustrative design syntax has never run. |
| Proofs | "Nothing is proved in Loom" (DESIGN.md §14). The two main theorems are still owed. |

PARTIAL is the project's intermediate milestone bar: the required measurements pass, an independent review finds no open bug in the stated scope, and the receipt says what it does not claim. Inherited nonpasses are kept. [The M2 ledger](compiler/m2/OPEN-ITEM.md#a-1a-metered-add-and-sub-and-reads-in-the-compiled-path) records an owner exception: A-1a exited with the launcher finding F5 open; A-1b records its repair. No part of Loom has full acceptance.

## A first result

Run the [Linux teaching quickstart](LINUX-QUICKSTART.md), then edit the [same complete B2/T03 document](B2-T03.json). It returns 5 with work/construction grant (2,0); the current [E3 starter](START-E3.json) is a different profile. A work or construction shortage is a defined stop, not a crash. The resolved JSON is the actual input, not intended surface syntax.

## Recorded Windows toolchain

Use the [reference evaluator guide](reference/ocaml/README.md#build-and-run) for the separately pinned Windows x64 OCaml 5.5.2 / MinGW-w64 GCC distribution. No verified Windows fresh-install route is supplied; matching version numbers alone is insufficient. The recorded author B3 run on 2026-12-12 matched all 56 observer runs. That is not a claim that the Linux build reproduces the pinned Windows binary or that the native compiler builds from a fresh checkout. See [where to pick up](docs/about/WHERE-TO-PICK-UP.md).

## Design (not runnable syntax)

Read the [design ideas](docs/about/IDEAS.md) and [design text](docs/design/DESIGN.md). The intended language syntax is not implemented; the running examples are resolved JSON.

## History

Loom has been through several iterations. The earlier ones took about a year. The last of them, written in Rust from July to November 2026, is published at [Gregory-Cross/LoomLang-previous](https://github.com/Gregory-Cross/LoomLang-previous). It tried to build a compiler in a mathematical way:
- programs were assembled from a few standard building blocks, such as "do this, then that", "pair these" and "choose one of these" (a *categorical* intermediate form);
- what a value means was kept separate from how it is laid out in memory;
- each compiler stage could only be built from the fully checked output of the stage before;
- ownership of memory was tracked explicitly.

A research side, LoomLab, looked for structure in hard problems such as the travelling-salesman problem.

That version grew to over half a million lines of Rust and more than 4,000 test functions. It generated native x86-64 code in tests, but it never became a complete compiler from source text to native program. Its own guide says the main pipeline stopped before native code, and it relied on just-in-time compilation alone. A review by a separate AI session in early November 2026 found its central idea only thinly present in the code, and much of the effort going off the main path.

The owner restarted for three reasons:
- the project was not close to a working compiler to show, let alone a polished one;
- the JIT-only design was a dead end;
- the owner is not a language-design expert, and judged that the newest AI models could guide many of its design choices better.

The project then restarted from a clean slate, with a written design and specification first, and a small reference evaluator that every compiled run must match. No old code is copied wholesale: old work comes over only where the new design cites it.

## Reading guide

- [Ideas worth taking](docs/about/IDEAS.md): ten design ideas that stand on their own, explained in plain language with worked examples, plus a glossary of Loom's terms. **Start here if you're new.**
- [Design and specification, explained](docs/about/DESIGN-EXPLAINED.md): a long guided tour of the whole design, the specification and the code that runs today, in plain language, with notes for experts.
- [Front page](docs/design/FRONT-PAGE.md): a short worked introduction to representations ("gauge" and "loss").
- [DESIGN.md](docs/design/DESIGN.md): the full design. Start with §0 (reading guide) and §1 (the constructs).
- [docs/spec](docs/spec/README.md): the specification, draft evaluator rules with fixed test cases. [How we specify](docs/design/HOW-WE-SPECIFY.md) is one author's proposal for the method, never reviewed or adopted.
- [How Loom was built](docs/about/HOW-IT-WAS-BUILT.md): the AI-agent process, with numbers and lessons.
- [Where to pick up](docs/about/WHERE-TO-PICK-UP.md): open items and next steps.
- `AGENTS.md`, `.agents/`, `.claude/` and `.codex/`: the instructions the agents worked under.

## A note on paths

Many documents cite files as `C:\Users\...\.codex\reviews\<dated folder>\...` or `_relay\inputs\owner-record-...json`. Those are the team's sealed work folders and the owner's decision records, which are not in this repository. They are kept as provenance, and the links will not resolve for you. `ARCHIVE.md` names the private repository that holds the previous version. Its public copy is at [Gregory-Cross/LoomLang-previous](https://github.com/Gregory-Cross/LoomLang-previous).

## License

MIT, copyright Gregory Cross. See [LICENSE](LICENSE). Three skill folders under `.agents/skills/` each carry their own upstream MIT license, in `LICENSE-upstream.txt`.
