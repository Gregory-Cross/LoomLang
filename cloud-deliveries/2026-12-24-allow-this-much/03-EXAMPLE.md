# The worked example (C, 0625), read

Read by me and, without my opinion, by one fresh reader who saw only the page and the diary. SOURCE for what stands there, the rest is judgement.

**Is it honest?** Yes, mostly. It claims no new mathematics, says that a cut is no answer, that a no speaks only of this pair, and what wasn't run. The proofs are real: built here, three axioms, three planted changes noticed. Weak places: under *The actual proof* stand two anecdotes and no proof; *Here is all the computation* is followed by the remark that this isn't what was checked; the diary promises the failed proof logs and has one line for each.

**Does it teach?** Little. Both readers could retell the question and the mathematics, and neither could repeat the work from the page: no program, no command, no price list, no line of Lean. `simp_all`, `omega`, "schedule, paired grant and actual logical run" are not explained. The best sentence is the last: checking a witness, proving what the program answers, and proving its price are three things. The diary is a log for the team (hashes, R0, R1, slots).

**Is it too long?** Too short where it should show, too long where it tells what was rejected. `docs/start/PROVE.md` (with way A in) already leads from a program to a theorem and a price, with commands that are checked. [Check a solution of your own](https://github.com/Gregory-Cross/LoomLang/blob/claude/cloud-2026-12-24-after-the-freeze/cloud-deliveries/2026-12-24-after-the-freeze/owner/d-your-own-solution.patch) is about a certificate.

**The question.** Yes: n = 2k + 1 is (k + 1)² − k², n = 4k is (k + 1)² − (k − 1)², and a square leaves 0 or 1 when divided by 4. One line of algebra settles it for every n, and gives the pair too. So nobody needs the program. And the theorem on the program says only what can be read off it: it compares a² with n + b², and says yes if they are equal. **The example shows the craft, but not what a program is good for.** Another question does that better.

**Better: the greatest common divisor.** See [sketch/PAGE.md](sketch/PAGE.md). It is as short: three equations. But the yes says something that the program never looks at, namely that *no* number divides both and is larger. The sketch is a program that runs, and a proof that Lean accepts, not a finished page. The fresh reader proposed the same question unasked.

**The three patches of C.** 01 calls edition 4 "proposed", which our pages no longer do, and speaks of the resolved list of bindings on a page for beginners: no. 02 says that the build refuses a folder inside the clone; the tool says it itself (`build directory must be outside clone`), and the page's command is right: not needed. 03 is a lemma of 15 lines that nothing uses: no.
