# What a compiled program can't do that the evaluator can, after the patch

Edition 3, on main with the patch. SOURCE unless marked: measured here on Linux (`tools/limits.py`, `results/set.txt`) or read at the place named. What both sides refuse isn't listed (more than 100,000 entries of the input, a start of over 8,000,000 bytes).

| # | What | Number | What happens |
|---|---|---|---|
| 1 | **Calls that wait** (as an operand, an argument, a let's initializer or a subject) | 64 frames, the entry's among them. `n + f(n-1)` runs up to n = 62 | A stop with `"cause":"stack guard"` and **exit 0**. With the seven patches the number is computed for each program: 64 to 2,039 for 120 drawn ones, 1,053 in the middle |
| 2 | **Definitions by rules without a head of variables only** | 12 of the 434 documents of the set | No image: "not supported yet" |
| 3 | **A definition with a very large frame** | under 4,000 bytes. The widest tuple of plain reads has 157 entries | The build refuses it (`PROBE_BOUNDARY`). Measured with mingw 13 at -O0; the pinned compiler: NOT RUN. **New with the patch:** each caller of a group has an array for the group's widest call, 24 bytes a place. So a caller that is already near the limit can be refused, seen with an entry of 85 reads and a group with 75 parameters. In the other direction one definition of that program needs half as much as before |
| 4 | **One line of the record** | 4,000,000 bytes | Exit 3, "record bytes". NOT RUN here |
| 5 | **Account** | the sum paid must stay below 2^64 | Ends with "account capacity". NOT RUN here |
| 6 | **Shared operands inside each other** | 100,000 copies, and the frame of point 3 much earlier: six levels pass, seven don't (`shared.py`, line 9) | No image. NOT RUN here |
| 7 | **The number of an alternative** in a written case | a machine word | No image, or for a case of the pool a stop before the run. NOT RUN here |
| 8 | **Record through the launcher** | 8,000,000 bytes, 12 s | A limit of the tool, not of the image (WALLS.md of long-runs) |

**Gone from the list:** calls in last place between definitions, in any number. What is left of them is one fixed frame for each run: an entry that ends with a call stays under it, as today.

**What stays true of the evaluator:** its own memory grows with such loops, since it keeps the holders of every caller until the value is back (DESIGN.md, part 1). At 3,000 turns it had 14 to 47 MB, the compiled program 1.9.
