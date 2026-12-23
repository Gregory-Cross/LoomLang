# What I expect, written before opening the author's checks

Read so far: REPORT.md, the pages under `text/`, `patches/1-live-limit.patch`, `checks/build.py` (only to learn how to build), E3-e to E3-g, and the pages of 0344. Not opened: the other files of `checks/`, `second/`, `examples/`, `results/`, and 0344's `model.py`. INFERENCE unless marked; nothing below was run.

1. **V, R, prices, names.** The evaluator and a program written from the text agree on every LiveCheck of ordinary programs. I expect no difference in the main path.
2. **The corollary of proof 3 is false for a run stopped at "hold".** `largest_alive` counts committed events only. `main(x) = <>` with a stop at "hold" on the tuple: ample L gives largest 3 (the room), but the check needs 4. With L = 3 the run is refused by L and not stopped. So "under L >= N it runs the same" fails. The theorem before it stands.
3. **Room is computed by walking all paths.** The text lets one operation name the same child twice. A chain s(i+1) = compare(s(i), s(i)) has 2^n paths. The patch's `room` has no memory of sites, so I expect a program with such a chain of about 40 in a branch that never runs to hang the patched evaluator. Whether the evaluator already hangs on it under a3b-pair must be measured first; only a difference is a fault of the patch.
4. **Mutual recursion in last place grows.** even/odd on a number keeps every activation open. A programmer would call that number wrong; the text says it plainly.
5. **Proof 4 holds** (holders at most R - n), also for rules, for jumps with 0, 1, 2 parameters and for a child written twice.
6. **A stranger** can compute the number, needing the document for rooms and jumps, and the lines between events for releases.
7. **A counter** is enough: add at a formation and a call, subtract at a death and a return. Shared parts need a count of owners per value; since values have no cycles this is exact. The hard part is that no release may be late at a check.
8. **0344's 30 starts**: agreement in outcome, W, C and peak, except its own two slips of W.
9. **Kinds of outcome** I must see at least 50 times each: return; no rule; refused by W, by C, by L at entry, call, formation, arithmetic; stops at the three places; missing grant.
10. **Edition 3**: records of a3a-pair and a3b-pair byte for byte the same before and after the patch.
