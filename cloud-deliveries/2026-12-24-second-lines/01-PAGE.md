# A: the browser playground with edition 4, second reading

SOURCE, read or run here on Linux, unless marked.

## Patch by patch

| Patch of playground-four | Verdict | What a visitor would see without it |
|---|---|---|
| 1 engine | **GO with 06** | a page that gives up before a refusal that is due, and after 100,000 steps |
| 2 page | **GO with 06** | seven operations that nothing explains; "not measured" without the reason |
| 3 tests | **GO**, 06 adds three cases | nothing; the limits would stay untested |
| 4 pages | **GO as fitted (07, 08)** | seven sentences that say the browser refuses edition 4. An eighth, in MODEL.md, had been missed |
| 5 begin with 4 | **GO as fitted (09), if the owner says yes** | the advice to begin with edition 3 |

Every changed line of 1 to 5 has a reason that I could name. The numbers in the texts (95 and 7 for 17 by 5, 95 and 8 for 23, the six answers of example 19) are right.

## The limits

| | Just below | Just above |
|---|---|---|
| 1,000,000 steps | a run of exactly 1,000,000 steps ends in its result | with one step more the page says "Not finished" at step 1,000,000 |
| 1,000,000 digits in one answer of a new operation | 1 shifted by 999,999: a result | by 1,000,000: "Not finished"; with too little construction the refusal comes first, as E4-e asks |
| 1 GB of values | counted before the step is paid; exactly the limit is still allowed | "Not finished" |

**Three things were wrong in patch 1.** All are mended in 06, and each has a test that fails without the mend.

1. **A page limit in place of a refusal.** A shift whose price has more than 1,000,000 digits made the page give up and say "no allowance ran out", also where work or construction does run out. README.md didn't name this limit either. It isn't needed: the start's length bounds such a price. I took it out; the refusals now come as in Loom. (E4-e fixes no order for a limit on prices, so this broke no rule; the sentence was false.)
2. **The 1 GB counted the values only.** Every step also keeps what is left of both allowances. With an allowance of 100,000 decimal digits a loop without end took over 4 GB and died, long before any limit. Now the allowances count too: it stops at step 24,079 with some 1 GB. An ordinary allowance changes nothing that one would notice (some 100 digits a step).
3. **A run that the page cuts off could be read as an ending:** "Paid in all" and "Step 1000000 of 1000000". Now "Paid so far" and "of the 1000000 made here". The words "Not finished" and the grey broken bar were right.

**Does the page stay usable?** Yes. In Chromium no press took longer than 0.3 s in a loop without end, and 1.6 s for a price of 300,000 decimal digits. In Node a million steps hold 1 GB; playground-four measured 508 MB in the browser. I didn't repeat that measurement.

## Runs

- **1,500 drawn starts** (three seeds of 500; `checks/near.cjs`), a third near a limit of the page, a third near an allowance, a third with a wrong kind: **0 differ**. The reference has none of the page's limits. So the page's engine is read with small ones (64 digits, 36 to 38 steps, 2,500 digits kept), and where it has to give up is worked out from the reference's record alone. Compared per step: site, visit, activation, price asked and paid, both allowances before and after, the name of the value; then the ending. Left out: a few starts on which the reference took over 4 seconds or met its own limit.
- Seven faults planted in the engine: all noticed. One, the certified stop a digit too early, my first draw missed; then I aimed at that border.
- The repository's own comparison: 1,581 starts and texts in nine parts, 0 differ.
- Browser, Chromium 159: both editions, each kind of ending once in each, the page's own limits, a window 360 pixels wide: all as wanted, no script error ([results](results/browser.txt), [pictures](pictures)).

## The visitor

A fresh subagent that had never seen Loom ran 17 by 5 and 17 by 0 and tried an allowance that is too small.

- **Price:** it took all four parts of the work apart and re-derived the construction (7) fully. Of the steps (31) it couldn't say where they come from.
- **Ending:** it knew that dividing by 0 is a result and no failure, and that a stop names the allowance. It forecast ⟨0,17⟩ rightly and the price wrongly (20 and 9; it is 10 and 3).
- **Working space:** my first sentence said "long enough to count through the numbers". It asked: count what? The sentence is now, for 17 by 5: **"room for notes while it works: 8 counters of 5 binary digits each, so that each can count to 20, and 7 for the digits of the quotient and of the rest still to be divided. The lengths of the two numbers alone fix all this."** It stands at each step of a new operation, with that step's numbers. The example's text now says what dividing by 0 costs. **Nobody but me has read these last two changes.**

Left alone, all older than edition 4: "nothing: its value is the result" also stands at a refused step, which has no value; "steps" means two things; "room kept for the answer" (work) beside "room for new values" (construction).
