# The author's own lines, one by one

SOURCE: `tools/lines.py` compares the folder that way A makes with everything the forerunners hold: 07 and 08 of the three installs, a/package 09 to 14, more-pins, the package of 11 and 13, and dot/0570. White space is ignored. 166 of 7,194 lines are in none of them ([logs/own-lines.txt](logs/own-lines.txt)). Numbers below are line numbers in the final files.

## Pages: `E3-shelf/README.md`, `E3/README.md`, `E3/THEOREMS.md`

| Line | Verdict |
|---|---|
| README 1, 3 | right. 09 and 10 are right only on inputs of the documented form; that stands in their paragraphs and under "What is not proved" |
| 7, 83 | right: the audit compares seven programs whole |
| 11, 13 | right: `answer_numbers`, `otherwise` |
| 14 | right, **but for a count**: the page names a result, a failure, a refusal and an interruption, and then says "there is no fourth ending". `everyRun` has three cases, since result and failure are one. Mended in `words.patch` |
| 21 | right: `Input.encode`, `noPathCert`, `negativeCert` |
| 35, 38 | right: `rotationRun`, `EulerTwo`; nothing on drawings |
| 44 | right: `Returns`, and `enters none` for "without a schedule" |
| 46 | right: `Loops.lean` is imported by the files of 11 and 13 only |
| 61 | right: 06 has a price on two naturals, 07 on every input |
| 67 | right: each named thing is there; 344 lines counted again; the folder's Lean files have 5,894 lines |
| 71 | right, as far as I know the papers. NOT RUN: no paper was opened |
| 80 | right: thirty-eight |
| E3/README 43 | right |
| THEOREMS 120 | right: `everyRun`, `whole` |
| THEOREMS 122 | right |
| THEOREMS 124 | right; says in bold that the drawing isn't proved |

## Program 07: `Shelf/Difference.lean`

| Line | Verdict |
|---|---|
| 3, 4, 21, 24, 27, 36, 44, 129, 148, 165, 183, 197 (comments) | right |
| 28 to 31 `answer` | the definition of dot/0570 with its helper written in |
| 97, 113, 130, 141, 146, 149, 154 | the old proofs under new names |
| 162 `enters_difference` | right; `none` means without a schedule |
| 166 to 174 `price_numbers` | right. By hand: (5,3) 75 and 4, (3,5) 41 and 2, (5,5) 53 and 2, as on the shelf and in the kernel's examples |
| 176 to 181 `answer_numbers` | right |
| 184 to 195 `otherwise` | right. With `price_numbers` it covers every input: both first fields can be naturals only in a tuple of two or more |
| 198 to 203 examples | right |

## Programs 09 and 11, and the root file

| Line | Verdict |
|---|---|
| Planar/Proved 11 | right; the old comment said too much |
| Planar/Proved 31 to 138, Rotation 54, 289 | only the new name `EulerTwo`; the definition is the old one |
| Walk/*, import lines | other file names |
| Walk/*, `ite_eq_left`, `ite_eq_right`; Certificate 26 | proof steps; the kernel reads them. The statements are those of the old proof |
| Shelf.lean 7 | right |

## The check

| Line | Verdict |
|---|---|
| Audit 5, 55, 70, 168, 199 (comments) | right |
| Audit 19, 20 | right: all six theorems of 07 |
| Audit 57 to 74, pins of 07 | right: the statements with `Behaves` unfolded, and `answer` and `price` on every input in the words of ../E3 |
| Audit 117, 217 to 219 | right: 09's `good`, and the tool |
| Audit 225, 226 | right: a named printer and `=` on strings. It closes the gap it is for |
| Audit 236 | right |
| check.py 15, 16 | right: seven files, one comparison exchanged in each |
| check.py 102, 103, 105 to 108, 110 | right; each noticed |
| check.py 104 | noticed, **but its title is wrong**: the fault asks 1 work too much, it forgets no call. Mended in `words.patch` |

## Left out

SOURCE: [logs/names.txt](logs/names.txt) lists every name that a forerunner has and the folder hasn't. No page names one of them.

- `main_bad` (10): on an input of any other shape the program's value is `truth.0(⟨⟩)`. **Nothing else in the folder says this.** The README lists it as not proved, so no page is wrong. It is 21 lines and stands on the branch of the two last readings.
- `Ending.lean` (07): a tool that gives any program's ending, failures included. What it said about 07 is in `whole`. As a tool for other programs nothing replaces it.
- The rest are steps inside the long proof of 09 and old names (`Spherical` is `EulerTwo`).

## Commit messages

None says too much. 11's says itself that the drawing isn't proved. `clean/01.msg` speaks of seven lemmas: it is five lemmas and two definitions. Harmless.
