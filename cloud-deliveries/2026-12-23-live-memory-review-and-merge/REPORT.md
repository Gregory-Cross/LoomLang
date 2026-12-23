# Review of the limit on live memory, and its trial merge with seven operations

| | Verdict |
|---|---|
| Rule **scope** (patches 1, 2) | **PASS WITH NITS.** No wrong amount, check, name, price or refusal found |
| Rule **last read** (patches 1 to 4, `text-last-read.patch`) | **PASS WITH NITS.** The same |
| Trial merge with the seven operations | Works under both rules with four corrections. A plain merge is **silently wrong in four ways**, all in the division by a positive number |

**Can the owner decide with OWNER.md? Yes, after `corrections/2-owner-page.patch`:** every number on it is right, but its best argument against last read also holds, in part, against scope.

**Still open**
- **Owner:** scope or last read, and the page's other four questions.
- **Owner:** one edition or two ([ONE-OR-TWO-EDITIONS.md](ONE-OR-TWO-EDITIONS.md)).
- **Owner:** a division needs working space as long as its divisor, and the amount alive doesn't count it. The merge proposes to say so in the text and leave the amount as it is.
- **Owner or authors:** do the old operations of `a4-live` show digits as ranges? In the merge they do, so kept records made with the limit's draft alone would change there.
- **Authors:** no kept start of the project reaches the new code (nit 3).
- **The merge has one author and my comparison.** Its source had no line-by-line review by a second person.
- **NOT RUN:** the pinned OCaml 5.5.2 and Windows (their two image digests stay old), the source gate, the written-order scan, `compiler/check_pins.py`, compiled programs, Lean, storage and delivery failures under `a4-live`.

Statements are INFERENCE from my own runs unless marked. All builds are Linux with OCaml 4.14.1. A subagent made the merge, including the lines for the text; I did the review and extended my evaluator. I wrote that extension from the operations' own text, but I had already read the merge's `TEXT.md` and `NOTES.md`, not its code. So the prices, names and values are a second reading; the lines on what is alive are less independent.

## Part one: the review

**1. The evaluator from the text.** [own/own.py](own/own.py) was committed before I opened the patches. The text left me no choice that changes an amount, a price or a refusal. [own/NOTES.md](own/NOTES.md) lists six places; the three still open belong to edition 3, where the text sends the reader.

**2. The comparison.** At every event it compares site, visit, price, formed names, the balances left and all six numbers of the check. For checked events it also compares the order of the phases, for refusals by L the holds and deficits. Then come the ending, its value and `largest_alive`.

| Drawn programs | Scope | Last read |
|---|---:|---:|
| 3,000 programs: runs, events | 35,426, 790,344 | 35,514, 774,207 |
| 700 more, with the names in slots and both observers | 0 differences | 0 differences |
| 1,000 more, for calls below a child that is run twice | 0 differences | 0 differences |
| **Differences in all of them** | **0** | **0** |

What really ran, for scope: 17,255 jumps, 4,005 runs with three waiting calls at once, 9,296 selections of a rule, 265 runs where no rule matched, and 15,797 refusals by L at eight kinds of event. Last read is alike. As a control I compared the image of last read with scope: 476 differences in 200 programs. The third row is a second draw, made because three planted faults had stayed silent.

**3. The proofs.** I read claims 0 to 7 line by line and searched for a breach of 0, 1, 3, 4, 5 and 6 at every step of 500 programs under both rules, and of 500 more with the seven operations. **There was no breach** ([results/claims.txt](results/claims.txt)). Claim 2 was tested by running both observers. The witness of the sharper bound is reached where the text says so.
- **One sentence is false, at the end of 7:** "under scope one more read of a name that is in scope adds at most to the rooms and operands". If the read carries the value out of the scope, the value lives on. One such program goes from **72 to 137 under both rules** ([results/owner.txt](results/owner.txt), last two lines). No other claim uses the sentence. Correction: `corrections/1-proofs-claim-7.patch`.

**4. The patches as source.** I found no second place in the evaluator that does the same work unpatched. I planted 23 faults for scope and 36 for last read, 37 different ones, and **all were seen**.
- Three were silent until the second draw: a mark for the first run of a shared child that leaks into a called definition or a rule, and an unread variable of a rule that stays.
- A missing or malformed L, a fourth member and L under older profiles are answered as the text says.
- The probe images give the same records in 180 runs for each rule.

**Nits**
1. The false sentence in PROOFS.md (above).
2. OWNER.md: see 6.
3. The patches add no `a4-live` start to the project's suites, so a later change can break the limit while all suites pass. PROPOSED: keep a small suite. It should contain a call below a shared child, a rule with an unread variable, a jump from a rule's body, and a grant short in both C and L; only 1 of 105 programs saw the fault for the last one.
4. Under last read, PROGRAM-INPUT.md still describes a jump as under scope. Correction: `corrections/3-program-input-last-read.patch`.
5. SOURCE, the author's report says it too: the new comparisons have no guard mark and no probe site, and a descriptor file is missing.

**5. Editions 1 to 3 keep their bytes.** All 13 suites, regular and probe, equal the digests bound in the commit, for both rules. So do 1,704 start documents kept in the repository and 800 drawn programs of editions 1 and 2, both observers (5,008 runs, 2 of them too slow to judge). 2,800 drawn runs under edition 3 and other older profiles are equal too; 1,468 of them are document errors.

**6. OWNER.md.** I wrote its programs again. **Every program number is right**, on my evaluator and on both images. "15 of 20" agrees with the author's table; I don't have that package. Two things make it less than fair, and `corrections/2-owner-page.patch` repairs both:
- *Against last read:* it says that one added read can nearly double the need. Under scope that happens as well, when the read carries the value out.
- *For last read:* it doesn't mention 36 % more release places in the code, nor that an optimizer must keep the old ones. SOURCE: both are in RUNTIME.md.

**7.** The verdicts are at the top.

## Part two: the trial merge

**8. What is alive.** [merge/TEXT.md](merge/TEXT.md) was written before any code was opened, by its author's account, and has the lines for the text. In short:
- Operands are alive during the step, and the growth is the construction, for all seven.
- A division by a positive number forms three values: quotient, remainder, tuple. The parts are alive only through the tuple. When `get` takes one out, the tuple and the other part die.
- In a division by zero, the zero stands and costs nothing, and the remainder is the dividend itself.
- No proof falls. The sharper bound needs work ≥ construction for the new rows, which holds.

**9. Where a plain merge is silently wrong**

| Place | What goes wrong | With the correction taken back, of 19 tests fail (scope, last read) |
|---|---|---:|
| names of quotient and remainder | looked up by content, so both can get one old name | 2, 2 |
| member `interned` | still written for them | 1, 1 |
| one body for each event | a part taken out counts 0; under last read the next read of it ends the run with an internal error | 2, 3 |
| check of a division with a ≥ b | none: it forms its values however small L is | 9, 9 |

The plain merge fails 11 of the 19 tests under each rule. Two follow-up faults have tests too: the tuple's own cost, and the held work that a refusal must release. The tests are in [merge/tests.py](merge/tests.py), the patches are `merge/M1`, `M1-pins`, `M2`, `M2-pins`, in this order on 3208040f. I applied them fresh: the pins hold, the 13 suites are equal in both images, and the 5,008 older runs are equal.

**10. The comparison.** 2,000 drawn programs for each rule, 47,683 runs with 32,352 divisions that form parts: **0 differences**. My evaluator sees the plain merge and every correction taken back ([results/plain-and-taken-back.txt](results/plain-and-taken-back.txt)). One edit can't be tested: the row table `rows` isn't consulted for this profile.

**11.** [ONE-OR-TWO-EDITIONS.md](ONE-OR-TWO-EDITIONS.md) has the five lines, without a decision.

## Files

`own/` my evaluator and its notes · `checks/` my programs · `results/` their output · `corrections/` three patches on the author's files · `merge/` text, patches, tests and notes of the merge. `compare.py` runs as `compare.py IMAGE scope|last FROM TO [--ops …]`; `build.py REPO OUT --locked` makes an image.

Lessons: a draw of 3,000 programs with 0 differences still missed three planted faults, so plant faults inside the least visited combinations (a call below a child that is run twice) and draw for each silent one (`results/faults-last.txt`).
New ideas: PROPOSED · keep the smallest start that sees each planted fault as the edition's own suite; let the reviewer's evaluator find sums by walking from all holders, since it then can't share a counting mistake with the evaluator; when a rule for names or amounts changes, search for every place that can form more than one value in one event.
