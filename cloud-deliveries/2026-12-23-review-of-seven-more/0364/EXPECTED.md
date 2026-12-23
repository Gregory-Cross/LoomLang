# 0364: what I expect, written before opening SOURCES, SOURCE-AUDIT, REPORT or any linked page

Time: 2026-12-23T10:44:14Z. Read so far: NEIGHBOURS.md only. All from general knowledge, so unverified.

What the neighbours' authors would say of themselves
- Lean: a language and theorem prover; small trusted kernel; external checkers exist. They would also stress: general-purpose programming, mathlib, software verification. "Use Lean to write and check mathematical proofs" is narrower than their claim.
- LRAT: DRAT plus antecedent clause hints, so that the checker needs no search; certified checkers in Coq and ACL2. The checked object is a proof for CNF, not any "formula". Format sentence must say who produced the hints (the drat-trim converter, not the solver).
- Wasmtime: fuel is deterministic, epochs are the cheap non-deterministic option; fuel is off by default. "Operator costs are configurable" is recent: the version must match. "Imprecise at a trap" must be in the docs exactly.
- Ethereum: EELS is a reference in Python, favouring readability; tests moved into the same repository. EIP-3155's status must be read today; I doubt "Last Call".
- RAML: automatic amortized analysis, polynomial bounds, later (2017) for OCaml with multivariate and higher-order. A 2012 source alone will be outdated.
- JCS: RFC 8785 is Informational, not a standard; I-JSON subset; big numbers should be strings.
- CakeML: verified compiler in HOL4, bootstrapped; theorem allows early out-of-memory; later work gives space-cost bounds.

Sentences I expect to be unfair or wrong
1. EIP-3155 status and "optional fields / recommended order".
2. RAML described only by its 2012 prototype (first-order language; today OCaml).
3. Lean's "Separately implemented checkers, some adapted".
4. Wasmtime "may be imprecise": probably narrower than written.
5. JCS "uses double-precision numbers" without saying big integers go in strings.
6. Contrast sentences ("whereas Loom") that suggest that a neighbour lacks something it has: Lean's own resource limits, CakeML's cost semantics, EVM's exact gas, which is the nearest neighbour to E3's prices and should be named as such.
7. Missing neighbours: proof-carrying or metered contract languages, zkVMs, cost semantics, Nix-like reproducibility. A gap, not a fault.

About Loom: "3 work, 29 work and 3 construction, (32,3) returns 5, (31,3) stops with 3 paid" must reproduce. "No proved Loom theorems" must agree with README. "Specifies exact record bytes" must agree with EDITION.

I would RETURN if any sentence about a neighbour is false, or if the example does not reproduce. Unfair or stale wording alone: PASS WITH NITS.
