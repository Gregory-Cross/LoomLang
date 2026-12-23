# Pull request 1: merge after small repairs

**For the owner.** PROPOSED: ask for repairs A1 to A7 in REPAIRS.md, then merge. Do not merge commit 701ca3dd as it is.

**The pull request has moved.** Its head is now 7f205d8c0d6defe52f3741a748cfaa2a7f1fce3e. That commit is not reviewed; this answer holds for 701ca3dd only.

- **Safe to take in.** I read every line. No network, no storage, no code made from text, no hidden characters. Names holding markup or script stayed plain text.
- **The evaluator is right.** 7,297 runs agree with our reference in outcome, prices and every step, on both profiles. No difference was left.
- **Why not as it is.** The texts say that `a3b-pair` cannot be compared. Since commit 9485e68 it can, and it agrees. The page also has a few faults: a new document can open at an old step, refused text can come back changed and run, and a special character can make 1234 read 4321.
- **Cost of the repairs:** small. I tried them in a copy; the new texts, right-to-left letters and a limit on size are untried.

**Yours to decide**
1. Do you want a second evaluator in the repository? Each change of the rules or prices must then be made there too, or the page must say which commit it follows.
2. `README.md` 7 and `docs/about/HOW-IT-WAS-BUILT.md` 3 say that one person directs the work and that no human wrote the code. After the merge add that `playground/` is an outside contribution.
3. LICENSE (MIT) is no obstacle that I can see. The contributor keeps the copyright; a line "and contributors" would be fair but is not needed for the merge. I am not a lawyer.

Value names (value k): the page shows none, so nothing has to change.

## Text for the contributor

Thank you for this. We read all of it and ran it next to our reference evaluator on about 3,600 start documents, most of them our own. It gave the same outcome, the same prices and the same steps every time, on both profiles. Your notes on the rules are just as useful: several point at real gaps in our pages, and we could confirm all twelve faults you say our files do not notice.

While you were writing, `main` learned to run `a3b-pair`. So the good news is that your code can now be compared there too, and it agrees. Before we merge, please:

1. Rebase on `main`, compare `a3b-pair` with the reference in `compare.mjs`, make both result files again, and change the places in the README, the notes and examples 15 to 17 that say this cannot be done.
2. Start a newly loaded document at its beginning (`at = 0` in `load()`).
3. Do not put a file that is not valid UTF-8 back into the text box with replacement characters, and refuse a lone surrogate instead of replacing it.
4. Write out invisible and direction characters in names. With U+202E in a choice name, 1234 reads 4321.
5. Let "To the end" pause after about two seconds as well, and go to the real end when the run is already complete.
6. Leave the arrow keys alone while the example list has the focus.
7. Say in the README that the edition's pages and the reference decide if the page ever differs.

The exact lines, and some smaller ideas that can wait, are in `REPAIRS.md`. Thank you again, this is careful work.
