# The second reading

SOURCE: read by me line by line, unless marked. My sentences on the statements were pushed first: [01-statements.md](01-statements.md).

| Lines | Verdict | What I changed |
|---|---|---|
| 12, `Poly/Proved.lean`, 269 lines | right. The definition of irreducible is the usual one. The sum in a product runs over j ≤ i, so the subtraction i − j never stops at 0. `denominator` clears fractions by one factor for each side; the constants d, e are positive where they are cancelled | nothing |
| 12 in `Audit.lean` | right, with one gap: that a list may begin with a number other than 0 (`consP`) was said nowhere, though f(x + 1) is made with it. Only the statement on right certificates uses it | one sign in one example |
| 14, `Table/General.lean`, `Copy.lean`, end of `Typed.lean` | right. In `prices` p is the price of the arguments, and the 2 in 2 + 6d has the call in it; the page says so | nothing |
| 14 in `Audit.lean` | right; every word goes down to numbers or to `../E3` | order only |
| Cost limit, `Cost/Answer.lean` | right. `enough` speaks of every input that the edition lets in, and says which answer comes | nothing |
| Cost limit, the page | all 14 lines of the table and the example agree with the formula, computed again | "60 lines without a proof" was wrong: the file has 191, with 8 small theorems |
| Page for users, `prepare.py`, `check_page.py`, `MISTAKES.md` | right; the check passes on the joined folder | nothing |
| Pages of both folders | main claims right; ten small slips, found by a fresh reader (a subagent) and checked by me | all ten |

**The slips that said something false:** that two positions have two ways is proved (it's the other way round: two ways have two positions); that a rejected certificate of 13 ends in `truth.0(⟨⟩)` (it may be `option.0(⟨⟩)`, `refusesTwice`).

**Two planted faults were counted for the wrong reason.** Their titles say "all proofs mended", so the audit should catch them. In fact the build had stopped before the audit: a warning in the one on 12, unmended proofs in the one on the cost formula. Both are mended now, and the audit does catch them. The check now fails for such a fault if Lean doesn't build it.
