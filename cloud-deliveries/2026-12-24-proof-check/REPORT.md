# Does the check of our proofs let a false theorem through?

**Today, with series/17: yes. With the patch here: I found no way, and one can say why. No published theorem is in doubt.**

| Question | Verdict |
|---|---|
| Does series/17 hold? | **No.** It closes its own case. But one more file in the real `E3`, and `LoomE3.wrong : 1 = 2` passes checks 3 and 5 whole: no axiom, no option, one file. Three more ways pass its two outside parts, and one the shelf's whole check ([02](02-TODAYS-CHECK.md)) |
| The new check: take it? | **Take it, after a reader** has gone through `Judge.lean`. It is one patch, the 21st of third-reader's series ([04](04-PATCH.md)). Take series/17 along; the patch replaces it |
| Is a published theorem in doubt? | **No.** Every proof in all four folders went through Lean's kernel again, from nothing, with what they use of Lean's library: 35, 63, 85 and 176 files. No old fingerprint moved |
| The statements | For `E4` nobody pinned the definitions under its 740 theorems. The patch pins them for the 120 that its pages and audit name ([06](06-WHAT-A-STATEMENT-MEANS.md)) |

## Still open

1. **For the owner: may the patch go in with the series?** My lean: yes, with it, since the series' own guard has the hole.
2. Nobody has read the last form of the patch but its author. A subagent attacked the judge with some 50 hostile texts and found no way; its three mends came after that and were read only by me.
3. **Windows is NOT RUN**, nor macOS.
4. The numbers on third-reader's INSTALL.md must change: `kernel again` now says 35, 63, 85 and 176 files.
5. That the program of a theorem is the one in the shelf's file is still compared beside the proof files' code. The fingerprint holds the program fast, but a person should make that comparison on a tree they trust.
6. For the owner, outside this repository: Lean's makers might like to know that `leanchecker --fresh` passes 1 = 2 through a false note in a term. Nothing was sent.
7. The new list for `E4` says "as today", not "right". Nobody has read those 120 statements for this task.

## What was wrong, in short

The old check asks two programs two questions about the same files. Each hole lay between the two. The new way is deeper: Lean notes in each term whether it
has open variables, its kernel believes the note, and a proof file can write a false one. So the idea in the task, everything through the kernel once more, is
right but not enough: **Lean's own replay from nothing passes that file too.** The terms have to be built anew.

## The new form

One program writes the compiled files out as plain text. It needs no trust. A second one, the judge, opens no compiled file but Lean's own, builds every
declaration anew from the text and gives it to the kernel, beginning with nothing. It looks for axioms and reads the statements **in the same environment that the kernel has just
made**. So what is proved, what is searched and what is compared are one object, and a lie in the text can only lead to a refusal or to a true theorem whose
fingerprint differs ([03](03-NEW-FORM.md), an argument, not a proof in Lean).

It rests on Lean's kernel, the downloaded Lean, a few hundred lines of ours, and the machine. And on a person's reading of the statements.

## What was run (SOURCE, Linux, Lean 4.34.0)

| | Result |
|---|---|
| all four folders from nothing, before and after | all pass; time about the same; memory 1.8 to 3.6 GB, before 2.5 to 3.9: 4 GB free are enough, one at a time |
| the kept tests, `false.py`: the cases that once passed, and new ones | 29 of 29, each for its own reason ([05](05-CASES.md)) |
| planted faults | `E3` 31 of 31, `E4` 43 of 43, `E3-shelf` 85 of 85, `E4-shelf` 77 of 77 |
| 1 = 2 in the real `E3`, and in `../E3` seen from the shelf | old check: passes; new: refused, both |

"From nothing" ran before the last small mends; after them every folder passed once more without `--fresh`. The rest that is NOT RUN stands at the end of [04](04-PATCH.md).

## What may be said in public of "proved"

> "Proved" means: Lean's kernel has checked, step by step from its basic rules and three usual axioms, that under the written rules of Loom, as we put them into Lean, this program does what the statement says, for every input that it speaks of.
> It doesn't say that a compiled program or your computer does the same; nor that the statement says what you would want, so read it, with the definitions under it.
> You still have to trust Lean's kernel and the Lean that you downloaded, a judge of a few hundred lines that hands it every proof anew, our writing of Loom's rules in Lean (compared with the pages and with many runs, not proved), and the machine that ran the check.

What had to hold, written before I opened the checks: [01](01-WHAT-MUST-HOLD.md). It foresaw paths, names and rings, but not the false note: it took "accepted by the kernel" for one thing, and it depends on who built the term.

All readers here are language models. **No person has read these lines.**

Lessons: when a guard keeps failing, look for the two programs that each see half, and let one object be proved, searched and compared; and "the same kernel once more" repeats the kernel's trust in its input, so make the input anew (E3/checks/Judge.lean)
New ideas: PROPOSED (1) publish the text that the judge reads beside each release, so that anybody can judge it without building our files (visitors) · (2) write that text in a form that a second, independently written kernel reads, so that Lean's own kernel is no longer the only one (trusted checker) · (3) let the judge write out each `program`, and compare it with `program.json` in Python, away from the proofs' code (shelves) · (4) the same pattern elsewhere: ask of each of our checkers whether it believes notes that its input brings along (compiler certificates)
