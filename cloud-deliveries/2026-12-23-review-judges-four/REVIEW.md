# What was read, function by function

SOURCE unless marked. Lines are those of the tree with all patches (`order/1`, `patches/2`-`7`, `last/1`, `order/2`, `order/3` on main `875e89ad` with the `06-*` patches). Tree `8ef4d8d2`.

## Evaluator (`reference/ocaml/src/program.ml`)

| Function | Read for | Result |
|---|---|---|
| `e4`, `e3_rules`, `e3`, `rows`, `node`, `decode` | does an older profile gain anything? | No. The seven words are guarded by `e4_mode`. Three places that asked for `a3b-pair` by name now ask `e3_rules`; none is left over (searched) |
| `grounds`, `manifest`, producers' cells | a4 as a3b | right; planting the old test in `manifest` fails 484 documents |
| `B8.price` | price from headers | right for a4. **For b8-pair wrong since `order/2`**: finding 1 |
| `B8.scheduled_division`, `kept_division` | division without restoring, contiguous reads, b = 1 | right; results held against Python's `divmod` in 2,000 starts |
| `Ranges.note`, `json` | ranges come from the reads | right. A read inside a known range is passed over in silence, as the page allows. The `failwith` can't be reached by the passes that exist (INFERENCE) |
| `Widths.short`, `image`, `sole`, `least`, `greatest` | D of a certified stop; no power formed for nothing | right. 2^power is formed only if `power` < bits(minus), so it is no longer than C |
| `Bits.quote` | certificate before 2^b; the far shift before `1 lsl` | right: b < bits(W)+2 where `two_to b` is formed, b <= bits(a) where `1 lsl` is |
| `Bits.measure`, `amount`, `Product.measure` | reads only through `Core.bit`, under the hold | right |
| `Bits.grown` and its three callers | order against refusal and stops | right: after refusals, after stops before the quote and at hold, before one at commit (`checks/limits.py`). A division by zero and `shl.zero` never ask. **Only `shl` is tested**: finding 5 |
| `Divide`, `embody`, `prepare_owners`, `finish_owners` | three bodies for one payment | keys -(2c) and -(2c+1) don't meet, c being the ordinal of the Commit. Memory stays at 13.7 MB for 500, 2,000 and 8,000 rounds; the control that keeps the pairs grows |
| `width_evidence` | one form for all sized rows | the same bytes as before for E3 (1,804 older runs) |
| `finish_binary` | paired and sized rows, standing zero, three names | right. The zero of <0,x> is stored once, also without a zero in the pool |
| `run_arithmetic` | the rows of `add`, `sub`, `mul`, shifts and bits in one | right. The quote sees W only for `shl`. The branch for 0 stands after that for wrong kinds, so 0 shifted by a tuple is a wrong kind |

**Price before work.** With two operands of 30,000 digits and W far below the price each of the seven ends as fast as a start that only reads them, 0.41 s; a product would take 9·10^8 steps (`results/unpaid.txt`).

**What the probe doesn't report (may).** For b8 a step `b8-divisor-identity` tells how a divisor was classified. For a4 the zero mark of a divisor and of the left operand of `shl` is asked by `B8.is_zero` without a step. The line of the record shows the class of a divisor, so nothing is hidden there; for `shl` it shows only the row.

## Judges and gate

| Function | Result |
|---|---|
| `a1_compare.resource_name`, `diagnostic` | right. One of five names of a limit is tested: finding 5 |
| `a1_compare.broke_off` | exit 2 right. Exit 0 with the program's own stop cut inside its line: "difference", the page says no answer (finding 3) |
| `a1_compare.violation` | findings 2 and 3 |
| `stream_compare.Names.divided` | right: counts by what was paid, so it finds a fault that both programs share |
| `stream_compare.refused` | any byte on standard error counts as a word, also one line feed. The runner and `a1_compare` ask for a word (finding 4) |
| `stream_compare.guard_stop`, `after_guard` | finding 2 |
| `DEPTH` from the manifest | right; the launcher makes that manifest itself |
| `long_rows.Account` | right by S2: the image's own zero, two numbers and a pair of a division, variables of a chosen head. The last also changes what is counted for a3b rows; no such row is in the tree |
| runner `judge`, `own_stop`, `main` | findings 2 and 4. Its own lists are held against each other before each run: missing, empty and changed files stop it |
| `p2_runs.family`, `untabled`, `order`, `ask` | right: `ask` looks at the table again. The receipt doesn't say which table: PROPOSED 2 |
| `p2_gate._purchase`, `p2_resolve`, `p2_verify`, `p2_receive`, `p2_receive_e3` | right. P2-3 is P2-2 with seven words; under a3b they stay invalid |

**Same source.** Two places where a judge compares with something of its own making: the line of a program's own stop is computed by `stop_record` in both comparers (one function) and by `stopped` in the runner (its twin). I held `stop_record` against the evaluator's lines at 2,443 stops: equal, but for `route` at `add` and `sub`, where our programs and all judges have `unreached`. The page's own words for that are mended on the branch `edition-four-last`.
