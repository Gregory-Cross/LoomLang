# BOUND.md, step by step

**Verdict.** The claim can be saved, but not by the proof as written: step 2 has an error, and step 1 leans on names and counters that fit in one word. **The sentence that today's evaluator "shows no breach" is false: it breaks the bound.** The repair is one line.

## Today's evaluator grows without end

SOURCE, run here (`leak.txt`). A loop with a constant amount alive (about 50 to 70 cells), record thrown away:

| Turns | now | with `patches/3-ledger.patch` |
|---:|---:|---:|
| 10 | 7,660 KB | 7,668 KB |
| 5,000 | 22,532 KB | 8,264 KB |
| 10,000 | 38,284 KB | 8,128 KB |
| 20,000 | 68,172 KB | 8,328 KB |

Edition 3's evaluator without any patch does the same (68,148 KB). So the limit's patches didn't cause it.
Cause: `core.ml`, `Core.commit`, line 210. `reversed_entries` keeps one entry for each committed event, to the end of the run. Under the profiles from edition 3 on, nobody reads more than the last one. I measured 112 words for each turn there, and nothing else that grew.
With the patch 1,170 drawn runs and the 13 suites keep their bytes. The author couldn't see this: that measuring had a floor of 13 MB, and BOUND.md says so honestly. It needs new pins for `core.ml`; those are NOT made.

## The steps

| Step | What it assumes about the evaluator | Does the page demand it? | Holds? |
|---|---|---|---|
| 1 values | counted owners, release at once without storage, one digit of a value in at most a words | no, and it needn't | yes, with "at once" read as "before the next forming": `program.ml` clears dead values at the next Stage. The name `["formed",k]` and the counters of owners grow with log k; one word each is an assumption that should be named |
| 2 waiting calls | "the place of the call fixes what remains, but for **one bit** where an operand is shared" | no | **wrong as written.** With n shared operations inside each other a call can be in 2^n situations, so it needs n bits, and n isn't bounded by a. **Repair:** put the mark on the waiting first result, not on the call. Each second run has such a result, it is a place, and it is charged. A first run needs no mark, since its lack says it |
| 3 running call | at most F(d) places | yes, by the text | yes. This is the b(P) of CALL-RULE.md: 200 names at L = 1 |
| 4 one event | the size of a result is found without storing the result | no | yes for the prices of E4: T is 8p or a buffer of b+1 digits. Run here: x·x with 3,000 digits, refused by L = 5, takes 6.6 MB, a plain `x` 5.3 MB. The page should *demand* it: "nothing is formed before the check" is there, "nothing of its size is stored" isn't |
| 5 one line | a line names operands and waiting things | yes, by E3-e | yes. The *whole record* is not bounded by L: 1,000 waiting calls write 1.5 GB, 330 KB a line. The claim is about storage while lines are sent off, and should say so |
| 6 the list | equal contents found by a table | the list yes, the table no | yes. Everything in it is alive or of the start |

It also assumes that each finished line is sent and forgotten. E3 doesn't demand that.

## What the bound is worth

SOURCE, run here (`shelf.txt`, `memory.txt`; with the ledger patch).

| | Cells at the peak | Memory |
|---|---:|---:|
| the 26 starts of examples/ | 3 to 185 | 5 to 10 MB (first input of each), nearly all of it the bare process |
| their start cells I | 2 to 173 | |
| their b(P) | 4 to 53 | |
| list of 300 / 3,000 pairs | 3,095 / 40,911 | 8.8 / 22.0 MB: about 0.36 KB a cell |
| waiting 10 / 600 deep | 61 / 6,783 | 8.0 / 19.2 MB: about 1.7 KB a cell |

- For every program on the shelf L, I and b(P) are of the same size, and their share of the memory is lost in the 5 MB of the process. There the bound says nothing useful in bytes.
- It becomes worth something from some thousand cells on. With L = 10^6 the slopes above give 0.4 to 1.7 GB. That is a real promise, and none exists today. The factor belongs to this build and must not go into the page.
- What L is good for on the shelf is another thing: it shows that waiting names, not values, are the peak (prime-proof-tree: 11 cells of values, 102 of calls).

NOT RUN: the author's part on compiled programs. I read it and take nothing from it.
