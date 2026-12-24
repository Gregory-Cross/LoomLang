# Reading of the joining (deliv2)

**Verdict: GO with mends.** Nothing of either side was lost. One fault must be mended first (H1); it came in with letter b of last-reader2, not with the joining.

## Verdict per file

| File | Verdict |
|---|---|
| series/17 | GO with mends M1, M2, M3 (all in reference/lean/E4/THEOREMS.md) |
| series/18 | GO |
| owner/i-2 | GO with mend L1 (the sentence is second-lines', not the joining's) |
| owner/n-1 to n-6, n-8, o | GO; the same bytes as in second-lines |
| owner/n-7, n-7.without-g | GO; the same added and removed lines as in second-lines, only the context differs |
| owner/m | GO; the same added and removed lines as l-repeat-42-points |
| owner/k-1 | GO; lacks only the three shelf files, which kl-2 to kl-4 take over |
| owner/l-1 | GO; the same, and one number changed on purpose. The new number is right |
| kl-2, kl-3, kl-4 (12 patches) | GO |
| series/01-16, owner a-j | the same bytes as in last-reader2. b: **NO until H1 is mended** |
| apply.py | GO; L2 and L3 are small |
| plan.json | GO |

## Findings

**H1 (high). With b and without h the shelf's own run breaks off.** SOURCE. `python3 examples/run.py all` ends with exit code 2 after 40 lines: `Nothing compared: grant exceeds shelf limit`. The page promises 48, 50 or 52 lines, each with MATCH. The cause: `examples/18-sorting-network/wires-5.json` grants W = 100000000, and `run.py` takes at most 10_000_000 unless h is in. `run.py 18-sorting-network` and `run.py all --prepare` stop there too, and so does the command for `wires-12.json` on the page of 18. This holds for every choice with b and without h. Seen on the trees of b, bkl; bhlm is right (50 MATCH, exit 0).
Mend, tried in my scratch on the tree of b: 48 MATCH, exit 0, and the wires-12 command works.
- old, in wires-5.json and wires-12.json: W `100000000`; new: `10000000`. The runs pay 25275 and 4766301, so the price and the pages stay as they are.
- then the digest of wires-5.json in 18's answers.json, that of answers.json in catalogue.json, and CAT_SHA in run.py. So b, the three kl-2 patches and all marks with b in plan.json have to be made anew.
- The other way: let b need h. That takes a choice from the owner.

**M1 (middle).** SOURCE. reference/lean/E4/THEOREMS.md, the line above item 41, is stale since items 46 and 47 came in.
- old: `Five programs are written for edition 4 alone:`
- new: `Seven programs are written for edition 4 alone:`

**M2 (middle).** SOURCE. Item 46, second point: the "exactly if" leaves out that the rows are a graph, and that each point has one colour (`Right` in Shelf4/Colours/Meaning.lean has both). Item 45 says how rows are read, not that they are a graph. Read literally, an input with a row that joins i to j but not j to i would have to get 1; it gets another number.
- old: `It is 1 exactly if the input has this form, its colours are right and below k, and its points are k points of the graph, in rising order, of which each two are joined`
- new: `It is 1 exactly if the input has this form, the rows are a graph on the points 0 to n − 1, there is one colour below k for each point and joined points have different ones, and the last list names k points of the graph, in rising order, of which each two are joined`

**M3 (middle to low).** SOURCE. Item 47 doesn't say that a *not* names its one line twice (`legal` in Shelf4/Circuits/Columns.lean: op = 3 → a = b). An input with a *not* on two different lines looks like "such a question" here, and gets `truth.0(⟨⟩)`.
- old: `A gate reads lines before its own;`
- new: `A gate is ⟨kind, a, b⟩ with kind 0 to 3 in this order; it reads the lines a and b, both before its own, and for a *not* a = b;`

**L1 (low).** SOURCE. docs/start/PROVED.md in i-2, unchanged from second-lines 10: "for them it is proved what a yes tells you" is too much for program 11, where only something about the lists is proved (E3-shelf/README.md: "11, less than its page claims").
- old: `for them it is proved what a yes tells you: [what is proved]`
- new: `for all of them but one, 11, it is proved what a yes tells you: [what is proved]`

**L2 (low).** SOURCE. apply.py says "All in" if plan.json has lost its last series row (I dropped 18-enters): nothing compares the plan with the files of the folder. The same is true of last-reader2. Mend: stop if the patches in series/ and owner/ aren't the rows of the plan, or give the digest of plan.json in INSTALL.md.

**L3 (low).** SOURCE. `--until 0` ends in a Python error (`max()` of nothing). `--until 5` would end with "All in", though it is a part (INFERENCE, from the code). New text: `The patches up to 5 are in`.

**L4 (low).** SOURCE. A stop sends the reader to INSTALL.md, 'A difference'. deliv2 has no INSTALL.md yet; the final delivery needs one with that heading, and its table should say 48, 50 or 52 MATCH (30 without b).

**L5 (note).** SOURCE. kl-2, kl-3 and kl-4 give up to three commits with the same first line.

**L6 (note).** SOURCE. Without a, README.md says "**edition 3**, the newest set of rules" beside pages of edition 4. That is known to last-reader2 ("a should go in whenever b goes in"). k and l make it a little more visible.

## The questions

1. *Lost or false in some choice.* Compared by added and removed lines, file by file. The fault counts add up: 67 + 8 + 1 = 76, and 6 + 2 = 8. check.py itself holds 85 with the shelf's programs (76 + 8 + the honest file) and 77 without. The sentence in item 39 says what `enters_on4` states. n without b, n without g, k without l, l without k, without c, m without n, i without a, j without b, o: no false sentence from the joining. h absent: only H1. For page 22 I ran the program with W and C at 10000000: 12 lines pay 1100834, as the page says; 13 lines give an answer (2318286 work, 544884 construction); 14 stop at the 4300 digits. With W = 1000000000 and no h, run.py refuses: the change was needed.
2. *Counts.* From the answers.json files: 30 without b; with b 48, with one of k and l 50, with both 52. In 48 choices with b (c, k, l, a+n, d+h, f) the number of programs, the lines, "15 to 20/21/22/20 and 22" and the programs linked were compared with the folders: 0 wrong. With c the page gives no count.
3. *Links.* 20 choices, among them none, b+k, b+l, a+n, a+b+l+n, b+c+l, b+h+l+m, a+n+o, i, j, all but k and l, all: 247 to 486 relative links and anchors each, none broken. The checker's digests of the pages agree with plan.json in all 20.
4. *apply.py.* 15 choices built with it end in "All in"; `all` and `none` give the trees of $S/all and $S/none.

| Planted | Outcome |
|---|---|
| a series patch changed; a message changed; an owner patch turned to CR LF | stopped, digest |
| a series patch changed and its digest in plan.json too | stopped, file differs |
| an owner patch changed and its digest too | stopped, pages differ |
| k without b; n without a; o without n; unknown z; "ab" | stopped |
| the row kl-4 taken out of the plan; the need of k taken out | stopped |
| README.md changed before; a new file in examples; THEOREMS.md changed before | stopped |
| a file `Docs` beside `docs` | stopped |
| series 10 taken out of the plan | stopped at 16 |
| **series 18 taken out of the plan** | **All in** (L2) |
| `--until 17` with letters | stopped |
| honest, with autocrlf=true, eol=crlf, safecrlf=true, or global attributes eol=crlf | All in, right |
| an unrelated file changed before (AGENTS.md) | All in, as meant |

SOURCE is refused if it already stands on a branch after-the-freeze, as a clone of $S/none does. The message is clear.

## NOT RUN

Lean builds and the planted faults of E4-shelf; docs/start/check_pages.py; the playground's tests; Windows; `--rehearse`; the 42-point run; the other 8000 and more choices (INFERENCE: right, because each file depends on few letters and plan2.py applied them all). I read the statements in Lean, not the proofs.

Scripts: quick.py (links, counts), grid.py, faults.py with faults1.txt and faults2.txt, pd.py, fc.py, all in this folder.
