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

---

# Second round

# Second round: deliv5

**Verdict: GO with small mends.** My mends H1, M1 to M3 and L1 to L3 are in, right and complete. No proof, price or answer is touched by what I found. Two sentences of INSTALL.md must be mended, and one page needs a sentence more.

## Verdict per file

| File | Verdict |
|---|---|
| series/17 one name in two files | GO (read, not built) |
| series/18 links to headings | GO; N4 optional |
| series/19, 20 | GO; the new examples in Audit.lean were read, not compiled |
| owner/b | GO with N3 |
| i-2, j, k-1, m, n-9, nf, o, the three kl-2 | GO |
| l-1 | GO; N5 optional |
| apply.py, plan.json, LIST.md | GO |
| INSTALL.md | GO with N1, N2; the @…@ numbers are still to come |
| all other patches | the same bytes as in deliv2 |

## Findings

**N1 (middle).** SOURCE. INSTALL.md, step 1. The series has 20 patches now.
- old: `Without `--owner` it ends after 18.`
- new: `Without `--owner` it ends after 20.`

**N2 (low).** SOURCE. INSTALL.md, table "If the owner says no", row n. The letter o needs n, and the row doesn't say so.
- old: `the page goes on refusing edition 4, and says so`
- new: `o falls away. The page goes on refusing edition 4, and says so`

**N3 (middle).** SOURCE. Page of program 18, in b. network.py now writes W = 10000000. For 13 and 14 wires that isn't enough: I followed the page's own way with `network.py 13` and `14`, and both runs ended in `Stopped: work ran out`. Before the change W was 100000000. The page says that network.py writes the network for any number of wires, and "For more wires run.py only writes the start". Without h, run.py takes no larger W, so there 13 wires can't be run this way at all. The change itself is needed for 12 wires without h.
- old: `prints the last file. There are networks`
- new: `prints the last file. The allowance that it writes is enough up to 12 wires. There are networks`
This is true with h and without. It changes b, and so all marks with b.

**N4 (low, optional).** SOURCE. The rule in check_pages.py takes any number behind a heading that exists: a planted `RUN.md#1-run-it-7` passes. The other four planted links were noticed. No link of today is of this kind. The rule also sees only the pages in PAGES: PROVED.md, PROVE.md and CHECK-A-RECORD.md aren't among them. My own checker looked at them: no broken link.

**N5 (note).** SOURCE. Page 22: "two circuits of 15 gates each went through and two of 20 didn't" is told as a trial and stays true. It depends on the circuits: two others of 20 gates with 13 lines went through here, with a record of 58551699 bytes. If wanted, old: `two of 20 didn't`, new: `two of 20 didn't, though others of 20 may`.

**N6 (note).** SOURCE. a+f+n, which you asked for, isn't allowed: f needs b. apply.py stops with those words. I took a+b+f+n.

## The mends of the first round

- **H1.** b alone: 48 of 48 MATCH, exit 0. b+l: 50 of 50, exit 0. The wires-12 command works without h: 4766301 work, 30963 lines, as on the page. The chain wires-5, answers.json, catalogue.json, CAT_SHA is right.
- **M1 to M3.** The new sentences agree with `Right` (Meaning.lean) and `legal` (Columns.lean).
- **L2.** A row taken out of the plan (series 10, the last series patch, kl-4), and a patch too many in the folder: all stopped.
- **L3.** `--until 0` stops in words. `--until 5` ends with "In are the patches up to 05-proofs-18".

## The mends of the others

- **The guard in Fingerprint.lean.** It gathers every axiom but Lean's three from the data of all files, and then refuses each constant of our files whose type or proof names one. That is stronger than asking `env`, which holds only one of two things with the same name. In each file a false proof has to begin with an axiom somewhere, and that place is now looked at (INFERENCE). What rests on an axiom through Lean's own library is still caught by the older search below it. `Main.lean` has no theorem, as the README now says.
- **edition3.txt.** All 58 rows agree with length and digest of the files.
- **Page 09, 20, 21, 22; o; nf.** No false sentence found in an allowed choice. nf comes only with f and n, and n brings a. Its link has its heading.
- **stream-loop.py.** The script with m, taken from the full tree: 0, -5, ²5 and 1000000 as seconds give the usage text, and 60 runs.
- **The address in apply.py.** With another GIT_AUTHOR_EMAIL it names both identities, and they are those of the commit.
- **n-9.** edition4.mjs: all as worked out by hand. I moved each of the three limits by one in a copy of loom.js: `1 wrong` each time.

## What I ran

apply.py on b, b+l, a+b+f+n (All in) and 14 planted cases: 11 wrong ones stopped, and three right ones did as they should. 8 choices in an index: marks, counts, 247 to 488 links each, none broken. The new rule itself, taken from the file, on b (233 checks), b+l (242), a+b+f+n (265): none bad. Its names of headings agree with mine on every page of the full tree. SHA256SUMS of both folders. The trees of $S/all5 and $S/none5 are the last ones that LIST.md names (32d84f81…, 06e4e184…).

## NOT RUN

Every Lean build, so the new examples in Audit.lean, the planted fault `one_name`, the new fingerprint and the counts of files; check_pages.py as a whole; compare.mjs; the 42-point run; Windows; `--rehearse`.
