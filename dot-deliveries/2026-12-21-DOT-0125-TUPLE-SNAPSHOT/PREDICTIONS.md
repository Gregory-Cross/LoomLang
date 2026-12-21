# Predictions recorded before checks

UTC: 2026-12-21T20:50:07Z

**INFERENCE (pre-run).** On mathematical contents, `none`, `0`, `1`, `[]`,
`[none]`, and `[0,1]` are six distinct values. In that order, each
cross-store matrix is the identity (6 true, 30 false). Local numbers:
A = 0,1,2,3,4,5; B = 0,2,1,4,5,6. The shared builtin accounts for the
first inventory entry, not an intern attempt. B's extra `[1]` is #3
and differs from A's #3, the empty tuple. Setup inventory sizes: A 6, B 7.

Only the reconstruction step, not array mutation, can change the count.
A's mutation/reconstruction counts: swap 6→7, repeat 7→8, restore 8→8;
B's: 7→8, 8→9, 9→9. The restore returns the earlier `[0,1]` number in
each store. At indices **-1, 0, 1, 2** respectively, the stable result
vectors are:

- `[]` and `[none]`: (none, none, none, none), but widths 0 and 1;
  `[1]` has (none, 1, none, none).
- `[0,1]`: (none, 0, 1, none); `[1,0]`: (none, 1, 0, none);
  `[0,0]`: (none, 0, 0, none). All have width 2.
- `[[0,1],[0,1]]`: (none, [0,1], [0,1], none), both in-range fields the
  same local child number. B supplies its second child through the
  independently obtained restore hit. The independent roots compare equal
  both ways. B's split control `[[0,1],[1,0]]` compares unequal both ways.

A: 9 construction attempts, 8 new contents, 1 hit, final count 9;
B: 11 construction attempts, 10 new contents, 1 hit, final count 11.
These include the nested roots (and B's split control), but exclude the
initial builtin. Baseline: 72 matrix and 6 auxiliary cross-store comparisons.
Maximum structural depth is two tuple layers (three nodes along a root-to-leaf
path). Mutants stop at their first difference in the selected sequence.
Local-number mutants check A→B matrix cells in row-major order; the
visited-pair mutant checks the nested auxiliary sequence only.

| Mutant | First differing observation | Oracle | Mutant |
|---|---|---|---|
| retain_array | `A.swap.before_intern/pair_01.field[0]` | 0 | 1 |
| sort_fields | `A.swap.intern/pair_10.field[0]` | 1 | 0 |
| deduplicate_fields | `A.repeat.intern/pair_00.field[1]` | 0 | none |
| local_number_only | `matrix.A_B/zero/zero` (cross comparison 8 in this trial) | true | false |
| local_number_accept | `matrix.A_B/zero/one` (cross comparison 9 in this trial) | false | true |
| count_reuse | `A.restore.intern/count_after` | 8 | 9 |
| collapse_empty | `A.setup.empty/count_after` | 4 | 3 |
| wrap_negative_index | `A.setup.pair_01/pair_01.field[-1]` | none | 1 |
| visited_left_only | `cross.split_AB` (cross comparison 3 in this trial) | false | true |

Aggregate 98 cross-store comparisons across baseline and mutants
(78+8+9+3). Counts refer to top-level equality requests, not pending-pair
visits. Hashes, original OCaml behavior, deep chains, and the fixture runner's
allocation strategy are not predictions tested in this experiment.
