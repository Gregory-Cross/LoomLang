# Expected, written before opening the delivery's text (only its file names and sizes were seen)

Right: the general description of well-known systems (CompCert, CakeML, translation validation, gas in the EVM); links to landing pages; a statement that Loom is unfinished.

Wrong or imprecise:
1. Comparisons that turn "no source found" into "nobody does this", or "first".
2. Loom described by its design (claims, facets, evidence) as if that ran today. Today a reference evaluator on JSON graphs and a small compiled subset run; nothing is proved in Loom.
3. "Independent" used for reviews by other AI lanes, or for a second evaluator.
4. Systems described from an abstract, with a theorem's hypotheses left out (CompCert: safe source programs, the unverified parts; CakeML: may run out of memory).
5. "Gas = work" without saying that Ethereum gas is a price, not a time bound.
6. Year or authors taken from a preprint while the link goes to the journal version, or the reverse.

Missing (guess): resource-aware/cost semantics; certifying algorithms; proof-carrying code; verified cost bounds of compiled code; content-addressed code (Unison, Nix); reproducible builds; small independent proof checkers; differential testing of WebAssembly or C compilers against a reference interpreter.

Proposals: I expect at least one that is really a large project presented as small, and at least one that Loom already does.
