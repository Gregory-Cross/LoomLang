# Independent desk replay for Loom card 0185

**INFERENCE · standing.** This is a bounded internal author-team cross-check, not separately commissioned acceptance. The executable used here is independent Python written against the sealed written inputs. No author Python, old scratch, verifier expectations, compiler, OCaml, native build or installed reference image was executed. The A3b additions, the 64-frame model and prices at the selected inputs are paper evidence. Native and platform command-line admission: **NOT RUN**.

## Sources and controls

**SOURCE.** Read the sealed `reference/ocaml/PROGRAM-INPUT.md` (written program, prices, E3 cases, linked exact) and `docs/spec/evaluator/{LOCAL,LITERAL,CALL,LET,TUPLE,CASE,ANALYSIS,GET,LENGTH,ADD,SUB,COMPARE,LINKED-EXACT}.md`; the 0178 delivery's `PROFILE.md`, `programs/H4.json`, `programs/H6.json`, `programs/H8.json`, `RANK-ALTERNATIVES.md`, `OUTPUT_BINDINGS.json` and `cross/QA-0178.md` bind the earlier evidence. The published bindings do not include the old QA note's separate `REPLAY-0178-LOG.txt`, `REPLAY-0178.jsonl` or its replay code; this report uses fresh replay code, not old local artifacts.

**INFERENCE.** `replay_cards.py` uses ordered operand reads and independently enforces a distinct earlier supplying Commit for each call position, even when values are equal. It counts fresh activations separately from open frames, and distinguishes no charged event at structural let/analysis from the records it counts for those operations. Sites remain on the written start. It models a priced event plus any reached model-defined let extension, analysis enter/select/subject-cut. Record totals below are counts of that model, not byte counts or validation of real private/public output serialization. SHA-256s and actual commands are in the logs. Runs used standard-library Python `-B`, serial, 1 GiB address-space limit, 8 million paid-event cap, 400,000 modeled value cap, 128-bit natural cap and (except the explicitly labeled diagnostic) 64 open frames; the tabulation caps exact tiny span at 256 row sums. The cap is not an installed limit.

**INFERENCE.** Truth comes from a disjoint edge-subset census and a connected union test retaining duplicate edges, cross-checked for every bit by alternating splits of undirected tours through vertex 0. Extract the fixture's *actual* returned pairings and matrix, verify labeled pairings, mate/landing consistency, actual row and column order, and compare all entries. Row counts are 3, 15 and 105, entry counts 9, 225 and 11,025, row weights 2, 8 and 48. Tiny independent GF(2) row-span enumerations return ranks 2, 4 and 8. This is finite table validation, not a claim about further widths or a general algorithm.

## Untouched t=4 and t=6

| t | Return | W | C | Paid | Defined records | Open frames | End balance |
|---:|---:|---:|---:|---:|---:|---:|:---:|
| 4 | 2 | 6,430 | 743 | 2,365 | 3,128 | 5 | (0,0) |
| 6 | 4 | 74,186 | 8,688 | 36,192 | 47,417 | 5 | (0,0) |

**INFERENCE.** All 234 labeled entries match the independent truth. For W−1 the first cut is `eliminate.s0018`, visit 1, local WorkCheck, available (0,0), request (1,0), deficit (1,0), after 2,364 / 36,191 paid events. For C−1 it is `eliminate.s0009`, visits 3 / 15, case PairCheck, available (14,1), request (3,2), deficit (0,1), after 2,355 / 36,182 paid events. The original linked purchase is the earlier `main.s0042` visit 1 Commit: debit (1,0) and available (510,87) / (26,059,4,499) at exact grant, with the appropriate sampled axis one smaller for each shortage. This earlier sample survives the later refusal. See `BASELINE.jsonl`.

**INFERENCE.** A diagnostic keeping just direct self-tail **let** transfer, not transfer under case selection, reached 17 / 194 frames when separately allowed up to 512 and reproduced the same exact values and charges. At the normal 64 ceiling t=6 with this narrower model capped after 28,532 paid events, W=61,197 and C=6,473, without returning a rank. This shows dependence on the stated frame convention, not an installed behavior.

## Separate direct-grouping replay

**INFERENCE.** `group_replay.py` independently spells the straightforward sequential grouped XOR of the existing rank-arm representation without importing the author's generator. Only the old `xorrows` body is varied in memory. Across 17 completed runs at k∈{1,2,4,8,16,32}, all 56,529 labeled table entries match and the appropriate rank returns; t=8 k=1 caps. The following is the **direct** shapes, not any inferred result for a newer optimized candidate.

| t | k | Paid | W | C | Frames | Defined records |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 1 | 2,321 | 6,356 | 728 | 5 | 3,071 |
| 4 | 2 | 2,309 | 6,342 | 728 | 5 | 3,061 |
| 4 | 4,8,16,32 | 2,302 | 6,333 | 728 | 5 | 3,055 |
| 6 | 1 | 32,048 | 66,682 | 7,008 | 17 | 42,209 |
| 6 | 2 | 31,145 | 65,751 | 7,008 | 10 | 41,481 |
| 6 | 4 | 30,662 | 65,240 | 7,008 | 6 | 41,089 |
| 6 | 8 | 30,452 | 65,030 | 7,008 | 5 | 40,921 |
| 6 | 16,32 | 30,312 | 64,890 | 7,008 | 5 | 40,809 |
| 8 | 1 (CAPPED) | 740,371 | 1,244,700 | 76,682 | 64 | 961,319 |
| 8 | 2 | 1,624,101 | 2,790,103 | 315,525 | 55 | 2,186,475 |
| 8 | 4 | 1,577,872 | 2,743,780 | 315,525 | 29 | 2,149,473 |
| 8 | 8 | 1,554,338 | 2,720,152 | 315,525 | 16 | 2,130,627 |
| 8 | 16 | 1,542,665 | 2,708,291 | 315,525 | 9 | 2,121,251 |
| 8 | 32 | 1,536,785 | 2,702,411 | 315,525 | 6 | 2,116,547 |

**INFERENCE.** In the direct body a full group calls the child before constructing its output cells, while a short final group returns in the same frame. Input residual length is at most m−1, m=(t−1)!!; the pivot column having ≥2 ones ensures there is an XOR of that length. At fixed base three, the reachable group-chain peak is 3+floor((m−1)/k), so whole-run peak is max(5, that) until capped. The looser ceiling formula overcounts a short final group by one. The rank-body/whole-run distinction matters: W falls with k while C is fixed in this particular direct XOR shape at fixed t, and 1,242,318 of H8 W is outside rank and unchanged from the 0178 primary. Measured k=32 is not a global optimum or a claim about an installed program. Other shapes must be checked separately.

## Transport diagnostic

**INFERENCE.** On the sealed older starts, ordinary whitespace minification only is 20,505/20,507 bytes at t=4/6, above a 16,300-byte working check. A reversible alpha-renaming diagnostic gives 13,966/13,968, but these are *not* byte-identical older starts and would need explicit source/selection-name correspondence. On the straight direct comparison t=8, the independent diagnostic's numbers for k=2,4,8,16,32 are 14,718/16,634/21,354/34,346/76,816, respectively; this is one chosen naming convention for those shapes, not a min-size bound or the delivery filename sizes. See `TRANSPORT-SIZES.jsonl`. No admission or OS argv guarantee follows from the byte count.

## Desk proof obligations for the compact-trim shape

**INFERENCE.** Symmetric table construction: after rows 0 through i−1, the pending accumulator for each j≥i consists of b(i−1,j),…,b(0,j). Start row i with its diagonal 0 followed by that prefix (the doubled identical matching is disconnected at the tested t≥4). Appending one computed b(i,j) to both the current row and the pending list for j>i preserves the invariant by symmetry. Restoring pending-list order keeps the target pairing indices attached. After row i, its cells are reversed; prepending successive rows also reverses the row axis. This explains why a rank-only check would miss mislabeling one axis; the replay checks the full labeled object.

**INFERENCE.** The selected trimming arm works with a row interpreted as an explicitly stored bit prefix followed by implicit zeros; it need not always use a canonical shortest encoding. An empty operand may return the other operand's residual; a leading zero may be discarded only when there is no explicit tail. Otherwise it remains in its original position. Unrolling two cells at a time applies the same XOR and output positions as two single-cell steps. A short final group stops at the first missing operand and retains the rest of the other operand by zero extension. Skipping an empty pivot candidate means an all-zero row under that interpretation, not a signal that *every* remaining row is empty. Ordinary row replacement by its XOR with the pivot preserves the finite span; deleting the used leading column after a pivot decreases the rank by one, and removing an all-zero column leaves rank unchanged. These are logical equivalences, not estimates of their paid work or memory.

**INFERENCE · extra old t=8 reference replay.** The sealed 0178 H8 primary independently returns rank 8 and matches all 11,025 labeled entries. It settles exact W=3,697,635, C=500,145, 2,161,985 paid events, 2,817,351 defined records, peak 5. Its rank body is W=2,455,317, C=423,564 and 1,423,193 paid events; the table body independently accounts for W=1,020,812, C=55,965 and 675,992 paid events. The selected new shape and its allowance cuts are tied to their own bytes, not these historical debit amounts. See `OLD-H8.jsonl`.

## Exact t=8 compact-trim (tight-C arm)

**INFERENCE · PASS, bounded paper replay.** The readable and minified files have the same resolved written object, including names and selection; the input assertions bind the descriptor SHA-256 to `PROFILE.md`. The minified physical file is 15,999 bytes (301 below the 16,300 advisory check; 31,998 hexadecimal characters before command overhead), not an installed argument trial. The readable file is 58,903 bytes. Compact SHA-256 is `a7052e47550cd96f3156f721ab463866b9eb937a5fa0085d6e58c08290179a8a`.

**INFERENCE.** The exact grant (2,546,984,327,574) settles to (0,0). H8 returns 8, has 1,492,393 paid events, 2,078,764 defined records and 55 peak modeled open frames. All 105 emitted label pairings and all 11,025 compatibility bits match the independent census, and their labeled digest equals the old H8 digest. The rank body alone uses W=1,552,937, C=194,922 and 974,575 paid events; the table body uses W=770,942, C=111,195 and 454,442 paid events. Compared with the sealed older H8, matrix W falls while matrix C rises. These numbers do not separate the individual optimizations in the compound fixture; use the grouped and alternate arm measurements for that.

| Grant change | First boundary | Request | Available / deficit | Prior paid events |
|---|---|---:|---|---:|
| W−1 | `eliminate.4` visit 1, activation 93,794, local WorkCheck | (1,0) | (0,0) / (1,0) | 1,492,392 |
| C−1 | `eliminate.9` visit 105, activation 93,740, case PairCheck | (3,2) | (911,1) / (0,1) | 1,491,696 |

**INFERENCE.** Neither cut commits its unaffordable event or returns a rank. The earlier selected `main.Y` visit 1 call Commit has debit (1,0), prefix 517,818 and exact available pair (1,552,937,194,922), reduced by one on the appropriate axis in each short-grant variant. The sample remains at that Commit even when a later event cuts. `EARLY.jsonl` records the independent replay of exact bytes and one-axis grant changes. For a compact file and a readable file with the same parsed composition, structural execution prices match by the same written program; byte identity and bytes for a record sequence remain separate.

**INFERENCE.** The four shipped t=4/6 allowance cuts and the two shipped compact-trim t=8 cuts differ from their exact starts only in the stated grant coordinate. The former are bound in `SMALL-BOUND.jsonl`; for the latter, `CANDIDATE.jsonl` adds the separately checked physical file hashes. H4/H6 readable delivery bytes are identical to their sealed archival inputs.

## Independently replayed fault and suffix controls

**INFERENCE.** In the exact k=2 row probes, left (1,0,1) and right (1,1,0) give the shown independent elementwise XOR. The natural encoding starts with a 1 sentinel so length and leading zeros remain observable. The replay checks the actual labeled intermediate bit lists, arithmetic encoding, settled allowance and selected sample, not just the final answer.

| Written probe | Actual row | Encoded natural |
|---|---|---:|
| Healthy | (0,1,1) | 11 |
| Drop short final group | (0,1) | 5 |
| Reread short final group | (0,1,1,1) | 23 |
| Wrong preserved head at 1 XOR 1 | (1,1,1) | 15 |

**INFERENCE.** For each order of the unequal-length controls, zero extension gives (0,0,1) and natural 9; an empty side in each order yields (1,0,1) and 13. The intentionally substituted malformed left tail reaches `option.0(empty)` in this independent document interpreter, not the required natural 9. It is detected at the output obligation; do not call this an installed reader refusal. See `PROBES.jsonl` and `SUFFIX.jsonl`.

**INFERENCE.** Across the author packet's exact t=4/6/8 compact-trim selection and all six work/construction short-grant controls, the independent output agrees on terminal status, value, settled amounts, grant, record count, peak modeled frames and linked-exact debit and available pair. All cut sites/visits/activations, operation, axis, before/after settlement, quoted pair and deficit agree as well. No claim of independently reproducing bytes of the author's logical record encoding. See `COMPARE-LOG.txt`.

## Preferred symmetric t=8 proof boundary

**INFERENCE.** The preferred arm uses the same matrix symmetry invariant but retains explicit row lengths. Initially all rows have 105 entries. Within each rank column the current row and stored pivot tails have the same length; the zero branch drops one leading position, the pivot tails all lie in the next-column space, and XOR preserves that length. Finishing the column therefore advances a whole set of equal-length residuals. This is the domain of its simpler XOR; support for unequal explicit lengths belongs to the separately tested compact-trim arm, not this one.

**INFERENCE.** At the sole offered t=8 the special header chooses the fast representation branch, preserving the matrix values under that offer while removing unused argument transports. Dropping reads changes the debit and can change the linked sample or a shortage stop. The preferred document is a fresh independently budgeted test input, not a transparent compiler rewrite with Exact-observer agreement, not byte-identical to 0178 H8, and not a qualification of larger widths.

**INFERENCE · PASS, bounded paper replay.** The preferred readable and minified files are the same written object, including member order and selection; `PROFILE.md` binds the descriptor. The actual minified file is 15,498 bytes, leaving 802 below the advisory ceiling (30,996 hexadecimal characters before command overhead), SHA-256 `526cebaf90460096bec60b51cfd1c57f88f7da6295361da751e3c745b6581479`. The readable file is 57,022 bytes. All 105 label pairings and 11,025 labeled cells match the independent truth and old H8 digest. At its exact (2,522,590,370,420) grant, it returns 8, settles (0,0), advances 1,384,669 paid events, counts 1,858,633 model-defined records, and peaks at 55 modeled frames. The rank body alone accounts for W=1,527,857, C=237,768 and 866,165 paid events.

| Preferred grant change | First boundary | Request | Available / deficit | Prior paid events |
|---|---|---:|---|---:|
| W−1 | `eliminate.I` visit 1, activation 61,115, local WorkCheck | (1,0) | (0,0) / (1,0) | 1,384,668 |
| C−1 | `eliminate.9` visit 105, activation 61,114, case PairCheck | (3,2) | (14,1) / (0,1) | 1,384,659 |

**INFERENCE.** For selected `main.13` visit 1, the exact linked sample is debit (1,0) and available (1,527,857,237,768) at prefix 518,504. In each shortened start only that axis of the earlier sample decreases by one; the exact cut adds no paid event. Both shipped cut documents reduce only their named grant. `PREFERRED.jsonl` binds the exact and cut document hashes and records the independently executed values/formed charges.

**INFERENCE.** Between the two transport-fitting measured variants, the preferred one spends 24,394 less W, 42,846 more C, uses 220,131 fewer defined records and 501 fewer document bytes; both have the same peak modeled open frames. Keep compact-trim when the grant is tighter on construction. This is a Pareto trade in the tested fixture, not evidence of a global minimum.

**INFERENCE.** The preferred arm supplied its own independent-to-replay short-group fault documents. The actual returned rows for healthy, dropped short group, repeated short group and wrong preserved head are respectively (0,1,1), (0,1), (0,1,1,1) and (1,1,1), yielding 11/5/23/15 as required; all exact grants settle. Its author and independent exact/cut outputs agree on return or first-cut locus, visit, activation, settled allowances, requested amounts/deficit, linked-exact amounts, counts and open frames. See `PREFERRED-PROBES.jsonl` and `PREFERRED-COMPARE.txt`.

**INFERENCE.** A second physical-file check removes only the four permitted JSON whitespace bytes *outside strings* from each readable fixture (no renaming or escape normalization) and reproduces the actual four compact files exactly. Both H8 arms fit the advisory; the original H4/H6 compacts remain 20,505/20,507 and do not. See `WHITESPACE.jsonl`. This is a file/operand-size check, not a Windows transport or installed-profile qualification.
