# Simulated sceptical reader — first reading

Read only the frozen draft NEIGHBOURS-DRAFT.md (SHA-256 verified 9f2543e8c7703a76dd3e12696a44d3ae260ce9719ff94cc77c6dcd42afa868e4). This is a reader simulation, not actual external feedback, an independent source audit, or a technical finding that a neighbour was described incorrectly. I am assuming the perspective of a software developer choosing a tool from this page alone.

## What I understand

Loom is not production-ready; it is trying to define what a run means, including two resource budgets and the exact report when a budget is insufficient. The other seven systems solve real, distinguishable problems today. A good reason to read more about Loom would be needing to check an entire execution against a published contract, not merely repeat its final answer.

## Claims I would challenge or ask to see demonstrated

1. **“It specifies when a computation returns, stops … and what its record must say.”** Does this apply to every Loom program, or only those accepted by the Edition 3 draft? The preceding sentence names a draft but this sentence sounds universal. Show one tiny admitted example and one refusal, with inputs, outputs and the debit that did not occur. Label example versus actual corroborated run.
2. **“Check a different implementation” / “independently checked result.”** Is there already a separate implementation that derives the expected record, or is that the objective? If two implementations share a parser or pricing table, could they agree on the wrong thing? The bottom line acknowledges shared mistakes, which is more convincing than the introductory claim but doesn't say what has actually been demonstrated.
3. **“Rule-defined steps” vs real cost.** I don't yet know whether a work unit is an elementary step, a charge assigned to a larger operation, or measured runtime. “New logical cells, not live RAM” helps but I would ask whether they include cells allocated then discarded or a shared value reused. No implication of CPU/RAM or wall-clock limits should be drawn from these metrics.
4. **Wasmtime “rather than just a runtime execution limit.”** Sounds dismissive without explaining whether existing runtimes can report other resources or define custom charges. The defensible distinction here is Loom's proposed fixed two-account logical contract, not the impossibility of implementing comparable rules elsewhere.
5. **The EVM trace proposal and JCS.** Exact bytes is a technical reporting choice, not automatically stronger semantic assurance. If differing field order is benign, an EVM semantic comparison need not fail merely because raw JSON bytes differ. JCS also seems to solve a narrower data interoperability question rather than compete with Loom. The draft could separate the shared technique from Loom's additional obligations.
6. **“Proving theorems is a Loom goal.”** Useful distinction from Lean, but this is a prospective capability. Is the goal checked executable witnesses, a theorem-proving facility, both, or something else? I would not choose Loom today for any of those based on the page alone.
7. **“Playground and existing tests are not proof that all implementations agree.”** Agreed, but as a reader I don't know what the tests did establish. It is enough to say none of the comparisons on this page is an executed cross-system experiment; avoid implying that other systems are being tested against Loom.

These are requests for precision and a demonstration, not contradiction findings. I did not follow any cited links.

## Unclear terms

- **Construction / logical cell:** explain with one ordinary example. A short parenthetical “new logical cells rather than peak memory; e.g. one tuple's header and slots” would help if the example matches the spec.
- **Refusal / trap / stop:** I would like to know whether Loom can return a normal value after refusal, whether a budget stop is itself a result, and what happens to the work already spent. “Refusal details” alone is not enough.
- **Record / ledger:** which facts are in the record? Is it a trace of charged operations, an exact public result, or both? It is unclear whether it is independently checked today or merely specified.
- **Exact bytes:** canonical encoding is not a unique meaning. The page should say byte equality is one comparison obligation, not proof by itself.
- **Fuel / gas / resource bound:** these are similar-looking terms used for different purposes. The headings generally help but a one-sentence distinction between logical metering, runtime limit, and predicted upper bound would be especially useful.
- **JSON-lines, Coq and ACL2, UTF-16 code units:** unfamiliar terms can be left to technical readers; the immediately relevant point is separate checking or a serialization convention respectively. The page does not need to teach them.

## How I would choose a tool

| My problem | Choice from this document | Why / limitation |
|---|---|---|
| Prove a mathematical theorem | Lean | Existing proof assistant, not a Loom experiment. |
| Verify unsatisfiability of a Boolean formula | SAT solver and checked LRAT | Separate impossibility proof for this specific domain. |
| Run and limit a WebAssembly module | Wasmtime | Operational budget for supported modules; I don't infer a real-time or all-resource guarantee. |
| Debug smart-contract execution | EVM client and trace tools | Existing environment; shared trace proposal doesn't imply byte agreement. |
| Predict maximum cost from functional-program inputs | RAML for supported programs | A bound, not the exact debit of each execution. |
| Produce repeatable JSON bytes for signatures | JCS for compatible data | No execution semantics checked. |
| Verify repeatability of a binary artifact | Reproducible builds | Repeatable artifact is not necessarily correct artifact. |
| Experiment with agreement on an exact result and logical budget refusal | Investigate Loom's draft and reference evaluator | Research interest only; no adoption recommendation yet. |

The neighbour-comparison structure makes choosing a tool easy. I would keep the “already using it? keep using it” opening. The largest improvement would be one deliberately small Loom example (a return, then the same start with a one-unit shortage), with the unit, expected record, and whether that record was actually generated clearly stated. It would turn the otherwise abstract differentiation into something I can assess without claims about competitors.
