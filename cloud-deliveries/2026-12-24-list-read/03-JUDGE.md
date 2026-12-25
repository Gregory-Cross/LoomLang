# The check of proofs, with both patches

I read `Judge.lean`, `judge.py`, `Export.lean`, `fingerprints.py`, the four `check.py`/`build.py` and `Carried.lean` whole, as they stand after step 32, and patch 22 on top.

**I found no way to a false theorem.** Why I think so (INFERENCE from the text): everything comes in through one place, `put`; each declaration is walked for axioms the moment it comes in, so by induction nothing that stands there rests on a fourth axiom; no name of Lean's library may be taken; the notes in the terms are made anew; a computation rule can't be sent. What the judge can't see is said on the page that patch 22 adds.

## The two patches on top of each other

- 21 is step 28, joined with the check of carried theorems. 22 isn't in the list. **33** is 22 with its lines where they belong now, and with `edition3.txt` written anew. Nothing else differs.
- With both: `texts.py` 90 of 90, `false.py` 29 of 29; the four folders pass (36, 65, 129 and 276 files), 0 fingerprints moved, 168 in `E4-shelf`.
- Is 22 needed for safety? No. Without it a wrong Lean on the path, a file left out of the text, and words printed beside a yes go unseen. On a PC without `elan` the first is a real case. So: put it in the same day.

## What the joining left open

**The carried theorems aren't read by the judge.** `E3-shelf/checks/Carried.lean` is outside the library, and `check.py` looks only whether Lean says anything. I put `axiom trust (p : Prop) : p` and a theorem on it into the file: "passed", exit 0. No page counts these theorems among the proved ones, so nothing false is published. Patch 40 lets the file look for axioms itself; tried with that axiom and with `native_decide`, both refused. It is a guard against mistakes, not against cheating.

**A theorem that is taken off the list is missed by nobody.** I took `Refute.refutationRun` out of the audit's names and out of the fingerprints: all passes; only the count is one less. INFERENCE: that can't be cured in the folder. Whoever reviews a change must read removed lines of `fingerprints.txt`, and INSTALL-PC.md names the counts.
