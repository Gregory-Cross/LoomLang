# What I expect, written before my first run of the patched evaluator

I had read the patches when I wrote this, so it's no blind prediction. The blind ones are the outside author's (dot/0429). SOURCE: E3-b, E3-c, E3-h, the owner's decisions, and dot/0430's corrected page for the new rows.

**Order in one event.** Operands, then the before-quote boundary, then headers only (Quote). For a sized row: work checked, work held, size pass (digits), construction checked, full hold, Stage, Commit. For a paired row (n/0, a < b): both checked at once, no size pass. For a wrong kind: work only.

**What a boundary leaves.**

| Boundary | Paid | Number taken | Released |
|---|---|---|---|
| work refused, or before quote | nothing | none | nothing |
| construction refused | nothing | none | [w,0] |
| stop at hold | nothing | none | [w,c] |
| stop after commit | [w,c] | all of the event | nothing |

**Values.** Each natural row forms one new number, a zero too. A division with y > 0 forms three. n/0 forms one tuple over the standing zero and the dividend itself. A wrong kind forms none.

**Letting go.** Operands go after the result is held. A quotient or remainder dies with its tuple, unless a `get` holds it. The dividend in (0, n) must live as long as the tuple.

**Older profiles.** No byte may change, also where a definition, choice or site is called `mul` or `and`.

**The limit.** Exit 4 only after every refusal and after a stop at hold.

`hand/hand.py` holds 28 starts. The prices, widths, digits and ranges are typed in by hand; the script only wraps them in the lines of E3-h and E4's MEMBERS.
