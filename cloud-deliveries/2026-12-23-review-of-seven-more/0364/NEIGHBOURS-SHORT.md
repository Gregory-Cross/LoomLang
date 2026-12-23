# Loom and its neighbours

If one of these tools solves your problem, use it. This compares goals; it is no ranking, and no tool was run against another. Links as of 2026-12-23. "Loom" lines are our inference; the others report the source.

**Loom** is an [unfinished research language][loom] with a partial evaluator and compiler and no proved theorems. Its [Edition 3 draft][e3] fixes two prices per operation: *work*, and *construction* for data formed (a number's binary digits, say). They are not CPU time or live memory: forming equal data again is charged again, and nothing is refunded. Adding input 2 to literal 3 costs 32 work (3 for entry and reads, 29 for the addition) and 3 construction. With 31 work the run stops before the addition, with 3 work paid. The draft fixes both that stop and the record of charges.

| Neighbour | What it does | Loom | Use it to |
|---|---|---|---|
| **Lean** | A programming language and proof assistant. A small checker checks every theorem in a small core theory; [separately written checkers][lean], some of them ports, can check the same exported file, one JSON object per line. | Shares the goal of checkable evidence, but records runs, not proofs. | write and check mathematical proofs |
| **LRAT** | A [format][lrat] for proofs that a Boolean formula has no solution, with hints that make checking easy. Its authors built certified checkers in Coq and ACL2. | Also separates producing evidence from checking it; charges and stops are a different thing to check. | certify a SAT solver's "impossible" |
| **Wasmtime** | Runs WebAssembly, optionally with [fuel][wasm]: a budget with configurable costs that stops the run when spent. Fuel bounds the call, but the count reported at a trap may be imprecise. | Two accounts, prices fixed by the edition, exact record of a refusal. | run modules under a limit (fuel is not time, nor every resource) |
| **Ethereum** | A [runnable Python reference][eels] whose tests produce fixtures for checking clients. Each operation has a price, [refused if the remaining gas is too little][gas]. [EIP-3155][evm], in Last Call with its deadline past, proposes step records with gas and cost. | The nearest neighbour here. EIP-3155 allows optional fields and only recommends an order; Edition 3 fixes every byte. | debug or compare Ethereum execution |
| **RAML** | [Infers polynomial bounds][raml] on a functional program's heap use, steps or programmer-set ticks; it can fail to find one. [Later versions][raml17] analyse OCaml. | Charges one run exactly; it does not predict. | get an upper bound for all inputs |
| **JCS** | [One byte form for JSON][jcs], for hashing or signing (informational RFC). Numbers are double-precision, larger ones go in strings; keys sort by UTF-16. | Keeps natural numbers exact and sorts keys by UTF-8. Neither form shows that a run was right. | hash or sign JSON across systems |
| **CakeML** | A functional language with a [verified compiler][cake]. Under [stated assumptions][cakepaper], compiled code behaves as the source, or stops early for lack of resources after a matching start of its input and output. For programs shown [safe for space][cakespace], the [theorem][cakethm] excludes that stop. | Has a similar rule for compiled programs, and no proof of it yet. | get a proved compiler, if its language and assumptions fit |

**Explore Loom** if you ask whether different implementations agree on the result, charges and record of a resource-limited computation. Start with the [draft][e3] and the [evaluator instructions][loom]. Its longer aim, [SkeinLab][loom], is to find mathematical connections by fitting problems to other structures. Equal records do not prove a meaning right: two tools can share a mistake.

[loom]: https://github.com/Gregory-Cross/LoomLang/blob/3208040f034c5e68302cc7f29de4a9c4fd25dd5a/README.md
[e3]: https://github.com/Gregory-Cross/LoomLang/blob/3208040f034c5e68302cc7f29de4a9c4fd25dd5a/compiler/m2/editions/E3/EDITION.md
[lean]: https://lean-lang.org/doc/reference/latest/External-Kernels/
[lrat]: https://www.cs.cmu.edu/~mheule/publications/lrat.pdf
[wasm]: https://docs.wasmtime.dev/api/wasmtime/struct.Config.html
[eels]: https://github.com/ethereum/execution-specs
[gas]: https://github.com/ethereum/execution-specs/blob/HEAD/src/ethereum/forks/osaka/vm/gas.py
[evm]: https://eips.ethereum.org/EIPS/eip-3155
[raml]: https://www.cs.cmu.edu/~janh/assets/pdf/HoffmannAH12a.pdf
[raml17]: https://arxiv.org/abs/1611.00692
[jcs]: https://www.rfc-editor.org/rfc/rfc8785.html
[cake]: https://cakeml.org/
[cakepaper]: https://cakeml.org/jfp19.pdf
[cakespace]: https://doi.org/10.1145/3428272
[cakethm]: https://github.com/CakeML/cakeml/blob/master/compiler/proofs/compilerProofScript.sml
