# The whole list, checked independently

**GO, with named changes,** for commit `e2562bc2b876da2b99ac0c9ecbe8cf859327e243` of `claude/cloud-2026-12-24-whole-list` on main `245002522a91d8e6eb3c36109ffcab9914420c83`. The author's branch still stood there at 2026-12-25T03:48:48Z.
This is the check, not the trial: **the trial on a Windows PC is still to come**, and the owner's yes hangs on both.

| Tree | |
|---|---|
| the series alone | `a78c457cf4316515b7cdf09acb4f91c97a7aaa7e` |
| all nine yes | `427fef256d97f7ba16ae2801b0e7965c94212d67` |
| all nine yes, with patches 33 to 40 of this folder | `919304a504a167a2909d2df6d7c440420944429a` |

**The changes**

1. **Patch 33**: the second patch of the judge. The list leaves it out and doesn't say so; as delivered it no longer applied, so I fitted it. The first patch alone lets no falsehood through that I know of, but a PC without `elan` could judge with another Lean unseen.
2. **Patches 34 to 38**: the outside reader's five faults. None was wholly cured.
3. **[INSTALL-PC.md](INSTALL-PC.md) in place of the list's page**: its short way needs 8 to 12 GB, and the way back had no commands.
4. Advised: **39**, six sentences where deliveries met, one of them claiming a proof that edition 4 doesn't have; **40**, two kept tests.

| Task | Verdict |
|---|---|
| 1 | [What can go wrong](01-BEFORE.md), pushed before the folder was opened |
| 2 | Goes in; trees as in LIST.md. **No frozen byte changed**: 41 comparisons, 0 differ |
| 3 | [Every step arrives whole](02-STEPS.md). One thing was left out unsaid: the judge's second patch |
| 4 | [The judge](03-JUDGE.md): no way to a false theorem found, with both patches. The carried theorems aren't read by it |
| 5 | [The words](05-WORDS.md): (a), (c), (d) stand, (b) half, (e) not on the page. Five patches |
| 6 | [The tests](04-TESTS.md): all that run on Linux pass. **Five of my ten faults were noticed.** Patch 40 notices four more |
| 7 | [INSTALL.md](06-INSTALL-READ.md): eight faults for this PC |

## Still open

1. **Windows, all of it: NOT RUN**, also PowerShell 5.1, the pinned compiler, `check_pins.py` and the receipts for step 29. That is the largest risk: every image of editions 3 and 4 gets new bytes.
2. **For the owner:** may patches 33 to 40 go in with the list? My lean: yes. They change no program, price, theorem or decided line. And DESIGN.md §14.1 still says "Nothing is proved in Loom": [words to replace it](05-WORDS.md#for-the-owner-designmd-141).
3. Patches 33 to 40 were read by nobody but me; 33 is the reviewed patch with two lists fitted.
4. A theorem taken off the lists is missed by no check. Whoever reviews reads removed lines of `fingerprints.txt`.
5. IDEAS.md and DESIGN-EXPLAINED.md cite DESIGN.md by line numbers that no longer hold. So on main already.

## What the verdict doesn't vouch for

- Anything on Windows or macOS, and compiled programs beyond the starts that were compared.
- That each statement says what its page means. I read only the allowances of 09 and 13 and the answers of 12 against their pages, not all 537 statements of the lists. For the proofs I trust Lean's kernel; no second one was asked.
- Another choice of answers than all nine or none; a later state of the author's branch; a later main.
- The steps between, beyond the quick checks. At 6 to 17 one of these says no.
- The author's 288 planted faults, of which I repeated three.
- The judgement of a person. I and my two subagents are language models; I checked what I took from them.

Lessons: a program can be proved and the way to it can still be wrong: one word changed in `run.py` made a right program say `shown` to a false claim, and no test saw it; so plant faults in what stands before and behind the proved part (04-TESTS.md, 6 to 8)
New ideas: PROPOSED (1) let an audit say how many main theorems it had last time, so that a lost one shows (reference/lean) · (2) every page that prints a proved formula is compared with the statement by a script, as run_test.py does for 09 and 13 (pages) · (3) an install page has blocks marked for a rehearsal and a script that runs just these against a copy (install pages) · (4) a list names what it knows of and leaves out, taken by script from the branches of the day (lists) · (5) a kept test of the longest record for the least work, since big.py writes 128 MB for 132 work (evaluator, memory limit of edition 5)
