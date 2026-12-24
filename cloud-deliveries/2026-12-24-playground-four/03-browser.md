# In the browser, and what the visitor reads

**Chromium 159.0.8154.112**, real, headless, the page opened from the disk. Firefox and Safari: NOT RUN. Pictures in [pictures](pictures), what was seen in `results/visit-*.txt`. No script error; only the page's five files were asked for; nothing sticks out at the width of a telephone.

## Long runs

| Run | Delivered | Mended |
|---|---|---|
| 80,008 short steps | 0.35 s, whole | the same |
| a million steps | 0.4 s, then gives up at 100,000 | 0.2 to 0.3 s for each 100,000, gives up at 1,000,000 with 508 MB |
| numbers of 1,000,000 digits in a loop | 2.4 s a press | 2.6 to 3.0 s a press, gives up when the values pass 1 GB |
| the largest single step that a document of 8 MB allows | refuses to try | 1.5 s |
| **loading** such a document | 8 s | 4 to 7 s |

**The page never stopped answering for longer than some 3 seconds in a run, and 8 seconds while loading a document near the limit of 8,000,000 bytes** (INFERENCE: these are the reader and the decimal digits, both older than edition 4). A press of "To the end" ends after two seconds or 100,000 steps and says "Still running: press again to go on". The times are of this machine.

In the delivered page memory was bounded by the number of steps alone. INFERENCE: 100,000 steps with long numbers can still take several GB. The mended page counts the digits.

**Is a run cut off by the page different from one that its allowance ends?** Delivered: in words yes ("Incomplete browser run … not a Loom allowance refusal"), in colour no, the same red bar. Mended: "Not finished: … That is a limit of this page, not of Loom: no allowance ran out", with a grey broken bar. Edition 3 has no such limit: a run without end takes memory until the tab dies. That is as before; I left it.

## The visitors

Two fresh subagents, each with the page alone. The first had the delivered page, the second the mended one.

| Question | Delivered | Mended |
|---|---|---|
| Is the edition visible at once? | yes, but nothing says what an edition is | yes; the explanation is in a fold |
| New operations explained where they are met? | **no.** Only `divmod`, in one example; nothing on the page mentions multiplication; `mul` was "a lucky first guess" | a list in the fold, a line "Means" at each such step, example 19 for the other six |
| 17 by 5 | answer and price foretold rightly; "zero division reuses its contents" baffled; the text doesn't say where to change the 17 | both foretold rightly |
| Dividing under edition 3 | the message doesn't lead to edition 4 | "excellent" for `divmod`, a dead end for `div`: mended after that |

**Does 17 and 5 teach the right thing? Yes:** the work goes by the lengths, the construction by the answer (23 costs the same work and one more construction). But my own first text said "the lengths alone", and the second visitor showed it false: 17 by 1 and 17 by 0 have the same lengths and cost 89 and 10. It now says "unless you divide by 0". That visitor also corrected my text on `and`, on the "most construction", and on positions of `get`. Nobody has read those last changes.

**Still not understood by the second visitor:** where 46 "working space" comes from, "profile", "site", `linked-exact`; a comma missing at the end of line 10 is reported at line 11; −17 gives no word on negative numbers; the red bar is the same for a stop and a broken document. All but the first are older than edition 4 and left alone.
