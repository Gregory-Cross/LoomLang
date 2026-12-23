# The contributor's REPORT.md, claim by claim

*True*: I repeated it or read it in the source, at `a8f2559`. *Not checkable*: nothing in this repository or this machine can show it. *Inexact*: true with a correction. No claim is wrong.
The scripts ran in a copy of the pull request's own tree, with its seeds, against the reference that `reference/ocaml/linux-quickstart.py` built with OCaml 4.14.1. That build passes all 13 recorded suites, 936 runs. `reference/ocaml/src` is the same at the pull request's base and at the freeze.

| Lines | Claim | Finding |
|---|---|---|
| 6-8 | tested on commit `e3556c19a1cc` | true; since then only REPORT.md, NOTES.md and REVIEW.md changed |
| 8-10 | an earlier version was reviewed, this one not | the review stands in the branch's own history (`4516bea`); who made it: not checkable |
| 42-43, 55-67 | findings 1, 2, 3, 5 corrected, 4, 6, 7, 8 not | true: I built the first version (`289d934`) and ran the review's documents on both |
| 44, 71,484 runs | no difference | true: 438 + 2,126 + 23,332 + 12,712 + 24,000 + 97 + 8,659 + 105 + 15 |
| 45, 34,046 runs of the review's scripts; 234-256 | no difference | not checkable: the scripts are only in the contributor's own repository |
| 46, 329-349 | the long loop takes 1.6 to 1.8 s, 2 MiB | true in kind: 1.40 to 1.45 s here, 2.4 MiB; ten times as long 15.2 s, 2.3 MiB |
| 47-49 | about 3,900 lines, no library, no floating point, no recursion over a value, one unsafe place | true: 3,879 lines. The multiplication of long numbers does call itself, on halves, so its depth is a logarithm |
| 50 | of the twelve questions none is open any more | **inexact**: see REPORT.md, "Unclear rules": two are not settled by the frozen page itself |
| 60 | long names: 1,053 MiB before, 10 MiB now | true, the same two numbers here |
| 63-65 | each test was written first and failed before | not checkable |
| 71-79 | the example and the exit codes | true |
| 91 | unit tests | true: 19 pass |
| 93-107 | build of the reference with OCaml 5.5.2 from nix | NOT RUN; the script was read. It writes only to a new folder outside the repository |
| 124 | exit 0 only if all passes and nothing is missing | true by reading |
| 131-137 | 180, 20, 38, 26, 12; 438 runs; 1,063 starts, 2,126 runs; 132 and 264 of the Lean checks | true, every number |
| 141-162 | the table of random programs, 18 of 18 priced rows | true, every number |
| 164-170 | 28 planted bugs found; 146 of 147 controls | true. The 147th can't show without a record |
| 174-186 | 3,667 programs with the exact grant, 2,689 with construction | true |
| 190-214 | deep and long runs, stack of 256 KiB; the first version crashes on four of them | true: all 18 runs pass, and the first version ends with signal 6 on those four |
| 216-218 | `lost` and `double` give the same on the reference, 75 and 27 s | true: 103 and 36 s here, both evaluators equal |
| 225-232 | 12,000 documents, 21 of 21 causes; 97 and 8,659 texts; 105 small documents | true |
| 260-271 | what was not run | true, and complete as far as I see |
| 278-290 | how the OCaml build was adapted; both images match | the script says so; NOT RUN |
| 292, 38-49 | no agent read `reference/ocaml/src` | not checkable. INFERENCE: nothing speaks against it. The comments cite the pages only, and the structure is another one |
| 303-314 | the twelve answers | the answers are right; the places cited are right for commit `93fdc26`. On the frozen page lines 85, 114, 116 and 130 are 89, 118, 120 and 134 |
| 326-327 | the reference takes 8,000,000 bytes and refuses 8,000,001, this program takes both | true |
| 355-374 | limits: memory, `dead` 1.00 s, `long` 0.69 s, `shared` 6.92 s, digits | true in kind: 1.05, 0.81 and 7.1 s here; 0.07 to 2.04 s for 250,000 to 2,000,000 digits |
| 382-384 | the first version read 200,006 levels in 0.09 s | NOT RUN |

Its own tests: 19 unit tests and 8 scripts, all pass here, about 9 minutes with 4 processors.
