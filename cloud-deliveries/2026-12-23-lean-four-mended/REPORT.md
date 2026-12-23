# Edition 4 in Lean: first reader of MEND.patch

Written 2026-12-23T23:46:19Z, after everything else here was pushed. Against 4f07c55f64c65d85cfdf6802b48e21183f93eb77.

| | Verdict |
|---|---|
| **MEND.patch** (`0d77a5b9…`) | **PASS WITH NITS** |
| **PLACE.patch** (`f35a2c18…`) | **PASS WITH NITS** as a text |
| **Both, on today's commit** | **not alone: two checks fail**, since edition 3 has grown. With my small fit all pass |
| **May reference/lean/E4 go in?** | **Yes, with [patch/E4.patch](patch/E4.patch)**: PLACE, MEND and the fit in one |

## Still open

1. **A reader for the fit.** It is mine and nobody else has read it: [patch/fit.patch](patch/fit.patch), 91 lines, 66 of them generated. It is part of E4.patch.
2. **Run it on Windows once.** The function that cuts the paths is right on Windows paths, and Lean's own source shows that such paths come. The build there is NOT RUN.
3. **[patch/nits.patch](patch/nits.patch)**, on top of E4.patch if you like: mine and unread too. Best taken: without it check 7 misses two theorems.
4. **Owner:** Q1 to Q3, the sharper range, the short division. None of them has to come before the install. What each costs here: [5-CHOICES.md](5-CHOICES.md).

## What was found

- **Main has moved under the review.** 4f07c55 gave edition 3 three files with a lemma for loops, and a sixth program. The patches apply cleanly and the text builds, but the audit stops ("7 documents for 6 programs") and check 6 finds another digest ([logs/before-fit.txt](logs/before-fit.txt)). The old digest is right for the two commits before. **The fit:** E4 borrows the three files too, so that "each theorem of edition 3 holds here" stays true; the audit knows them; the digest, the list of statements (691) and one count in OPERATIONS.md are new.
- **From nothing, on the named commit:** all six checks of E4 and all four of E3 pass, E3 is unchanged byte for byte ([logs/final.txt](logs/final.txt)). The author's 34 faults, which no reader had run in full: all noticed, control passes.
- **MEND.patch** ([1-MEND.md](1-MEND.md)): each change repairs what it says and loses nothing that E4 uses. **One hole:** check 7 skips every theorem whose name begins with `eq_`, so two real ones. A weakened `eq_of_digits` passes every check.
- **The page** ([3-PAGE.md](3-PAGE.md)): 37,588 events beside a table that I took from the page, 0 differ. The Lean text says less in seven places, all of them outside what it claims. Nothing contradicts the page. The changed wording touches no theorem.
- **One comment is wrong:** for the other price of `and`, `or`, `xor`, more than "only this line" changes. Four quotations of the page have older words.
- **The sharper range is proved in Lean** ([sharper/Sharper.lean](sharper/Sharper.lean)): the constructions that occur are exactly those of SHARPER-S.md, its one exception included. [sharper/range.patch](sharper/range.patch) puts it into the text, if the owner says yes.
- **My ten faults** ([logs/faults.txt](logs/faults.txt)): **all noticed**, seven by the build alone, one by the audit and check 5, two by check 5 alone.

## For the installer

Apply `patch/E4.patch` to the commit above. It adds 65 files under reference/lean/E4 and changes none; their digests are in [patch/SHA256SUMS.txt](patch/SHA256SUMS.txt), the message in [patch/COMMIT.txt](patch/COMMIT.txt). With nits.patch six of the digests are others. `git apply` warns of one blank at a line's end; nits.patch takes it out. If main moves again in reference/lean/E3, check 6 will say so.

| File | SHA-256 |
|---|---|
| patch/E4.patch | `d9405d54cd0fa6fa1719bcfffe813be57aea89327fb4165cc91359fc5b2db2c2` |
| patch/nits.patch | `5010903fb88fe946d13f17950201c3d39d5a68bc4965fbd62d4f206313b1e169` |
| sharper/range.patch | `daa9798f83e286530b45d2a7773ec90937889584121c8a21823ca3c56930c2b7` |

E4.patch with nits.patch passes the same checks. E4.patch with range.patch builds; its audit is NOT RUN, and check 5 differs in three places until the stored answers are made anew. nits.patch and range.patch together: NOT RUN.

## NOT RUN

Windows and macOS; the reference evaluator (all comparisons are with stored answers); edition 3's own planted faults; the other answers to Q1, Q2 and the short division as finished texts; Q3 at all; `3-may.patch` and `all-yes.patch` of the page.

**How it ran.** Each Lean had one job and one processor, but I ran up to three separate copies side by side. No subagents. The page and the Lean text were on my screen together, so part 3 isn't blind.

Lessons: a review binds one commit, and a text that reads its neighbour breaks when the neighbour grows; so run the pinned checks on today's main before anything else.
New ideas: PROPOSED (1) a check that lists files and theorems of E3 with no counterpart in E4, so that growth is seen by name and not only by a digest (editions); (2) let a list that skips names show what it skipped (all pinned lists); (3) before E3's Lean text is touched again, run E4's checks 3 and 6 with the same patch (installer).
