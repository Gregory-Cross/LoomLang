# Edition 4: what is still asked of the owner

1. **After the runs on Windows: is the number of places that a checking tool can't explain by itself acceptable?** Expect a number near 2,800, and 0 of the kind that must be zero. The number is that large because the evaluator was made faster since the last time it was counted. What it means, in three sentences: Each row is a place in the evaluator's text where it chooses between two ways or reads a value, and where no machine has checked that the test build reports this choice. A row is no fault that was found, only a place that a person still has to look at. Most of these are old places beside changed text, the new ones come from the seven operations, and none is of the kind that must be zero.
   One place behind which a fault could hide is known by name: the limit on the length of a very long result (8,000,000 digits). A test for it would need hours.
2. **Then: may edition 4 be frozen?** The answer should name the digest of the page, which stands in [DAY.md](DAY.md), row 2.

**Worth knowing before 2.** The last repairs changed no price, no answer and no record. They changed how a run is judged and what is tested:
- You decided that a refusal must say that it is one. The page now says how: a line on the error output that begins with `refused:`. Three other words count too, because our evaluator and the one by nnevess have always used them. So a program that runs out of memory or crashes can no longer pass for one that refused.
- Our evaluator itself broke this rule in two cases: a document that is too long, and a wrong command. Both are mended.
- The test set has grown from 565 to 843 documents. The new ones test mostly what edition 4 took over from edition 3.
- The compiler no longer crashes on a malformed program. It says what is wrong.
- Two faults in compiled programs are known that no check would see: arguments handed over wrongly, and a program that says yes before its first step. No program of ours is known to do either.
