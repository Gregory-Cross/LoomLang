# Together with file-to-program

Written 2026-12-25T02:01:28Z. SOURCE, proved or run here, unless marked. Its report at 7b6ec452; its patch 20 and patch 17 of algebra-read, only their Lean files, on main e2c7b8b8: they apply and build.

**Do the two theorems meet without a gap? For one document yes, proved here. For every document they meet in one premise, which nobody computes yet.**

[lean/FromFile.lean](lean/FromFile.lean), 67 lines, three theorems, no axiom beyond Lean's three:

| | |
|---|---|
| `joined` | for **every** document and every accepted text: if the image is given what the document says (`same`), then exit 0 means a report, or a last line that closes a run whose record is that of **the one run that these bytes have** |
| `joined_reordered` | the same if the document has its definitions in another order than the text. Then only a failure names a definition by another number |
| `Doc.joined` | for the shelf's first program nothing stands between: 579 bytes, accepted text, whole start, with every observer and selection. The kernel does it all |

Its own `Doc.right` (patch 22) spoke of `taken`, a word without a meaning for the user. `Doc.joined` has exit and last line in its place, and the document's allowance and handle.

**Planted faults:** another input, another allowance, no `same`: three of three noticed ([trial/logs/weaker.txt](trial/logs/weaker.txt)).

## The joined sentence

> For a start document that edition 4's reader takes, and a C text that the checking program accepts for the program in it: if the text runs on the start that the document describes, and ends with exit 0 and a last line of the kind `public-projection`, then its record is that of the one run that the language gives these bytes. Supposed: the 29 things about the C compiler and the runtime. For the shelf's first program this is a theorem from the bytes on.

## What is left between them

| | How much |
|---|---|
| `same` for every document: that `textcheck4`'s reader (`writtenOf`, then `Written.source`) gives the program that `FileSays` gives, up to `π` | as they say: some 250 lines of proof; or 20 lines that compare the two programs and refuse, without a proof. PROPOSED: the second, now |
| that the bytes given to the image describe the document's start | a Python program and a reader in C. No theorem of either side speaks of them. Tried: 98 odd starts and 20,000 random ones |
| the digest: `belongs` compares it with a record made by `writtenOf`, the same unproved reader | falls with the first line |

NOT RUN: `Doc.joined` for a second document; its patches 18, 19, 21; the pages and checks of its patch 20, which don't fit today's main as text.
