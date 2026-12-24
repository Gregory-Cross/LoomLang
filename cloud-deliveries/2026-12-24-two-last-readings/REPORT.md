# Two last readings: the prime proof and the run sheet

| Package | Verdict | What to install |
|---|---|---|
| A. Prime proof (aea07d35) | **PASS WITH NITS** | [a/package](a/package/INSTALL.md): nits mended, and program 10 with the short proof in place of the 981 KB |
| B. Run sheet (72cd4fc1) | **PASS WITH NITS** for tool, tests and page. **Its `WINDOWS.md` can't be used as printed** | [b/patches](b/patches) with [b/WINDOWS.md](b/WINDOWS.md) |

**Still open**

1. **Owner:** five sentences on pages, a patch each (`a/package/15` to `19`; 19 is the front page, in two forms).
2. **My lines have had no independent reader:** [a/MY-LINES.diff](a/MY-LINES.diff) and [b/MY-LINES.diff](b/MY-LINES.diff). In A no theorem was added or weakened: the changes are pins, faults for the check, wording, and the earlier author's trial moved in. In B two lines of the tool are mine.
3. **Windows: NOT RUN**, for both. Wine crashed here at its start, so B's mended tests haven't been in Wine either.
4. **The credit isn't settled by a page that I opened.** The hosts are closed to this session. See A6.
5. Not looked at: the first reviewer's finding that edition 4's form `without-L` breaks the suite `b8`, and whether the run sheet's patches fit after edition 4.

Written 2026-12-24T08:23:50Z. Statements are SOURCE, run here on Linux, unless marked.

## A. The prime proof

**1. What a yes means: the same.** My statement was pushed first ([a/FROZEN.md](a/FROZEN.md)); [a/Statement.lean](a/Statement.lean) writes it out and derives it from the package. For every input, allowance and schedule: after `prime.0(⟨⟩)` the input was ⟨n, `claim.0(c)`⟩, n ≥ 2, and every divisor of n is 1 or n. Unfolded, it uses `Value`, `Program`, `Price` and `Run` of `../E3`, the program, and three small definitions, nothing else ([list](a/logs/statement.txt)).

`P.value` never occurs in that statement; it is only a tool of the proof. It is defined by a relation `Gives` that has one rule for each way in which `plan` goes on.

- Can it give a value where no run returns one? No, for the entry.
- Can it say nothing where a run returns? No. Both are in `value_iff_run`, and I proved the second half once more: it is `none` exactly if no run returns.
- It is `none` for a call without end and for a call that no rule fits (two small programs, checked by the kernel).

**2. `yes_iff_good`: right in both directions, but its condition was said too softly.** It says that *some* allowance and schedule give the yes. With too little allowance a right certificate gets none: for 7, one unit of work below 8626. The README said "exactly the right certificates get this answer". Mended there and beside the theorem. The sharp form also holds (`exact08`): for a right certificate there is one price, and exactly the allowances that cover it give the yes. `Good` is what I had frozen: I wrote my own form and proved the two equal.

**3. Program 06: right.** Yes exactly if the first two fields are naturals with n = 2q, no exactly if n ≠ 2q, none otherwise. Further fields are ignored, and the README says so.

**4. The programs are those of `program.json`.** My reader in Python and my printer in Lean give the same lines: 811 sites for program 08, 16 for 06 ([a/program](a/program)). Four planted changes were seen.

**5. Builds and faults.** As delivered, from nothing, one thread: passed; 1,099 theorems on Lean's three axioms; the kernel read 54 files again, and the 15 of `LoomE3` under them. The folder's faults: 17 of 17 noticed. Of [my eight](a/eight.py), **five were noticed by nobody** ([log](a/logs/eight.txt)):

| Weakened, and the check still passed |
|---|
| 06: the theorem speaks of the yes alone, so a no could be wrong |
| 06: the price holds only for an input without further fields |
| 08: `accepts` promises one lucky run in place of every allowance from a price on |
| 08: a "right certificate" is defined as one that the program accepts, so `yes_iff_good` says nothing |
| 08: `enters_good` holds only for certificates that are let in anyway |

Now `Audit.lean` pins the statements on all four programs, and what `Good` means. All five are noticed there. The final folder, again from nothing: passed, 965 theorems, 40 files; 21 of 21 of its own faults (run before the last change of two comments on the credit).

**6. The sentences of patches 05 to 10: all true, and the tone is right.** Each goes in singly after the list of theorems.

| Delivered | Final | |
|---|---|---|
| 05 | 14 | true. I added that a right certificate gets the yes, and from which allowances |
| 06, 07, 09, 10 | 15, 16, 18, 19 | true, words unchanged. 15 and 19 now hold what the three installs said about 09 and 10 too |
| 08, the credit | 17 | mended |

The credit "usually credited in this form to Lehmer" is more than can be shown. SOURCE, from search extracts only, since no page could be opened: Lehmer's paper (Bull. AMS 33, 1927, 327–340) says that Lucas gave a true converse first, in 1876, and that its own theorem goes from the divisors of N − 1 to the prime factors. MathWorld gives the recursion to Pratt. Kraitchik (1926) is named by some, and one survey gives this form to Lucas himself. The new sentence is true whoever was first: "The criterion goes back to É. Lucas; that the prime factors of n − 1 are enough is in D. H. Lehmer's paper of 1927. The tree of certificates is V. R. Pratt's (1975)." To settle it, open [Lehmer's paper](https://projecteuclid.org/euclid.bams/1183492108).

**7. Program 10: yes, replace it now.** What reaches main stays in the public history for good. The final package does it: 16 files with 981 KB go, two with 16 KB come, and the whole folder has 390 KB in place of 1,358 KB. Both final theorems are pinned word for word, also in the old form.

- **Lost:** the old proof also showed, inside, that a wrong certificate gets exactly `truth.0(⟨⟩)` at some price. The new one shows only that it doesn't get the yes. No page states the stronger form; one README sentence leaned towards it and is mended.
- **Not lost:** a formula for the price. The old one had none.

Two things to know: the patches take the place of commits 09 to 12 of the three installs, so **don't apply those**; and that page was written for an older main. All its patches apply on today's, one after another with these.

## B. The run sheet

**1. The nine lines are right and needed; of the twenty that went, two guards are gone, and the page covers both.**

- On Windows the folder used to appear whole or not at all. Now a failed save can leave a part of it. Without `run.json`, which is written last, the check says `No:` (seen on a full disk), and the page says so.
- The old code noticed when somebody exchanged the folder during the save. The page asks for a place where nobody else writes.
- Files now have the usual rights of the folder, not only the owner's. That is right for something to hand on.
- The ninth line, which had no reader: right. Real Go programs with a stack overflow, a deadlock and a map written twice at once are all `unfinished`.

**2. The whole tool, 116 lines: I trust it for what the page claims.** 1,305 start documents of the repository in turn with both observers: every byte and exit as through a plain pipe, no fault. A fresh reader made three sheets and judged five foreign ones rightly from the page alone, and found nothing untrue. It named five gaps. I mended them, a second fresh reader read the result and asked for one more change, which is in. Nobody has read that last sentence blind.

**3. My faults and mishaps**, answers pushed before the first run ([b/FROZEN.md](b/FROZEN.md)).

- **Faults: the delivered tests saw 3 of 10** ([list](b/results/faults-delivered.txt)). Not seen, among others: the observer `linked-exact` never used, a wrong fingerprint shown, `No:` with exit 0. The final tests see 10 of 10, and still the first reviewer's 28 of 28. 259 of 259 pass.
- **Mishaps: 9 of 10**, final 10 of 10. The miss: a Go program ended by SIGQUIT counted as `refused`. No. 1 didn't test what it should, since its stack was too small for Python to start. With 200 KB the run is right.

My two lines in the tool: a signal's words in Go count as a crash, and a missing folder above the new one is said before the run, not after it.

**4. `WINDOWS.md`: seven of its ten checks end in an error.** Its helper is called `R`, and in PowerShell `r` is another name of `Invoke-History`, which goes first. Seen in PowerShell 7.4.6; for 5.1 INFERENCE, the same name is built in there. With another name, checks 2 to 8 and 10 give what the page expects. Check 8 printed nothing when its output was sent on; now it prints `30 x exit 0`. Each check is needed. I added one, for the missing folder above. Check 1 should now say 243 (INFERENCE).

The pages' own check: 89 as printed, 0 not. The patches also fit after the three installs and package A.

## Who did what

Three subagents: two blind readers of the page, one search for the credit. All else, and every judgment, is mine.

Lessons: a check that pins one theorem leaves its neighbours free, and a definition can be emptied while each statement that names it stays word for word; and a page of commands must be typed once in the real shell, since a one-letter helper can already mean something there.
New ideas: (1) a script that lists every theorem named in a README and fails if `Audit.lean` doesn't pin it (reference/lean); (2) type each `powershell` block of an install page in PowerShell on Linux before delivery, as a standard step (tools); (3) program 09 on `P.value` next, the largest hand-made part that is left (reference/lean); (4) put `exact08` into the package as the main statement on right certificates (PROPOSED).
