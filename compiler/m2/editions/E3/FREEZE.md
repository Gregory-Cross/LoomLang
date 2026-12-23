# The freeze of edition 3

Edition 3 is frozen since 2026-12-23 14:36 -0600, with the bytes of commit `9ea8072cd1970c476a15a1a99da4b0685355f2f9`.

*Freeze*: from now on these bytes are the edition. *Git name*: the name that Git gives to the bytes of a file or folder. The SHA-256 of a folder is that of its list: for each file, in the order of the paths, its SHA-256, two spaces, its path in the folder and LF.

## What is frozen

| What | Path | SHA-256 | Git name | On main |
|---|---|---|---|---|
| page | `compiler/m2/editions/E3/EDITION.md` | `08ea4aaf486853b8a4e36a6cd7ae3368d024aecf5dc5c1cbd48d43ba14ce98fc` | `541bfd5eb496cd2c556af4e41158ba8f1aeeb5c6` | stays |
| descriptor | `compiler/m2/editions/E3/descriptor.json` | `2abe9e94ab5abb5142312bfd6a395c8cfa7781008bc72416e7564f8957688d17` | `1948db6b92d70f8c28abb32346cb4c329b08d31d` | stays |
| test set with its programs | `compiler/m2/editions/E3/tests` | `25393835439e968486cea83565d4d35eb9ec6bf14b5d415dc71b0bb55ec613fa` | `baec7ece0f1ce71f23f264d44be08a82eec82e84` | stays |
| input page | `reference/ocaml/PROGRAM-INPUT.md` | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` | `c1f40aeb40467b6e77f950908966bce31647fa67` | goes on |
| evaluator's sources | `reference/ocaml/src` | `0efcdfcb87e5a166bb90092c3779728f730b3b1db556e8b8e12aaa51383c3cff` | `45e621be9dd30459bfb1bc6104309d879bdffd56` | goes on |
| evaluator's build and suites | `reference/ocaml/run.py` | `049a92ecd73836f6cafdd600240576ce25d9030c6bc54b32466e711a6f892699` | `3c33c04224b92c1edcac7195e948ccb1234bc318` | goes on |
| evaluator, regular image | `regular/evaluator.exe` | `bcfb58de6c7338d66db1bb674c14ee5e1fdc573e4dc8a783ae693d4dddbb3f99` | `74e2eabcc237329731e7a6a3039b2e542f1c64a5` | not in Git |
| evaluator, probe image | `probe/evaluator.exe` | `4daeed72775d3b71e82d2ece3fc3b48835b784c90a10a90e67160e7143b2f663` | `646eaa3a8ffa89b22b48cfc7f19e206604af048d` | not in Git |

- **Test set:** 434 documents, seal `ac52687f0596ff4e346a888ec97de81432be35d89b38496a5ad7ef25090803ee`. Its `run.py` has the SHA-256 `dd8215b46fc66e2491468584ebca4f1b328b8178e80e81e421ec407ac44046ec`. B11/G21 under this edition is the document `G21-of-B11-in-a3a-pair`. The set was reviewed in `2026-12-23-CLAUDE-REV2-FREEZE-SEAL-REVIEW` (OUTPUT_BINDINGS.json `62ba32a9ed899641f90bd68473761b42705e1569f0ab807122de69813383931e`).
- **Pages that the page cites** (BYTE-CASES.md, the pages in `docs/spec/evaluator`, `compiler/m2/CONFORMANCE.md`): where this edition uses them, their bytes at the commit above count. They go on changing on main. So do the examples, QUESTIONS.md and REFERENCE.md, which state no rule.

## What it means from now on

- **stays:** no byte of these changes on main. Another meaning or price is a new edition. Any other change, also a note, needs the owner's yes and a new record of the freeze, in a new file. This file never changes.
- **goes on:** later editions change these files. For edition 3 the bytes of the commit above count, and every later evaluator must still pass the test set (step 7).
- A program of edition 3 keeps its answer, price and record. If the page and the evaluator differ somewhere, stop and report it. Neither silently wins.

## What it doesn't claim

- That compiled programs are correct or safe in memory. Their image and cleanup runs are due at the exits of A-3a and A-3b.
- That there is a limit on live memory, on the evaluator's storage or on the size of a record or an answer.
- That a price measures time, that every program was tested, or that Loom is fully accepted.

## What it rests on

The owner's answer `owner-record-2026-12-23-freeze-of-edition-3.json` (SHA-256 `f60258c610c13eff207c520036236d1e94880766973bacb91c7533e96ac5b7d1`). It covers: counting, free-steps, freeze, image-runs-later, prices.

**No script can see who typed the owner's words.** Step 6 only shows that they stand in the log of a session, in a line marked as a person's. A message by which one of our programs starts a session has the same mark. Only somebody who knows in which session the owner writes can confirm the answer, and the records are private. Everybody else has to take this one point on trust.

## How one person checks it

In the root folder of a whole copy of the repository where `git status --porcelain` prints nothing. IMAGES is the folder with `regular` and `probe`. The images are Windows programs and aren't in Git: `reference/ocaml/README.md` says how they are built. Without them steps 1 and 2 still work. RECORDS are the files of the owner's answer. Put a path with a space in quotation marks. The steps trust the history of your copy, so take it from a place that you trust.

1. `git rev-parse 9ea8072cd1970c476a15a1a99da4b0685355f2f9:compiler/m2/editions/E3/EDITION.md 9ea8072cd1970c476a15a1a99da4b0685355f2f9:compiler/m2/editions/E3/tests` prints the two Git names of the table.
2. `git diff --exit-code 9ea8072cd1970c476a15a1a99da4b0685355f2f9 HEAD -- compiler/m2/editions/E3/EDITION.md compiler/m2/editions/E3/descriptor.json compiler/m2/editions/E3/tests` prints nothing. The same with `compiler/m2/editions/freeze.py` as the only path: if it prints something, use in steps 3 and 6 the file that `git show 9ea8072cd1970c476a15a1a99da4b0685355f2f9:compiler/m2/editions/freeze.py` gives.
3. `python -I -B compiler/m2/editions/freeze.py check compiler/m2/editions/E3/FREEZE.md --images IMAGES` ends with `AGREES`.
4. `python -I -B compiler/m2/editions/E3/tests/run.py evaluator IMAGES/regular/evaluator.exe bcfb58de6c7338d66db1bb674c14ee5e1fdc573e4dc8a783ae693d4dddbb3f99` ends with `PASS`. `python -I -B compiler/m2/editions/E3/tests/run.py evaluator IMAGES/probe/evaluator.exe 4daeed72775d3b71e82d2ece3fc3b48835b784c90a10a90e67160e7143b2f663 --probe` ends with `PASS, probe`: this image also writes a line for each of its steps, and they are only counted.
5. The same two commands with ` renamed` at their end end with `PASS, renamed` and `PASS, probe, renamed`.
6. `python -I -B compiler/m2/editions/freeze.py record compiler/m2/editions/E3/FREEZE.md RECORDS` ends with `AGREES`, for somebody who has the private records and logs. It prints the owner's words. Read them, and see that the log is that of the session in which the owner writes: `AGREES` doesn't say so.
7. After each later change of the evaluator: steps 4 and 5 with its two images and the SHA-256 that `reference/ocaml/run.py` then names for each. The same ends. If not, that evaluator doesn't go in. It may refuse in other words: then a line `OTHER WORDS` stands before the end, and somebody reads them with `--own-words`.
