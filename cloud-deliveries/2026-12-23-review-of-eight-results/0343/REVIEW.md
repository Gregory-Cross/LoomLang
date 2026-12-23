# Review of 0343: "a newcomer walks in", ten changes to two README files

**Verdict: RETURN the patch as it stands; use `take-these.patch` instead.** The author's patch applies and its links are good, and its aim is right. But it tells a stranger to stop, while the repository already holds two things the stranger can run. It also adds 477 words net. Eight of the ten changes are worth taking in a shorter or corrected form, and two are better left out.

Line numbers below are those of the author's patched files.

## Findings

**1. The patch hides the routes that work (decisive).**
README.md:50 says "**Stop here if you do not already have the exact recorded distribution.** … This README gives no verified fresh-install route." reference/ocaml/README.md:11 offers the printed example "as a read-only demonstration instead". The repository at 3240bc18 has:
- `playground/index.html`, which runs edition 3 in a browser with nothing to install. SOURCE: opened from disk in Chromium, it made no network request and stepped through its first example to "Result: 5".
- `playground/test/build_reference.py`, which builds the reference evaluator on Linux with an ordinary OCaml. SOURCE: with OCaml 5.5.2 all 13 suites (904 runs) give the recorded digests.

The author read only the two README files (the report marks the playground "NOT RUN for content"), so the limit of the reading became advice to the reader.
*Correction:* put both routes under "Try it", before the Windows build.

**2. The commands in today's README fail on a fresh machine. The author's change repairs this, but does not say so.**
README.md at 3240bc18 passes `--out C:\temp\loom\build`. `run.py:398` calls `out.mkdir()` without `parents`, so the build stops with `FileNotFoundError` if `C:\temp\loom` does not exist. SOURCE for the function; INFERENCE for the whole command on Windows.
*Correction:* one `New-Item` line. The author's nine lines do more than is needed. The line `$env:LOOM_OCAML_TOOLCHAIN = '<recorded distribution directory>'`, pasted as it is, overwrites a setting that was right. The exit-code checks are not needed, because `run` refuses a missing build folder itself.

**3. The evaluator guide would stop showing the reviewed run.**
reference/ocaml/README.md:23 changes its command from the default suite to `--suite b3`. The only independent review that page records is of the baseline suite (47 starts, 94 runs); `b3` is author evidence. The root README already runs `b3`.
*Correction:* leave the command and the sentence after it.

**4. A hedge that says nothing.**
reference/ocaml/README.md:65: "subsequent source editions report author evidence only unless specifically distinguished". The next paragraphs already say it edition by edition, and the I4 section carries no label at all.
*Correction:* leave it out.

**5. "The construction grant [is] not shown" (README.md:41) replaces a fact with a warning.**
The facts are short: these are starts G01 and G05 of the linked file, with construction grant 0.

## The ten changes

| # | Change | Verdict | Reason |
|---|---|---|---|
| 1 | Say that the JSON is a fragment | take changed | True. Name the start (G01), link the file, and say what the rest holds. |
| 2 | Replace "always works" | take changed | "Always works" is too strong: a run may stop or a rule may fail. DESIGN §10 says this of every *admitted* program, so "every accepted program". Shorter. |
| 3 | Define fit and representation | half, changed | Representation: right, a name need not be cheaper. Fit: leave; 24 words for 10, repeating the sentence before. |
| 4 | New title for the evaluator guide | take changed | "increment 1" is out of date. Just drop it. No link uses the old anchor. |
| 5 | Observer option, baseline or b3 | leave | True, but needed only because of the changed command (finding 3). The page already says it under "Suites". |
| 6 | A stop before the toolchain commands | take changed | Finding 1. One sentence that the toolchain is not in the repository is enough. |
| 7 | Placeholder, fresh folders, exit checks | take changed | Finding 2: one line. |
| 8 | The real program before the invented syntax | take changed | The best of the ten for a stranger. Done inside "A taste", so `#a-taste` and `#try-it` keep working. |
| 9 | Comparison for Python and proof readers | leave | True, 74 words, but it answers a question few ask on the first screen, and "Nothing is proved" is in the status table. |
| 10 | Menu at the top; old and new evidence | half, changed | Menu: yes, to the browser route and IDEAS.md. The evidence cue: finding 4. |

Better for a stranger: 1, 2, 7, 8 and the menu of 10. Merely longer: 5, 9, the fit half of 3, the cue of 10.

## What holds
- The patch applies to 3240bc18 without offset; the postimages equal the delivered files.
- All 41 internal links and 7 anchors are valid, as the author claims. The author checked the three new anchors, marked the four old ones NOT RUN, and records no control that fails; my checker found a planted broken link and a planted broken anchor.
- 28 starts and 56 runs for `b3`, 47 and 94 for the baseline, 191 and 25 locked inputs, the `--observer` rule, two separate budgets, and "abbreviated" outcomes: all true.
- The facts about the project, its author and the agents are untouched, in the author's patch and in mine.

## Patches
- **`take-these.patch`** applies to 3240bc18 (tested, all links valid). README.md grows by 196 words net; the evaluator guide loses 3.
- **`optional-after-linux-quickstart.patch`** applies after it. Use it only once `reference/ocaml/LINUX-QUICKSTART.md` (result 0345) is in the repository; until then its link is broken.

## Seen on the way (not in the patches)
- `playground/README.md:37` says "any OCaml", and `build_reference.py:5` "any ocamlopt". It fails with 4.14.1 (`List.find_index`) and 5.2.1 (`List.filter_mapi`). It needs 5.5 or later.
- `docs/about/WHERE-TO-PICK-UP.md:11` and `DESIGN-EXPLAINED.md:1298` say that porting the evaluator "has not been tried". It has.
- PROPOSED: the status table uses "edition 3" with no explanation or link. One sentence with a link to `compiler/m2/editions/E3/EDITION.md` would help.

## NOT RUN
The PowerShell commands and the Windows build; the two external links; a walk by a real newcomer; the playground on systems other than Linux.
