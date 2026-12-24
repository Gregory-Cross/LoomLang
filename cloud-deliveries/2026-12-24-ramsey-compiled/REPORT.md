# Compile on Linux, and a graph on 42 points

## Verdicts

| | Delivery | Verdict |
|---|---|---|
| A | one command on Linux (`8a276511`) | **Right in what it counted; not to be installed as it is.** It never says MATCH for nothing. But a real difference before a stop gets the same word, INCOMPLETE, as 746 pairs that are whole and equal, and it can't take a run longer than 60 s. A command of 100 lines does the work without its headers, bindings and copies: [patch 1](patches/INSTALL.md) |
| B | a graph on 42 points (`6be6e31b`) | **PASS.** The theorem says what a mathematician would, for every input; all its proofs rebuild here. The shelf can take it: [patch 2](patches/INSTALL.md) |

**The run on 42 points finished and agreed.** Evaluator and compiled program both answer `ramsey.0(⟨⟩)`; their records are equal in all 6,460,543,320 bytes (2,617,678 lines). The evaluator needs 146 s of processor time, the compiled program 32 s.
With the shelf's own start both observers agree too (6,460,543,317 and 6,471,014,111 bytes). With one edge changed the answer names five points, and they are really joined or apart, in all 19 changed graphs tried that have such points; two of these I also compared whole. **The run adds no mathematics:** B had already proved that a yes is the right answer here.

> One sentence to sign: R(5, 5) ≥ 43 has been known since Exoo's colouring of 1989. This run checks one such graph on 42 points once more, by a program whose answer `ramsey.0` is proved to be right in a model of Loom's rules; it says nothing about graphs on 43 points, gives no upper bound, and doesn't determine R(5, 5).

## Open

1. **The 16 changed edges against the paper itself.** This session can't open arXiv, so I have them from a public transcription and from B, which agree. The bound doesn't depend on it; the name "Exoo's graph" does. One minute for whoever can open arXiv 2212.12630, Definition 1.2.
2. **Windows: NOT RUN.** Nothing here speaks of the pinned build, its machine code or its stack.
3. **Owner:** may visitors compile before edition 4 is frozen? The session "compiled again" asks the same. If a price changes at the freeze, the numbers on both pages change.
4. **Owner:** README.md says the compiler "can't be built from a clone". With patch 1 that is true of the Windows build only. Not changed.
5. Patch 2 changes the shelf's catalogue and its digest. Any other delivery that adds a program does so too, so whoever comes second must make the digest anew.
6. Nobody but me has read `compiler/linux-compile.py`, its test, `Plain.lean` and the two pages.
7. The short record ([SHORTER.md](SHORTER.md)) is a plan: NOT BUILT.

## The seven questions

| | Answer | Where |
|---|---|---|
| 1 | Written before B was opened. Ramsey's number is defined as usual, and the theorem doesn't need that it exists. One small gap: B's graphs are lists of numbers. I closed it with a proof for any symmetric relation | [paper/](paper/AFTER.md) |
| 2 | Same graph, same count: 0 and 0 among 850,668. It has no symmetry | [graph/GRAPH.md](graph/GRAPH.md) |
| 3 | Works, but not from the page alone: 1,013 files to collect without a command. The 746 are **runs that were meant to stop, stopped at the same step, and wrote equal records**. "MATCH, both stopped" would be honest; the edition's own page (E4-f) calls only a broken-off run incomplete | [A-READ.md](A-READ.md) |
| 4 | Yes. B's limit was its own setting of 512 MiB, and the "missing" compiler file was only missing from its list | [RUN.md](RUN.md) |
| 5 | Yes: 1,637 calls in place of 28,000, a record of about 0.17 GB, by the symmetry of the circle that the graph is made from. The graph itself has none | [SHORTER.md](SHORTER.md) |
| 6 | One script, one test, one page; of the headers nothing | [patches/INSTALL.md](patches/INSTALL.md) |
| 7 | `examples/17-ramsey-graph` | [patch 2](patches/2-ramsey-shelf.patch) |

## What I corrected on the way

- I expected the fixed 64 open calls to stop the 42-point run. They don't.
- My script first waited for ever for a silent child; its own test showed it.
- B's start names a place (`main`, `s0`) that the second observer refuses before the run. The shelf's start names the entry, and both observers take it.
- The set of edition 4 through my script: 1,301 whole pairs equal, none different; eight fewer than A, explained in [INSTALL.md](patches/INSTALL.md).

Lessons: a word for "no verdict" must not also be used for good pairs, since the one bad case then drowns in it; and before a limit is reported as the program's, look whether it is one's own setting.
New ideas: PROPOSED (1) in every comparer a difference in the common beginning outranks every other verdict (tests/README.md of an edition, `linux-compile.py` does it); (2) a card that hands over a list of files should be tested by importing the compiler from exactly that list, which would have shown the missing file at once (how cards are bound); (3) a search over an object made from a symmetric one with few changes can use the symmetry of the origin (SkeinLab, other Ramsey graphs); (4) five single changes of this graph give further graphs without a five of either kind, a cheap set of positive tests.
