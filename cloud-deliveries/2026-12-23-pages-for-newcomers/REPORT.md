# Pages for newcomers as one piece

Written 2026-12-23T10:22:56Z, after everything else was pushed.

**The pages are ready for the owner's decision.** [newcomers.patch](newcomers.patch) gives the repository a shorter README and five pages in reading order. It applies to commit 3208040f. [FOR-THE-OWNER.md](FOR-THE-OWNER.md) is the page for the owner, and [pages/](pages/README.md) shows the result.

## Still open

1. **The owner's yes or no**, and the three sentences named on the owner's page.
2. **One paragraph waits for the names.** In RECORD.md it is marked "About to change". When the evaluator has the names, apply [after-names.patch](after-names.patch) and run `checks/names.sh` again on the real change. Nothing else waits.
3. **The last corrections had no third pair of readers.** They were checked by script only.
4. **No person has tried the pages.** All four readers were AI sessions.

## What was done

**The plan came first.** [PLAN-BEFORE-READING.md](PLAN-BEFORE-READING.md) was committed before any draft was opened. The five pages kept their questions. One thing changed: the example with linear equations became a section of the first page, not a sentence in the README.

| Page | Made from | Main difference from the draft |
|---|---|---|
| README | 0343 with its replacement, 0355 | begins with the playground; 863 words instead of 1,622 |
| RUN.md | 0345 with its patch, 0338 with its patch | one command for any start; the equations have readable names and a recipe for one's own |
| WRITE.md | new | no draft taught a first program |
| RECORD.md | 0337 with its patch | uses the same example as the other pages, and a script that works on any record of edition 3 |
| MESSAGES.md | 0350 in the replacement | rows for the command line are gone, since the script handles it; six messages are new |
| SHEET.md | 0351 with its patch | tables; lines that only an implementer needs are gone |

SOURCE: four older pages changed where they contradicted the new ones or received the README's history: HOW-IT-WAS-BUILT, WHERE-TO-PICK-UP, DESIGN-EXPLAINED and the evaluator's README.

**One word for one thing.** *Refused*: the start never runs. *Stopped*: an allowance ran out. *Rejected*: a certificate is wrong. *Allowance*, *start*, *site* and *record* are used in one sense each.

## What was run (SOURCE, [checks/](checks/README.md))

- The commands of RUN.md as they stand, on an empty Ubuntu 24.04: all as the page says, with 13 PASS lines and 904 runs. In that test the GitHub address led to a copy of main with the patch applied.
- The browser steps in Chromium, from disk: every announced result, and no network request.
- All 46 quoted messages were produced by a slip of their own.
- 3,000 random expressions agree with the price list. A price changed on purpose was noticed.
- `read_record.py` accepts all 392 records with priced steps from the starts of edition 3, and notices a changed payment, a changed price and a missing ending.
- On an evaluator with the decided names (the scratch change of an earlier review), the record of first.json differs only by the member `interned`.
- Four walks: [WALKS.md](WALKS.md). Each reader wrote a program of their own and predicted its result and price rightly. A second program of one reader missed the price by 2 work, because a line of the price list was unclear; that line is reworded.

## What is claimed about proof and testing

SOURCE, from the files of main:
- "Nothing is proved in Loom" stands in DESIGN.md, line 1726.
- The evaluator's README limits the independent review to an early version.
- The compiler's list of open items records 36 established mismatches, so the README says that some runs still differ.

INFERENCE: no sentence on the pages sounds like acceptance or a frozen edition. Two of the four readers were still misled by "others can check it" in the first version, and the README now says that this is an aim.

## Found on the way

- 0355 pins its commands to an old commit and shows two example programs of different editions. Neither was taken over.
- The start in 0338 holds the common denominator before the numerators. My own first recipe had them the wrong way round; the check found it.
- A misspelt profile gives `unknown B8 primitive` or `missing member fixture_key`, depending on the program. Neither names the profile. PROPOSED: a message that does, with the next edition.
- IDEAS.md and DESIGN-EXPLAINED.md cite DESIGN.md by line numbers that have moved: "Nothing is proved" is cited at 1705 and stands at 1726. Not corrected.
- The patch contains the playground author's GitHub name, because it touches the lines beside the existing credit. It adds no name.

## NOT RUN

Windows, macOS and other Linux distributions; browsers other than Chromium; a download as ZIP; a real person; the pages as GitHub draws them; the real evaluator with the names; compiled programs.

Lessons: let a check read its expectations from the page itself, because it then finds a quote that is off by one character; give readers a program of their own to write, since that found the missing messages and the false "one line for each step".
New ideas: run checks/replay.py, msgs.py and prices.py at each change of the evaluator or an edition, so that the pages can't go stale (for the installer); a message that names a misspelt profile (for the next edition); a program that checks a whole record against its start (for the trusted checker).
