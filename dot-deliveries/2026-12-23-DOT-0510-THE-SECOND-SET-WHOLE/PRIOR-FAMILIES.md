# Prior actual family ledger (not fresh source replay)
SOURCE 0487 REPORT and COMBINED-RESULTS: 120/120 threshold variants previously detected by one packed exact-wire supplemental document; retained in merged prior-wire list, not rerun. Its full wire record is over 10 MB, so it uses an explicitly separate streaming 16 MiB cap. 0492 and 0497 actual results, below. New docs' model-only coverage does not count as replay of these OCaml variants.

| 0497 tested survivor relative to its own supplement | Across prior sets / proposed smallest trigger |
|---|---|
| F04 | Already noticed by 0492: get-12-2^80; its exact-wire file retained. |
| F06 | Case formation with one payload of width 67 (2^66); compare case request h(v)+2 versus +3; feasible within one formed case. NOT RUN. |
| F07 | length on natural 2^66 (width 67): correct wrong-kind none, [68,0]. NOT RUN. |
| F08 | add 2^66 to itself (same local obtained twice) gives 2^67, width 68; trigger carry for m>66. NOT RUN old image. |
| F10 | sub(0,2^66) must truncate to zero; underflow at width 67. NOT RUN old image. |
| F11 | compare(0,2^66) uses unequal width and less, width 67. NOT RUN old image. |
| F12 | equal-width compare, width 67, only bit zero different: 2^66+1 vs 2^66. New compare-80 is similar; old selector NOT RUN. |
| F15 | add widths 67 and 1 with W=0 when quote reached; non-singleton S={67,68}; old fault removes upper. NOT RUN; model doesn't emit S. |
| F20 | 5-argument ruled call, first four variable patterns, last wrong constructor; second rule all variables. Wrong mutation bypasses last pattern; correct second body. NOT RUN; model doesn't support heads. |
| F22 | constructor nested beyond 6, at next child a tag mismatch; first rule incorrect acceptance vs fallback. NOT RUN; model doesn't support heads. |

All numeric thresholds above are minimum trigger widths relative to the specified source predicate where clear, not globally minimal documents. 22 0497 families never built/run remain NOT RUN, not survivors; exact prior reports remain in input manifests. 0487 reader hypotheses outside actual six measured variants are not counted as tested. IR06 was subsequently run by 0492 and noticed. For the unsuccessful actual reader variants, prior reader starts already prescribe a one-operation separating case (IR01 add 0+1 with unfunded work and construction left 1; IR02 sub 3−1 unfunded work and C=1; IR04 both deficits with paired event; IR07 get with index width exactly arity width). These may need private witness comparisons rather than public values; full E3 shape/deficit/hold reproduction not available in this card, so those specific old selectors NOT RUN rather than claiming closure.
