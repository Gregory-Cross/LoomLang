# 4. The folder's checks

Read line by line: `Judge.lean`, `Export.lean`, `judge.py`, `check.py`, `fingerprints.py`, `texts.py`, `faults.py`, `Audit.lean`. SOURCE unless marked.

## Read

| File | Verdict |
|---|---|
| `Judge.lean` | **Good.** A declaration comes in at one place, `put`, and only after Lean's kernel has said yes on top of what stands there. The term notes that an earlier trick lied about are made anew. A name of Lean's own library can't be taken over; what is used of that library goes through the kernel too. Axioms are looked for in what the kernel holds, proofs included. It sees only what `Export.lean` sends, and what isn't sent is unknown to the kernel and so refused, never believed |
| `judge.py` | Good. The second program runs in an empty folder, without the first one's variables |
| `check.py` | Good; compares all files before and after, since a proof file runs code while it is built (planted, noticed). It never built `textcheck4`: mended |
| `fingerprints.py` | **Two holes, mended.** With an empty list it said `0 theorems, 0 moved` and passed, without asking the kernel at all. And a file that only `Texts.lean` imports was never judged. Now each file of texts must have a theorem in the list. **What stays:** a single theorem taken off the list isn't missed; the README says so |
| `faults.py` | Good. It asks for the file, and a word of the message, so a fault that stops elsewhere counts as missed. It read the list of the original instead of the copy's: mended |

## Shared

**Yes, after the whole list: patch 05.** Three files, `Judge.lean`, `Export.lean` and `judge.py`, are byte for byte those of `reference/lean/E3/checks` there (`cmp`). The copies go, and one line of `fingerprints.py` looks next door, where `build.py` was taken from already. On main alone there is nothing next door: there 05 is left out and the copies are the only ones.

`fingerprints.py` stays the folder's own. It asks the judge file by file, so that no run needs the memory of all texts; the shared one can't. The rule by which it joins digests differs too, so the numbers of the two lists can't be compared. PROPOSED, no haste: teach the shared one to work in parts.

## Memory: a finding

**A text that isn't accepted costs up to 14.1 GB in `Twice`** (one Lean, measured alone), where an accepted one costs 4: `decide +kernel`, told no, computes on. I met it when three such faults ran beside each other and Linux ended two of them; that run doesn't count and was done again. For the PC it means: after a change of the compiler, `lake build Texts` could freeze it. So `check.py` now asks `textcheck4` before it builds those files, and has the answer in seconds.

PROPOSED: [later/kernel-says.lean](later/kernel-says.lean), a tactic of two lines that asks the kernel once and stops. Tried on one wrong pair in `Called`: 2.6 GB instead of 4.7. The words of some twenty planted faults would have to follow, so it isn't in the series.

## The planted faults

Run on the final files of patch 04, in three parts beside each other, the heavy ones alone. The folder had 71; three are mine (the two holes of [02](02-suppositions.md), the empty list), so 74.

| | Noticed where due |
|---|---|
| the 71 of the folder | **71 of 71** |
| my three | 3 of 3 |
| `tool.py --faults` ([05](05-program.md)) | 4 of 4 |
| ten of my own and two more, [tries/mine.py](tries/mine.py) | 12 of 12 |

Mine, planted in a copy and judged by the whole check: a proof file that writes the list of fingerprints while it is built; `1 = 2` past the kernel in a file that only `Texts.lean` imports; `c_run`, `c_follow`, `r_receive`, `r_project`, `r_limit` and `s_run` weakened or bent; `Right` with "some record"; one size left unbounded, and faults in reserved values uncounted; one blank more in a kept text. The unbounded size builds, and only the fingerprints notice it: so that list matters, and nobody should write it anew without reading.

Logs: [folder-faults.txt](logs/folder-faults.txt), [my-faults.txt](logs/my-faults.txt). `faults.py --texts` in one go: NOT RUN; one after another it would take about 80 minutes and more than 14 GB.
