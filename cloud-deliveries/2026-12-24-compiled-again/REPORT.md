# Real programs compiled, read and run again

## May we say it?

**Yes**, in this form:

> Real programs of edition 4 of Loom have been compiled. On Linux, eight programs wrote on all 60 starts tried exactly the record that the reference evaluator writes, byte for byte. A certificate for a 200-digit prime is checked in about half a second instead of more than a minute.

It needs these limits beside it: a trial build with ordinary GCC, not the project's Windows build; edition 4 isn't frozen; nothing is proved about the compiler; the gain is large only for large numbers (three- to fourfold for small ones); making the program takes a second first. Three words of the draft I'd change: the prime is not "certified" but **its certificate is checked**; "about a minute" is **63 to 95 s** here; and "for the first time" I can't check from the repository, so whoever knows must answer for it.

I wrote none of it, and built both sides myself.

## Verdicts

| | Part | Verdict |
|---|---|---|
| 1 | From the pages alone ([FROM-THE-PAGES.md](FROM-THE-PAGES.md)) | **It works in five shell lines, but no page says so.** Nine places leave a visitor alone. The headers that 0606's reader lacked are in our tree. **The count of 285 against 288 is no fault of our files:** the reader took patch 1's sources with main's `run.py`; I got the same message by doing the same, and both images with the whole patch |
| 2 | 0606's way ([THEIR-WAY.md](THEIR-WAY.md)) | **PASS.** Runtime and emitted text unchanged: all 19 files of all 39 starts have the digests that it logged. Same on Windows: yes as far as a reader can tell, NOT RUN |
| 3 | Run again ([RUNS.md](RUNS.md)) | **PASS.** 130 pairs on 65 starts (60 of the eight programs, 5 of two more), 3.9 GB of record a side, all the same; all my own inputs have the right answer. **The 200-digit prime is compared whole**, both observers, as delivered and mended: the same bytes, `72cfa6e4…` for 0606's start |
| 4 | The seconds ([RUNS.md](RUNS.md#3-the-seconds)) | 200 digits: 80 s against 0.47 s to a pipe (medians of five). The gain grows with the length of the numbers (8, 29, 170 times at 50, 100, 200 digits) and hardly with the number of steps (3 to 4 times). On the compiled side of the 200-digit prime the arithmetic is 1 %, the record over 90 %, the start under 1 % |
| 5 | Incomplete pairs, report ([INCOMPLETE.md](INCOMPLETE.md)) | **Each is what it says.** Both pairs are complete now and the same; its four cut streams are beginnings of the whole ones. The report before entry is right by table E3-d |
| 6 | Kept tests ([KEPT.md](KEPT.md)) | **Three.** With four planted faults the whole set of edition 4 still passes, and each of the three starts fails |
| 7 | One command ([ONE-COMMAND.md](ONE-COMMAND.md)) | a script of 90 lines over what is there; no change to compiler or runtime |

## What differs from 0606's report

1. **It says the 200-digit prime has no full comparison.** It has one now.
2. **It says the page-only way is blocked** by missing headers and a count to be "reconciled". Neither: the headers lie in `compiler/m2/editions/E3/tests/linux`, and there is nothing to reconcile.
3. **It doesn't say that its images allow only 64 open calls.** It uses the first of two steps of the build. A program with 63 waiting rounds stops with "stack guard". With the second step, one more flag of GCC, 1,000 rounds run. None of the eight programs is touched.
4. **It didn't ask whether the program gives its memory back**: its header hides that channel. I asked in every run: yes.
5. **Its seconds are single runs, and right in size:** its 0.86 s are 0.4 to 0.7 here, 8 times for 8 at 50 digits. For the sum up to 10^1000 it has 57 times, I have 230, since its 17 ms are mostly the start of a process. It leaves open what share is arithmetic; it can be measured.
6. **Its six kept starts:** three of them see none of the four faults that I planted.
7. All 90 complete streams whose digests it logged came out the same here, with another GCC and another build of the evaluator.

## Still open

1. **Windows: NOT RUN**, all of it: the pinned GCC, the frames, the launcher, the check of the image. Only then may anybody drop "on Linux, as a trial".
2. **The owner:** may the sentence go out before edition 4 is frozen? If a price changes at the freeze, the bytes change too, and it must be run again.
3. **The owner:** shall visitors be able to compile (part 7)? Until then nobody can check the sentence with our own commands, and `linux-quickstart.py run` ends the evaluator after 60 s, before the 200-digit prime is through.
4. README's "It can't be built from a clone of this repository" is too strong: on Linux it runs from a clone. Not changed.
5. Primes below 65,536: the compiled run is whole and its answer right, 65 s; the pair isn't complete, since I ended the evaluator after 13 minutes. Its 253 MB up to there are the same ([RUNS.md](RUNS.md#5-primes-below-65536)).
6. NOT RUN: the development build mode, 0606's own scripts but `generate.py`, memory use (what `wait4` reports is the starting Python's, here and in 0606's table).
7. My own lines that nobody has read: everything in `tools/` and `kept/kept.py`.

Lessons: a reader who gets only some files of a patch builds a mixture of two states, and its error looks like a fault of the project; bind and hand over whole commits. And a pair of processes that is compared as it runs says nothing about the faster one's time.
New ideas: PROPOSED (1) before a test is kept, run the whole set with the fault that it is for: if the set sees it, the test isn't needed (kept tests of every edition); (2) the greatest value of each count in a set (parameters, sites, activations, digits), printed by a script beside it, shows at once where one-byte faults hide (tests/README.md of an edition); (3) the compiled program's time is the writing of lines: a faster `append` would gain more than any arithmetic, and `m1_nat_decimal`, which is quadratic, takes 61 % of the sieve below 16,384 (runtime); (4) the message of `run.py` about the marks names both numbers and asks whether the files are of one commit (reference/ocaml/run.py).
