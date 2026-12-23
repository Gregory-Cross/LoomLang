# The account of memory

Two witnesses: reading (SOURCE, line numbers after all three patches) and counting (INFERENCE, `checks/account.py`).

## What is reserved, and when

| What | When | Who owns it | Given back |
|---|---|---|---|
| The grant as two numbers, `run.work` and `run.construction` | after the catalogue, before the entry | the run | `close_run`, on every way out |
| The standing zero, only if the program has a `divmod` and the pool has no block of zero | with the pool's constants | the pool, one owner | `close_run`, with the pool |
| Ranges of digits | never: at most three for each pass, inside the event on the stack | – | – |
| The line of a possible stop | under the work hold (sized rows) or after PairCheck, before any block | the run (`fallback`), reused | `close_run` |
| The buffer of a division, as many words as the divisor | a ≥ b only, after WorkCheck | `reckon` alone; `stage` borrows it | one `free` in `reckon`, right after `stage`, whatever `stage` answers |
| A result: one block and its words | under the full hold | the event (`e.box`), private | see below |
| A division's quotient, remainder and pair | under the full hold, all three before the first digit | the event (`e.part[0]`, `e.part[1]`, `e.box`), private | see below |

## Who frees the private blocks

| The event ends with | What happens |
|---|---|
| Commit | `commit` makes the box live, with the result's cell as its owner, then the parts. It empties `e.part`. The pair's slots become the owners of the parts. From here the usual releases count |
| Refusal for work or construction | no block exists yet. The buffer goes back in `reckon` |
| Stop at `before-quote` or `hold` | no block exists yet. The buffer goes back in `reckon` |
| No room for a block, or for the paid record | state HOST: `discard` for the box, `discard_parts` for the parts, then the line that was ready |
| A fault or a limit | `cancel:` does the same two |

A pair borrows its slots until the commit. So discarding it touches neither the dividend nor the standing zero, and discarding it twice is not possible: both places empty the pointers or see that the block has an owner.

## Counting

Each image was linked again with four counting wrappers around `calloc`, `malloc`, `realloc` and `free` (`checks/counted.c`). The 265 stored starts that the writer takes, both build modes, both observers, and the same starts with two kinds of refused offer: **3,180 runs, none kept a block.** They have results, refusals at PairCheck, WorkCheck and ConstructionCheck, stops at each boundary, reports and refused starts; 112 of them reached a division with a ≥ b ([results/account.txt](results/account.txt)). In the campaign the image's own count of blocks and owners closed in all 72,060 runs.

**NOT RUN.** Any failure of memory: no block and no buffer was ever missing. A fault planted in the freeing itself, so this counter has not been seen to fail. A memory checker.
