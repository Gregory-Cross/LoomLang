# My faults, and the fault that went unseen

SOURCE: run here. The faults stand as twins in the new kept test `compiler/m2/development/a1_unmatched.py`. Of its 43 twins, 8 set a limit or take away storage or the way out, and 35 are faults in the code. By my count 15 of these are the author's ideas in other words, and **20 are new**. All 43 come out as they must.

**How "seen before" was measured:** each fault in a copy of the mended tree, before the three E4 documents with an unmatched call (`a4_set.py`) and the twelve of E3's frozen set, compiled ([results/older.txt](results/older.txt)). What passed there went before seven older kept tests more ([results/five.txt](results/five.txt)). These tests see such a call only since the refusal is gone.

## Seen by no kept test before: 4

| Fault | Why unseen | Now seen by |
|---|---|---|
| the call is paid once more, after the line of the search | the record shows it only in the last line of linked-exact, and only if the selected visit never comes. No document had both | "twice, a visit that never comes" |
| `possible_effects` goes by the last definition alone | no document had a definition without cover before one with cover | "covered last" |
| **the origin that waits at a hand-over is lost** | see below | "handed over twice, and a rule fits" |
| the room is as wide as the last definition, not the widest (a line of my mend) | no document had two definitions without cover of different width | "handed over twice" |

Five more were seen by E3's set alone, not by E4's: arguments that are never given back, one given back too few (`a4_set.py` compares blocks, not owners), cuts after a failure, an equal argument named once, and a second rule that counts as none.

## Point 8: the one of ten

- **Which?** In the author's second delivery (0578), fault 8 of the ten new ones: "handover discards waiting origin". The line is `if (r->handed) f->origin=r->waiting;` in `a1_runtime.c`. When a definition hands over its last call, the next one must remember which call opened the frame, since the value goes back there with that call's payment.
- **Why unseen?** The start that was meant to catch it ends where no rule fits. Then no value goes back, and nobody ever asks for the origin. The test didn't reach the line's use; the line is right.
- **Is the test that sees it a kept one?** No. It is a script in that delivery (`handover-retest.py`: the same program with more work, so that it returns). And no kept test saw the fault either: `a4_set.py` whole, `a4_compared.py`, `a1_jumps.py`, `a1_rules.py`, `e3_offer.py`, `e3_gaps.py` all pass with it. So this was a gap in the tests of **edition 4's own series**, not only of this patch. It is closed by the new test, and that one start could go in without the rest.
- The first delivery (0575) had one of its own, one of twenty: "compound projection failure position absent" went unseen because the start had only numbers as arguments. E3's set sees it now, and so does "no number of the argument at a case".

## Not seen by any test here

- Room for one cell too few, counted wrongly in `calloc` alone: only the sanitizer sees that (planted: heap-buffer-overflow, seen).
- Room not freed at the end: only the leak check sees that (planted, seen).
