# Review of eight results

**Both mathematics programs hold, and so does every price on the sheet. Five results can go in with their patches; three go back, each with a replacement; the one for 0347 needs its own review first. No page should go to strangers unpatched.**

| Result | Verdict | Into the repository? | For strangers? |
|---|---|---|---|
| 0345 Linux in ten minutes | **PASS WITH NITS** | yes, `0345/add-linux-quickstart.patch` | yes, patched |
| 0351 edition 3 on one page | **PASS WITH NITS** | yes, with `0351/SHEET.patch`, marked draft | yes, patched, as a reference and not as a first page |
| 0340 a permutation from its cycles | **PASS WITH NITS** | yes, with `0340/0340-page.patch` and `0340-method.patch` | yes, patched, after somebody has opened its one citation |
| 0346 finite groups with certificates | **PASS WITH NITS** | yes, with `0346/0346-RUN.patch` and `0346-PAGES.patch` | yes, patched |
| 0349 what others have done | **PASS WITH NITS** | yes, as an evidence folder, with `0349/0349-corrections.patch` | no: too dense; a one-page text is still to be written |
| 0350 what the messages say | **RETURN** | take `0350/QUICK-ERRORS-into-repository.patch` in its place | yes, the replacement |
| 0343 a newcomer walks in | **RETURN** the author's patch | take `0343/take-these.patch` in its place | yes, the replacement |
| 0347 an event-by-event drawing | **RETURN** | not yet: `0347/draw.patch` repairs it, but needs its own review | not yet |

## Still open

**For the owner**
1. **What "formed" means in "the k-th value formed is value k".** The evaluator and EDITION.md:63 give a number only to a *new* value. If the same tuple is formed twice, both are value 1 and the next is value 2. The patched sheet says so. If a repeated value should count too, the edition and the evaluator have to change, not only the sheet.
2. **K0 and H0 only.** The evaluator also accepts `K1`, `H9` and the empty string. The sheet now states the rule; nothing enforces it.
3. **`the start has 2 pre-entry faults`** names no fault and no place. Listing them without an order would help beginners, but the text also stands in the C runtime and in 33 frozen files.

**Not done**
- **0349: eight of the ten cited sources were read.** This session's network blocks the hosts of the cited links, so the eight were read in their official GitHub sources. Five further works, not cited by the author, were opened there too. L01, L02, L03, L07, L08, L09, L10, L14 and L17 were not opened.
- **0340:** the citation of Thibon (2001) could not be opened, for the same reason.
- **The replacements for 0343, 0347 and 0350** were written by the reader who reviewed the original. I looked them over and ran samples; that is not an independent review.
- Nothing ran on Windows, and no human newcomer took part.

## The results one by one

"Reader" is the separate reader of that result. "I" is the session that judged them, with spot checks of its own. Each folder has the expectations written first (`EXPECTED.md`), the review and the scripts. Statements are SOURCE unless marked.

### 0345: PASS WITH NITS
I followed the page on a fresh Ubuntu 24.04 without OCaml. After about 31 seconds of machine time the evaluator stood, with all 13 suites (904 runs) at the digests in `run.py`.
- **The command that fails:** `sudo apt-get install … ocaml …` gives `Unable to locate package ocaml` on a new machine, because `apt-get update` is missing.
- The script accepts only one version of `run.py`, so the next change there would break the page. The patch removes that pin.
- The visitor can't run a start of their own. The patch adds `run START.json`.
- The difference from the pinned Windows build is said clearly.
- `playground/test/build_reference.py` already builds on Linux, but not with the OCaml 4.14.1 that Ubuntu ships.

### 0350: RETURN
The reader made 57 mistakes: 15 are on the page, 8 partly, 5 only named, 29 missing. Every quoted message is real, but the advice is wrong for four common slips.
- **Smallest example:** write `a3a` for `a3a-pair`. The message is `missing member fixture_key`, the page says to add it, and that only brings the next refusal. I reproduced this.
- The page blames `root` for every `unknown site`, covers `unknown definition` only for `entry`, and advises a comma where a decimal point is the fault.
- The corrected page covers 52 of the 57.

**Which words are worth a change of frozen tests?** Two of the 17, both in another form than proposed, and one more of the reader's:

| Message | Change |
|---|---|
| `expected '"'` after an extra comma | say `expected a member name in double quotes` |
| `unknown site` | keep the words, give the path of the reference |
| `unknown definition` in a call (reader's addition) | keep the words, give the path of the call |

No suite digest moves; two frozen error files hold an old path. But every change of the evaluator renews its source, image and site-table digests, so make the three with the next edition. The other 15 aren't worth it: changing `unadmitted-handle` alone moves 8 of 13 suite digests. `PROPOSED-three-messages.patch` is a sketch and must not be applied as it stands.

### 0351: PASS WITH NITS
No line is false. Three programs were written from the sheet alone, with the prices said first: 96/8, 39/11 and 61/3 (work/construction). All were right, and each stopped with one unit less. The price formulas agree with 1,962 runs.
- **Line 9** makes the zero look like an exception to the numbering of values. **Line 59** uses K0 and H0 without a word on them. Both now follow the decisions.
- **Missing:** how to run a start; when `else` may be `null`; how binders are named.
- The patch adds these and a second example, and drops six lines that only an implementer needs. I ran that example at 96/8, 95/8 and 96/7: it returns, stops for work, stops for construction.

### 0343: RETURN the author's patch
It applies and its links are good, but it tells a stranger "Stop here" although two things in the repository run: the playground in a browser, and the Linux build. The ten changes:

| Take, shorter or corrected | Take half | Leave |
|---|---|---|
| 1 the JSON is a fragment; 2 "always works"; 4 title; 6 toolchain warning; 7 commands; 8 the real program first (the best one) | 3 representation, not fit; 10 the menu, not the evidence cue | 5 observer wording; 9 comparison with Python and proof tools |

`take-these.patch` adds 196 words net to the README, where the author's adds 299 there and 178 to the evaluator's page. `optional-after-linux-quickstart.patch` adds the link to 0345 once that page is in.

### 0347: RETURN
**Smallest example:** any run that adds two numbers or forms a tuple is refused, because the evaluator writes `interned` and the tool rejects that word. Of 488 records of edition 3 it draws 353. An ordinary record of mine was refused as well.
- It also draws false records: 12 of 36 planted faults pass, among them a failure turned into `result: 5`.
- At the width of a phone the letters are 4 to 7 pixels high. Without colour it stays readable.
- It never shows the price of an event.

With the patch: 488 of 488 drawn, 36 of 36 faults refused, letters of 12 to 16 pixels. I looked at a cut run at phone width; it is right and readable. The patched picture can still repeat a false result from a false record, and it says that it doesn't check the result.

### 0349: PASS WITH NITS
No sentence claims a first, a proof or full verification for Loom. Corrections:
- one section number that the audit had fixed in only one of two places;
- a gap in the ACL2 checker that has since been closed;
- "independent" Lean kernels, some of which are ports of another;
- the missing sentence that nothing is proved in Loom.

CakeML was missing. It proves what Loom's rule asks for: compiled code may stop early only for a declared resource.

**Take proposal 1 first**, a small separate program that recomputes every paid row of a record. It is cheap, and it finds a fault that two agreeing evaluators share. Then 2 (the record format as a page), 5 (a second evaluator with the same bytes), 4 (static price bounds). Proposal 3 largely exists already. The costs behind this order are INFERENCE.

### 0340: PASS WITH NITS
No wrong certificate was accepted and no right one refused: 73,787 pairs on the reader's own interpreter and 477 runs on the evaluator, plus 159 of mine (143 answers compared, 16 wrong shapes). Prices match in all 507 rows of the author's table. With one unit less the run stops, and the claimed largest sizes are right on both sides.
- **The missing case:** the constructor doesn't check its input. `⟨0⟩` returns `⟨2,⟨⟩⟩`, which is no permutation, and the page doesn't say that its parts must be positive.
- The proof on the page skips why orbits don't meet and why two reversals cancel. The patch has the whole proof; I read it line by line and found no gap.

### 0346: PASS WITH NITS
No wrong certificate was accepted and no right one refused: 64,190 starts on the reader's own interpreter, 209 of them on the evaluator, and 13 written by hand by me. The price formula, worked out by hand, equals all 96 accepted rows.
- **False as written:** "a certificate exists exactly when order-count distributions differ". Smallest counterexample: the groups of order 1 and 2 differ, but the program refuses every claim about tables of different size.
- **The missing case** in the proof is input of the wrong shape. The program handles it.
- `RUN.md` can't be followed elsewhere: it names a folder that doesn't exist and accepts only the author's own binary. The patched one was followed to its end, with the author's exact outputs.

## The pages together

They don't contradict each other on the rules. `PAGES-TOGETHER.md` has the details.
- **Words that differ:** "refused" means three things: a start that never enters, a grant that ran out, and a certificate answered with no. PROPOSED: refused, stopped, rejected.
- **Said twice:** how to run a start (in different ways), that this isn't the Windows build, exit codes. PROPOSED: one command everywhere, the `run` of 0345. It ran seven starts from four of the results.
- **Order for a newcomer** (PROPOSED): README, the playground, 0345, 0350, 0351, 0346, 0340. The pictures of 0347 belong inside those pages, and 0349 is for readers from the field.
- **What no page does:** show how to write a first start by hand.

## Order of installing (PROPOSED)

1. `0345/add-linux-quickstart.patch`
2. `0343/take-these.patch`, then `0343/optional-after-linux-quickstart.patch`
3. `0350/QUICK-ERRORS-into-repository.patch`
4. the patched copies of 0351, 0346 and 0340
5. 0349 as evidence, and 0347 after a review of its patch

Steps 1 to 3 apply together to 3240bc18. The patches for 0340, 0346, 0347, 0349 and 0351 change files on the author's branches. The deliveries there are sealed, so apply them to the copies that enter the repository.

## NOT RUN

The Windows build and the probe image; compiled programs; other Linux distributions; browsers other than Chromium; a real phone; a human newcomer; the authors' own check scripts, except where the script is the result.

Lessons: test advice, a viewer or a sheet with something its author didn't make: a different slip with the same message, the evaluator's whole suite, a program written from the page alone. That found the main faults of 0343, 0347 and 0350.

New ideas: open each test of a certificate checker in turn and list what then gets through, which shows the tests that carry the soundness (for every certificate program); raise each number of a record by one and see what a viewer or checker still believes (for the playground and the record comparers); run the examples and quoted messages of the pages at every edition (for the installer).
