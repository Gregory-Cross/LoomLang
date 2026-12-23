# Review of 0335: the playground with the new names

**Verdict: PASS WITH NITS for the page (`loom.js`, `app.js`, `examples.js`). RETURN for `test/compare.mjs`, with one exact fault: started through a linked folder it compares nothing and ends with exit 0.** My patch corrects this and everything else below. With it, use the result together with the names.

Reviewed: commit 3d64d65d018fc6d74405eb33f5d0558bac910d2c, `PLAYGROUND.patch`, every changed line. My expectations were written first (`EXPECTED.md`).

## Is it right?

SOURCE (my runs): yes. I made a scratch evaluator with the decided names (`../tools/decided-names-evaluator.patch`, built with OCaml 5.5.2). It gives all 40 expected records of 0307 byte for byte and agrees with the evaluator in Lean on 132 documents. Against it the author's patched playground agrees in all 1,325 runs of the seven parts. Against the evaluator of main it fails, as it must until the names are in.

In Chromium without a window, opened from disk: 17 examples, all 114 steps, each shown name equal to the one in `loom.js` (28 "new value", 12 "uses value"), no error, only the page's own five files. A copy that shows a number one too high fails 28 times.

## Did the comparison become weaker?

**In what it compares: no, it became stronger.** The original saw only "an equal value was there already". With all formed names one too high in what the reference writes, or with two slots exchanged, the original reports no difference at all; the author's reports both.

**In how it starts: yes.** The patch puts all parts behind `if (process.argv[1] === fileURLToPath(import.meta.url))`. Node resolves links in the second but not in the first. Seen:

    ln -s REPOSITORY link; node link/playground/test/compare.mjs --reference /does/not/exist
    author's patch: no output, exit 0      before the patch: error, exit 1      corrected: error, exit 1

The guard exists only so that `names.mjs` can import the file. But `names.mjs` needs a panel that is not in the repository, and has its counts (680, 80, 40) written in. So it could never run there. The correction drops both. This also cuts the change of `compare.mjs` from about 330 lines to about 50, since nothing needs to be indented.

## Planted faults

12 in what `loom.js` answers, 11 in what the reference writes (`../tools/faults335.py`). "Seen" means that `compare.mjs` ended with exit 1.

| Fault | Author's | Corrected |
|---|---|---|
| ten faults in `loom.js`: the old rule, counting from 0 or by twos, a formed zero called canonical, a name for a `get`, a number for a wrong kind, a pool label for an equal result, a length that forms nothing, two wrong names of constants | 10 of 10 | 10 of 10 |
| a number taken by a step refused for work, or stopped under the hold | 0 of 2 | 0 of 2 |
| a wrong name at Commit, at Stage, all names; slots exchanged; `interned` back; a wrong price | 6 of 6 | 6 of 6 |
| a wrong name of an operand, of an argument at a call, of the input at entry | **0 of 3** | 3 of 3 |
| a wrong name in a let line, in the last line | 0 of 2 | 0 of 2 |

INFERENCE: the two in the second row change nothing that can be observed, because the run is over. The last row stays outside this comparison; `README.md` now says so. Whole records are the business of `run.py`. A twelfth fault, a wrong name in the arguments of a failure line, met no such line with a formed value in the starts I checked, so it doesn't count; by reading, neither version compares that member.

## The two changes that were asked for

`corrections-on-0335.patch` goes on top of the author's patch. `combined-against-main.patch` is both together, against cb15f11581c51b7ef87a05d9788ffefd95e1704a. Both were checked to apply.

1. `build_reference.py`: exit 0 must give a record and no message, exit 2 a message and no record. Anything else stops the script with the start's name. Refused starts are counted in the output. Tested with suites made for this (`../tools/tbuild.py`): the suite a3b with a refused start passes ("18 runs (2 refused)"); a start that should be refused but runs, and one that should run but is refused, are both reported as DIFFERENT. The version without the change stops with an exception. All 13 recorded suites still give the recorded digests.
2. `loom.js`: a start whose labels are not K0 and H0 is refused on both profiles. Eight starts in `edge-cases.mjs` test it; the page shows `descriptors canonical: must be "K0"`.

Also in the patch, PROPOSED: the names of operands are compared; ten small starts for names with names worked out by hand (part 8), since no start in the repository was made for this; three sentences of `README.md`.

With the corrections and my scratch evaluator all eight parts agree, 1,381 runs.

## Before it goes in

- It must go in together with the evaluator that has the names and refuses other labels. With today's evaluator `compare.mjs` reports differences.
- Then run `build_reference.py` and `compare.mjs` again and replace `test/build-results.txt` and `test/results.txt`. I did not write new ones: mine would come from a scratch evaluator.
- `build_reference.py` can't tell *which* start is refused with *which* message. It takes the tuples of `run.SUITES` as they are today; if `run.py` gives a start a new member for its exit code, that line needs a look.

## NOT RUN

The evaluator that will really carry the names; Firefox, Safari, a screen reader; Windows, also for the fault of the guard; the author's scripts and panel. Hands on a real page beyond stepping, the edit field and the button.
