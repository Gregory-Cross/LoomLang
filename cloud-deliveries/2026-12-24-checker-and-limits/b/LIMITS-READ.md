# The test of the limits, read by somebody else

**PASS WITH NITS**, mended in [limits.patch](limits.patch). `width-on-edition-3.patch`: **PASS**, unchanged. My lines need a reader: they are in [limits-my-lines.diff](limits-my-lines.diff), 23 in `limits.py` and the paragraph in the README.

Edition 4 here is main with the patches of `three-installs` (`cdab5433`, without 04 and without its two `x-mend` files) and the series of `claude/cloud-2026-12-24-edition-four-final` at `408fa500`, whose REPORT.md is there. SOURCE: after the last patch the five folder names are those of its table (`237f7f9 a2db4bd a4531a7 d90c98a 69f7669`). Everything ran on Linux with OCaml 4.14.1. Windows: NOT RUN.

## 1. Can it go green when it shouldn't?

Yes, in two ways; both were seen green, and red after the mend.

| Case | As delivered | Mended |
|---|---|---|
| A second, smaller limit stands beside the first (50,000 entries) | PASS, exit 0, on both trees | FAILED, `entries under the input, 100000` |
| The evaluator in BUILD wasn't made from the sources beside it: one that takes 65 containers beside right sources | PASS, exit 0 | FAILED, `open containers, 65` |

One cause: the copy is made from the *sources* of BUILD, and the evaluator of BUILD only met small starts. So the test said nothing about the program that people run. The mend meets eight of the limits at the real number too, at and just above it, with the evaluator of BUILD. That takes 3 s more, 6 s in all.

Still not seen, and said here so that nobody thinks otherwise:

- a second limit beside the five that aren't met at the real number: places and entries on `b8-pair`, contexts, events, visits of an admission (3 to 13 s each, or 440 MB, or a start of more than 8,000,000 bytes);
- an object that isn't counted as a container. The author found this one and calls it harmless, since only the words of a refusal would change. I didn't test that claim.

What I looked for and didn't find: `python -O` changes nothing (tried with `-OO`); a crash or a timeout of a run ends with exit 1; a moved line stops with `has 0 times`; the list of cases can't be empty.

## 2. Can it harm a build? What does it leave?

No. SOURCE: the digest over all files of each build is the same before and after. A folder inside BUILD is refused, also through a link; a folder that exists is refused. It leaves NEW_FOLDER, 5 MB, and nothing else. It didn't say so, and it takes a folder inside the repository without a word; the text now says to choose it outside.

## 3. Faults of my own

Thirteen, each planted in the sources *and* the evaluator, on both trees: `evidence/faults.py`. The control, an untouched build, passes.

| Fault | As delivered | Mended |
|---|---|---|
| one container more is taken | seen | seen |
| one entry less, one entry more under the roots (two faults) | seen | seen |
| one reserved fault less is taken | seen | seen |
| reserved values are walked without a limit | seen | seen |
| one context less is taken | seen | seen |
| the search ends one event early | seen | seen |
| `CAPPED` names no number | seen | seen |
| an admission may be one level deeper | seen | seen |
| too long an input ends with exit 0 and no record | seen | seen |
| a line on standard output before the refusal | seen | seen |
| the real number itself is one more | seen | seen |
| a second, smaller limit | **not seen** | seen |

The width: with the limit of edition 4 planted for edition 3 too, `a4_limit.py` passes without `width-on-edition-3.patch` (23 cases) and fails with it (24 cases).

## 4. The paragraph for the README, and WINDOWS.md

- **Paragraph.** True, and needed: nothing else in the repository names the test. It didn't say what BUILD is, that NEW_FOLDER stays, or which "other numeric ones" are meant. Rewritten in the patch: "the other numeric ones that a start can reach".
- **WINDOWS.md.** Needed, for the PC and not for the repository. I read its commands against `run.py` and PowerShell 5.1 and found nothing wrong. Its step 4 plants the fault in the source only; run on Linux in that form, it prints the two lines it promises. My copy, [WINDOWS.md](WINDOWS.md), has the new counts.
