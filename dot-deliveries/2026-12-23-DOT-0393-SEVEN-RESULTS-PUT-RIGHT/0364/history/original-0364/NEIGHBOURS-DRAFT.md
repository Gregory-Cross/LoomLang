# Loom and its neighbours
Already using a tool below? Keep using it if it solves your problem. This is a comparison of goals, not a ranking.

**Where Loom stands (SOURCE).** Loom is an unfinished research language; its [README][loom] reports a partial reference evaluator and compiler, not a finished proof system.
The [Edition 3 draft][e3] describes an execution with two limits: work (rule-defined steps) and construction (new logical cells, not live RAM).
It specifies when a computation returns, stops without paying for the unaffordable operation, and what its record must say.
The aim is to check a different implementation against that specified behaviour. The playground and existing tests are not proof that all implementations agree.

## 1. Lean — proving mathematics
SOURCE: Lean is a language and proof assistant; a small checker validates the proof terms produced by its automation. [Manual, 2026-12-23][lean]
SOURCE: Other independently implemented checkers can read the same exported proof terms from a JSON-lines file. [Manual, 2026-12-23][lean]
INFERENCE: We share the goal of checkable evidence; Lean checks mathematical proofs, whereas Loom's current draft describes what a program does even when it runs out of budget.
Use Lean to write and check a mathematical proof today; proving theorems is a Loom goal, not a present capability.

## 2. LRAT — checking a solver's "impossible"
SOURCE: A Boolean satisfiability solver tries to find truth values that make a formula true; LRAT describes a proof that no such assignment exists. [2017 paper, 2026-12-23][lrat]
SOURCE: The format provides hints for checking the proof, and the paper implements certified checkers in Coq and ACL2. [2017 paper, 2026-12-23][lrat]
INFERENCE: We share the idea that evidence can be checked separately from the solver; Loom is concerned with execution records, not just certificates of impossibility.
Use a SAT solver with independently checked LRAT proofs when your problem is a Boolean contradiction; don't build a Loom interpreter for that.

## 3. Wasmtime — bounding an executing WebAssembly program
SOURCE: Wasmtime lets the host supply a budget called fuel, which is consumed during execution; running out triggers a trap. [Configuration, 2026-12-23][wasm]
SOURCE: Its operator prices are configurable, and consumed fuel may be reported imprecisely when a program traps. [Configuration, 2026-12-23][wasm]
INFERENCE: Both limit execution; Loom's E3 draft fixes two logical budgets and specifies refusal details, rather than just a runtime execution limit.
Use Wasmtime when you want to run a WebAssembly module and stop it from running indefinitely, without needing Loom's particular ledger.

## 4. Ethereum's EVM trace proposal — comparing implementations
SOURCE: EIP-3155 proposes a shared JSON format for recording EVM operations, including remaining gas and the operation's cost. [Proposal, 2026-12-23][evm]
SOURCE: It aims to help compare clients in tests; optional fields and recommended field order mean it is not a requirement to emit exactly the same bytes. [Proposal, 2026-12-23][evm]
INFERENCE: Both record steps for comparison; Loom's E3 draft specifies exact record bytes, with separate work and construction accounts.
Use existing EVM clients and their trace tools to debug a smart contract or compare Ethereum implementations; the tracing proposal remains Last Call. [Proposal, 2026-12-23][evm]

## 5. Resource Aware ML (RAML) — forecasting costs
SOURCE: RAML analyzes functional programs to infer formulas that bound resource use, for example in terms of input-list length. [2012 tool paper, 2026-12-23][raml]
SOURCE: The paper's tool measures heap cells, evaluation steps or programmer-provided ticks, and can fail to find a bound. [2012 tool paper, 2026-12-23][raml]
INFERENCE: Both describe resource use; a predicted upper bound is not a record of the exact costs of a particular run under Loom's fixed rules.
Try RAML's analysis for a supported functional program if a mathematical upper bound is what you need.

## 6. JSON Canonicalization Scheme (JCS) — giving data one spelling
SOURCE: RFC 8785 describes how to put supported JSON data into a repeatable byte representation for hashing or signing. [RFC, 2026-12-23][jcs]
SOURCE: It uses double-precision numbers and sorts object keys by UTF-16 code units. [RFC, 2026-12-23][jcs]
INFERENCE: Both projects specify how to serialize data; Loom's E3 draft keeps natural numbers exact and sorts by UTF-8 bytes, and its record has execution rules too.
Use JCS for interoperable hashing or signatures of compatible JSON, not as a checker of program behaviour.

## 7. Reproducible Builds — giving software artifacts repeatable bytes
SOURCE: The project defines a reproducible build as producing identical specified artifacts from the same source, environment and instructions. [Definition, 2026-12-23][rb]
SOURCE: Comparison is of those artifacts' bytes, often using hashes; logs are not ordinarily included. [Definition, 2026-12-23][rb]
INFERENCE: Both use byte comparison; reproducing an executable does not establish that its output is right, while a Loom run record requires its own check.
Use reproducible-build techniques to verify that a software package can be recreated from its specified inputs.

**Bottom line (INFERENCE).** If two tools agree on bytes, they might still share a mistake. The interesting question for Loom is whether an independently checked result, resource account and record can all be tied to the same program.

[loom]: https://github.com/Gregory-Cross/LoomLang/blob/3208040f034c5e68302cc7f29de4a9c4fd25dd5a/README.md
[e3]: https://github.com/Gregory-Cross/LoomLang/blob/3208040f034c5e68302cc7f29de4a9c4fd25dd5a/compiler/m2/editions/E3/EDITION.md
[lean]: https://lean-lang.org/doc/reference/latest/External-Kernels/
[lrat]: https://www.cs.cmu.edu/~mheule/publications/lrat.pdf
[wasm]: https://docs.wasmtime.dev/api/wasmtime/struct.Config.html#method.consume_fuel
[evm]: https://eips.ethereum.org/EIPS/eip-3155
[raml]: https://www.cs.cmu.edu/~janh/assets/pdf/HoffmannAH12a.pdf
[jcs]: https://www.rfc-editor.org/rfc/rfc8785.html
[rb]: https://reproducible-builds.org/docs/definition/
