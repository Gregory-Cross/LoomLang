# Which patch, from where, and what it meets

SOURCE unless marked. The base has main `8ba9ad83`, the eight patches of last-lines-four, the eleven of way A of three-proofs-read, `words` of proofs-go and `e3/01` to `e3/05` of proofs-joined: 25 patches. All applied, with the tree names that their authors printed.

## Before: 38 patches from seven deliveries

| Delivery | Patch | Needs | Touches | Meets | Now in |
|---|---|---|---|---|---|
| guard-and-writer | `E3-guard`, `E3-sentence` | `e3/05`, without `e3/06` | `reference/lean/E3`, `E3-shelf/checks` and README | takes the place of `e3/06`; drawer 1, first-five `e3/1` | series 01 |
| drawer-and-guard | `1-guard-E3` | `E3-guard` | `Fingerprint.lean`, `E3-shelf` check and README | the same | 01 |
| proofs-joined | `e4/01` to `e4/04` | the eight, `e3/03` | new folder `reference/lean/E4-shelf` | – | 02 |
| proofs-joined | `e4/05`, `e4/06` | the above | `E4-shelf` check, audit, README; `E4/THEOREMS.md` | **one-shelf 12, `E4-guard`, drawer 2, first-five `e4/1`: the same three files** | 07 |
| one-shelf | 01 to 06 | `e4/04` | `E4-shelf`, one line each in `Shelf4.lean` | each other, in order | 03 to 06 |
| one-shelf | 07 to 11 | each other | `examples/`, its page, catalogue, digest in `run.py` | **ramsey 2 (number 17 twice, catalogue, digest)**; freeze-day 03 | owner b |
| one-shelf | 12 | 01 to 06 | `E4-shelf` check, audit, README | **clashes with `E4-guard`** | 07 |
| guard-and-writer | `E4-guard`, `E4-sentence` | `e4/05` | the same three, `fingerprints.txt`, `E4/THEOREMS.md` | **clashes with one-shelf 12** | 07 |
| drawer-and-guard | `2-guard-E4` | `E4-guard` | the same | the same | 07 |
| guard-and-writer | writer 1 to 3 | the eight | `compiler/m2/machine/LAYOUT.md`, three files in `development`, `compiler/README.md` | nothing | 08 |
| freeze-day-pages | `05-kept-real` | the eight | five new files in `development` | nothing | 09 |
| ramsey-compiled | `1-linux-compile` | the eight | two new scripts; the page `COMPILE.md`, `RUN.md`, `check_pages.py` | **a-page and freeze-day 04: one line of `check_pages.py`** | 10; the page in owner g |
| first-five | `e3/1`, `e4/2` | the guard, one-shelf | `E3-shelf`, `E4-shelf`: 01 to 05 | 07 | 12 |
| first-five | `e4/1` | one-shelf 12 | the same three files | does what 07 does, so it isn't needed | – |
| first-five | `e3/2-page` | `e3/1` | `PROVED.md`, `PROVE.md`, page 01 | nothing | owner i |
| first-hour | `01-two-editions` | the freeze (a link to FREEZE.md) | README.md, seven pages, page 15 | freeze-day 03, 06 | owner a |
| freeze-day-pages | `03-mend-pages` | first-hour 01 | README.md, five pages | **one-shelf 11 and `b-front-page`: one row of the shelf** | owner a |
| freeze-day-pages | `04-your-own-page` | – | README.md, WRITE.md, new page, `check_pages.py` | **that one line** | owner d |
| freeze-day-pages | `06-compiled-words` | 03, 05 | one row of README.md | **first-hour 01, the row beside it** | owner g |
| ramsey-compiled | `2-ramsey-shelf` | – | `examples/` | **one-shelf 07 to 11** | owner b, as number 20 |
| one-shelf | `a-page`, `b-front-page`, `c-larger-grants` | one-shelf 11 | new page; the shelf's page; `run.py`, page 16 | **that line; freeze-day 03** | owner f, c, h |
| drawer-and-guard | `3-page` | – | WRITE.md, `check_pages.py` | nothing | owner e |

Bold is what didn't fit when it was tried. Now nothing does: every allowed choice of the owner's patches, 288 of them, applies in the order of the letters.

## After: twelve patches, and nine for the owner

| Series | In it |
|---|---|
| 01-guard-of-the-proofs | the guard for edition 3 in its final form, with the gap closed ([02-GAP.md](02-GAP.md)) |
| 02 to 06 | the proofs: 08, 10, 13 · 16 · 17 · 18 · 19 |
| 07-check-of-edition-4 | the guard for edition 4 once, for all seven programs; list and README |
| 08-second-writer | the page on the layout, the writer, its test |
| 09-kept-starts | three real programs as a test of the compiled path |
| 10-compile-on-linux | the script and its test, without a page |
| 11-check-of-the-pages | `check_pages.py` takes pages that the owner may leave out |
| 12-proofs-01-to-05 | from first-five, whose report came while I worked; its last change touches only `e4/1`, which 07 replaces |

| Owner | Needs | Visitors see |
|---|---|---|
| a-two-editions | – | that there are two editions, on eleven pages |
| b-five-programs | – | programs 16 to 20 and two more forms of 10, with their pages |
| c-shelf-by-interest | b | the shelf ordered by interest |
| d-your-own-solution | – | a page to check a walk of one's own |
| e-two-comparisons | – | a passage in WRITE.md |
| f-what-edition-4-is-for | b | a page |
| g-compiling-for-visitors | – | a page, and a row of README.md |
| h-larger-grants | b | larger allowances, a prime of 100 digits |
| i-what-a-proof-is | series 12 | a page |

**What I decided.** *"Every page that a visitor sees"* is the owner's, and each new program comes with its page, so the five programs are the owner's too (b). Without them their files stand in `reference/lean/E4-shelf/data` alone; the check then names them and compares them with the theorems. With b it also compares the bytes with the shelf's.
