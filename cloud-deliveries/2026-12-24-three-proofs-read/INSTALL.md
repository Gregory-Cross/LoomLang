# Install

Two ways, with the same files at the end (tree of `reference/lean`: `9a097877a6a7333cc687ba4905455cb18baa3cf2`). `NN.msg` is the message of patch `NN`. For each: `git apply --index PATCH`, then `git commit -F MESSAGE`.

**A. From `main` at `c6ef29ca`, without the long proof of 09 (my lean).** Eleven patches in this order. They take the place of 07 and 08 of the three installs, a/package 09 to 14, and more-pins:
`clean/01` to `clean/06`, `series/02`, `series/03`, `series/04`, `clean/10`, `clean/11`.

**B. On the base of the task** (07 and 08, then 09 to 14, then more-pins): `series/01` to `series/06`. `series/01` replaces the long proof of 09, so the long one stays in the public history for good. `series/04` is program 07; it needs no other proof here, but its `Shelf.lean` lines follow 02 and 03.

Afterwards, in `reference/lean/E3-shelf`: `python3 -B checks/check.py --fresh` (seven programs, 46 files read again by the kernel) and, after a `lake build`, `python3 -B checks/check.py --faults` (38 of 38 noticed).

**The public sentences**, each only if the owner says yes. Patches 15 and 19 are those of the two last readings.

| Sentence | Patch | If 15 or 19 is in |
|---|---|---|
| shelf's page, 11 and 13 | `public/shelf` | `shelf-after-15` |
| page of 13 | `public/page-13` | the same |
| page of 11 | `public/page-11` | the same |
| front page, 13 | `public/front-13` | `front-13-after-19` |
| front page, 11 | `public/front-11`; after front-13: `front-11-after-13` | `front-11-after-19`; after 13 too: `front-11-after-19-and-13` |

SOURCE: every combination in the table was applied. NOT RUN: Windows.

SOURCE: `main` moved to `b8747bab` during this work. The eleven patches of way A and the five sentences apply there too, with the same tree of `reference/lean`; no Lean build was run there.
