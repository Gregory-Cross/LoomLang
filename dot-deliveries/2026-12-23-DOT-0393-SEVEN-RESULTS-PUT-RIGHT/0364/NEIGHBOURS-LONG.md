# Loom and its neighbours
Already using one of the tools below? Keep using it if it solves your problem. This is a comparison of goals, not a ranking. Dates on outside links are dates accessed.

**Where Loom stands (SOURCE).** Loom is an unfinished research language; its [README][loom] reports a partial evaluator and compiler, and no proved Loom theorems.
For inputs admitted by the [Edition 3 draft][e3], the rules charge two budgets: work units for operations, and construction units for new logical data (a number's binary digits, for example).
These are neither CPU time nor live RAM: forming equal data again still incurs the prescribed formation charge, and discarded data do not refund it.
INFERENCE (hand example from [E3][e3], not a new run here): to add input 2 to literal 3, entry and two reads cost 3 work, and addition costs 29 work and 3 construction.
With grants (32,3), the example returns 5; with (31,3), it stops for lack of work, retaining the first 3 work charged but paying nothing for the addition.
The draft specifies both the observable answer or stop and the records of charged operations; checking another implementation against that contract is a goal, not a completed proof. No cross-tool experiment was run for this page.

## 1. Lean — proving mathematics
SOURCE: Lean is a programming language and proof assistant; every theorem is translated to a much smaller core theory, which a small checker (the kernel) checks. [Manual, 2026-12-23][lean]
SOURCE: Separately implemented checkers, some adapted from others, can check the same exported proof terms in a file with one JSON object per line. [Manual, 2026-12-23][lean]
INFERENCE: We share the goal of checkable evidence; Lean checks mathematical proofs, whereas Loom's current E3 draft specifies executions and resource stops.
Use Lean to write and check mathematical proofs today. [Manual, 2026-12-23][lean]

## 2. LRAT — checking a solver's "impossible"
SOURCE: A Boolean satisfiability solver looks for truth values that make a formula true, or reports that there are none; LRAT is a format for proofs of the second answer. [2017 paper, 2026-12-23][lrat]
SOURCE: The format provides hints for checking the proof; the authors implemented certified checkers in Coq and ACL2 (proof systems). [2017 paper, 2026-12-23][lrat]
INFERENCE: Both separate producing evidence from checking it; checking a Loom execution's charges and stops is a different obligation from certifying a Boolean contradiction.
Use a SAT solver with separately checked LRAT proofs if you need to certify a Boolean contradiction. [2017 paper, 2026-12-23][lrat]

## 3. Wasmtime — limiting WebAssembly execution
SOURCE: A host can switch on fuel in Wasmtime (it is off by default), a budget consumed during execution, so running out triggers an execution stop (trap). [Configuration, 2026-12-23][wasm]
SOURCE: Operator costs are configurable; although fuel bounds the call, the reported consumption at a trap may be imprecise. [Configuration, 2026-12-23][wasm]
INFERENCE: Both provide resource limits; E3 specifies a fixed two-account logical contract and its refusal record, not a claim that other runtimes cannot implement such rules.
Use Wasmtime to run a WebAssembly module with a fuel limit, without treating fuel as a wall-clock or all-resource guarantee. [Configuration, 2026-12-23][wasm]

## 4. Ethereum — executable rules and step records
SOURCE: Ethereum's execution specifications provide a runnable Python description of the rules and tests that generate fixtures for checking execution clients. [Project, 2026-12-23][eels]
SOURCE: EIP-3155, a tracing-format proposal in its final review stage (Last Call, with a deadline of 2025-03-01 that has passed), specifies operation records including gas and cost to help compare clients. [Proposal, 2026-12-23][evm]
INFERENCE: This is Loom's nearest neighbour here: Ethereum has an operation gas schedule (including state-dependent costs), with an [affordability check before deduction][gas]. Both have reference descriptions and step records; the EVM proposal permits optional fields and recommends field order, whereas E3 specifies exact record bytes for its own observations. [Proposal, 2026-12-23][evm]
Use EVM clients and trace tools to debug or compare Ethereum execution; matching operations need not mean identical trace bytes (INFERENCE from the optional fields). [Proposal, 2026-12-23][evm]

## 5. Resource Aware ML (RAML) — forecasting costs
SOURCE: RAML analyzes functional programs to infer polynomial formulas that bound resource use, for example in terms of input-list length. [2012 tool paper, 2026-12-23][raml]
SOURCE: Its described tool supports heap, evaluation-step or programmer-provided tick metrics; the analysis can fail to find a bound. [2012 tool paper, 2026-12-23][raml] A later version handles higher-order OCaml and user-defined inductive types in a supported fragment. [2016 report, short version POPL 2017, opened 2026-12-23][raml17]
INFERENCE: Both describe resource use; a predicted upper bound is not a record of the exact costs of a run under Loom's fixed rules.
Try the RAML analysis for a supported functional program when a mathematical upper bound is what you need. [2012 tool paper, 2026-12-23][raml]

## 6. JSON Canonicalization Scheme (JCS) — one spelling for data
SOURCE: RFC 8785 specifies a repeatable byte representation for compatible JSON, intended for hashing or signing. [RFC, 2026-12-23][jcs]
SOURCE: Its numbers are double-precision, and it advises writing larger or more exact ones as strings; keys are sorted by UTF-16 code units (one convention for sorting text). It is informational, not an Internet standard. [RFC, 2026-12-23][jcs]
INFERENCE: Both define data serialization; E3 instead keeps natural numbers exact and sorts keys by UTF-8 bytes. An encoding says how to write data, not whether the execution was right.
Use JCS for interoperable hashing or signatures of compatible JSON. [RFC, 2026-12-23][jcs]

## 7. CakeML — proving a compiler preserves meaning
SOURCE: CakeML is a functional language with a verified compiler. [Project, 2026-12-23][cake]
SOURCE: For successful compilation under the paper's machine and environment assumptions, generated code must follow source behaviour, allowing an earlier resource-limit stop (such as out-of-memory) after a matching I/O prefix. [Compiler paper §2.4, 2026-12-23][cakepaper] Later work adds a verified space-cost semantics; with a safe-for-space proof under the actual modeled limits, successful compilation and installed-machine hypotheses, the [theorem][cakethm] gives equality of behaviours, excluding that early stop. [2020 paper §6, opened 2026-12-23][cakespace]
INFERENCE: Both seek preservation of specified behaviour; Loom's rule that a compiled program may stop earlier only for a declared resource resembles CakeML's, but CakeML has a machine-checked theorem under hypotheses and Loom's compiler correctness is still owed. CakeML's costs concern space; E3 prices work and construction.
Use CakeML if its supported language and verified-compilation assumptions fit your application. [Project, 2026-12-23][cake]

**When to explore Loom (INFERENCE).** If your research question is whether different implementations agree on a resource-limited computation's result, charges and record, start with the [E3 draft][e3] and [reference-evaluator instructions][loom]; not as a replacement for a mature tool.
The longer-term [SkeinLab aim][loom] is to look for useful mathematical connections by fitting problems to other structures. Neither that research direction nor matching record bytes proves semantic correctness: two tools can share a wrong rule, parser or price.

[loom]: https://github.com/Gregory-Cross/LoomLang/blob/3208040f034c5e68302cc7f29de4a9c4fd25dd5a/README.md
[e3]: https://github.com/Gregory-Cross/LoomLang/blob/3208040f034c5e68302cc7f29de4a9c4fd25dd5a/compiler/m2/editions/E3/EDITION.md
[lean]: https://lean-lang.org/doc/reference/latest/External-Kernels/
[lrat]: https://www.cs.cmu.edu/~mheule/publications/lrat.pdf
[wasm]: https://docs.wasmtime.dev/api/wasmtime/struct.Config.html
[eels]: https://github.com/ethereum/execution-specs
[evm]: https://eips.ethereum.org/EIPS/eip-3155
[gas]: https://github.com/ethereum/execution-specs/blob/HEAD/src/ethereum/forks/osaka/vm/gas.py
[raml]: https://www.cs.cmu.edu/~janh/assets/pdf/HoffmannAH12a.pdf
[raml17]: https://arxiv.org/pdf/1611.00692v1
[jcs]: https://www.rfc-editor.org/rfc/rfc8785.html
[cake]: https://cakeml.org/
[cakepaper]: https://cakeml.org/jfp19.pdf
[cakethm]: https://github.com/CakeML/cakeml/blob/master/compiler/proofs/compilerProofScript.sml
[cakespace]: https://cakeml.org/oopsla20.pdf
