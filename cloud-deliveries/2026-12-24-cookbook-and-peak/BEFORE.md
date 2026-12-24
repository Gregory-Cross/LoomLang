# Before reading

Written 2026-12-24 21:00 UTC, before the text of either delivery was opened.
What I had seen: the front page and `docs/start/WRITE.md` of main, and the *file names* in both
branches. The names in A give away its ten (read, arithmetic, compare, branch, call, get, length,
let, case, loop), so my list below is not blind to them. I had seen no text, program or number of it.

## Ten patterns, in the order I would teach them (PROPOSED)

The reader can program. Reading a parameter or adding is no pattern to them; the unusual form is.

| # | Pattern | Why here |
|---|---|---|
| 1 | Compute from the input: one operation, two reads | the smallest whole program: root, sites, pool |
| 2 | Compare and choose | first thing beyond a pocket calculator; `compare` gives a case, not a boolean |
| 3 | Take several inputs | the entry takes one input, so every real program needs a tuple and `get` at once |
| 4 | Compute once, use twice | each site is used in one place; without `let` one repeats and pays twice |
| 5 | A definition of your own, called | also the way round "a choice can't be an operand" |
| 6 | Repeat with a counter and a running total | the loop; the last call is the whole answer, so nothing waits |
| 7 | Walk through a list | 3 + 6 with `length`; the end test comes before the read |
| 8 | Stop early with the first hit | 2 + 7: search |
| 9 | Give back two things, or a labelled yes/no | tuple and case as results; the caller takes them apart |
| 10 | Check somebody else's evidence | what Loom is for: multiply back instead of dividing, answer yes or no |

Said beside a pattern, not one of the ten: subtraction stops at 0, so compare first; what the run
costs and how to find an allowance that is enough; the same loop with the work left waiting, and its peak.

## What a picture of a run must show, so that nobody draws a wrong conclusion

1. **What is counted**, in words at the picture, and in which unit; "alive" is a rule's count, not bytes
   of the browser or of a compiled program.
2. **What isn't counted** (the program itself, its pool, frames, or whatever the rule leaves out).
3. **Whose count it is**: whether an edition's rule fixes the number or the page's own convention does.
4. **Both axes**: what a step to the right is (a priced step, not time), where the vertical axis begins (0).
5. **The peak as a number and where it is reached**: step and site, first or last if reached twice.
6. **Where you are now**: the picture agrees with the step shown; going back doesn't change the peak.
7. **How the run ended.** A stopped run's peak is only the peak up to the stop.
8. **What was left out**: when a long run is thinned or cut, the peak must still be exact, or the page
   says that it isn't. A thinned curve must not lose a spike.
9. **Two runs side by side**: different scales must be visible, otherwise equal heights look equal.
10. **Not a price**: work, construction and what is alive are three things; low cost isn't low memory.
11. The same facts in text for those who can't see the picture, and not by colour alone.
