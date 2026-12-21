**Status: SEALED for bounded source review and synthetic author evidence.**  
Pinned LoomLang `554bea9417426cbcedfb2d0117e2b274058d5a66`. No repo source changes, native probe, actual I/O fault, installation or independent review.

- **SOURCE:** 180 traces agree in the two author derivations; 7/7 altered rules distinguishable across 1,260 comparisons. 120 answer cleanup attempts, of which 60 had a simulated and suppressed secondary exception. Exact labels and evidence are in COMPLETION.json and WITNESSES.md.
- **INFERENCE:** A completed marker reports more than a counter: all ordinary answer actions and successful explicit flush/close precede it. But it does not alone establish positive completion or durable bytes, and stdout reporting can fail after successful answer closure.
- **PROPOSED review:** Independently reconstruct the five orderings and rederive the zero/marker-fault, close-plus-cleanup-fault and failed-write cases from the six bound files; don't use the author model as the oracle.

Frozen predictions (UTC): 2026-12-21T22:39:13.018303524Z  
Desk author handoff prepared (UTC): 2026-12-21T22:41:11.500627143Z  
Author helper: private max-effort desk model and source audit. Final publication and cross-check are separate.

Lessons: Request-scope exit and answer closure are distinct; the marker relation depends on which caller contains it.  
New ideas: In a later separately scoped test, bind three independent statuses: normal answer close, stdout completion, and per-row write-return/count ordering.
