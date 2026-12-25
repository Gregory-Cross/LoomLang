# What was run

On Linux, 2026-12-25 UTC. The evaluator is `reference/ocaml` of e4a12b5d, built by `linux-quickstart.py` with OCaml 4.14.1. Lean 4.34.0 built `e4run`. Compiled programs come from `linux-compile.py` with gcc, production mode, one build for each start.

## Before any change

| Check | Result |
|---|---|
| frozen set of edition 4, all 895 | 1,790 of 1,790 runs match |
| the 120 starts of `e4-gaps.patch` | 240 of 240 |
| `a4_texts.py` | 128 of 128 |
| frozen set of edition 3 / `e3_gaps.py` / `contrib/second-set` | PASS / nothing failed / 140 of 140 |

## The nine rules, broken one at a time

`plant.py` puts each breach into a copy of the evaluator. A dash: all runs match, so the breach passes unseen. The frozen set of edition 4, `contrib/second-set` and `e3_gaps.py` saw none of the 13.

| Rule | Breach | Frozen set of edition 3 | The 120 starts | The joined set, 128 |
|---|---|---|---|---|
| 1 a built-in choice declared again has no count (S1) | `redeclared-keeps-count` | sees it | – | **built-in-declared-again** |
| 2 the count belongs to a case (S3) | `count-is-no-content` | sees it | same-case-other-count | **two-counts**, same-case-other-count |
| 3 100,000 visits, a number is one (S4) | `no-bound-of-visits` | sees it | 100001-visits | **long-walk**, 100001-visits |
| | `number-is-no-visit` | sees it | 100001-visits | **long-walk**, 100001-visits |
| 4 a value inside a used one is used | `empty-tuple-inside-unused` | sees it | empty-tuple-two-deep, empty-tuple-in-a-used-none | the same two |
| | `none-inside-unused` | – | – | *none-used-only-inside* |
| 5 a bare none from a chosen body | `outer-analysis-gives-origin` | – | bare-none-of-an-inner-analysis | the same, *bare-none-from-a-chosen-body* |
| | `outer-subject-pays` | – | – | *bare-none-from-a-chosen-body* |
| 6 `argument_origin` at a variable inside a bare none | `origin-at-depth-0-only` | sees it | bare-none-inside-a-pattern | the same |
| 7 an unmatched call cuts no analysis | `unmatched-cuts-subjects` | sees it | unmatched-in-a-subject | the same |
| 8 position is the written place | `position-after-sorting` | sees it | – | *branches-in-another-order* |
| | `position-after-sorting-in-report` | – | – | *branch-too-high-in-another-order* |
| 9 one faulty site at both places of a `prim` | `both-places-two-grounds` | sees it | – | *one-faulty-site-at-both-places* |

**Bold**: nnevess's starts. *Italic*: new here. So nnevess is right for all nine: neither the frozen set of edition 4 nor the second set sees them. The frozen set of edition 3 sees eight of them at least in part, but only in a program that also runs edition 3. Three breaches went unseen by everything there was: `none-inside-unused`, `outer-subject-pays` and `position-after-sorting-in-report`.

A coarser breach of rule 8, the number itself as position, is seen by the frozen set of edition 4 (6 starts in lines, 3 in reports).

**P1.** With `expected` and `observed` swapped, `report-head-arity` of edition 4's set fails, and so do `report-head-arity` and `report-a-head-that-is-too-short` of edition 3's.

## The joined set: who agrees

| Beside the evaluator, 128 starts, both observers | Result |
|---|---|
| the page's second evaluator, `ev.py` of the branch set-guards-page | every byte and exit of all 256 runs: its streams are the stored ones, and `e4_gaps.py` holds the evaluator against them |
| the Lean text (`hold.py … lean`) | 256 of 256 answers: 138 refused, 21 reports, 7 with several grounds, 90 runs |
| compiled programs on Linux (`hold.py … compiled`) | 107 records the same and 145 refusals (61 by the image, 84 by the compiler). The other 4 runs are two starts that the set names: one meets the limit "quote capacity", one has no image |

**What Lean doesn't show:** members of the lines that aren't events, positions in a report, and which payment stands beside a bare none. So for `branch-too-high-in-another-order`, `branches-in-another-order` and `bare-none-from-a-chosen-body` Lean confirms the course, the price and the end, but not the member that the start is there for. There the evaluator and `ev.py` agree, and compiled programs give the same bytes.

`hold.py` was seen to fail: with the evaluator of `redeclared-keeps-count`, and with a wrong digest in the set.

## The input of an image, tried on `image-input.json`

| Input | Exit | Lines | Standard error |
|---|---|---|---|
| the offer | 0 | the evaluator's 3 | nothing |
| the start document itself and LF | 2 | 0 | `refused: invalid M1-offer-1 envelope` |
| the offer without LF, with two LFs, with a blank after the LF, with an LF inside; nothing at all | 2 | 0 | `m1 child: expected one nonempty JSON frame followed by LF and EOF` |
| the offer with a blank or a CR before the LF | 0 | the same 3 | nothing |

`no-such-binder.json`, `byte.json` and `top-value.json` get no image: the compiler refuses. `dangling-handle.json` and `two-grounds.json` are refused by the image, and the starts with one ground get their report from it.

## The patched tree

`e4_gaps.py`: 128 starts, 256 runs, nothing failed. `run.py --check`: whole, 895. `a4_page.py`: 18 rows, 80 twins, nothing failed. `pins.py` and `quotes.py` of `reference/lean/E4`: no fault. `pins_linux.py` of the branch behind-list: 0 unknown, 0 wrong; with a planted digest in `e4_gaps.py` it says 1 unknown.

**NOT RUN:** Windows, the pinned OCaml and gcc, `check_pins.py` itself, `e4_gaps.py` with a folder (it needs the pinned gcc), development mode of the compiled programs, the contributor's programs.
