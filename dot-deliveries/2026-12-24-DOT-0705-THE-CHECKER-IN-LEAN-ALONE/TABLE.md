# Same mathematical question, two different checking paths

| Comparison | Lean alone | Loom program 23 + Lean proof |
|---|---|---|
| Program lines | 68 physical lines (Checker705.lean), including types, normalization and counted algorithm | 72 physical lines in the bound 0687 reification Program23.lean, including definitions/comments. Public program.json is one minified line (1,172 pretty-printed lines); graph serialization is not a fair handwritten-line count. |
| Proof lines | 242 physical lines (106 soundness +136 logical count), final modules only | 961 physical lines in the other 13 final 0687 author Lean modules (1,033 total minus72 program). This is incremental price proof/support, NOT complete earlier soundness/library proof size. The prior mathematical soundness theorem is already part of the source proof chain; exact total not measured here. |
| Author effort | Approximately 0.08 wall-clock hours through this table (current start 05:40:44 UTC); not human-hours, not a controlled productivity study. | Prior 0687 recorded result reused; original total author effort not available in bound report/handoff. No parity claim. |
| Soundness | Kernel theorem for every typed input: yes means no assignment satisfies all original clauses. Explicit typed literal representation and normalization; no arbitrary-file parser theorem. | Prior separately bound typed source theorem ties returned yes to unsatisfiability; source semantics, logical tariff and sufficient grant are also formalized. Adapter bytes→typed values is a paper/bound-source argument, not arbitrary parser theorem. |
| Accounting | Explicit logical full-scan step tariff and kernel count upper bound on every typed input. Neither W/C nor physical time/memory. | Actual language-defined two-resource work/construction debits, sufficient pair proven at the source; recorded whole ordinary execution including event prices. Not a physical time/memory guarantee. |
| Trust | Lean kernel/core and correctness of input transcription for the theorem. Native execution additionally trusts Lean compiler, C toolchain/runtime, hardware and generated source fixture. | Lean kernel/proof for source claims, trust in exact input adapter and source graph binding; measured run adds OCaml evaluator/compiler, runtime, record transport and reader. The proof does not by itself establish every evaluator byte or native implementation. |
| What one lacks | No programmable protocol-independent exact W/C meter, no per-event whole record or language-level allowance; current count is checker-specific. | Compiled Lean result is far shorter and cheaper to return; normal evaluator emits full detailed record, not a comparable bare answer. |

Fresh same mathematical questions, native Lean executable (`lean -c`, `leanc -O2`) vs exact current Linux OCaml regular E4 evaluator with exact sufficient grant. Lean full child wall time includes startup and output, input compiled into typed source; Loom child wall time includes record production and capture, input loaded from the adapter. Single observations, not bare algorithm CPU timings or general language benchmarks. Lean's inner timer was implausibly short (potential compiler hoisting), so it is excluded. Two reference arms hit their fixed existing 64MiB stdout cap; no completed timing or answer there.

| Input (m,s,h) | Result Lean / Loom | Lean wall ms | Loom wall ms | Lean logical count / bound | Loom W/C paid |
|---|---|---:|---:|---:|---:|
| shelf1 (36,9,94) | yes / yes | 10.498 | 974.017 | 2,578 / 1,859,608 | 63,368 / 5,948 |
| shelf2 (36,9,93) | bad38 / bad38 | 10.463 | 332.238 | 1,185 / 1,831,867 | 26,590 / 2,587 |
| shelf3 (40,32,111) | yes / yes | 6.218 | 964.230 | 2,781 / 9,900,254 | 63,984 / 5,360 |
| chain128 (129,1,129) | yes / yes | 7.652 | 1,204.321 | 17,666 / 12,847,108 | 332,803 / 45,308 |
| chain256 (257,1,257) | yes / INCOMPLETE | 6.007 | 2,904.015 to cap | 68,098 / 101,715,972 | unavailable |
| chain512 (513,1,513) | yes / INCOMPLETE | 12.467 | 2,507.722 to cap | 267,266 / 809,508,868 | unavailable |

Where Loom wins here: its specified and enforced language-wide logical accounting plus the detailed replayable execution witness. Where Lean wins: directness and measured answer-only latency, much smaller proof/application source in this bounded comparison. Neither alone establishes cryptographic provenance or physical resource safety; no broad speed or trust ranking beyond this experiment.
