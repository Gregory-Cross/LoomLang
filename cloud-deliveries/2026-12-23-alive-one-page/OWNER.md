# For the owner · three questions on the limit of what is alive

**1. What does a call count while it is still open?**
My proposal: one for the call, and one for each thing it holds on to while it waits for another call. The design's text would count everything that its written text could ever hold, so a program that builds nothing can be charged 203 for a branch it never takes.
*Lean:* my proposal. *If no:* the design's rule stays. It is sound, but people meet stops that nothing in their run explains. It could be loosened later; mine can't be tightened later without stopping programs that fit.

**2. How long does a name hold on to its value?**
Either to the end of the part of the program where the name is valid, or only until the last place where it can still be read. The second needs less, sometimes much less (45 instead of 263 in one example), but it asks both the evaluator and the compiler to let go at new places.
*Lean:* to the end, as both do today, and decide again before the compiler learns the limit. *If no:* the patch for the other way exists and has been reviewed once, but must be fitted again. You can't return from it without stopping programs that fit.

**3. May a result be shown as a list of its parts, each part once?**
Today a result is written out in full, and a small run whose result repeats itself can fill 5 gigabytes just to print it. As a list it stays about as small as what the run held, and two equal results still look the same.
*Lean:* yes, in the record; the web page keeps showing the usual form when it is short. *If no:* the limit doesn't bound the memory of a run, and its page has to say so.
