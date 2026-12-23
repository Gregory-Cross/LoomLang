# Review of 0336: right and wrong records for checkers

**Verdict: RETURN for the planned use, a test of an outsider's checker. The exact fault: a checker that knows almost nothing about Loom passes 884 of 884 (`lazy_checker.py`). The 884 labels themselves are all right. 0336-fixes.patch corrects this.**

## Is it right?

Yes, every label (SOURCE: EDITION.md with the decided rule for names; my runs):

- Blind sample: 60 records chosen by a rule fixed beforehand (20 right, 3 from each of the 12 wrong families, 4 unknown). I judged them with a small evaluator I wrote from the page. 20 right, 36 wrong, 4 not decidable: all 60 as labelled.
- All records against new55: the 386 right ones are equal byte for byte, the 480 wrong ones all differ, the 18 unknown ones carry a right record and an outside question.
- All 386 right ones against the Lean evaluator: prices, balances, names, sample and cause before entry agree, 0 differences. My own evaluator agrees on the 368 with a run.
- Each wrong record differs from its right one in just the one place its description names: 480 of 480. The rule named fits. The descriptions cite lines of the page that are one off; RULE-ANCHORS.md says so.
- All starts have K0 and H0. No id and no question occurs twice. The 18 unknown ones repeat the first 18 right records on purpose.

## Can we use it, and for what?

As a first check that a checker speaks the protocol and isn't broken: yes. As a test that a checker is good: no.

1. **A checker that knows almost nothing passes 884 of 884.** lazy_checker.py (about 30 lines) knows only that the entry costs 1, that the prefix counts up, and that some copies agree. It accepts a wrong price in any later line. Reason: the families debit, balance, price and visit change only line 1, the entry, in all 160 records. Order, missing and doubled always hit the first two priced lines. "Other" uses four foreign records, all with another start name in line 1. Cutoff is always the last LF.
2. **Kinds that are missing:** a wrong price, visit or balance after line 1; bindings and origins; activations; anything in the let, analysis and rule lines; the start context; fragments left out; order of the accesses; the linked sample; the same start under the other observer; reports before entry; old names or `interned`; spacing and key order; an axis that is wrong everywhere at once.
3. **checker.py** checks form, running balances, the price table, names, values, and the last line. In 5479 faults that I planted, it called 3039 right. It never looks at the size measured before payment, the number of an activation, the rule or branch chosen, the bindings, the order of accesses, the locus of a report, or whether a cut axis is the true one. A let line left out passes. Its text honestly says that it is not a full checker, but gives no numbers and names only part of this. If its own code fails, it says "wrong", so a fault in it can look like a find (196 of my faults were found only so; none of the 480).

## The runner

Nonzero exit in all these cases: empty list, list of 0 bytes, missing list, missing or empty records, either or both cut short, last record cut in the middle, double id in either file, one label changed, record altered, always right, always wrong, always unknown, checker missing, crash, hang, silence, verdict only as exit code, extra text, verdict with exit code 1, no LF, CR LF, too much output, three wrong answers.

Faults found:

- **Two labels exchanged pass unseen.** The runner tests only the counts of the labels. With a checker that gives the exchanged answers it ends with exit 0. (In the opposite case it blames the checker.)
- It stops unless CHECK_LOCK is set, a habit of our own machines.
- Java does not start under its fixed cap of 1 GiB. An outsider sees 884 incomplete answers.
- A checker that always hangs would take 59 minutes (INFERENCE: 884 times 4 s). There is no plain PASS or FAIL.
- There is no start page. REPLAY.md is written for our workshop.

## What must be corrected first

0336-fixes.patch, against the branch (PROPOSED; it applies with git apply and patch -p1):

- START-HERE.md: how to run, format, labels, the decided rule for names, limits.
- runner.py: knows each list by its SHA-256; lock optional; cap and time adjustable; stops after five requests without an answer; also ends what a checker leaves running; counts by kind; last line PASS or FAIL.
- more_wrong.py: makes 362 more wrong records of 32 kinds from the right ones, by rule, and puts in 76 right ones as controls. Against new55 the 362 all differ and the 76 are all equal. checker.py misses 166 of the 362; the lazy checker gets none of them.

The sealed OUTPUT_BINDINGS.json holds the digest of the old runner.py, so the patched folder needs a new delivery with new bindings. A second reader read the patch, applied it to a fresh copy and ran it: 362 of 362 wrong ones differ from new55 and 76 of 76 right ones are equal, the lazy checker gets 884 of 884 and then only the 76 right ones of the 438, and exchanged labels, a missing file and a silent checker each end in FAIL.

`lazy_checker.py` was written with knowledge of the 12 families. It shows what the set can't tell apart, not what a chance checker would do.

## What I ran

Original runner on 34 cases and patched runner on 35, the 35th being exchanged labels with a checker that agrees: it failed with exit 2 there, passed only the three honest checkers (plain, with notes on standard error, with a child left behind), and failed clearly in the rest. Then the START-HERE commands in a fresh copy: 884 of 884, then the expected FAIL with 272 of 438.

## NOT RUN

Windows; a real checker by an outsider; a checker that hangs on every request with the old runner; the author's own scripts apart from runner.py, checker.py and decode_archive.py. The members that only the reference source fixes (for example pending_construction) I checked only through new55, not from the page.
