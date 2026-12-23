# Simulated non-specialist programmer reading

Read only the frozen NEIGHBOURS-DRAFT.md, verified SHA-256 9f2543e8c7703a76dd3e12696a44d3ae260ce9719ff94cc77c6dcd42afa868e4. Did not open citations or compare author proposals/results. These are simulation observations, not a real external user's reactions or independent verification of technical source assertions.

## My understanding

Loom currently has an experimental evaluator and partial compiler, with exact logical accounting and a specified output record. The objective is that different implementations could reproduce the same outcome and charged prefix, including when computation runs out of resources. It is not currently a theorem prover or a general-purpose alternative to the other tools. The other tools each do one specific related job, and the page advises using them for that job rather than rewriting it in Loom.

## First point of confusion

Lines 5–6: “work (rule-defined steps) and construction (new logical cells, not live RAM)”; “stops without paying for the unaffordable operation.”

I initially imagine a countdown of CPU instructions and physical memory allocation. The page rules out live RAM, but it does not tell me what a *logical cell* means in ordinary programmer terms, or whether an earlier successful operation stays paid after a later refusal. The latter is important to understand why an exact record is more than a trap.

Concrete fix: replace “rule-defined steps” with “units of work charged by the reference rules”; add one explicitly illustrative example: “Imagine that two completed operations consumed four work units in total. If the next operation needs three units and only one remains, the record retains the earlier four-unit charge but charges nothing for that next operation. Construction counts newly formed logical data, not the number of bytes currently allocated.” Use an actual verified E3 example if available, but the illustration need not pretend to be a tariff. It makes the Wasmtime and RAML comparisons immediately meaningful.

## Other ambiguity / trust questions

- Lines 23–25: “consumed fuel may be reported imprecisely when a program traps” is a surprising claim after saying fuel is metered. I understand that a runtime can enforce a budget even if a reported consumption figure at the trap isn't exact; say that directly. I wouldn't call it unbelievable, but would click the citation if relying on it in a real integration.
- Line 31: “remains Last Call” means nothing to me without knowing EIP document stages. “The trace-format proposal is still at the review stage ('Last Call'), not a final standard” makes the caveat actionable.
- Line 11: the same export can be read by independent checkers, which doesn't mean those checkers independently generated the proof or that they all agree. The next lines are careful; I'd say “other checkers can check those exported terms” in place of “read” if the cited claim supports it, otherwise retain read. No exaggeration needed.
- Citation labels combine a year and full date, e.g. “2017 paper, 2026-12-23.” I infer full date means checked/accessed, but it can look like a publication date. Label it “accessed 2026-12-23” once globally, or simply use “2017 paper” in the inline text.
- Bottom line (line 51) tells me the ambition, but no concrete instruction says when to choose Loom itself. Suggest: “Explore Loom if your research question is whether implementations of a resource-limited computation agree on its result, charges and record; begin with the reference evaluator and Edition 3 examples. Don't choose it yet to replace a mature tool.” Avoid suggesting Loom already guarantees this.

## When I would choose each

I can choose all seven clearly after reading the current page:

| Tool | My practical reason |
|---|---|
| Lean | I need to express and check a mathematical theorem, not simply run a program. |
| LRAT | I have a Boolean satisfiability problem and want to independently check why no satisfying assignment exists. |
| Wasmtime | I am hosting WebAssembly and want to limit how long it runs according to runtime fuel. |
| EVM trace proposal/tools | I am debugging an Ethereum smart contract or comparing what two clients did step by step. |
| RAML | I want a bound as a function of input size before running supported functional code. |
| JCS | I need JSON data from compatible systems to have a consistent spelling for signatures/hashes. |
| Reproducible Builds | I want to rebuild a package and check whether it matches the expected artifacts byte for byte. |

The least familiar tool (LRAT) is particularly well introduced by the formula/assignment sentence. The strongest distinction is RAML's prediction vs Loom's account of a particular run. EVM trace versus reproducible build versus JCS can all involve byte comparisons but I now know they compare different objects. I would not mistake them for competing languages.

Verdict: readable and appropriately cautious; choose-each-neighbor test succeeds. Highest-value revision is one worked refusal/account example near the opening and one explicit “when to explore Loom” sentence. No source accuracy judgment from this page-only pass.
