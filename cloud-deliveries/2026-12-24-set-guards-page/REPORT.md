No gap that I found has to be closed before the freeze.

# Does the set of edition 4 notice each misreading of its page?

Base e2c7b8b8. **Mostly, and for prices very well.** I planted 841 misreadings, one at a time, in an evaluator of my own. The 895 starts notice 706 of them.

| The other 135 | How many |
|---|---|
| can't be seen in any run | 7 |
| are caught by the kept test `a4_texts.py` | 5 |
| **are real gaps** | **123** |

120 new starts close all 123. They are ready as a kept test beside the edition: [e4-gaps.patch](e4-gaps.patch), with [INSTALL.md](INSTALL.md).

**Why nothing has to wait.** At each gap the page is clear, and the answers agree: mine by hand (exit, ending and what is left; not every byte), my evaluator and the reference evaluator (these two byte for byte). So neither the page nor any program has to change. The compiled programs agree too, except for two starts that they can't answer: one meets a limit that the program names, one needs rules that the compiler doesn't support yet.

## What came out

| Point | Result |
|---|---|
| 1 | [LIST.md](LIST.md): 446 sentences, pushed before any trial. 7 more were added later, found by 2,868 blind changes of the evaluator |
| 2 | [ev.py](ev.py) agrees with all 895 starts, 1,790 runs. In edition 3's line form it also agrees with that edition's 434 documents and with the 118 of `e3_gaps.py`. Which start notices what: [RESULTS.md](RESULTS.md). 123 misreadings hang on a single start |
| 3 | [gaps.py](gaps.py): the 120 starts, with the answers by hand |
| 4 | **Prices: the only gaps are in width.** Every misread formula is noticed, also at one step of growth, and so is the order of work and construction. Not noticed: a product cut at 1,024 digits, a shift amount cut at 1,024, a price cut at 128 digits |
| 5 | [LIMITS.md](LIMITS.md): four breaches at a program's own limit that no kept test of edition 4 noticed. The new test does |
| 6 | Below |
| 7 | The patch adds two files and changes none |

## The gaps, by kind

INFERENCE: nearly all are rules taken over from edition 3. Its own set notices 75 of the 135, but only in a program that also runs edition 3.

| Kind | Examples |
|---|---|
| What the reader refuses or lets in | a list with one item too many; a number where a text is due; two equal parameters in a definition with rules; an empty `start` |
| Before entry | an analysis as an operand of `sub`, `compare` or `get`; a stored case whose count isn't the declared one; one fault on two paths |
| Names | an empty tuple two levels inside a used value; a handle that is admitted but not offered |
| Old operations | `length` of three fields; `get` at an index equal to the arity |
| Rules and analyses | a case of another choice with the same count; an unmatched call inside an analysis |
| Two reasons at once | a stop at `hold` with too little construction, for `mul`, `and`, `or`, `xor` and 0 shifted left |

## Must the set grow?

**No, for all of them.** A kept test asks the same questions with the same `--cmd`, and it can grow again. A changed set costs a new trial on a PC of an evening.

What this costs: somebody who runs only the frozen folder can pass with one of these faults. I tried that with two faults planted in the compiled runtime: all 895 starts let both pass, and the new test noticed each. PROPOSED: FREEZE.md, which isn't written yet, names `e4_gaps.py` in one line.

If the set is opened again for another reason, take these eight first: `unmatched-in-a-subject`, `index-equals-the-arity`, `length-3`, `case-of-another-choice-of-the-same-count`, `analysis-as-index-of-get`, `empty-tuple-two-deep`, `one-less-one-without-work`, `mul-hold-lacks-construction`.

## Limits of this work

- **NOT RUN:** Windows, the pinned compiler, `check_pins.py` (it needs that compiler). The reference evaluator was built here with OCaml 4.14.1, the compiled programs with gcc and stand-ins for Windows calls.
- **NOT RUN:** the bound of 100,000 labels in `builtin_pool`. It needs a document of more than 2 MB. The bound of 100,000 visits is in the new test, on both sides.
- A misreading that I planted is only one form of a mistake. Two mistakes that hide each other were not tried.
- No set can guard every width. Above the widest number in a test, a fixed length passes.
- The new starts share one author with the evaluator that wrote their records. The reference evaluator is the independent check.

Files: `trials.py` plants `mis.py` in `ev.py`; `generic.py` makes the blind changes; `hand.py` holds the answers by hand; `make.py` writes the patch's data; `limits.py`, `compiled.py` and `e3view.py` are named above or in their first lines.

Lessons: plant changes nobody chose, after your own list: 2,868 blind ones found five kinds of gap that 446 sentences read with care had missed.
New ideas: PROPOSED (1) run `trials.py` on each later set before its trial, so that gaps show while the set can still grow; (2) give each later set one document with every form of a list and its one-place changes; (3) try each limit of a compiled program inside an analysis and at a call with rules, since the lines after a stop differ there.
