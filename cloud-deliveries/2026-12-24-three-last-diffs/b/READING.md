# B. The run sheet: MY-LINES.diff read line by line

**GO.** No change by me. SOURCE, run here on Linux, unless marked. NOT RUN: Windows, PowerShell 5.1, Wine.

**1. The two lines of the tool are right.**

- *A signal's words count as a crash.* `SIG`, capitals or digits, a colon and a space, at the start of a line. My 13 cases ([lines.py](lines.py), [output](lines.txt)): Go's words for three signals are `unfinished`, also after a warning. Refusals that only mention such a word later in the line stay `refused`. If the pattern ever hits a real refusal, the word is `unfinished`, never `finished`.
- *The folder above must be there.* Eleven paths: relative, through a link, through a file, through a dead link, with `..`. Each is right, and `No:` comes before the program is started.
- Each line taken out again: the delivered tests fail (2 and 1 not as expected).

**2. The page's new last sentence was read blind.** The reader had only the page. From "If the check also said `ANOTHER program`, the two programs may also simply not be alike" they drew the right things: a third explanation beside a changed record and trouble in a run, no proof of cheating, and it falls away with the same program. They found the words "not be alike" vague and the list before it a little too closed. Nothing they understood wrongly, so I left it.

**3. On the final series of edition 4: it fits, and its tests pass.** Both patches apply after series 1 to 8, on the old proofs and on package A. `test_run_sheet.py`: 259 as expected, 0 not, there and on main. `check_pages.py` on edition 4: 103 as printed, 0 not.

**4. "Refused" in edition 4.** All 843 documents of its set, both observers, 1,686 runs ([sheet4.py](sheet4.py), [output](edition4.txt)). A planted fault in the verdict was seen (365 runs changed their word).

| Edition 4's page | Runs | The sheet |
|---|---:|---|
| a refused document (exit 2, a line beginning `refused:`, `program:`, `document:` or `reader:`) | 365 | `refused` |
| a start with a pre-entry report | 63 | `refused` |
| an event "refused for work" or "for construction" | 430 | `finished`, with `stop` in the line. The sheet's page says so: "an allowance ran out" |
| stopped by the schedule, a result, no rule fits | 828 | `finished` |

So the sheet calls each of these runs what edition 4's page calls it, but one word has two uses: edition 4 also says *refusal* where an allowance runs out.

**One difference, not in this evaluator but possible in another:** exit 2 with other words, such as `out of memory`. Edition 4 calls that incomplete; the sheet says `refused`. The sheet's page warns of it ("running out of memory or disk can look like this too"). PROPOSED, for the page, once edition 4 is on main: "For edition 4, only a line that begins with `refused:`, `program:`, `document:` or `reader:` is a refusal; with other words the run is incomplete."

**5. WINDOWS.md.** Every block, checks 1 to 8, 10 and 11, and the way back were typed in PowerShell 7.4.6 on Linux as the page shows them ([win.py](win.py); `/` for `\`, scratch folders, `utf8BOM` for `UTF8`, `py` as a function). Each gave what the page says; check 1 gave 259, as it must on Linux. After the way back the clone was clean. Check 9 needs Windows.

Read for 5.1, INFERENCE: `Sheet` and `py` are no names of PowerShell, and the one-letter variables are free; no `&&`, no `||`, no `? :`, no `utf8BOM`; `-Encoding UTF8` writes the mark there that check 7 needs; `"$o\"` is closed as it looks, since a backslash means nothing there. The number 243 of check 1 stays INFERENCE.
