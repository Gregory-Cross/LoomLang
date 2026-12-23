# Author-side independent reader controls — PASS WITH NIT, bounded synthetic comparator scope

**SOURCE (actual):** I did not read the author's own control outcome or report before my freeze. Read exact proposed `run_set.py`/`tools/observe.py` sources and public suite inputs at peer commit `7e886442520efec97ae880691c9aee405ba01609`; checked all132 exact raw documents against their public Git blobs and sealed EXPECTED digest, both archive hashes, sentences and signs, original runner/observer/compiled source and exact proposed postimage SHA in `READER-BINDINGS.json` (143 rows). `READER-FREEZE.md` and its SHA file predate execution. The proposed patched runner was invoked directly, with a benign stub response source that returns exact sealed expected success bytes or simple refusal metadata, changing one outcome or invocation condition at a time. No actual OCaml evaluator mutation, compiler/native build, admission/security/ownership change, or physical fault injection. **Actual evaluator mutation for the requested independent reader remains NOT RUN.** I am an author-side private worker in this card, not a separate outside reviewer.

One process, 1 GiB virtual memory, shared build lock, 20s phase bound; no cap, timeout or unexpected process failure. Command `flock <shared-lock> bash -c 'ulimit -v 1048576; timeout 20s python -B reader.py <patched-suite> READER-RESULTS.json'`. Actual Python result log and exact invoked comparator exits, counts, diagnostic text and independent stub offers retained. Both controls and ten fault/contract challenges satisfied their nonpass/pass expectations:

| Control | Perturbation | Actual |
|---|---|---|
| C-SA | exact sealed success, both observers | 0, correct counts |
| C-GR | exit2, five grounds, both observers | 0, correct counts |
| F01 | refusal exit4 rather than2 | 1, count disagrees |
| F02 | refusal emits one harmless JSON line | 1, nonvoid refusal |
| F03 | exit0 with missing stream | 1, missing record |
| F04 | omit final success record only | 1, no complete ending |
| F05 | replace final projection result with benign other string | 1, **counts still agree**, exact byte check catches |
| F06 | compiled stub returns only ordinary observer | ValueError nonpass, absent observer rejected |
| F07 | counted five-ground refusal loses grounds count | 1, ending/count mismatch |
| F08 | exact `waits: rules` compiled stub | 2 incomplete; zero comparable offers, counts false |
| F09 | distinct synthetic `waits: other` compiled stub | 2 incomplete; zero comparable offers, counts false; human message incorrectly calls it rules |
| F10 | repeat named document argument | ValueError nonpass, zero stub offers |

**INFERENCE:** All ten controls avoided false pass; F05 demonstrates byte agreement is necessary even when reported aggregate counts are exact. F06 and F10 refuse before complete comparison or duplicate processing. F08 distinguishes well-known unsupported-rule wait from pass. F09 is a **classification nit**: the patch treats *any* string result at `isinstance(got,str)` as known rules-wait and later prints `waiting for rules in the compiler`. The checked bound current `tools/compiled.py` exposes only literal `waits: rules` on this typed return route, so I did not establish a live present-base incorrect result. The synthetic other string still exits2, not success. The owner might wish to make the contract explicit: accept exactly the documented wait literal as a typed incomplete wait; classify every other string as an unexpected adapter result with a nonpass diagnostic. Do not weaken checks or silently count unknown strings as rule absence. This is only a defensive future-facing boundary clarification, not an actual false-positive discovery or product fault. No change was made.

**NOT RUN:** actual evaluator fault planting (outside assigned safe synthetic reader lane), an independent third-party review, unsupported more/ bank in this staged suite, installed/compiler replay. Independent author-side finding only. No repository write. All code/results and bindings under reader folder for root integration; no changes to proposed runner or owner suite.
