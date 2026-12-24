# What became of last-reader's findings

Its report came at `e59917c`, while I worked. **My list stands on its series, not on the older one that the task names**: it says itself that it takes the older one's place, and it is right. Nobody but its author had read it; a subagent did here ([report](reading/last-reader.md)), and I ran the first finding again myself.

| last-reader | What I did |
|---|---|
| series 01 to 12 | taken as they are. "Byte for byte unchanged" is true for eleven; its 01 lacks the last change of after-the-freeze, one digest, which its 13 brings |
| series 13, axioms from outside | taken. **It wasn't enough: 1 = 2 still passed**, next section. Mended in `series/17` |
| series 14, program 20 | taken. The statements say what the pages say. Nothing in the repository compares the 42 rows in Lean with the start on the shelf; the subagent did, they are the same |
| series 15, lists of theorems | taken, two items for 21 and 22 added |
| series 16, four checks | taken. The check of the pages ignored what stands behind `#` in a link, on which its own letter j rests: `series/18` |
| owner a, c to i | taken. In i one more sentence, from second-lines |
| owner b | taken, mended. **With b and without h the shelf's own `run.py all` broke off** after 40 lines: one input of program 18 allowed more than `run.py` takes. It allows a tenth now, which is plenty |
| owner j | taken, mended: on page 09 "proved for every input" is true only for inputs of the right form |
| `apply.py` | taken as the base of mine. "The commits carry …" could name another address than the commits did, if git has an author address of its own. It asks git now |
| "whoever changes the check scripts, the audit or the pages must fit it to this series" | done, for both deliveries |
| its open points 3, 4, 7, 8, 10 | stand as they are. 6 too: without b the shelf's page keeps a false sentence |

## The hole in the check of the proofs

Two theorems, a and b, each false, stand in two files each: once with a hole (`sorryAx`), once proved by the other. Of two theorems with one name Lean keeps one. So laid together a rests on b and b on a, the hole shows nowhere, and 1 = 2 is proved. The check asked each file whether it *has* an axiom, not whether a proof *names* one.

| Planted, whole check 3 | as delivered by last-reader | with `series/17` |
|---|---|---|
| in `E3` | **passes**, 0 noticed of 1 | stopped, 1 noticed of 1 |
| in `E4` | **passes**, 0 noticed of 1 | stopped, 1 noticed of 1 |

**Is a published theorem in doubt? No.** The mended search reads every file of all four folders and finds nothing: all of them pass from nothing. **Why it is enough now** (INFERENCE): if no file has an axiom of its own, no proof in any file names one beyond Lean's three, and the kernel has read each file on top of those before it, then each theorem rests on theorems of earlier files, and at the bottom on Lean. What stays open is what last-reader's page says: a proof file can run any code while it is built.
