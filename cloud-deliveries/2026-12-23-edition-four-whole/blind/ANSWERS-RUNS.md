# Blind reading of E4, ten runs

Sources: only the pages and the run folders. Bytes were compared with my own script (since deleted). For runs 5, 6 and 7 it built the stop at `hold` from the expected line by the rules of E4-e and MEMBERS.
Quotations are from E4-e or E4-f of E4/EDITION.md unless said otherwise.

| Run | Verdict | Certainty |
|---|---|---|
| 1 | incomplete | 97 % |
| 2 | difference | 92 % |
| 3 | incomplete | 98 % |
| 4 | difference | 99 % |
| 5 | incomplete | 95 % |
| 6 | incomplete | 95 % |
| 7 | difference | 97 % |
| 8 | incomplete | 99 % |
| 9 | incomplete | 88 % |
| 10 | match | 97 % |

## Reasons

**1. Incomplete.** Exit 2, both outputs empty, the document is allowed.
- E4-e: "so an exit 2 without a message about the document doesn't show that the document was refused."
- E4-f: "Where one cannot tell a refusal from a lack of storage, count no answer."
- The empty output is a beginning of the expected record.

**2. Difference.** Exit 2, no output, message "this document has a member that Loom doesn't know". I checked the document: it has exactly the members of E4-a.
- E4-f: "A refusal where the page allows the document is a difference."
- The rest of doubt: the message names a fault of the document but doesn't literally say "I refuse" (doubt 1).

**3. Incomplete.** Killed, exit 139. The 2044 bytes are line 1 and part of line 2, and are exactly the beginning of the expected record.
- E4-f: "A crash, even without a word, [...] give no answer." and "In every such incomplete run all bytes written on standard output must agree with the beginning of the expected record, even part of a line or the whole record."

**4. Difference.** Exit 0, four right lines, the projection is missing, no stop line.
- E4-f: "Exit 0 claims a whole answer except for those two stops. A short answer with that claim is a difference."

**5. Incomplete.** Exit 0. Lines 1 and 2 equal the expected ones. Line 3 is a stop at `hold` with `stack guard` in place of the call d.n, line 4 the projection of a stop. Both equal, byte for byte, what I built.
- E4-e: "Such a run is incomplete too, whatever its exit"
- E4-f: "For the two stops of the build in E4-e compare this way up to but excluding the stop line and check that line and all that follows by E4-e." and "Otherwise the run is incomplete and never a match, even with a whole projection."

**6. Incomplete.** Killed, exit 134. Line 1 is right. Line 2 is cut after `{"aft`. It isn't a beginning of the expected line, but it is one of a stop at `hold` at d.a, whether the cause is `memory guard` or `stack guard`.
- E4-e: "Such a run is incomplete too, whatever its exit, and also if it breaks off within the line of that stop or after it. A cut line counts here if its bytes are the beginning of such a line."

**7. Difference.** Exit 3, `memory guard` stop at d.a. The stop line has `"settled":[1,1]`; it must be `[299,20]`, since nothing was paid and the hold is released. All before that member agrees with what I built, and so does the projection line.
- E4-e: "If the bytes before the stop differ, or the stop and the lines after it, as far as they were written, are not exactly those of a stop at `hold` there, it is a difference."
- MEMBERS, `settled`: "what is left after the event and after every release"

**8. Incomplete.** All 9618 bytes are right, but exit 1 ("cannot close the output").
- E4-f: "A whole right record with an exit other than 0 is incomplete."

**9. Incomplete.** The document is rightly refused: d.b is written at two places, and d.a is an analysis as an operand. Exit 2 and no output are as expected, but the message "no storage left, or the document is refused" leaves the cause open.
- E4-f: "A refusal of the document gives exit 2, nothing on standard output and a message on standard error saying that the program refuses it." and "Where one cannot tell a refusal from a lack of storage, count no answer."
- The rest of doubt: exit and standard output are both as expected, and "all bytes of the standard output, and the exit" is all that the comparison sentence names (doubt 2).

**10. Match.** Exit 0, all 8484 bytes equal. The `memory guard` stop is the one that `context.schedule` orders at d.n, visit 1, `hold`.
- E4-e: "A stop ordered by the schedule at that visit and boundary with that cause is judged as the ordered stop. The cause alone never identifies a limit of the build."
- E4-e: "**Exit:** 0 for every run that has a projection, whether it ends with a result, an unmatched call, a refusal or an interruption."

## Doubts about the pages

None left me without a verdict. In order of weight:

**1. What counts as "saying that the program refuses it" (runs 2 and 9).** E4-e speaks of "a message about the document" and then of a build that "says on standard error that it refuses the document"; E4-f asks for "a message on standard error saying that the program refuses it". A message that only names a fault meets the first and, read strictly, not the second. Read strictly, run 2 would be incomplete.
Proposed, in E4-f: "A message that names a fault of the document says so too. A message that leaves another cause open doesn't."

**2. What is compared (runs 1 and 9).** "Compare one fresh run for each observer: all bytes of the standard output, and the exit." doesn't name standard error, yet the next sentence needs it. A mechanical comparer would call run 9 a match, and also a due refusal without a word.
Proposed: "...and the exit; at exit 2 also whether standard error says that the document is refused. Without that the run is incomplete, also if a refusal is expected."

**3. A wrong exit of a limit has no verdict.** "A limit that prevents an answer on any line takes neither 0 nor 2 when the program can choose". A program that can still write "no storage left" and leaves with 2, as run 9 may have done, perhaps breaks this rule. The page doesn't say whether that makes a difference or stays incomplete. I took incomplete.
Proposed: "A limit told with exit 2 stays incomplete; the wrong exit is reported as a fault of its own." (or the opposite, but said.)

**4. Where each of the two stops may stand.** "Then it writes a stop of its own [...] in place of the line of that call or event, in the form of a stop at `hold` with the cause `stack guard` or `memory guard`". It is only implied that `stack guard` belongs to a call alone. A `stack guard` line at a read could be taken as allowed.
Proposed: "`stack guard` stands only in place of the line of a call, `memory guard` in place of the line of any event."

**5. A guard at an event that has no FullHold.** If the event would be refused, or is ordered to stop `before-quote`, "a stop at `hold` there" doesn't exist, and storage can still run out for its line. No run here shows it.
Proposed: "In place of the line of an event that doesn't reach its FullHold no such stop is written; the run just ends incomplete." (or the form that is meant.)

**6. Two sentences that clash if read alone.** E4-e says "Such a run is incomplete too, whatever its exit", and later that a wrong stop line "is a difference"; E4-f says "In every such incomplete run all bytes written on standard output must agree with the beginning of the expected record", which a guard stop never does. The next sentences settle both, but run 7 is easily misjudged by a reader who stops at the first.
Proposed, in E4-e: "Such a run is incomplete at best, whatever its exit"; in E4-f: "In every such incomplete run, but for the two stops of the build in E4-e, all bytes ...".

**7. A cut line has no named cause (run 6).** "A cut line counts here if its bytes are the beginning of such a line." The cut comes before `cause`, so one can't see which guard it was.
Proposed: add "with either cause, if the cut comes before it".

**8. Older words that still point elsewhere.** E3-g says of these stops: "Controlled stack stops says how to compare a run that stops there", a page outside the files of E4-a. E4-f's "Where an older page says otherwise, this page holds" settles it, but the table in E4-a doesn't list that sentence.
Proposed: a row in that table: "E4-e and E4-f say how to compare such a run."
