# Last fit: three deliveries, one series on main

| | Verdict |
|---|---|
| **A, a compiled run without its list of steps** (41 to 45) | **GO.** The unread lines had ten faults, none of which lets a wrong note pass as right; mended in 45. The PC runs blocks 2 and 3 of [INSTALL.md](INSTALL.md) first; no Lean |
| **B, a yes proved from the bytes of the file** (51 to 56) | **GO once the owner says yes.** No fault in the proofs or in the limit on size. **One part of the public sentence was false** for four of the shelf's six inputs; mended in 56 |
| **C, the theorem on the C text** (61 to 67) | **GO once the owner says yes**, all seven steps together. The two clauses are right. Three things around them weren't: an older judge, a page that C makes false, and a premise that promises more than it asks; all mended |
| **A third kind of text?** | **None found** in 80,992 runs of texts that the compiler never wrote ([3-THIRD.md](3-THIRD.md)). A search, no proof |

**It stands on main `e4a12b5d42c3ba3f624e17a7b81fc308b78a1b55`**, which already held the whole list, the eight patches and the five lines on digests, in its own words; behind-list's 33 is left out. Each of A, B and C goes in alone or with the others, in any order. The tree with all three is `5b61745ffa5f52234dce1105a1cbdddc16573924`. Unknown digests: **0**.

Main got one commit more while I worked, `453d10ca`, in `contrib/evaluator-rust` alone. A, B and C each go in there too with `fit.py`; the checks were not repeated on it but for the digests, with A.

## Still open

1. **For the owner: B, yes or no; C, yes or no.** They are two questions. The half pages for them are the OWNER.md of behind-list and of text-folder-read. For B the sentence is now the one in [2-READ.md](2-READ.md).
2. **Windows: NOT RUN**, all of it, nor PowerShell, nor `check_pins.py` itself.
3. **6 GB of free memory is just enough** for B, twice, and for the second half of C. The theorem of C alone needs 3 GB.
4. **Read by nobody but me and the subagent that wrote it:** step 45. By nobody but me: 56, 66, 67 and [fit.py](fit.py).
5. **No premise of C's theorem asks whether names are in order.** Only the words are mended; a clause in `belongs` is PROPOSED.
6. Step 45 lowers the longest `--seconds` of `run-note.py` to 2,000,000, 23 days, since Python can't wait longer.
7. No person has read B's rules for a file, or C's 29 assumptions, against the page and the runtime.

## Where things are

| Task | File |
|---|---|
| 1, the fit, file by file | [1-FIT.md](1-FIT.md), [fit.py](fit.py), [plan.json](plan.json) with the messages, [series](series) |
| 2, the lines that nobody had read | [2-READ.md](2-READ.md) |
| 3, the texts that the compiler doesn't write | [3-THIRD.md](3-THIRD.md), [third](third) |
| 4, kept tests, planted faults, digests, NOT RUN | [4-CHECKS.md](4-CHECKS.md), [checks](checks), [results](results) |
| 5, the PC | [INSTALL.md](INSTALL.md), [tools](tools) |

**Subagents:** one read A, one wrote and ran the search, one played the visitor. All language models; I repeated or read what they said before I used it.

Written 2026-12-25T07:26:24Z.

Lessons: a patch that still applies can be wrong all the same. Two things that C met on main gave no conflict: a page beside it that it makes false, and a judge that had got better than the copy it brought. After a join, search the tree for sentences about "all", "none" and "four folders" (1-FIT.md). And put the clean tree first in every run of planted faults: a wrong compiler on the path made all of them "seen" (4-CHECKS.md).
New ideas: PROPOSED (1) a clause on names in `belongs`, so that the theorem asks what `textcheck4` asks (reference/lean/E4-text) · (2) keep third/gen.py as a check with a small bound, to be run when the emitter, the runtime or `laid` changes (reference/lean/E4-text/checks) · (3) keep checks/idle.py: in seconds it says which planted faults a change has made idle (reference/lean) · (4) keep checks/links.py, which also looks at the pages of the proofs (docs/start/check_pages.py doesn't) · (5) try every command once with each set of closed outputs and once on a full one; three of the ten faults of A showed so (compiler, examples/run.py)
