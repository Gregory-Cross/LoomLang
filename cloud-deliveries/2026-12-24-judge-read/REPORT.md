# May everything rest on this judge?

**Yes, with patch 22 on top.** I read every line of it, tried some 120 false or changed texts, and found no way to a false theorem, in its last form as it stood before me either. The patch mends three things that the judge *said* and didn't know. None let a falsehood through.
"Everything" has one limit: it holds against mistakes and against cheating inside the proof files, **not against a proof file that attacks the machine while it is built**.

| Question | Verdict |
|---|---|
| 1. What must a judge do? | [Written and pushed first](01-WHAT-IT-MUST-DO.md), 27 points |
| 2. The judge against it | [Every point holds](02-LINE-BY-LINE.md), but for the three below. It closes the hardest one, the constants that the kernel knows by name, better than I had: no name of Lean's library may come from the text |
| 3. The three late mends | Right, all three. The old hostile texts weren't kept, so I wrote [new ones that are](03-MENDS-AND-CASES.md) |
| 4. Fingerprints; list for `E4` | Two statements share one only if SHA-256 fails. [The list of 120 is complete](04-FINGERPRINTS.md) against the pages. One name was missing elsewhere, `proth` in `E4-shelf`; the patch adds it |
| 5. Ten statements | [All ten say what their page says](05-TEN-STATEMENTS.md), 08, 10 and 13 among them |
| 6. A second kernel | [A plan](06-SECOND-KERNEL.md): nanoda, written in Rust, reads nearly our text. From memory, not looked up |
| 7. From nothing; faults in the judge | All four folders pass, with 35, 63, 85 and 176 files. 41 faults planted in the judge: a kept test notices each |
| 8. One page | [What is checked, what is trusted](07-WHAT-IS-CHECKED.md), in the patch as `reference/lean/WHAT-IS-CHECKED.md` |

## Still open

1. **For the owner: may patches 21 and 22 go in together?** My lean: yes. 22 needs 21 and changes no theorem, proof or definition.
2. **Lean's kernel is still the only one.** The plan's first step is small and would tell most.
3. The attack during the build: judge on a second machine from the text alone. Said on the page, not built, NOT RUN.
4. Windows and macOS are NOT RUN.
5. No person has read the judge, nor the statements. I am a language model too.

## Findings

1. **A number is cut in silence.** Lean's kernel keeps only 32 binary digits of a sort's number of parameters: a text with 2^32 + 1 passes as 1. Harmless, since all then speaks of 1, the fingerprint too. The judge now compares. Lean's makers might like to know; nothing was sent.
2. **Nobody asked which Lean it is.** `lean-toolchain` was compared with a list, never with the program that runs. Without `elan` another version, with another kernel, would have judged unseen. Now it is compared. And what the judge prints beside a yes is no longer thrown away.
3. **"N files passed" was the text's own word.** A file asked for and left out of the text is now a refusal.
4. **The kept tests had gaps.** About 25 of my 41 faults in the judge would have passed `false.py` (INFERENCE from its cases). `texts.py`, 90 cases, closes that.
5. My own list was wrong in one point: I expected Lean to go on with a made-up note at variable number 2^20. It stops.

## The patch

[patch/22-judge-read.patch](patch/22-judge-read.patch), PROPOSED, nothing installed. On top of patch 21, `git apply --index`, then `git commit -F patch/22-judge-read.msg`. It touches `E3/checks/Judge.lean` (a few lines), `judge.py`, the new `texts.py`, `E3/README.md`, the list of `E4-shelf` (97 to 98) and the new page.
The owner's patches `a`, `b` and `i` still apply after it (`git apply --check`); `i-2` needs `i` first and wasn't tried on top of it.

## What was run (SOURCE; Linux, Lean 4.34.0; logs in `logs/`)

| | Patch 21 | with 22 |
|---|---|---|
| the four folders, built in a fresh clone | all pass | all pass; no fingerprint moved |
| `false.py` | as published, not run again | 29 of 29 |
| `texts.py` | the first 58 cases: 57 | 90 of 90 |
| planted faults, `E3`, `E4`, `E3-shelf`, `E4-shelf` | not run again | 31 of 31, 43 of 43, 85 of 85, 77 of 77 |

- "From nothing" means a clone without compiled files, not the option `--fresh`: that one is NOT RUN. `E4-shelf` ran so with 97 names, and once more, already built, with 98.
- For `E3` the faults of checks 3 and 5 were run, for `E4` those of check 3. The others don't touch the judge: NOT RUN.
- The first run on patch 21 failed at "a file changed while it was built": I had laid a file there myself. The check was right.
- The SHA-256 of the Lean download was taken (`5f14e0f3762058a529b1598f4355e6787c5f155be1bcce72ae288b9c35e3adb4`, the zip for Linux) and compared with nothing.

Lessons: plant faults in the judge, not only in what it judges; and when a planted fault is noticed, look at *why*: nine of mine were first noticed only by a compiler's warning, and three of my tests couldn't fail for the thing in their name (tools/mut.py)
New ideas: PROPOSED (1) publish the judge's text and its SHA-256 beside each release, so that a second machine or a second kernel can judge it (visitors, trusted checker) · (2) for every guard of ours, a kept list of faults in the guard itself, run when the guard changes (compiler certificates, page checks) · (3) every check says which program it really ran, asked from the program and not from a file (compiler, evaluator)
