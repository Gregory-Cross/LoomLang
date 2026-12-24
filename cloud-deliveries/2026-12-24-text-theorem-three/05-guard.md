# 5. The stop "stack guard" in edition 4

**No: in edition 4 too it ends with exit 0, and with nothing on standard error.** So the owner's rule, that every limit of the build ends with exit 3 there, doesn't hold for this one. The page even says so. SOURCE: the series of 86e5a53b on 8ba9ad83, built with GCC on Linux; first run by a subagent ([FINDINGS](guard/FINDINGS.md)), then the decisive cases again by me ([again.py](guard/again.py), [log](logs/guard.txt)).

| | |
|---|---|
| **The page** | E4/EDITION.md, E4-e: "There is one exception. Two limits of a compiled program can be told in the record itself". E4-f: "A limit … takes neither 0 nor 2 …, except for the two compiled stops of E4-e" |
| **The line** | `if (deep) { e.state=HOST; r->controlled=true; } else`: a1_runtime.c:1684 with the series, 1582 on main |
| **The smallest program** | main(x) = f(x), f(x) = f(x) + 1 ([forever-a4.json](guard/forever-a4.json)); 129 work are enough, with the test build's limit of 64 |
| **The plainest harm** | 65 definitions, each adds 1 to the next one's answer ([chain-65-a4.json](guard/chain-65-a4.json)): exit 0, where the evaluator answers 70 |

The other stop of that exception, "memory guard", ends with exit 3 already.

**The last line can't tell the limit from a plan.** A plan may use the word "stack guard" itself; both last lines are then the same bytes. It isn't enough either that the start has such a plan: it may come too late, and the limit first (seen). Only a plan with this site, visit, `hold` and cause orders the stop. `Memory.guard` in [Assumed.lean](lean/Text/Assumed.lean) says it like that.

**A small patch, PROPOSED:** [stack-guard.patch](guard/stack-guard.patch), +10 −4, on the series.

- In edition 4 the limit no longer sets `controlled`: exit 3, and "stack guard" on standard error. A plan that orders the stop, even at the limit's own call, keeps exit 0.
- Two places of the page, its digest in the Lean pins, and one row of `a1_hand.py` that expected 0.
- Seen before and after by me, 24 runs: only exit and standard error of edition 4's limit change, never a byte of the record, nothing in edition 3.
- **It needs the owner's yes**, since it changes the page, and the page's digest in all places that bind it.

**In the theorem** the statement names this line already: a run is whole only with exit 0 **and** without that stop. That is needed for edition 3 whatever becomes of the patch, since edition 3 is frozen.
