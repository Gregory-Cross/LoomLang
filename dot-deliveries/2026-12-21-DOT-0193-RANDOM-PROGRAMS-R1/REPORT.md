# Card 0193 · Bounded Loom test harness R1
 
**SEALED for the bounded author tool and its local adapter checks; not a native seal.**

**INFERENCE · Verdict.** The R1 paper evaluator leaves all 600 original public predictions and accounted balances unchanged. The source-backed fixes distinguish checks with the same price, make the catalogue depth cap independent of key order, and add a reusable reducer and a bounded comparison runner. Tests exercise logical replies via local adapters, not the installed compiler or its E3 witness transport.

## What changed

1. **SOURCE / INFERENCE.** WRONG-KIND-B8.md:5–7 makes the wrong-kind B8 row a WorkCheck for both payment and refusal. R1 dispatches by profile and row, not by the construction amount. GET.md:33,103–105 and LENGTH.md:84–85 similarly distinguish inherited work-only Get and wrong-kind Length from paired checks. E3 wrong-kind binary private evidence is not inferred from B8.
2. **INFERENCE.** A memoized value also stores its subtree height and expanded occurrence count. A cache hit tests incoming depth plus stored height minus one; repeated outgoing edges count as separate positions. The smallest depth-cap control has one constant and two wrappers; reversing written pool keys no longer changes the decision. The reducer audit also uncovered the need to preserve B8 empty/none through the root closure, not merely somewhere in the raw catalogue (PROGRAM-INPUT.md:169).
3. **INFERENCE.** Of the 600 original private digests, 558 are unchanged. All 42 remaining digests reproduce the old digest when only the corrected check token is restored: 14 tuple/natural Get, 8 wrong-kind Get, 12 wrong-kind Length and 8 wrong-kind B8 Divmod, counted by observer purchase.
4. **INFERENCE.** The 900 new random documents are three fixed 300-document panels. They decide last-legal Get only 0/1/2 times. The separate 121 fixed controls give a deciding witness for each measured positive row below three decisions in a profile/observer subgroup, including the late-added B8 unequal-width Compare. The seed panels were not changed by the fixed-deck amendment. Zero-decision rows and out-of-profile exclusions remain listed separately.

## Runner and evidence

The runner starts a **trusted** adapter without shell expansion. The adapter receives one logical request on stdin with a document and observer, then returns one bounded JSON reply. This is not the native Loom protocol. The harness distinguishes wrong replies, timeout, crash, malformed reply and the two output caps. The shrinker preserves profile and the required admission class, accepts only strictly smaller documents, and reports when its attempt or time budget ends. Six fresh reductions include one that removes an unreachable definition.

**INFERENCE · Meaning of a green 10,000-document run.** It would show that the adapter and paper evaluator agree on the purchased observations for those resolved, bounded, seeded documents, with profiles and nonpass statuses reported separately. It would not establish exhaustive syntax coverage, universal equivalence, installed reader or compiler behavior, absence of unobserved private faults, or correctness beyond the allowed grant, depth and transport domains. A jointly wrong adapter and model can agree. Retain independent source-derived checks and bind the actual image and transport in a separate reviewed task.

**SOURCE · Acquisition.** All 36 technical digests were verified read-only on Acer1 and again from named blobs extracted from shallow public LoomLang fetches at the exact pinned commits. No original repository code was executed. Tests ran serially using Python standard library and a 1 GiB virtual-memory limit; no installed evaluator, native build or repository source edit.

## Independent check

- Eighty-three source-derived fixtures were frozen separately; all 166 observer classifications matched. Thirty-six are bounded-unclassified and four domain-unclassified, not green executions.
- The cross-check matched all 32 inherited Get/Length WorkCheck examples, and independently reproduced the 600 unchanged public/accounting predictions and 42 changed private digests.
- A separate adapter was tested in fourteen single-observer cases. A mixed deck continued past two each of timeout, crash, stdout-cap and wrong replies. Six separate reductions reached transform-local fixpoints. The B8 root control proved a known invalid initial document does not invoke a shrink predicate.
- See MODEL.md, RUNNER.md, their serial replay logs, and cross/INDEPENDENT-CONTROLS.md for exact commands, limits and source coverage. Native execution is NOT RUN by design. The full private E3 wire agreement remains outside this bounded seal.
