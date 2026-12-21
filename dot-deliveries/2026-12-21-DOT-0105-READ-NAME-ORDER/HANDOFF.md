# DOT-0105 handoff

**Author result:** 29 model fixtures, max five sites, and 120 distinct schedules checked; 4 valid full lifetimes, 1 exact Form order. Scope: positive AG01 and bounded synthetic functional controls from the three public inputs at the pinned LoomLang commit. No production, compiler, reference, native, or installation run.

1. Read `REPORT.md` for the source boundary and separating examples, `PREDICTIONS.json` for the pre-run calls, and `ORDER.json` for numbered rows, both graph stacks, all liveness steps, and the census.
2. `COMMANDS.md` gives the exact public extraction and constrained replay. `check_order.py --verify` (with the documented limits) checks packet bytes without importing repository code. Rebinding the public inputs is optional for packet-only replay; it was done on the author run.
3. Independent reviewer, if separately assigned and not part of this author team: bind the returned bytes, reconstruct AG01 and the 120 permutations independently without author scripts, and verify both a two-fault graph and a live yet noncanonical sequence. Review NOT RUN here.

Lessons: Read's right-first structural priority and Name's left-first identity priority need different probes; numbering follows Name returns. The same live set can be reached by distinct valid release schedules.

New ideas: Use the swapped-release witness to require separate obligations for liveness and exact instruction identity in review receipts. Keep the first phase and the exact predicate code both visible when Name can emit `Read identifier`.
