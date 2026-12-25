# 4. The join

SOURCE, proved in Lean, no gap, Lean's three axioms at most. In `reference/lean/E4/LoomE4` after [patch 20](series/20-file-to-program.patch).

## For every file

`Written.lean` (182 lines) says what a document says **without the reader**: no order of work, no state, no bound, no error. "The site o has `["get", a, b]`, a says a′, b says b′: then o says get(a′, b′)." `FileSays bytes s`: these bytes write this start; a *start* is the program, the input, the allowance and the planned interruption.

| Theorem | In words |
|---|---|
| `read_iff`, `file_iff` | the reader of letters reads the tree t **exactly if** the text writes t: right, and nothing is refused that is written by the rules |
| `right` | **whatever start the reader hands over, without a ground against it, is one that the file says** |
| `one` | **no file says two starts** |
| `exactly` | so: if the reader takes a file, then what the file says is that start, and no other |
| `run_of_file` | so a run of the file is a run of what the file says |
| `Reorder.same_runs` | the order in which the definitions stand doesn't matter to a run ([06-ctext.md](06-ctext.md)) |

**Not proved: that every file which says a start is taken.** For letters it is (`read_iff`), above them it isn't. A refusal may therefore be wrong; the user sees it, and nothing false is claimed. The reader refuses in some sixty places for reasons that the rules don't list: a site that nothing reaches, a ring in the pool, a member that nobody knows.

**What the reader passes over in silence**, tried in [07](07-two-readers.md): definitions that nobody calls, labels of the pool that nobody uses (even a case of an undeclared choice), unused choices, the labels `batch`, `build` and so on, the selection (for the ordinary observer).

## For one file: why evaluation failed, and the way round

**Why.** Three reasons, and only the third is one of size:

1. the comparison `==` of trees is hidden from Lean's kernel ([02-pieces.md](02-pieces.md)): `null == null` has no value;
2. `String.contains`, asked for the dot in a name, searches by a recursion that the kernel can't follow;
3. strings are bytes, checked for UTF-8. The outside model ran out of 8 GB on 758 bytes; mine, with 1 and 2 cured, out of 12 GB.

**The cure for 1 and 2** is in the patch: a comparison written out, with a proof that it is equality, and `x.toList.contains`. The reader answers as before on every document tried.

**The way round 3 is the one that the card guessed**, a certificate that a small tool writes and the kernel checks in parts. The tool (`coded_file`, `CodedFile.lean`) writes the document as a tree with *numbers* for names, and the file as one number of 238,000 binary digits. The kernel is slow with strings and very fast with numbers. It computes, each as a theorem of its own:

- the file's number from the tree;
- that the tree is well formed;
- the program from the tree, by the rules as functions (`CodedRules.lean`), once for each program;
- the input and the allowance.

`file_said` turns this into `FileSays`. Nothing that the tool does is believed, but that the bytes in the theorem are those on the disk; the check compares them again.

**And the reader itself runs in the kernel after all**, on this tree (`admits`, `CodedRead.lean`): the kernel then shows that the file is taken.

| Seconds in the kernel | 01, 758 bytes | 08, 29,726 | 13, 42,832 | 10, 48,510 |
|---|---|---|---|---|
| the whole Lean file, with both theorems of [05](05-shelf.md) | 1.7 | 14.5 | 15.6 | 53 |
| the reader itself | 0.7 | 44 | NOT RUN | NOT RUN |

Time goes with the square of the longest definition: 657 sites in program 10, 177 in 08.

**Limits.** The tool takes files as `run.py` writes them: no space outside strings, ASCII, no planned interruption. The rules and the theorems above have none of these limits.
