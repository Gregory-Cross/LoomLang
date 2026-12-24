# The three starts and the sentence about compiled programs

SOURCE unless marked: run here on Linux, GCC 13.3, OCaml 4.14.1, main with the eight patches.

## 6. Do the three starts see what the set doesn't?

**Yes.** Without a fault the set gives 1,309 match, 6 incomplete, 365 refused, 6 without an image, as B says. With B's four faults at once: the same four numbers, and all three starts differ. Then faults of mine, one at a time, each with the whole set of 843 documents ([results/second-faults.txt](results/second-faults.txt)):

| Start | My second fault | The set | The start |
|---|---|---|---|
| `p03-1001digit` | a column of a product adds at most 64 pairs of words | nothing | sees it, alone of the three |
| `p10-small1` | the number of arguments of a call is kept in four bits | nothing | sees it, alone |
| `p10-small1`, `sort-4-drop` | a ticket keeps its site in one byte | nothing | both see it |
| `sort-4-drop` | after a jump the number of the activation is kept in one byte | nothing | sees it, alone |
| `sort-4-drop` | commits are counted in ten bits | nothing | sees it, alone |

**Three that didn't do:** a printed number whose length is kept in one byte: the set sees it itself (`shl-90`), so the start isn't needed for it. The site of a position kept in one byte, and a wrong place for the parameters from the ninth on at a jump: neither the set nor a start sees them. Whether these two can change a record at all I didn't find out (open).

**Where.** The set is closed: E4's folder must not change. So they belong beside `a4_set.py`: `compiler/m2/development/a4_real.py`, `a4_real.json` and the folder `real` (patch 05). `kept.py` leans on `tools/again.py` of its branch and couldn't go in as it was; mine stands alone, 110 lines, takes 6 s and can run the evaluator on the same starts too. `git` shows no changed byte under `compiler/m2/editions`.

**Who.** PROPOSED: whoever changes the runtime, the emitter or the evaluator runs it, on any Linux with GCC, beside the set. The pinned Windows build of the three is NOT RUN.

**Seen to fail** ([results/plant-real.txt](results/plant-real.txt)): from the tree with B's four faults, five of mine and a block that is never freed: ten of ten FAILED, without a fault PASS.

## 7. The sentence, word by word

B's: "Real programs of edition 4 of Loom have been compiled. On Linux, eight programs wrote on all 60 starts tried exactly the record that the reference evaluator writes, byte for byte. A certificate for a 200-digit prime is checked in about half a second instead of more than a minute."

| Words | Covered? |
|---|---|
| "eight programs", "all 60 starts" | yes, by B's logs: 65 starts, 130 pairs, all the same; without the ninth program (4) and its reader's start (1), 60. I counted the logs and didn't run the 60 again. Of them I ran the three kept starts |
| "exactly the record, byte for byte" | yes, both observers. One of the 120 is a report before entry and no run |
| "a 200-digit prime" | yes, and once more here with a prime of my own: 74,280,299 bytes, the same on both sides ([results/p200.txt](results/p200.txt)) |
| "about half a second", "more than a minute" | true of B's machine. Here 0.67 to 0.85 s and 60 to 70 s, with other jobs beside it. So I write "under a second" and "about a minute" |
| "Real programs" | vague, and it hides a limit: **a program with a definition by rules that may fit no rule can't be compiled yet.** On our shelf these are 07 and 14 ("not supported yet"). The other 13 programs, 26 starts, give the evaluator's record with both observers (new, [results/shelf-compiled.txt](results/shelf-compiled.txt)) |
| "of edition 4" | true. After the freeze it stays true if the frozen bytes are those of this series: `a4_real.py` tells in 6 s |

**Where:** in one place, the row *Compiler* of README.md, whose "It can't be built from a clone" is too strong and is mended with it. Beside it stand: on Linux, a trial, ordinary GCC; a test and no proof; small gain with small numbers; the second for compiling; the programs that can't be compiled; about 60 open calls. Patch 06, needs 05 for its link.
