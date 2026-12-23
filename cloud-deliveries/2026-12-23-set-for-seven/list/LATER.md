# What came to the list later

INFERENCE. LIST.md is frozen. This page says what `../tools/show.py` made of it, after the pieces were opened.

- **684 keys in place of 180 lines** (623 when the first small set was chosen). The script writes out each member of a line: `P.*.w` became one key for "paid at w = W" and one for "refused at W = w−1", for each row.
- **Five lines have no key of their own**, since every start with that ending shows them: `K.route`, `N.none` (in `K.*`), `P.*.parts` (every Quote), `H.nothing-paid` (every refusal), `R.wrong` (every wrong kind).
- **`P.headers` needs two events, not one**: equal widths, other digits, the same w. `all-mul` holds 2·2 and 3·3.
- **New keys** that LIST.md hadn't thought of:

| Key | What it is | Seen first in |
|---|---|---|
| `B.report.*` | a grant without C, an unknown handle, the three false selections, with one of the seven in the program | – |
| `K.none.pool`, `K.none.installed` | both names of none, one key each | seven-in-todays-evaluator |
| `N.zero.*` | a computed zero from each of the seven | dot/0429 |
| `R.shl.*`, `S.near.R1` | the zero test and the least R apart | dot/0429 |
| `D.exact.fell-together` | an interval whose images all fall to 0 | – |
| `G.amount.*` | amounts beside 32 and 64 | review-of-seven |
| `Z.image0.exact`, `Z.image0.one-more` | the image of an end is exactly 0, or would be 1 | – |
| `S.sharp.*`, `D.expression.operands.*`, `.C-spent.*`, `.visit.*`, `E.pending.two.*`, `O.div-odd`, `G.wide.carry.256`, `B.screen.initializer`, `B.unknown.div` | places where the first key was too coarse: 1 ÷ 1 shows "S for b = 1", but the next best rule gives the same S there | the planted faults |
| `B.report.*` for each ground of table E3-d, `B.two-grounds` | one start for each, since a compiled program went wrong in just these | the compiled side |

- **Eight more documents came from the hold-out faults** (`../faults/holdout/`). They have no keys of their own: two are new, `mul-6-1-w-C1` and `shl-5-1-w-C5`, and six moved from the large set into the small one.
