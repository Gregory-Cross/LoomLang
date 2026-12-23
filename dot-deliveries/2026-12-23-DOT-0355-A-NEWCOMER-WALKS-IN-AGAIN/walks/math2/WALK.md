# Round 2 — simulated mathematician newcomer, fresh walk

No human participant; followed snapshot README and linked pages only. Started 09:01:22 UTC, first successful run 09:02:02, custom and refusal also 09:02:02 (40 seconds total). No hints, actual blockages, or guessed syntax.

## Path and evidence
- 09:01:22 README.md; 09:01:24 LINUX-QUICKSTART.md; 09:01:36 SHEET.md, START-E3.json, B2-T03.json, QUICK-ERRORS.md. Did not read project source; used the linked helper as documented. IDEAS/EDITION not needed for this task.
- 09:01:27 version checks (Git 2.56.1, OCaml 4.14.1, GCC 14.2.0, Python 3.12.16); documented clone and detached checkout 3240bc189346a71dad3962dae1191fb6033a4ff8 completed before 09:01:43. No install changes.
- 09:01:43–49: python3 linux-quickstart.py LoomLang loom-linux build, under shared lock; exit 0.
- 09:01:56 predictions.md frozen, SHA-256 ce14315529c3440a51417132370cfb64413271e27d3fc557c84e5649543e55c2. Every prediction predates first execution. Generated the changed fixture and own/refusal JSON, before execution.
- 09:02:02: helper 'one' exit 0 result 5; direct first fixture, changed, own, and refusal commands with exact stdin byte lengths, all exit 0, empty stderr. See trace.log and complete JSONL captures. Custom child caps: 1 GiB address space, 8 MB file, 12 s wall. No suite-wide run attempted (the goal was first-use tasks).
- 09:02:03: inspected private events. Original and changed each have cumulative paid 2/0, result 5 and 7 respectively. Own addition 3+2: entry 1/0, local 1/0, literal 1/0, add 29/3. Cumulative 32/3; result 5, availability [0,0], selected debit [29,3], four commits. Construction refusal: paid entry/local/literal only, exact add requested [29,3], deficits [0,1], hold [29,0] released exactly once, cumulative [3,0], selected debit [0,0], final availability [29,2], stop construction. Refusal exit 0 illustrates why exit alone is inadequate.

## Three sentences
This Linux teaching run provides concrete evidence that one reference evaluator executes these resolved graphs with the expected returned naturals and hand-derived meter values, including one defined construction refusal.
It does not prove universal semantics, source-to-graph correspondence, descriptor identity, compiler agreement, independent review, or any Windows acceptance.
The last public line gives only a projection; cumulative charges, exact deficits, and released holds additionally require inspecting the private events, and that inspection still is not independent proof.

## Reader observations
The links were sufficient without any correction or hint; the explicit changed-fixture instruction and key recipe remove ambiguity, while the one-page sheet let me derive a numerical arithmetic quote without opening implementation. One tiny ergonomic point: the quickstart says "Expected ... total spent", but the projection printed by tail lacks the cumulative field; the preceding line has committed_pair and the preceding text already warns that tail isn't the complete proof, so a short explicit pointer to committed_pair would be useful but is not a blockage. No errors, no missing prerequisite, no repeated guess.
