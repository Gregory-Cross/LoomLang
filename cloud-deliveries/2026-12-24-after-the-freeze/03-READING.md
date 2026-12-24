# The unread lines, read

SOURCE unless marked, run on Linux with Lean 4.34.0, OCaml 4.14.1 and GCC. Four readers (subagents) each had the lines of somebody else; I judged their findings, and what they found is mended in the patches. **No theorem and no definition is wrong, and nothing was found that calls two different records equal.**

## First: what decides whether something counts as proved or as equal

| Lines | Verdict | Why |
|---|---|---|
| `Fingerprint.lean`, `fingerprints.py` | **GO, mended** | The five lines of drawer-and-guard are right, and needed. Added: it reads several files of a folder, since the theorems on 18 in `Pins.lean` stood outside its view; and it refuses a file of a folder that no check reads |
| `check.py` of both folders | **GO, mended** | `check` can't pass emptily. But `--faults WORD` in a tree that doesn't build said "10 of 10 noticed": now it tries the folder first. Two titles of faults on 17 said something else than the fault does |
| `build.py` of `E3` and `E4` | **mended, a second gap** | The kernel's second reading left out `LoomE3.lean`, `LoomE4.lean` and `Borrow.lean`. A false theorem put there past the kernel passed. Those of today are right: read by the kernel here |
| `Shelf4/Rows/Plain.lean`, section 17 of the audit | **GO** | Restated with a matrix and sums modulo 2, and proved the same. All small systems, 1,476 runs: 0 differ. Right for 0 equations and 0 unknowns too |
| `Plain.lean` on Ramsey's number | **statement GO** | It says what a mathematician means, for any symmetric relation. It is in no patch and needs the proof files of `dot/0612` beside it |
| `linux-compile.py` | **GO, mended** | About 40 made-up pairs: no way to a false `SAME`. But starts of edition 3 that both sides refuse were called `DIFFERENT`, and `--seconds` didn't hold once a program had closed its output |
| `linux_compile_test.py` | **GO, mended** | It missed 11 of 13 new faults, among them "only the first block is compared". Now it misses one: frames that are measured wrongly, which can lead to a crash but not to `SAME` (INFERENCE) |
| `a4_real.py` | **GO, mended** | With a whole program gone from its list it still said `PASS`. Now it counts what is due |

## Then the rest

| Lines | Verdict | Mended |
|---|---|---|
| `Pell/Any.lean`, `Content.lean`, `Pell/Bridge.lean`, the example on 10, the sign on 12 (proofs-joined) | GO | the audit named `yes_iff` of 10 without saying it: now it does |
| the sentences for THEOREMS.md, the list 34 to 38 | GO | "the least solution of x² = d·y² + 1": (1, 0) is smaller. Now "in positive whole numbers", in both lists |
| faults on 16 to 19 | GO | – |
| page 17, `find.py`, `one-by-one` | GO | the record is shorter only from about 12 unknowns on |
| page 10 and `edition-3-faster` | GO | 700 questions, 545 of them wrong: all three forms agree |
| pages 16, 18, 19 | GO | 18: from 10 wires on `run.py` stops because of the record's length |
| "What edition 4 is good for" | GO | **its first sentence was false:** a program for edition 3 with long tuples in its text pays 32 where edition 4 pays 107. One clause more excludes it |
| the shelf's page | GO | "none is proved" is out of date for five of six |
| the graph on 42 points | GO | all 850,668 sets of five counted once more: 0 and 0. The compiled run repeated: `SAME`, 6,460,543,317 bytes. Two sentences on the program, and that its proof isn't in the repository |
| two editions, and its mends | GO | "nothing that you learn changes" said too much: the record does |
| a solution of your own | GO | "no certificate exists" was false for some maps with costs below 0. 900 drawn maps: no wrong yes |
| the sentence on compiled programs | GO | "three such programs" pointed at the wrong ones |
| the two comparisons in WRITE.md, their check | GO | a hint on values that are in the pool already |
| L5, L10, L15, L17 and the writer | GO by drawer-and-guard, not read again | the test ran here |
| programs 01 to 05: `First.lean`, `Carry.lean` | GO | 407 runs: 0 differ. Four weakenings planted: all noticed |
| the page "What a proved program is" | GO | two sentences claimed too much |

## The lines of last-lines-four, which go in before the freeze

| Lines | Verdict |
|---|---|
| sentences 1 and 2 of EDITION.md, the README of its tests, 82 labels in `SET.tsv`, the test rows | **GO.** 1,686 of 1,686 runs match; one fault planted for each group of rows, all noticed |
| **sentence 3** (E4-f, "Nor does any exit other than 0 and 2, also where a refusal is due") | **GO only if the owner says yes to it by name: it makes a rule.** Without it the page doesn't say what a program is that writes `refused:` rightly but ends with exit 1. All judges already call it incomplete. No price, answer or record changes |
| small: lines 15, 68, 205 say "no line" where "no line of a record" is meant | may be mended before the freeze; then the digest of the page changes, and its pin in `reference/lean/E4/checks/pins.json` |

## Mine, which need another reader

One subagent has read the first group and gave GO after the changes named; the rest nobody but me.

- Read: the loop in both `Audit.lean`, `each_other.py`, the several modules in `Fingerprint.lean` and `fingerprints.py`, the skip for programs that the shelf lacks in `E4-shelf/checks/check.py`.
- Not read: `past_the_kernel` in `each_other.py` and the root names, tried by planted faults; the cures in `linux-compile.py` and its test (a subagent wrote them, I read them and planted six more faults); `apply.py`; the changed sentences on the pages; the lines of `check_pages.py` in 11.
