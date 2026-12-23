# For the owner · the three questions again

Questions 1 and 2 stay as asked; 2 has new numbers. **Question 3 changes: it touches something you have decided.**

**1. What does a call count while it is still open?** Unchanged. I tried to break the proposal and couldn't.
*Lean:* one for the call, and one for each thing it holds on to while it waits.

**2. How long does a name hold on to its value?** To the end of the part where the name is valid, or until the last place where it can be read.
New: on three programs of the shelf the second needs 45 instead of 113, 37 instead of 101, 117 instead of 185. On the other hand, a line of text in a branch that is never taken can then change the number.
*Lean:* to the end of its part, now. It can be loosened later without stopping any program that fits, and there is a simple step in between: a call that comes last lets go of everything (NAMES.md).

**3. May a result be shown as a list of its parts, each part once?**
You decided for edition 3 that a result is written out in full, each repeated part again. The list would change that for the new edition only; older records stay as they are. Two equal results still look the same, and the web page keeps the usual form when it is short.
*Lean:* yes. *If no:* the limit doesn't bound the memory of a run, and its page has to say so.
