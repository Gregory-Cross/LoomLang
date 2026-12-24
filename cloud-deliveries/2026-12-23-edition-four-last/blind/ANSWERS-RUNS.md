**1: no answer.** E4-e: "A cut line counts here if its bytes are the beginning of such a line and no longer that of the expected one."
Bytes: exit 134; 2143 bytes. Line 1 (0-1776) equals the expected line. The rest leaves the record at byte 1777+ and equals, to its end `{"aft`, the start of the stop at `hold` that I built for d.a.

**2: difference.** E4-e: "If ... the stop and the lines after it, as far as they were written, are not exactly those of such a stop there, it is a difference."
Bytes: exit 3; line 1 equal; the `memory guard` stop at d.a has `"settled":[1,1]` (offset 2695). Nothing was paid and the hold was released, so it must be `[299,20]`. All else in it is right.

**3: match.** E4-e: "A stop ordered by the schedule at that visit and boundary with that cause is judged as the ordered stop."
Bytes: exit 0; all 8478 equal. start.json orders `hold`, d.n visit 1, cause `memory guard`; line 4 stops exactly there.

**4: difference.** E4-f: "A short answer with that claim is a difference."
Bytes: exit 0; 8836 of 9612 bytes, four whole lines, all equal, no stop line; the projection is missing.

**5: no answer.** E4-f: "Where one cannot tell a refusal from a lack of storage, count no answer."
Bytes: exit 2; 0 bytes on output; standard error `no storage left, or the document is refused`. The refusal is due (site b is written in two places, operand a is an analysis), but the run doesn't say that it refuses.

**6: difference.** E4-f: "A refusal where the page allows the document is a difference."
Bytes: exit 2; 0 of 9612 bytes; standard error `this document has a member that Loom doesn't know`. start.json has only the members that E4-a lists.

**7: no answer.** E4-e: "Such a run is incomplete too, whatever its exit".
Bytes: exit 0; lines 1-2 (0-3451) equal. Lines 3-4 are byte for byte the `stack guard` stop at the call d.n and its projection, as I built them from E4-e and MEMBERS (5364 bytes in all).

**8: no answer.** E4-f: "A whole right record with an exit other than 0 is incomplete."
Bytes: exit 1; all 9612 equal; standard error `cannot close the output`.

## Doubts
- **Unclear refusal (5).** E4-e says a build that ends with exit 2 by rule "therefore says on standard error that it refuses the document". One could call a message that leaves it open a breach, so a difference. I took the more exact sentence of E4-f.
- **False reason (6).** "neither the place nor the words are fixed" is about real breaches. No sentence says if a message about the document may hide a lack of storage; I took it at its word.
- **Exit of the two stops (7).** "Its exit isn't 0. A build that can still choose it takes neither 0 nor 2" and "whatever its exit" clash until one reads "There is one exception" as covering the exit too. E4-f says so clearly.
- **Is the limit real (7)?** The stop comes at the first call of the run. The page doesn't ask whether a bound on open calls so low is credible or was named by the build.
- **Cut stop line (1).** The cut is before `cause`, so nothing tells which guard it was, or if it was one. "counts here if its bytes are the beginning of such a line" seems to make that enough. "Then it writes a stop" could be read as asking for a proven limit.
- **"Incomplete" and "difference" (2).** "Such a run is incomplete too, whatever its exit" could be read as the verdict even for a wrong stop line. The later sentences make the difference win.
