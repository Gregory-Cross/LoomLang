# The run on 42 points

SOURCE throughout, run on 4 processors, 15 GB of memory, gcc 13.3.0, OCaml 4.14.2, base + eight patches. Tool: [tools/pair.py](tools/pair.py). Streams are compared block by block as they run; none was kept.

**It finished, on both sides, and all bytes agree.**

| Start | Observer | Answer | Bytes of each record | Lines | Evaluator | Compiled | Verdict |
|---|---|---|---:|---:|---:|---:|---|
| the graph | ordinary | `ramsey.0(⟨⟩)` | 6,460,543,320 | 2,617,678 | 146 s | 32 s | SAME |
| the shelf's start of the same graph | ordinary | `ramsey.0(⟨⟩)` | 6,460,543,317 | – | 171 s | 44 s | SAME |
| the same | linked-exact | `ramsey.0(⟨⟩)` | 6,471,014,111 | – | 174 s | 44 s | SAME |
| pair 10–31 joined | ordinary | `ramsey.1(3221227264)` = 8, 9, 10, 30, 31 | 1,897,189,764 | 766,028 | 49 s | 11 s | SAME |
| pair 37–38 parted | ordinary | `ramsey.2(425738633216)` = 29, 32, 33, 37, 38 | 6,390,542,907 | 2,592,041 | 152 s | 32 s | SAME |

The length of a record depends on the name of the start, which stands in each line.

Seconds are processor time of that side, single runs, with other work on the machine (the two rows with 171 and 174 s ran at the same time). The pair takes about three minutes. Memory: 17 MB the evaluator, 26 MB the compiled program. Digest of the first record: `8f809671afb88af9b76960c7ad082b232097363c2694fc4ee0263cb988b6d2ea`. Price: 23,089,655 work and 2,194,134 construction.

**So the evaluator had no limit at this graph.** B's 512 MiB were its own setting, a twelfth of what the record needs.

**And the compiled program lacked nothing.** B gave up because `compiler/m2/machine/call_twins.py` was missing. The file is in the repository at the base; it was missing only from the list of files that B was handed.

**A's command couldn't have shown this.** It allows at most 60 seconds and 2 GiB and refuses larger numbers. Tried on this start: `INCOMPLETE` after 60 s and 2.06 GB, equal so far. (It then reports an "early end" of the evaluator, which it had ended itself.).

**I expected trouble that didn't come:** without measured frames a program gets 64 open calls. That is enough here, as most calls stand last and are jumps. With measured frames it has room for 741.

## Does the no name the right points?

[tools/changed.py](tools/changed.py), one compiled image, 23 changed graphs: the five harmless changes, and nine that join and nine that part a pair, spread over the order in which the search meets them. The expected answers were written before ([graph/flips.json](graph/flips.json)). **23 of 23 right** ([results/changed.jsonl](results/changed.jsonl)): the named points are five, different, and all ten pairs are looked up in the changed graph. Of these, 37–38 was also compared with the evaluator; the other 22 are compiled runs alone. 10–31, B's own change, comes on top and was compared.

The first five in rising order is named, red before blue. There can be more: 10–31 makes three.
