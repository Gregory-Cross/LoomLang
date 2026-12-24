# last-reader2: an independent reading of what is new since after-the-freeze

All findings SOURCE (run here, Linux, Lean of $S/lean) unless marked INFERENCE. S = the scratchpad folder. Lines are those of $S/base2.

## Verdicts

| Patch | Verdict |
|---|---|
| series/13 axioms from outside | **GO with mends**: M1 (it stops what 01-GAP.md lists, but a close neighbour still passes 1 = 2 in both editions), text M1b |
| series/14 program 20 | **GO**. The statements say what the pages say |
| series/15 lists of theorems | **GO** |
| series/16 four checks | **GO**; M4 optional |
| owner a to i (changed sentences) | **GO** for the changed sentences; the older text of a to i was not read again |
| owner/j | **GO with one mend**, M2 (09) |
| 18, networks for 5 and 12 wires | **GO** |
| apply.py | **GO with a mend**, M3 (the printed address can be the wrong one) |

No published theorem is in doubt: the mended search passes E3, E4-shelf and E3-shelf, and in E4 its first complaint was my plant.

## Findings

**F1, HIGH. 1 = 2 still passes check 3 of E3 and of E4** (E3/checks/Fingerprint.lean:113-117 and 121-133; reached from E3/checks/build.py `beside`, E4/checks/build.py).
Four files. W has the theorem `Elsewhere.a : False` on `sorryAx`. T has `Elsewhere.b : False` on `sorryAx` and `a := b`. U imports W and has `b := a`. V imports all three and proves `Elsewhere.wrong : 1 = 2`.
Lean accepts two theorems with one name and statement in two files and keeps the later one (Lean/Environment.lean:2268-2342). So in the joined environment a rests on b, b on a, and the hole shows nowhere. The file-by-file look asks only whether a file HAS an axiom, not whether a proof USES one.
Result with the delivered scripts: E3 `axioms, read from outside: 2829 theorems, passed`, `kernel again: 39 files passed`, exit 0. E4 `4712 theorems, passed`, `52 files passed`, exit 0. No warning in the build. `#print axioms` in the same setting says `[sorryAx]`.
E3's check 5 (fingerprints.py) passes the attacked folder too ("none of the 2829 theorems here rests on more than Lean's three axioms"). So the sentence in 01-GAP.md that the search refuses "any theorem or definition, whatever its name, that rests on more than Lean's three axioms" is false today. The shelves use the same file (INFERENCE that they pass it as well).
The hole is older than series 13; series 13 makes this file the guard of E3 and E4. Mend M1.

**F2, MEDIUM. owner/j on page 09 says too much** (examples/09-shortest-walk/README.md, the new line). "proved for every input" is false: `shelfShortestRun`, `shelfNoPathRun`, `shelfNegativeRun` assume an input of the encoded form, and E3-shelf/README.md:115 itself lists "What program 09 does on inputs of another shape" as NOT proved. The other ten lines agree with their theorems. Mend M2.

**F3, MEDIUM. apply.py can name the wrong address** (apply.py, "The commits carry, and a push makes public"). It prints user.name and user.email. Git takes GIT_AUTHOR_EMAIL, GIT_COMMITTER_EMAIL, author.email and committer.email first. Tried: printed `T shown@public`, the commits carried author `private@example`. INSTALL.md tells the owner to rely on this very line before a public push. Mend M3.

**F4, LOW. Main.lean (E3) is looked at by nobody.** A hidden hole and 1 = 2 in E3/Main.lean pass check 3 (exit 0): the audit, Fingerprint and leanchecker take LoomE3 only. For E4run.lean and Whole.lean the same (INFERENCE). They hold programs and no theorem that a page names, so I ask for words only: M1b.

**F5, LOW. check_pages.py:33 drops the part of a link after #.** owner/j consists of such links; I planted `#no-such-anchor` and it wasn't noticed. Every anchor on the changed pages is right today (255 links, 0 bad, my own script). A lost `wires-…` row isn't noticed either; only `input-…` rows are counted. Mend M4, optional.

**F6, LOW. Nothing compares `rows42` (FortyTwo.lean) with graph-42.start.json.** I did: the 42 rows, s = t = 5, and the program in the start are the same, and the rows are those of the page's recipe (43 points on a circle, 16 joins taken away). An own search finds no five joined and no five apart. PROPOSED for later: one comparison in checks/Audit.lean.

## Mends (exact text; M1, M2 and M4 together are $S/r5/mends.patch, tested on HEAD)

**M1**, reference/lean/E3/checks/Fingerprint.lean. Old:
~~~
        if i matches .axiomInfo _ then throw (IO.userError s!"the file {m} has the axiom {i.name}")
~~~
New: the same line, and behind it
~~~
        -- And what each file's own proof names: of two theorems of one name in two files `env` holds only one.
        for c in i.getUsedConstantsAsSet.toList do
          if env.find? c matches some (.axiomInfo _) && ![``propext, ``Classical.choice, ``Quot.sound].contains c then
            throw (IO.userError s!"the file {m}: {i.name} rests on the axiom {c}")
~~~
With it both attacked folders are stopped ("the file LoomE3.W: Elsewhere.a rests on the axiom sorryAx"; the same for E4), and honest folders pass: E3 2826, Shelf4 3433, Shelf 3326 theorems. The patch also adds the fault to each_other.py (`one_name`) and to both faults.py ("a missing proof hides behind a second theorem of its name", noticed in both) and rewrites the three lines of E4/checks/edition3.txt (by `edition3.py --write`).
Best as a new series/17 (or inside 13): it touches none of the visitors' pages, so the marks in plan.json stay. INSTALL.md must then say 17 patches.

**M1b**, E3/README.md, "Why check 3 looks for axioms twice". Old: `It reads the finished files as data and runs nothing of them.` New: `It reads the finished files as data and runs nothing of them. Nobody looks at Main.lean in this way: it has the program e3run and no theorem.` (E3/README.md is pinned in E4/checks/edition3.txt: write that anew. In 01-GAP.md add the way of F1. NOT in mends.patch.)

**M2**, examples/09-shortest-walk/README.md (owner/j). Old: `That each of the three yeses is right is proved for every input, by the` New: `That each of the three yeses is right is proved for every graph and every certificate of its form, by the`. The marks with j in plan.json and owner/SHA256SUMS must be made anew.

**M3**, apply.py. Old:
~~~
    print("The commits carry, and a push makes public: " + " ".join(x.decode("utf-8", "replace").strip() for x in who))
~~~
New:
~~~
    who = {clone.git("var", x).decode("utf-8", "replace").rsplit(" ", 2)[0] for x in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT")}    # author.email and GIT_AUTHOR_EMAIL go before user.email
    print("The commits carry, and a push makes public: " + " and ".join(sorted(who)))
~~~
Tried: it prints both identities, and they are those of the commits.

**M4**, optional, docs/start/check_pages.py: looks up the heading behind #; text in mends.patch. Full run with it: 497 as printed, 0 not; a wrong anchor is noticed. It changes a marked page, so all marks would have to be made anew: it can wait.

## What I looked at, by patch

**13.** quiet_audit and elsewhere are stopped by the new line, and by it alone. Emptily? No: 0 theorems, words around the number, a non-zero exit or a missing module all refuse (`[1-9]\d*` fullmatch and exit code, read). A file that LoomE3.lean doesn't import: refused by leanchecker (tried). An axiom in a file of a foreign root: refused by name (read, not tried).

**14.** Built Shelf4/Graph (14 files, 43 s, no warning), then E4-shelf/checks/check.py whole: 81 theorems, 0 moved; data/20 is the program of the theorems; audit passed; 120 files again by the kernel. data/20-ramsey-graph.json and examples/20/program.json are the same bytes. Unfolded:
- `graphRun`: any schedule, allowance and value; IsAnswer is exactly ramsey.0(<>), ramsey.1(w), ramsey.2(w). The conclusion gives the form of the input, s, t > 0, Graph, and the three meanings. As the pages say.
- `graphReturns`: needs Graph and s, t > 0; no schedule; the yes exactly if neither exists. As the pages say.
- `Textbook.Holds`: any symmetric J on Fin n, injective choice of points, the diagonal never read. That is the usual property. `graph42 : Holds 5 5 n -> 43 <= n`; `ramsey55` follows for the least such n. Existence is not claimed, and the pages say so.
- Threshold: from a graph on n points with neither, every order r with the property has n < r, by cutting down to the first r points. Right.
- The audit writes these out with Graph, adj and maskOf unfolded.

**15.** Each name in both tables exists in the file that its row names; each name in items 39 to 45 exists and is in the audit. I read each statement against its item; right, also the allowance in 42 (= `grant`).

**16.** Planted and noticed: a dead link, a price without its first digit (table and block), a lost input row, a block that nobody compares, words on standard error counted as SAME (test fails when I take the change out), a writer that is wrong anyway under --faults. --seconds nan, 0, -1 and inf are refused. Refuses something right? Not found: check_pages 455 as printed, 0 not; layout_writer_test 0 wrong on series alone (25 texts) and on all (35), 20 of 20 slips; linux_compile_test all passed on both. A future page with a block marked other than text or json is refused on purpose.

**Pages, 18.** run.py 18: 4 MATCH. All eight pairs of numbers in the table agree, wires-12 included (4766301; 30963; 5.6 s on a busy machine). network.py gives wires-5 and wires-12 byte for byte, and the comparators of wires-8 and of input-1.
**20.** The new command: SAME, 6460543317 bytes, evaluator 146 s, compiled 38 s. It reports room for 741 open calls, inside "between 64 and some thousands".

**apply.py.** The first twelve patches are the same bytes, SHA256SUMS agree. On a clone at the stand-in commit `--owner all` ends in tree 97fc6860..., that of base2. `--until 14 --owner a`, `--owner f` without b, and a changed examples/README.md stop with the right words. `others` names page and patches rightly.

E4-shelf fault counts: the list has 68 entries without b and 74 with it, the honest file included, as README and INSTALL say (67, and six more).

## NOT RUN

Windows; --rehearse (needs the network); --fresh of any folder; faults.py whole in E3/E4 and check.py --faults of the shelves; E3-shelf/checks/check.py (only its build and the mended search); compare.py; a4_real.py; docs/start/prove/check_page.py; the attack F1 on the shelves' check.py. Inner proofs of 14 were not read. NOT checked: 4428 rules and the 69428 work in EDITION-4.md (their files aren't here), the trial of 60 starts, Batcher's and Exoo's papers.
