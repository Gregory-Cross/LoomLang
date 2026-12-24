# The short checker and the test of the limits, read

Main is `c6ef29ca`. All runs on Linux: gcc with `-std=c11 -O1`, OCaml 4.14.1, Python 3.13.

| What | Verdict |
|---|---|
| A. `checker.py` at `dbe653fe` | **RETURN.** 25 texts with a wrong yes, one of them with any C you like inside, and four kinds of right texts with a no. [HOLES.md](a/HOLES.md) |
| A. The mended [checker.py](a/checker.py), 808 lines | No hole left that we know. **It needs a reader for my 32 lines** ([my-lines.diff](a/my-lines.diff)) before it goes anywhere |
| B. `limits.patch` | **PASS WITH NITS**, mended: [limits.patch](b/limits.patch). It could go green in two ways. My 22 lines need a reader. [LIMITS-READ.md](b/LIMITS-READ.md) |
| B. `width-on-edition-3.patch` | **PASS**, unchanged, only with edition 4 |

**Still open**

1. Readers for my lines, in both.
2. Windows: NOT RUN, neither of the two. [WINDOWS.md](b/WINDOWS.md) is the page for the PC.
3. For the owner, if the checker is to come in: it is PROPOSED for `contrib/text-checker/`, with a sentence that promises little. [WHERE.md](a/WHERE.md)
4. Two numbers of mine in the checker aren't derived: 3,000,000 bytes for a line, 400,000 steps.
5. The checker believes that the start is admitted, for the same observer. SOURCE: for 117 of the 1,625 stored starts, counting each observer, it says yes and the evaluator refuses the start or reports before the run. Whoever calls it must ask the evaluator first.

## A. The short checker

**The file alone.** What a yes means and what is taken for granted: [1-FILE-ALONE.md](a/1-FILE-ALONE.md), written before the reports beside the file were opened. Its three suspicions were all holes.

**Three subagents**, each with file, emitter, runtime and page. They found 19 of the 25 kinds of hole, many of them twice or three times; I had found six before they began. I ran every one again myself. The worst:

- a backslash, a blank and a line end in a comment: gcc joins the lines there and the file didn't. Any C could stand in the text, and the yes stayed;
- the entry's row names a binder: exit 0 and another record;
- a let's row names another result cell, and the run is cut: checker, program and evaluator give three different records.

Three causes account for nearly all: a column that was read and not compared; the runtime's own test of a table, restated only in part; and more C allowed than the emitter writes.

**By machine** ([TOKENS.md](a/TOKENS.md)). Ten texts, each token replaced by every other of its kind there. The file as delivered, on six of them: **2,069 holes**. The mended file, on all ten: 1,527,998 texts, 17,332 yeses, **no hole**. 17,170 of the yeses change only names for a fault, which a right run never prints; one in seven was run. 162 change the cell of a value that the runtime moves on by itself; all were run.

**Changes that belong together:** 134 walks through 1,249 accepted changes of cells, 931 offers: no hole.

**Real programs**, mended file, each start under both observers, records byte for byte:

| | Starts | Yes, all equal | No |
|---|---|---|---|
| Stored in the repository | 1,625 | 2,037 runs | 421 runs with rules (out of scope), 36 at 64 frames |
| Fresh | 1,000 | 1,950 runs | 50 at 64 frames |

The other stored runs aren't admitted, or the emitter writes no text for them. The no at 64 frames is right: the compiled program ends there too, incomplete. I ran each such program except two that didn't end in time. Of the fresh starts, every fifth was also compiled: 400 runs, all equal. As delivered, the file said no to 17 stored starts for its bound of 2,000 steps, six of them inputs of the shelf.

**The test:** `python -B test_checker.py`, 32 texts, no compiler. The delivered file fails it, the mended one passes.

**Where, what sentence, rules:** [WHERE.md](a/WHERE.md). "To read in an afternoon" shouldn't be said: the 808 lines have 58 KB.

## B. The test of the limits

1. **Green when it shouldn't be:** yes. A second, smaller limit passes, and so does an evaluator that wasn't made from the sources beside it. Now eight limits are also met at their real number. **Harm:** none, the digests of each build are the same before and after. **Leaves:** the new folder, 5 MB; the text now says so.
2. **Run** on main, and on edition 4 from `claude/cloud-2026-12-24-edition-four-final` at **`408fa500`**, whose REPORT.md is there: PASS on both, 6 s. Thirteen faults of my own: 12 seen as delivered, 13 after the mend, on both trees.
3. **The paragraph** was true but left out what BUILD is and that the folder stays; rewritten in the patch. **WINDOWS.md** is needed on the PC, not in the repository. I found nothing wrong in it and changed its counts.

## NOT RUN

Windows and the pinned compiler; another C compiler than gcc; the development build of the runtime, and its checks of memory; `check_pins.py`; the older suites, since neither patch touches what they test; the checker on edition 4, which it refuses by its profile.

## What is where

`a/`: the checker, its test, `holes/`, `bases/`, `tools/`, `evidence/`. `b/`: the two patches, WINDOWS.md, my lines, `evidence/`.

Subagents: three attacks, one for each area. I repeated every finding with `tools/probe.py` on the delivered and on the mended file, and wrote the mends myself.

Lessons: for each column of a table, ask who in the runtime reads it and what in the checker compares it; that question found more holes in ten minutes than five earlier rounds of faults, and a machine that replaces every token finds the same kind without thinking.
New ideas: (1) split the checker into "this is the emitter's text for this program" and "this is what it prints": the first half alone refuses 23 of the 25; (2) run `tokens.py` on our compiler's own tests of texts, `m1_check` and `check_image.py`; (3) let the emitter's test ask the checker for a yes on each text it writes, as a report and not as a gate.
